# G02-1 — F6 Assertion Correction and Independent Candidate Check

**Task:** `UGST-QA-STAGE0-F6-008`  
**Repository:** `its-reinold/UG-SafeTrack`  
**QA branch:** `qa/gpt02-stage0-f6-008`  
**Parent/base commit:** `f22e239e86a33fcb10b2a9d04f79a7623a47bbbc` (PR #10 head)  
**Candidate implementation checked:** PR #7, `303dbc5c16b44f08f5be86eead9b5a4b4a56cab4`  
**Scope:** test and QA documentation only.

## 1. Change summary

| Path | Change | Reason |
|---|---|---|
| `tests/qa/test_logging_security_contracts.py` | Removed the existing strict xfail from `test_json_formatter_redacts_top_level_sensitive_extra_fields`; added JSON payload assertions that both `password` and `access_token` equal `[REDACTED]`; changed database-URL expectations to full `[REDACTED]`; added coverage for URLs with credentials, without a password, with query parameters, and surrounding punctuation. | Convert F6 from a known expected failure to a normal regression test only after candidate behavior passed; align expected values to the full-URL contract without weakening assertions. |
| `docs/qa/G02-1_F6_ASSERTION_CORRECTION_REPORT.md` | Added this evidence report. | Record scope, candidate identity, test evidence, marker preservation, and execution limits. |
| `pytest.ini` | **Not changed.** | The `postgres` marker was already registered on the PR #10 base and is preserved by branching from that exact commit. |

No `backend/app/**` or other GPT-01 production source file was changed in this QA branch.

## 2. D-002 — top-level LogRecord extras

The candidate file `backend/app/core/logging.py` was fetched at the exact candidate commit `303dbc5c16b44f08f5be86eead9b5a4b4a56cab4`. Its Git blob SHA was independently recomputed from the local test copy and matched exactly:

- Expected GitHub blob: `c5bf2bc3028ddd00ebe94c092fa66554404deb4a`
- Local Git blob: `c5bf2bc3028ddd00ebe94c092fa66554404deb4a`
- Result: exact byte match.

The candidate `backend/app/core/request_context.py` was also fetched from the same candidate commit (blob `a81cfce345a2dd702032b3f994b3b4c230aca1e8`) for the formatter's request-context import.

The regression constructs one JSON log record with synthetic top-level extras:

- `password = synthetic-extra-password`
- `access_token = synthetic-extra-access-token`

Assertions now verify both original synthetic values are absent from the serialized JSON **and** both corresponding parsed JSON fields equal `[REDACTED]`. The xfail decorator was removed only after those assertions passed against the exact candidate logging module.

**D-002 verdict: PASS on candidate PR #7 SHA.** This is candidate-specific evidence, not final Stage 0 integration acceptance.

## 3. Database URL redaction contract

A database URL found in log text must be replaced as one complete unit with exactly `[REDACTED]`. The replacement covers the scheme/driver, username, password when present, host, port, database name, and query parameters. Safe text before and after the URL, including adjacent punctuation, remains unchanged.

| Input variant | Expected redacted text | Result |
|---|---|---|
| PostgreSQL URL with username and password | `Connecting to ([REDACTED]), then retrying.` | PASS |
| PostgreSQL URL with username but no password | `Connecting to [REDACTED].` | PASS |
| PostgreSQL driver URL with query parameters (including a synthetic password parameter) | `target=[REDACTED];` | PASS |
| Existing standalone driver URL expectation | Entire URL becomes `[REDACTED]` | PASS |

The tests also assert that host/database fragments and all synthetic secret markers are absent from the redacted output. This contract intentionally does not preserve a partial URL prefix or connection metadata.

## 4. Executed test evidence

The candidate logging and request-context files were tested in an isolated local harness because a full repository checkout was unavailable in this execution environment. Both candidate source files were staged byte-for-byte (their Git blob hashes are recorded above). The QA regression module used for the targeted selection matched the committed branch contents. A minimal `tests.qa.client.request` stub was present only to satisfy the module import; none of the 21 selected cases calls it. The three unrelated tests were deselected rather than represented as passing. Runtime: Python 3.13.5 and pytest 9.0.2.

Command:

```bash
cd /tmp/ugst-f6-candidate-test
PYTHONPATH="$PWD" python -m pytest -q tests/qa/test_logging_security_contracts.py -k 'json_formatter_redacts_top_level_sensitive_extra_fields or supported_sensitive_message_patterns_are_redacted or complete_database_urls_are_redacted_and_preserve_surrounding_text or sensitive_structured_fields_are_redacted'
```

Actual output:

```text
.....................                                                    [100%]
21 passed, 3 deselected in 0.27s
```

A full checkout was attempted with:

```bash
git clone --filter=blob:none --no-checkout https://github.com/its-reinold/UG-SafeTrack.git /tmp/ug-safetrack-qa
```

Actual blocker:

```text
fatal: unable to access 'https://github.com/its-reinold/UG-SafeTrack.git/':
Could not resolve host: github.com
```

Therefore, the complete repository test suite, broader QA suite, Ruff, mypy, and PostgreSQL-backed execution were not run here. The isolated result is limited to the selected redaction assertions against the exact candidate source files.

## 5. PostgreSQL pytest marker

At PR #10 head `f22e239e86a33fcb10b2a9d04f79a7623a47bbbc`, `pytest.ini` contains:

```ini
[pytest]
testpaths = tests
pythonpath = backend
addopts = -ra
markers =
    postgres: tests that require a real PostgreSQL service
```

The marker was already present. This QA change does not add a duplicate declaration and does not modify `pytest.ini`.

**Marker verdict: PASS — registered on the source baseline and retained unchanged on the new branch.**

## 6. Verification matrix

| Check | Status | Evidence / limitation |
|---|---|---|
| Branch parent equals PR #10 head SHA | PASS | Branch created directly from `f22e239e86a33fcb10b2a9d04f79a7623a47bbbc`. |
| D-002 top-level `password` and `access_token` redaction | PASS | Exact candidate logging blob; parsed fields equal `[REDACTED]`; synthetic values absent. |
| Full database URL redaction | PASS | Password / no-password / query-parameter cases and punctuation preservation passed. |
| `postgres` marker registration | PASS | Present in baseline `pytest.ini`; no duplicate added. |
| Targeted redaction pytest selection | PASS | 21 passed, 3 deselected. |
| Full repository / full QA test suite | BLOCKED | Repository clone could not resolve `github.com`; not reported as a pass. |
| Ruff / mypy / PostgreSQL-backed tests | NOT RUN | Full checkout and service environment unavailable. |
| Exact combined Gelombang 2 integration retest | NOT RUN | No exact combined integration SHA was supplied or verified for this task. |
| Stage 0 integration acceptance | NOT CLAIMED | This task prepares the QA suite only. |

## 7. Governance and boundary confirmation

- The PR #10 source branch and its commits were not changed.
- The prior QA branch was not changed.
- The candidate PR #7 and its production files were not changed.
- No `backend/app/**` file was added or modified in this branch.
- No skip or new xfail was introduced; no security assertion was deleted or weakened.
- No PR was merged or closed; no branch was deleted; no repository settings were changed.
- This work does not approve Stage 0 integration. A full retest remains required against the exact Gelombang 2 integration SHA.

## 8. Final verdict

**G02-1 preparation: PASS for the F6 assertion correction and candidate-specific redaction checks.**  
**Full independent repository retest: BLOCKED by the environment's GitHub DNS failure.**  
**Stage 0 integration acceptance: NOT CLAIMED; pending exact Gelombang 2 integration SHA and full retest.**
