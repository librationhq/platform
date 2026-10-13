*Saved verbatim by the orchestrating hand from door 5029's round-5 SubagentHandback message (DOOR-AC16-b round 5 under §4.8b, the ruling-64(b) bypass vantage over AC-16's round 5, `f3fa94030..002fd26e9`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:25 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5029 · round 5, under §4.8b · the ruling-64(b) bypass vantage over AC-16 (`f3fa94030..002fd26e9`, maker 5007) · report

**Verdict: SAFE. B1 is cured exactly as option 1 states.** A ratified `False` no longer lowers a sealed machine `True` or an earlier human `True`. I drove eight cases plus four sabotages and found no path by which a `False` reaches the routing decision ahead of an earlier `True`. Nothing was weakened. I skipped `test_verification` because the one-minute load was 10.99 when I reached it. I would cure A1 before the founder's digest.

## State, measured first and at close
- **At the start** (`date`: Tue Oct 13 13:07:44 IST):
  - W's HEAD was `002fd26e9a363e707dfff8c8f6514b8c3ed982ee`; `status --porcelain` and `--porcelain --ignored` both printed 0.
  - `git log f3fa94030..002fd26e9` lists five commits.
  - The numstat matches the brief's (map `+3 −1`, register `+59 −0`, `console_api.py` `+11 −5`, `apply.py` `+109 −18`, `test_reporter_shield.py` `+152 −8`, `worker.py` `+6 −27`).
  - No container named 5029; load `{ 9.39 8.93 9.35 }`.
- **The export:**
  - Made with `git archive 002fd26e9` with the walled pathspecs excluded, under `<scratchpad>/5029/r5/`.
  - Grepping its listing for walled paths printed `0`.
  - Every sabotage was restored and `cmp`-ed against `git show 002fd26e9:…` (0 each time).
  - At the end, `diff -rq` against a fresh extraction printed nothing; I had removed the bytecode journey 4's subprocess wrote into my export.
- **At close** (13:24:38 IST):
  - W unchanged: HEAD `002fd26e9`, porcelain 0, `--ignored` 0.
  - Containers named 5029: `0`.
  - My scratch, export and indexed copy included, is deleted.
  - I wrote nothing in W or H.

## (1) Is B1 cured, exactly? Yes.

**Reading `human_lane_implicating` (`route/apply.py:544-570`).**
- It takes `shield_answers()`: the machine's `card_implicating` and `human_answers()`, which is every live ratification's `True`/`False`, oldest first.
- It returns `True` if the machine said `True` or any human said `True`; else `False` if either said `False`; else `None`, which fails safe.
- `human_answers()` (`:504-534`) reads two kinds of ratification:
  - **sealed** ones: no sealed `_REENTRY` after the one read, and the card passes `_LIVE_RATIFICATION`;
  - **staged, unfolded** ones: no return staged after them.
- **Every caller of `route_card` and `override`:**
  - the walk passes `card_implicating`, the machine only, which is correct: no human answer can exist before the walk;
  - `worker._route_ratified` passes `human_lane_implicating`;
  - the console's `/route` passes `human_lane_implicating`;
  - F8's census, by value and by alias, admits only those two judges.
- **The console sentence:** `fails_safe` asks `human_lane_implicating`.
- **The placement seal:** it records `shield_answers` for information only and decides nothing.
- **No path hands a `False` ahead of an earlier `True`.**

**Driven** (`probe_r5.py`, fictional seats, throwaway database; `Ran 7 tests in 19.063s` · `OK`):

