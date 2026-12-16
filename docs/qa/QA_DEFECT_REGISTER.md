# UG-SafeTrack — Independent QA Defect Register

- Assignment: UGST-QA-STAGE0-RECONCILIATION-004
- Reviewed PR: #9
- Reviewed head: 8156122dad41a4dc278ba7feac24ccefdf1b67b0
- Review date: 16 December 2026
- Ownership: GPT-02 identifies defects; GPT-01 owns implementation files and corrections

## Severity definitions

- BLOCKER: prevents safe continuation or invalidates a required project gate.
- CRITICAL: serious correctness, security, or data-integrity issue.
- HIGH: important functionality or verification failure.
- MEDIUM: meaningful quality, documentation accuracy, or maintainability issue.
- LOW: minor documentation or clarity issue.

## Active defects

### D-001 — Final PR #9 head and CI evidence are missing from the validation report

- Severity: MEDIUM
- Status: OPEN
- Related requirement: QA01-19 — accuracy of docs/STAGE0_VALIDATION_REPORT.md
- File and location: docs/STAGE0_VALIDATION_REPORT.md, lines 147-153, 205-216 at reviewed SHA 8156122dad41a4dc278ba7feac24ccefdf1b67b0
- Reproduction:
  1. Open the validation report at the reviewed SHA.
  2. Inspect section 9 and section 11.
  3. Compare the recorded commit/run with PR #9 metadata and GitHub Actions run 49730638642.
  4. Inspect section 3 PR map and final handoff wording.
- Expected behavior: Report identifies PR #9 as OPEN — DRAFT — NOT MERGED, records base branch/SHA and head branch/SHA, records final head 8156122dad41a4dc278ba7feac24ccefdf1b67b0 and run #49730638642, identifies initial commit/run separately, and states that GPT-02 has now inspected the final head.
- Actual behavior: Section 9 records only initial commit 6f28a8de8a5f8b2e64d974e067e84ae5cab8472d and run #49730451117. The final head/run pair is absent. The PR map has no PR #9 row. The closing text still says GPT-02 must inspect the final PR head after CI becomes available.
- Evidence:
  - PR #9: https://github.com/its-reinold/UG-SafeTrack/pull/9
  - Final Actions run: https://github.com/its-reinold/UG-SafeTrack/actions/runs/49730638642
  - Run metadata head_sha: 8156122dad41a4dc278ba7feac24ccefdf1b67b0
  - Initial Actions run: https://github.com/its-reinold/UG-SafeTrack/actions/runs/49730451117
- Technical impact: Stage 0 evidence is not fully traceable from the validation report; reviewers may rely on an older CI run or misunderstand the current PR state.
- Required corrective action: GPT-01 updates docs/STAGE0_VALIDATION_REPORT.md on its implementation branch to record final PR metadata, exact final SHA/run, both CI runs, and current QA handoff state. GPT-02 must not edit or overwrite that GPT-01-owned file.
- Responsible agent: GPT-01.
- Retest requirement: Re-fetch the corrected report at the new PR head; verify the final head/run pair and PR state against GitHub metadata.
- Retest status: NOT RETESTED — correction is outstanding.

### D-002 — JsonFormatter leaks top-level sensitive LogRecord extra fields

- Severity: CRITICAL
- Status: OPEN
- Related requirement: QA-05 — structured logging must redact credentials and sensitive fields before serialization
- File and location: backend/app/core/logging.py, JsonFormatter.format(), extra-field serialization loop at the reviewed baseline SHA
- Reproduction:
  1. Create a LogRecord with extra={"password": "synthetic-extra-password"}.
  2. Format it with the PR #9 baseline JsonFormatter.
  3. Inspect the returned JSON string.
- Expected behavior: every sensitive extra key and its value are redacted before serialization; the synthetic marker must not appear in output.
- Actual behavior: the formatter iterates record.__dict__, passes only the value to redact_sensitive_data(item), and then stores it under the key. For a top-level password field whose value is a string, the key is never checked and the raw value is emitted in JSON.
- Evidence:
  - Baseline source: backend/app/core/logging.py at 8156122dad41a4dc278ba7feac24ccefdf1b67b0.
  - First independent QA run: [#49853081725](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49853081725); the synthetic regression test failed with actual value synthetic-extra-password.
  - Follow-up QA run: [#49853600710](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49853600710); the regression test is retained as a strict expected failure (XFAIL) on the unmodified PR #9 baseline.
  - Candidate remediation: PR #7 branch fix/qa-00-005-secret-redaction at 303dbc5c16b44f08f5be86eead9b5a4b4a56cab4 uses key-aware recursive redaction. Separate PR #8 run [#49721661527](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49721661527) passed the required structured-secret regression tests on that candidate branch.
- Technical impact: credentials or tokens supplied in top-level logging extra fields can be written in clear text to the configured log stream. This defeats the documented redaction guarantee for callers using structured logging.
- Required corrective action: GPT-01 must integrate or formally reconcile the candidate logger correction into the implementation line and provide a new exact commit for retest. GPT-02 must not modify production logging code in this QA branch.
- Responsible agent: GPT-01.
- Retest requirement: run the top-level and nested sensitive-field matrix against the corrected exact commit; the strict xfail must become XPASS (which intentionally fails until the marker is removed) and then be converted to a normal passing regression test after source correction is verified.
- Retest status: OPEN — candidate correction exists in separate Draft PR #7/PR #8 stream; not integrated into PR #9 baseline.
## Defect count

| Severity | Open | Closed |
|---|---:|---:|
| BLOCKER | 0 | 0 |
| CRITICAL | 1 | 0 |
| HIGH | 0 | 0 |
| MEDIUM | 1 | 0 |
| LOW | 0 | 0 |
| Total | 2 | 0 |

## Scope notes

- D-002 is an inherited platform logging defect in the exact reviewed baseline; it is not introduced by PR #9's three-file diff. The direct README/.dockerignore change set remains statically scoped as expected.
- DC-01 through DC-09 are architecture/documentation consistency findings and are recorded in docs/qa/DESIGN_CONSISTENCY_FINDINGS.md; they are not silently changed into PR #9 implementation defects.
- Independent local pytest/Ruff/mypy/Docker execution is blocked by the current execution environment and is recorded separately.