*Landed copy: 3 build-account prefix(s) replaced; 0 co-founder span(s) replaced; 0 unregistered email token(s) redacted; 0 verified machine-number run(s) marked; 0 digest/path line(s) prefixed with `[sha256 line, transformed at landing] `; approved transformations and disclosures only.*

*Saved by the orchestrator from maker 4794's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# MAKER 4794: DL-1's cure after door 4746's refusal (B1, A11 taken whole, A13)

Clock (`date`): start Thu Oct 1 03:06:37 IST 2026; last reading Thu Oct 1 03:29:25 IST 2026. I ran as Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high; I ran as defined.

## Summary
The work is on branch `claude/dl1-delivery-matrix-cure-4794` in worktree `~/Work/.libration-platform-worktrees/dl1-delivery-matrix-cure-4794`. **It is not pushed**, as the brief says, so no branch sha was pushed. The local tip is `093314c0e658987828ba921c34f4f9c903385780` and its tree is `06d0f05b6a834f16ab6c22eff2d99f0180470637`.
- `2b47437771bb06ccd7913820f73a5529309c476c` test: G-A3's guard probes run on a row at each of the eight origin states, and a fetch count reset to zero is probed (door 4746 A11)
- `093314c0e658987828ba921c34f4f9c903385780` test: the SMS accept rung's three comments hold whichever rung the send path records, and the correction names the sentence it corrects (door 4746 B1, A13; comments only)

What the unit now does:
- The pair witness runs every 0089 guard probe on a row at each of the eight origin states, on both channels.
- It adds a `fetch_count = 0` probe.
- Door 4746's D4 and D5 are now red.
- The three SMS-rung comments are true before and after the send path's SMS rung changes, and the correction names the sentence it corrects.

## Basis
- **Base:** `c3e62e5c6114fd282169a719fa122164b8bddecb`. Worktree command: `git -C "<W2>" worktree add -b claude/dl1-delivery-matrix-cure-4794 "$HOME/Work/.libration-platform-worktrees/dl1-delivery-matrix-cure-4794" c3e62e5c…`, which printed `HEAD is now at c3e62e5c6 test: G-A3's guard probes reach each 0089 predicate whole, …`.
- **Where the code ran from:** `packages.__file__` = `~/Work/.libration-platform-worktrees/dl1-delivery-matrix-cure-4794/packages/__init__.py`. Python 3.14.3, psycopg 3.3.4.
- **Read whole:**
  - both briefs;
  - door 4746's `REPORT.md` and `REPORT-DELTA-C3E62E5C.md`;
  - maker 4733's `REPORT.md` and `REPORT-FOLLOWUP.md`;
  - both files at `c3e62e5c`;
  - 0089 whole;
  - ruling 161, the hand's reading of it, and the D-17 correction (C `exchange/RULINGS_2026-09-30.md`, BATCH 11, lines 298–324 and 354);
  - D-17's docket line;
  - SMS1-PLAN-ERRATA-1 lines 100–249, which contain W-5;
  - THE_HANDOFF §8 (with §8.8); TESTING_DOCTRINE whole; STANDING_AUTHORITY rule 36.
- **Read in part:** the delivery_projections column and constraint definitions in 0070, 0071, 0073 and 0074.
- **Verified true in the briefs:**
  - the three B1 phrases sit at model:20–21 and :60–61 and test:24 at `c3e62e5c`;
  - the D4 and D5 diffs have sha256 prefixes `eee3eb0e26f96084` and `5c5fe009032a1f34`;
  - the delivery_receipt_model's only importer is the test module (git grep with the walled paths excluded).
- **A count in the brief to reconcile:**
  - The brief says "288 writes … plus a `fetch_count = 0` probe". I run the fetch probe at every origin as well, so there are 304 writes: 288 of the eighteen probes plus 16 of the fetch probe. That matches the brief's "probes 288 + the fetch probe" when the fetch probe is counted separately.
- **Rule 36:** neither the files nor the commit messages cite ruling 161 by number or content. Commit 2's message says only that the founder "answered it on 2026-09-30".

