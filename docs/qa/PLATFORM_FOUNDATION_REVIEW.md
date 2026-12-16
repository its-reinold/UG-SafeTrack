# GPT 02 Independent QA — Platform Foundation 00.1

**QA verdict: FAIL — NOT ACCEPTED**  
**Tested QA harness commit:** `792bb202ddfd462b1bed8e1f1600329944fcc4a2`  
**Application implementation commit under test:** `074ac63f41bfd30e799a02c115af096cd2843ad5`  
**QA branch:** `test/qa-platform-foundation-00-1`  
**QA PR:** #6 — Draft  
**Implementation PR:** #5 — merged only into `chore/stage-0-governance-and-docs`; not into `main`  
**QA authority:** GPT 02 — independent verification

## 1. Verification boundary

No GPT01 fix commit or replacement implementation PR was present in the repository at the time of this verification. The former implementation branch `feat/end-to-end-application-build` is no longer present, PR #5 is closed/merged, and the checked production logging file remains the pre-fix implementation.

Therefore, this run is a reproducible **pre-fix baseline**, not a verification of a GPT01 fix. A fixed implementation SHA is **NOT AVAILABLE / NOT RUN**. GPT02 changed only QA-owned test code in `tests/test_qa_platform_security.py`; no production application source was changed. The original regression test `test_json_formatter_redacts_secrets_from_message_and_extra_fields` was retained unchanged, and no assertion was weakened or skipped.

## 2. Environment and execution

- GitHub Actions hosted Linux runner (`ubuntu-latest`).
- Python 3.12.16.
- PostgreSQL service image `postgres:17-alpine`; runtime log reports PostgreSQL **17.12**.
- G03 uses the in-memory SQLite test URL and excludes `tests/test_readiness.py`.
- G04 executes the full pytest suite against the disposable PostgreSQL 17.12 service.
- Only synthetic credential and exception values were used; no personnel, operational mine, RFID, or production records were used.

## 3. Test cases and actual results

| Gate / test | Actual result | Evidence |
|---|---|---|
| G01 Ruff format/lint | PASS | Both checks passed on tested QA commit |
| G02 mypy | PASS | No type-check errors; action-pin policy also passed |
| Original secret-redaction regression | FAIL | `synthetic-access-token` appears in serialized JSON |
| Secret-field matrix | FAIL | Six field values leaked: `access_token`, `refresh_token`, `password`, `authorization`, `cookie`, `api_key` |
| Database URL credential masking | PASS for password secrecy | DB URL password replaced by `[REDACTED]` in formatted output; the URL itself remains present |
| Safe structured fields | PASS | `event_name`, `exception_type`, and numeric status remain present |
| Request ID validation and concurrent isolation | PASS | Existing invalid/oversized ID and concurrent request correlation checks pass |
| Unhandled HTTP 500 correlation | FAIL | Error body contains request_id, but response `X-Request-ID` header is absent and structured JSON event has no matching request_id |
| G03 unit/platform suite | FAIL | **3 failed, 12 passed** |
| G04 PostgreSQL 17.12 full suite | FAIL | **3 failed, 14 passed** |
| G06 Bandit, pip-audit, Gitleaks | PASS | Bandit passed; pip-audit reports no known vulnerabilities; Gitleaks reports no leaks |
| G07 Compose runtime/hardening | PASS | UID 999 non-root; backend and DB loopback bindings; health/readiness and teardown passed |
| G05 business migration validation | BLOCKED | No approved business migration exists |
| G08 browser E2E | BLOCKED | Business UI/workflows are not implemented |
| Project Owner workstation Docker smoke | NOT RUN | Only GitHub-hosted runner evidence is available |
| Retest of GPT01 fixed implementation | NOT RUN | No fix SHA/PR was available |

The G03 and G04 failures are the same three platform regressions reproduced in both environments, not six distinct defects.

## 4. Reproduction steps

### QA-00-005 — secret redaction leak

1. Create a synthetic LogRecord with the original unchanged test's `extra={"access_token": "synthetic-access-token"}`.
2. Serialize it using `JsonFormatter().format(record)`.
3. Parse/check the JSON output and assert that the synthetic value is absent.
4. Result: **FAIL** — serialized output still contains `"access_token":"synthetic-access-token"`.

