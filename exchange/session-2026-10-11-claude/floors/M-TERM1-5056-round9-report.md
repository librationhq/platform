*Saved verbatim by the orchestrating hand from maker 5056's round-9 SubagentHandback message (TERM-1 round 9 on `claude/term1-correction-hold-5056`, `f9948b286..8c10fc724` — the three doors' advisories, no re-key; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 17:53 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5056 — TERM-1 round 9, report (as text; the harness refuses report files)

Round 9 is done: every advisory in the brief is answered, and each code change has a red-first or sabotage witness. The branch was measured at 17:37:44 IST, starting from `f9948b2866a676647d6e1a78c77a634657c24de1` with porcelain 0 and no containers. The tip is `8c10fc724567b366b075e0409863b6579183b2fc`, committed locally on `claude/term1-correction-hold-5056` and not pushed (no push, no fetch, no gh, nothing in H). At close (17:52:52 IST) porcelain was 0, my containers 0 and stray `.pyc` 0.

I read all three door reports whole: `floors/DOOR-TERM1-a-r7-5060.md` (`6d5b071832e21316`), `floors/DOOR-TERM1-b-r7-5061.md` (`60d6ec0f597a4186`) and `floors/DOOR-TERM1-c-r5-5084.md` (`c2d630b6af014cad`). All three are SAFE.

**Two things to know first:**
- **One commit message carries a slip.** `b615ad335`'s message says "cures 0ad… red below"; it means `80984814b`'s red. History is append-only, so the commit stands and the round-9 note corrects it.
- **The sixth re-key item is empty.** Migration 0129's `COMMENT ON` text names ruling 273, not the number, so no `COMMENT ON` needs re-keying.

**Commits, oldest first:**
- `04ec277d7` records: the DRAFT sentence is twelve words, not eleven. Dated lines under the `SHEET-DRAFTS.md` section and under entry 32's round-8 note. They also name commit `9756a0878`'s "11 words" and my round-8 report's "11/11".
- `907dd3774` test: the opening seal tells a refused derivation from "no reason is true". **RED.**
- `5c3395564` fix: the seal carries `derivation`, always present: "derived" when `derive_unreached` answered, "refused" when it raised. The round-8 `ponytail:` is struck in the act's docstring.
- `80984814b` test: a covering answer to a CONFESSABLE record confesses nothing in AC15-1 either. **RED.**
- `b615ad335` fix: AC15-1's re-issue clause now requires `UNCONFESSABLE` on the answered record. This is a checker change.
- `27fcef533` test: a `BUILD_AUTHORED` key may carry none of his authority. This is a checker change, and it adds a dated line to `build_authored`'s "It is gone" docstring.
- `e36853236` docs: a dated line in `Escalations.tsx`'s WHY comment.
- `8c10fc724` records: entry 32's round-9 note.

**The two checker changes, before → after:**
- **`test_ac15_worst_night.py::harm_unconfessed_before`** (new in this branch; the AC15-1 family):
  - before: `AND NOT EXISTS (SELECT 1 FROM spine.events a WHERE <seat clauses, coverage, its own confession>)`
  - after: `AND NOT ((jsonb_typeof(e.payload->'harmed_recipients') <> 'array' OR coalesce(e.payload->>'corrects_notice_id', '') = '') AND EXISTS (SELECT 1 FROM spine.events a WHERE <the same>))`
  - It now refuses a covering human answer to a confessable record, which the product also refuses to write and to release. It refuses nothing the product admits.
- **`test_console_lexicon.py::test_the_sentences_that_are_NOT_his_are_named_as_such`** (pre-existing on main):
  - added: `assertNotRegex(blocks[key], _CITE.pattern)` for each declared key. Nothing was removed.
  - Before, door 5084's L2 (`reason:endpoint_suppressed` declared `BUILD_AUTHORED`) passed every test.

**Other changed assertions** (all in `test_terminal_correction_hold.py`, new in this branch):
- **The per-word act witness:** the seal subset `{reason, derived_reason, hold, requested_by}` becomes `{…, derivation, …}`, with `derivation == "derived"`.
- **The derived-reason witness** adds `seal.get("derivation") == "derived"`.
- **The machine-row witness** gains a sixth shape, `human_answering_a_confessable_record`. `_legacy` gains `notice=None`; the five old shapes are unchanged.
- **Added:** `test_the_LAST_INCH_act_seals_a_REFUSED_derivation_as_REFUSED_not_as_no_reason`.
  - It seats a `voice` row after the last sweep, per door 5060's A6.
  - Its cleanup gives the person a delivered email row, so later sweeps on the class's shared database read them as reached.

