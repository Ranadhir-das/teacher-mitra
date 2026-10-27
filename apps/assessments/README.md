# TeacherMitra Fingerprint Assessment Module (V1)

## 1. Overview & Architecture

The **TeacherMitra Fingerprint Assessment Module** (`apps.assessments`) provides a paper-based fingerprint collection and comprehensive educational guidance reporting workflow. It allows internal centres and external partner centres to:
1. Register students and enforce explicit guardian/student consent before biometric collection.
2. Generate server-side calibrated A4 printable fingerprint collection sheets with alignment crosshairs and opaque QR reference codes.
3. Upload completed sheets (from flatbed scanners or smartphone photos) and automatically extract the ten fingerprint regions with image quality auditing.
4. Support human-in-the-loop staff pattern review (Arch, Loop, Whorl, Unclassifiable) with zero pseudo-scientific automated claims.
5. Generate an 8-page branded, versioned PDF assessment and counselling report with holistic developmental next steps.

---

## 2. Models & Multi-Tenant Centre Isolation

- **`AssessmentCentre`**: Represents physical testing centres. External franchise/partner centres link to `apps.partners.models.Partner`. Internal centres have `partner=None`.
- **`Assessment`**: Central record with unique alphanumeric reference (e.g. `TM-A...`). Contains student profile, minor age calculations, consent status (`PENDING`, `GRANTED`, `REVOKED`), lifecycle status, counsellor observations, and recommendations.
- **`FingerprintSheet`**: Stores original uploaded scans/photos in restricted `PrivateDocumentStorage`.
- **`FingerprintCrop`**: The 10 extracted fingerprint regions with sharpness and contrast metrics, and staff-reviewed pattern classifications.
- **`AssessmentReport`**: Immutable, versioned PDF reports with access-controlled streaming downloads.
- **`AssessmentAuditEvent`**: Comprehensive audit log recording who recorded consent, uploaded sheets, classified prints, or downloaded reports.

### Multi-Centre Security Rules:
- **Super Admin / Admin**: Can view and manage all assessments across all centres.
- **Internal Counsellors**: Scoped to internal centre assessments or specifically assigned records.
- **Partner Users**: Strictly isolated to assessments belonging to their partner's registered `AssessmentCentre`. Changing URLs or guessing IDs returns `404 / 403 Forbidden`.

---

## 3. Legal, Ethical & Scientific Limitations

**Critical Rule:** Fingerprint patterns (dermatoglyphics) are permanent morphological skin features formed in utero.
- **No IQ, Aptitude, or Personality Scoring:** TeacherMitra does **NOT** compute, derive, or imply IQ scores, brain dominance, academic potential, or career destiny from fingerprints.
- All report recommendations and next steps are formulated strictly from professional counsellor dialogue and stated student interests.
- Prominent disclaimers are printed on both the collection sheet and within the generated 8-page PDF report.

---

## 4. Dependencies

The module utilizes standard, reliable, pure/lightweight libraries to operate within ₹1,000–₹5,000 budget and VPS memory constraints without C/GObject/Weasyprint system requirements:
- `reportlab==5.1.0`: Server-side deterministic PDF generation for collection sheets and 8-page reports.
- `qrcode==8.2`: Verification QR codes containing opaque references.
- `Pillow==12.3.0` & `numpy==2.4.6`: Image verification, orientation correction, template cropping, and contrast/sharpness calculations.

---

## 5. Local Setup & Testing

1. **Activate Virtual Environment:**
   ```bash
   source .venv/bin/activate
   ```

2. **Apply Local Migrations:**
   ```bash
   python manage.py migrate assessments
   ```

3. **Run Assessment Test Suite:**
   ```bash
   python manage.py test apps.assessments
   ```
   All tests pass with 100% isolation verification, consent checks, CV cropping, and PDF report validation.

---

## 6. Sample Workflow (Synthetic / End-to-End)

1. **Register Assessment:**
   Navigate to `/assessments/register/` and enter student details. For minors (<18), guardian details are mandatory. Check "Verify Consent" to advance the assessment.
2. **Download Printable Sheet:**
   Click "Download Print Sheet" (`/assessments/<REF>/print-sheet/`) to generate the calibrated A4 PDF.
3. **Capture & Upload:**
   Take ink impressions on the paper sheet. Scan or take a photograph, then upload at `/assessments/<REF>/upload-sheet/`.
4. **Automated Processing & Staff Review:**
   The service normalizes perspective and crops all 10 fingers. Navigate to `/assessments/<REF>/review/` to inspect ridge clarity and assign pattern classifications (Arch, Loop, Whorl).
5. **Generate Final Report:**
   Click "Generate Report PDF" to build the 8-page document at `/assessments/<REF>/generate-report/`.

---

## 7. Production Deployment Instructions (Hostinger VPS)

> **Important:** Do not apply automatic production migrations without following the deployment runbook.

1. **Install Dependencies:**
   ```bash
   .venv/bin/pip install reportlab qrcode numpy
   ```
2. **Apply Migration:**
   ```bash
   .venv/bin/python manage.py migrate assessments
   ```
3. **Collect Static:**
   ```bash
   .venv/bin/python manage.py collectstatic --noinput
   ```
4. **Restart Application Service:**
   ```bash
   sudo systemctl restart teachermitra
   ```
