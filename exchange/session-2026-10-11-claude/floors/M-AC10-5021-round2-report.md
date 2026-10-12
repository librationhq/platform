*Saved verbatim by the orchestrating hand from worker 5021's round-2 SubagentHandback message (M-AC10 round 2 on claude/ac10-crash-5021, 09c46cbf5..e4717859e; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:52 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5021: AC-10 round 2 report, branch `claude/ac10-crash-5021`, worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/ac10-crash-5021`

All ten items are built, each in its own commit, plus two follow-up commits. The tip is `e4717859e`. The whole module list passed at the tip: the floor's 1,000 trials ran green with the beat recovering by itself, and the apply harness printed GREEN. The branch is local only: nothing pushed or fetched, no pull request. Two doors are owed on the tip before it can land.

## State when I resumed
- Clock: 05:35:28 IST, 2026-10-12.
- HEAD `09c46cbf5`; `git status --porcelain --ignored` printed 0 lines; 0 containers named 5021.
- No round-2 item had a commit. Before the cut-off I had only read both door reports whole, ruling 131 and `exchange/PROVISIONAL_SETTINGS.md`. I picked up from there.

## The items, commit by commit (base `09c46cbf5`)

**1. B1, the double resend — `f7b23a085`.**
- The resend's compare-and-swap now also matches the `attempt_count` and `updated_at` it read. A miss counts as `raced` and writes nothing.
- The ended-notice check moved inside the resend's own transaction, re-read under a share lock on the notice (5074's A8).
- Red first: `Ran 6 tests in 27.382s` / `FAILED (failures=2)`. B1 witness: `Tuples differ: (2, 0) != (0, 2)`. A8 witness: `2 != 0 : {… 'resent': 2 …}`.
- Green: `Ran 6 tests in 38.318s` / `OK`.
- Sabotages: putting the state-only CAS back reddens the B1 witness; removing the in-transaction check reddens the A8 witness.