| case | lane | outcome |
|---|---|---|
| **P1.** Machine `True`, ratified with no claim (round 4's F10 input) | `true` | `routing_exception`, `elevated`, judged `implicating`, answers `{machine: true, human: []}` |
| **P2.** A `False` recorded before a `True`, no machine answer | `true` | `routing_exception`, `elevated`, answers `{machine: null, human: [false, true]}` |
| **P3.** Two `False`s, no machine answer | `false` | `active`, `default`, `not_implicating` |
| **P4.** Machine `True`, then two `False`s | `true` | `routing_exception`, `elevated` |
| **P7.** Machine `False`, human `True` | `true` | `routing_exception`, `elevated` (the human raises) |
| **P8.** Machine `False`, human `False` | `false` | `active`, `default` |
| **P5.** No-owner card, machine `True`, placed | — | Shield `default` before placement, and `fails_safe` → `false`. A non-seat placement was `REFUSED`, and the raise unwound to `default`. The shield officer's placement left the card `active`, `elevated`, `implicating`. |

**P3 is the ruled reading.** Ruling 266 says "the operator's ratified claim carries the determination" where no machine answer exists. Journey 4's lifts card is that case: ratified "not implicated", it routes and drafts. A human "no" over a machine `None` lowers nothing, because nothing was ever raised.

**Sabotages.** Each file was restored, with `cmp` 0.
- **The maker's "newest human answer wins"** (`if answers: return answers[-1]`), re-driven on `ElevationAtRouteTest`: `FAIL: test_F10…` and `FAIL: test_F13…`, each `AssertionError: 'default' != 'elevated'` · `Ran 15 tests in 19.127s` · `FAILED (failures=2)`.
- **Mine, "the machine's answer ignored on the human lane"** (`machine = None`), on the whole module: `FAIL: test_F10…` `'default' != 'elevated'` and `FAIL: test_F11…` `'no_determination' != 'not_implicating'` · `Ran 41 tests in 165.042s` · `FAILED (failures=2)`.
- **A disowned ratification:** F14 pins it (`assertIsNone(human_lane_implicating(...))`). The maker's "liveness dropped" red, `False is not None : a ratification the re-entry disowned was handed on`, is the maker's measurement; I did not re-drive it.

## (2) My A2: the activation sentence
- The register's round-5 note and H's `exchange/SHEET-DRAFTS.md` §3 (line 25, "drafted 13:06 IST") carry the same sentence; `grep -F` found it in H's file.
- The drafts entry says plainly that these are "the maker's words". It does not claim to quote me.
- **Against my own words** (round-4 A2: "…F-2 therefore makes every elevated card there unplaceable until he seats the officer and backup, which is a certain deadlock against §5.0's 'never deadlocks'…"): the substance is faithful, and its instruction is the right one.
- One small precision (A3 below): "waits, unplaceable, until he seats both" is stricter than the mechanism. Either active seat can place a card. "Both" is what §5.0 requires, not what unblocks placement.

## (3) My A4, A1 and A5
- **A4:** the same cure. The human lane now reads only live ratifications through the one liveness spelling. F14 witnesses this.
- **A1:** F12 now asserts that an inactive officer's placement is refused. Driven with `AND active` dropped from the seat check: `FAIL: test_F12…` · `AssertionError: ValueError not raised` · `Ran 1 test in 18.149s` · `FAILED (failures=1)`. It bites.
- **A5:** `override()`'s docstring (`apply.py:890-900`) is true of the code.
  - The check asks whether the handle it was handed holds an active seat.
  - The console passes `operator.handle`, and `ManualRouteIn` has `extra="forbid"`.
  - A `ponytail:` comment names the signed-actor upgrade.
  - No code changed.

## (4) Nothing weakened (rulings 64(b) and 89)

**AST multiset, `f3fa94030` → `002fd26e9`, `test_reporter_shield.py`:** `150 → 172` assertion nodes, `38 → 41` tests, no skip decorators. Removed 3, each with a stronger successor:
1. F10's `assertEqual(out['failures'], [], out)` became `assertEqual((out['drafted'], out['failures']), (0, []), out)`.
2. F10's `_shield == 'elevated'` is the same predicate under a renamed test with a harder input (a human `False` on top of the machine's `True`). F10 also gained `shield_judged == 'implicating'` and `shield_answers == {'machine': True, 'human': [False]}`.
3. The console test's single `≤ 20 words` check became four: exactly two sentences, each ≤ 20 words; both required phrases present; and `'shielded'` absent.

