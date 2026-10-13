*Saved verbatim by the orchestrating hand from door 5097's round-2d SubagentHandback message (DOOR-AC5F1-a round 2d over the AC-5 cure's round 2d, c51cfacca..742552a29); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 12:45 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5097, round 2d: the ordinary door's read of AC5-FLOOR-1, `c51cfacca..742552a29` on `claude/ac5-floor1-5094`

**SAFE.** No blocking finding; one advisory, and it corrects my own round-2c A7. That is the one false sentence in this round: the spend-overshoot bound in `_off_the_beat`'s `ponytail:` is mine, copied faithfully, and it undercounts (A1). Everything else I checked is true of the code. I built none of this and stayed report-only: no edit, commit, push or fetch in W or H, no `gh`, no agent spawned. My round-2c SAFE stands.

## State and disclosures
- **Clock.** All times are this host's `date`, in IST.
- **W at start:** 12:28:56, HEAD `742552a29eae34d5e60d65b25797c26af225485c`, porcelain `0`.
- **W at close:** 12:42:54, same HEAD, porcelain `0`. Both read with `git --no-optional-locks`.
- **Load** (`uptime`): 5.43 at the start, 6.05 before `test_ac5_floor1`, 10.74 after it, 12.15 at the close. No run was red, so nothing needed a re-run alone.
- **The delta.** `git log --oneline c51cfacca..742552a29` gives 5 commits: `d70dab3a1`, `438abf078`, `09d76d257`, `ffd86fe77`, `742552a29`.
  - numstat: `worker.py` 29/0, `test_ac5_floor1.py` 93/26, `CHECKER_CHANGES.md` 19/0, `PROVISIONAL_SETTINGS.md` 2/0.
- **`worker.py` changed in docstrings only, confirmed by AST.** `r2d/astcmp.py` strips the docstrings from both revisions and compares the `ast.dump` output: `AST equal without docstrings: True`.
- **The export.** `git archive 742552a29 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` (pipestatus `0 0`), indexed (1756 files).
  - `test -e` on the three walled paths gave exit 1 each.
  - A `find` for `*DOSSIER*`, `.env` and `crucible/ANSWERS*` gave 0.
  - Deleted at close (`test -e` exit 1).
- **Containers.** None left: `grep -c 5097` gave `0`.
- **What I wrote** is only under `<scratchpad>/5097/r2d/` (`logs/`, `astcmp.py`).
- **Walls.** No walled path was opened, and no `cd` sat in a chain.

## Mandate 1: my round-2c A1, A5, A6 and A7, as written in `ffd86fe77`
Each sentence below is quoted from `_understand`'s docstring, `_off_the_beat`'s `ponytail:`, the PS-106 line or the register, then judged against the code.

1. *"Under a hanging mind a strand lands at pass start + 4.5 s, about its age + setup + 4.5 s after receipt"* — **TRUE.**
   - The pass-start arming (`pipeline.py:1700-1701`) comes after the setup: `enter_understanding`, the release reads and the spend gate.
   - `_wait_alive` returns `card_deadline` at that instant.
