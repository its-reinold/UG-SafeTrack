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

## Historical findings from the previous PR #9 baseline (superseded by G02-A reassessment)

### D-001 — Final PR #9 head and CI evidence are missing from the validation report

- Severity: MEDIUM
- Status: CLOSED for frozen Stage 0 Wave 2 integration SHA `1b17d5173879f0adb34ebde404c04ee044847bf6`; historical OPEN finding against prior PR #9 reviewed baseline `8156122dad41a4dc278ba7feac24ccefdf1b67b0`.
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
- Retest status: CLOSED by G02-A reassessment; see `docs/qa/G02-A_WAVE3_RETEST_REPORT.md`.

### D-002 — JsonFormatter leaks top-level sensitive LogRecord extra fields

- Severity: CRITICAL
- Status: CLOSED for frozen Stage 0 Wave 2 integration SHA `1b17d5173879f0adb34ebde404c04ee044847bf6`; historical OPEN finding against prior PR #9 reviewed baseline `8156122dad41a4dc278ba7feac24ccefdf1b67b0`.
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
- Retest status: CLOSED by G02-A reassessment on the integrated implementation; see `docs/qa/G02-A_WAVE3_RETEST_REPORT.md`.
## Historical defect count before G02-A reassessment (not current)

The table below is the historical snapshot from the prior PR #9 review. Current G02-A status is recorded in the reassessment section below.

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

---

## G02-A reassessment — frozen Stage 0 Wave 2 integration

