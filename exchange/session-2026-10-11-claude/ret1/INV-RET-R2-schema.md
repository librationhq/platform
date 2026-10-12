*Saved verbatim by the orchestrating hand from worker 4986's SubagentHandback message (INV-RET-R2, the successor SQL against main's schema; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:35 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# INV 4986: why R2 stopped at SUCCESSOR, and every stop after it

I read the clock with `date` at 15:33 IST on 2026-10-11. main and HEAD are both `a2eed0dfb`. R2 is C:`exchange/session-prepared-2026-09-25/source/ret1-rx2-report-2026-10-03/migration/UNALLOCATED.sql`. I re-measured it with `shasum -a 256` and `wc -c -l`: 206,470 B, 2,242 lines, `9ac2ae95…`. I hashed the worktree's 128 migrations with hashlib and compared them with NATIVE.json's 128 BASELINE `stdin_sha256` values: 0 mismatches. The scratch database was the harness's `db_util.start_db()` as worker 4986, on `pgvector/pgvector:pg18` (PostgreSQL 18.6), started fresh for each pass. At the end the container count was 0 and the scratch directory was deleted.

## What R2 needs that neither main nor R2 creates

| R2 line | object | baseline fact on main | when it fails |
|---|---|---|---|
| 231 `GRANT UPDATE(…report_id…)` | `spine.intake_overflow.report_id` | 0004:129–137 creates the table with overflow_id, tenant_id, payload, priority, enqueued_at and drained_at. 0010:69 adds source_channel and 0012:56 adds not_before. R2:158 adds only completed_claim_id, binding_version and source_receipt_id. | at DDL time (today's error) |
| 379, 504, 698 (`SET report_id=`), 741, 750; 397 and 410 (`NEW.report_id`) | the same column, used in owned_claim, transfer_commit, finish_overflow_report, overflow_outcome and queue_guard | same as above | only when the function runs (PL/pgSQL does not check columns at create) |
| 2239 `GRANT UPDATE(updated_at) ON spine.cards` | `spine.cards.updated_at` | cards has 10 columns and none is updated_at. No ref adds it (`git log --all -G 'ADD COLUMN (IF NOT EXISTS )?updated_at' -- 'db/migrations/*.sql'` prints nothing). | at DDL time |
| 456–457, a jsonb key list | cards keys updated_at, card_landed_at, living_delta_digest, living_delta_parked | none of these exists on main's cards | never: removing an absent jsonb key does nothing |

How I checked:
1. PostgreSQL itself, for every reference resolved at DDL time (the passes below).
2. A static scan of 500 top-level statements and 68 function bodies. It resolved 1,083 table-qualified column references to a table and checked each against the catalog as it stands after R2.
3. I read the 110 references the scan could not resolve by hand. They are fields of records, CTEs, pg_catalog or EXCLUDED; all 14 EXCLUDED references exist.

The five PL/Python bodies never call `plpy.execute`. They import only json, datetime and uuid.

## Scratch application

**Pass A.** R2 byte for byte, except that BEGIN (line 5) and COMMIT (line 2242) became comments. I ran it in autocommit with `ON_ERROR_STOP` off through `psql -f`, so each error carries the line where its statement ends. `grep -c ERROR:` counts **40**:
- **6 from the environment.** plpython3u is not in the harness image. Lines 13, 341, 350, 1469, 1504, 1524.
- **2 schema gaps.** Line 231 (report_id) and line 2239 (cards.updated_at).
- **2 syntax defects in R2.** The CREATE FUNCTION statements that end at 825 (`retention_private.evaluate`) and 1819 (`clock_mutation_guard`) both fail with "syntax error at end of input". The cause is at lines 815 and 1806: `IF … IS DISTINCT FROM CASE WHEN s.projection_paused THEN 'paused' ELSE 'running' END THEN`. PL/pgSQL ends an IF condition at the first THEN that is not inside parentheses. This does not depend on the image or the schema.
- **1 artefact of my method.** Line 1655, `ret_view_acl`: line 1434 creates it as a `TEMP … ON COMMIT DROP` table, which survives only inside R2's own transaction.
- **29 cascades.** 19 come from the missing PL/Python functions (1539, 2026–2031, 2147–2158) and 10 from the two syntax defects (1820–1823, 2079–2081, 2180–2182).

**Pass B.** Pass A plus three scratch-only changes: the five PL/Python bodies replaced by plpgsql stubs, the two CASE expressions put in parentheses, and ON COMMIT DROP removed. **3 errors: lines 13, 231 and 2239.** Functions went from 121 to 189 (+68) and non-internal triggers from 101 to 140 (+39), which matches INV-M's count.

**Pass C.** R2 in its own single transaction with `ON_ERROR_STOP=1`, with four line cures: line 158 gains `,ADD COLUMN report_id uuid`, lines 815 and 1806 get the parentheses, and line 2239 is removed. The scratch-only stubs stayed in, and line 13 was commented out. **psql exited 0 with empty stderr.**

**Pass D.** OV-1's 0129 (from `985fec626`, 8,161 B) applied on the baseline, then R2 with only lines 815, 1806 and 2239 cured. **Both exited 0.**

So the fixture image would have stopped in this order: 231, then 815, then 1806, then 2239. That is inferred, not run. The image has plpython3u, and I did not run the bodies there. When I wrap the five bodies the way PL/Python does, they compile under host Python 3.14.3; that is not the image's Python.

## Where R2's schema came from

- R2 is not behind main. R2:3 and SQL-HANDOFF.md:35 name f05c1bc6 as the "sole product basis", and `git diff --stat f05c1bc6 a2eed0dfb -- db/` is empty. No column R2 names was ever on main and later removed: `git log -G 'intake_overflow.*report_id|report_id.*intake_overflow' a2eed0dfb` prints nothing.
- **Only one commit on any ref adds `report_id` to the queue.** `git log --all -G 'ADD COLUMN report_id' -- '*.sql'` finds only `68bc592af` (2026-10-01): OV-1, "the flood queue is never deleted from", under ruling 160. In its `0129_…never_deleted_from.sql:90–94` it adds the column plus a composite FK to spine.reports.
  - It lives on `claude/ov1-never-deleted-build-4787` at `985fec626`, which is not an ancestor of main.
  - Its door 4806 refused it over a flaky witness (main:`exchange/HANDOFF-2026-10-01-usage-limit-stop.md:168`).
- **R2 is "protected OV1b"** (SQL-HANDOFF.md:1), and OV-1b depends on OV-1:
  - main:`exchange/SETTLEMENT-2026-10-01.md:156`;
  - main:`exchange/PRESUMED_RULINGS.md:2063`, "integrated with OV-1 … Actual OV-1 base";
  - its brief admitted "exact declared historical candidate 985fec62…" (C:P/briefs/CODEX-OV1B-COMPLETE-BINDING-WITNESS-SOURCE-2026-10-03.md:18);
  - both witnesses read the column (`…/ov1b-complete-binding-r2-2026-10-03/test_overflow_binding.py:189`, `…/ov1-finite-cure-2026-10-03/test_drain_worker.py:703`).
- The gap was there from the start. The first cut (C `4296bd953`) already has the same three-column ALTER (:144) and the same report_id grant (:217), and the R2 correction left both in place.
- **My verdict: R2 was written against a parallel schema.** It is f05c1bc6 plus OV-1's unlanded column, plus names that exist on no ref (cards.updated_at, card_landed_at). One more name belongs to a different table on another unlanded branch: living_delta_digest is a column of `spine.notices` in RA-1's `07cc5e5f4`.
- The R2 door says it used no SQL parser (C:P/doors/CODEX-RET1-U4-PRODUCT-SOURCE-R2-DOOR-2026-10-03.md:14), which explains why none of the four was caught.

## Options

Any change to R2's bytes means re-pinning the whole chain:
- R4 :113 and :499;
- CONFIG.json `sql_files[128]`;
- INSTALLER-ADMISSION `ordered_sql[128]` and `successor_sha256`;
- after that, BACKEND-ADMISSION `source_sha256`, launch-r4.py `CONFIG_SHA` and `BACKEND_SHA`, and DISPATCH-ARGV `argv[7]`.

R2's checker was the Codex-era "B" (door :16), so a different checker on this side must review the change. P is frozen, so the cured SQL has to be a new file inside the unit.

- **(a) Amend R2 into a new R2-c with four line changes:** add `report_id uuid` at 158, parenthesise 815 and 1806, delete 2239. Pass C proves it on the harness baseline. Cost: one short maker task, one door over a four-line diff and the pin chain, and one run of about 24 s. No ruling collides while it stays in exchange. If R2 ever lands on main, it must be reconciled with OV-1's own ADD COLUMN (ruling 160's unit).
- **(a′) Delete the eight report_id uses instead.** This loses the link to the report and contradicts both witnesses. Not recommended.
- **(b) A bridging migration ahead of R2.** R4 :101 binds exactly 129 SQL files and :109–113 fixes their order, so R4's logic has to change, not only its pins. R2 still needs the cures at 815, 1806 and 2239. This is strictly more work than (a).
- **(b2) Use OV-1's own 0129 as the bridge.** Pass D proves it applies and it matches the base R2 states. But it brings a unit refused at its door, and a contested 0129 number, into the fixture.
- **(c) Regenerate R2 from a generator.** Not possible: none exists. R2 was written by hand, and INV-M names no generator.
- **(d) Land OV-1 on main first and rebind the baseline to 129 files.** This is the order SETTLEMENT:156 names, but it is the longest road, and R2 still needs the other three cures.

