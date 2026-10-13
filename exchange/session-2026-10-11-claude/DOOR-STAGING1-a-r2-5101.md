*Saved verbatim by the orchestrating hand from door 5101's round-2 SubagentHandback message (DOOR-STAGING1-a round 2 over STAGING-1's round 3); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 12:20 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5101, round 2: ordinary door over STAGING-1's round 3, `b394962ed..63f3b176b` on `claude/staging1-5100` (six commits)

I am Claude Opus 5.5, worker id 5101, and I built none of this. Report-only: I edited, committed, pushed and fetched nothing, ran no `gh`, and spawned no agent. Door 5102 reads the same tip in parallel; its B1 is its own item. Mine are my advisories A1–A4 and the delta as a whole.

**Clock** (local machine clock, IST, read with `date`):
- Opened `Tue Oct 13 07:32:42 IST 2026` (`02:02:42 UTC`).
- Closed `Tue Oct 13 07:54:00 IST 2026`.

**State** (read with `--no-optional-locks`):
- W at open and at close: HEAD `63f3b176b026e0228d75595cbef6a4a76a805369`, porcelain `0`.
- History is linear: 0 merges, and `b394962ed` is an ancestor of the tip, so nothing was rewritten.
- The round-3 numstat equals the hand's figures: apply_harness +10 −1, 0129 +37 −14, CHECKER_CHANGES +28 −0, test_criteria_expand +10 −0, test_migrations +3 −2, test_staging_kept +27 −2.

**The export and the walls:**
- `git archive 63f3b176b -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` returned pipestatus `0 0`.
- The three walled directories are absent from the export ("No such file or directory" ×3).
- A `find` for `*DOSSIER*`, `crucible/ANSWERS*` and `.env` returns `0`.
- The indexed copy holds 1757 files, equal to the tip's file count once the walled prefixes are filtered out by name.

### Evidence, by mandate item

**1. My A1 (the readers that filter on `folded`)**
- **The two lines the cure names are true of the tree:**
  - `worker.py:924-926`: `… FROM spine.event_staging s WHERE … AND s.literal = %s AND NOT s.folded)`.
  - `notify/correction.py:383-385`: `… AND literal = 'correction.issued' AND NOT folded`.
- **The re-grep finds a third filtering reader**, among 5099's seventeen (`triage/ratify.py:280`):
  - `triage/ratify.py:280-282`: `(SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s AND folded = false AND literal = ANY(%s))`.
- **Two more of the seventeen select `folded` and branch on it:** `triage/handoff.py:374` and `:681`, with `:393` `return "pending" if not folded else "refused"`.
- **Commands:**
  - `grep -rn -E "[\"'][^\"']*\bfolded\b[^\"']*[\"']"` over `packages web/src tools scripts infra`, tests excluded and comment lines dropped.
  - `r2/tools/folded_readers.py`, which joins string seams. It reported 77 reads; its 10 "naming folded" hits included comments, which I inspected by hand.
- **The six views do not name `folded`.** A grep of comment-stripped SQL over every migration finds `folded` only in:
  - 0002 (the column);
  - 0013:76 (an index `WHERE`);
  - string literals in 0096, 0123 and 0124;
  - 0127's SQL functions (`:308-309`, `:349-350`, which branch on `s.folded`);
  - 0129 itself.
- So "most not filtering" is still true (14 of 17 do not filter in a WHERE). The enumeration that follows it is incomplete (A1).

**2. My A2 (ruling 262)**
- The header quotes the selected option without its "(Recommended)" mark, "Confirm, land the guard, commit shape b wide", and quotes "The record's reading stands". Both are verbatim from `RULINGS_2026-10-13.md:13`.
- Decision 1 is the E5.4 reading (`FOUNDER-BATCH-2026-10-11.md`, item 52: "(1) **The E5.4 reading**"). Ruling 262 answers it, so "decision 1 … is RULED" is exact.
- The decision-2 ceiling quotes "a committed hardening before the first real campus, built when your deployment hand is available", verbatim.
- The decision-3 ceiling quotes "the owner's DISABLE TRIGGER refused", verbatim. "To non-superusers" sits outside the quotation marks and comes from the ruling's question text.
- The superuser sentence's "honest scope" is `apply_harness.py:31-40`.
- Entry 32's dated line quotes the superseded sentences correctly. It changes only the inner quotation marks of "proof-bearing".
- **Exact and honest.** One sentence is a promise, not a fact: "the hand's docket carries it after this lands" (A2).