2. *"— past 5.0 s for any strand, young ones included"* — **TRUE in every reachable case.**
   - Strictly, it holds whenever age + setup > 0.5 s.
   - A strand is at least a process restart old (journey 4's card was 1.72 s), or a pickup old (about 2 s, the failed-landing case).
3. *"journey 4's own restart card, 1.72 s old at the fetch, is the example (armed at its receipt it would have landed at receipt + 4.5 s)"* — **TRUE.**
   - Door 5098 measured 1.727 s in round 2 and 1.722 s in round 2c; the test's own comment carries both. "1.72" is a fair figure.
4. *"And a strand holds the picker for its setup + 4.5 s, so younger `received` cards fetched after it wait: door 5097's round-2 A1 mechanism, now confined to strands, about one per dead pass after a restart."* — **TRUE.**
   - This is under a slow or hanging mind; the sentence follows directly on the hanging-mind sentence.
   - The fetch is oldest first (`ORDER BY c.created_at, c.card_id`).
   - "One per dead pass" follows from the single picker.
5. *"It is also a live worker's pass that raised and whose best-effort `_land_for_a_human` failed — a re-run in substance, where pass start is right"* — **TRUE.**
6. *"and a pass another live process holds (a second worker, `understand/replay.py`, `evals/tranche/run_tranche.py`, or a dead worker whose session the database has not yet ended), which the lease refuses before any arming — moot for the clock, but retried and logged as a failure at every fetch, about every 2 s under PS-106"* — **TRUE.**
   - `replay.py:154` and `run_tranche.py:504` both reach `run_pipeline`, which takes the lease.
   - A failed pickup now logs (FM-12's two-sided check).
   - One word is loose: a dead worker's unended session is not a "live process". The effect is the same, since the lease is held until the session ends.
7. *"The continue route's seal/advance gap is taken by `_recover_sealed_strand` first and never armed."* — **TRUE.**
8. *"each round's calls seal at the round's end, at most one hard timeout (30 s) plus seal time after it began, so the sealed total lags the true total by at most that window"* — **TRUE.** The re-await is capped at `round_started + hard_timeout_seconds` (`_await_round`).
9. *"The overshoot is then at most (the passes admitted in one such window + the one a serial gate also allows) x one pass's maximum spend (eight steps …) — bounded by the arrival rate …, not by the number of tails."* — **FALSE as a bound. These are my round-2c words, copied faithfully, and my reasoning was incomplete (A1).**
   - Under C1b, more than one pass can be in flight when the true total crosses the ceiling. Each tail still running was admitted lawfully before the crossing and runs all its remaining rounds. A serial gate allows only one such pass.
   - "Eight steps" over-counts slightly but safely: U5 is never dispatched, so a pass makes seven calls.
   - "Bounded by the arrival rate" stays true once the window is corrected.
10. **Register line (2):** *"FM-8c's name and message … said more than it checked; since `438abf078` it checks it: the old card lands at most 0.3 s after its own first round goes on the wire"* — **TRUE.** The check is `at_once = old_at[0] - (calls[0] - begun)` ≤ `EPS_S` (Mandate 2).
11. **The PS-106 line and register line (3)** repeat sentences 2–6 — **TRUE**, as above.

## Mandate 2: bounds measured from the first mind call (`438abf078`, `_hang_timed`)
**Is "the first round on the wire" a sound proxy for pass start under a slow mind? Yes.**
- `_hang_timed` records `time.monotonic()` when the call is entered, before any sleep or hang. So the instant does not depend on how slow the mind is.
- That instant is the arming plus round 1's prompt build, `admit` and the thread start: a small gap after the arming, whatever the mind's speed.
- Because it comes after the arming, `held - on_wire` is at most the true hold. The bound can only false-red, never false-green; a slow prompt builder widens the gap only toward red.
- `started` (the database's `clock_timestamp()`) and `begun` (`time.monotonic()`) are taken back to back on the test side. So mixing the database clock with the host's monotonic clock costs one query round trip.
- In `Floor1Campus` the strand is the only pending card in each leg; `prepare_living_campus` seeds no cards. So `calls[0]` is the strand's own U1.

**Does FM-8c's old-card bound prove "at once"? Yes, to within the shared 0.3 s slack.**
- The docstring's own meaning of "at once" is landing as soon as the first round is on the wire (`run_pipeline`: "An instant already past lands the card as soon as the first round is on the wire").
- FM-8c measures the old card's landing from its own first call (`calls[0]`), and the old card is fetched first. A grace of 0.3 s or more is caught; the maker's SB-8g (2 s more) went red at 1.980.

## Mandate 3: the young-strand leg (`d70dab3a1`), read whole
**It seats the same state journey 4's restart leaves.**
- `_strand(text, age=YOUNG_STRAND_S)` reports through the member API and waits 1.7 s.
- It then runs `UPDATE spine.cards SET base = 'understanding' WHERE … AND base = 'received'`. That is `enter_understanding`'s exact compare-and-swap (`pipeline.py:1993-1995`). `enter_understanding` writes nothing else: no event, only reads when the row count is 0.
- No lease is taken.
- Journey 4's SIGKILLed worker leaves the same row: base `understanding`, nothing staged under `understand.` (the journey asserts this), and the advisory lock gone (the journey waits for that).

**1.7 s is the right seat.**
- Journey 4's card measured 1.727 s and 1.722 s at the fetch. The leg's age at the fetch is 1.7 s plus the short time to `run_forever`'s fetch.
- It separates the two rules by about 1.5 s on each side of the 4.2 s bound:
  - receipt arming lands about 4.5 − 1.7 ≈ 2.7 s after the worker starts (the maker's SB-8y: `2.72146`);
  - pass-start arming lands at about 4.5 s plus setup (the maker's probe: `4.637263`).
- A seat near 0 s would not separate them, because both rules land at about 4.5 s.

**Not re-run by me:** the maker's SB-8y, SB-8g, SB-8f and SB-7c.

## Mandate 4: the register's round-2d note (`742552a29`)
- **Both verdicts are quoted with their saved paths, and both quotes exist in the saved files.**
  - Mine: `"**SAFE.**"`, `DOOR-AC5F1-a-r2c-5097.md:5`.
  - Door 5098's: `"**Verdict: REFUSED, on one finding.**"` (`DOOR-AC5F1-b-r2c-5098.md:5`) and `"RULING 123: not engaged (measured)"` (`:123`).
- **Every red is listed:** SB-8y, SB-8g, SB-8f (its start-based bound passed at `4.550867` and its new bound went red at `3.360`), and SB-7c.
- **Before → after** is given for FM-8a (two legs, plus the bound from the first call), FM-8c (the at-once check), FM-7 (the organ spies), `_strand(age=)` and `_hang_timed`. The module stays at 14 tests; my run counted 14.
- **"No behaviour changed"** agrees with the AST check.
- **The revert line has five commits:** `742552a29 ffd86fe77 09d76d257 438abf078 d70dab3a1`.
- **Append-only.** `git diff --numstat` gives `19 0` for the register and `2 0` for the PS file.

## Mandate 5: modules, archmap, the person-data guard
One module per call, `SPINE_TEST_WORKER=5097`, all on the export of `742552a29`.

| module | result, verbatim |
|---|---|
| test_ac5_floor1 | `Ran 14 tests in 158.075s` `OK` (no "in flight" line) |
| test_pipeline | `Ran 82 tests in 75.525s` `OK` |
| test_worker_seams | `Ran 19 tests in 115.989s` `OK` |
| test_living_loop | `Ran 20 tests in 47.902s` `OK` |
| test_journey_1_member_reports | `Ran 1 test in 24.153s` `OK` |
| test_journey_4_maintainer_recovers | `Ran 1 test in 30.934s` `OK` |
| test_suite_integrity | `Ran 6 tests in 44.620s` `OK` |
| test_fictional_register (indexed copy) | `Ran 13 tests in 12.889s` `OK` |
| test_tenancy_guard | `Ran 11 tests in 20.603s` `OK` |

- **Totals.** 9 modules and 167 tests, using unittest's own count: 14 + 82 + 19 + 20 + 1 + 1 + 6 + 13 + 11.
- **archmap.** `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **The person-data guard.** One `git diff --no-renames --text c51cfacca 742552a29 -- <path>` per path, with `non_fictional_pii` applied to every added line:
  - `CHECKER_CHANGES.md` 19, `PROVISIONAL_SETTINGS.md` 2, `test_ac5_floor1.py` 93, `worker.py` 29. Kinds `none` for each.
  - `paths=4 added_total=143`, as claimed.

## BLOCKING
**None.**

## Advisory
- **A1. My round-2c A7 bound undercounts, and `_off_the_beat`'s `ponytail:` repeats it (sentence 9).**
  - The overshoot must also count the passes already in flight when the true total crosses the ceiling. Every live tail was admitted lawfully, and each runs all its remaining rounds; a serial gate allows one.
  - A pass lasts at most three rounds, about 3 × 30 s = 90 s.
  - So the reasoned bound is (the passes admitted in the ~90 s before the true crossing + those admitted in the ≤ 30 s lag after it) × one pass's maximum spend.
  - That is still bounded by the arrival rate, and still unmeasured. One dated sentence corrects it; it is a correction of my own words, not the maker's.
  - Carried from round 2c, unchanged by this delta and still open: A2 (FM-10 can false-red under host load; green at loads 6–11 here) and A3 (9.5 s holds a 1 s setup allowance; `bound <= 10.0` pins the constants, not the stop time).

## Could not verify
- **The maker's sabotage reds this round** (SB-8y, SB-8g, SB-8f, SB-7c): not re-run.
- **Journey 4's actual restart-card age on this tip:** not probed. The leg's seat mirrors door 5098's measurements.
- **The A1 bound:** reasoning only.
- **CI:** every run used this host's `python3`; CI pins 3.12, so a local green is not a CI green.
- **The register's lawfulness under rulings 64(b), 89, 235 and 123, and door 5098's §4.8b item:** door 5098's vantage, not mine.
- **The AC-5 floor itself:** that remains the campaign re-run.

SAFE
