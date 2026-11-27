# TeacherMitra V3 — Final Test Results & QA Audit (P3-G)

- **Execution Date**: 2026-11-27
- **Environment**: Isolated local Django test runner + rolled-back synthetic QA transaction (`DEBUG=True`, zero production credentials)
- **Migrations Check**: `python manage.py makemigrations --check --dry-run` -> **`No changes detected`** (`0001_initial`, `0002_personaldevelopmentgoal_assessmentquestionnaire` applied)

---

## 1. Automated Django Test Suites

| Suite | Command | Result | Tests | Duration |
|---|---|---|---:|---:|
| **Assessments Full Regression (incl. P3-A..P3-G)** | `python manage.py test apps.assessments --verbosity=1` | **PASS (`OK`)** | **44 / 44** | 127.93s |
| **Broader Application Regression (`accounts`, `documents`)** | `python manage.py test apps.accounts apps.documents --verbosity=1` | **PASS (`OK`)** | **74 / 74** | 22.00s |
| **Total Automated Tests** | — | **PASS (`OK`)** | **118 / 118** | 149.93s |

### Key Verified Regression Assertions
- Opt-in `?schema=v3` and `?schema=v3_complete` serve valid `>= 32`-page A4 PDFs in EN & BN.
- Legacy default report (`schema` omitted / `v2` / `v12`) preserved unchanged (20 pages); `v3_prototype` preserved unchanged (8 pages); unsupported schemas (`?schema=v99`) return `404`.
- Historical PDF file on disk (`TeacherMitra_Report_TM-A4DF020FF_v12.pdf`) verified unchanged via SHA-256 hash.
- Cross-tenant Partner B receives `404` on Partner A's `?schema=v3` endpoint.
- Revoked/pending biometric consent blocks `?schema=v3` (`404` in view, `PermissionError` in service).
- Internal `Assessment.counsellor_notes` canary (`INTERNAL_ONLY_STAFF_SECRET_TOKEN_7744`) verified absent from HTML and PDF text.
- `<script>alert('xss')</script>` payloads strictly HTML-escaped.
- `DRAFT` questionnaire suppresses draft scores & free text (`DRAFT_ONLY_SECRET_SUBJECT` absent).
- Legitimate `0.0%` scores rendered explicitly as `0.0%` / `০.০%` (never coerced to Pending).
- 6+ goals and long Bengali narratives trigger adaptive continuation pages with exact `doc.page_count == expected_page_count`.

---

## 2. Synthetic 14-PDF Visual & Geometry Audit Matrix (7 Scenarios × EN/BN)

Audited via PyMuPDF (`2.0`) across all 450+ rendered pages:

| Scenario | Language | Rendered Pages | Expected Pages | Bookmarks | Max Footer `y1` (Limit `<=822pt`) | Bengali Font Embedded | Security / XSS / Draft Leaks | Status |
|---|---|---:|---:|---:|---:|:---:|:---:|:---:|
| **1. Fully Completed** | EN | 33 | 33 | 33 | 800.1 pt | N/A | 0 | **PASS** |
| **1. Fully Completed** | BN | 33 | 33 | 33 | 799.8 pt | Yes (`NotoSansBengali`) | 0 | **PASS** |
| **2. Unassessed (Pending)** | EN | 29 | 29 | 29 | 800.1 pt | N/A | 0 | **PASS** |
| **2. Unassessed (Pending)** | BN | 29 | 29 | 29 | 799.8 pt | Yes (`NotoSansBengali`) | 0 | **PASS** |
| **3. Draft Questionnaire** | EN | 29 | 29 | 29 | 800.1 pt | N/A | 0 | **PASS** |
| **3. Draft Questionnaire** | BN | 29 | 29 | 29 | 799.8 pt | Yes (`NotoSansBengali`) | 0 | **PASS** |
| **4. Partial + Legitimate 0.0%** | EN | 33 | 33 | 33 | 800.1 pt | N/A | 0 | **PASS** |
| **4. Partial + Legitimate 0.0%** | BN | 33 | 33 | 33 | 799.8 pt | Yes (`NotoSansBengali`) | 0 | **PASS** |
| **5. Invalid Inputs** | EN | 33 | 33 | 33 | 800.1 pt | N/A | 0 | **PASS** |
| **5. Invalid Inputs** | BN | 33 | 33 | 33 | 799.8 pt | Yes (`NotoSansBengali`) | 0 | **PASS** |
| **6. Long Bengali + 7 Goals** | EN | 40 | 40 | 40 | 800.1 pt | Yes (`NotoSansBengali`) | 0 | **PASS** |
| **6. Long Bengali + 7 Goals** | BN | 40 | 40 | 40 | 799.8 pt | Yes (`NotoSansBengali`) | 0 | **PASS** |
| **7. Missing FP + Mixed Review + XSS** | EN | 29 | 29 | 29 | 800.1 pt | N/A | 0 | **PASS** |
| **7. Missing FP + Mixed Review + XSS** | BN | 29 | 29 | 29 | 799.8 pt | Yes (`NotoSansBengali`) | 0 | **PASS** |

- **A4 Page Geometry**: 100% of pages measure exact ISO A4 (`595.28 × 841.89 pt`).
- **Chart Label Legibility**: All Part III, Part IV (8-axis radar `>= 8.0pt`), Part V, and Part VI chart labels render at `>= 7.5pt–10.2pt` (zero reversion to 3–5pt).
- **Visual Regression**: Full-document PNG contact sheets for `Completed_EN` (33p), `Completed_BN` (33p), `Pending_EN` (29p), and `Pending_BN` (29p) visually inspected with zero overlapping text, zero clipped cards, and clean Bengali conjunct shaping.

---

## 3. Defects Detected & Resolved Locally During P3-G

1. **Scenario 6 Page 4 TOC Overflow (`41 vs 40` pages, `y1=826.4pt`)**: Fixed by folding continuation sub-rows out of Page 4's 2-column visual TOC while preserving all continuation pages 1-to-1 in PDF outline bookmarks. Re-verified: `40/40` pages, `max_y1=800.1pt`.
2. **Page 3 & Page 4 P3-A SVG Caption Scaling (`5.18pt` / `5.36pt`)**: Increased SVG font sizes in `_svg_evidence_architecture_diagram` and `_svg_report_roadmap_6parts` in `illustrations.py`.
3. **Legacy P3-A Test Assertion (`?schema=v3` expected `404`)**: Updated `test_v3_phase3a_security_consent_and_legacy_coexistence` to assert `200` for opt-in `?schema=v3` and `404` for unsupported `?schema=v99_unknown`.