**3. My A3 (the mid-fold race)**
- **The clause matches my round-1 lines verbatim:** "RAISED 23514 staging_rows_are_kept" and "next fold (clean beat) {'sealed': 0, 'quarantined': 0}".
- **"Before 0129 the race sealed the raced row" is now measured.** It was by reading in my round 1. I re-drove the race (`r2/tools/race.py`, which wraps `fold._canonical` and flips the row from a second autocommit `spine_app` connection) on a main export (128 migrations, three staging triggers):
  - `[race] fold result when a writer flips mid-fold: {'sealed': 1, 'quarantined': 0}`
  - `[race] events carrying the raced row: 1`
- **At the tip:**
  - `RAISED 23514 staging_rows_are_kept`
  - events carrying the raced row: `0`
  - next fold `{'sealed': 0, 'quarantined': 0}`
- **"That tenant's whole batch rolls back … re-folds next beat" is now measured on a two-row batch** (`r2/tools/race2.py`: an innocent row staged first, the raced row second):
  - `rows the fold reached, in order: ['n-first', 'n-race']`
  - `events carrying the FIRST (innocent) row after the raised fold: 0`
  - `FIRST row folded after the raised fold: False`
  - `next fold (clean beat): {'sealed': 1, 'quarantined': 0}`
  - `events carrying the FIRST row after the next fold: 1`
- `worker.beat`'s named error (`worker.py:1741-1742`) is by reading only.
- **I accept the maker's choice of no race witness.** The race is decided by the re-flip refusal, and the cured witness now drives that directly for both roles (`test_staging_kept.py`'s `self._update("folded = true")` on a folded row, requiring name and 23514). The rest is the fold's and the beat's existing behaviour, which this unit does not change. A race witness would patch a private function to pin a ceiling's mechanism, not a law. The ceiling needs no deterministic witness.

**4. My A4 (a no-op on a 0127 row)**
- The order paragraph now reads: "a NO-OP rewrite of a 0127 row is refused under this migration's name, because 0127 admits a no-op and this guard refuses one".
- That is exactly what I measured: `[0127 row, …] rewrite card_id -> NULL REFUSED 23514 constraint=staging_rows_are_kept` on the card-free artifact fact.

**5. The product SQL is unchanged**
- `r2/tools/sqlcmp.py` compares 0129 at `b394962ed` and at the tip:
  - from `BEGIN;` to the end of the file: `tail-from-BEGIN equal: True bytes 1229 1229`;
  - `test_migrations.strip_comments` output: whitespace-normalised equal `True`;
  - raw output differs only in the blank lines the stripped comments leave;
  - the diff: `changed lines 51 (+37 -14) non-comment changed lines: 0`.
