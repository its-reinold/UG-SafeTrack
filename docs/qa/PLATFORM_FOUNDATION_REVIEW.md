# GPT 02 Independent QA — Platform Foundation 00.1

**Implementation PR:** #5 — `feat: harden platform runtime and backend foundation`  
**Implementation branch:** `feat/end-to-end-application-build`  
**Implementation head under test:** `074ac63f41bfd30e799a02c115af096cd2843ad5`  
**QA PR:** #6 — `test: independently verify platform foundation 00.1`  
**QA branch:** `test/qa-platform-foundation-00-1`  
**Final QA branch HEAD:** `6d3efc28c0c359ce31d5c12f6d773fac3d412028`  
**Implementation/test-code revision independently exercised:** `7a8d75fdfc6abca549bc9412c278d820bd6b371c` (later QA-head commits only updated QA documentation, removed the temporary parser probe, and aligned the PR trigger with the merged governance base)  
**QA authority:** GPT 02 — independent verification

## 1. Scope and boundary

This review is limited to Stage 00.1 platform runtime and backend infrastructure. The implementation diff introduces environment-backed settings, request-scoped SQLAlchemy sessions, health/readiness probes, error handling, request correlation, structured logging, and container hardening.

Repository inspection at implementation head `074ac63f41bfd30e799a02c115af096cd2843ad5` found no business ORM models, no business migration revision (the migrations versions directory remains empty), no authentication routes, no RBAC policy, and no personnel/access/tracking/incident business endpoints.

PR #3 remains the source of proposed Phase 01 architecture decisions. OD-01 through OD-09 and all cross-cutting contracts remain pending explicit Project Owner decisions. This QA review does not approve or implement them.

## 2. Independent checks

| Gate | QA implementation | Current result |
|---|---|---|
| G01 | Ruff formatting and lint | PASS |
| G02 | mypy for `backend/app` | PASS |
| Action pinning | 40-character full-SHA policy over the QA workflow | PASS — 15 action references |
| G03 | pytest unit/platform contract regressions | FAIL — one credential-redaction regression; see QA-00-005 |
| G04 | Full pytest suite on disposable PostgreSQL 17.12 | FAIL — same QA-00-005 regression; 13 other tests passed |
| G06 | Bandit, pip-audit, Gitleaks | PASS — no known runtime dependency vulnerabilities reported; no leaks found |
| G07 | Docker Compose config/build/runtime smoke | PASS — UID 999 non-root; backend and PostgreSQL ports on loopback; health/readiness pass; teardown pass |
| G05 | Business Alembic migration validation | BLOCKED — no approved business migration exists |
| G08 | Browser/API end-to-end workflows | BLOCKED — business API and frontend are not implemented |

Every independent QA workflow job has an explicit timeout, least-privilege `contents: read` permissions, full-SHA-pinned actions, and short-retention test/security/runtime artifacts. Gitleaks checks a full Git checkout.

## 3. Findings

| Finding ID | Severity | Finding | Status |
|---|---|---|---|
| QA-00-001 | MEDIUM | PR #5 workflow did not include Bandit, pip-audit, or Gitleaks, so its own green CI did not provide G06 evidence. | MITIGATED BY INDEPENDENT QA PR #6 — the separate G06 job passes; PR #5 workflow itself remains unchanged |
| QA-00-002 | LOW | PR #5 workflow jobs did not set explicit timeouts. | MITIGATED BY INDEPENDENT QA PR #6 — explicit job timeouts are configured in the QA-owned workflow |
| QA-00-003 | MEDIUM | Platform exception handling emits an error envelope aligned with a PROPOSED cross-cutting API contract. | OPEN — infrastructure-only behavior may remain provisional; owner approval required before business endpoints rely on it |
| QA-00-004 | INFORMATIONAL | Dockerfile and Compose configure a non-root backend process and loopback-only host port publication. | VERIFIED — CI runtime asserted backend UID 999 and both 127.0.0.1 bindings |
| QA-00-005 | MEDIUM | `JsonFormatter.format()` does not redact a standalone `access_token` value supplied through a LogRecord extra field because the field name is discarded before value-only sanitization. | OPEN — FAIL; implementation owner GPT 01 must fix; regression test is retained |

### QA-00-005 — structured log access-token redaction

**Affected implementation:** `backend/app/core/logging.py`, `JsonFormatter.format()`, line 83 at implementation head `074ac63f41bfd30e799a02c115af096cd2843ad5`.

**CWE:** CWE-532 — Insertion of Sensitive Information into Log File.

**Synthetic reproduction:** the independent test creates a LogRecord with an extra field `access_token="synthetic-access-token"`, formats it with `JsonFormatter`, and asserts that the synthetic value does not appear in the serialized JSON.

**Expected:** the secret value is replaced with `[REDACTED]`.

