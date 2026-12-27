# Stage 1 — Owner Decision Packet

**Project:** UG-SafeTrack  
**Baseline:** integration/stage0-wave2@1b17d5173879f0adb34ebde404c04ee044847bf6  
**Status:** PROPOSED — memerlukan keputusan eksplisit Project Owner  
**Decision authority:** Project Owner  
**Dokumen mesin:** [OWNER_DECISION_REGISTER.xml](OWNER_DECISION_REGISTER.xml)

## Tujuan keputusan

Paket ini menyatukan proposal arsitektur dari Draft PR #3 dan #22 tanpa mengubah statusnya menjadi ACCEPTED. Sembilan keputusan canonical OD-01 sampai OD-09 berasal dari SPEC baseline. Tiga proposal tambahan dari PR #22 dipindahkan ke namespace EXT-OD-01 sampai EXT-OD-03 agar tidak mengambil identifier resmi.

Project Owner diminta memilih **ACCEPT**, **REVISE**, atau **REJECT** untuk setiap ID. Setiap keputusan harus menyertakan tanggal dan referensi keputusan. Tidak ada business schema, migration, API bisnis, authentication, atau RBAC yang boleh diimplementasikan hanya berdasarkan rekomendasi dalam paket ini.

## 1. Rekonsiliasi identifier

| Asal proposal PR #22 | Isi historis | ID konsolidasi | Alasan |
|---|---|---|---|
| ADR-0017 / OD-08 | Password hashing dan session strategy | EXT-OD-01 | OD-08 canonical di SPEC adalah idempotency/replay |
| ADR-0018 / OD-09 | Dashboard delivery channel | EXT-OD-02 | OD-09 canonical di SPEC adalah incident snapshot |
| ADR-0019 / OD-10 | AI insight governance | EXT-OD-03 | Proposal tambahan, bukan open decision SPEC |

Alias historis tetap dicatat di XML register. Remapping di atas adalah PROPOSED dan membutuhkan konfirmasi Owner; tidak mengubah histori PR #22.

## 2. Keputusan canonical yang perlu diambil

### OD-01 — Tag assignment cardinality dan histori reassignment

**Alternatif:** (A) current assignment pointer pada tags ditambah audit history; (B) tabel tag-assignment period tersendiri; (C) beberapa tag aktif per personnel.

**Rekomendasi teknis:** Option A untuk prototipe bila satu tag aktif per personnel dan satu personnel maksimal satu tag aktif disetujui. Pilih B jika Owner membutuhkan assignment timeline sebagai data domain yang dapat ditanya langsung. Option C belum didukung kebutuhan baseline.

**Trade-off:** A menjaga 12 tabel tetapi bergantung pada retensi dan integritas audit. B lebih baik untuk query historis tetapi menambah entitas dan migrasi. Owner juga harus menentukan apakah reassignment diperbolehkan ketika personnel derived access state = INSIDE.

**Dampak utama:** tag constraints, scan resolution, transaction serialization, audit, master-data API, dan Stage 04.

### OD-02 — Equal tracking timestamps

**Alternatif:** (A) detected_at lalu server receipt/ingestion time, tie tersisa menjadi AMBIGUOUS; (B) tiga sort keys detected_at DESC, ingested_at DESC, id DESC; (C) AMBIGUOUS untuk semua tie pada source time; (D) trusted monotonic producer sequence.

**Rekomendasi teknis:** Jangan memilih checkpoint pemenang sampai Owner menerima satu policy. Jika Option B dipilih, ID hanyalah technical tie-break yang repeatable, bukan bukti kronologi fisik.

**Trade-off:** Receipt time memberi urutan aplikasi, bukan gerak fisik. ID DESC membuat urutan total tetapi dapat dianggap sebagai kepastian yang sebenarnya tidak ada. Sequence producer membutuhkan kontrak producer yang belum didefinisikan.

**Dampak utama:** kolom ingestion, query ordering, tracking API, tampilan AMBIGUOUS, test deterministik, dan Stage 06.

### OD-03 — Tracking freshness threshold

**Alternatif:** (A) satu global threshold; (B) global threshold dengan optional per-zone override; (C) threshold wajib per-zone; (D) tidak memakai klasifikasi FRESH/STALE.

