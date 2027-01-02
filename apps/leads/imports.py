"""Shared CSV and Excel (.xlsx) bulk lead import service for admins and active partners."""
import csv
import io
import math
import re
import zipfile
from decimal import Decimal, InvalidOperation
from pathlib import Path

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Q

from .models import Lead, LeadStatusHistory
from .permissions import is_admin
from .validators import normalize_phone

MAX_IMPORT_FILE_BYTES = 5 * 1024 * 1024  # 5 MB
MAX_XLSX_UNCOMPRESSED_BYTES = 30 * 1024 * 1024  # 30 MB zip-bomb protection
MAX_IMPORT_ROWS = 2000

NAME_HEADER_ALIASES = frozenset({
    "name",
    "full name",
    "fullname",
    "student name",
    "studentname",
    "student",
    "lead name",
    "leadname",
    "candidate name",
    "candidate",
})

PHONE_HEADER_ALIASES = frozenset({
    "phone",
    "number",
    "phone number",
    "phonenumber",
    "phone no",
    "phoneno",
    "mobile",
    "mobile number",
    "mobilenumber",
    "mobile no",
    "mobileno",
    "contact",
    "contact number",
    "contactnumber",
    "contact no",
    "whatsapp",
    "whatsapp number",
    "tel",
    "telephone",
})

SAMPLE_ROWS = (
    ("Aarav Sharma", "9876543210"),
    ("Priya Sen", "9830011223"),
)


def _phone_match_keys(digits):
    """Return canonical duplicate-matching variants (e.g. 9830011223 <-> 919830011223 <-> 09830011223)."""
    keys = {digits}
    if len(digits) == 10:
        keys.add("91" + digits)
        keys.add("0" + digits)
    elif len(digits) == 12 and digits.startswith("91"):
        keys.add(digits[2:])
        keys.add("0" + digits[2:])
    elif len(digits) == 11 and digits.startswith("0"):
        keys.add(digits[1:])
        keys.add("91" + digits[1:])
    return keys


def _normalize_header(value):
    text = str(value or "").strip().lower()
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def _cell_to_text(value):
    if value is None:
        return ""
    if isinstance(value, bool):
        return str(value)
    return " ".join(str(value).strip().split())


def _cell_to_phone_raw(value):
    if value is None:
        return ""
    if isinstance(value, bool):
        raise ValidationError("Phone number must contain digits only.")
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValidationError("Phone number is not valid.")
        if value.is_integer():
            return f"{value:.0f}"
        return str(value)

    text = str(value).strip()
    if not text:
        return ""
    # Strip trailing ".0" produced when spreadsheets export integer phone numbers as floats.
    if re.fullmatch(r"\d+\.0+", text):
        text = text.split(".", 1)[0]
    elif re.fullmatch(r"[+-]?\d+(?:\.\d+)?[eE][+-]?\d+", text):
        try:
            dec = Decimal(text)
            if dec == dec.to_integral_value():
                text = format(dec.quantize(Decimal(1)), "f")
        except (InvalidOperation, ValueError):
            pass
    return text


def _decode_csv_bytes(raw_bytes):
    for encoding in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            return raw_bytes.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise ValidationError("Unable to read CSV file encoding. Save the file as UTF-8 CSV and try again.")


def _read_csv_rows(raw_bytes):
    text = _decode_csv_bytes(raw_bytes)
    sample = text[:4096]
    delimiter = ","
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        delimiter = dialect.delimiter
    except csv.Error:
        delimiter = ","
    reader = csv.reader(io.StringIO(text, newline=""), delimiter=delimiter)
    return list(reader)


def _read_xlsx_rows(raw_bytes):
    import openpyxl

    buf = io.BytesIO(raw_bytes)
    if not zipfile.is_zipfile(buf):
        raise ValidationError("Invalid Excel (.xlsx) file. Please upload an uncorrupted .xlsx spreadsheet.")
    buf.seek(0)
    try:
        with zipfile.ZipFile(buf, "r") as zf:
            names = zf.namelist()
            if "xl/workbook.xml" not in names:
                raise ValidationError("This file is not a valid Excel (.xlsx) workbook.")
            total_uncompressed = sum(info.file_size for info in zf.infolist())
            if total_uncompressed > MAX_XLSX_UNCOMPRESSED_BYTES:
                raise ValidationError("This Excel file expands beyond the safe size limit. Split it into smaller files.")
    except zipfile.BadZipFile:
        raise ValidationError("Invalid Excel (.xlsx) file. Please upload an uncorrupted .xlsx spreadsheet.")

    buf.seek(0)
    wb = None
    try:
        wb = openpyxl.load_workbook(buf, read_only=True, data_only=True)
        sheet = wb.active
        if sheet is None:
            raise ValidationError("The Excel workbook does not contain any worksheet.")
        rows = []
        for idx, row in enumerate(sheet.iter_rows(values_only=True), start=1):
            rows.append(list(row))
            if idx > MAX_IMPORT_ROWS + 250:
                raise ValidationError(f"This file has too many rows. Import up to {MAX_IMPORT_ROWS} leads per file.")
        return rows
    except ValidationError:
        raise
    except Exception:
        raise ValidationError("Could not read this Excel (.xlsx) file. Save a clean copy in Excel or export as CSV.")
    finally:
        if wb is not None:
            wb.close()


