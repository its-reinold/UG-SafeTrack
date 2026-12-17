# UG-SafeTrack — Stage 0 Independent QA Acceptance Matrix

- Assignment: UGST-QA-STAGE0-RECONCILIATION-004
- QA agent: GPT-02 — Independent QA Engineer
- Repository: https://github.com/its-reinold/UG-SafeTrack
- Exact PR head reviewed: 8156122dad41a4dc278ba7feac24ccefdf1b67b0
- PR: https://github.com/its-reinold/UG-SafeTrack/pull/9
- Review date: 16 December 2026
- Evidence classification: static source inspection, developer GitHub Actions evidence, and blocked independent local execution

## Status definitions

- PASS: requirement is supported by inspected source or reproducible evidence identified below.
- FAIL: inspected evidence contradicts the requirement.
- BLOCKED: the check could not be independently executed in the available environment.
- NOT VERIFIED: the available evidence is insufficient to assert the expected result.
- NOT APPLICABLE: the requirement does not apply to this scoped review.

A GitHub Actions result is labelled developer CI evidence. It is not represented as a GPT-02 local test execution.

## Acceptance matrix

| Requirement ID | Requirement description | Related audit finding | Verification method | Expected result | Actual result | Evidence | Status | Defect ID | Severity | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| QA01-01 | README accurately describes the current platform foundation and separates implemented from planned business functionality | None | Compare README claims with source, Compose, tests, and Stage 0 specification | No feature is claimed implemented without source evidence | Claims are consistent with the minimal FastAPI foundation; business functions are explicitly listed as not implemented | README.md; backend/app/main.py:21-64; docs/PLATFORM_FOUNDATION.md | PASS | — | — | Static review |
| QA01-02 | README local setup instructions are complete and use repository manifests | None | Inspect prerequisites, .env setup, dependency commands, Compose commands, health checks, and cleanup | Commands refer to existing files and actual endpoint contracts | requirements-dev.txt includes backend/requirements.txt; Compose uses ./backend; .env.example is present in repository tree; endpoints exist | README.md; requirements-dev.txt; docker-compose.yml; backend/Dockerfile | PASS | — | — | Command execution was not independently repeated locally |
| QA01-03 | Prototype safety disclaimer is clear and prominent | None | Inspect title-area disclaimer and repeated boundary language | Clearly disclaims official, production, certified, and real-location status; synthetic data only | Safety and simulation notice states that the system is not official, production-connected, certified, or proof of physical location/safety | README.md | PASS | — | — | Meets project boundary |
| QA01-04 | backend/.dockerignore ignores local artefacts without excluding required source | None | Inspect all ignore patterns against Dockerfile COPY inputs and repository layout | Exclude local secrets/caches/editor artefacts; preserve required application/build files and .env.example | .env.example is explicitly re-included; requirements.txt, app/, migrations/, and alembic.ini are not excluded | backend/.dockerignore; backend/Dockerfile:9-17 | PASS | — | — | Static pattern review |
| QA01-05 | Required source files remain in Docker build context | None | Compare Compose build context with .dockerignore location and Dockerfile COPY directives | Context is backend/ and all COPY sources are included | Compose context is ./backend; backend/.dockerignore applies at that context; COPY inputs remain included | docker-compose.yml:22-24; backend/Dockerfile:9-17; backend/.dockerignore | PASS | — | — | Confirmed statically and supported by CI image build |
| QA01-06 | Development and runtime dependency manifests are consistent | None | Inspect requirements-dev.txt and backend/requirements.txt | Dev requirements include runtime requirements and CI tooling | requirements-dev.txt includes -r backend/requirements.txt, httpx, pytest, Ruff, and mypy; runtime packages are declared in backend/requirements.txt | requirements-dev.txt; backend/requirements.txt | PASS | — | — | No lockfile is present; resolved versions are environment-dependent |
| QA01-07 | Dependency compatibility is evidenced for the target change | None | Inspect exact-target CI install log and package constraints | Declared dependencies install in supported CI Python runtime | Run #49730638642 installed dependencies on Python 3.12 and completed all backend checks | CI #49730638642; requirements-dev.txt; backend/requirements.txt | PASS | — | — | Developer CI evidence, not GPT-02 local execution |
| QA01-08 | Pytest result is tied to the final PR head | None | Inspect Actions run metadata, backend job, and pytest log | Final PR head has a completed test job with the actual test count/result | Run #49730638642 has head_sha 8156122dad41a4dc278ba7feac24ccefdf1b67b0; pytest reports 11 passed in 0.50s | Run https://github.com/its-reinold/UG-SafeTrack/actions/runs/49730638642; job 153195662163 | PASS | — | — | PR workflow checks the synthetic PR merge ref containing the head commit |
| QA01-09 | GPT-02 independently executes pytest at the exact target commit | Local execution blocker | Attempt repository clone and inspect available local runtime | Run python -m pytest -q from exact SHA in supported Python 3.12 environment | Clone failed because github.com DNS resolution is unavailable; local Python is 3.13.5; no working tree was obtained | Attempted git clone from public repository; local runtime inspection | BLOCKED | — | — | No local pytest result is claimed |
| QA01-10 | Test warnings and their causes are understood | None | Inspect final backend and Compose job logs | Distinguish pytest warnings from infrastructure notices and build warnings | Pytest reports 11 passed with no warning summary; Compose/build logs contain non-fatal PostgreSQL locale/trust notices and pip root-user warning | CI #49730638642 logs; jobs 153195662163 and 153195662418 | PASS | — | — | No observed warning caused a failed step |
| QA01-11 | Docker Compose configuration is valid | None | Inspect final Compose CI job step | docker compose config -q exits successfully | Step completed successfully | CI #49730638642; job 153195662418, step 3 | PASS | — | — | Developer-hosted runner only |
| QA01-12 | Docker application startup succeeds | None | Inspect Compose build/startup job and PostgreSQL health wait | PostgreSQL becomes healthy and backend starts | Full Compose stack built; PostgreSQL reached Healthy; backend started; job completed successfully | CI #49730638642; job 153195662418, steps 4-5 | PASS | — | — | No local Docker CLI/daemon available |
| QA01-13 | GET /health returns the documented liveness response | None | Inspect app source, test contract, and final Compose log | HTTP 200 with {""status"":""ok""}; independent of database query | CI log reports HTTP 200 and {""status"":""ok""}; source handler has no DB dependency | backend/app/main.py:36-40; CI #49730638642 Compose log | PASS | — | — | Exact runtime output observed in developer CI |
| QA01-14 | GET /ready checks the database dependency | None | Inspect source and final Compose log | Execute SELECT 1; HTTP 200 ready on healthy database; safe 503 on SQLAlchemy failure | Source executes SELECT 1 and maps SQLAlchemyError to 503; CI reports HTTP 200 and database ok | backend/app/main.py:42-64; tests/test_readiness.py; CI #49730638642 | PASS | — | — | Database failure branch is covered by unit/integration test source and developer CI suite |
| QA01-15 | Container application logs are independently reviewed for errors | Available logs limited | Inspect workflow log and diagnostics-step outcome | Full backend/db application logs available for review | Failure-only diagnostics step was skipped because the job succeeded; success log contains health responses and PostgreSQL startup notices but not a full collected application log dump | CI #49730638642; job 153195662418, step 6 skipped | NOT VERIFIED | — | — | No app error observed in returned evidence; absence of full logs is not proof of none |
| QA01-16 | GitHub Actions workflow syntax and referenced actions are valid | None | Inspect workflow file and actual execution | GitHub parses workflow and executes configured jobs | Both configured jobs ran; checkout/setup-python actions are pinned to immutable commit SHAs | .github/workflows/ci.yml; CI #49730638642 | PASS | — | — | No separate actionlint run |
| QA01-17 | Required CI jobs and steps execute successfully | None | Inspect run jobs and step summaries | Backend quality/PostgreSQL and Compose smoke jobs complete successfully | Both jobs completed success; formatting, lint, mypy, pytest, Compose config, startup, probes, and teardown steps succeeded | CI #49730638642; jobs 153195662163 and 153195662418 | PASS | — | — | Failure diagnostics correctly skipped on success |
| QA01-18 | Exact commit associated with each specified CI run is verified | None | Inspect run API metadata and checkout logs | Run metadata identifies requested head; test checkout identity is understood | Run #49730638642 head_sha is final SHA; run #49730451117 head_sha is initial SHA. Workflow checkout logs show GitHub-generated PR merge commits 24914796... and 21d09d08... respectively | Actions run metadata and job logs | PASS | — | — | The PR merge ref is the tested tree; run is not a detached checkout of the head object alone |
| QA01-19 | docs/STAGE0_VALIDATION_REPORT.md accurately records final CI and PR metadata | D-001 | Compare target report lines 147-153 and 205-216 with PR/run metadata | Report records final head SHA, run #49730638642, PR #9 status/base/head, and current verification state | Report records only initial SHA 6f28a8d... and run #49730451117; no final run #49730638642; PR #9 absent from branch map; closing text still says GPT-02 must inspect the final head later | docs/STAGE0_VALIDATION_REPORT.md:147-153, 205-216; PR #9 metadata; Actions run #49730638642 | FAIL | D-001 | MEDIUM | GPT-01-owned file; GPT-02 does not modify it |
| QA01-20 | No unintended implementation changes are present in PR #9 | None | Inspect complete PR diff, changed-file list, and initial-to-final compare | Actual changes remain within three authorized files | PR #9 changes exactly README.md, backend/.dockerignore, docs/STAGE0_VALIDATION_REPORT.md; final report-refresh commit changes only docs/STAGE0_VALIDATION_REPORT.md | PR #9 diff; compare 6f28a8d... to 8156122... | PASS | — | — | No unexpected implementation, business, or migration files |
| QA01-21 | Architecture and governance boundaries are preserved by PR #9 | None | Inspect PR diff and target tree | No business feature, migration, ADR approval, license, or unrelated PR mutation | PR diff contains no implementation or migration; ADR proposals remain PROPOSED; PR #9 remains Draft/unmerged; PR #3 and #8 remain Draft/unmerged | PR #9; target tree; PR #3 and #8 metadata | PASS | — | — | PR #8 remains a separate retest stream |
| QA01-22 | README technical statements match the inspected platform foundation | DC-01 | Compare README and platform code/documents | Readiness, liveness, dependency, security, and implementation claims match repository state | README is consistent with main.py, Compose, Dockerfile, dependency manifests, and current tests; a separate stale statement remains in docs/ARCHITECTURE.md | README.md; backend/app/main.py; docker-compose.yml; DC-01 | PASS | — | — | The Architecture discrepancy is outside PR #9 changed files |