Ruling 250 (`RULINGS_2026-10-11.md:65`) allowed one run on R4 "as prepared". That run has happened, and any cure changes the bytes it covered. I could not settle from the record whether a second run needs the founder's word.

**First recommendation: (a). Second: (b2),** and only if the hand wants the fixture to carry the FK, the CHECK and the triggers from OV-1 that R2's design assumed.

## What today's run proved

These stand whatever happens to R2:
- the host transport: the effective port mapping was exact, and one SCRAM connection returned the expected identity;
- main's 128 migrations install in order from their pinned bytes;
- the preinstall reached `PREINSTALL_COMPLETE`, and R4's verify accepted it;
- R4 cleans up after a failure.

Inferred, not observed: `CREATE EXTENSION plpython3u` succeeded in the image.

Still waiting: R2's installation, the PL/Python bodies running in the image, the postchecks, `OBSERVED_COMPLETE`, every witness, and a door on today's record.

## Could not establish

- Whether R2-c installs over the rows the preinstall seeds (my scratch database had only main's seed), and whether it installs in the pinned image.
- How the PL/Python bodies behave, and which Python version the image has.
- Whether the 68 functions behave correctly at runtime. The dynamic SQL at 1653 is unchecked, and the static scan is a heuristic: bare columns in SELECT lists were not checked.
- Whether a second run needs the founder's word.
- Whether OV-1 will land, and under which number.

Disclosures:
- One command chain in scratch used a `cd`, the mistake in §8's E-3. It touched nothing outside scratch.
- One `rc=$?` after a pipe reported the wrong command's status. I relied on the printed lines (there were none), not that rc.
- No walled path was opened and nothing was fetched. The worktree's git status is the same as at the start.

REPORT-ONLY
