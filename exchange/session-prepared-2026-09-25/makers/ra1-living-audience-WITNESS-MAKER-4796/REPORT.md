*Saved by the orchestrator from maker 4796's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# MAKER 4796: RA-1-W, the witnesses for the living-audience comparison and the over-magnitude park (G-A14-a), red first

Clock (`date`, IST): began Thu Oct 1 03:06:37 2026, handed back after 03:40:32. I ran as Claude Opus 5.5 (`claude-opus-5-5`). My maker definition pins extra-high effort and the founder asked for high; I cannot read the effort I actually ran at from inside the run. I wrote no product byte and no migration, and I pushed nothing.

## Summary
- **Commit 1:** `6c84cdd651c9f7905e52933561e1f731d7eb0320` — `test: the living audience's witnesses, red first — a standing notice's changed audience parks for a named human (RA-1, G-A14-a)`.
- **Commit 2:** `c4d5334049d494272eccb7bae709cf3d25056b1f` — `chore: ARCHITECTURE_MAP.md regenerated`.
- **Tip tree:** `ce015bad3ed762f196299e1abc053fe43612592b`.
- **Branch:** `claude/ra1-living-audience-witness-4796`. Worktree (WT): `~/Work/.libration-platform-worktrees/ra1-living-audience-witness-4796`. Not pushed, as the brief says.
- **What the unit does now:** seven witnesses (W1–W6 from the errata, plus W7, the seeds refusal the hand added under A6) in `packages/spine/tests/test_living_audience.py`.
  - All seven are red at r17, in exactly the declared shapes.
  - All seven are green on an uncommitted prototype of the errata's design, which I applied as a measurement and never committed.
  - Every sabotage (σ) turns its witness red at a named line.

## Basis
**Base.** r17 `d3c31be4c45adb9e415cb00cef0437f7988480dd`. I made the worktree with `git -C "<W2>" worktree add -b claude/ra1-living-audience-witness-4796 … d3c31be4…`.

