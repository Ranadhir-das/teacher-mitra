# TeacherMitra V3 — Production Deployment Plan

- **Release Target**: TeacherMitra V3 Complete Student Assessment Report (`schema=v3` / `v3_complete`, Edition `v3.2-complete`)
- **Active Branch / Base Commit**: `main` @ `0dfac59a7663de8d4cb06624b3c102c6c6efa26d` (plus uncommitted V3 working tree awaiting release commit approval)
- **Production Infrastructure (Verified from Repository)**:
  - Linux VPS running **Nginx** (`deploy/nginx/teachermitra.conf`) -> **Gunicorn** (`deploy/gunicorn.conf.py`) managed by **systemd** (`deploy/systemd/teachermitra.service`)
  - **PostgreSQL** database (`config/production.py` enforces `django.db.backends.postgresql`)
  - Immutable symlinked release directories (`/srv/teachermitra/current`) with persistent external storage (`/var/lib/teachermitra/{media,private_documents}`)
  - Maintenance-window atomic backup script (`deploy/scripts/backup.sh`)
- **Staging Status**: **Staging was NOT tested** (no staging server credentials or SSH target were authorized/used). All verification was performed in an isolated local Django test environment + 14-PDF synthetic QA suite without production credentials.

---

## 1. Changed-File Inventory (Release Commit Candidate Scope)

### Include in Production Release Commit
- **Modified tracked files**:
  - `requirements.txt` (added `pymupdf==2.0` required by V3 & Bengali V12 PDF outline/metadata processing)
  - `apps/assessments/models.py`, `apps/assessments/forms.py`, `apps/assessments/permissions.py`, `apps/assessments/urls.py`, `apps/assessments/views.py`, `apps/assessments/tests.py`
  - `apps/assessments/services/report_generator.py`, `apps/assessments/services/sheet_generator.py`
  - `templates/assessments/detail.html`, `templates/assessments/review.html`
- **New production modules & assets**:
  - `apps/assessments/migrations/0002_personaldevelopmentgoal_assessmentquestionnaire.py`
  - `apps/assessments/services/branding.py`, `html_report_generator.py` (hardened for Linux Chromium: `chromium-browser`/`google-chrome-stable` discovery, `Path.as_uri()`, `--user-data-dir` inside `PrivateTmp`, `--disable-dev-shm-usage`, `--no-sandbox` on Linux, `timeout=45s`), `questionnaire_scoring.py`, `report_translations.py`, `v3_report_prototype.py`
  - `apps/assessments/services/v3_complete_report/` (`__init__.py`, `context_builder.py`, `styles.py`, `illustrations.py`, `illustrations_p3c_f.py`, `copy_en.py`, `copy_bn.py`, `pages/__init__.py`, `pages/part1_foundation.py`, `pages/part2_biometrics.py`, `pages/part3_study_reflection.py`, `pages/part4_activity_domains.py`, `pages/part5_academic_careers.py`, `pages/part6_action_plan.py`, `pages/part7_governance.py`)
  - `static/fonts/` (`NotoSans-Regular.ttf`, `NotoSans-Bold.ttf`, `NotoSansBengali-Regular.ttf`, `NotoSansBengali-Bold.ttf`)
  - `templates/assessments/consent.html`, `goal_form.html`, `questionnaire.html`

### Exclude from Production Release Commit (Unrelated / Local Dev & QA Artifacts)
- `apps/followups/tests/test_postgres_concurrency.py` (unrelated SQLite skip tweak outside assessments V3 scope)
- `TeacherMitra_Report_TM-A4DF020FF_v12.pdf`, `apps/assessments.zip`, `db.sqlite3`, `.env`, `docs/audits/` (local dev/QA artifacts)

---

## 2. Dependency & Migration Assessment

### Database Migrations
- **Zero new migrations** were added in P3-C through P3-G (`manage.py makemigrations --check --dry-run` -> `No changes detected`).
- Only `assessments.0002_personaldevelopmentgoal_assessmentquestionnaire` must be applied if not already present on the production PostgreSQL database. It is additive-only (`CreateModel` for `PersonalDevelopmentGoal` and `AssessmentQuestionnaire`) with zero destructive column drops.

