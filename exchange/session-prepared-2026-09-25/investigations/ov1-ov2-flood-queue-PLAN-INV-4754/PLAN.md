*Saved by the orchestrator from investigator 4754 (OV-1 and OV-2 plan)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# PLAN — OV-1 (the flood queue is never deleted from: a drained row is marked and its words removed) and OV-2 (a queued web report's "the guidance was shown" record). Investigator 4754.

## Basis

- **Tips read.**
  - `main` = `origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e`, in my detached worktree `<S>/4754/wt`. W2's *local* `main` ref is `cc207fd5` (stale); I pinned the sha and never used the ref.
  - `claude/r17-integration` = `d3c31be4c45adb9e415cb00cef0437f7988480dd`: read through `git diff --stat main..d3c31be4` and two detached worktrees, `<S>/4754/wt17` (my throwaway probe) and `<S>/4754/wt17clean` (unmodified, used for partition math).
  - `damper.py`, `intake/worker.py`, `intake.py`, `quarantine_read.py` and `triage/handoff.py` are byte-identical on both tips; neither file appears in the r17 diff.
  - C (records checkout, read-only) at `83721028b`: ruling 160 and the hand's reading (`exchange/RULINGS_2026-09-30.md:282-296`); investigator 4650's report, read whole (the Read tool shows 484 lines, the brief says 483, which is not material); door 4651 lines 21-23; EM-2's plan; the program.
- **Effort.** Extra-high, as my definition pins it; the founder asked for high.
- **Measurements.** Worker 4754, container `spine-intake-test-pg-4754` only, runs one at a time; the container is gone at the end. Clock times are from `date`, in IST.
- **Where the brief or the record differs from the bytes:**
  1. R-S1.overflow-delete (`CAPABILITY_LEDGER.md:335`) and report 4650 cite the DELETEs at `damper.py:977, 1012, 1100`. At `main` they are at `:979-982` (census W1), `:1014-1017` (W2) and `:1102-1105` (W3).
  2. "a post-flood submit is WHOLLY LOST" (`BOOK_V_THE_GAP_LIST.md:1581`, and the ledger row's text). My re-drive at `main` supports 4650's corrected wording: no acknowledged queued report was deleted; every new submission after the flood answered 500 and was not stored. It adds one fact no record carries: **an emergency-worded submission after the flood also answered 500**, so its sender got the "Not received" banner and no deflection screen (§0.1).
  3. The brief says EM-2's witnesses were "committed today". They are not on `claude/r17-integration` at `d3c31be4`: the diff from `main` touches no `test_sms_inbound.py`, `intake.py` or `tripwire.py`. Where they are is not established.
  4. The brief says `test_access_matrix` "gains the witness that the restricted role DRAINS". I plan that witness as the end-to-end test, where it has signal. A copy inside the matrix would be redundant with it under `TESTING_DOCTRINE.md` §1 (S2), so the matrix file stays untouched and its DELETE-false rule (`test_access_matrix.py:411-451`) holds as law.
  5. 0116's comment says "the stores are INSERT-only by trigger" (`0116:29-30`). `spine.intake_overflow` has no trigger at `main` (4650's catalog read), so it is operational storage inside the spine schema. That is not a defect; it is why OV-1 adds a guard.
- **My slips, disclosed:**
  - One background probe run chained a guarded `cd "$S/wt17" || exit 9`. The standing brief forbids `cd` in command chains. It took effect in my scratch tree only; afterwards I used a Python runner with `cwd=`.
  - One probe launch ran from the session's working directory, the continuation worktree, not my tree. It ran that tree's unchanged tests on my container. Its output is set aside as `probe-v2-DISCARDED-ran-from-wrong-tree`, and `git status --porcelain` of that tree afterwards was empty (`PYTHONDONTWRITEBYTECODE=1`).
  - **The harness refused a foreground `sleep 45; cat …`.** I did not re-issue it in any form.
  - A generated script of mine had a quoting syntax error. It failed before any container started, and I fixed the line.
  - The throwaway prototype in `wt17` was measurement only and is deleted with its worktree. It is kept as evidence in `<S>/4754/probe-v3/probe_product.diff` (sha256 prefix `6c6e609c34f3e15a`) and the probe migration beside it (prefix `1e2e35f4bf918ec1`).

## §0 What exists

### 0.1 The failure, re-driven at `main` as the restricted role (brief item 1)

- **How I ran it.** Script `<S>/4754/redrive_4754.py`; output `redrive_4754.out`; finished 21:32:57 IST.
  - Unchanged product code; tenant is the fictional seed `00000000-…-0001`; reporter `member-4754@example.edu`.
  - The restricted role is taken by the incumbent idiom `make_conninfo(db_util.DSN, options="-c role=spine_app")` (`test_governed_handoff.py:432-448`). Live read: `current_user=spine_app`, `session_user=postgres`, `rolsuper=false`, `rolbypassrls=false`. Privileges: `has_table_privilege('spine_app','spine.intake_overflow','DELETE')=false`, `UPDATE=true`.
- **The flood.** 20 `POST /api/reports` were all `admitted`. Two more were queued, verbatim bodies:
  - `{"disposition":"queued","card_id":null,"report_id":null,"emergency_redirect":false,"safety_line_elevated":false}`
  - the emergency-worded text answered the same with `"emergency_redirect":true`.