The expanded matrix repeats this for standalone extra fields:
- `access_token`
- `refresh_token`
- `password`
- `authorization`
- `cookie`
- `api_key`
- `database_url` containing a synthetic password

Actual output leaked the first six standalone values. For the database URL, the password portion was replaced with `[REDACTED]`.

**Root cause:** `JsonFormatter.format()` passes each extra-field value to `redact_sensitive_data(item)` without preserving the field name. Key-based redaction cannot identify a standalone string after the key context is discarded.

### QA-00-006 — request correlation missing on unhandled HTTP 500

1. Run a synthetic route that raises `RuntimeError("synthetic-exception-secret")`.
2. Send the request with `X-Request-ID: qa-exception-request`.
3. Verify the generic 500 body, response header, and JSON-formatted exception LogRecord.
4. Result: **FAIL** — HTTP 500 body contains `request_id`, but the response header is absent and formatted exception log's `request_id` is `None`/missing.
5. The synthetic exception message is not present in the response body or formatted structured log; generic error handling and exception type metadata are preserved.

## 5. Security and regression findings

| ID | Severity | Finding | Status |
|---|---|---|---|
| QA-00-005 | MEDIUM — CWE-532 | Standalone secret-bearing LogRecord extras leak into JSON logs. Confirmed for access token, refresh token, password, authorization, cookie, and API key. | OPEN — FAIL; requires GPT01 production fix |
| QA-00-006 | LOW | Unhandled HTTP 500 path drops request correlation from response header and structured exception JSON log. | OPEN — FAIL; implementation owner review required |
| QA-00-003 | MEDIUM | Platform error envelope matches a still-PROPOSED cross-cutting API contract. | OPEN — owner decision required before business API use |

**Regression impact:** QA-00-005 can expose credentials to log storage, log aggregation, and anyone with log access. QA-00-006 reduces traceability during server failures and makes the response header and error log less useful for correlating an incident. The current tests use dummy secrets only; no real credential exposure is established by this run.

## 6. CI evidence on tested QA harness commit

Tested QA harness SHA: `792bb202ddfd462b1bed8e1f1600329944fcc4a2`.

- Independent QA push run #49716770646 — **FAIL**: https://github.com/its-reinold/UG-SafeTrack/actions/runs/49716770646
- Independent QA pull-request run #49716776355 — **FAIL**: https://github.com/its-reinold/UG-SafeTrack/actions/runs/49716776355
- Platform Foundation CI pull-request run #49716776368 — **FAIL** (Compose job passed; backend quality/PostgreSQL job failed): https://github.com/its-reinold/UG-SafeTrack/actions/runs/49716776368

Independent QA job results were identical on push and pull-request events:
- G01/G02: PASS.
- G03: FAIL — 3 failed, 12 passed.
- G04 PostgreSQL 17.12: FAIL — 3 failed, 14 passed.
- G06: PASS.
- G07: PASS.

## 7. Required next actions

1. GPT01 must provide a new implementation commit that preserves each extra-field key during redaction and fixes QA-00-005. GPT02 will test that exact implementation SHA.
2. GPT01 / implementation owner must investigate QA-00-006 and ensure the unhandled 500 response and structured log retain the request correlation ID.
3. GPT02 must rerun the unchanged original regression, complete secret matrix, request-ID/exception/structured logging regressions, full G03, and full G04 against PostgreSQL 17 on the fix commit.
4. Do not change the assertions to make tests pass. Keep PR #6 Draft until independent evidence is reviewed.

## 8. Remaining risks and governance

- The production logging implementation remains vulnerable until QA-00-005 is fixed and independently retested.
- No fixed GPT01 commit has been tested; this report does not verify a remediation.
- QA-00-006 remains open and has not been remediated.
- G05 and G08 remain BLOCKED; workstation Docker smoke is NOT RUN.
- ADR-0001 through ADR-0009 and cross-cutting Phase 01 contracts remain PROPOSED pending explicit Project Owner decisions in PR #3.
- PR #1 remains Draft and `main` remains unchanged at `70d4623d64d6d7ee84b2776f351fd92897732547`.
- PR #6 must remain Draft. No milestone acceptance or Stage 01 authorization is granted by this independent QA report.
