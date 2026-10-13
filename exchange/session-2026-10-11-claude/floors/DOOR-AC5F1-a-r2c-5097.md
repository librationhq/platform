*Saved verbatim by the orchestrating hand from door 5097's round-2c SubagentHandback message (DOOR-AC5F1-a round 2c: the ordinary door over the AC-5 cure's round 2c, `f3f78b137..c51cfacca` on `claude/ac5-floor1-5094`; cut by the fifth strike after its module runs and finished after the resume; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:32 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5097, round 2c: the ordinary door's read of AC5-FLOOR-1, `f3f78b137..c51cfacca` on `claude/ac5-floor1-5094`

**SAFE.** No blocking finding; seven advisories, all about wording and witness coverage. I built none of this and changed nothing: no edit, commit, push or fetch in W or H, no `gh`, no agent spawned. My round-2 SAFE on `f3f78b137` stands.

The one red I hit is a load-dependent timing failure, not a product defect: FM-10 failed once at load average 41–46, then passed alone, then passed in a whole-module re-run at load 12–15 (A2).

## State, the session cut, and disclosures
**Clock.** All times are this host's `date`, in IST.

**W at every reading.** HEAD was `c51cfacca8ff74b4b24633e26e013cf2015ee7cf` with porcelain `0` each time. I read it with `git -C W rev-parse HEAD` and `git --no-optional-locks -C W status --porcelain | wc -l`:
- 02:58:23 on 2026-10-13, at the start;
- 07:20:06, at the resume;
- 07:28:25, at the close.

**The delta.** `git log --oneline f3f78b137..c51cfacca` lists 8 commits, `c71113aef` to `c51cfacca`. `git diff --numstat`:
- `worker.py` +55 −11;
- `test_ac5_floor1.py` +196 −29;
- `CHECKER_CHANGES.md` +31 −0;
- `PROVISIONAL_SETTINGS.md` +4 −0.

**The session cut.**
- The limit cut me at about 03:2x IST on 2026-10-13. My last log before it is stamped 03:22.
- **Done before the cut:**
  - mandate items 1–5, read in full: the diffs, the maker's report, door 5098's round-2 report, the test module, and the git greps below;
  - the reds re-shown (03:05–03:06);
  - `test_ac5_floor1` run 1 (03:13) and the FM-10 re-run (03:16);
  - `test_pipeline` (03:19) and `test_worker_seams` (03:22).
- **At the resume** I deleted the export and made a fresh one of the same commit.
  - `test -e` on `sheets`, `exchange/founder-lane` and `exchange/sealed-lane` returned exit 1 for each.
  - A `find` for `*DOSSIER*`, `.env` and `crucible/ANSWERS*` returned 0.
- **After the resume:** `test_living_loop`, journeys 1 and 4, `test_suite_integrity`, `test_fictional_register`, `test_tenancy_guard`, archmap, the person-data guard, and a diagnostic second run of `test_ac5_floor1`.
- An earlier cut, in round 2 (2026-10-12, about 14:14), was disclosed in that report.

**At the close.**
- No container: `docker ps -a … | grep -c 5097` gave `0`.
- The export is deleted (`test -e` exit 1).
- My writes are only under `<scratchpad>/5097/r2c/`: `logs/`, `floor1_diff.txt` and `sab10.py`.
- No walled path was opened, no `cd` sat in a chain, and every read of W used `--no-optional-locks`.

**A correction to my own round 2.** My round-2 Mandate 1 said journey 4's restart card "was reported before two process boots and a SIGKILLed worker, so it is old." That was an inference. I listed the age under "Could not verify" there, but I should not have stated the inference as fact. Door 5098 measured the card at 1.727 s, receipt-armed. Its measurement stands and my sentence was wrong.

## Mandate 1: the arming rule by base (`c71113aef`)
**The rule.** `_pending_cards(with_age=True)` now also returns `c.base` (`worker.py:500`, `:536`; the tuple at `:540-541`). `_understand` arms by base (`:739-740`):
- a card on `understanding` gets `None`, meaning pass-start arming;
- every other card gets `picked_at - age + card_landing_seconds`.