- Assessment date: 17 December 2026
- Integration PR: [#19](https://github.com/its-reinold/UG-SafeTrack/pull/19)
- Frozen source branch/SHA: `integration/stage0-wave2` / `1b17d5173879f0adb34ebde404c04ee044847bf6`
- Canonical base: `chore/stage-0-governance-and-docs` / `06d5e8b6fe319e66ce57d22e5b67dc7c8a3f93bc`
- Independent QA branch: `qa/gpt02-wave3-retest`
- QA execution head: `06b1d4069b177e3930a9395ea48bd9a78a9b79e6`
- Draft QA PR: [#21](https://github.com/its-reinold/UG-SafeTrack/pull/21)
- Exact-head independent CI:
  - Push run [#50019525293](https://github.com/its-reinold/UG-SafeTrack/actions/runs/50019525293) — SUCCESS, all 5 jobs SUCCESS, head `06b1d4069b177e3930a9395ea48bd9a78a9b79e6`.
  - Draft PR run [#50019537624](https://github.com/its-reinold/UG-SafeTrack/actions/runs/50019537624) — SUCCESS, all 5 jobs SUCCESS, same exact head.
- Both runs use the independent GPT-02 workflow, not GPT-01's integration workflows.

### D-001 — validation evidence/documentation traceability

- Severity: MEDIUM
- Current verdict: CLOSED for frozen integration SHA `1b17d5173879f0adb34ebde404c04ee044847bf6`.
- Reproduction / verification:
  1. Inspect `docs/STAGE0_VALIDATION_REPORT.md` at frozen SHA `1b17d5173879f0adb34ebde404c04ee044847bf6`, section 9.1.
  2. Fetch PR #9 metadata and compare its exact head/base/state with the recorded values.
  3. Fetch Actions run #49730638642 and verify its `head_sha`, event, conclusion, and job results.
  4. Compare PR #19 body, PR #19 metadata, and both PR #19 integration CI runs.
- Expected: the report identifies PR #9's final head and final report-refresh CI separately from the initial run; PR #19 metadata and exact-head workflow references agree.
- Actual: `docs/STAGE0_VALIDATION_REPORT.md` at frozen SHA has file blob `67bc5212dba8a0c0337c40d5783b2d8ef1f569e9`; section 9.1 records PR #9 head `8156122dad41a4dc278ba7feac24ccefdf1b67b0` and final report-refresh run #49730638642. PR #9 metadata is OPEN / DRAFT / NOT MERGED, with matching head/base. Run #49730638642 is SUCCESS on that exact PR #9 head. PR #19 metadata is OPEN / DRAFT / NOT MERGED, head `1b17d5173879f0adb34ebde404c04ee044847bf6`, base `06d5e8b6fe319e66ce57d22e5b67dc7c8a3f93bc`; its PR body cites Platform CI #49967207606 and Security CI #49967207623, both verified SUCCESS on the same exact integration SHA.
- Evidence:
  - [PR #9](https://github.com/its-reinold/UG-SafeTrack/pull/9)
  - [PR #9 final report-refresh CI #49730638642](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49730638642)
  - [PR #19](https://github.com/its-reinold/UG-SafeTrack/pull/19)
  - [Platform Foundation CI #49967207606](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49967207606)
  - [Security CI #49967207623](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49967207623)
- Defect conclusion: CLOSED. The historical discrepancy was present in the earlier QA register snapshot but is corrected in the frozen integrated validation report and is consistent with the exact PR/CI metadata.

### D-002 — top-level structured logging redaction

- Severity: CRITICAL
- Current verdict: CLOSED for frozen integration SHA `1b17d5173879f0adb34ebde404c04ee044847bf6`.
- Reproduction command: `bash scripts/qa/run_independent_suite.sh` from the independent workflow's SQLite job; the same suite also runs against PostgreSQL 17.
- Expected: sensitive values supplied as top-level LogRecord extra fields and nested values are not emitted as plaintext; serialized JSON retains the sensitive key with value `[REDACTED]`.
- Actual: tests in `tests/test_logging_redaction.py` and `tests/qa/test_logging_security_contracts.py` assert top-level `password` and `access_token` are `[REDACTED]`, synthetic plaintext is absent from serialized JSON, nested `api_key`/password/access-token fields are redacted, and supported authorization/credential/DSN/database-URL text patterns are sanitized. The full SQLite unit/contract suite passed `85 passed, 3 deselected`; PostgreSQL-backed complete suite passed `88 passed` on the same QA execution head.
- Evidence:
  - [Independent push run #50019525293](https://github.com/its-reinold/UG-SafeTrack/actions/runs/50019525293) — Unit and PostgreSQL job SUCCESS.
  - [Independent Draft PR run #50019537624](https://github.com/its-reinold/UG-SafeTrack/actions/runs/50019537624) — all jobs SUCCESS.
  - Test source at integration SHA: `tests/test_logging_redaction.py`; QA overlay test at QA head: `tests/qa/test_logging_security_contracts.py`.
- Defect conclusion: CLOSED for the frozen integration SHA. This is independent test evidence, not a claim of security certification.

### DC-01 — liveness/readiness documentation and 503 behavior

- Severity: MEDIUM
- Current verdict: CLOSED for frozen integration SHA `1b17d5173879f0adb34ebde404c04ee044847bf6`.
- Reproduction command: `bash scripts/qa/run_independent_suite.sh`; readiness regression case is `tests/qa/test_health_readiness_contracts.py::test_readiness_maps_operational_connection_failure_to_safe_503`.
- Expected: `GET /health` is process liveness and has no database dependency; `GET /ready` checks the configured database and returns safe HTTP 503 / `DATABASE_UNAVAILABLE` when that dependency fails.
- Actual: `docs/ARCHITECTURE.md` lines 31–34 document the separation and safe response. The liveness contract test proves no DB session is requested; the readiness failure test asserts status 503, error code `DATABASE_UNAVAILABLE`, and generic message `Database is not ready.`. Docker Compose smoke on the final QA head observed `GET /health -> {status: ok}` and PostgreSQL-backed `GET /ready -> {status: ready, dependencies: {database: ok}}`.
- Evidence:
  - [Independent push run #50019525293](https://github.com/its-reinold/UG-SafeTrack/actions/runs/50019525293), Unit and Docker jobs SUCCESS.
  - [Independent Draft PR run #50019537624](https://github.com/its-reinold/UG-SafeTrack/actions/runs/50019537624).
  - Source: `docs/ARCHITECTURE.md`, `tests/qa/test_health_readiness_contracts.py`.
- Defect conclusion: CLOSED.

### DC-02 — accepted/rejected checkpoint reference wording

- Severity: HIGH
- Current verdict: BLOCKED / NOT_VERIFIED pending Project Owner decision and specification reconciliation.
- Reproduction / verification:
  1. Inspect `docs/ERD.md` at frozen SHA `1b17d5173879f0adb34ebde404c04ee044847bf6`, ACCESS_EVENTS definition and section 4 item 2.
  2. Compare with `docs/SPEC.md` A06 and the logical-model scope statement.
- Expected per the G02-A QA matrix: ACCEPTED access events require a registered checkpoint; REJECTED attempts may retain `submitted_checkpoint_code` while unresolved `checkpoint_id` is NULL.
- Actual: `docs/ERD.md` defines `checkpoint_id` as nullable for unresolved checkpoints and says rejected/unresolved references may be NULL (lines 79, 132), but section 4 item 2 states without qualification that an access event must reference a registered checkpoint (line 160). `docs/SPEC.md` A06 requires retaining rejected unknown attempts, and the same document says the 12-table business model remains logical only; Stage 0 creates no business tables, migrations, or physical column constraints.
- Evidence: frozen source `docs/ERD.md` blob `0f37bab88b14c369938a8bdc40f0ff1633cc5b8f`; `docs/SPEC.md` blob `9915591e2386541b6907562032a792c3521c60f7`; independent run [#50019525293](https://github.com/its-reinold/UG-SafeTrack/actions/runs/50019525293) confirms there is no business schema/test to execute in this Stage 0 baseline.
- Defect conclusion: BLOCKED / NOT_VERIFIED. Do not infer acceptance of a physical schema or implement a business constraint. Project Owner / Engineering Manager must reconcile the ERD wording with A06 before access-event migration and endpoint tests.

### G02-A residual coverage and scope

- Request correlation: tests cover supplied/generated IDs, response correlation headers, concurrent request-ID isolation, malformed non-ASCII input, and exact single `X-Request-ID` response-header list assertions. The suite does not explicitly inject two duplicate inbound `X-Request-ID` request headers; this remains a narrow coverage gap, not a passing assertion.
- PostgreSQL scope: PostgreSQL 17 is actually used. Three PostgreSQL-specific tests execute: connection/version, transactional rollback, and absence of Stage 0 business tables. This does not exercise unapproved business migrations or access-event logic.
- ADR-0001..ADR-0009 and OD-01..OD-09 remain PROPOSED / unresolved.
- No access-event API, business ORM, migration, authentication/RBAC, or production implementation was created or changed.
- No operational mine data, personal data, or real credentials were used.
- No local workstation test was run; all PASS evidence above is from GitHub-hosted runners.
- G02-B and G02-C are NOT RUN: their dependency gates (G01-B final SHA and G01-A documentation handoff respectively) have not been delivered in this execution.

### Current G02-A defect summary

| ID | Severity | Verdict |
|---|---|---|
| D-001 | MEDIUM | CLOSED |
| D-002 | CRITICAL | CLOSED |
| DC-01 | MEDIUM | CLOSED |
| DC-02 | HIGH | BLOCKED / NOT_VERIFIED |

G02-A's exact-head independent CI completion is supported by both run #50019525293 and PR run #50019537624 on QA head `06b1d4069b177e3930a9395ea48bd9a78a9b79e6`. See the full report `docs/qa/G02-A_WAVE3_RETEST_REPORT.md`.