### Runtime Dependencies Required on Production VPS Before Enabling `?schema=v3`
1. **Python package**: `pymupdf==2.0` — **now explicitly pinned in `requirements.txt`** and verified via `pip check`.
2. **System binary**: Headless **Chromium** (`chromium`, `chromium-browser`, `google-chrome`, or `google-chrome-stable`, or explicit `CHROME_BIN` in `/etc/teachermitra/teachermitra.env`) accessible to the `teachermitra` systemd service user.
3. **Local Fonts**: `static/fonts/NotoSans*.ttf` and `NotoSansBengali*.ttf` included in the release checkout (zero outbound internet required).

---

## 3. Pre-Deployment Backup Procedure (Mandatory Before Cutover)

> **Downtime Notice**: `deploy/scripts/backup.sh` intentionally executes `systemctl stop teachermitra` while dumping PostgreSQL and archiving `/var/lib/teachermitra/{media,private_documents}` to guarantee a consistent, writer-free snapshot. It MUST only be run inside an approved maintenance window (it refuses to run unless `TEACHERMITRA_ALLOW_BACKUP_DOWNTIME=1`).

Execute inside the approved maintenance window as `root`:

```bash
sudo TEACHERMITRA_ALLOW_BACKUP_DOWNTIME=1 /srv/teachermitra/current/deploy/scripts/backup.sh
```
This atomically stops `teachermitra.service`, creates a custom-format PostgreSQL dump (`database.dump`), archives `/var/lib/teachermitra/{media,private_documents}` (`uploads.tar.gz`), records the current release path (`release.txt`), verifies `pg_restore --list` and `tar -tzf`, writes `SHA256SUMS`, and restarts the service.

---

## 4. Controlled Deployment & Opt-In V3 Activation Procedure

1. **Create Release Checkout**: Clone/extract the approved commit into `/srv/teachermitra/releases/<RELEASE_ID>`.
2. **Build Virtualenv**: Install `requirements-production.txt` + `PyMuPDF`, and verify `chromium --version` as user `teachermitra`.
3. **Run Migrations & Static Collection** (as `teachermitra` with `/etc/teachermitra/teachermitra.env`):
   ```bash
   python manage.py check --deploy
   python manage.py migrate --noinput
   python manage.py collectstatic --noinput
   ```
4. **Atomic Symlink Switch & Restart**:
   ```bash
   ln -sfn /srv/teachermitra/releases/<RELEASE_ID> /srv/teachermitra/current
   sudo systemctl restart teachermitra
   ```
5. **Opt-In V3 Rollout Strategy (Default Preserved)**:
   - Default PDF generation (`POST /assessments/<ref>/report/generate/` and `GET /assessments/<ref>/report/<ver>/download/`) **continues to serve legacy V2/V12** unchanged.
   - Authorized staff can preview and validate V3 per-assessment via explicit query parameter:
     - English Complete V3: `?lang=en&schema=v3`
     - Bengali Complete V3: `?lang=bn&schema=v3`
     - V3.2 Prototype: `?lang=en&schema=v3_prototype`
   - Do **not** promote `v3` to the default generator until production staff complete pilot verification and separate release approval is granted.

---

## 5. Post-Deployment Health Checks

1. `sudo systemctl is-active teachermitra` returns `active`.
2. Legacy report download (`GET /assessments/<ref>/report/<ver>/download/?lang=en`) returns `200 OK` (`application/pdf`) and matches historical output.
3. Opt-in V3 download (`?lang=en&schema=v3` and `?lang=bn&schema=v3`) returns `200 OK` (`application/pdf`, `>= 29–33` pages) for a consented assessment.
4. Unauthorized partner or revoked-consent request to `?schema=v3` returns `404 Not Found`.
5. `sudo journalctl -u teachermitra -n 100 --no-pager` shows zero unhandled exceptions or leaked secrets.