**Actual:** the synthetic access token remains in the JSON output. The database URL in the same test is masked by the URL text pattern, but this does not protect standalone token values.

**Root cause:** `JsonFormatter.format()` loops over `record.__dict__` and calls `redact_sensitive_data(item)` on each extra value. `redact_sensitive_data()` applies `_SECRET_KEYS` only when it receives a Mapping containing the key. A standalone string loses the `access_token` field name before sanitization, so the key-based redaction rule cannot match it.

**Reproduction result:** G03 reports `1 failed, 11 passed`; G04 reports `1 failed, 13 passed`. Both failures are this same deterministic regression test, not two distinct defects.

**Required resolution:** GPT 01 must preserve the extra-field key when invoking the redactor, or otherwise make the JSON formatter apply key-aware redaction to each extra field. GPT 02 must rerun the unchanged regression test on the fixed implementation commit. GPT 02 has not modified production logging code.

## 4. Execution evidence

**Implementation-agent evidence (separate from independent QA):**
- Original implementation run #31: https://github.com/its-reinold/UG-SafeTrack/actions/runs/49711102650 — SUCCESS on implementation SHA `074ac63f41bfd30e799a02c115af096cd2843ad5`.
- PostgreSQL 17.12: 11 implementation tests passed in 0.76 seconds.
- Compose startup/readiness probes passed.

**Independent GPT 02 evidence on final QA HEAD `6d3efc28c0c359ce31d5c12f6d773fac3d412028`:**
- Push workflow run #49714045335: https://github.com/its-reinold/UG-SafeTrack/actions/runs/49714045335 — FAILURE.
- Pull-request workflow run #49714054395: https://github.com/its-reinold/UG-SafeTrack/actions/runs/49714054395 — FAILURE.
- G01/G02: PASS — Ruff format/lint; mypy reports no issues in 10 backend source files; action-pin policy passes.
- G03: FAIL — 1 failed, 11 passed. The only failure is `test_json_formatter_redacts_secrets_from_message_and_extra_fields`.
- G04: FAIL — PostgreSQL 17.12; 1 failed, 13 passed. The only failure is the same QA-00-005 regression.
- G06: PASS — Bandit passed; pip-audit reported no known vulnerabilities; Gitleaks reported no leaks.
- G07: PASS — Compose config/build/start/cleanup; backend runs as UID 999 (non-root); backend binding is `127.0.0.1:18080`; PostgreSQL binding is `127.0.0.1:15432`; `GET /health` and PostgreSQL-backed `GET /ready` return expected responses.

The same G03/G04 result was reproduced on both push and pull-request workflow events for the final QA head.

The G03 and G04 assertions are intentionally retained. The same failure is reproduced on both isolated unit execution and real PostgreSQL. No test was skipped or weakened to manufacture a green result.

The developer workstation Compose smoke remains NOT RUN. GitHub-hosted runner evidence does not establish the owner workstation environment.

## 5. Governance coordination and merge status

- PR #5 was merged into `chore/stage-0-governance-and-docs` at `2026-12-16T03:52:32Z`, producing merge commit `06d5e8b6fe319e66ce57d22e5b67dc7c8a3f93bc`.
- The independent QA push run #49713282964 had completed with G03/G04 failure at `03:50:55Z`.
- GPT 02 posted finding QA-00-005 to PR #5 at `03:52:08Z`; PR #5 was merged 24 seconds after that comment.
- GPT 02 did not perform a revert. The merge only advanced the governance branch; `main` remains at `70d4623d64d6d7ee84b2776f351fd92897732547`, and PR #1 remains Draft.
- This merge is not an independent QA acceptance. QA-00-005 remains OPEN/FAIL. PR #6 remains Draft as the independent QA handoff.

This sequence must be considered in milestone governance review: the implementation job was green, but the independent push workflow was already complete with G03/G04 failures at 03:50:55Z; GPT 02 posted QA-00-005 at 03:52:08Z, then PR #5 merged at 03:52:32Z. The latest push and PR QA workflows on the merged governance base reproduce the same failure. The project must not treat the Stage 00.1 milestone as accepted while QA-00-005 remains unresolved.

## 6. Explicit non-claims and blockers

A passing platform foundation subset does not accept Stage 01, business schema, migrations, authentication, RBAC, business event processing, simulator, frontend, or production release.

The following remain BLOCKED pending explicit owner decisions and subsequent implementation:
- OD-01 through OD-09.
- Cross-cutting API/error, pagination, package, permission, transaction, and seed-data contracts.
- Business ORM models and initial Alembic migration.
- Backend authentication and deny-by-default RBAC.
- Access/tracking/incident services and PostgreSQL concurrency/idempotency/snapshot tests.
- Simulator REST integration and browser E2E.
- Full Stage 00.1 QA acceptance while QA-00-005 remains OPEN/FAIL.

No real personnel, operational mine, RFID, or production data is used.
