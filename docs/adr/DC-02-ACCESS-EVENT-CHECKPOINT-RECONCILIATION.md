# DC-02 — Reconciliation of Access Events and Unresolved Checkpoints

**Status:** HIGH / BLOCKED / NOT_VERIFIED  
**Decision authority:** Project Owner  
**Baseline:** integration/stage0-wave2@1b17d5173879f0adb34ebde404c04ee044847bf6  
**Source QA:** [PR #21 — G02-A Wave 3 retest](https://github.com/its-reinold/UG-SafeTrack/pull/21), final head `217b39f13d0f70cbd7dcc86e41bffcbef8547363`

## 1. Temuan dan bukti

SPEC §2 mendefinisikan access event sebagai ENTRY/EXIT attempt dan menyatakan accepted maupun rejected attempts dipertahankan. A06 mengharuskan rejected attempt dan rejection reason tetap tersimpan; untuk unknown tag/personnel, event harus tetap dapat disimpan walaupun resolved FK tidak tersedia.

ERD ACCESS_EVENTS sudah menunjukkan:
- personnel_id nullable untuk unresolved rejected scan;
- tag_id nullable untuk unknown tag;
- checkpoint_id nullable untuk unresolved checkpoint;
- submitted_tag_uid dan submitted_checkpoint_code sebagai raw synthetic identifiers.

Namun ERD section 4 item 2 menyatakan access event memerlukan registered checkpoint secara tidak bersyarat. Kalimat ini berkontradiksi dengan kolom checkpoint_id nullable dan kewajiban A06. GPT-02 melaporkan DC-02 HIGH / BLOCKED / NOT_VERIFIED karena tidak ada approved physical business schema/migration yang dapat membuktikan pilihan constraint.

## 2. Alternatif yang harus dipertimbangkan

### Option A — Checkpoint FK wajib untuk semua access event

Setiap baris access_events harus memiliki checkpoint_id non-NULL yang mereferensikan checkpoint terdaftar.

**Kelebihan:** integritas relasional sederhana; tidak ada event tanpa checkpoint reference.

**Kekurangan:** checkpoint code yang tidak dikenal tidak dapat direkam sebagai rejected attempt. Ini menghilangkan bukti input yang gagal di-resolve dan bertentangan dengan retention rejected attempt pada A06. API mungkin gagal menyimpan rejection sebelum audit dapat dilakukan.

### Option B — Nullable FK untuk rejected unresolved, raw submitted code dipertahankan

checkpoint_id boleh NULL khusus untuk rejected attempt yang checkpoint-nya tidak dapat di-resolve. submitted_checkpoint_code dan rejection_reason menyimpan konteks input. Accepted event harus selalu memiliki FK ke checkpoint terdaftar. Setiap checkpoint_id non-NULL tetap tunduk pada foreign key ke checkpoints.

**Kelebihan:** mempertahankan rejection evidence sesuai A06; menjaga referential integrity bagi setiap reference yang berhasil di-resolve; memisahkan input yang dikirim dari canonical entity reference.

**Kekurangan:** validasi accepted/rejected harus konsisten pada service/API dan kandidat conditional constraint perlu diuji; query/report harus membedakan unresolved rejection dari event dengan checkpoint valid.

Candidate rule untuk dievaluasi, bukan keputusan schema: accepted event mengharuskan checkpoint_id non-NULL; rejected unresolved boleh null dan menyimpan submitted code/reason. Active/registered status checkpoint tetap perlu validation rule yang disepakati.

### Option C — Pisahkan raw rejected attempt/inbox dari normalized access_events

Simpan seluruh scan input di raw-attempt ledger, lalu hanya accepted/resolved events masuk ke normalized access_events.

**Kelebihan:** memisahkan raw evidence dari domain event dan dapat memudahkan retensi/validasi terpisah.

**Kekurangan:** menambah tabel/entitas atau pipeline di luar logical model 12 tabel; memerlukan aturan korelasi, duplicate handling, retention, query, dan audit tambahan; perubahan model harus melalui versioned ERD/SPEC.

## 3. Dampak per lapisan

| Area | Dampak dan kebutuhan |
|---|---|
| Database | Option B mempertahankan FK checkpoint_id → checkpoints untuk nilai non-NULL. NULL hanya diperbolehkan untuk rejected unresolved jika Owner setuju. Conditional CHECK/trigger/constraint strategy belum dipilih. |
| API contract | Checkpoint code yang tidak resolve harus menghasilkan rejected attempt yang tetap tersimpan. API response/status code, stable rejection code, dan raw code validation harus ditetapkan. |
| Domain service | Resolve checkpoint sebelum accepted transition. Unresolved attempt dicatat rejected; tidak boleh mengubah derived access state. Write rejection dan audit harus konsisten/atomik. |
| Foreign keys | FK yang nullable tetap valid untuk semua non-NULL values; tidak berarti referensi checkpoint boleh menunjuk row yang tidak ada. |
| Retention | Rejected attempt dipertahankan sesuai A06 dan policy audit/event retention yang disetujui. Jangan buang raw submitted code yang diperlukan untuk menjelaskan rejection sebelum retention owner policy ditetapkan. |
| Frontend | Tandai sebagai Rejected / Unresolved checkpoint. Raw submitted code bukan lokasi canonical dan tidak boleh tampil sebagai checkpoint terdaftar. |
| Testing | Accepted + registered checkpoint berhasil; accepted + unknown checkpoint tidak diterima; rejected + unknown checkpoint tersimpan dengan checkpoint_id NULL serta submitted code/reason; rejected tidak mengubah state; FK menolak invalid non-NULL ID. |

**Pemisahan penting:** DC-02 membahas retensi access attempts. Tracking T01 tetap mengharuskan tag/personnel association dan checkpoint valid untuk tracking event yang diterima. Jangan menerapkan pengecualian raw rejected access attempt secara otomatis ke tracking_events.

## 4. Rekomendasi teknis tanpa mengambil keputusan Owner

Option B adalah kandidat paling konsisten dengan A06 dan bentuk logical ERD yang sudah ada: accepted events harus punya checkpoint yang terdaftar; rejected events boleh mempertahankan submitted checkpoint code dengan checkpoint_id NULL bila resolusi gagal. Ini mempertahankan FK untuk relasi yang berhasil diselesaikan dan tidak membuang rejected evidence.

Rekomendasi tersebut **bukan** keputusan final dan tidak memilih implementasi CHECK constraint, trigger, partial constraint, separate raw table, atau aturan fisik. Option A dan C tetap tersedia untuk keputusan Owner.

## 5. Pertanyaan wajib untuk Project Owner

1. Apakah accepted access event wajib memiliki checkpoint_id yang menunjuk checkpoint terdaftar dan aktif?
2. Apakah rejected event dengan checkpoint yang tidak dikenal boleh disimpan dengan checkpoint_id NULL?
3. Field raw submitted_checkpoint_code dan rejection_reason apa yang wajib dipertahankan?
4. Apakah Option B diterima, atau Owner memilih Option A/C?
5. Constraint mana yang harus menjamin accepted event tidak memiliki checkpoint_id NULL?
6. Berapa retention rejected attempt dan siapa yang boleh membaca/export record itu?
7. Bagaimana API mengembalikan rejection yang sudah berhasil disimpan?

## 6. Gate

DC-02 tetap **BLOCKED / NOT_VERIFIED** sampai:
- Owner memberikan keputusan eksplisit dengan ID DC-02 dan tanggal/reference;
- ERD/SPEC diperbarui dalam perubahan versioned terpisah setelah keputusan;
- schema/migration proposal direview secara independen;
- test PostgreSQL membuktikan accepted/rejected/FK/retention/state invariants.

Paket konsolidasi ini tidak mengubah ERD, SPEC, model, endpoint, migration, atau data runtime.