**Is "a card on `understanding` at fetch = a crash strand" true in every state the loop can meet?** The arming is right or moot in every state I could find. The label is narrower than the states (A6).
- **A crash strand** (a dead process mid-pass, its lease gone): right. It gets the window the dead pass had.
- **A live worker's pass that raised, and whose best-effort `_land_for_a_human` also failed.** The card is left on `understanding` without any crash; `_pending_cards`' own docstring names this class. Pass start is right here too: it is a re-run in substance.
- **The continue route's gap between seal and advance** (`understand.pipeline_completed` staged, card still on `understanding`). `_recover_sealed_strand` runs first, before any arming (`worker.py:721-728` region), and advances the card narrowly. Moot.
- **Another live process mid-pass on the card.** That could be a second worker, or `understand/replay.py` or `evals/tranche/run_tranche.py` pointed at the same campus.
  - `run_pipeline` takes the lease before `enter_understanding` and holds it for the whole pass.
  - So this worker's attempt is refused at `_card_lease` (`ValueError … already running`) before `_run_pass`, and the arming never applies. Moot.
  - Cost: the attempt is retried every pickup, about every 2 s, with a logged failure line each time. This is the multi-worker residue the docstring names.
- **A dead worker whose session PostgreSQL has not yet ended.** Its lease is still held, so the attempt is refused as above until the session goes. Journey 4 waits for exactly this.
- **This worker's own pass in flight: impossible.** Before landing, the picker is blocked on it. After landing, the card is on `triage_review`.
- **A card moved to `understanding` by any path other than `enter_understanding`: none.**
  - `git grep` at `c51cfacca`, with the wall exclusions and with tests and `exchange/` filtered out, finds only `enter_understanding`'s compare-and-swap (`pipeline.py:1993`).
  - `u_pipeline_start` is internal: `TRANSITIONS.generated.md:13` reads "internal — seals ride the surrounding acts". No product `commit_action` caller names it, and no migration writes `base = 'understanding'`.
  - The test fixtures `_strand` and `_stranded` use a direct `UPDATE` that mirrors that compare-and-swap.

**The A5 band disclosure: the arithmetic is right in all three places** (the docstring at `worker.py:676-690`, the register line, the PS line).
- With "setup" meaning the time from the fetch to the round-1 wait, a `received` card aged anywhere from 4.5 s less setup up to 4.5 s meets its deadline already past at the wait, and lands at once.
- The time earlier cards of the same fetch held the picker is disclosed separately, as the burst limit.
- Under the base rule every `received` card aged 4.5 s or more lands at once by design. So the "band" is simply the young edge of one at-once region, from 4.5 s less setup upward.
- The strand half of the disclosure understates what is given up (A1).

## Mandate 2: the stop check between cards and the bound (`8c340fa9f`, `f491c58ee`)
**The check.** `if _stop_requested(): break` sits at the top of the card loop (`worker.py:719`). The card in flight completes its hold, then the loop breaks; the cards not yet reached stay where they are.

**The dated corrections are right.** They appear in the `TAIL_DRAIN_SECONDS` comment (`:382-386`) and in the PS line correcting both amendments:
- the arithmetic is for one card in flight;
- the 1 s slice and a hold do not stack;
- a strand holds setup + 4.5 s;
- the multi-card case is now bounded by the per-card check.

**FM-10b reproduced.** I removed the check (SB-10) and FM-10b went red: `AssertionError: 15.731032666983083 not less than or equal to 9.5 : a stop taken during a hold took 15.73 s against 9.5 s: the organ went on holding the rest of its fetch` / `Ran 1 test in 75.331s` / `FAILED (failures=1)`. I restored the file; `cmp` gave exit 0 and `diff --numstat | wc -l` gave `0`.

