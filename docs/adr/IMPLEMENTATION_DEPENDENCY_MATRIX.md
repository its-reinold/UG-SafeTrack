# Stage 1 — Implementation Dependency Matrix

**Baseline:** integration/stage0-wave2@1b17d5173879f0adb34ebde404c04ee044847bf6  
**Status:** Planning evidence only; no milestone is declared PASS by this document.

## Prinsip

Roadmap menetapkan dependency order dan mensyaratkan owner approval terhadap OD-01..OD-09 serta permission/API design sebelum Stage 01 exit. Tabel di bawah memetakan gate yang secara langsung dipengaruhi keputusan yang belum terselesaikan. Dokumentasi dan test-plan design boleh dilanjutkan selama tidak menetapkan nilai proposal menjadi aturan project.

## Matriks dependency

| Milestone | Dapat dilakukan sekarang | Blocker keputusan / bukti | Status gate |
|---|---|---|---|
| 00 — Foundation | Dokumentasi dan review artefak existing | Acceptance evidence tetap mengikuti roadmap | Historical baseline; tidak dinilai ulang dalam task ini |
| 00.1 — Governance/docs | Reconciliation documentation, source mapping, ADR index | Review konsistensi dan bukti sesuai roadmap | Tidak diberi PASS baru |
| 00.2 — Runtime readiness | Menyiapkan/menjalankan validasi workstation terpisah | Roadmap baseline menyebut local Docker Compose smoke NOT RUN pada status yang didokumentasikan; tidak diuji ulang di task ini | CONDITIONAL / prior NOT RUN |
| 01 — Architecture and ADR finalization | Konsolidasi ADR, decision register, Owner packet, dependency map | OD-01..OD-09; cross-cutting package/API/error/pagination/role-permission/transaction decisions; explicit Owner evidence | IN PROGRESS; exit BLOCKED |
| 02 — Backend core and database | Non-normative design notes, test plan, repository scaffolding yang tidak membuat schema bisnis | Semua keputusan yang mempengaruhi logical/physical schema, terutama OD-01/02/04/05/06/07/08/09 dan DC-02; approved seed strategy | BLOCKED untuk business models/migration |
| 03 — Authentication, RBAC and audit | Rencana test dan threat-model dokumentasi | Stage 02; EXT-OD-01 (auth/session); CC-04 permission matrix; OD-07 audit actor | BLOCKED untuk auth/RBAC implementation |
| 04 — Master data | Test case design menggunakan synthetic fixture | Stage 02/03; OD-01 cardinality/reassignment; CC-04 permission matrix | BLOCKED untuk business CRUD/constraints |
| 05 — Access engine | A01-A07 test design dan contract planning | Stage 04; OD-01 tag resolution; OD-08 idempotency/replay; DC-02 accepted/rejected checkpoint policy; A07 transaction boundary CC-05 | BLOCKED untuk access event endpoint/service |
| 06 — Tracking engine and simulator | T01-T06 scenarios/test plan non-runtime | Stage 04/05; OD-02 tie-break; OD-03 threshold; OD-06 timestamp/UTC; tag relation OD-01 | BLOCKED untuk tracking business implementation |
| 07 — Emergency management | E01-E05 test-plan documentation | Stage 03/05; OD-04 lifecycle; OD-05 location; OD-06 time; OD-07 audit actor/retention; OD-09 snapshot/isolation | BLOCKED untuk incident schema/service |
| 08 — Dashboard and reporting | Wireframe/report requirements at non-normative level | Stage 03-07; EXT-OD-02 only if push/streaming or latency SLA required; EXT-OD-03 only for optional AI feature | Core dashboard dependent; push/AI conditional |
| 09 — Frontend integration | Non-functional UX planning, simulation disclaimer wording | Stage 03-08; approved API/error/permission contracts CC-02/CC-04; EXT-OD-01 auth; relevant OD contracts | BLOCKED for integrated feature screens |
| 10 — DevOps and E2E hardening | Generic quality/security plan, no unapproved runtime feature | Stage 02-09; approved models/API and runnable business workflows | TRANSITIVELY BLOCKED |
| 11 — Release candidate | Portfolio documentation outline | Stage 10 and all release acceptance evidence | BLOCKED |

## Keputusan yang menjadi dependency langsung

- **OD-01:** Stage 02/04/05/06 — tag relation, master-data assignment, event-time association.
- **OD-02:** Stage 02/06 — tracking event order and T03 result contract.
- **OD-03:** Stage 06/08 — threshold configuration and freshness presentation.
- **OD-04:** Stage 02/07/08/09 — incident status vocabulary/transitions.
- **OD-05:** Stage 02/07/08/09 — incident location nullability/representation.
- **OD-06:** Stage 02/05/06/07/08 — timestamp parsing, ordering, freshness, snapshots and display.
- **OD-07:** Stage 02/03/04/05/07/10 — audit actor and retention.
- **OD-08:** Stage 02/05/06 — idempotency, fingerprint and replay handling.
- **OD-09:** Stage 02/07 — snapshot point and database isolation.
- **DC-02:** Stage 02/05 — access_events checkpoint constraints and ingestion behavior.
- **EXT-OD-01:** Stage 03 — auth/session policy.
- **EXT-OD-02:** Stage 08 — SSE/WebSocket/near-real-time only; basic REST polling is conditional on Owner confirming no latency/push requirement.
- **EXT-OD-03:** Optional AI insight only; core Stage 01 and deterministic dashboard need not wait for generative AI approval.

## Pekerjaan aman yang dapat dilanjutkan

1. Dokumentasi konsolidasi dan permintaan keputusan Owner.
2. Test-plan dan acceptance criteria drafting yang memberi label TBD untuk keputusan yang belum dipilih.
3. QA terhadap Stage 0/runtime baseline secara terpisah, tanpa menganggap hasil lama sebagai eksekusi baru.
4. Architecture discussion yang tidak menambah schema, endpoint, permission atau numeric policy baru.

Tidak boleh dilanjutkan berdasarkan proposal saja: business ORM/schema/migrations, access/tracking/incident endpoints/services, authentication/session runtime, RBAC matrix enforcement, atau AI/push feature.

## Exit rule

Setiap blocker dibuka setelah decision evidence Owner diverifikasi, dokumen normatif diperbarui secara versioned, dan implementasi memiliki PR/test evidence terpisah. Stage 01 tidak otomatis PASS pada saat packet/ADR ditulis.
