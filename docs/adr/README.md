# UG-SafeTrack — Consolidated Architecture Decision Package

**Package status:** PROPOSED — Project Owner review required  
**Baseline:** integration/stage0-wave2@1b17d5173879f0adb34ebde404c04ee044847bf6  
**Working branch:** docs/stage1-decision-consolidation-20261227  
**Scope:** Documentation-only consolidation; no business schema, API, runtime, frontend, simulator or migration changes.

## Canonical package

- [OWNER_DECISION_REGISTER.xml](OWNER_DECISION_REGISTER.xml) — machine-readable canonical decisions, source provenance, alternatives, recommendations, impacts, dependencies and owner approval requirements.
- [OWNER_DECISION_PACKET.md](OWNER_DECISION_PACKET.md) — owner-facing decision brief and explicit actions required.
- [DC-02-ACCESS-EVENT-CHECKPOINT-RECONCILIATION.md](DC-02-ACCESS-EVENT-CHECKPOINT-RECONCILIATION.md) — accepted/rejected unresolved checkpoint alternatives and evidence.
- [IMPLEMENTATION_DEPENDENCY_MATRIX.md](IMPLEMENTATION_DEPENDENCY_MATRIX.md) — milestone dependencies and blocked work.
- [README.md](README.md) — this package index.

## Identifier mapping

| Canonical ID | Meaning | Historical source |
|---|---|---|
| OD-01 | Tag assignment cardinality/history | PR #3 ADR-0001; PR #22 ADR-0010 |
| OD-02 | Equal tracking timestamp tie-break | PR #3 ADR-0002; PR #22 ADR-0011 |
| OD-03 | Tracking freshness threshold | PR #3 ADR-0003; PR #22 ADR-0012 |
| OD-04 | Incident lifecycle | PR #3 ADR-0004; PR #22 ADR-0013 |
| OD-05 | Incident location | PR #3 ADR-0005; PR #22 ADR-0014 |
| OD-06 | Event timestamp/UTC policy | PR #3 ADR-0006; PR #22 ADR-0015 |
| OD-07 | Audit actor/retention | PR #3 ADR-0007; PR #22 ADR-0016 |
| OD-08 | Idempotency/replay/canonical event ordering | PR #3 ADR-0008 |
| OD-09 | Incident snapshot point/isolation | PR #3 ADR-0009 |
| EXT-OD-01 | Password hash/login/session strategy | PR #22 ADR-0017 (legacy alias OD-08) |
| EXT-OD-02 | Dashboard delivery channel | PR #22 ADR-0018 (legacy alias OD-09) |
| EXT-OD-03 | AI insight governance/mode | PR #22 ADR-0019 (legacy alias OD-10) |

## Source drafts preserved

- [PR #3 — ADR-0001 through ADR-0009](https://github.com/its-reinold/UG-SafeTrack/pull/3) remains OPEN / DRAFT / NOT MERGED.
- [PR #22 — ADR-0010 through ADR-0019](https://github.com/its-reinold/UG-SafeTrack/pull/22) remains OPEN / DRAFT / NOT MERGED.
- [PR #21 — GPT-02 G02-A independent QA](https://github.com/its-reinold/UG-SafeTrack/pull/21) records DC-02 HIGH / BLOCKED / NOT_VERIFIED at the frozen integration SHA.

The source PRs and their branches are not modified by this consolidation. Their original identifiers are retained as provenance, not silently renamed or accepted.

## Governance

1. The nine official OD identifiers are reserved for the exact open decisions in the supplied SPEC baseline.
2. The three PR #22 extension proposals use EXT-OD identifiers in this package. The remapping itself remains PROPOSED and requires Owner confirmation.
3. Every decision remains PROPOSED until explicit Owner evidence with decision ID, response, date and reference is recorded.
4. No SPEC, ERD, ARCHITECTURE, Charter, backend, frontend, simulator, workflow or migration file is changed.
5. DC-02 remains BLOCKED / NOT_VERIFIED until the Owner decides the accepted/rejected checkpoint policy and a separately reviewed normative document revision is approved.
6. The package is not Stage 01 acceptance, not permission to implement business schema, and not a merge recommendation.

## Known limitations

- Track X definition was not present in the provided baseline sources.
- HC-03, HC-06 and HC-12 were not present in the sources examined; they are not invented here.
- T-R1 evidence was not established by the supplied artifacts.
- GitHub connector execution does not expose a local working tree; remote baseline and branch refs were verified instead.