**Rekomendasi teknis:** Pilih B bila perbedaan antar-zone diperlukan; bila tidak, pilih A tanpa nilai hard-coded. Nilai 300 detik yang pernah disebut di PR #3 hanya proposal demo historis dan bukan baseline/default. PR #22 tidak menetapkan angka.

**Trade-off:** Global lebih sederhana; per-zone lebih fleksibel tetapi menambah konfigurasi dan governance. Tidak ada numeric threshold atau status "not configured" yang boleh diciptakan diam-diam.

**Dampak utama:** configuration, API freshness status, dashboard, trusted clock, dan tests boundary T04/T06.

### OD-04 — Incident lifecycle

**Alternatif:** (A) OPEN → CLOSED, CLOSED terminal; (B) OPEN → ACTIVE → RESOLVED → CLOSED dengan reopen terkendali ke ACTIVE; (C) free-form status.

**Rekomendasi teknis:** A adalah state machine terkecil. Pilih B hanya bila Owner memang membutuhkan workflow aktif/resolusi/closure dan reopen. C tidak direkomendasikan.

**Trade-off:** B meningkatkan jejak workflow dan memperbaiki mekanisme reopen, tetapi membutuhkan definisi status, role, alasan, audit, dan lebih banyak test. Status incident tetap terpisah dari status setiap incident_personnel. CLOSED/RESOLVED tidak membuktikan kondisi fisik aman.

**Dampak utama:** incident status model, transition API/domain service, role matrix, frontend, dan Stage 07.

### OD-05 — Incident location representation

**Alternatif:** (A) zone FK wajib; (B) zone FK nullable dengan UNKNOWN/unspecified eksplisit; (C) site/checkpoint/koordinat/geometri/free text.

**Rekomendasi teknis:** Gunakan zone sintetis saja untuk v1. Owner harus menentukan apakah lokasi wajib atau boleh UNKNOWN. Jangan menyimpulkan lokasi incident dari tracking event atau checkpoint detection.

**Trade-off:** FK wajib lebih mudah divalidasi tetapi tidak dapat mewakili incident tanpa lokasi; nullable menjaga unknown case tetapi perlu kontrak tampilan dan query. Koordinat/geometri tidak didukung scope dan dapat menyiratkan presisi fisik.

**Dampak utama:** nullability, foreign key, incident API, UI labels, dan Stage 07.

### OD-06 — Event timestamp / UTC policy

**Alternatif:** (A) naive local timestamp; (B) timezone-aware UTC dengan source time dan server ingestion time terpisah; (C) server time saja.

**Rekomendasi teknis:** B. Timestamp input harus memiliki offset, disimpan sebagai instant UTC, dan presentation timezone dapat memakai Asia/Jakarta. Access ordering tetap server-authoritative; tracking mempertahankan source detected_at dan server-generated ingestion time.

**Trade-off:** B mempertahankan source detection time sekaligus receipt time. Server-only membuang konteks deteksi; naive local time ambigu. PR #3 menyebut 60 detik future skew, sedangkan PR #22 sengaja tidak memilih angka. Tidak ada toleransi numerik yang dipilih.

**Dampak utama:** timestamp columns, parsing/serialization, event ordering, freshness, snapshot, reports, dan Stage 05–07.

### OD-07 — Audit actor dan retention

**Alternatif actor:** (A) actor_user_id nullable saja; (B) actor_type USER/SYSTEM plus user reference optional dan system source; (C) dedicated service-account user.  
**Alternatif retention:** tidak melakukan automatic purge sebelum policy disetujui; atau menetapkan schedule dan archive/disposal/legal-hold policy.

**Rekomendasi teknis:** B untuk actor model. Tidak mengaktifkan purge otomatis sebelum Owner menyetujui retention schedule. Tidak ada durasi numerik dalam proposal konsolidasi.

**Trade-off:** Actor type menghindari atribusi sistem sebagai manusia. Retensi tanpa batas memperbesar exposure/storage; retensi terlalu pendek menghilangkan bukti. Audit harus append-only pada application layer dan tetap tidak boleh diklaim kebal terhadap database owner.

**Dampak utama:** audit schema, access control, event redaction, atomic audit writes, archival, dan Stage 02/03/04/05/07/10.

### OD-08 — Idempotency, replay protection, dan canonical event ordering

**Alternatif:** (A) mengabaikan retry; (B) Idempotency-Key + canonical payload fingerprint dan unique scope; (C) infer duplicate dari isi/waktu event.

