# CI evidence

Three GitHub Actions workflows are defined in `.github/workflows/`:

- `evidence.yml` (`generate-evidence`, manual dispatch): runs `harness.py` into `logs/harness.log`, reruns it from a clean copy and byte-compares the output (`logs/clean-copy.log`, `logs/clean-copy-check.log`), runs `bash verify_upstream.sh` into `logs/upstream-pin.log`, generates `MANIFEST.sha256`, records a tamper-detection check in `logs/tamper.log`, and commits the logs and manifest.
- `verify.yml` (`verify-evidence`, push and manual dispatch): reruns the harness and byte-compares against `logs/harness.log`, checks `sha256sum -c MANIFEST.sha256`, confirms a tampered copy is rejected, and re-checks the upstream pin. It skips manifest-dependent steps until `MANIFEST.sha256` exists.
- `tamper.yml` (`tamper-abort-expected-failure`, manual dispatch only): appends a line to `harness.py` in the runner checkout, then runs `sha256sum -c MANIFEST.sha256`. This run is expected to fail; the failure is the evidence that tampering is detected. It does not modify the repository.

Hosted run status is whatever the Actions tab shows for each workflow; no run is claimed here beyond what the Actions history records. The committed `logs/` directory and `MANIFEST.sha256` are the outputs of the generate-evidence run that produced them.