**Read whole:**
- the standing build brief and my unit brief;
- `PLAN-ERRATA-1.md`;
- door 4774's `REPORT.md` and `ERRATA-1-RECHECK-REPORT.md`;
- C `exchange/RULINGS_2026-09-30.md`, BATCH 11 and 15–16 (rulings 164, 175, 178 with the hand's readings);
- `exchange/THE_HANDOFF.md` §2, §3 and §8 (with the §8.8 index);
- `exchange/TESTING_DOCTRINE.md`;
- `exchange/STANDING_AUTHORITY.md` rules 34–38.

**Read, not re-verified:** the plan (`PLAN.md`) through the errata, which supersedes it whole.

**Reused as readable claims:** door 4774's `<S>/4774/probe/smoke3.py` and `<S>/4774/proto-e1/`. My prototype started from that proto-e1, changed as listed under "The prototype" in Departures.

**Facts in my briefs or the plan that I found wrong against the bytes:**
1. **The plan's σ5 (the removal-direction test dropped) does not redden W1 at its leg 6 as written.** In that leg, three newcomers stay while OKAFOR and TAM leave, so the additions alone park (3 × 20 > 20). Driven on the prototype with the plan's leg 6: `[s5-on-PLAN-leg6] exit=0 … Ran 1 test in 22.976s / OK`. I changed leg 6 (see Departures). Now σ5 reddens it: `line 634 … AssertionError: 'within_guard' != 'parked'`.
2. **σ3 (the digest comparison dropped)** reddens W1 at leg 1, not leg 4: an unchanged audience records an empty-delta seal. Measured: `line 574 … Lists differ: [('system_job', {'cause': 'observed, not a[…]` vs `[]`.
3. **σ8 as the plan words it (a member ref in the payload)** reddens W1 at leg 2's exact key set, not leg 8: `line 582 … Lists differ: ['added_refs', …]`. Leg 8's own teeth are shown by σ8b (a ref leaked into the beat's return): `line 655 … Lists differ: ['loop-newa', 'loop-newb', 'loop-newc'] != []`.
4. **The Landing-Basis date.** The brief's trailer reads `founder 2026-09-30 · rulings 164 175 178`. Ruling 178 was answered 2026-10-01 (BATCH 16's header: "answered 2026-10-01 … recorded 02:20:43 IST 2026-10-01"). I kept the trailer verbatim as instructed. The landed text cites 178 as "the founder's ruling of 2026-10-01".
5. **"B = 20 + the declaration-only member" (the unit brief).** The errata's count is 4 + 15 + 1 = 20, with the declaration-only member inside the 20. I built the errata's count. It was measured on the prototype as `approved_count` 20 and `observed_count` 21 at leg 2.

## What was built
**`packages/spine/tests/test_living_audience.py`** (new; 667 lines; sha256 `8fc2fbf599cd59aa`). It enacts errata §5 (W1–W6) and §8's U-W, under the hand's adjudication of A1–A7.

**Top level.** Only modules that exist at r17: `worker`, `criteria.people`, `notify.draft`, `notify.audience_delta._SEEDS`, `notify.compose.record_approval`, `tests.db_util` and `tests.test_living_loop`. It also has:
- the constants `PARK_KIND = "living_audience_parked"`, `ACTOR = (system_job, notify.living_audience)` and `SEAL_KEYS` (the errata's eight payload keys);
- `P, Q, ABSOLUTE = _SEEDS["D048-row6"]`;
- `_cause(...)`, which formats the errata's cause text from the seed (A4).

**`Guard` (pure).** W2: the errata's ten `(baseline, changed)` rows, keyword calls only, with `assertIs(bool)`. The `(0,1)` row cites "the founder's ruling of 2026-10-01", by date only (A3).

**`LivingAudienceEdges`** (one `start_db()`; five places `space-edge-a`…`e`, four letter-only residents each). Each notice is landed by `_own_notice`, the pattern of `test_confession::_a_signed_notice`, named in the docstring (A2).
- **W3 `test_a`:** the snapshot is sealed with `seeds` withheld (a patch on `draft.seal_assessment`), then three newcomers and a beat. Asserts `{"notice_id": N, "code": "seeds_unrecorded"}` is in `unobservable`, and that N has no seal and no park.
- **W4 `test_b`:** two autocommit workers, with `living_audience.acquire_candidate` patched to a real call followed by `Barrier(2)`. Asserts both passed the barrier, exactly one seal for N, and at most one open park.
- **W5 `test_c`:**
  - Precondition asserted: the card's only open task is its first park.
  - A second over-guard delta is written.
  - `living_audience.open_task` is patched to wait (at most 10 s) until PostgreSQL shows a backend blocked by the organ's pid, then call the real one.
  - The human's resolve runs through a `TestClient(raise_server_exceptions=False)`.
  - Asserts: the race was set up; the human waited ≤ 0.7 s; 200; `{"notice_id": N, "error": "LockNotAvailable"}`; no seal from the attempt; the next beat records the delta and opens a new park.
- **W6 `test_d`:** `synthetic = false`, restored with `addCleanup`. Asserts `living_audience == {"enclosed": "not_fictional"}`, then exactly the one lawful error key `emergency_handoff`, starting `HandoffRefused: ` (A1), and no seal or park.
- **W7 `test_e`:** a hand-built audience on a triaged card. Six bad seeds (`["space edge e"]`, `[""]`, a BEL control character, `[]`, a bare string, `[7]`) each raise `ValueError`. Nothing is sealed or staged. The control: a lawful seed is sealed, and the column holds `[[place]]` (A6).

**`LivingAudienceJourney`** (one `start_db()`). W1, legs 0–9:
- the fixture: 15 further HALL residents with SMS contacts in 555-01xx, generated in code, plus the declaration-only member `loop-decl`;
- the beats are the worker's own, the human acts are routes (approve, holds, stale, resolve), and the ending is `_skeptic`;
- the helper `_organ_seal` asserts: the count, the actor type, the exact key set, `notice_id`, `approval_id`, the classification, the delta, `approved_count == 20` (its message says "STILL OWED", A7), `observed_count`, and the exact cause formatted from the seed.

**`ARCHITECTURE_MAP.md`** (+2 −1; 1,618 lines; sha256 `815bf28e2288397f`): regenerated by `tools/archmap.py`, in its own final commit.

## The witnesses
**Red at the committed tip** (no product change; `[tip-red] exit=1 head=6c84cdd651c9 dirty=0 start=03:28:27 end=03:29:15 wall=48.0s`): `Ran 7 tests in 47.237s` / `FAILED (failures=1, errors=12)`.

| Witness | Declared first red | Pasted first red |
|---|---|---|
| W1 | FAIL at leg 2 (behavioural) | `line 582 … AssertionError: 0 != 1 : expected exactly 1 organ seal(s): []` |
| W2 | ImportError inside the test | `line 182 … ModuleNotFoundError: No module named 'packages.spine.notify.living_audience'` (a subclass of ImportError) |
| W3 | KeyError | `line 272 … KeyError: 'living_audience'` |
| W4 | ImportError inside the test | `line 284 … ImportError: cannot import name 'living_audience' from 'packages.spine.notify'` |
| W5 | ImportError inside the test | `line 320 …` the same ImportError |
| W6 | KeyError | `line 419 … KeyError: 'living_audience'` |
| W7 | TypeError (added by A6) | `line 475 … TypeError: seal_assessment() got an unexpected keyword argument 'seeds'` (each of the six subTests) |

W7 then also errors at `line 476 → 464` with `psycopg.errors.UndefinedColumn: column "seeds" does not exist`, after the first red.

The same shapes were measured on the pre-commit bytes (`[base-red-precommit] exit=1 … wall=47.7s`).

**Green on the prototype** (uncommitted, applied on the committed tip; see Departures): `[proto-green] exit=0 head=c4d5334049d4 dirty=5 start=03:32:31 end=03:33:18 wall=46.5s` / `Ran 7 tests in 45.762s` / `OK`.

**One σ per witness.** Each was applied alone to the prototype, run against its named witness, and restored. The diffs are under `<S>/4796/sigma/`.

| σ | One-hunk change | Witness and first failing line | Summary |
|---|---|---|---|
| s1 | `_sweep` loses the call | W1 leg 2, `582`: `0 != 1 …` | `Ran 1 test in 23.272s` FAILED |
| s2 | `>=` in the percent term | W1 leg 2, `582`: `'parked' != 'within_guard'` | 21.120s FAILED |
| s3 | digest comparison dropped | W1 leg 1, `574` | 19.962s FAILED |
| s4 | `open_task` dropped | W1 leg 3, `596`: `unexpectedly None` | 22.270s FAILED |
| s5 | removal-direction test dropped | W1 leg 6, `634`: `'within_guard' != 'parked'` | 22.301s FAILED |
| s6 | `_assess` passes no seeds | W1 leg 2, `582`: `0 != 1` | 20.848s FAILED |
| s7 | B = the signed set, no withdrawal filter* | W1 leg 7, `647`: `4 != 3 : a self-withdrawal was recorded as a departure` | 21.223s FAILED |
| s8 | a ref in the payload | W1 leg 2, `582`: key set | 21.409s FAILED |
| s8b | a ref in the beat return | W1 leg 8, `655` | 22.202s FAILED |
| s9 | the organ gated on the understanding seam | W1 leg 3, `594`: `1 != 2` | 21.126s FAILED |
| s10 | `changed >= absolute` | W2 `198`: `True is not False` at (500,25) and (1000,25) | 0.006s FAILED |
| s11 | a NULL-seeds fallback | W3 `271`: `code 'candidate:empty-seeds'` | 19.082s FAILED |
| s12 | the digest read moved before the lock | W4 `306`: `2 != 1 : two workers recorded one delta twice` | 20.257s FAILED |
| s13 | `SET LOCAL lock_timeout` removed | W5 `395`: `500 != 200 … ('human': (500, 'Internal Server Error'))` | 20.040s FAILED |
| s14 | enclosure removed | W6 `419`: `{'observed': 1, 'recorded': 1, 'parked': 1, …} != {'enclosed': 'not_fictional'}` | 18.281s FAILED |
| s15 | `is_name_shaped` dropped from the seeds check | W7 `474`: `ValueError not raised` | 17.848s FAILED |

\* s7 is written as `B = set(signed)`, which has the same effect as the plan's "from `_approved_people`" (no withdrawal filter). This is disclosed, not the plan's literal hunk.

**Notes on the σ runs:**
- **σ10 and W1.** Under σ10, W1 stayed green: `[sigma-s10-1] exit=0 … Ran 1 test in 20.753s OK`. That is W2's S2 half.
- **σ12 is a timing race.** It was red in both of its runs: the dry run and the battery.
- **s8b was re-cut once.** Its first form leaked before `added` existed, so it tested a NameError, not a leak. That log is kept as `sigma-s8b-first-form-NameError.log`.
- **After the battery,** the prototype was reverted: `reverted; clean`, and `git status --porcelain` shows 0 lines.

## Runs
Every run went through `<S>/4796/run.py`, which records the interpreter's own exit status, HEAD and the dirty count. Unless noted, these are at the tip, `dirty=0`.

| Run | Result | Wall |
|---|---|---|
| `test_suite_integrity` | `Ran 6 tests in 42.564s` / `OK` (exit=0, head 6c84cdd651c9) | 42.8s |
| `test_fictional_register` | `Ran 13 tests in 12.146s` / `OK` | 12.2s |
| `test_pii` | `Ran 14 tests in 18.529s` / `OK` | 18.8s |
| `test_tenancy_guard` | `Ran 11 tests in 20.230s` / `OK` | 20.4s |
| `test_archmap` | `Ran 13 tests in 5.764s` / `OK` (head c4d5334049d4) | 5.9s |

**Map check:**
- `python3 -B tools/archmap.py --check` on the witness commit: exit 1, "differs from regeneration at line 989" (162 → 163 files; 153 → 154 test modules).
- After the regeneration commit: exit 0, "ARCHITECTURE_MAP.md is byte-equal to regeneration".

**Landing checker:** `python3 evals/check_landing.py --base d3c31be4… --head c4d53340…` exit 0: "all five checks clean". The five: sealed set untouched; append-only; trailers parsed by `git interpret-trailers`; digests; person-data "clean over 669 added line(s) in 2 file(s)".

**Partition,** by the runner's own `partition()` imported from WT (`<S>/4796/partition_probe.py`):

| Shard | Base: modules / bytes / `start_db(` sites / DB modules | Tip: modules / bytes / `start_db(` sites / DB modules |
|---|---|---|
| 1 (test_confession) | 26 / 1,157,012 / 32 / 22 | 26 / 1,103,092 / 33 / 22 |
| 2 (test_workorder) | 26 / 1,329,602 / 24 / 19 | 26 / 1,134,462 / 25 / 21 |
| 3 (test_pipeline) | 26 / 1,257,976 / 23 / 18 | 26 / 1,272,884 / 23 / 18, **with the new module** |
| 4 (test_console) | 25 / 1,043,677 / 27 / 18 | 26 / 1,206,526 / 23 / 18 |
| 5 (test_damper) | 25 / 1,101,320 / 21 / 19 | 25 / 1,230,113 / 25 / 18 |
| 6 | 25 / 993,070 / 38 / 21 | 25 / 967,939 / 38 / 21 |

- Module count: 153 at the base, 154 at the tip.
- "existing modules that change shard: 79 of 153".
- No HEAVY module moved.
- I did not measure seconds per shard.

## Instruments
**None moved.** No census anchor, pinned set, `tools/` or `evals/` file, db-apply gate or bound file changed. `ARCHITECTURE_MAP.md` is the map's regenerated output, in its own commit. No register entry is owed.

## Words and screens
**None rendered.** No member or operator sentence was added. The sealed `cause` string that W1 asserts is the errata's §1.3 machine text. It appears in the verified export, not on a screen. The words are the plan's and are not seated; that is for the hand to weigh.

## Departures
1. **W1 leg 6** also supersedes `loop-newb` and `loop-newc`. The delta becomes {added 1, dropped 2} with observed 19, so the departure alone parks and σ5 bites. The plan's leg 6 was driven green under σ5, so it could not bite.
2. **W3 builds its snapshot by the hand's A2 pattern** plus a patch on `draft.seal_assessment` that withholds `seeds`, as door 4774 drove it. It does not use the errata's hand-built `test_notify_compose` fixture, whose fictional membership refs would not resolve at the send.
3. **W5's timing bound is stricter than the errata's.** The errata measures from observing the block to releasing the organ. I measure the human's wait age at release by PostgreSQL's own clock (`pg_locks.waitstart`) and assert it is ≤ 0.7 s. The failure message says a slow machine is not a verdict on the product.
4. **W7** is the seeds-refusal witness the hand added (A6). It is not in the errata's W-list. It sits in the edges class as `test_e`, with a positive control.
5. **W4** additionally asserts that both workers passed the barrier, so the witness cannot pass because one worker never ran.
6. **The prototype.** It is door 4774's proto-e1 with two changes: its cause is formatted from the seed, and its probe log is removed. It lives at `<S>/4796/proto/`: `apply.py`, `living_audience.py`, the 0129 SQL, and `prototype-tracked.diff`. It was never committed.
7. **What the witnesses bind the builder to** (for U-B's brief):
   - `living_audience.acquire_candidate` and `living_audience.open_task` must be module-level names, called with `card_id=` as a keyword (W4 and W5 patch them);
   - `_assess` must call `seal_assessment` through `draft`'s module global (W3 patches it);
   - the exact payload key set and the exact cause text;
   - `exceeds_guard` must return a `bool`;
   - `last_inch.living_audience` must appear under the errata's §1.4 rule.
8. **No `ponytail:` comment is added.** The file has no deliberate ceiling beyond W5's `deadlock_timeout` dependence, which its docstring names.

## For the ledger
**This unit moves no row.** Red witnesses cannot land alone on a green oracle; they land with U-B.

The claim for that landing: `exchange/CAPABILITY_LEDGER.md:194` G-A14-a is `UNMEASURED … RED` at r17. On U-W + U-B green it becomes the hand's to move (ruling 125). W1 is the candidate witness and its admission to E\* is the hand's (ruling 159). The row's words stay the founder's (F-3).

## Could not verify
- **The builder's real code.** Everything green is on my uncommitted prototype, not on the builder's code.
- **The full oracle and the other bound modules** were not run with the organ; that is the orchestrator's.
- **W5's actual wait age** on a green run is not printed. I know only that it was ≤ 0.7 s in each green run: 2 of 2.
- **σ12's bite depends on timing.** It was red in 2 of 2 runs; I measured no rate.
- **Seconds per shard** after the re-deal: not measured.

## Closure
- **WT is clean at the tip** `c4d533404`: `git status --porcelain` → 0 lines.
- **My container is gone:** `docker ps -a --filter name=spine-intake-test-pg-4796` → nothing. Each class removes it with its volume through `db_util.stop_db` (`docker rm -f -v`). I touched no other agent's container.
- **None of my processes are still running** (count 0).
- **Scratch is only under `<S>/4796/`:**
  - `run.py`, `battery.py`, `sigma.py` and `partition_probe.py`;
  - the `logs/`, `sigma/` (16 diffs) and `proto/` directories;
  - the partition files, the two commit messages, and two witness copies from the σ5 leg-6 measurement.
- **Nothing was pushed.** No `gh`, no network.
- **The harness refused nothing.**
- **To revert** (the branch is unpushed):
  - `git -C "<W2>" worktree remove "$HOME/Work/.libration-platform-worktrees/ra1-living-audience-witness-4796"`, then `git -C "<W2>" branch -D claude/ra1-living-audience-witness-4796`;
  - or, on a carrying branch, `git revert --no-edit c4d533404 6c84cdd65`.