**Is 9.5 s the right bound?**
- For a stop taken during a strand's hold, no slice applies, because the thread is not sleeping. The true remaining time is setup + 4.5 s of hold + up to 4 s of drain.
- So the `1.0` in `1.0 + 4.5 + TAIL_DRAIN_SECONDS` is acting as a 1 s allowance for setup, not as the slice.
- 9.5 s is right while the strand's setup stays at or under 1 s. The investigator measured setup up to 1.088 s.
- For a `received` card the hold is at most 4.5 s, so 8.5 s; 9.5 s is safe there.

**What `assertLessEqual(bound, 10.0)` pins.** It pins the sum of the constants. That stops `TAIL_DRAIN_SECONDS` being raised past 4.5 s. Together with `took <= bound` it gives a stop time of 10 s or less only for the two cases the tests drive. It does not pin the grace for the cases not driven (A3).

## Mandate 3: the spend-gate words (`42e6d9589`)
**True to the code.** The gate is checked once per pass over sealed rows (`pipeline.py:1668`; `spend.py:193-205`). A pass it admits runs all its rounds unchecked, so there is no fixed per-tail bound in rounds.

**A bound does exist, in time.** This is reasoning; I did not measure it.
- Each round's calls are sealed at the round's end, which comes at most one hard timeout (30 s, `BUDGETS["hard_timeout_seconds"]`) plus seal time after the round began.
- So the sealed total lags the true total by at most the in-flight rounds' spend, and by at most about 30 s.
- The passes wrongly admitted are those started inside that lag after the true total crossed the ceiling. Each spends at most one pass: 8 steps at up to `MAX_TOKENS_PER_STEP` (2048) output tokens each, plus input.
- So the overshoot is at most (the passes admitted in one hard-timeout window + the one a serial gate also allows) × one pass's maximum spend. The arrival rate bounds it, through the damper's admission ceiling, not the number of tails.

## Mandate 4: the strand witnesses FM-8a and FM-8b, and FM-8c
**My runs against `f3f78b137`'s `worker.py`:**
- FM-8c failed: `AssertionError: 5.955903 not less than or equal to 4.8 : the young card landed 5.956 s after its receipt (the old one 10.940 s after its own): it waited behind the old card's hold and missed the floor`.
- FM-8a and FM-8b passed.
- `Ran 3 tests in 149.898s` / `FAILED (failures=1)`.
- I restored the file: `cmp` exit 0, diff 0.

**FM-8a and FM-8b measure the pass-start window for a strand aged 5.0 s.**
- FM-8a's lower bound counts from `clock_timestamp()` taken before `run_forever` (`started`). Since pass start ≥ `started`, held ≥ 4.5 + setup under pass-start arming.
- Under receipt arming the maker's SB-8s measured 0.065 s. The assertion can only false-red, never false-green.
- But both tests also pass under round 2's rule by age, as my run shows and as the maker reported. So on their own they do not pin the rule by base. It is pinned only jointly with FM-8c and SB-8s.
- A young strand is pinned by no witness (A4). Journey 4's own case is one, at 1.727 s. Journey 4 passes either way with its instant stub.

**FM-8c.**
- **The upper bound.** 4.8 is `card_landing_seconds + EPS_S`, the clock's own slack, the same as FM-2's. `card_landed`'s `created_at` is the landing transaction's start: the deadline (at or before receipt + 4.5 s, by the gap at the fetch) plus wake-up and BEGIN. So 4.8 is the right bound for "lands at its own receipt + 4.5 s". The lower bound 4.2 pins "not early". It is the clock's bound, not the 5.0 s floor; actionable is the commit, a hair later.
- **What it proves about B.** `old_at < 4.2`, measured from the worker's start, proves B did not get a pass-start window. It does not prove B landed "at once" (A5).

