*Saved verbatim by the orchestrating hand from worker 5056's round-5 SubagentHandback message (M-TERM1 round 5 on claude/term1-correction-hold-5056, 8eda4e00a..a9e3f5363; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:16 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5056, TERM-1 round 5: all seven items done, the round-4 doors' advisories taken in. The tip `a9e3f53636f3c0815b9ae0a668d24699b189927f` is green on every module, the web suite, archmap and the person-data guard. Committed on my branch only: no push, no fetch, no `gh`. Worker 5056 on every run.

## State, measured
- **Start, `date` 07:03:37 IST, 2026-10-12.** W HEAD `8eda4e00a35ef95904d01fb93a37826f319dd029`, porcelain 0, containers matching 5056: 0, `.pyc` 0.
- I read all three round-4 reports whole:
  - `DOOR-TERM1-design-r2-5084.md` (138 lines): "**Verdict: SAFE.** B1 and B2 are fixed: every word now gets a line that is true of it, or silence."
  - `DOOR-TERM1-a-r4-5060.md` (128 lines): "**Verdict: SAFE.** Door 5084's two blockers are cured and both new reds go red under a sabotage of mine."
  - `DOOR-TERM1-b-r4-5061.md` (139 lines): "**Verdict: SAFE.** … No checker is weakened, skipped or bypassed."
  - All three are under `H/exchange/session-2026-10-11-claude/floors/`.
- **Close, 07:14:39.** HEAD `a9e3f53636f3c0815b9ae0a668d24699b189927f`, porcelain 0, `.pyc` 0, containers 0. `test_console_holds` left `spine-intake-test-pg-5056`; I removed it by name with `docker rm -f -v`, which printed the name.

## Each item: its commit, red and green
1. **5084 r2 A1, the silent words' contract** — `a81d101fe`.
   - The triage case and the no-correction case now also assert `expect(queryByText(NEUTRAL_LINE)).toBeNull()` and `expect(queryAllByText('DRAFT, not locked')).toHaveLength(0)`.
   - Green on `8eda4e00a`: `Tests 40 passed (40)`.
   - Red under S4 (`reopen_not_sealed` and `returns_to_triage` added to `UNSTAGED`): both cases `expected <div class="escmeta"></div> to be null` (`Tests 2 failed | 38 passed (40)`).
   - I applied S4 to `Holds.tsx` in W from a scratch copy, not in a separate copy, and restored it byte-equal (`git diff --quiet` → 0).
2. **5061 r4 A1, the unquoted rewritten assertion** — `378c019eb`.
   - A dated line (07:05 IST) appended to the round-4 note quotes the CONTROL disposition assertion before and after:
     - before: `self.assertEqual((organ.TheTerminalHolds._base(conn, tenant, control), self._dispositioned(conn, tenant, control)), ("closed_not_campus", 1))`;
     - after: the `for leg, card in (("CONTROL", control), ("CONFESSED", confessed), ("NONHARM", nonharm))` loop, with the `_holds == []` precondition, the same expected tuple, and `card` in place of `control`.
   - It also says outright that the round-4 note's "Assertions added, none removed" was wrong for this one assertion. Append-only (+5 −0).
3. **5061 r4 A3, the refusal's tail** — `264adf030`.
   - V1/V2 now assert `assertIn("'Not ours' would close the card over the people it names.", …)` and `endswith("Nothing was written.")`. Green on `378c019eb`.
   - Reds, from `ratify.py` shortened in W from a scratch copy and restored byte-equal:
     - the refusal cut to its first sentence: `"'Not ours' would close the card over the people it names." not found in 'DRAFT, not locked: a harm correction on this card is not yet made right (awaiting_confession).'` in V1 and V2 (`failures=2`);
     - only "Nothing was written." dropped: `False is not true : DRAFT, not locked: … the people it names.` in V1 and V2 (`failures=2`).
4. **5060 r4 A2, the triage card with nothing to confess against** — `fef690935`, words only.
   - `dispose_not_campus`'s "the confession can run first" gains a dated clause: only where the correction names a notice the card drafted. A confession is sealed against `corrects_notice_id`, and `issue_correction` admits only a notice on this card.
   - The triage-side consequence is named beside ceiling 4 in `_terminal` and in the witness module: the V2 shape, V1's turned-away card and AC-15's stray card stay held until a human ratifies them. That is the basis the dispose docstring calls a lie for a report that is not the campus's. This is by reading, not driven.
   - All three places cite `exchange/session-2026-10-11-claude/FOUNDER-BATCH-2026-10-11.md`, "Addendum to item 42 (06:58 IST, 2026-10-12)". I grepped that heading in H: it exists at line 360. The citations say the file is in the hand's session records and not in this tree.
5. **5084 r2 A2, ceiling 4's precisions** — `633dd7130`, one dated sentence each in `_terminal` and in the witness module:
   - before the fold, such a correction holds as `correction_not_sealed`, and as `awaiting_confession` with its id only after sealing;
   - it binds the close leg as it binds the gate (`_correction_held` reads both).