## What was built
- **`packages/spine/tests/test_delivery_receipt_matrix.py`**
  - At `c3e62e5c`: 876 lines. At the tip: 887 lines, sha256 `9894057e978d4623`. `c3e62e5c`→tip is +31 −20; `aec4670b`→tip is +403 −14.
  - **A11:**
    - `GUARD_PROBES` gains `("counted forward only", "fetch_count = 0")`.
    - The probe block now loops `for origin in STATES`. Each iteration places a row by the existing `_insert`, then one setup UPDATE: `accepted_at = COALESCE(accepted_at, now()), first_fetched_at = now(), fetch_count = 2, deferred_until = now() + interval '1 day' WHERE tenant_id = %s AND delivery_id = %s`. The probes then run on that row, under `subTest(channel, origin, write)`.
    - The pair-matrix observation line gains `probe_origins` and `probe_writes`.
  - **B1:** at header line 24, "the SMS accept rung is the founder's open question, and these witnesses cannot see it" becomes "whether the SMS accept rung matches canon's table is not what these witnesses can see".
- **`packages/spine/tests/delivery_receipt_model.py`**
  - At `c3e62e5c`: 121 lines. At the tip: 123 lines, sha256 `e9a046e450cc1742`. `c3e62e5c`→tip is +12 −10; `aec4670b`→tip is +71 −1.
  - **B1 (header):** "whether an SMS provider accept may sit at `gateway_accepted` is the founder's open question" becomes "whether the SMS accept rung matches canon's table is not what these witnesses can see".
  - **B1 (ACCEPT's comment):** it now reads "The accept rung the send path records as built (`send.py`). It is neither canon's evidence table nor ruling 71, which chose the channel pair. When the send path's SMS rung changes, this constant and the SMS branch of `expected()` change with it." This is the door's wording.
  - **A13:** "Correcting the sentence above:" becomes `Correcting "Ruling71 ... selects SMS/email fake wires and their accept states" above:`.
- Measured at the tip:
  - `grep -c "open question"` is 0 in both files.
  - `grep -c -i 'DL-1\|dl1'` is 0 in both files.
  - No comment in either file names the SMS rung's value. `gateway_accepted` appears only in code: `STATES`, `RUNG` and `ACCEPT`.

## The witnesses
This is a test-only cure, so red was measured by sabotage. Each sabotage was applied uncommitted and each applied diff was compared with its file. Each was then run through `<S>/4794/run.py`, which records the interpreter's own exit status, HEAD, the dirty count and load1, and then restored. After each, porcelain was 0 and a byte comparison of the restored files against HEAD was True. After the whole set, a literal `cmp` of 0089, `send.py` and the model against `git show HEAD:` gave exit 0 for all three.

- **The control: D4 and D5 at the base `c3e62e5c`, both GREEN.** This is what A11 cures.
  - `label=base-D4 head=c3e62e5c dirty=1 exit=0 wall=18.8s load1=9.80 | Ran 1 test in 18.416s | OK`
  - `label=base-D5 head=c3e62e5c dirty=1 exit=0 wall=18.3s load1=9.53 | Ran 1 test in 18.006s | OK`
- **At commit 1 (`2b474377`), both RED:**
  - `label=c1-D4 head=2b474377 dirty=1 exit=1 wall=20.6s load1=5.97 | Ran 1 test in 20.146s | FAILED (failures=7, errors=32)`
  - `label=c1-D5 head=2b474377 dirty=1 exit=1 wall=23.7s load1=6.02 | Ran 1 test in 23.340s | FAILED (failures=16)`
- **At the tip (`093314c0`), all nine re-applied.** Line numbers are the tip's. Every applied diff is byte-equal (`cmp`) to its file, except the seam control (see below).
  - **D2** (`430d3552a0435686`): `label=tip-D2 head=093314c0 dirty=1 exit=1 wall=20.2s load1=9.13 | Ran 1 test in 19.860s | FAILED (failures=17)`
    - 16 reds at :750 `self.assertEqual(error, guard)`: the endpoint probe at 8 origins × 2 channels, `None != "delivery %: who was messaged, on what ch[263 chars]ange"`.
    - 1 red at :764, the HISTORY census.
  - **D3** (`11806baed4c18d02`): `label=tip-D3 head=093314c0 dirty=1 exit=1 wall=26.3s load1=9.42 | Ran 1 test in 25.910s | FAILED (failures=32)`
    - 32 reds at :750 (backward and NULL writes × 8 origins × 2 channels): `None != 'delivery %: the first fetch already happ[46 chars]ated'`.
  - **D4** (`eee3eb0e26f96084`): `label=tip-D4 head=093314c0 dirty=1 exit=1 wall=20.0s load1=13.01 | Ran 1 test in 19.532s | FAILED (failures=7, errors=32)`
    - 6 reds at :750, at the queued origin on both channels: `channel` is refused as `'delivery_projections_channel_check' != "delivery %: who was messaged…"`, and `created_at` and `delivery_id` are admitted (`None != …`).
    - 1 red at :762, the refusal-name census (the CHECK name was seen unexpectedly).
    - The 32 errors are a cascade, not separate findings. The admitted `delivery_id` rewrite loses the row, so the remaining 16 probes per channel on that queued row raise `TypeError: cannot unpack non-iterable NoneType object` at `_state` (:739 → :640).
  - **D5** (`5c5fe009032a1f34`): `label=tip-D5 head=093314c0 dirty=1 exit=1 wall=18.5s load1=12.86 | Ran 1 test in 18.089s | FAILED (failures=16)`
    - 16 reds at :750, the `fetch_count = 0` probe at every origin on both channels: `None != 'delivery %: fetches are counted forward only'`.
  - **σ1** (`914ce66c09f710b3`): `label=tip-sigma1 head=093314c0 dirty=1 exit=1 wall=18.1s load1=6.72 | Ran 1 test in 17.752s | FAILED (failures=3)`
    - 2 reds at :705: `None != 'delivery % may not move % → %: the hones[92 chars]ther'`.
    - 1 red at :760: `Lists differ: [('sms', 'outcome_ambiguous', 'carrier_del[57 chars]ed')] != []`.
  - **σ1b** (`682feb8ec79942fa`): `label=tip-sigma1b head=093314c0 dirty=1 exit=1 wall=19.4s load1=6.28 | Ran 1 test in 18.968s | FAILED (failures=32)`
    - 32 reds at :750 (forward and NULL writes × 8 origins × 2 channels): `None != 'delivery %: the accept moment was % — it[118 chars]cept'`.
  - **σ2** (`cf3ef9a06636f524`): `label=tip-sigma2 head=093314c0 dirty=1 exit=1 wall=20.6s load1=7.50 | Ran 1 test in 20.253s | FAILED (failures=1)`
    - Red at :811 in `_walk` (via :862): `Tuples differ: ('refused', 'gateway_accepted') != (None, 'failed')`.
  - **σ3** (`3c9b01e42f3e17d8`): `label=tip-sigma3 head=093314c0 dirty=1 exit=1 wall=19.9s load1=9.88 | Ran 2 tests in 19.565s | FAILED (failures=23)`
    - 22 pair reds at :715 `Counter() != Counter({(from, to): 1})`.
    - The sequences at :788 in `held`: `… one staged event per state change, none on a refusal or replay: seed 20260930, block 0, sms sequence 0, the first failing sequence's shortest failing prefix ['send:accept']`.
  - **Seam control** (maker's file `6a06f3515d761879`; applied `9e8db62d5128556c`): `label=tip-control-seam head=093314c0 dirty=1 exit=1 wall=18.7s load1=9.98 | Ran 1 test in 18.345s | FAILED (failures=1)`
    - Red at :885: `Tuples differ: ('control: not a condition',) != ()`.
    - Its applied diff is **not** `cmp`-equal to the maker's file. `diff` shows only two lines differ: the `index` line (blob hashes) and the hunk header (`@@ -67,7` against `@@ -51,7`). The hunk body is identical; `git apply` placed it by context because the model grew above it.

## Runs
All runs used worker 4794 (container `spine-intake-test-pg-4794`, port 10295), sequentially. Other agents' containers were up (`-4788`, `-4791`, `-4795`, `-4796`, `-4799`), and load1 ran 5.97–20.91.
- Base, whole module: `label=base-matrix head=c3e62e5c dirty=0 exit=0 wall=40.3s load1=10.46 | Ran 16 tests in 39.946s | OK`
- Pair witness on the working tree before commit 1: `label=try1-pairs head=c3e62e5c dirty=1 exit=0 wall=17.6s load1=6.67 | Ran 1 test in 17.231s | OK`
- **Tip, whole module:** `label=tip-matrix head=093314c0 dirty=0 exit=0 wall=39.4s load1=7.37 | Ran 16 tests in 38.969s | OK` (**16 tests**).
  - Observation, both channels: `{"admitted": 19, "case": "pair-matrix", "guards_in_0089": 7, "pairs": 72, "probe_origins": 8, "probe_writes": 152, "probes": 19, "refusal_names_seen": 8, "refused": 53}`. The eighteen probes at 8 origins × 2 channels are 288 writes, plus the fetch probe's 16, for 304 in all.
  - Sequence tallies, unchanged from `c3e62e5c`:
    - sms: `send:accept 784, send:ambiguous 102, send:refused 114, moved 723, same fact 564, refused 1362, cells 12`
    - email: `send:accept 816, send:ambiguous 100, send:refused 84, moved 1031, same fact 1254, refused 575, cells 12`
  - Named conditions: `asserted 0`.
- **Instruments at the tip, all dirty=0:**
  - `label=tip-test_suite_integrity … exit=0 wall=46.9s load1=11.12 | Ran 6 tests in 46.592s | OK`
  - `label=tip-test_fictional_register … exit=0 wall=12.8s load1=16.17 | Ran 13 tests in 12.670s | OK`
  - `label=tip-test_pii … exit=0 wall=18.4s load1=16.02 | Ran 14 tests in 18.103s | OK`
  - `label=tip-test_tenancy_guard … exit=0 wall=20.8s load1=13.51 | Ran 11 tests in 20.574s | OK` (run because the unit adds one SQL statement)
  - `label=tip-test_archmap … exit=0 wall=6.2s load1=12.97 | Ran 13 tests in 6.086s | OK`
  - `python3 -B tools/archmap.py --check`: exit 0, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
  - `python3 -B evals/check_landing.py --base aec4670ba83f7613a85f83a33628e2034ffa5c3e --head HEAD`: exit 0, `check_landing: ✓ all five checks clean`. Its own lines: 6 commits, 2 paths, "none of the 12 sealed paths touched", and person-data "clean over 474 added line(s) in 2 file(s)".
- **Paired seconds, base `c3e62e5c` against tip, alternated, whole module** (`<S>/4794/pair_wall.py`):
  - `pair-base-1 … load1=14.96 | Ran 16 tests in 80.118s | OK`, then `pair-tip-2 … load1=19.45 | Ran 16 tests in 51.644s | OK`
  - `pair-base-3 … load1=15.17 | Ran 16 tests in 58.665s | OK`, then `pair-tip-4 … load1=15.15 | Ran 16 tests in 74.918s | OK`
  - Tip minus base: −28.5 s and +16.3 s.
- **Paired seconds, the pair test alone, three rounds:**
  - base 25.553 s → tip 21.413 s
  - base 22.375 s → tip 24.916 s
  - base 20.198 s → tip 26.615 s
  - Tip minus base: −4.1, +2.5 and +6.4 s, at load1 17.0–20.9.
  - The earlier lower-load pair (`base-matrix` 39.946 s against `tip-matrix` 38.969 s) differs by −1.0 s.
- **What the seconds show:** the cost of the added writes cannot be separated from load. 304 probe writes replace 36, plus 16 inserts and setups.

## Instruments
None moved: no census anchor, no pinned set, nothing under `tools/` or `evals/`, and none of the fourteen bound files (`tools/stranger_sources.json` has 0 lines naming either file). The module's own four pins are unchanged: the state CHECK, `prosrc`, a probe for every RAISE, and 144 pairs. No register entry is drafted. Door 4746 applied the register's precedent (entry 2's note on T-1): a test that moves no check's teeth is not a checker change.

## Words and screens
None. No member or operator sentence is rendered. The only new text is comments and test output.

## Departures
1. **The fetch probe runs at every origin,** so there are 304 writes rather than 288. It is one line in `GUARD_PROBES`, which is the smallest mechanism.
2. **The setup UPDATE sets `accepted_at = COALESCE(accepted_at, now())`.** `_insert` leaves `accepted_at` NULL at queued, sending, outcome_ambiguous, endpoint_suppressed and failed. A NULL accept moment is outside the guard (`OLD.accepted_at IS NOT NULL`), so without this the accept probes would be admitted there. `_insert` is shared with the 64 cells and is unchanged.
3. **A13's sentence goes one step past the door's letter:** "not a ruling" became "not ruling 71's". I did this so the sentence stays true once the send path's SMS rung follows a later ruling, as the brief asks ("true before and after").
4. **A13 is quoted in ASCII:** `"Ruling71 ... selects …"` in double quotes with `...`, not the brief's `'…'`. The model file is pure ASCII (0 non-ASCII bytes at base and tip), and its header quotes with double quotes.
5. **The model header's last sentence is re-wrapped;** its words are unchanged.
6. **D4's cascade is left in place.** It shows as 32 errors after the first reds at :750. There were two cures and I took neither:
   - `transaction(force_rollback=True)` per probe would make the row-unchanged assertion vacuous;
   - a fresh row per probe would add 304 inserts.
7. **The trailer is the unit brief's shape,** with only the Opus `Co-Authored-By` line. It differs from the standing brief and from `c3e62e5c`, which carry Fable and Opus. The unit brief governs.
8. **No new `ponytail:` comment.** The existing four are unchanged.

## For the ledger
This is a claim for the landing. It does not change maker 4733's draft beyond its evidence cell:
- **G-A3 RED → AMBER** when this lands with its door. Its witnesses are the pair and sequence tests.
- The evidence cell must be the landed door report's tracked path, or empty. Door 4746 measured that the placeholder is refused.
- A1, A5, A6 and A7 stay the landing's. A12 is SMS-1's.

## Could not verify
- **Doctrine S2:** no E\* test was run under any sabotage, so KEEP against REDUNDANT is not established.
- **CI:** Python 3.12 on Linux was not run.
- **Idle-machine seconds:** not established (see Runs).
- **Store tenancy:** RLS as `spine_app` is not exercised; the tests run as the superuser `postgres`.
- **SMS-1's re-derivation:** that these comments stay true after it is established by reading W-5 only, not by running SMS-1.

## Closure
- **Worktree:** `git status --porcelain` → 0 at `093314c0`.
- **Paired timing:** it moved the worktree with `checkout --detach c3e62e5c` and back. It ended as `final claude/dl1-delivery-matrix-cure-4794 093314c0 porcelain 0`.
- **Container:** `docker ps -a --filter name=spine-intake-test-pg-4794` → 0 lines. `db_util.stop_db` removed it with its volume at each class cleanup.
- **Port:** 10295 has 0 listeners.
- **Volumes:** the 4 dangling volumes machine-wide were created 2026-09-12 and 2026-09-15, so none is mine.
- **Scratch, only under `<S>/4794/`:** `run.py`, `sigmas.py`, `pair_wall.py`, `commit1.txt`, `commit2.txt`, `runs/` (every log and summary), and `sigma/` (13 applied diffs).
- **Walls:** no product, sealed, canon, bound, `exchange/`, `evidence/` or `session/` byte changed. `git diff --name-only aec4670b HEAD` gives the two test files only. No other agent's container was touched. No network, no `gh`, no push. No walled path was opened.
- **Harness refusals:** none.
- **Revert:** `git -C "~/Work/.libration-platform-worktrees/dl1-delivery-matrix-cure-4794" revert --no-edit 093314c0 2b474377` returns both files to `c3e62e5c`.