## Mandate 5: the register (`aba874224`, `c51cfacca`)
- **The reversal** is attributed to the hand ("The reversal (the hand's, on the doors' evidence)"). It gives two grounds, each by its saved path: `exchange/session-2026-10-11-claude/floors/DOOR-AC5F1-a-r2-5097.md` (my A1, worded faithfully) and `…/DOOR-AC5F1-b-r2-5098.md` (door 5098's A1).
- **The round-2 claim about journey 4 is withdrawn,** both in the journey-4 line and in entry 32.
- **Journey 4 under the new rule.** Its restart card is on `understanding`; the journey itself asserts this after the kill. So it is armed at pass start, and its routed outcome follows from the 4.5 s window whatever its age. Journey 4 is green on the tip.
- **Every red is listed:** FM-8c, SB-8s for FM-8a and FM-8b, FM-10b before the check and under SB-10, SB-7b, `TAIL_DRAIN_SECONDS = 8`, and SB-12.
  - I re-showed FM-8c (5.956 s against the maker's 5.612 s) and SB-10 (15.73 s against 15.12 s).
  - The other reds are the maker's; I did not re-run them.
- **Before → after** is given for FM-8a, FM-8b, FM-8c, FM-10b, FM-7, the two `bound <= 10.0` lines and FM-12, with the module going from 12 to 14 tests. My run counted 14.
- **The revert line has eight commits:** `c51cfacca 6b7795c87 42e6d9589 f491c58ee aa947e48f aba874224 8c340fa9f c71113aef`.
- **The register's verdict quotes match the saved reports.** Mine: "**Verdict: SAFE.**".
- **Append-only.** `git diff --numstat` gives `31 0 exchange/CHECKER_CHANGES.md` and `4 0 exchange/PROVISIONAL_SETTINGS.md`.

## Mandate 6: modules, archmap, the person-data guard
One module per call, `SPINE_TEST_WORKER=5097`, all on exports of `c51cfacca`. Load averages are from `uptime`, read at the times shown.

| module | result, verbatim | when |
|---|---|---|
| test_ac5_floor1, run 1 | `Ran 14 tests in 347.298s` `FAILED (failures=1)`: FM-10, `AssertionError: 0 != 1 : the stop during the pickup wait returned before the landed card's pass sealed: no drain on this path`, beside the worker's own line `understanding: stopping with 1 pass(es) still in flight past their landing — card(s) 1667d741-…` | pre-cut; load 46.15 41.07 31.25 at 03:13 |
| FM-10 re-run alone | `Ran 1 test in 115.579s` `OK` | pre-cut; load 45.31 before, 42.64 after |
| test_pipeline | `Ran 82 tests in 160.481s` `OK` | pre-cut |
| test_worker_seams | `Ran 19 tests in 171.609s` `OK` | pre-cut |
| test_living_loop | `Ran 20 tests in 51.437s` `OK` | resumed; load 8.33 |
| test_journey_1_member_reports | `Ran 1 test in 29.630s` `OK` | resumed |
| test_journey_4_maintainer_recovers | `Ran 1 test in 35.950s` `OK` | resumed |
| test_suite_integrity | `Ran 6 tests in 42.108s` `OK` | resumed |
| test_fictional_register (indexed copy) | `Ran 13 tests in 13.401s` `OK` | resumed |
| test_tenancy_guard | `Ran 11 tests in 22.270s` `OK` | resumed |
| test_ac5_floor1, run 2 (diagnostic) | `Ran 14 tests in 152.526s` `OK`, no "in flight" line | resumed; load 11.79 before, 15.05 after |

- **Totals.** 9 modules. In their green runs, 167 tests, using unittest's own count: 14 + 82 + 19 + 20 + 1 + 1 + 6 + 13 + 11.
- **Disclosed:** `test_ac5_floor1` ran twice, and FM-10 once more alone.
- **archmap.** `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **The person-data guard.** `bin/pii_scan.py` ran one `git diff --no-renames --text f3f78b137 c51cfacca -- <path>` per path. Added lines: `CHECKER_CHANGES.md` 31, `PROVISIONAL_SETTINGS.md` 4, `test_ac5_floor1.py` 196, `worker.py` 55. Kinds `none` for each; `paths=4 added_total=286`, as claimed.

## BLOCKING
**None.**

## Advisory
- **A1. A strand still holds its fetch, and the disclosure understates what a young strand gives up.**
  - Under a slow or hanging mind, a card on `understanding` holds the picker for setup + 4.5 s. Younger `received` cards in the same fetch come after it (oldest first) and wait.
  - This is my round-2 A1 mechanism, now confined to strands: about one per dead pass, after a restart.
  - A young strand loses more than "an instant landing that might still have met the floor", which is what the docstring, the register and the PS line say. Journey 4's own card is the example, at 1.727 s. Receipt-armed, it would land at receipt + 4.5 s, inside the floor. Now, under a hanging mind, it lands at pass start + 4.5 s, about age + setup + 4.5 s after receipt, past 5.0 s.
  - Small. It should be named.
- **A2. FM-10 is a timing witness that can false-red on a loaded host.**
  - At load 41–46 its first leg failed once. The 4 s drain expired before the hanging mind's tail, nominally about 1.4 s, had sealed; the worker named the strand.
  - It passed alone at load 42–45, and the whole module passed at load 12–15.
  - FM-5's first leg rests on the same margin (not observed failing).
  - Not a product defect: the card is with a human, and the strand is named as `_drain_tails` documents. But a gate run beside other agents can go red on it.
- **A3. The 9.5 s bound holds a 1 s setup allowance where the slice used to be, and `bound <= 10.0` pins the constants, not the stop time.**
  - A strand whose setup exceeds 1 s stops in setup + 4.5 + 4 s, more than 9.5 s. The investigator measured setup up to 1.088 s.
  - A stop that arrives during a long organ of a full beat waits for that organ to finish (unchanged from before).
  - A2 shows the drain itself can time out under load.
  - The assertion guards drift in the configuration. It does not pin `docker stop`'s grace for the cases nobody drives.
- **A4. FM-8a and FM-8b do not pin the rule by base on their own.**
  - Both pass under round 2's rule by age (my run on `f3f78b137`).
  - The rule is pinned only jointly with FM-8c and SB-8s.
  - No witness drives a young strand, the case where base and age differ. Journey 4's card is one, and it passes either way with its instant stub.
- **A5. FM-8c proves B did not get a pass-start window, not that B landed "at once".**
  - `old_at < 4.2` from the worker's start would also pass if B's hold were up to about 3.5 s less setups. C's 4.8 s bound limits B's hold only indirectly.
  - That is enough for the property FM-8c protects, C not held behind B. The name and message say more than the test checks.
- **A6. "A crash strand" names fewer states than the rule meets.**
  - The rule also arms a live worker's pass whose best-effort landing failed, where it is right.
  - It also arms another live process's pass, where the lease refuses before any arming, so it is moot.
  - Words only.
- **A7. The spend-gate correction is true, and a bound in time exists.**
  - The lag is at most one hard timeout (30 s), so the overshoot is at most (the passes admitted in that window + 1) × one pass's maximum spend (Mandate 3; reasoned, not measured).
  - Naming it would replace "bounded by no fixed number of rounds per tail" with a figure a reader can check.

## Could not verify
- **The maker's other reds:** SB-8s, the pre-check FM-10b, SB-7b, `TAIL_DRAIN_SECONDS = 8`, SB-12. Not re-run; I re-showed FM-8c and SB-10.
- **The actual setup time of a strand on this host.** Not measured. A3's figure is the investigator's.
- **How often A2 recurs.** One failure in two whole runs plus one isolated run; no rate is established.
- **The A1 and A7 scenarios.** Reasoning only, not driven.
- **CI.** Every run used this host's `python3`; CI pins 3.12, so a local green is not a CI green.
- **The register's lawfulness under rulings 64(b), 89 and 235, and ruling 123.** Door 5098's vantage; not read by me.
- **The AC-5 floor itself.** It remains the campaign re-run, a later round.

SAFE