**Reds, verbatim** (worker 5056):
- **The seal (red against the round-8 code):**
  - "AssertionError: {'reason': 'opened_on_request', 'derived_reason': None, 'derivation': None} != {'reason': 'opened_on_request', 'derived_reason': None, 'derivation': 'refused'}"
  - "{… 'derivation': None …} != {… 'derivation': 'derived' …}" in each of the three words. The cards also stayed "active", because the subtests stopped before the walk.
  - "None != 'derived'"
  - `FAILED (failures=6)`
- **AC15-1:** "AssertionError: '7db5db77-…' not found in [] : AC15-1 lets a doctored answer confess the record" (`failures=1`). The holds read's own assertion held.
- **By sabotage** (each applied, run and restored):
  - the refused derivation sealed as "derived": "{… 'derivation': 'derived'} != {… 'derivation': 'refused'}" (`failures=1`);
  - door 5084's L2: "FAIL: test_the_sentences_that_are_NOT_his_are_named_as_such … Regex matched: 'A35-RAT 2026-08-14' …" (`failures=1`).

**Greens.** Ten checks ran at `e36853236`. The last commit, `8c10fc724`, touches only `exchange/CHECKER_CHANGES.md`. All `SPINE_TEST_WORKER=5056`, one per shell call.

| Check | Exit | Result | At |
|---|---|---|---|
| test_terminal_correction_hold | 0 | Ran 16 tests in 94.347s, OK | e36853236 |
| test_restore_reach | 0 | Ran 16 tests in 22.803s, OK | e36853236 |
| test_correction | 0 | Ran 7 tests in 22.682s, OK | e36853236 |
| test_ac15_worst_night | 0 | Ran 3 tests in 80.938s, OK | e36853236 |
| test_reason_visible | 0 | Ran 22 tests in 40.239s, OK | e36853236 |
| test_console_lexicon | 0 | Ran 17 tests in 0.417s, OK | e36853236 |
| test_console | 0 | Ran 54 tests in 18.398s, OK | e36853236 |
| test_migrations | 0 | Ran 10 tests in 0.459s, OK | e36853236 |
| Apply harness, re-pointed to container `spine-scratch-pg-5056` | 0 | "db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL"; container removed | e36853236 |
| `npm --prefix web test` | 0 | "Test Files  11 passed (11)" / "Tests  390 passed (390)" | e36853236 |
| test_suite_integrity | 0 | Ran 6 tests in 38.606s, OK | 8c10fc724 |
| test_fictional_register | 0 | Ran 13 tests in 12.899s, OK | 8c10fc724 |
| `tools/archmap.py --check` | 0 | "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration" | 8c10fc724 |
| Person-data guard over `f9948b286..HEAD` | 0 | "added lines scanned: 191 \| lines with kinds: 0 \| kinds: []" / "whole-text kinds: []" | 8c10fc724 |

**Files changed, `f9948b286..HEAD`:**

| File | +/− | sha256/16 | Lines |
|---|---|---|---|
| `exchange/CHECKER_CHANGES.md` | +65 −0 | `d11a5ea4632a9798` | 1142 |
| `exchange/SHEET-DRAFTS.md` | +2 −0 | `8be8cb4f929717da` | 35 |
| `packages/spine/notify/correction.py` | +8 −4 | `243299620aa5037c` | 884 |
| `packages/spine/notify/restore_reach.py` | +8 −3 | `8635fa22f36de317` | 1055 |
| `packages/spine/tests/test_ac15_worst_night.py` | +12 −3 | `990cadd13bb2ce99` | 1571 |
| `packages/spine/tests/test_console_lexicon.py` | +19 −0 | `fe17ba19d8f12668` | 1317 |
| `packages/spine/tests/test_terminal_correction_hold.py` | +71 −13 | `0ce8f3083bac7223` | 1248 |
| `web/src/console/Escalations.tsx` | +6 −1 | `f4782547f0a228cc` | 504 |

**Not done this round, per the brief:**
- The 0129 re-key. The round-9 note lists its seven items for the landing: the file; the `"0129"` key with its comment block and the `KNOWN_WIDENINGS` row; the self-record; the header's first line and provisional paragraph; the map row; the register prose (by dated line); and `COMMENT ON` text (none). It also counts the branch's other added lines that name 0129, file by file.
- Journey 3's docstring re-bind.
- `DESIGN.md` §11-A20's closing claim (not edited).
- The frames for his lock.

**Doors owed:** 5061 and 5084 under §4.8b, then 5060, read together with the re-key round.

**Revert, newest first** (entry 32's notes and the SHEET-DRAFTS lines stay, append-only): `git revert --no-edit e36853236 27fcef533 b615ad335 80984814b 5c3395564 907dd3774`

Every commit carries `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` / `Claude-Session: https://claude.ai/code/session_01Chhd87BjKWtsAk8BrQpneN`.