| QA01-23 | Structured logging redacts top-level sensitive LogRecord extra fields | D-002 | Execute regression test against exact PR #9 baseline and inspect JsonFormatter output | Top-level password/token/credential extra keys and values are redacted before JSON serialization | The baseline formatter emitted the synthetic top-level password value in clear text; strict regression test remains XFAIL on the unmodified baseline | backend/app/core/logging.py; tests/qa/test_logging_security_contracts.py; QA run #49853081725 and #49853600710 | FAIL | D-002 | CRITICAL | Existing platform defect inherited by PR #9 base; candidate fix is separately present in Draft PR #7 and tested in PR #8 stream |
| QA01-24 | Independent QA regression suite executes on SQLite and PostgreSQL and emits coverage evidence | None | Execute separate GPT-02 workflow against PR #9 base with SQLite and PostgreSQL 17 services | Contract suite and DB integration tests complete; test counts, skips/xfail, and coverage are recorded | SQLite: 55 passed, 3 deselected, 1 strict XFAIL; PostgreSQL: 58 passed, 1 strict XFAIL; backend/app coverage 97% / 95% respectively | QA workflow run #49853600710; jobs 153619288270 and 153619270943 | PASS | — | — | Test jobs passed; the separate Ruff quality job failed due import ordering and was corrected in subsequent QA commits |

