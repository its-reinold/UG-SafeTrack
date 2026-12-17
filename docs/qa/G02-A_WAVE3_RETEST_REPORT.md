# G02-A — Independent QA Retest Report
## UG-SafeTrack / Stage 0 Wave 2

**Agent:** GPT-02 — Independent QA and Test Design Engineer  
**Task:** G02-A / P0  
**Status:** SELESAI  
**Assessment date:** 17 December 2026

## 1. Identity and governance

| Item | Verified value |
|---|---|
| Repository | `its-reinold/UG-SafeTrack` |
| Integration PR | [#19](https://github.com/its-reinold/UG-SafeTrack/pull/19) |
| Frozen integration branch | `integration/stage0-wave2` |
| Frozen integration SHA | `1b17d5173879f0adb34ebde404c04ee044847bf6` |
| Canonical base branch | `chore/stage-0-governance-and-docs` |
| Canonical base SHA | `06d5e8b6fe319e66ce57d22e5b67dc7c8a3f93bc` |
| QA branch | `qa/gpt02-wave3-retest` |
| QA initial SHA | `1b17d5173879f0adb34ebde404c04ee044847bf6` |
| QA final tested SHA | `06b1d4069b177e3930a9395ea48bd9a78a9b79e6` |
| Draft QA PR | [#21](https://github.com/its-reinold/UG-SafeTrack/pull/21) |
| PR #21 base | frozen integration SHA `1b17d5173879f0adb34ebde404c04ee044847bf6` |

PR #19 was re-fetched immediately before the final QA documentation commit. It remained OPEN / DRAFT / NOT MERGED at the exact frozen integration SHA and canonical base SHA shown above. The QA branch was created directly from the frozen integration SHA, not from PR #10 or PR #16. PR #21 compare reports 9 commits ahead, 0 behind; merge-base is exactly the frozen integration SHA. Its 23 changed files are confined to QA-owned paths and the permitted pytest marker/dependency/workflow configuration.

PR #21 remains OPEN / DRAFT / NOT MERGED. No merge, force-push, history rewrite, production source change, production documentation change, branch deletion, or repository setting change was performed.

## 2. QA overlay and file ownership

The overlay was reapplied from PR #16 exact source head `c70e5d27c59d4a35dcf524f1e574aea3bdd41e4b`. Only authorized QA assets were copied/reapplied. The F6 assertion correction and historical report remain preserved.

Changed paths (23):

- `.github/workflows/gpt02-independent-qa.yml`
- `docs/qa/DESIGN_CONSISTENCY_FINDINGS.md`
- `docs/qa/G02-1_F6_ASSERTION_CORRECTION_REPORT.md`
- `docs/qa/OPEN_DECISIONS_REGISTER.md`
- `docs/qa/PHASE03_READINESS_GATE.md`
- `docs/qa/QA_DEFECT_REGISTER.md`
- `docs/qa/STAGE0_INDEPENDENT_QA_REPORT.md`
- `docs/qa/STAGE0_QA_ACCEPTANCE_MATRIX.md`
- `pytest.ini`
- `requirements-qa.txt`
- `scripts/qa/check_actions_pinned.py`
- `scripts/qa/run_independent_suite.sh`
- `scripts/qa/verify_bandit_detection.py`
- `scripts/qa/verify_platform_runtime.sh`
- `scripts/qa/verify_test_environment.py`
- `tests/qa/__init__.py`
- `tests/qa/client.py`
- `tests/qa/conftest.py`
- `tests/qa/test_configuration_contracts.py`
- `tests/qa/test_health_readiness_contracts.py`
- `tests/qa/test_logging_security_contracts.py`
- `tests/qa/test_postgres_integration.py`
- `tests/qa/test_request_context_contracts.py`

No `backend/app/**` or production documentation was changed. PostgreSQL test marker registration was added in `pytest.ini`; PostgreSQL 17 is explicitly asserted from the live database server, and PostgreSQL-marked tests are collected/executed in their own step.

## 3. Exact-head independent CI evidence

Two independent workflow runs completed SUCCESS on identical QA head SHA `06b1d4069b177e3930a9395ea48bd9a78a9b79e6`:

- Push workflow [#50019525293](https://github.com/its-reinold/UG-SafeTrack/actions/runs/50019525293) — run conclusion SUCCESS; 5/5 jobs SUCCESS.
- Draft PR workflow [#50019537624](https://github.com/its-reinold/UG-SafeTrack/actions/runs/50019537624) — run conclusion SUCCESS; 5/5 jobs SUCCESS.

Run #50019525293 job conclusions:

| Job | Job ID | Conclusion |
|---|---:|---|
| QA static checks and workflow integrity | 154189131995 | SUCCESS |
| QA unit and contract tests (SQLite) | 154189132251 | SUCCESS |
| QA PostgreSQL 17 integration suite | 154189132162 | SUCCESS |
| QA security scanners and synthetic detection fixtures | 154189132080 | SUCCESS |
| QA Docker Compose runtime and hardening smoke | 154189131800 | SUCCESS |

The results are GPT-02's independent GitHub Actions execution, not inferred from GPT-01's developer CI. The PR-triggered run repeats the same five jobs on the same exact head.

## 4. Commands and actual output

### Unit and contract suite (SQLite)

Command executed by the workflow:

```bash
bash scripts/qa/run_independent_suite.sh
```

Actual output: `85 passed, 3 deselected in 1.63s`.

The suite includes integration baseline tests and the QA overlay. Logging coverage includes top-level sensitive extra fields, nested sensitive values, supported credential text patterns, and safe exception metadata. Request-context tests include supplied/generated IDs, error correlation, concurrent request-ID isolation, and malformed non-ASCII header input.

### PostgreSQL 17

Commands executed:

```bash
python scripts/qa/verify_test_environment.py --expected-dialect postgresql
pytest --collect-only -q -m postgres
pytest -vv -m postgres
bash scripts/qa/run_independent_suite.sh
```

Actual database evidence:

- Server: `PostgreSQL 17.12`
- `server_version_num=170012`
- The version assertion checks `170000 <= server_version_num < 180000`.
- Collection: 88 total / 85 deselected / 3 PostgreSQL-marked selected.
- Explicit PostgreSQL tests:
  - `test_database_engine_connects_to_postgresql_service` — PASSED
  - `test_database_transactions_rollback_real_postgresql_changes` — PASSED
  - `test_stage0_database_does_not_contain_business_tables` — PASSED
- Explicit marker run output: `3 passed, 85 deselected in 0.48s`.
- Full suite against PostgreSQL: `88 passed in 1.18s`.

This verifies an actual PostgreSQL 17 connection, transaction rollback behavior, and Stage 0's absence of unapproved business tables. It does not test business migrations or access-event endpoint behavior because those are not part of the approved Stage 0 integration baseline.

### Static checks

Commands and actual output:

```bash
python -m ruff format --check backend tests scripts
# 35 files already formatted

python -m ruff check backend tests scripts
# All checks passed!

python -m mypy backend/app
# Success: no issues found in 10 source files

python scripts/qa/check_actions_pinned.py
# PASS: 23 action reference(s) use full commit SHAs.
```

No Ruff or mypy configuration was loosened to obtain these results.

### Security scanners and synthetic fixtures

Workflow commands included:

```bash
python scripts/security/validate_fixtures.py gitleaks
python scripts/security/run_gitleaks.py
python scripts/security/validate_fixtures.py pip-audit
python scripts/security/run_pip_audit.py
python scripts/security/validate_fixtures.py bandit
python scripts/qa/verify_bandit_detection.py
python scripts/security/run_bandit.py
python scripts/security/validate_fixtures.py gitignore
```

Actual scanner results:

- Gitleaks **8.30.1**: selected history range scanned without findings; clean, synthetic detection, redaction, removed-secret history, integration-push history, incomplete-range rejection, and exception-policy fixtures passed.
- pip-audit **2.10.1**: runtime/development dependency graph reported no known advisories; the clean control and vulnerable `urllib3` fixture behaved as expected.
- Bandit **1.9.4**: synthetic B602 was detected; clean Python fixture passed; `backend/app` and `backend/migrations` passed the configured Medium/Medium+ gate.
- Git ignore fixture: `.env` and `.env.*` are ignored while `.env.example` remains stageable.

These results are scanner and fixture evidence for this CI revision, not a security certification and not evidence about operating-system/container packages outside the configured scanner scope.

### Docker Compose runtime

Actual output:

- Backend container UID 999 — non-root.
- Backend host bind — `127.0.0.1:18080`.
- PostgreSQL host bind — `127.0.0.1:15432`.
- `GET /health` — `{"status":"ok"}`.
- PostgreSQL-backed `GET /ready` — `{"status":"ready","dependencies":{"database":"ok"}}`.
- The disposable Compose stack was stopped and removed by the workflow's teardown step.

## 5. Defect verdicts

| ID | Severity | Verdict | Basis |
|---|---|---|---|
| D-001 | MEDIUM | CLOSED | Validation report section 9.1 matches PR #9 final SHA/run; PR #19 metadata and its two exact-head CI references also match. |
| D-002 | CRITICAL | CLOSED | Top-level password/access_token and nested/serialized redaction assertions pass in the independent suite on the frozen integration source. |
| DC-01 | MEDIUM | CLOSED | Architecture text correctly separates liveness/readiness; tests assert liveness without DB and safe database-readiness HTTP 503. |
| DC-02 | HIGH | BLOCKED / NOT_VERIFIED | ERD wording still conflicts about unresolved rejected checkpoint references; no approved physical business schema or migration exists. |

### D-001 — CLOSED

Frozen-source validation report `docs/STAGE0_VALIDATION_REPORT.md` has blob SHA `67bc5212dba8a0c0337c40d5783b2d8ef1f569e9`. Section 9.1 records PR #9 final head `8156122dad41a4dc278ba7feac24ccefdf1b67b0` and [run #49730638642](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49730638642). PR #9 is OPEN / DRAFT / NOT MERGED and metadata matches the recorded SHA. PR #19 body and metadata match integration head `1b17d517...`, base `06d5e8b...`, and exact-head successful [Platform CI #49967207606](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49967207606) / [Security CI #49967207623](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49967207623).

Reproduction: compare PR metadata, `docs/STAGE0_VALIDATION_REPORT.md` section 9.1, and the run metadata `head_sha`/conclusion for #49730638642, #49967207606, and #49967207623.

### D-002 — CLOSED

The integration baseline test `tests/test_logging_redaction.py` and QA overlay `tests/qa/test_logging_security_contracts.py` assert that top-level `password` and `access_token` values are `[REDACTED]`, that the corresponding synthetic plaintext does not survive JSON serialization, and that nested sensitive fields and supported credential/database URL text are redacted.

Reproduction: `bash scripts/qa/run_independent_suite.sh`; actual result from exact-head independent run #50019525293 is `85 passed, 3 deselected` on SQLite and `88 passed` on PostgreSQL 17.

### DC-01 — CLOSED

`docs/ARCHITECTURE.md` lines 31–34 document `GET /health` as database-independent liveness and `GET /ready` as database readiness with safe HTTP 503 / `DATABASE_UNAVAILABLE`. `tests/qa/test_health_readiness_contracts.py` covers liveness without a database session and database operational failure mapped to generic 503.

Reproduction: `bash scripts/qa/run_independent_suite.sh`; additionally inspect the Docker job log in #50019525293 for the live endpoint responses.

### DC-02 — BLOCKED / NOT_VERIFIED

`docs/ERD.md` allows `checkpoint_id` to be NULL for unresolved rejected scans and retains `submitted_checkpoint_code`, but section 4 item 2 says unqualifiedly that every access event must reference a registered checkpoint. `docs/SPEC.md` A06 says rejected unknown attempts must be retained, while its Stage 0 scope says the 12-table model is logical only and no business tables are created.

Expected policy for future QA is: ACCEPTED requires a registered checkpoint; REJECTED may retain the submitted checkpoint code with `checkpoint_id = NULL`. However, the documentation is inconsistent and no physical schema/API exists in this baseline. Do not implement or test business behavior until the Project Owner has approved the reconciliation.

## 6. Additional coverage notes and residual risks

- Request ID tests cover supplied/generated IDs, correlation in error/success responses, concurrent isolation, malformed non-ASCII header input, and an exact single response `X-Request-ID` header-list assertion. The suite does not explicitly inject multiple duplicate inbound `X-Request-ID` request headers; this remains a narrow test-coverage gap.
- Readiness 503 is tested with a controlled simulated SQLAlchemy operational failure; the Compose smoke separately confirms a healthy real PostgreSQL readiness response. No production PostgreSQL outage was induced.
- No access-event business endpoint, business ORM, business migrations, RBAC, or simulator implementation exists in the frozen Stage 0 source. No such feature was added.
- No local workstation tests were run; all PASS evidence is from GitHub-hosted runners.
- ADR-0001 through ADR-0009 and OD-01 through OD-09 remain PROPOSED / unresolved.
- G02-B NOT_RUN because G01-B has not supplied a final PR #19 SHA.
- G02-C NOT_RUN because the G01-A documentation handoff has not been supplied.

## 7. Required Owner / Manager decisions

1. Reconcile the wording in `docs/ERD.md` section 4 item 2 with A06: accepted scans require a registered checkpoint; rejected unresolved scans can persist the submitted code with NULL `checkpoint_id`.
2. Confirm the owner-approved logical/physical interpretation before access-event schema migration and business endpoint tests.
3. Keep ADR/OD items unresolved until individually approved.
4. Consider adding an explicit test with duplicated inbound `X-Request-ID` raw headers if duplicate-input semantics are intended to be enforced.

## 8. Final G02-A status

**SELESAI** — the independent QA overlay and workflow run completed on the exact frozen integration source SHA plus QA overlay. Both push and Draft PR workflows passed all five jobs on exact QA head `06b1d4069b177e3930a9395ea48bd9a78a9b79e6`. D-001, D-002, and DC-01 are CLOSED; DC-02 is explicitly BLOCKED / NOT_VERIFIED pending specification reconciliation and Owner approval. No production source or production documentation was changed.