def parse_lead_spreadsheet(uploaded_file):
    """
    Parse an uploaded .xlsx or .csv file containing Name and Phone/Number columns.
    Returns (filename, parsed_rows) where parsed_rows is a list of
    (excel_row_number, raw_name_cell, raw_phone_cell) tuples.
    """
    if uploaded_file is None:
        raise ValidationError("Choose an Excel (.xlsx) or CSV (.csv) file to import.")

    filename = Path(str(getattr(uploaded_file, "name", "") or "import.csv").replace("\\", "/")).name
    suffix = Path(filename).suffix.lower()
    if suffix == ".xls":
        raise ValidationError(
            "Legacy .xls files are not supported. Please save the spreadsheet as Excel (.xlsx) or CSV (.csv) and upload again."
        )
    if suffix not in (".csv", ".xlsx"):
        raise ValidationError("Unsupported file type. Upload an Excel (.xlsx) or CSV (.csv) file.")

    size = getattr(uploaded_file, "size", None)
    if size is not None and size > MAX_IMPORT_FILE_BYTES:
        raise ValidationError("File is too large. Maximum allowed file size is 5 MB.")

    uploaded_file.seek(0)
    raw_bytes = uploaded_file.read(MAX_IMPORT_FILE_BYTES + 1)
    if not raw_bytes:
        raise ValidationError("The uploaded file is empty.")
    if len(raw_bytes) > MAX_IMPORT_FILE_BYTES:
        raise ValidationError("File is too large. Maximum allowed file size is 5 MB.")

    raw_rows = _read_xlsx_rows(raw_bytes) if suffix == ".xlsx" else _read_csv_rows(raw_bytes)

    header_row_idx = None
    name_idx = None
    phone_idx = None
    for idx, row in enumerate(raw_rows):
        if not any(_cell_to_text(cell) for cell in row):
            continue
        header_row_idx = idx
        normalized = [_normalize_header(cell) for cell in row]
        for col_i, header in enumerate(normalized):
            if name_idx is None and header in NAME_HEADER_ALIASES:
                name_idx = col_i
            elif phone_idx is None and header in PHONE_HEADER_ALIASES:
                phone_idx = col_i
        break

    if header_row_idx is None:
        raise ValidationError("The uploaded file does not contain any rows.")

    if name_idx is None or phone_idx is None or name_idx == phone_idx:
        raise ValidationError(
            "Could not find required Name and Phone columns in the header row. "
            "Include columns titled 'Name' and 'Phone' (or 'Number' / 'Mobile')."
        )

    data_rows = []
    for offset, row in enumerate(raw_rows[header_row_idx + 1 :], start=header_row_idx + 2):
        raw_name = row[name_idx] if name_idx < len(row) else ""
        raw_phone = row[phone_idx] if phone_idx < len(row) else ""
        # Skip completely blank rows
        if not _cell_to_text(raw_name) and not _cell_to_text(raw_phone):
            continue
        data_rows.append((offset, raw_name, raw_phone))
        if len(data_rows) > MAX_IMPORT_ROWS:
            raise ValidationError(f"Maximum {MAX_IMPORT_ROWS} leads can be imported in a single upload. Split the file and try again.")

    if not data_rows:
        raise ValidationError("No lead rows found below the header row.")

    return filename, data_rows