## QA test engineering evidence

The separate GPT-02 QA workflow on PR #10 uses Python 3.12, an SQLite unit/contract job, a PostgreSQL 17 integration job, coverage reporting, JUnit XML artifacts, and a preflight validator for Python/database dialect. The first fully observed passing test jobs reported 55 passed / 3 deselected / 1 strict XFAIL on SQLite and 58 passed / 1 strict XFAIL on PostgreSQL. D-002 is intentionally retained as strict XFAIL on the PR #9 baseline; this is not treated as a clean security pass.

The QA workflow's static Ruff job initially failed due import ordering in two new test files. Those imports have been corrected in the QA branch; a clean full workflow rerun is still required before the QA infrastructure itself is accepted.

## CI evidence summary

### Final PR #9 head

- Target head SHA: 8156122dad41a4dc278ba7feac24ccefdf1b67b0
- Run: [49730638642](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49730638642)
- Event: pull_request
- Branch: chore/stage0-validation-reconciliation
- Run number: 56
- Backend job: 153195662163 — success
  - Python 3.12 configured.
  - Ruff format: 17 files already formatted.
  - Ruff lint: all checks passed.
  - mypy: no issues in 10 source files.
  - pytest: 11 passed in 0.50s.
- Compose job: 153195662418 — success
  - docker compose config -q: success.
  - docker compose up --build -d: success.
  - PostgreSQL: Healthy.
  - GET /health: HTTP 200, status ok.
  - GET /ready: HTTP 200, database ok.
  - docker compose down --volumes --remove-orphans: success.
  - Failure-only diagnostics step: skipped because the job succeeded.