Added 25: F12 +2 (the inactive officer and its `rowcount`), F13, F14, the no-owner test, and the console checks. Nothing was narrowed.

The register's note gives every before and after, verbatim against the AST.

**`worker.py` −27: the moved block is value-equal, not byte-equal.**
- `_REENTRY` is `_literal('reopen_verdict_error')` at both homes.
- `_LIVE_RATIFICATION`'s string value is equal (`True`).
- `_LIVE_PARAMS` spells its list `list(REFINEMENT['operator_ratify'])` instead of `list(RATIFICATION_LITERALS)`. That is the same object, since `triage/ratify.py:389` reads `RATIFICATION_LITERALS = REFINEMENT["operator_ratify"]`.
- The comments were edited to name the new reader.
- The worker defines none of the three any more and imports them. The note discloses the spelling change.

**The note's quotes of my three options** match `DOOR-AC16-b-r4-5029.md` verbatim (`grep -cF` = 1 for each). Its three reasons for option 1 are: the most protective; widens nothing a person is shown; TRV-1 carried onto the human lane under ruling 259 class 2.

**Append-only:** register `+59 −0` this round, `+117 −0` over the unit.

**The reds** in the note match the commit messages: `'default' != 'elevated'` ×2 and `False is not None…` (3e878e983); `None != {'machine': True, 'human': [False]}` and `None != {'machine': None, 'human': [True, False]}` (f1aac85e2); `1 != 2 : […]` (7c2998edf); `ValueError not raised` (6b52890fe).

**The revert chain:** the note's composite (its own commit, `6b52890fe 7c2998edf f1aac85e2 3e878e983`, then round 4's line, round 3's, and `c1e878570` plus its eighteen) equals `git log --format=%h a2eed0dfb..002fd26e9` (`composite == derived (34)`, 0 merges).

**Trailers:** `3e878e983` and `f1aac85e2` carry `Claude-Session: libration-phase-1-784211`; the later three carry the harness session URL. All five carry `Co-Authored-By: Claude Opus 5.5`. The maker discloses this.

## (5) Ruling 123
- `git diff --name-only a2eed0dfb..002fd26e9` ∩ the 14 bound files = `['packages/spine/tests/test_journey_4_maintainer_recovers.py']`. This round's diff ∩ bound = `[]`.
- Journey 4's sha256 is `20cffd4a069d4fea13b7774f1e8500478a38eeaa3acb1ab01478a744601a9f0d`, equal to the contract's entry. That is the unit's own round-4 re-binding, unchanged this round.
- `check_source`: `ACCEPTED`.
- `tools/session.py` `SEALED` has 12 entries; ∩ the unit diff = `[]`.

## (6) Runs (export, `SPINE_TEST_WORKER=5029`, one per call)

| module | result |
|---|---|
| `test_reporter_shield` | `Ran 41 tests in 175.667s` · `OK` |
| `test_journey_4_maintainer_recovers` | `Ran 1 test in 28.553s` · `OK` |
| `test_route` | `Ran 29 tests in 56.778s` · `OK` |
| `test_living_loop` | `Ran 20 tests in 40.743s` · `OK` |
| `test_console` | `Ran 54 tests in 19.095s` · `OK` |
| `test_journey_2_operator_accepts` | `Ran 1 test in 21.993s` · `OK` |
| `test_suite_integrity` | `Ran 6 tests in 42.455s` · `OK` |
| `test_stranger` (indexed copy, 1757 files) | `Ran 34 tests in 4.913s` · `OK` |
| `test_verification` | **not run**: the one-minute load read `10.99` at 13:23:13 IST (`{ 10.99 10.54 9.45 }`), above the brief's limit of 10 |