- **The harness's new probe, red then green:**
  - The tip harness over a D1 copy of 0129 (`- 'folded' - 'literal'` on both sides), container `spine-scratch-pg-5101`: exit `1`, `✗ expected refusal but succeeded (as spine_app):`, 129 applied, and no 0129 line printed.
  - Control: the round-2 harness (`b394962ed:db/apply_harness.py`, which differs from the tip's only by the new probe and its print line, 11 diff lines) over the same D1 copy: exit `0`, `db-apply: GREEN …`.
  - So the red is the new probe. This also reproduces 5102's B1 in the harness.
  - At the tip on the real 0129: exit `0`, 129 applied, `• applied 0129_a_staged_event_is_kept.sql · sha reconciled 0064027da8f7…`, the 0129 line now ending "…the un-flip and the flip carrying a rewritten literal likewise…", and `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.
- **How I ran the harness:** `python3 -I -B -c "…h.CONTAINER='spine-scratch-pg-5101'…"`. The harness's own constant is the unworkered `spine-scratch-pg` (`db/apply_harness.py:109`).

**6. The witness as cured**
- **The loop.** `with self._txn(role) as cur: for column, clause in REWRITES.items(): fresh = self._stage(cur); self._refused(cur, self._update("folded = true, " + clause), (T1, fresh))`.
  - Each clause gets its own new INSERT, which defaults to unfolded.
  - Each refusal runs in a savepoint, so no clause disturbs another.
  - The owner's path is the same statement text and parameters; only `SET LOCAL ROLE spine_app` differs.
  - Every clause changes its value against the staged row.
- **Driven by me** (`r2/tools/flipwith.py`, which imports the tree's own `REWRITES`, 8 entries): 16 of 16 flip-with-clause attempts were `fresh row folded=False | … REFUSED 23514 constraint=staging_rows_are_kept`, for both roles. `tenant_id` alone was refused the same way.
- **`tenant_id`.** `_refused`'s defaults are `name=KEPT, state="23514"`, and the loop passes neither, so the test does **not** accept just any refusal.
  - At the tip the guard answers first, for both roles: the BEFORE row trigger fires ahead of the policy check and the FK.
  - Without the guard, on main, the same clause gets `spine_app` → `REFUSED 42501 … new row violates row-level security policy`, and owner → `REFUSED 23503 constraint=event_staging_tenant_id_fkey`. Either would turn the witness red.
  - So the witness's claim for that clause is true, and the maker's "D1-tenant red by RLS and FK" is the expected shape.

**Counts** (by AST, `b394962ed` → tip):

| module | assertions | tests | per-kind diff |
|---|---|---|---|
| test_staging_kept | 15 → 15 | 6 → 6 | none |
| test_migrations | 34 → 34 | 10 → 10 | none |
| test_criteria_expand | 96 → 96 | 27 → 27 | none |

- `self._refused(` call sites in test_staging_kept: 11 → 14 (`grep -c`).
- The removed lines in `packages`/`db`, excluding SQL comments: one print-string fragment, two comment lines and two docstring lines. No assertion was removed.

**7. Modules, once each, one per shell call, `SPINE_TEST_WORKER=5101`, from the export (the indexed copy where named)**

| module | result |
|---|---|
| `test_staging_kept` | `Ran 6 tests in 27.716s` / `OK` |
| `test_schema_immutability` | `Ran 6 tests in 29.823s` / `OK` |
| `test_migrations` | `Ran 10 tests in 0.501s` / `OK` |
| `test_migration_release` | `Ran 18 tests in 65.152s` / `OK` |
| `test_criteria_expand` | `Ran 27 tests in 51.954s` / `OK` |
| `test_rls_probe` | `Ran 5 tests in 35.324s` / `OK` |
| `test_tenancy_guard` | `Ran 11 tests in 37.477s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 49.926s` / `OK` |
| `test_fictional_register` (indexed copy) | `Ran 13 tests in 16.441s` / `OK` |
| `test_stranger` (indexed copy) | `Ran 34 tests in 8.137s` / `OK` |

In total: 10 modules, 136 tests, all OK.

- **The map.** `tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **The person-data guard** (`pii.py`'s `non_fictional_pii`, one `git diff --no-renames --text -U0` per path):
  - Round 3: `paths=6 added_lines=115 hits=0`, equal to the 115 claimed.
  - The whole unit `a2eed0dfb..63f3b176b`: `paths=14 added_lines=794 hits=0`. 794 equals the numstat total.
  - Controls: a look-alike domain gives `['email']`; a fictional pair gives `[]`.
- **Not re-run, because round 3 does not touch them:** the six cleanup modules, journeys 1–5, `test_governed_handoff` and `test_living_loop`.
  - The round-3 diff names none of their files.
  - 0129's executable SQL is byte-identical (item 5).
  - The harness change adds one probe, and nothing I read moves them.
  - My round-1 runs at `b394962ed` (22 modules, 408 tests, all OK) stand for them.
- **The record.**
  - `exchange/CHECKER_CHANGES.md` is +28 −0, so append-only.
  - The round-3 note's revert line equals `git rev-list a2eed0dfb..63f3b176b` exactly, newest first, 18 commits.
  - Its account of my round 1 ("BLOCKING **None.**", five advisories, "SAFE") is accurate.

## BLOCKING

**None.**

## Advisory

- **A1. The A1 cure is one reader short, and the count it corrected was mine, taken from a truncated read.** 0129's header (lines 37-41), `test_staging_kept.py`'s docstring (lines 5-8) and entry 32's round-3 note ("naming the two reads that do filter") all name only `worker.py:924-926` and `notify/correction.py:383-385`.
  - `triage/ratify.py:280-282` also filters (`AND folded = false`), and it is one of 5099's seventeen.
  - `triage/handoff.py:374` and `:681` also select `folded` and branch on it (`:393`).
  - **The error was mine.** My round-1 A1 said "Two of the seventeen do filter". That figure came from a grep cut at `| head -20`, and `triage/` sorted below the cut. It is the truncated-read slip of E-1, and the maker copied my number faithfully.
  - Suggested cure, while 0129 is still provisional (a landed header is immutable): "most not filtering on `folded` — `worker.py`'s re-entry probe (`:924-926`), `notify/correction.py`'s pending-correction read (`:383-385`) and `triage/ratify.py`'s staged-ratification count (`:280-282`) do; `triage/handoff.py:374`/`:681` read `folded` and branch on it". Make the same correction in the docstring, and add a dated line under entry 32.
  - The conclusion (the staged copy is a read model after the fold) stands on the other fourteen.
  - This is record, not behaviour, so it is advisory.
- **A2. The ceilings now cite a docket item that does not exist yet.** The header and entry 32 say of decisions 2 and 3: "the hand's docket carries it after this lands".
  - It is a promise about a later act. It becomes true only when the hand opens that item.
  - The landing should open the item, naming ruling 262 and the three closures: the fold's own role, the chain closed to `spine_app`, and the owner's DISABLE TRIGGER refused to non-superusers. Otherwise a landed, immutable header points at nothing.
- **A3. The race clause is now measured end to end, with no action needed.**
  - Round 1's "before 0129 the race sealed the raced row" was by reading; it is now measured on main (`{'sealed': 1, 'quarantined': 0}`, events `1`).
  - The batch rollback and re-fold are now measured on a two-row batch (the innocent row: events `0` and unfolded after the raised fold, then `{'sealed': 1, …}` and events `1` on the next fold).
  - If the hand wants the header to carry the stronger evidence, these lines are quotable. The clause is already true as written.
- **A4. The combined-tree debts carry over from round 1's A5 and 5102's A4.** Round 3's note lists what the later lander owes:
  - runs on the combined tree;
  - the `resend_seal_no_truncate` order hazard;
  - the three `"0129"` keys, plus AC-10's `KNOWN_WIDENINGS`, re-keyed together with their comment blocks;
  - the anchor re-measured (5102's figure: 112);
  - register number 32.

  Nothing in round 3 changes them.

## Could not verify

- **`worker.beat`'s named-error line in the race.** By reading (`worker.py:1741-1742`); I drove `fold_staging`, not a beat.
- **The maker's sabotage battery** for D1 on `payload`, `card_id`, `created_at`, `staging_seq`, `staging_id` and `tenant_id`, and for D7 and D8, against the witness: not re-run, because my brief names only the harness's D1 red.
  - By reading, each `flip_with` clause and the re-flip leg bite as claimed.
  - A sabotage that admits only false → false no-ops would be caught by the `folded = folded` leg on the unfolded `noop` row. That is by reading; neither the maker nor I ran it.
- **The combined tree** with HARDENER-1 and AC-10: not built, not run.
- **The interpreter and the database version.** Everything ran on local Python 3.14.3, psycopg 3.3.4 and the floating `pgvector/pgvector:pg18` image. CI's Python 3.12 is a different oracle.
- **The docket item that A2 promises** does not exist yet, so it cannot be checked.

**Disclosures.**
- **No walled path was opened.**
  - The main export (`git archive a2eed0dfb -- db packages` with the three exclusions) and the tip export contained no walled directory.
  - In H, I read only the maker's round-3 report, both door reports, `RULINGS_2026-10-13.md` and item 52 of `FOUNDER-BATCH-2026-10-11.md`, and wrote nothing.
- **A miss of mine in round 1.** I drove the flip beside three rewrites myself, but never checked whether the witness did. Door 5102's B1 found the gap I missed.
- **Two minor convention points:**
  - one shell call wrote a scratch tool (`flipwith_main.py`) and its capture together;
  - my first `sqlcmp.py` run mis-filtered removed comment lines as diff headers and printed "+37 -0". I cured it and re-ran (+37 −14), and that is the figure above.
- **Containers.** Only `spine-intake-test-pg-5101` (through `db_util`; each module's `stop_db`, and each probe's `finally`) and `spine-scratch-pg-5101` (the harness's `finally`) were used. At close, `docker ps -a … | grep -c 5101` gave `0`.
- **Scratch at close.** The exports, the indexed copy, both D1 copies and the main export are deleted. Kept under `scratchpad/5101/r2/`:
  - `tools/`: `folded_readers.py`, `sqlcmp.py`, `race.py`, `race2.py`, `flipwith.py`, `flipwith_main.py`.
  - `out/`: the harness captures (`harness-tipharness-D1.txt`, `harness-r2harness-D1.txt`, `harness-tip.txt`), the race and flip captures, `folded_readers.txt` and `m-*.txt`.

SAFE