The GitHub Actions run is associated with the exact PR head SHA in its run metadata. The checkout log fetched GitHub's synthetic PR merge commit 24914796ebffd12cd2765977c282572f3b122361. Therefore the tests ran on the PR integration tree that included the target head and base, rather than a detached checkout of the head commit alone.

### Initial reconciliation commit

- SHA: 6f28a8de8a5f8b2e64d974e067e84ae5cab8472d
- Run: [49730451117](https://github.com/its-reinold/UG-SafeTrack/actions/runs/49730451117)
- Event: pull_request; branch chore/stage0-validation-reconciliation; run number 55.
- Backend job: 153195047906 — success; 11 passed in 0.51s; Ruff and mypy passed.
- Compose job: 153195047518 — success; config, build, startup, readiness, liveness, and teardown passed.
- Synthetic merge checkout observed in log: 21d09d085bb6d16d38c6e93a3d756e9c2f429ac2.

### Test warning observations

- No pytest warning summary was emitted in the final backend job; pytest reported 11 passed.
- PostgreSQL startup logged unavailable system locale and local trust-auth initialization notices. These were non-fatal in the successful CI run.
- Docker image installation emitted the standard pip root-user warning. This did not fail the build.
- No evidence supports describing these notices as test failures.

## Independent execution limitation

GPT-02 attempted to clone the public repository to create a local working copy at the exact target SHA. The attempt failed because the execution environment could not resolve github.com. The environment reports Python 3.13.5 rather than the repository's documented Python 3.12 runtime, and the Docker CLI is unavailable. Therefore GPT-02 did not run pytest, Ruff, mypy, or Docker Compose locally. These checks are marked BLOCKED as independent execution, even though the target PR's developer CI passed.

## Reviewer conclusion

The changed README and Docker ignore file pass static review and are consistent with the inspected foundation. The final CI evidence is successful and tied to the PR head in run metadata. The validation report itself has a medium documentation defect (D-001), and independent local dynamic testing remains blocked. See the independent report and defect register for the final verdict.