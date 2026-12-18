# ADR-0019: AI Insight: Deterministic Baseline and Optional Generative Mode

- **Decision ID:** OD-10
- **Status:** PROPOSED
- **Date:** 2026-12-18
- **Decision owner:** Project Owner (Owner)
- **Prepared by:** GPT-01 — Implementer
- **Baseline:** `main@70d4623d64d6d7ee84b2776f351fd92897732547`
- **Decision origin:** Additional Manager-proposed decision from this assignment; not listed as an open decision in baseline `docs/SPEC.md` §10. The Charter mentions dashboard/reporting but does not specify AI functionality.
- **Related prior draft:** No OD-10 ADR was found in the baseline. PR #3 ADR-0008/0009 cover different topics and do not resolve this decision.
- **Supersedes:** None
- **Superseded by:** None

> **Approval boundary:** This record is a proposal for review. It is not ACCEPTED, does not change the approved baseline, and authorizes no implementation. Only the Project Owner may approve, reject, or revise it.

## Context

The baseline includes dashboard summaries and basic reports derived from persisted data. It does not define machine-learning or generative-AI functionality. OD-10 is therefore an additional Manager-proposed decision rather than an original open decision in the SPEC.

This proposal distinguishes explainable, deterministic summaries from generative model output. The project is a synthetic portfolio simulation and is not a certified mine-safety, emergency-response, or worker-location system.

## Requirements and constraints

- Deterministic insights must be traceable to persisted synthetic data and explicit rules.
- Generative AI must be an optional extension and default to disabled.
- No real personnel, internal company information, credentials, production telemetry, or actual mine layouts may be sent to a model.
- No AI output may assert confirmed physical location, actual safety, hazard certainty, or emergency-response correctness.
- No model may independently change incident/personnel states, authorize access, dispatch personnel, or control equipment.
- Model-generated content must be labelled as generated, reviewed by a human, and treated as fallible.
- The Owner must approve provider, data boundary, retention, cost, and evaluation before activation.

## Options considered

### Option A — Deterministic rule-based insight only

Generate summaries from explicit, versioned rules over synthetic, persisted data (for example, counts, missing-data notices, stale-label counts under an approved threshold, and incident status summaries).

**Advantages:** Explainable and reproducible; no model provider or external data transfer; low dependency and cost uncertainty; results can be tested against fixed fixtures.

**Disadvantages:** Less flexible natural-language synthesis; rule sets require manual maintenance; cannot infer patterns beyond explicitly coded logic.

### Option B — Deterministic baseline plus optional generative assistant (default OFF)

Keep deterministic rules as the authoritative source. An explicitly enabled generative component may turn approved, synthetic, minimized aggregates into explanatory text. The generated text is advisory only and must not write state or invoke tools/actions.

**Advantages:** Keeps an auditable baseline; allows an optional demonstration of natural-language explanation; activation can be gated behind Owner approval and a feature flag.

**Disadvantages:** Adds prompt-injection, hallucination, data-disclosure, provider-retention, cost, availability, and output-validation risks; requires evaluation and human review; introduces external dependency governance.

### Option C — Generative insight as the default dashboard output

Use a model to summarize dashboard data by default.

**Advantages:** Flexible phrasing and potentially richer narratives.

**Disadvantages:** Non-deterministic outputs can vary; unsupported assertions can mislead users; external processing and prompt injection add risk; cannot serve as authoritative operational or safety information; not justified by the current baseline.

## Initial Manager recommendation

Recommend **Option B with the generative mode disabled by default**: deterministic, rule-based insight is the initial authoritative output. A future generative layer may be evaluated only as an optional, explicitly Owner-enabled feature after a separate security/privacy and quality review. If no Owner approval is provided, Option A remains the active design direction and no generative component is implemented.

All generated summaries must cite the underlying synthetic records/metrics and their timestamps in the application, identify themselves as AI-generated, state uncertainty, and require human review. They must not determine whether a person is safe, choose a hazard response, infer physical location, or trigger workflow actions.

## Technical consequences

- Deterministic insight rules require versioning, explainable inputs, and repeatable tests.
- Optional generative mode requires a clear feature-flag boundary, server-side authorization, input minimization, output validation, provider review, cost controls, and failure handling.
- Prompt/context must be treated as untrusted input; model output must not be executable or automatically applied to application state.
- No provider, model, prompt, token budget, or retention period is selected in this ADR.
- If Owner rejects generative AI, keep the application fully usable through deterministic rules alone.

## Security and privacy risks

- Prompt injection can manipulate model output or influence downstream processing.
- Sensitive information disclosure can occur through prompts, logs, provider processing, or generated responses.
- Hallucinated or overconfident output may be mistaken for a safety finding.
- Excessive model agency could cause unauthorized state changes; the proposed boundary forbids action execution.
- Model denial-of-service, supply-chain, cost, availability, and output-handling risks need review before activation.

## Documents affected

- `docs/UG-SafeTrack_Project_Charter_v1.0.md`: §§2, 4, 6, 10, 11, and 16.
- `docs/ARCHITECTURE.md`: future L3 insight responsibility and any optional external service boundary.
- `docs/SPEC.md`: dashboard/report scope only if Owner elects to add AI insight as a formal requirement.
- Future data-governance, privacy, and AI evaluation documentation.

## External references

- OWASP, [Top 10 for Large Language Model Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/): identifies risks including prompt injection, sensitive-information disclosure, excessive agency, insecure output handling, and overreliance.

## Validation required before implementation

- Deterministic outputs are repeatable for fixed synthetic inputs and rule versions.
- The app remains fully functional with generative mode disabled.
- Generative prompts contain no real employee/company/production information or credentials.
- Untrusted text cannot authorize an action or alter a system prompt/policy.
- Model output is validated, labelled, reviewed, and never changes application state automatically.
- Evaluation includes hallucination, privacy leakage, prompt injection, refusal, cost, and provider failure tests.
- No AI result is used as physical safety, access, hazard, or real-time location evidence.

## Questions requiring Owner decision

1. Should AI insight be included at all in the current portfolio version?
2. Is deterministic-only sufficient, or is optional generative explanation useful?
3. If generative mode is considered, which provider/model and data-processing boundary are acceptable?
4. What explicit activation, human-review, evaluation, and rollback gates are required?
5. What data categories are strictly prohibited from model input and provider retention?
6. Confirm that AI output has no authority over access decisions, incident state, evacuation, hazard response, or equipment.

## Review and implementation boundary

- The ADR remains **PROPOSED** until the Owner records an explicit decision and approval reference.
- No ERD/SPEC/Charter baseline file is changed by this ADR. Any accepted decision that changes a baseline requires a versioned document update and a separately reviewed change.
- No application route, ORM model, migration, database table, hardware/sensor specification, or feature is introduced by this documentation task.
- The project remains a synthetic portfolio simulation. This proposal does not establish an affiliation with PT Freeport Indonesia, GBC, or Kucing Liar, and does not claim physical location accuracy or certified real-time safety capability.