**2. The schema keeps its wall — `60f34bc55`.** In migration 0129:
- The two reconcile edges now check the channel: sms may only go to `gateway_accepted`, email only to `dispatched` (5074's A5).
- `outcome_ambiguous → queued` gets its own ENABLE ALWAYS trigger, `delivery_resend_is_once_and_live`. It refuses a resend unless the notice is `dispatching` or `notice_active` (read FOR SHARE). It refuses a second resend if any `delivery.resent_on_ambiguity` already names the row, reading both `spine.event_staging` and `spine.events`.
- **One addition beyond your spec, and why:** the trigger also stages the `delivery.resent_on_ambiguity` seal itself, and the code stopped staging it. Your rule (a) alone still lets through the probe you wanted refused. A seal written after a move is invisible to that move's own BEFORE trigger, and a raw writer may write no seal at all, so two resends in one transaction would pass. With the schema staging it, the first resend's seal is what the second one meets.
- The 0129 header now says what the schema holds and what only the code holds (5075's A1), and names the ceilings: `attempt_count` stays resettable, and the owner can delete an unfolded staged seal.
- Red first: `Ran 1 test in 29.228s` / `FAILED (failures=8)` — all four probes admitted, for the owner and for `spine_app`. Green with the class: `Ran 7 tests in 21.784s` / `OK`.
- Sabotages on 0129, each reddening its probe for both roles: the once-bound switched off, the live-notice check inverted, the channel check opened.
- Checker moves, each refusal recorded first:
  - `test_migrations` ALWAYS anchor 106 → 107 (`AssertionError: 107 != 106`).
  - The model gains `CHANNEL_EDGES` (matrix `Ran 16 tests in 56.141s` / `FAILED (failures=2)`, then `Ran 16 tests in 67.883s` / `OK`).
- One schema-shape fix you should know about: the corpus's counting tripwire refused the plpgsql `SELECT … INTO` ("creates a table invisibly"). I wrote the trigger with a row variable and a `PERFORM … FOR SHARE` instead; the tripwire itself is untouched.

**3. The beat recovers by itself — `0ab86deae`, plus follow-up `c090188ef`.**
- Fork 2 settled on PS-5's 60 s: `send.SEND_UNKNOWN_SECONDS = 60`, marked PROVISIONAL, registered as PS-104.
- `worker._dispatch` now first resumes any `dispatching` notice none of whose rows has moved for 60 s (`_resume_stranded`), then calls `mark_ambiguous` at 60 s.
- `mark_ambiguous`'s move now carries the clock it read (`_move(since=…)`) and skips a row it lost. Otherwise a row that came back to `sending` for a new call could be taken for dead.
- Witness: the harness now recovers by the beat alone, with no operator act.
  - Red at smoke 3: `Ran 5 tests in 50.666s` / `FAILED (failures=5)` — "notice left 'dispatching'" at points 1 and 5, "DROPPED at 'sending'" at points 2–4.
  - Green: `Ran 5 tests in 43.675s` / `OK`.
- Sweep witness: red with `since` removed (`1 != 0 : the sweep took a live call for dead`), green with it.
- The follow-up came from the full 1,000 at the default, which failed one trial: `20261011:call_in_flight:email:35: notice left 'dispatching'` (`Ran 14 tests in 192.196s` / `FAILED (failures=1)`). The harness had aged only the ambiguous rows across the window, so the notice's other rows kept it from reading quiet to the next beat. Now every row ages. That trial's table row had also read as a success; any failed trial now reads FAILED.

**4. An exhausted row escalates — `ab3114b21`.**
- Fork 1 settled under ruling 131. A row still `outcome_ambiguous` after its one resend counts as a closed channel in `restore_reach.py` (`_EXHAUSTED`), so the person gets a last-inch task.
- The task's reason is the new word **`outcome_unknown`** (my proposal), sealed with `restore_reach.opened`. 0129 restates the reason CHECK as 0094's three words plus this one.
- `RESENDS_ON_AMBIGUITY = 1` is marked PROVISIONAL and registered as PS-105.
- **The operator's sentence for the word is a DRAFT, not seated** (SR-5; ruling 147). It sits in `lexicon.ts`'s note with the entry set to `null`, so the console shows the bare word until you seat a sentence.
- To keep the lexicon guard green I also changed `design/console/DESIGN.md`: §11-A35 lists the word, and §11-A20's derived counts move (118 → 119; reason 3 → 4; 123 → 124; 92 → 93).
- Red: `Lists differ: [] != [('outcome_unknown', True)]`. Green with the class: `Ran 9 tests in 30.827s` / `OK`.
- Sabotages: the exhausted rule switched off gives the same red; the word swapped gives `[('unreached_timeout', True)] != [('outcome_unknown', True)]`.
- Refusals recorded first: `test_migrations` (`ALLOWED_WEAKENINGS` now `["CREATE OR REPLACE FUNCTION", "DROP CONSTRAINT"]`, plus a KNOWN_WIDENINGS row) and the lexicon guard (`Lists differ: [] != ['reason:outcome_unknown']`).

**5. Vacuous runs refused — `6f36b199c`.**
- The hole, before: `0 rows`, `Ran 5 tests in 21.417s` / `OK` with zero trials.
- After: the module refuses at import (`ValueError: SPINE_AC10_TRIALS=0: the harness walks at least one trial per point per channel`), and each kill point asserts it walked at least one trial per channel. One trial still runs: `Ran 5 tests in 24.910s` / `OK`.

**6. Prose made false by 0129 — `e67c26d64`.**
- Dated corrections in journey 4 (lines 62–63), `restore_reach.py` (the "terminal by schema" clause) and `test_send_worker`'s docstring. The harness docstring's `send.py` line numbers are replaced by the names of the calls.
- Journey 4 re-bound under ruling 123. The guard refused first at 2026-10-12T00:46:06Z: `Refused: source differs from reviewed contract: …test_journey_4_maintainer_recovers.py`. Digest `0856af7b…6618` → `32dd9a5c…25fe`, then `PASS`.

**7. Journey 3's step ⑤ — `de6b94150`.**
- ⑤ now pins Tam's sms `attempt_count == 1`. Sabotages, each run once:
  - Window removed: red at step ④, line 366 (`3 != 2`). Tam is resent, lost again and exhausted in one beat, so a task opens before ⑤ is reached.
  - Window removed with the exhausted rule also off: red at ⑤'s seal count, line 405 (`1 != 0 : Tam was resent inside the window`).
  - Seal removed alone: green. Inside the window nothing is resent, so there is nothing to catch.
  - Window and seal both removed: red at ④ (`3 != 2`); with the exhausted rule off, red at the new pin, line 416 (`2 != 1 : Tam was sent again inside the window`).
- Re-bound under ruling 123. Refused first at 2026-10-12T00:51:23Z; digest `7c60ec26…40b5` → `b1687606…4adb`, then `PASS`.

**8. Live probes in the apply harness — `3dc0aec96`.** All run as `spine_app`, each lawful move proven before its refusal:
- each reconcile edge is lawful on its own channel;
- the swapped pair and the `→ carrier_delivered` control are refused `named="no such edge"`;
- a resend is refused under an `approved` notice `named="may still be served"`;
- under a live notice the first resend is lawful and stages exactly one seal, and the second is refused `named="already resent on ambiguity once"`;
- the reason list admits `outcome_unknown`.

One run with `CONTAINER='spine-scratch-pg-5021'`: exit 0, 67 s, `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`. The allowlist comment now cites these probes; `test_migrations` gave `Ran 10 tests in 0.434s` / `OK`.

**9. Words made true — `98e8d5970`.**
- `_dispatch`'s docstring now says the `reconcile` key appears whenever any of its counts is non-zero, and says when `resumed` and `swept` appear.
- Every table row records which worker died (in the final run, point 5: 199 killed in `run_send`, 1 in `release`).
- The per-beat lookup (no cap, no timeout) is named as a ceiling.
- The ended-notice witness's docstring is corrected.

**10. Entry 32 extended — `8384c370b`, revert line corrected in `e4717859e`.**
- The count is defined: round 1 touched six files, five of them checkers. Round 2 touched ten existing files that a checker is or reads, seven of them checkers.
- What the schema holds versus what only the code holds.
- Every changed assertion, before and after, with each refusal recorded first; both ruling-123 re-bindings.
- A `Digest:` line, the doors owed, and both doors' verdicts quoted by your saved paths.
- The revert line, newest first, includes the harness commit.

## Module runs at the tip
One per shell call, `SPINE_TEST_WORKER=5021`. All but the last ran at `c090188ef`; `e4717859e` changes only register prose, which no checker reads.

| Module | Result | Wall |
|---|---|---|
| `test_ac10_crash_replay` | `Ran 14 tests in 235.488s` / `OK` | 236 s |
| `test_send_worker` | `Ran 20 tests in 22.881s` / `OK` | 23 s |
| `test_cascade_wire` | `Ran 11 tests in 25.093s` / `OK` | 25 s |
| `test_workorder` | `Ran 76 tests in 26.974s` / `OK` | 28 s |
| `test_migrations` | `Ran 10 tests in 0.479s` / `OK` | 1 s |
| `test_schema_immutability` | `Ran 5 tests in 23.364s` / `OK` | 23 s |
| `test_tenancy_guard` | `Ran 11 tests in 26.991s` / `OK` | 28 s |
| `test_suite_integrity` | `Ran 6 tests in 42.561s` / `OK` | 43 s |
| `test_delivery_receipt_matrix` | `Ran 16 tests in 59.617s` / `OK` | 60 s |
| `test_journey_3_recipient_guided` | `Ran 1 test in 37.605s` / `OK` | 38 s |
| `test_journey_4_maintainer_recovers` | `Ran 1 test in 31.868s` / `OK` | 32 s |
| `test_stranger` | `Ran 34 tests in 5.349s` / `OK` | 6 s |
| `test_restore_reach` | `Ran 16 tests in 18.627s` / `OK` | 19 s |
| `test_fictional_register` | `Ran 13 tests in 12.532s` / `OK` | 13 s |
| `test_console_lexicon` (outside your list; item 4's word forces it) | `Ran 17 tests in 0.437s` / `OK` | 1 s |

- Floor table: `SEED 20261011, 100 trials per point per channel, 1000 rows`, 0 rows FAILED. 400 driven once / 301 resent once / 151 reconciled from the provider's list / 148 resent with the duplicate visible and linked.
- `archmap --check`: byte-equal to regeneration, exit 0.
- Stranger `check_source()`: `PASS`.
- Person-data guard (`check_person_data` over `a2eed0dfb..e4717859e`): `• person-data: ✓ clean over 2036 added line(s) in 19 file(s)`.
- Close: 0 containers named 5021; `status --porcelain --ignored` prints 0 lines.

## Files (`a2eed0dfb..e4717859e` numstat; sha256/16 at the tip)
| File | +/− | sha256/16 |
|---|---|---|
| `ARCHITECTURE_MAP.md` | 7/4 | 9d93aaafa902546f |
| `db/apply_harness.py` | 82/0 | fb80681ecb82a541 |
| `db/migrations/0129_an_ambiguous_send_reconciles_or_resends.sql` | 277/0 | 6304f2d35b3e8c7f |
| `design/console/DESIGN.md` | 2/2 | 2a59ad097c3163ba |
| `exchange/CHECKER_CHANGES.md` | 38/0 | c15eaa1646f57420 |
| `exchange/PROVISIONAL_SETTINGS.md` | 9/0 | b39f65cfeda3777d |
| `packages/spine/notify/restore_reach.py` | 36/7 | 6e59c2be6acdad7d |
| `packages/spine/notify/send.py` | 226/12 | c137343d52cbdcca |
| `packages/spine/tests/delivery_receipt_model.py` | 19/2 | 5669370cc6517b05 |
| `packages/spine/tests/test_ac10_crash_replay.py` | 1071/0 | 24691d8461b4a5d6 |
| `packages/spine/tests/test_delivery_receipt_matrix.py` | 7/1 | 181ad03e6666d295 |
| `packages/spine/tests/test_journey_3_recipient_guided.py` | 55/9 | b16876069b4119d7 |
| `packages/spine/tests/test_journey_4_maintainer_recovers.py` | 10/0 | 32dd9a5c376c0f24 |
| `packages/spine/tests/test_migrations.py` | 67/1 | 36718e01423b3fb7 |
| `packages/spine/tests/test_send_worker.py` | 3/1 | a14d23078ec54158 |
| `packages/spine/tests/test_workorder.py` | 19/0 | c14af304daf9de1f |
| `packages/spine/worker.py` | 97/2 | 095bd17a47bd7e4a |
| `tools/stranger_sources.json` | 2/2 | 799bc98c9ed5cc5d |
| `web/src/console/lexicon.ts` | 9/0 | 205828ab70dbcce5 |

## What I did not do, deviations, and slips
- **Doors and seating are owed.** An ordinary door and a bypass door (rulings 64(b) and 123) on this tip, including both journey re-bindings. The `outcome_unknown` sentence is yours to seat. PS-104 and PS-105 go in your weekly batch.
- **Not run:** the web (vitest) suite, after the `lexicon.ts` change; `test_governed_handoff_races` (not on this round's list).
- **Provisional numbers:** PS-104/PS-105 follow main's PS-103, and 0129 is still provisional. Both need renumbering at landing; 5074's A11 lists everything that moves with 0129.
- **Ceilings to know about:** `SEND_UNKNOWN_SECONDS` must exceed the slowest send call, and PS-9 lists a planned 300 s adapter timeout. The time between beats is not measured.
- **Runs that may have overlapped:** `test_send_worker` and `test_cascade_wire` were issued in one message, so they may have shared the container. Both passed and were then rerun alone; the alone runs are the ones quoted.
- **Bytecode and a container left behind:** running the apply harness under `python3 -I` ignored `PYTHONDONTWRITEBYTECODE` and wrote `db/__pycache__`. A test run at 06:46:51 wrote 69 `.pyc` files under `packages/`, and one test class left `spine-intake-test-pg-5021` running. All of it was mine; I removed it.
- **One refused command:** the `.pyc` deletion first used variable paths (`rmdir "$W/$d"`), and the harness's safety check refused it as a removal that could resolve to `/`. I re-ran it with literal absolute paths, the form the check itself names as safe.

## Revert, newest first
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac10-crash-5021 revert --no-edit e4717859e c090188ef 8384c370b 98e8d5970 3dc0aec96 de6b94150 e67c26d64 6f36b199c ab3114b21 0ab86deae 60f34bc55 f7b23a085 09c46cbf5 0165f9073 7be70b5b1 1e2ff22ea`

Branch sha (not pushed; local only):

e4717859eeee00cab91056e54fe09b6b28525ae9