def import_leads_from_file(actor, uploaded_file, *, partner=None, lead_source=None, skip_duplicates=True):
    """
    Validate and bulk-import Name + Phone leads from CSV or Excel (.xlsx).

    Authorization & tenant safety:
    - Partner import (`partner` supplied): verifies `actor` owns an ACTIVE Partner record,
      forces `lead_source=PARTNER` and `partner=active_partner`, and never discloses
      external CRM lead details when skipping duplicates.
    - Admin import (`partner=None`): verifies `is_admin(actor)` (ADMIN / SUPER_ADMIN).
    """
    if partner is not None:
        from apps.partners.permissions import current_partner
        active_partner = current_partner(actor)
        if active_partner.pk != partner.pk:
            raise PermissionDenied("Partner mismatch.")
        resolved_partner = active_partner
        resolved_source = Lead.Source.PARTNER
        audit_note = "Partner bulk import (CSV/Excel)."
    else:
        if not is_admin(actor):
            raise PermissionDenied("Only administrators can import leads into the CRM.")
        resolved_partner = None
        valid_sources = set(dict(Lead.Source.choices))
        resolved_source = lead_source if lead_source in valid_sources else Lead.Source.OTHER
        audit_note = "Bulk imported from CSV/Excel."

    filename, raw_rows = parse_lead_spreadsheet(uploaded_file)

    validated_rows = []
    candidate_phones = set()
    for row_number, raw_name, raw_phone in raw_rows:
        name = _cell_to_text(raw_name)
        errors = []
        if not name:
            errors.append("Name is required.")
        elif len(name) > 180:
            errors.append("Name must be 180 characters or fewer.")

        normalized_phone = ""
        display_phone = _cell_to_text(raw_phone)
        try:
            phone_raw = _cell_to_phone_raw(raw_phone)
            if not phone_raw:
                errors.append("Phone number is required.")
            else:
                normalized_phone = normalize_phone(phone_raw)
                display_phone = normalized_phone
        except ValidationError as exc:
            errors.append("; ".join(exc.messages))

        if not errors:
            candidate_phones.update(_phone_match_keys(normalized_phone))

        validated_rows.append({
            "row_number": row_number,
            "full_name": name,
            "phone": normalized_phone,
            "display_phone": display_phone,
            "errors": errors,
        })

    existing_phones = set()
    if skip_duplicates and candidate_phones:
        phone_list = list(candidate_phones)
        for p1, p2 in Lead.objects.filter(
            Q(phone__in=phone_list) | Q(alternate_phone__in=phone_list)
        ).values_list("phone", "alternate_phone"):
            if p1:
                existing_phones.update(_phone_match_keys(p1))
            if p2:
                existing_phones.update(_phone_match_keys(p2))

    seen_in_file = set()
    imported_leads = []
    imported_lead_ids = []
    issues = []
    imported_count = 0
    skipped_duplicate_count = 0
    invalid_count = 0

    for item in validated_rows:
        if item["errors"]:
            invalid_count += 1
            issues.append({
                "row_number": item["row_number"],
                "full_name": item["full_name"] or "—",
                "phone": item["display_phone"] or "—",
                "status": "invalid",
                "status_label": "Invalid",
                "reason": " ".join(item["errors"]),
            })
            continue

        phone = item["phone"]
        phone_keys = _phone_match_keys(phone)
        if skip_duplicates and (phone_keys & seen_in_file):
            skipped_duplicate_count += 1
            issues.append({
                "row_number": item["row_number"],
                "full_name": item["full_name"],
                "phone": phone,
                "status": "duplicate",
                "status_label": "Duplicate (in file)",
                "reason": "Repeated phone number within this uploaded file.",
            })
            continue

        if skip_duplicates and (phone_keys & existing_phones):
            skipped_duplicate_count += 1
            issues.append({
                "row_number": item["row_number"],
                "full_name": item["full_name"],
                "phone": phone,
                "status": "duplicate",
                "status_label": "Duplicate (existing)",
                "reason": "Phone number already exists in TeacherMitra.",
            })
            continue

        try:
            with transaction.atomic():
                lead = Lead(
                    full_name=item["full_name"],
                    phone=phone,
                    lead_source=resolved_source,
                    partner=resolved_partner,
                    status=Lead.Status.NEW,
                    created_by=actor,
                    updated_by=actor,
                )
                lead.full_clean()
                lead.save()
                LeadStatusHistory.objects.create(
                    lead=lead,
                    previous_status="",
                    new_status=Lead.Status.NEW,
                    changed_by=actor,
                    note=audit_note,
                )
        except ValidationError as exc:
            invalid_count += 1
            issues.append({
                "row_number": item["row_number"],
                "full_name": item["full_name"] or "—",
                "phone": item["display_phone"] or "—",
                "status": "invalid",
                "status_label": "Invalid",
                "reason": "; ".join(exc.messages),
            })
            continue

        seen_in_file.update(phone_keys)
        existing_phones.update(phone_keys)
        imported_count += 1
        imported_lead_ids.append(lead.pk)
        if len(imported_leads) < 50:
            imported_leads.append({
                "row_number": item["row_number"],
                "id": lead.pk,
                "full_name": lead.full_name,
                "phone": lead.phone,
            })

    if imported_lead_ids:
        from apps.calls.sync import enqueue_leads_batch_for_vaani_sync
        enqueue_leads_batch_for_vaani_sync(imported_lead_ids)

    return {
        "filename": filename,
        "total_rows": len(validated_rows),
        "imported_count": imported_count,
        "skipped_duplicate_count": skipped_duplicate_count,
        "invalid_count": invalid_count,
        "imported_leads": imported_leads,
        "imported_truncated": imported_count > len(imported_leads),
        "issues": issues[:200],
        "issues_truncated": len(issues) > 200,
    }


def build_sample_csv():
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Name", "Phone"])
    for name, phone in SAMPLE_ROWS:
        writer.writerow([name, phone])
    return ("\ufeff" + buf.getvalue()).encode("utf-8")


def build_sample_xlsx():
    import openpyxl
    from openpyxl.styles import Font, PatternFill

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Leads"
    ws.append(["Name", "Phone"])

    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="0284C7", end_color="0284C7", fill_type="solid")
    for cell in ws[1]:
        cell.font = header_font
        cell.fill = header_fill

    for row_idx, (name, phone) in enumerate(SAMPLE_ROWS, start=2):
        ws.cell(row=row_idx, column=1, value=name)
        phone_cell = ws.cell(row=row_idx, column=2, value=phone)
        phone_cell.number_format = "@"

    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 20

    out = io.BytesIO()
    wb.save(out)
    wb.close()
    return out.getvalue()