**Rekomendasi teknis:** B. Key yang sama dan payload yang sama mengembalikan hasil event yang tersimpan; key yang sama dengan payload berbeda menghasilkan conflict. Terapkan pada accepted dan rejected attempts yang masuk ke kontrak.

**Trade-off:** B menghindari duplikasi dan replay tanpa menghapus dua scan sah yang kebetulan mirip. Membutuhkan scope key, penyimpanan fingerprint, retention, dan concurrency behavior yang jelas.

**Dampak utama:** event persistence/ledger, ingestion API, access service, tracking service, dan Stage 05/06.

### OD-09 — Incident snapshot point dan isolation semantics

**Alternatif:** (A) READ COMMITTED per statement; (B) REPEATABLE READ satu MVCC snapshot; (C) SERIALIZABLE dengan retry semantics.

**Rekomendasi teknis:** B, dengan satu transaction dimulai pada REPEATABLE READ sebelum pembacaan access state; tulis incident, incident_personnel snapshot, dan audit dalam unit of work yang sama.

**Trade-off:** READ COMMITTED dapat menghasilkan mixed snapshot lintas statement. SERIALIZABLE lebih kuat tetapi membutuhkan penanganan serialization failure. REPEATABLE READ menawarkan satu view yang konsisten untuk snapshot.

**Dampak utama:** isolation level, snapshot timestamp, atomic commit/rollback, concurrency tests, dan Stage 07.

## 3. Proposal ekstensi

### EXT-OD-01 — Authentication/session strategy (alias historis PR #22: OD-08)

Alternatif yang dipertahankan: Argon2id + opaque server-side session; Argon2id + access/refresh token rotation; bcrypt + token. Rekomendasi awal adalah Argon2id dan opaque server-side session untuk browser-first v1, dengan server-side throttling dan generic failures. Hash costs, TTL, rate-limit windows, lockout dan recovery belum ditentukan. Keputusan ini wajib sebelum Stage 03 authentication implementation. Remapping ID sendiri perlu konfirmasi Owner.

### EXT-OD-02 — Dashboard transport (alias historis PR #22: OD-09)

Alternatif: REST polling, SSE, WebSocket. Rekomendasi awal polling untuk v1 jika tidak ada latency/push requirement yang disetujui; SSE untuk kebutuhan server-to-browser; WebSocket hanya bila ada interaksi bidirectional yang terukur. Tidak ada polling interval atau SLA yang diasumsikan. Remapping perlu konfirmasi Owner.

### EXT-OD-03 — AI insight (alias historis PR #22: OD-10)

Alternatif: deterministic-only; deterministic plus optional generative (default OFF); generative default. Rekomendasi awal adalah deterministic sebagai sumber authoritative dengan generative hanya sebagai extension yang diaktifkan Owner dan direview manusia. AI tidak boleh mengubah state, memutuskan akses, mengarahkan evakuasi atau mengontrol equipment. Remapping perlu konfirmasi Owner; ini tidak memblokir core Stage 01.

## 4. DC-02 — Accepted/rejected checkpoint reference

Temuan GPT-02 pada PR #21 berstatus HIGH / BLOCKED / NOT_VERIFIED. ERD ACCESS_EVENTS sudah memberi checkpoint_id nullable untuk unresolved checkpoint dan menyimpan submitted_checkpoint_code, tetapi ERD section 4 item 2 masih mensyaratkan registered checkpoint tanpa pengecualian yang eksplisit.

**Alternatif yang perlu dipilih:**
- A — checkpoint_id wajib untuk semua event. Referensial sederhana, tetapi rejected scan yang checkpoint-nya tidak dikenal tidak dapat disimpan dan bertentangan dengan A06.
- B — checkpoint_id nullable untuk rejected unresolved attempts, dengan submitted_checkpoint_code dan rejection reason. Accepted event harus selalu menunjuk checkpoint terdaftar; FK tetap memvalidasi setiap checkpoint_id non-NULL.
- C — pisahkan raw rejected attempt/inbox dari normalized access_events. Lebih terisolasi, tetapi menambah entity/pipeline/retention/query.

**Rekomendasi teknis:** pertimbangkan B. Ini menjaga bukti rejected scan sekaligus menjaga FK untuk resolved references. Candidate conditional constraint seperti “accepted implies checkpoint_id IS NOT NULL” hanya contoh opsi desain, bukan constraint yang disetujui.

