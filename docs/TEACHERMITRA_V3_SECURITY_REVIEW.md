# TeacherMitra V3 — Security & Privacy Review

- **Review Scope**: TeacherMitra V3 Complete Report Engine (`apps/assessments/services/v3_complete_report/`), Django routing (`apps/assessments/views.py`, `apps/assessments/services/report_generator.py`), and biometric/questionnaire data handling.
- **Baseline Commit**: `0dfac59a7663de8d4cb06624b3c102c6c6efa26d` (`main`)
- **Review Date**: 2026-11-27

---

## 1. Security Invariants Verified

| # | Control Area | Implementation & Evidence | Status |
|---|---|---|---|
| 1 | **Biometric Consent Gate** | `build_v3_report_context()` raises `PermissionError` if `assessment.consent_status != "GRANTED"`. `report_download()` returns `HTTP 404` when consent is `PENDING` or `REVOKED`. | **PASS** |
| 2 | **Tenant & Partner Isolation** | `report_download()` filters via `visible_assessments(request.user)` before servicing `?schema=v3` or `?schema=v3_complete`. Cross-partner access returns `HTTP 404` (never `403` to avoid reference enumeration). | **PASS** |
| 3 | **Internal Staff-Only Note Exclusion** | `Assessment.counsellor_notes` is strictly excluded from `context_builder.py` and all Part I–VI page builders. Only externally shareable `counsellor_observations` and `recommendations` are rendered. Verified via secret-canary test (`INTERNAL_ONLY_STAFF_SECRET_TOKEN_7744` & `INTERNAL_SECRET_STAFF_NOTE_DO_NOT_LEAK_9981`). | **PASS** |
| 4 | **HTML / XSS Injection Prevention** | All user-authored fields (`student_name`, `guardian_name`, questionnaire answers, goals, observations, staff notes) pass through `html.escape()` / `format_user_text()`. Verified with `<script>alert(...)</script>` payloads in automated tests and Scenario 7 QA PDFs (0 raw `<script>` tags). | **PASS** |
| 5 | **Private Media Protection** | Student photos and 10-finger biometric crops are stored in `PrivateDocumentStorage` and embedded directly into the Chromium HTML as base64 data URIs (`get_image_data_uri()`). Zero public `/media/` or external `http(s)://` image URLs exist in rendered HTML. | **PASS** |
| 6 | **DRAFT Data Suppression** | When `AssessmentQuestionnaire.status == "DRAFT"`, `evaluate_questionnaire_results()` and Parts III–VI suppress all numerical scores and free-text entries (verified via `DRAFT_ONLY_SECRET_SUBJECT` canary). | **PASS** |
| 7 | **Input Validation & Schema Allowlist** | `report_download()` enforces strict allowlists: `lang in ("en", "bn")` and `schema in ("", "v2", "v12", "v3_prototype", "v3", "v3_complete")`. Invalid values return `HTTP 404`. Questionnaire numeric ratings reject booleans, strings, NaN/Inf, and out-of-range values. | **PASS** |
| 8 | **Zero External Network Fetches** | All fonts (`Noto Sans`, `Noto Sans Bengali`) are embedded as base64 local `.ttf` files from `static/fonts/`, and all illustrations are local inline SVGs. Headless Chromium requires zero outbound network access during PDF rendering. | **PASS** |
| 9 | **Authenticity & Anti-Spoofing Honesty** | Page 32 (`SEC-24`) explicitly discloses that no external QR verification service or certified cryptographic e-signature is implemented; authenticity is verified via assessment reference and issuing centre. | **PASS** |
| 10 | **Audit Logging** | Every report download (`v2`/`v12`, `v3_prototype`, `v3`) logs an `AssessmentAuditEvent` (`REPORT_DOWNLOADED`) with actor, timestamp, language, and version. | **PASS** |

---

## 2. Production Hardening Notes

- **Untracked Dev Artifacts**: Exclude `TeacherMitra_Report_TM-A4DF020FF_v12.pdf`, `apps/assessments.zip`, `db.sqlite3`, `.env`, and `docs/audits/` synthetic PDFs from the production release commit.
- **Headless Chromium Sandboxing on Linux**: Ensure the production systemd service (`teachermitra.service`) runs Chromium with `--headless --disable-gpu --no-pdf-header-footer` under the least-privilege `teachermitra` user without exposing `/etc/teachermitra` or `/var/lib/teachermitra` outside `ReadWritePaths`.
- **No Production Secrets in Git**: Verified zero hardcoded credentials or `.env` secrets in V3 code.