6. **5060 r4 A3 (P3), the noun** — `bbfab05dd`. A sentence beside `UNSTAGED`'s source comment in `Holds.tsx`: for a harmed field that is not a list, the record cannot say the correction names anyone. The noun follows the read's conservative classing (`correction.py:337-339` and its `CASE … ELSE true` arms), and `issue_correction` always writes a list. Comment only; no line carrying a ⚑ changed.
7. **The round-5 note** — `a9e3f5363`, appended to `exchange/CHECKER_CHANGES.md` (+39 −0), not numbered. It carries:
   - the three verdicts quoted with their paths, and what changed and why, with commits;
   - **"None changed in round 5"**, with the four added assertions quoted, and every red verbatim;
   - the lock batch extended per 5084 r2 §8: renders in four states (the confession line, the reach line, the neutral line, all three); the 409 text; ceiling 4's product question under item 42; `LateDisposition.tsx:96` not among them;
   - the revert order, newest first.

## Modules on `a9e3f5363`, each once
| module | result |
|---|---|
| test_terminal_correction_hold | `Ran 7 tests in 43.638s` / `OK` |
| test_ac15_worst_night | `Ran 3 tests in 67.381s` / `OK` (48 named assertions: 27 measured, 21 not-applicable by citation) |
| test_triage_exits | `Ran 36 tests in 20.246s` / `OK` |
| test_human_act_actor | `Ran 10 tests in 19.672s` / `OK` |
| test_console_holds | `Ran 25 tests in 23.610s` / `OK` (its container removed by name) |
| test_readability_floor | `Ran 4 tests in 0.024s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 39.700s` / `OK` |
| test_fictional_register | `Ran 13 tests in 12.548s` / `OK` |

- `npm --prefix W/web test`: `Test Files  11 passed (11)` / `Tests  380 passed (380)`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -P tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- Person-data guard:
  - round 5 (`8eda4e00a..HEAD`): `added lines scanned: 105 | lines with kinds: 0 | whole-text kinds: []`;
  - whole branch: `2616 | 0 | []`.

## Files (round-5 numstat; sha256 first 16; lines at the tip)
| file | round 5 | sha256/16 | lines |
|---|---|---|---|
| exchange/CHECKER_CHANGES.md | +44 −0 | 5b1072a7e1f04495 | 818 |
| packages/spine/tests/test_terminal_correction_hold.py | +17 −0 | b04303b1ef168597 | 599 |
| packages/spine/triage/ratify.py | +12 −1 | 8609a679f133dcf6 | 469 |
| packages/spine/worker.py | +15 −1 | f6fc66dad7a95b07 | 2552 |
| web/src/console/Holds.test.tsx | +9 −3 | d53fde627827d391 | 673 |
| web/src/console/Holds.tsx | +8 −1 | 1fe5372829c501d0 | 818 |
| packages/spine/tests/test_ac15_worst_night.py | unchanged | 84693c15234be68e | 1512 |
| packages/spine/notify/correction.py | unchanged | edcd0c3436c90312 | 504 |
| packages/spine/console/holds.py | unchanged | 4daaf601aa1a92ad | 325 |
| ARCHITECTURE_MAP.md | unchanged | 7a2ef0d8ef4ac302 | 1620 |

## Revert, newest first
Round 5's code and docstring commits:

`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/term1-correction-hold-5056 revert --no-edit bbfab05ddc910cd2b88e48561f8a9c57f223145c 633dd7130ef2a6fac27c38b9914b357b8b42abd4 fef6909357acfc271548eb615650f559959d985a 264adf0303a84554b96be985ee64d175d17ca930 a81d101fe9aca52f7d8d0acd136c70f1b701bf8f`

The two register commits (`378c019eb` and `a9e3f5363`) stay: the register is append-only, and a revert would be recorded by a later dated line. Rounds 4 to 1 revert as in my earlier reports.

## What I did not do
Nothing the brief asked for is left undone. Still standing from earlier rounds, outside this round's items:
- the read-before-lock race (P2);
- AC15-1's two over-strict invariants;
- the field-requirement question for ceiling 4 (the founder's);
- `LateDisposition.tsx:96`.

## Slips, disclosed
- **The sabotages for items 1 and 3 were applied in W itself and restored byte-equal from scratch copies,** not run in separate copies.
- **Item 3 has two red runs,** one per pinned sentence.
- No `cd` in a chain, no `&`, no shell variable named `path`, nothing written outside W and my scratchpad, no walled path opened (the founder batch file was only grepped for its headings), and no other worker's container touched.

**Branch tip (local, not pushed):** `claude/term1-correction-hold-5056` at `a9e3f53636f3c0815b9ae0a668d24699b189927f`. The three doors re-read by message.

Captures are in `<scratchpad>/5056/`: `r5-s4-tip.txt`, `r5-s4-sab.txt`, `r5-tail-tip.txt`, `r5-tail-sab.txt`, `r5-tail-sab2.txt`, `r5-a3-holds.txt`, `r5m-*.txt` and `r5-npm-test.txt`.