- **The wait.** Real, 61.0 s.
- **The standing drain's own beat.** `worker._connect(restricted)` then `drain_tick` raised `InsufficientPrivilege: permission denied for table intake_overflow` (SQLSTATE 42501), not in `damper.WORLD`. The chain: the poison arm's DELETE at `damper.py:1014` (census W2), in context the transfer's DELETE at `:979` (census W1). Nothing moved: queue 2, reports 20, quarantine 0.
- **The next submission (ordinary).** `500 Internal Server Error`, twice. Its text is in neither `spine.reports` nor the queue.
- **The next submission (emergency-worded).** `500`, and not stored.
- **The real worker process** (`run_forever` as a subprocess on the restricted DSN) exited 1 with `psycopg.errors.InsufficientPrivilege: permission denied for table intake_overflow`.
- **The poison arm as the restricted role** (a legacy malformed row, the incumbent `test_data_failures_are_still_poison` shape). The chain was `InsufficientPrivilege` (W2 DELETE) with context `ValueError: provenance must carry {source, chain, time} — missing 'source'`. Queue unchanged, quarantine 0. **So a missing permission enters the poison arm today** (4650's companion finding); only the second failed DELETE rolls the false dead letter back.
- **Control as the owner role.** `drain_tick` answered `{"drained": 2, "swept": 0, "expired_keys": 0, "age_seconds": null}`, the malformed row was quarantined, and the next POST answered `admitted`.
- **What a person was told, and what became of their words:**
  - During the flood the web page showed the queued banner (`ReportPage.tsx:169-181`), or for the emergency text the deflection screen's queued paragraph (`:218-224`). The words were kept in the queue, never became a report, and never reached an operator.
  - After the flood the page showed `Not received. The send failed and this page cannot retry for you durably…` (`:153-159`). The words were not stored, even when emergency-worded; that person got no deflection screen, only the standing safety line if it was elevated or focused (`:108-123`).

### 0.2 The queue, its states and its only writers

- **Table** `spine.intake_overflow` (`0004:129-142`):
  - `overflow_id uuid PK DEFAULT gen_random_uuid()`, `tenant_id` FK to tenants, `payload jsonb NOT NULL`, `priority` CHECK in the three lanes, `enqueued_at`, `drained_at timestamptz`.
  - RLS enabled and forced; policy `tenant_isolation USING (tenant_id = spine.current_tenant())`.
  - `not_before` (`0012`).
  - `source_channel` is GENERATED from `payload->>'source_channel'` (`0010:69-74`; widened to `member_sms` by `0100:131-137`). A scrubbed payload `'{}'` therefore derives `source_channel = NULL`.
- **Person-bearing data.** Only `payload` holds the person's words or contact: `content_text`, `reporter_ref`, `provenance{source,chain,time}`, `occurred_at`, `verification_tier`, `source_channel` (`damper.py:869-875`).
- **Transitions today.**
  - INSERT: `damper.py:889-902`.
  - DELETE in three places:
    - W1 (`:978-982`), after a transfer to a report;
    - W2 (`:1014-1017`), the poison arm, after a quarantine INSERT;
    - W3 (`:1102-1105`), the unchanneled sweep.
  - No product UPDATE. `drained_at` has no production writer (`git grep` at `main` finds none; `0021:45-53` says so and keeps the filter "because a future drain could use it").
- **Transactions.**
  - Each row's claim `FOR UPDATE SKIP LOCKED`, its `intake_report` (card, envelope, report and `report.received` staged in one transaction, `intake.py:145-177`) and its removal commit together (`damper.py:935-985`).
  - The poison arm runs in a fresh transaction (`:1002-1017`).
  - Classification: `if "id" not in claimed or isinstance(exc, WORLD): raise` (`:998-999`). `WORLD` is defined at `:139-140`, and `psycopg.errors.InsufficientPrivilege` is outside it.
- **Locks.**
  - Arrival: `pg_advisory_xact_lock(hashtext('tenant:channel'))` for the whole of `submit_report`, with the opportunistic drain inside it as a savepoint (`:782-807`).
  - Worker: `pg_try_advisory_xact_lock` on the same key per row (`worker.py:149-173`).
  - The sweep takes no advisory lock (`damper.py:1083-1105`).

### 0.3 Every reader of the queue, and how it tells active from finished today (brief item 2)

Today "finished" means "absent", because every drain branch deletes.

| reader | bytes | today | after OV-1 |
|---|---|---|---|
| claim, the three lanes in law order | `damper.py:518-525` `_CLAIM_SQL` | tenant plus channel; absence | `AND drained_at IS NULL` (and a finished row's channel is NULL) |
| backlog (pressure, capped at the cap) | `:543-545` `_BACKLOG_COUNT_SQL` | tenant-wide, **no channel**; absence | `AND drained_at IS NULL` |
| age | `:1403-1407` | tenant; absence | `_AGE_SQL` with `AND drained_at IS NULL` |
| unchanneled sweep claim | `:1085-1089` | `source_channel IS NULL`; absence | `AND drained_at IS NULL`, **required**: a finished row's channel is NULL |
| worker `_queued_channels` | `worker.py:110-115` | `source_channel IS NOT NULL` | `AND drained_at IS NULL` |
| worker `_still_queued` | `worker.py:120-129` | channel and `not_before` | `AND drained_at IS NULL` |
| console `console.intake_backlog` | `0020:36-50`, `0023` (`WHERE drained_at IS NULL`); read at `console/queue.py:186-187` | a filter on a column nothing sets | **unchanged: already right** |
| quarantine read / re-admit | `console/quarantine_read.py:152-157`, `damper.py:1264-1338` | reads `staging_quarantine` only; source marker `INTAKE_SOURCE="spine.intake_overflow"` (`damper.py:1120`), required equal at `:1304`, imported at `quarantine_read.py:128`, `readmittable` at `:298` | unchanged: the table keeps its name, so the marker stays true |
| quarantine identity | `0110:72-74`, `UNIQUE (tenant_id, staging_row->>'overflow_id') WHERE reconciled_at IS NULL` | one open dead letter per queue row | unchanged, kept as a belt |
| the apply harness | `db/apply_harness.py:1988-2031` | inserts and reads active rows as `spine_app`; index-name census of 4 (`:1996-2003`) | unchanged: same four names |

- **Indexes:**
  - `intake_overflow_claim_by_channel` (`0010:77-83`);
  - `intake_overflow_age (tenant_id, enqueued_at)` (`0008:84-85`);
  - `intake_overflow_unchanneled … WHERE source_channel IS NULL` (`0010:90-92`);
  - `reports_admission_window` (`0008:89-90`).
- **Tests naming the table.** Line counts from `git grep -c intake_overflow` at `main`:
  - `test_damper` 60, `test_drain_worker` 15, `test_console` 13, `test_console_quarantine` 7, `test_migrations` 5, `test_sms_help` 3, `test_api` 2, `test_triage` 1, `test_console_design` 1;
  - web: `Quarantine.tsx` 1 and its test 2.
  - Which of these encode deletion is measured in §4.2.

### 0.4 The admitted path's render record (for OV-2)

- **The route.** `POST /api/reports/{report_id}/deflection-rendered` (`app.py:411-518`) takes no session and is keyed by `report_id`. It:
  - locks the card `FOR UPDATE`;
  - refuses a report not from `member_web` (409) and an overlay that is not live (409);
  - dedups by staged count;
  - stages `redirect.deflection_sealed` with payload `{"surface":"member_web","report_ref":<id>,"_actor":{"type":"system_job","ref":"member_web_surface"}}`;
  - CASes the overlay `engaged → contact_attempted` and stages `redirect.contact_attempted` with the same payload.
- **The queued path.** It returns `emergency_redirect` with no id (`app.py:641-648`). The page skips the post-back when `reportId === null` (`ReportPage.tsx:198-208`). The drain passes no receipt (`damper.py:946-977`).
- **A binding constraint on OV-2.** The governed handoff (0127, on `main`) accepts a web source only when the `contact_attempted` staged payload *equals* the admitted bytes, a prior `deflection_sealed` with the same bytes exists, and the report's channel is `member_web` (`triage/handoff.py:625-671`, the checks at `:633-650`). OV-2's seals must therefore carry **exactly** the admitted payload.
- **What is witnessed today:**
  - the admitted seal: `test_api.py:146-195`, `test_deflection_channel.py`, and journey 1 ⑥ at `test_journey_1_member_reports.py:641-653` (r17), which pins `{"sealed": true, "already_sealed": false}` and then `…true}`;
  - a queued report gets the deflection flag: `test_api.py:128-144`, `:197-214`;
  - scrubbing: the F4 plaintext test `test_damper.py:603-627`;
  - two drainers: F3 `:537-576`;
  - one dead letter: 0110's `:798-907`.
  - As the restricted role, only `test_deflection_channel.py:273-292` (the render route under `SET ROLE`) and the grant matrix run. **Nothing drives the queue as `spine_app`.**

## §1 The design

### 1.1 OV-1: the terminal mark and the scrub (migration `01NN`)

`db/migrations/01NN_the_flood_queue_is_never_deleted_from.sql` (the number is assigned at integration), one transaction:

1. **The mark reuses `drained_at`.** It is the column the console view and its column grant already read (`0020:36`, `:46`; `0023`), so no reader of the backlog changes. It is set to the database's `now()` (ruling 132).
2. **The link.** `ADD COLUMN report_id uuid` with `CONSTRAINT intake_overflow_finished_names_its_report FOREIGN KEY (tenant_id, report_id) REFERENCES spine.reports (tenant_id, report_id)`. The composite key is required by `test_tenant_coherence`; the parent key `reports_tenant_report_unique` already exists (`0004:89-90`).
   - A row finished by a dead letter carries `report_id NULL`. The quarantine already names the queue row by `staging_row->>'overflow_id'` (both writers stamp it, `damper.py:1008-1011`, `:1097-1100`; 0110 keys on it). A back-link to the quarantine would need a new UNIQUE on `staging_quarantine`, so it is not added (D2).
3. **The CHECK.** `CONSTRAINT intake_overflow_a_finished_row_holds_no_words CHECK ((drained_at IS NULL AND report_id IS NULL) OR (drained_at IS NOT NULL AND payload = '{}'::jsonb))`.
4. **The guard.** `CREATE FUNCTION spine.intake_overflow_finished_is_final()` raises `a finished queue row does not change: its words are gone and what it became is its record` when `OLD.drained_at IS NOT NULL`. It is attached as `BEFORE UPDATE` row trigger `intake_overflow_finished_is_final`, `ENABLE ALWAYS`. It refuses un-marking and every other write to a finished row. DELETE is barred for the runtime by the missing grant (`0116:50`), and no DELETE refusal is added for the owner (D1).
5. **The indexes.** All three queue indexes are re-created *under the same names* and made partial on the active set:
   - `claim_by_channel … WHERE drained_at IS NULL`
   - `age (tenant_id, enqueued_at) WHERE drained_at IS NULL`
   - `unchanneled (tenant_id, enqueued_at) WHERE source_channel IS NULL AND drained_at IS NULL`

   That is three `DROP INDEX` / `CREATE INDEX` pairs. Measured under the probe:
   - a claim that forgets `drained_at IS NULL` falls to `Seq Scan on intake_overflow` and the incumbent `test_drain_claim_is_indexed_at_flood_scale` reds (`<S>/4754/probe-v3/sigma4_claim_plan.out`);
   - a backlog read that forgets it reds the incumbent `test_a_neighbours_flood_does_not_slow_this_tenants_intake` (`sigma5_backlog_plan.out`).

   So "every reader reads active the same way" (the hand's reading of 160) gets teeth from the plan tests that already exist.
   - 0008's rule for live traffic ("index creation goes CONCURRENTLY", `0008:59-67`) does not bind yet: T0, fictional campus, no live traffic. Say so in the header.
6. **Existing rows.** `schema_migrations` insert. No data UPDATE: every existing row has `drained_at NULL` (no writer, above), so ADD CONSTRAINT validates them. A hand-stamped row (`drained_at` set with words kept) would fail the migration loudly, which is the right outcome.

### 1.2 OV-1: the code, one definition of "finish"

**`packages/spine/intake/damper.py`:**

- `_FINISH_SQL = "UPDATE spine.intake_overflow SET drained_at = now(), payload = '{}'::jsonb, report_id = %s WHERE tenant_id = %s AND overflow_id = %s AND drained_at IS NULL"`, used by all three branches.
- **Transfer (W1)**, in the claim's transaction after `intake_report`: `_FINISH_SQL(out["report_id"], …)`, and assert `rowcount == 1`, raising `RuntimeError` otherwise. The row is ours under `FOR UPDATE`, so this cannot happen; if it ever did, the transaction rolls back. Report, card, envelope, staged event, mark and scrub commit as one, so the reporter's words leave the queue in the same transaction that gives them their shreddable home.
- **Classification:** `if "id" not in claimed or isinstance(exc, WORLD) or isinstance(exc, psycopg.errors.InsufficientPrivilege): raise`. A missing permission is re-raised and never reaches the poison arm, and the row stays active with its payload.
  - `InsufficientPrivilege` is not in `WORLD`, so the standing worker ends the process (loud, `worker.py:227-230`) instead of retrying forever.
  - An RLS `WITH CHECK` refusal is also 42501 and is equally a configuration fault (D6).
- **Poison arm (W2):** in the fresh transaction, **finish first, then quarantine**: `_FINISH_SQL(None, …)`; if `rowcount == 1`, INSERT the quarantine row `{source: INTAKE_SOURCE, overflow_id, payload: claimed["payload"]}` with the incumbent reason text. If `rowcount == 0`, another drainer already finished the row (a report or a dead letter), so nothing is filed. This removes 0110's race without depending on its UniqueViolation, and 0110's index stays as the belt. The quarantine is then the one home of the words, under its own law, for a named human's re-admission.
- **Sweep (W3):** claim with new `_UNCHANNELED_CLAIM_SQL` (adds `AND drained_at IS NULL`), INSERT the quarantine, `_FINISH_SQL(None, …)`, one transaction under the row lock.
- **Readers:** `_CLAIM_SQL` and `_BACKLOG_COUNT_SQL` gain `AND drained_at IS NULL`; new `_AGE_SQL` for `overflow_age_seconds`. Keep every `tenant_id = %s` predicate after `WHERE`: `test_tenancy_guard`'s second tooth (`:199-210`) requires one in every statement.
- **Words in the code, as dated corrections, never rewrites:**
  - `drain_overflow`'s F4 paragraph (`:920-923`, "The row is DELETED rather than stamped") is retired with a dated line pointing to ruling 160;
  - `WORLD`'s comment names the configuration class;
  - docstring first lines stay unchanged, so `ARCHITECTURE_MAP.md`'s symbol lines do not move.

**`packages/spine/intake/worker.py`:** `_queued_channels` and `_still_queued` gain `AND drained_at IS NULL`, hoisted to `_QUEUED_CHANNELS_SQL` and `_STILL_QUEUED_SQL` so a plan witness can EXPLAIN the module's own statements.

**Measured feasibility**, on the probe (the r17 tip plus the design above), as `spine_app`, with `redrive_probe_4754.py` (`redrive_probe_4754.out`, 22:10:43 IST):
- `drain_tick` → `{"drained": 2, "swept": 0, "age_seconds": null}`;
- the next submissions, ordinary and emergency-worded, → `200 admitted`;
- the unchanged worker process was still running at the 30 s bound;
- poison drain → `[]` with one quarantine row (`undrainable intake_overflow row: ValueError`) and the row finished;
- sweep → 1, finished;
- as `spine_app`: `UPDATE … drained_at = NULL` → `RaiseException` with the guard's sentence; a payload rewrite → the same; `DELETE` → `InsufficientPrivilege`;
- with `INSERT ON spine.reports` revoked (restored afterwards): `InsufficientPrivilege: permission denied for table reports`, `world: false`, the row active with its payload, no quarantine.

### 1.3 OV-1: every crash point and race

- **Crash after the report inserts and before the mark.** Impossible to observe: one transaction, so it rolls back whole and the row stays active and drains once later.
- **Crash after commit.** The row is finished and excluded by every reader.
- **Two drainers.** `FOR UPDATE SKIP LOCKED`, plus `AND drained_at IS NULL` on the finish. F3 (`test_damper.py:537-576`, owner role) remains the race witness; it is probabilistic, and I state that.
- **A drain during a flood.** The opportunistic drain is a savepoint inside the arrival's transaction (`damper.py:782-807`). Marks commit with the arrival, or roll back with it and stay active.
- **Lock order, unchanged:** advisory `tenant:channel` → the row lock (claim) → cards, dek_registry, reports, event_staging → the mark on the already-locked row.
  - The poison arm holds no other row lock when its finish waits, so there is no cycle.
  - Within a channel, arrivals and the worker are serialized by the advisory lock (the worker only tries it).
  - No new lock and no new timeout.
- **Poison and a second drainer.** Handled by the finish-first order above.
- **A missing permission.** Loud, the row kept, nothing quarantined. The worker exits and names the table; the arriving member's POST answers 500 and their page says "Not received…", which is honest because the report was not stored.
- **Old and new code together (brief item 6):**
  - New code on the old schema: the finish names `report_id`, so `UndefinedColumn` (not `WORLD`) raises, the poison arm's finish raises it too, nothing is quarantined, and the failure is loud. Reasoned from the code, not measured.
  - Old code on the new schema, before any finished row exists: behaves exactly as today.
  - Old code after finished rows exist: as `spine_app` it fails loudly (no DELETE grant). An **owner-role** old *worker* would sweep NULL-channel finished rows into bogus dead letters with empty payloads and delete the queue rows. That is the one mixed-version harm, and it has no live instance: no deployment exists, and at Gate A the app is `spine_app`.
  - Contract: migration, code and incumbent moves land in **one** commit, and the first deployment stops the intake worker before applying `01NN` (a Gate A runbook line, §7 F5). The store-level alternative is D1's second recommendation.

### 1.4 Rows that never leave (brief item 5)

- **Growth.** One finished row per queued submission; a flood of N queued submissions leaves N rows.
- **What a finished row holds:** `overflow_id`, `tenant_id`, `priority` (the lane: `tripwire_lexicon`, `lep_low_confidence` or `normal`, derived from the words but not the words, and also stored on the report as `intake_priority`), `enqueued_at`, `not_before`, `drained_at`, `report_id` or NULL, `source_channel` NULL, `payload '{}'`. After OV-2 also `render_token` and `rendered_at`. No word and no contact.
- **Measured cost** (`rowsize_4754_v3.out`): 10,000 born-finished rows (`report_id` NULL) add 1,048,576 heap bytes (**104.9 B/row**) and 401,408 index bytes (**40.1 B/row**, the primary key only). The three partial indexes stayed at one 8,192-byte page each.
- **Retention law.** No law in the repository bounds it (searched `ARCHITECTURE.md`, `DECISIONS.md`, `GROUNDWORK.md`, `3_Engineering.md`, the rulings and the digests). The vault is not read. Removing finished rows is a fork for him (F1); nothing is designed for it.

### 1.5 OV-2: the queued web report's render receipt (migration `01MM` > `01NN`)

1. **Migration `01MM_a_queued_web_report_carries_its_render_receipt.sql`:**
   - `ADD COLUMN render_token uuid NOT NULL DEFAULT gen_random_uuid()`, `CONSTRAINT intake_overflow_render_token_key UNIQUE (render_token)`;
   - `ADD COLUMN rendered_at timestamptz`.
   - It adds no trigger, no RLS statement and no weakening spelling, so `test_migrations`' anchors do not move. The volatile default rewrites the table; PostgreSQL fires no row trigger during an `ALTER TABLE` rewrite (documented behaviour, not measured here).
2. **The browser's receipt.**
   - `ReportOut` gains `render_token: str | None = None` (`app.py:359-374`).
   - In `create_report`'s overflowed branch (`:641-648`), only when `emergency_redirect` is true, one `SELECT render_token FROM spine.intake_overflow WHERE tenant_id = %s AND overflow_id = %s` returns it.
   - It is **not** put in `submit_report`'s return: `readmit_quarantined` returns `**out` to the console route (`damper.py:1387-1389`), and that would hand operators a token they could use to post a false render.
3. **The page** (`web/src/ReportPage.tsx`). `Result` gains `render_token`. `Deflection` posts once to `/api/intake/queued/{token}/deflection-rendered` when `reportId` is null and a token is present. The admitted branch is unchanged. **No visible word changes.** The comments at `:89-93` and `:199-202` are corrected.
4. **The route** `POST /api/intake/queued/{render_token}/deflection-rendered`: no session, `status_code=204`, one transaction:
   - (a) `UPDATE spine.intake_overflow SET rendered_at = now() WHERE tenant_id = %s AND render_token = %s AND drained_at IS NULL AND rendered_at IS NULL AND source_channel = 'member_web' RETURNING 1`: a hit means 204.
   - (b) Otherwise `SELECT drained_at, rendered_at, report_id … WHERE tenant_id = %s AND render_token = %s`:
     - active and already rendered: 204;
     - finished with a `report_id`: `seal_rendered_deflection(conn, tenant_id, report_id)`, then 204 when sealed or already sealed, and flat 404 on any other outcome;
     - anything else (no row, another campus, an SMS row, finished as a dead letter): **one flat 404 body** (`{"detail": "no such queued report"}`, machine voice, never rendered to a person).
   - A token that is not UUID-shaped gets FastAPI's 422.
   - This is the one lawful reader of finished rows; it reads by token and changes none of them (the guard would refuse).
5. **The shared seal** `packages/spine/intake/intake.py::seal_rendered_deflection(conn, *, tenant_id, report_id) -> str`. Its body is **moved** from `app.py:429-517`: the card `FOR UPDATE`, the channel check, the overlay check, the dedup, both stages and the CAS, with byte-identical payloads. It returns `sealed | already_sealed | unknown_report | not_web | no_live_deflection`.
   - `deflection_rendered` maps those to its incumbent answers byte for byte: 404 "unknown report"; the two 409 sentences; `{"sealed": true, "already_sealed": false|true}`.
   - Journey 1 ⑥ and `test_deflection_channel` hold that mapping.
6. **The drain carries the receipt.**
   - `_CLAIM_SQL` also selects `rendered_at`, read under the row lock, so a concurrent post-back waits for the lock.
   - In `_drain_locked`, after `intake_report` and before the finish: `if rendered_at is not None: seal_rendered_deflection(conn, …, report_id=out["report_id"])`, in the transfer's own transaction. A non-sealing outcome never raises; the fact stays as `rendered_at` on the finished row.
   - Because the bytes equal the admitted path's, `handoff.py:633-650` accepts the queued report as a source exactly as it accepts an admitted one. That is at the staging level; I did not drive it through the fold.
7. **Races:**
   - The post-back arrives while the drain holds the row: the route's UPDATE waits on the row lock (milliseconds), re-evaluates `drained_at IS NULL` as false, and takes the finished path, so it seals exactly once.
   - The drain arrives while the post-back holds the row: `SKIP LOCKED` skips it and the next beat takes it with `rendered_at` set.
   - The post-back after the drain: the finished path, deduped per card under the card lock.
8. **The page never posts back** (tab closed, network): nothing is sealed. The card is born `engaged` and stays there; the finished row's `rendered_at` is NULL. The operator's Holds shows the raw `engaged` overlay (`Holds.tsx:351`). Its incumbent meta sentence overclaims (F2).
9. **What an attacker can do** (brief item 9):
   - The token is 122 random bits, returned only in the submitter's own POST response. It is stronger than the admitted route's key: `report_id` is also served by the open queue, a gap `CAPABILITY_LEDGER.md:227` already names.
   - With a token, one can seal a render that did not happen, the same exposure as today's admitted route. That advances the card to `contact_attempted` and can make it an eligible source for the governed handoff.
   - Without a token: no oracle, because every refusal is one body.
   - Rate: none. No session-less route has a limiter, and a per-IP limit is person-attached, which §5.0 forbids (`damper.py:9-14`). Each call is one indexed UPDATE and at most one indexed SELECT.
   - Replay is idempotent. A cross-campus token gets 404 (tenant predicate plus RLS). Tokens do not expire (parity with the admitted route).
   - The route is a new session-less route, so journey 1's `SESSIONLESS` pin (`test_journey_1_member_reports.py:182-208` at r17) moves. That is the ruling 123 ceremony: a bound file.
10. **AC-4, what OV-2 serves.** The floor (`MERGED_FLOORS_PROPOSAL.md:56`) says of its 32 traces: "all seal deflection". OV-2 makes that leg true for a queued web report whose page posted back, and records the not-posted case honestly. It does **not** claim the retry ladder, SEC-5's issuance limit, the ≈40-trace matrix, the five sealed obligations, the D-057 paired leg, or the SMS half (EM-1).

## §2 What the machine may not do

- **Never delete** a queue row. The runtime has no grant (`0116:50`; `test_access_matrix.py:426-428`), and after OV-1 no DELETE statement remains in `damper.py`.
- **Never keep a second copy** of a person's words past the transfer. The scrub rides the transfer's transaction; the report is the home. For a dead letter, the quarantine is the one home, unchanged in law.
- **Never file a missing permission (42501) as poison;** never quarantine a valid row for a configuration fault.
- **Never un-mark or rewrite** a finished row. The store refuses it by name.
- **Never seal a deflection** because a server computed guidance. Only the page's post-back counts, with exactly the admitted path's bytes.
- **Never put the render moment in the chain.** The seal's time is when it was sealed; the moment the guidance was shown stays on the queue row (F4).
- **Never tell a person anything new.** No new member or operator word is built.
- **Never decide retention.** That is his (F1).

## §3 What a person sees

- **Reporter during a flood, web.** The incumbent banner: "Received, and waiting in line. Campus is getting an unusual number of reports right now, so yours is queued rather than opened yet — it is saved, it is not lost, and it will be picked up. It does not have a reference number until then." (`ReportPage.tsx:172-176`).
  - As the restricted role at `main`, "it will be picked up" is **false** (§0.1). OV-1 makes it true.
  - No sentence becomes false. OV-2 changes nothing visible.
- **Reporter by SMS during a flood.** "Your report was received and is queued — not yet …" (`app.py:815`). Unchanged, and true after OV-1.
- **Reporter after the flood.** At `main` as the restricted role: "Not received. The send failed…", even for an emergency-worded report, with no deflection screen. After OV-1: the incumbent "Received." banner or the deflection screen.
- **Operator.**
  - The backlog counts (`waiting`, `waiting_tripwire`, `oldest_enqueued_at`, `waiting_deferred`; `0023`) already count only active rows. Today, as the restricted role, they would stay non-zero with a growing clock; after OV-1 they fall as the beat drains, and the reports appear as cards.
  - Quarantine card words "destroyed" (`Quarantine.tsx:323`, `:349`) describe a deletion that no longer happens (F3).
  - After OV-2: a queued emergency card whose page posted back reads `contact_attempted` in Holds, with the release act. One whose page never posted reads `engaged`, with the incumbent sentence of F2.
- **Maintainer.**
  - The beat line `drain: N landed, M dead-lettered, K keys expired, queue oldest Xs|empty` (`worker.py:241-245`). The process no longer exits after a flood; measured, it was still running at the 30 s bound.
  - A missing permission ends the process with a traceback naming the table (for example `permission denied for table reports`). That is loud and specific.
- **Verifier.** No new event word. The queue is not in the chain. OV-2's seals are ordinary `redirect.*` events.
- **Words:** no new member words; no new operator words; the guard's refusal is machine voice inside a database error. Words for him are in §7 (F2, F3).

## §4 The paths

### 4.1 OV-1 maker's list

- `db/migrations/01NN_the_flood_queue_is_never_deleted_from.sql`: new (§1.1). Measured anchor moves at r17 under the probe: `ENABLE ALWAYS TRIGGER` 106 → 107; `ENABLE ROW LEVEL SECURITY` unchanged at 64. Re-measure at integration.
- `packages/spine/intake/damper.py`, `packages/spine/intake/worker.py`: §1.2.
- `packages/spine/tests/test_migrations.py` (instrument):
  - the ALWAYS anchor 106 → 107 in the assertion (r17 `:1731`), the docstring and `_WEAKENING`'s note;
  - `ALLOWED_WEAKENINGS["01NN"] = ["DROP INDEX","DROP INDEX","DROP INDEX"]` in file order, with the reason and the re-witnesses (claim: `test_drain_claim_is_indexed_at_flood_scale`; age: the moved age test; unchanneled: the new W3). This is 0010's precedent (`:1218-1224`).
- `packages/spine/tests/test_tenant_coherence.py` (instrument): governed 53 → 54 (r17 `:285`) and RI triggers 456 → 460 (`:387`), with dated messages. Both measured under the probe.
- `packages/spine/tests/test_damper.py` (incumbent moves, instrument), each red under the probe (`probe-v2/test_damper.out`) and each keeping its property with "active" in place of "absent":
  - `test_any_undrainable_row_quarantines_door_r3a` `:794-796`, three sub-tests: `count(*) … WHERE drained_at IS NULL`;
  - `test_data_failures_are_still_poison_door_r5a` `:1050-1051`: the same;
  - `test_full_queue_still_drains_door_r2_1` `:702-708`: before and after are counted active (measured `41 not less than 41`);
  - `test_queue_age_read_is_indexed_at_flood_scale` `:1202-1214`: EXPLAIN the module's own `_AGE_SQL` (the file's own rule, `:1121`), not a copy (measured: a Seq Scan on the copy).
  - Plus the new W3.
  - **HEAVY margin:** `test_damper` is 122,065 bytes against `test_console` at 130,807. Growth beyond 8,742 bytes swaps those two modules' shards, and nothing else.
- `packages/spine/tests/test_drain_worker.py`:
  - incumbent moves: `:101-103`, `:146-150`, `:449-451` (measured `40 not less than 40`, `40 != 0`, `6 != 0`) become active counts;
  - the new classes W1 and W2.
- `ARCHITECTURE_MAP.md`: regenerate with `python3 tools/archmap.py > ARCHITECTURE_MAP.md`. Measured difference under the probe: `**128 migrations**` → `**129 migrations**` and one row `| 01NN… | 0 | 1 | 1 | 0 | 0 |` with the totals moving. The regenerated file is the authority.
- **Unchanged, measured green under the probe:** `test_access_matrix`, `test_rls_probe`, `test_tenancy_guard`, `test_console`, `test_console_quarantine`, `test_api`, `test_sms_help`, `test_sms_inbound`, `test_triage`, `test_reason_visible`, `test_deflection_channel`, `test_intake`, `test_journey_1_member_reports`, `test_living_loop`, `test_suite_integrity`.
- **Not touched:** `test_statespec`, `test_console_lexicon`, `DESIGN.md` §11, `test_human_act_actor` and `test_notice_templates`. There is no new literal or state, and neither the model nor the living loop names the queue (`git grep` returns nothing).
- `db/apply_harness.py`: unchanged. Its index-name census of 4 holds by name. **Not run by me:** it hard-codes the shared `spine-scratch-pg` container.
- **Nothing sealed, bound or canon is on the list.**

### 4.2 OV-2 maker's list

- `db/migrations/01MM_a_queued_web_report_carries_its_render_receipt.sql` (§1.5).
- `packages/spine/intake/intake.py`: the seal function. EM-2 owns this file and lands first.
- `packages/spine/api/app.py`: `ReportOut`, `create_report`'s queued branch, `deflection_rendered` delegating, and the new route.
- `packages/spine/intake/damper.py`: the claim selects `rendered_at`, and the seal is called in the transfer.
- `web/src/ReportPage.tsx`: the post-back.
- `web/src/ReportPage.test.tsx`: new. No web test pins this page's post-back today; `a11y.test.tsx` covers the admitted body only.
- `packages/spine/tests/test_deflection_channel.py`: the new classes.
- **Bound files:**
  - `packages/spine/tests/test_journey_1_member_reports.py`: `SESSIONLESS` gains `"POST /api/intake/queued/{render_token}/deflection-rendered"`, and the docstring count moves (it currently lists five session-less POSTs "not probed for what they return").
  - `tools/stranger_sources.json`: journey 1's sha.
  - Both are ruling 123's re-binding, an instrument change under 64.
- `ARCHITECTURE_MAP.md`: regenerate (a route, a public function, a migration row).

**Instrument register.** One `exchange/CHECKER_CHANGES.md` entry per landing is written by the hand, not the maker, as entries 18 and 19 were. The hand also moves the ledger rows (ruling 125).

## §5 The witnesses, red first

**Common to every database test:**
- the app role through `make_conninfo(db_util.DSN, options="-c role=spine_app")` in `SPINE_DATABASE_URL`, the incumbent idiom (`test_governed_handoff.py:432-448`);
- fictional data only;
- no clock override, no trigger disablement, no `session_replication_role`, no skip;
- every wait is real and bounded, and a bound reached fails and says so.
- Placement: new classes in existing modules move **no** module across shards (measured: a new module name moves 52 to 100 of 153 modules). `test_drain_worker` is in shard 6, `test_deflection_channel` in shard 1, `test_damper` in shard 5 (`partition(discover(), 6)` at r17).

### OV-1

1. **W1, end-to-end.** `test_drain_worker.py::TheFloodDrainsAsTheAppRole::test_after_a_FLOOD_the_APP_ROLE_drains_the_queue_and_the_NEXT_report_is_STORED`.
   - **Failure mode:** under the restricted role, a flood's queued reports never reach an operator, and every later report on the channel is refused and not stored.
   - **Construction:** `db_util.start_db()`; a `TestClient` on `app` with `raise_server_exceptions=False`; a fictional neighbour tenant with one active row.
   - **Journey:**
     - 20 `POST /api/reports` admitted;
     - two queued, one emergency-worded, with the bodies asserted;
     - wait until `damper.headroom(...) > 0`, polled each 1 s, bound 75 s (about 61 s real);
     - the beat: `worker._connect(restricted)` then `drain_tick`, asserting `drained == 2`, `swept == 0`, `age_seconds is None`;
     - both texts in `spine.reports` once each;
     - the queue's `count(*)` unchanged, so nothing was deleted;
     - both rows `drained_at` set, `payload = {}`, `source_channel` NULL, `report_id` equal to the report ids, and `row_to_json(q)::text` containing neither the text nor the contact;
     - `GET /api/console/queue` shows both cards and `backlog = {waiting 0, waiting_tripwire 0, oldest_enqueued_at null, waiting_deferred 0}`;
     - the next `POST` is admitted and stored;
     - quarantine is empty;
     - the neighbour's row is still active with its payload.
   - **First red** (measured shape, `redrive_4754.out` `drain_tick_restricted`): `drain_tick` raises `InsufficientPrivilege` at `damper.py:1014`. At `main` and r17 the code is identical.
   - **σ:** the W1 finish hunk removed, so the row stays active. Also the age predicate.
   - **Artifact:** the stored reports and the queue's finished rows read back through the console's own read route.
   - **Time:** about 20 s container + about 61 s wait + about 5 s.
2. **W2, isolated, one class.** `test_drain_worker.py::TheQueueAsTheAppRole` (one container, about 23 s; a fresh channel per test so headroom is 20; `setUp` cleans with DELETE as incumbents do).
   - (a) `test_a_POISON_row_is_dead_lettered_and_FINISHED`.
     - Failure mode: a row that cannot be transferred can be neither dead-lettered nor finished, so the channel's drain raises forever.
     - Construction: an owner-inserted malformed row (the `test_damper.py:1034-1044` shape) on `campus_email`; `drain_overflow` as the app role.
     - First red: `InsufficientPrivilege` (measured, `poison_drain_restricted`).
     - σ: the poison finish removed.
   - (b) `test_an_UNCHANNELED_row_is_dead_lettered_and_FINISHED`.
     - Same shape, for the sweep.
     - First red: 42501. Measured by 4650 at `ac26388c`; I did not re-drive this leg at `main`.
     - σ: the sweep's finish removed.
   - (c) `test_a_MISSING_PERMISSION_is_LOUD_keeps_the_row_and_QUARANTINES_NOTHING`.
     - Failure mode: a configuration fault is filed as poison.
     - Construction: an owner-inserted valid row on `outage_page`; `REVOKE INSERT ON spine.reports FROM spine_app`, restored in `finally` (D7); `assertRaises(InsufficientPrivilege)` with the message naming `reports`; the row active with its payload; quarantine 0; `not isinstance(e, damper.WORLD)`.
     - First red: the raised message names `intake_overflow`, because the poison arm's DELETE fails second. That is the shape measured at `main` for the poison chain.
     - σ: the classification clause removed. The poison arm then succeeds and quarantines a valid row; measured under the probe, the clause is what keeps it loud.
   - (d) `test_a_FINISHED_row_REFUSES_every_write`.
     - Construction: finish a valid owner-inserted row as the app role. Then, as the app role:
       - un-mark → `RaiseException` with the sentence;
       - rewrite the payload → the same;
       - DELETE → `InsufficientPrivilege`;
       - on an active row, `SET drained_at = now()` without scrubbing → `CheckViolation`, `diag.constraint_name == "intake_overflow_a_finished_row_holds_no_words"`;
       - finish naming a random `report_id` → `ForeignKeyViolation` on `intake_overflow_finished_names_its_report`.
     - First red: construction errors, because the drain raises.
     - σ: the trigger's refusal; the CHECK; the FK.
   - (e) `test_a_FINISHED_HISTORY_is_not_a_BACKLOG`.
     - Construction: 20 owner-inserted born-finished rows (`drained_at` set, `payload '{}'`); `submit_report` as the app role must answer `admitted`; `drain_tick` must sweep 0 and quarantine 0.
     - First red: `overflowed != admitted`, because the backlog is tenant-wide (`:543-545`).
     - σ: the backlog predicate (under the recommended partial indexes, also measured red through the incumbent neighbour plan test).
3. **W3, isolated.** `test_damper.py::DamperTest::test_every_QUEUE_READ_rides_the_ACTIVE_set_at_flood_scale` (in the existing class and container, about 2 s).
   - Failure mode: a read the arrival path or the beat runs scans the campus's whole finished history.
   - Construction: 2,000 old born-finished rows, one active unchanneled row and one active channelled row.
   - Behaviour: `overflow_age_seconds` is below 60; `sweep_unchanneled` as owner sweeps exactly the one active row.
   - Plans: `EXPLAIN (ANALYZE)` of `_AGE_SQL`, `_UNCHANNELED_CLAIM_SQL`, `worker._QUEUED_CHANNELS_SQL` and `_STILL_QUEUED_SQL`, each naming its index and showing no `Seq Scan on intake_overflow` and no `Rows Removed by Filter`.
   - First red at r17: the age is the oldest finished row's (hours), not the active row's.
   - σ: any index predicate or reader predicate removed.
4. **Incumbent moves (§4.1).** Seven tests. Each is a checker change and gets a line in the register entry.

### OV-2

5. **W4, end-to-end.** `test_deflection_channel.py::AQueuedWebReportsGuidanceIsRecorded::test_a_QUEUED_emergency_report_seals_its_deflection_when_the_page_SAID_it_rendered_and_only_then` (shard 1, about 86 s).
   - Journey, as the app role:
     - flood 20; queue three emergency-worded reports A, B, C;
     - each answer is `queued`, `emergency_redirect` true, with distinct `render_token`s;
     - post back A's token → 204;
     - wait (bound 75 s); the beat drains 3;
     - A's card is `contact_attempted`, with exactly one `redirect.deflection_sealed` and one `redirect.contact_attempted` staged, each payload **equal to** `{"surface":"member_web","report_ref":A,"_actor":{"type":"system_job","ref":"member_web_surface"}}`;
     - B's card is `engaged` with no seal (the not-recorded state);
     - post back C after the drain → 204, then sealed once; post again → 204, still one seal;
     - a signed-in fictional seat reads `GET /api/console/cards/{id}/holds`: A `contact_attempted`, B `engaged`.
   - First red: `body.get("render_token")` is `None`; `ReportOut` has no such field at r17.
   - σ: the drain's seal call; the route's finished path; the page's token (the vitest).
6. **W5, isolated security refusal (carve-out).** `…::test_the_queued_render_route_REFUSES_as_ONE_answer`.
   - Unknown token, another campus's token, an SMS row's token and a dead-lettered row's token all get identical 404 bodies; a non-UUID gets 422.
   - First red: `{"detail":"Not Found"}` in place of the route's sentence, and 404 in place of 422.
7. **W6, isolated race.** `…::test_a_render_posted_WHILE_the_drain_holds_the_row_seals_ONCE`.
   - Construction:
     - connection X opens a transaction and runs the real `drain_overflow`, holding the row;
     - a thread posts the token;
     - the test waits (bound 10 s) until `pg_stat_activity` shows the post-back waiting on a lock;
     - X commits; the thread gets 204;
     - exactly one seal and `contact_attempted`.
   - First red: the route is missing, so 0 seals.
8. **W7, web.** `web/src/ReportPage.test.tsx`.
   - Queued with emergency → exactly one `POST /api/intake/queued/<token>/deflection-rendered`; queued without emergency → none; admitted emergency → only the admitted route.
   - First red: no queued post at r17.
9. **Journey 1** changes only by the `SESSIONLESS` entry. It is re-bound, not a new witness.

**σ measured by me:** only σ4 (claim predicate) and σ5 (backlog predicate), both red. Every other σ above is designed, not measured; the witness maker measures each before the build.

## §6 Decisions for the orchestrator

- **D1. A store refusal of DELETE of a finished row (0128's precedent), or the grant alone.**
  - First: the grant alone. Ruling 160 binds the runtime; the owner's power belongs to F1.
  - Second: refuse it. Measured cost: the probe with the refusal errored 53 of 57 `test_damper`, 13 of 14 `test_drain_worker` and 24 of 25 `test_console_quarantine` tests in `setUp`, each needing `DELETE` → `TRUNCATE` (`probe-v1-with-delete-refusal/`). It is the one store-level cure for §1.3's owner-role old-worker harm.
- **D2. The link.**
  - First: `report_id` with a composite FK (measured pins +1 and +4).
  - Second: no FK, which moves no pin but leaves the link unenforced.
  - Not recommended: a `quarantine_id` column, which needs a new UNIQUE on `staging_quarantine`; 0110 already keys the quarantine by the queue row.
- **D3. Indexes.**
  - First: all three partial. Measured teeth; finished rows cost 40.1 index B/row.
  - Second: age and unchanneled only. Claim σ then reddens nothing, and the full claim index holds finished rows at +106.5 B/row (measured: 1,064,960 B / 10,000).
- **D4. Placement.**
  - First: classes in `test_drain_worker`, `test_damper` and `test_deflection_channel`; no partition move.
  - Second: new modules, which move 52 to 100 modules.
- **D5. Waits.**
  - First: real 61 s waits in W1 and W4.
  - Second: the incumbent shortcut of rewriting receipts backwards (`test_drain_worker.py:79-90`). It saves about 61 s each but rewrites record timestamps as owner inside an end-to-end test.
- **D6. The configuration class.**
  - First: `InsufficientPrivilege` only (the ruling's words; RLS `WITH CHECK` shares 42501).
  - Second: SQLSTATE class 42 (schema skew as well). The comment at `damper.py:136-138` calls `ProgrammingError` row-shaped, so this would narrow poison further.
- **D7. W2(c)'s construction.**
  - First: REVOKE and restore on the class's own pristine database. It is the only honest way to produce a missing permission.
  - Second: no witness, which leaves the clause unwitnessed.
- **D8.** Assert `rowcount == 1` on the transfer's finish. First: yes (one line, on the path that mints reports).
- **D9. The OV-2 route path.**
  - First: `/api/intake/queued/…`. Only `SESSIONLESS` moves; journey 1's member-surface census `:459-466` keeps its three `/api/reports` routes.
  - Second: under `/api/reports`, which moves both pins.
- **D10. The capability.**
  - First: a dedicated `render_token` (0128's `page_token` precedent).
  - Second: `overflow_id`, which the console's re-admit answer can already return to operators.
- **D11. The seal function's home.**
  - First: `intake/intake.py`, after EM-2.
  - Second: `damper.py`.
- **D12. Design door for OV-2.** No operator screen and no visible member word change.
  - First: no design door; the ordinary door confirms nothing visible moved.
  - Second: a design door on `ReportPage.tsx` under ruling 147.

## §7 Forks for the founder

None of these blocks the build. Each has a lawful default.

- **F1. Retention of finished queue rows.** Ruling 160: "The runtime still cannot delete any record, which keeps your migration's own promise." A finished row holds no words (§1.4; about 105 heap + 40 index bytes).
  - Options:
    - (a) keep forever;
    - (b) a named maintenance role, not the runtime, removes finished rows older than a provisional age (ruling 72), which needs a new grant;
    - (c) the owner's purge at migration time.
  - First: (a) for Phase 1. Second: (b) if storage ever matters.
  - The lane (`priority`) is derived from the words and kept; say whether that stands.
  - Build without waiting: nothing is designed for removal.
- **F2. A word on the operator's Holds** (`Holds.tsx:365-368`, incumbent, unratified). "the deflection has not been rendered to the person yet" claims more than the machine knows: the page may have shown it and failed to say so.
  - DRAFT — not seated: *"the machine has no record that the emergency guidance was shown to the person. Nothing here can confirm a handoff that has not been attempted; this row will offer its act once the member surface records the attempt."*
  - First: seat the draft. Second: keep the incumbent.
  - Build without waiting: OV-2 changes nothing on that screen. The screen's sentences are listed on `sheets/HOLDS_LANE_SENTENCES_FOR_RATIFICATION.md`, cited by path only and not opened.
- **F3. A word on the quarantine card.** "destroyed" (`Quarantine.tsx:323`, `:349`, `:238`): after OV-1 no queue row is deleted; the report was never made and its words wait in the quarantine.
  - First: keep, because what it names (a report the machine could not make) stands.
  - Second, DRAFT — not seated: "set aside".
- **F4. The time a queued deflection claims.** The admitted payload has no render time, and the governed handoff (`handoff.py:633-650`) requires exactly those bytes. So a queued report's seal carries the drain's time, while the render moment lives only on the queue row (`rendered_at`, ruling 132's clock) and in no export. Canon §5.8 (`ARCHITECTURE.md:1350-1352`): "the deflection is sealed: timestamp, classification, *exactly what the reporter was told*".
  - First: build as designed and disclose it. Second: extend the payload, which reopens 0127's source check (an instrument change).
- **F5. A Gate A runbook line** (his act at the swap): stop the intake worker before applying `01NN` and start it on the new code (§1.3).
- **Holds.** Ruling 160's reading lifts the queued render and drain hold and the overflow-DELETE hold "to exactly this extent"; neither unit needs any other hold of ruling 124. OV-2's re-binding falls under his standing ruling 123 and reaches him in the digest.

## §8 The cut

**OV-1** (migration slot: the next in the r17 queue; after EM-2 on `damper.py`)

1. **Witness maker** (not the builder), in parallel with EM-2's build (disjoint files):
   - writes W1, W2 (a–e) and W3 at the then-current r17 tip and commits them red;
   - done means each red as §5 states (W1 an ERROR at `drain_tick` with `InsufficientPrivilege`; W2 a–e as listed; W3 an assertion on the age), with the lines pasted from `SPINE_TEST_WORKER=<id> python3 -m unittest packages.spine.tests.test_drain_worker.TheFloodDrainsAsTheAppRole packages.spine.tests.test_drain_worker.TheQueueAsTheAppRole packages.spine.tests.test_damper.DamperTest.test_every_QUEUE_READ_rides_the_ACTIVE_set_at_flood_scale`;
   - also measures each σ of §5.
2. **Builder**, after EM-2 lands:
   - the migration, `damper.py`, `worker.py`, the seven incumbent moves, the anchors, `ALLOWED_WEAKENINGS` and the tenant pins, and the regenerated map, in one commit set;
   - done means `Ran … OK` for W1–W3 and for each module in §4.1's unchanged-and-changed list plus `test_capability_ledger`;
   - `python3 tools/archmap.py > ARCHITECTURE_MAP.md` with `test_archmap` OK;
   - then the orchestrator's full oracle, including db-apply.
3. **Ordinary door, then bypass door.** The bypass door enumerates the checks before and after: the anchor moves, three `DROP INDEX` allowances, two tenant pins, seven incumbent assertions.
   - The hand writes the register entry; the revert goes with `01NN`, never alone; a digest line.
4. **Ledger (ruling 125).**
   - R-S1.overflow-delete RED → AMBER at landing: mechanism `packages.spine.intake.damper::drain_overflow; migration:01NN_the_flood_queue_is_never_deleted_from.sql`; witness W1; evidence the door report.
   - GREEN only after W1's dated admission to E\* (ruling 159) and a door line showing it green.
   - The row's "wholly lost" text is corrected by a dated line citing 4650 and this re-drive.

**OV-2** (after OV-1 lands on r17; after EM-2 on `intake.py` and `app.py`)

5. **Witness maker:** W4–W7, red as stated.
6. **Builder:** §4.2. Done means W4–W7 green, journey 1 green after re-binding, `npm --prefix web test` green, the map regenerated, and `test_deflection_channel`, `test_api`, `test_governed_handoff`, `test_intake_interstitial`, `test_damper` and `test_drain_worker` OK.
7. **Doors:** ordinary; the bypass/re-binding door under 123 ("does this bind unreviewed bytes or weaken the instrument?", NO in writing, the refused digest recorded first); register entry; digest.
8. **Ledger:** G-A4-a RED → AMBER, web half only; the SMS half is EM-1's, and if EM-1 has landed first the row stays AMBER. AC-4 stays AMBER (floor unmeasured).

**File owners, in order:**
- `damper.py`: EM-2 → OV-1 → OV-2 → EM-4.
- `intake.py`, `app.py`: EM-2 → OV-2.
- `test_drain_worker.py`, `test_damper.py`: OV-1.
- `test_deflection_channel.py`, journey 1, `stranger_sources.json`: OV-2.

**Seconds added:** OV-1 about 109 s on shard 6 plus about 2 s on shard 5; OV-2 about 110 s on shard 1. Estimates; current per-shard timings at this tip are not measured.

## §9 What I could not establish

- `db/apply_harness.py` under the change: not run, because it hard-codes the shared `spine-scratch-pg`. The full oracle and CI shard timings at this tip were not run either.
- **Gate A login.** The incumbent DSN idiom keeps `session_user=postgres`. `console/queue.py:63`'s `SET LOCAL ROLE spine_console_reader` is checked against the session user, and 0015 grants that role to `CURRENT_USER` only (`0015:83`). Whether a real `spine_app` login can read the console queue is not established. It is outside this unit, but W1's operator read inherits that ceiling.
- The unchanneled leg at `main` as `spine_app` (4650's measurement, not mine); every σ except σ4 and σ5; the FK's effect on test modules outside the 21 I ran.
- Whether the governed handoff treats a queued report as an eligible source after the fold (`handoff.py:652-671`, events level): not driven.
- Where EM-2's witnesses are.
- Any retention law in the vault (not read). The quarantine's copy of the words is outside crypto-shred today; this is existing and unchanged.

## Closure

- All three of my detached worktrees are removed: `wt` (main), `wt17` (probe), `wt17clean` (partition math). `git worktree list | grep -c /4754/` returns `0`.
- Container `spine-intake-test-pg-4754` is absent (`docker container inspect` exit 1).
- **Written, only under `<S>/4754/`:**
  - `redrive_4754.py`/`.out` (the failure at `main`);
  - `redrive_probe_4754.py`/`.out` and `.run1.out` (feasibility under the probe);
  - `probe-v1-with-delete-refusal/`, `probe-v2/`, `probe-v2-DISCARDED-ran-from-wrong-tree/`, `probe-v3/` (including `probe_product.diff`, the probe migration, and `sigma4_claim_plan.out`, `sigma5_backlog_plan.out`);
  - `rowsize_4754.py`/`.out`/`_v3.out`; `run_modules.py`; `probe_edit.py`.
- **Cost:** the harness's `total_tokens` counter fell from 14,976,552 (after reading the briefs) to 14,442,877 (at the last reading), which is 533,675. No agents were spawned.
