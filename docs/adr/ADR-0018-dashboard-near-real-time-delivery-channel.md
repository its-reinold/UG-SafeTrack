# ADR-0018: Near-Real-Time Dashboard Delivery Channel

- **Decision ID:** OD-09
- **Status:** PROPOSED
- **Date:** 2026-12-18
- **Decision owner:** Project Owner (Owner)
- **Prepared by:** GPT-01 — Implementer
- **Baseline:** `main@70d4623d64d6d7ee84b2776f351fd92897732547`
- **Decision origin:** Additional Manager-proposed decision from this assignment; not listed as an open decision in baseline `docs/SPEC.md` §10. The Charter specifies dashboard data but no near-real-time transport or latency target.
- **Related prior draft:** No OD-09 ADR was found in the baseline. PR #3 ADR-0008/0009 cover different topics and do not resolve this decision.
- **Supersedes:** None
- **Superseded by:** None

> **Approval boundary:** This record is a proposal for review. It is not ACCEPTED, does not change the approved baseline, and authorizes no implementation. Only the Project Owner may approve, reject, or revise it.

## Context

The Charter expects an integrated dashboard with database-derived personnel totals, access state, zone distribution, recent events, and simulated incidents. The baseline architecture uses a browser client and a REST API, but it does not define a near-real-time delivery channel, event rate, number of concurrent clients, or latency objective. OD-09 is an additional Manager-proposed decision, not an original SPEC open decision.

The options are polling, Server-Sent Events (SSE), and WebSocket. The choice must follow an Owner-defined user need and support capacity, not an invented sensor or performance assumption.

## Requirements and constraints

- Dashboard values must be derived from authorized persisted application data.
- No channel may claim guaranteed real-time positioning or safety awareness.
- Keep access state distinct from tracking events and incident/personnel status.
- Apply the same backend authorization to initial requests and streamed updates.
- Do not set polling interval, event rate, latency SLA, or concurrent-client target without evidence and Owner approval.
- Preserve a simple fallback path if a persistent connection is unavailable.

## Options considered

### Option A — Periodic polling over REST

The browser periodically requests dashboard summaries or event updates over the existing HTTP API.

**Advantages:** Lowest architectural complexity; reuses the REST API and ordinary authorization; easy to debug, cache, test, and deploy; straightforward fallback when no push channel exists.

**Disadvantages:** Data freshness depends on the chosen interval; repeated requests create overhead when no data changes; polling interval and response size need tuning based on measured demo use.

### Option B — Server-Sent Events (SSE)

The browser opens a persistent HTTP event stream; the server sends one-way updates to subscribed clients. REST remains responsible for reads and commands.

**Advantages:** Matches a dashboard that mainly receives server-to-browser updates; simpler interaction model than bidirectional messaging; browser EventSource handles event delivery/reconnection semantics.

**Disadvantages:** Requires stream lifecycle management, authorization during long-lived connections, reconnect/resume behavior, proxy/time-out configuration, and fan-out control; does not carry client-to-server commands on the same channel.

### Option C — WebSocket

The browser and server maintain a bidirectional connection and exchange messages.

**Advantages:** Supports two-way interactive communication; useful if the product later needs client-driven subscriptions or bidirectional live workflows beyond ordinary REST.

**Disadvantages:** More connection and protocol lifecycle complexity; requires explicit message authorization, heartbeat, reconnect, backpressure/queue, and operational handling; greater maintenance cost when the dashboard primarily consumes updates.

## Initial Manager recommendation

Recommend **Option A (REST polling) for the first version**, because the baseline does not specify a latency SLA or meaningful push requirement. This is not a claim that polling meets any particular real-time target; the interval and request volume must be selected only after a synthetic demonstration workload and Owner requirement exist.

If the Owner requires one-way server-push after that assessment, evaluate **SSE as the next option**. Use WebSocket only if a concrete bidirectional interaction is approved. No WebSocket or SSE implementation is authorized by this ADR.

## Technical consequences

- Polling reuses normal REST read endpoints; no streaming endpoint is required for the initial version.
- The browser should handle in-flight request overlap, stale responses, retry/backoff, and cancellation when a page is hidden or closed.
- If SSE is selected later, the event format, reconnection cursor, authorization checks, connection timeout, fan-out, and proxy support require separate design.
- If WebSocket is selected, message schemas, per-message authorization, connection state, heartbeat, queue limits, and backpressure behavior require additional design.
- Any display must include event timestamps and a clear last-updated indication.

## Security and privacy risks

- Long-lived streams/sockets can outlive permission changes; authorization must be checked or connections revoked appropriately.
- Excessive polling or uncontrolled connections can consume resources.
- Event payloads must be filtered by the viewer's role and contain only synthetic or explicitly authorized data.
- Push notifications can be delayed or dropped; the client must not interpret connection state as proof of safety or location.
- WebSocket APIs do not automatically provide application-level authorization or message validation.

## Documents affected

- `docs/UG-SafeTrack_Project_Charter_v1.0.md`: §§4, 6, and 10.
- `docs/ARCHITECTURE.md`: L1/L2 interaction and future event delivery.
- `docs/SPEC.md`: dashboard requirements if the Owner adds a transport/latency requirement.
- Future API/dashboard contract documentation.

## External references

- MDN, [EventSource](https://developer.mozilla.org/en-US/docs/Web/API/EventSource): browser interface for a persistent, server-to-client event stream.
- MDN, [Using Server-Sent Events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events): SSE is one-way and requires server-side stream handling.
- MDN, [WebSocket API](https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API): browser/server bidirectional communication; the classic WebSocket API does not provide backpressure.

## Validation required before implementation

- The Owner supplies an explicit data-freshness or latency need and demo workload before a channel is selected.
- The implementation demonstrates that data is persisted/authorized and not generated from sensor assumptions.
- Polling tests cover overlap, retry, cancellation, and authorization; SSE/WebSocket tests cover reconnect/permission changes if selected.
- The UI labels data as last updated/last detected and does not claim guaranteed real-time operation.

## Questions requiring Owner decision

1. Is near-real-time delivery a v1 requirement or is periodic refresh sufficient?
2. What measurable freshness/latency target and synthetic workload should be used? No numeric value is selected here.
3. Approve polling for the first dashboard, or require SSE from the outset?
4. Is any bidirectional live workflow actually needed to justify WebSocket?
5. What deployment constraints (proxy, worker count, client scale) should influence the choice?

## Review and implementation boundary

- The ADR remains **PROPOSED** until the Owner records an explicit decision and approval reference.
- No ERD/SPEC/Charter baseline file is changed by this ADR. Any accepted decision that changes a baseline requires a versioned document update and a separately reviewed change.
- No application route, ORM model, migration, database table, hardware/sensor specification, or feature is introduced by this documentation task.
- The project remains a synthetic portfolio simulation. This proposal does not establish an affiliation with PT Freeport Indonesia, GBC, or Kucing Liar, and does not claim physical location accuracy or certified real-time safety capability.
