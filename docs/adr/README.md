# Architecture Decision Records

This directory stores numbered Architecture Decision Records (ADRs) for UG-SafeTrack.

## Rules

1. An unresolved Open Decision in docs/SPEC.md is not approved merely because an option is recommended in an analysis report.
2. The project owner must explicitly approve decisions that affect business behavior, schema constraints, API contracts, security policy, or system boundaries.
3. Each accepted decision must have a unique, sequential identifier: ADR-0001.md, ADR-0002.md, and so on.
4. Use one decision per ADR. Record context, options considered, decision, consequences, implementation impact, and validation requirements.
5. Status values: PROPOSED, ACCEPTED, REJECTED, SUPERSEDED.
6. Do not implement a schema or business rule that depends on a PROPOSED decision.
7. When a decision changes, create a new ADR that supersedes the prior one; do not silently rewrite history.
8. Link relevant ADRs from docs/SPEC.md, docs/ERD.md, and implementation pull requests.

## ADR template

Copy this template into the next available numbered file:

    # ADR-NNNN: <Decision title>

    - Status: PROPOSED
    - Date: YYYY-MM-DD
    - Decision owner: Project owner
    - Supersedes: None
    - Superseded by: None

    ## Context
    What problem or unresolved requirement requires a decision?

    ## Decision drivers
    - Functional requirements:
    - Business rules:
    - Data integrity:
    - Security/privacy:
    - Operational simplicity:

    ## Options considered
    ### Option A
    Benefits, risks, and trade-offs.

    ### Option B
    Benefits, risks, and trade-offs.

    ## Proposed decision
    State one precise, testable decision. Mark it PROPOSED until the owner approves it.

    ## Consequences
    Describe schema, API, service, migration, documentation, and testing impacts.

    ## Validation requirements
    List the evidence required before implementation can be accepted.

    ## Owner approval
    - Approval status:
    - Approval reference/date:

## Current decision register

The following decisions remain open in the Stage 0 specification. No ADR is accepted by this index yet:

| ID | Open Decision | Blocks |
|---|---|---|
| OD-01 | Tag assignment cardinality and reassignment history | Tags schema and uniqueness rules |
| OD-02 | Deterministic tie-break for equal tracking timestamps | Latest checkpoint derivation |
| OD-03 | Tracking freshness threshold | Freshness classification |
| OD-04 | Incident lifecycle and transitions | Incident status constraints/service |
| OD-05 | Incident location granularity | Incident location schema/API |
| OD-06 | Timestamp ingestion and timezone policy | Event ordering and temporal storage |
| OD-07 | Audit retention and system actor policy | Audit schema and retention behavior |
| OD-08 | Idempotency, replay protection, and canonical event ordering | Access/tracking ingestion contracts and duplicate/replay handling |
| OD-09 | Incident snapshot point and isolation semantics | Incident creation transaction and snapshot consistency |

All nine decisions remain open. The register must be updated only after explicit owner approval and creation of the corresponding ADR.