**What `test_reporter_shield` printed:**
- Trace rows: 19 PASS, 5 FINDING, 8 N/A, 0 FAIL.
- Log and query scan: `7 captured lines · 743 logged statements · … log hits 0 · identifiers at home in 60 statements · leaks 0 (+1 control)`.
- Seeded harness: `retro-elevation 100/100 · non-elevation 100/100`.
- No-claim journey: routed 1, drafted 0, `routing_exception`, `elevated`.

**Person-data guard** (`non_fictional_pii` over every added line):
- `f3fa94030..002fd26e9`: 340 scanned (numstat sum 340) · 0 lines hit · kinds `[]`.
- `a2eed0dfb..002fd26e9`: 2741 scanned (numstat sum 2741) · 0 lines hit · kinds `[]`.

## BLOCKING
**None.**
- B1 is cured: the human lane takes the maximum of the answers on record, reads only live ratifications, and every caller passes it.
- Driven: a `False` after a `True`, a `False` before a `True`, and a machine `True` with any number of `False`s all stay elevated.
- Both "newest answer wins" and "machine ignored" turn the witnesses red.
- No existing check was removed or narrowed, no bound file moved this round, and no sealed file was touched.

## Advisory
- **A1. Round 4's exact F10 input is no longer a module witness.** That input is no claim on a machine `True`. The renamed F10 drives the harder case (a human `False` on top), and under the maximum rule the no-claim case follows; my P1 drives it green. One more assertion in F10 (ratify with no claim, then expect `elevated`) would keep the original input pinned against a regression that special-cases an empty answer list.
- **A2. The console stays silent when a human "no" is outranked.** An operator who ratifies "not implicated" on a card the machine sealed "implicated" gets no response sentence (`fails_safe` is `False`), yet the card is still shielded and refused its chain. The seal records both answers. A DRAFT sentence for this case (class 3) would tell the operator their "no" did not lower the machine's "yes".
- **A3. The activation draft's "until he seats both" is stricter than the mechanism.** Either active seat can place an elevated card. "Seat the officer and the named backup" is the right instruction; "waits … until he seats one" is the literal mechanism. It is a class-9 draft and his to lock.
- **A4. A verdict-error re-entry disowns an earlier human `True`** along with the whole ratification (F14's mechanism), so a later re-ratified `False` then routes at default. The machine's `True` is never disowned. A shield already raised is never lowered. Disowning needs a reopen with a reason followed by the re-entry. By reading; I did not drive it.
- **A5. Carried open:** the `HOMES` trust; REG-1's re-cut (the seat set by a sealed act, my round-4 A3), "said, not done"; the correction and notes kept as paragraphs rather than headed entries; the plain `assert` in `_no_owner_card`.
- **A6. My departures, disclosed:**
  - The probe ran under `python3 -P -B`, because `fastapi` lives in the user site.
  - The indexed copy is a scratch `git init`/`git add`, never committed and since deleted.
  - I made one combined run-and-restore call (F12 under "drop `active`", then the restore and `cmp`).
  - There was no `cd` in any chain, and no variable named `path`.

## Could not verify
- **`test_verification`:** not run, because of the load (above). The maker reports `Ran 47 tests in 198.736s` · `OK`, a claim.
- **`archmap --check`:** not in this round's list and not run. The maker reports byte-equal.
- **The maker's "liveness dropped" sabotage:** not re-driven by me.
- **A4:** by reading only.
- **CI's Python 3.12:** every run here was Python 3.14.
- **Git's three-way `git revert` of the 34 commits:** not run.
- **The 43 walled files:** absent from the indexed copy (1757 of 1800 tracked).
- **The sealed 8×2×2:** walled.

RULING 123: **NO.** No bound file moved this round. Journey 4 stays at `20cffd4a…9f0d`, as this unit's own round-4 re-binding (which I answered NO in round 4) bound it. `check_source` accepts, and no sealed file is in the unit's diff.

SAFE
