## Summary

Describe the problem and the intended outcome.

## Scope

- [ ] This pull request contains one coherent milestone or narrowly scoped change.
- [ ] No unrelated refactoring or generated artifacts are included.

## Requirement traceability

List affected requirements and rules:

- Functional requirements (FR):
- Access rules (A):
- Tracking rules (T):
- Emergency rules (E):
- Architecture Decision Records (ADR):

## Architecture impact

Describe changes to module boundaries, dependencies, configuration, or runtime behavior.

## Database impact

- [ ] No database change.
- [ ] Alembic migration included and reviewed.
- [ ] Upgrade tested against PostgreSQL.
- [ ] Downgrade/recovery behavior tested.
- [ ] Constraints and indexes reviewed.

Details:

## API impact

List added/changed/removed endpoints, request/response changes, permissions, and error behavior.

## Security and privacy impact

- [ ] No secrets, tokens, real personnel records, or confidential operational data added.
- [ ] Authentication/authorization implications reviewed.
- [ ] Input validation and safe output handling reviewed.
- [ ] Logs do not expose credentials or tokens.
- [ ] Simulation disclaimer and safe location wording preserved where relevant.

Details:

## Validation evidence

List exact commands and observed results. Do not mark checks as passed unless they were executed.

| Check | Result (PASS / FAIL / NOT RUN / BLOCKED) | Evidence |
|---|---|---|
| Targeted tests | | |
| Full applicable pytest suite | | |
| Lint / formatting | | |
| Type checking | | |
| PostgreSQL integration | | |
| Alembic migration checks | | |
| Docker Compose smoke test | | |
| Security checks | | |

## Documentation

- [ ] README updated if setup or user-visible behavior changed.
- [ ] SPEC / ERD updated if requirements or data design changed.
- [ ] ADR added/updated if an architecture decision changed.
- [ ] Roadmap and validation report updated.
- [ ] Runbook/API documentation updated where applicable.

## Known limitations and follow-up

List what remains incomplete, untested, or intentionally out of scope.

## Acceptance checklist

- [ ] Scope matches the approved milestone.
- [ ] Business invariants are preserved.
- [ ] Tests and review evidence are included.
- [ ] No unresolved critical/high findings remain.
- [ ] Documentation matches the implementation.
- [ ] The diff has been reviewed for accidental changes.
