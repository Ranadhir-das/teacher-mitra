# TeacherMitra V3 — Rollback Plan

- **Target Environment**: Linux VPS (Nginx + systemd + Gunicorn + PostgreSQL, symlinked releases at `/srv/teachermitra/current`)
- **Schema Risk Level**: **LOW** (V3 Complete Report adds **zero new database migrations** beyond already-applied `assessments.0002_personaldevelopmentgoal_assessmentquestionnaire`, and is deployed as an **explicit opt-in `?schema=v3`** parameter—default report generation remains unchanged).

---

## 1. Trigger Conditions for Immediate Rollback

Initiate rollback if any of the following occur after deployment:
1. Default report generation (`v2`/`v12`) or historical PDF downloads fail or return HTTP 500.
2. `?schema=v3` triggers Gunicorn worker OOM / Chromium process leaks or degrades overall server responsiveness.
3. Any permission, consent-gate, or tenant-isolation regression is observed.
4. `teachermitra.service` fails health/readiness checks after release switch.

---

## 2. Fast Code-Only Rollback (Zero Data Loss, < 60 Seconds)

Because TeacherMitra V3 Complete Report introduces **no new database migrations** (assuming `0002` is already applied), rolling back to the previous immutable release checkout is instantaneous:

```bash
# 1. Identify previous release recorded during pre-deploy backup
PREV_RELEASE=$(cat /var/backups/teachermitra/<BACKUP_STAMP>/release.txt)
echo "Rolling back to: $PREV_RELEASE"

# 2. Atomically switch the /srv/teachermitra/current symlink back
ln -sfn "$PREV_RELEASE" /srv/teachermitra/current

# 3. Restart the Gunicorn systemd service
sudo systemctl restart teachermitra

# 4. Verify service health and HTTP status
sudo systemctl is-active --quiet teachermitra && echo "Service active"
curl -fsS -I https://teachermitra.com/ | head -n 5
```

---

## 3. Feature-Level Opt-In Disable (Without Full Release Rollback)

If only `?schema=v3` experiences a Chromium/PyMuPDF issue while the rest of the release is healthy, operators can either:
- Revert the 9-line opt-in allowlist in `apps/assessments/views.py` (`report_download`) and `apps/assessments/services/report_generator.py`, OR
- Switch `/srv/teachermitra/current` back to `$PREV_RELEASE` (preferred for immutable release discipline).

---

## 4. Full Database + Storage Restore (Only If Schema/Data Restore Is Explicitly Approved)

> **Migration 0002 Compatibility Note**: `assessments.0002_personaldevelopmentgoal_assessmentquestionnaire` is strictly additive (`CreateModel` for `PersonalDevelopmentGoal` and `AssessmentQuestionnaire`). A code-only rollback to a pre-0002 release is **schema-compatible** (older code ignores the two new tables without error). Only perform a full database restore if explicitly approved, and always rehearse into a disposable database first (`docs/DEPLOYMENT.md` § Restore rehearsal — never run `pg_restore --clean` blindly against a live database):

```bash
# 1. Verify backup checksums and archive listings first
cd /var/backups/teachermitra/<BACKUP_STAMP>
sha256sum -c SHA256SUMS
pg_restore --list database.dump >/dev/null
tar -tzf uploads.tar.gz >/dev/null

# 2. Restore into a NEW disposable PostgreSQL DB & isolated directory first
export PGSERVICEFILE=/etc/teachermitra/pg_service.conf
export PGPASSFILE=/etc/teachermitra/pgpass
pg_restore --no-owner --no-acl --exit-on-error --dbname=service=teachermitra-restore database.dump
mkdir -p /var/lib/teachermitra-restore
tar -C /var/lib/teachermitra-restore -xzf uploads.tar.gz

# 3. After verifying row counts and file integrity, obtain explicit cutover approval
#    before stopping teachermitra.service and switching to the restored DB/storage.
```

---

## 5. Post-Rollback Verification

1. `sudo systemctl status teachermitra --no-pager` shows `active (running)`.
2. `sudo journalctl -u teachermitra -n 50 --no-pager` shows zero tracebacks.
3. Verify existing historical PDF report download works for an authorized user and returns `404` for unauthorized/revoked-consent requests.
4. Confirm no lingering headless `chromium` processes remain (`pgrep -af chromium || true`).