**Implikasi:** API harus menyimpan rejected attempt saat resolusi gagal dan tidak mengubah access state; UI harus menandainya rejected/unresolved; retention mengikuti A06; tests harus membuktikan accepted+unknown tidak terjadi dan rejected+unknown tersimpan dengan FK NULL/raw code/reason. Tracking T01 tetap memerlukan checkpoint valid dan tidak otomatis mewarisi aturan retention access event.

**Gate:** jangan membuat physical constraint/migration atau menandai DC-02 CLOSED sebelum Owner memilih alternatif dan menyetujui revisi versioned ERD/SPEC.

## 5. Cross-cutting contracts yang juga memerlukan keputusan

1. **CC-01 Modular monolith/package boundaries:** core, api/v1, services, repositories, models, db; arah dependency API → service → repository → ORM → PostgreSQL. Repository tidak commit transaksi dan tidak membangun HTTP response.
2. **CC-02 API versioning/error envelope:** business route /api/v1; /health dan /ready tetap di luar prefix; stable error code/message/details/request_id; tidak membocorkan stack, SQL, driver, credential atau hostname.
3. **CC-03 Pagination/order:** draft mengusulkan default 50, maximum 100, cursor/keyset untuk event append-only, stable immutable order, next_cursor/has_more. Angka dan bentuk final perlu Owner.
4. **CC-04 Role/permission matrix:** Administrator, Safety Officer, Supervisor, Viewer; simulator adalah machine producer terautentikasi, bukan human role. Matriks role × endpoint wajib lengkap dan disetujui.
5. **CC-05 Transaction boundary:** A07 access state check dan insert event atomik dengan per-person serialization; E02 incident snapshot memakai isolation yang disetujui dan commit atomik.
6. **CC-06 Synthetic seed-data:** deterministic test fixtures; demo seed hanya dev/demo dan idempotent; tidak ada default admin password, real personnel, data internal, layout tambang, atau production RFID.

## 6. Tindakan yang diminta dari Project Owner

Untuk setiap ID pada register XML, catat keputusan eksplisit:

- OD-01 sampai OD-09: satu jawaban ACCEPT / REVISE / REJECT per ID canonical.
- EXT-OD-01 sampai EXT-OD-03: konfirmasi remapping alias dan apakah extension masuk scope.
- DC-02: pilih A/B/C dan setujui policy accepted/rejected sebelum schema.
- CC-01 sampai CC-06: accept/revise/reject atau catat keputusan terpisah.

Format bukti yang dibutuhkan:

| Field | Nilai yang harus dicatat |
|---|---|
| Decision ID | OD-xx / EXT-OD-xx / CC-xx / DC-02 |
| Owner response | ACCEPT / REVISE / REJECT |
| Approved/required changes | Rumusan keputusan atau revisi spesifik |
| Owner identity | Project Owner |
| Decision date | Tanggal eksplisit |
| Reference | Issue/comment/document/meeting record |
| Baseline revision needed | Ya/Tidak dan file version |

## 7. Aturan implementasi dan status

- Semua 9 official OD dan seluruh extension tetap **PROPOSED** sampai bukti Owner diverifikasi.
- PR konsolidasi ini bukan persetujuan dan bukan izin implementasi.
- SPEC, ERD, ARCHITECTURE, Charter, backend, frontend, simulator, workflow, schema dan migration tidak diubah oleh paket ini.
- Tidak ada milestone yang boleh diberi PASS hanya karena ADR/documentation sudah ditulis.
- Setelah keputusan Owner, lakukan versioned revision dokumen normatif, update dependency gate, kemudian implementasi melalui PR terpisah.
- Synthetic portfolio boundary tetap berlaku: tidak ada real-worker data, real mine layout, production integration, atau klaim physical safety/location.

## Sumber draft dan QA

- [PR #3 — ADR-0001 sampai ADR-0009](https://github.com/its-reinold/UG-SafeTrack/pull/3)
- [PR #22 — ADR-0010 sampai ADR-0019](https://github.com/its-reinold/UG-SafeTrack/pull/22)
- [PR #21 — Independent QA / DC-02 evidence](https://github.com/its-reinold/UG-SafeTrack/pull/21)

Dokumen XML adalah sumber machine-readable untuk field dampak, dependency, provenance, status, dan approval requirement per keputusan.
