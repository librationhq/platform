*Saved verbatim by the orchestrating hand from worker 5060's round-5 SubagentHandback message (DOOR-TERM1-a round 5, the ordinary door's final re-read over TERM-1's round 5, 8eda4e00a..a9e3f5363; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:24 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5060, round 5: the ordinary door's final re-read over TERM-1's round-5 delta `8eda4e00a..a9e3f5363` on `claude/term1-correction-hold-5056` (seven commits; `git diff --shortstat` gives `6 files changed, 105 insertions(+), 6 deletions(-)`). Report-only: nothing written in W or in any repository, no fetch, no push, no gate. The harness refuses report files, so this message is the report.

**Verdict: SAFE.** Every round-5 item is present and true to the code. The new tail assertion goes red under my own cut, both register commits are append-only and their quotes match their files, and every module, the vitest, archmap and the person-data guard are green. No product logic changed in this round: the code edits are docstrings and one comment, and the rest is tests and the register.

## Measured opening and close (times from `date`, IST)
- **Opening, 2026-10-12 07:16:35.** W at `a9e3f53636f3c0815b9ae0a668d24699b189927f`, branch `claude/term1-correction-hold-5056`, porcelain 0 lines, `.pyc` 0, containers matching 5060: 0.
- **Export.** `git archive a9e3f5363` with the walled pathspecs excluded (`sheets`, both lanes, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`), extracted to `/private/tmp/claude-501/5060/r5/tip`. All three walled directories were absent.
- **Delta.**
  - `git log 8eda4e00a..a9e3f5363` lists `a9e3f5363`, `bbfab05dd`, `633dd7130`, `fef690935`, `264adf030`, `378c019eb`, `a81d101fe`.
  - `--numstat`: CHECKER_CHANGES 44/0, the witness 17/0, ratify.py 12/1, worker.py 15/1, Holds.test.tsx 9/3, Holds.tsx 8/1.
  - Nothing walled, nothing under `tools/`, `evals/`, `scripts/` or `.github/`, no `stranger_sources` (count 0).
- **Close, 07:23:02.** W HEAD unchanged, porcelain 0, `.pyc` 0, containers 0. The export, check tree, variants and archive are deleted. Only the captures remain, in `/private/tmp/claude-501/5060/r5/runs/`.

## Item 1: my A2 (`fef690935`)
- **`dispose_not_campus`'s docstring** (`ratify.py`): "so the confession can run first" now carries a dated clause, "only where the correction names a notice the card drafted". It says such a card's "not ours" stays refused and its only exit is ratification, the basis the same docstring calls a lie.
- **The triage-side consequence is named beside ceiling 4,** in the `_terminal` docstring and in the witness module's docstring: the V2 shape, V1's turned-away card and AC-15's stray card hold until a human ratifies them. Both say "by reading, not driven".
- **True to the code it cites:**
  - `confession.py:1255–1260` raises `"correction … names no corrects_notice_id: a confession is sealed against the EXACT guidance that harmed …"`;
  - `correction.py:73–81` (`issue_correction`) raises `"corrects_notice_id names a notice that does not exist on this card"` unless the notice exists on this card.
- **The cited heading exists in H.** `grep -n 'Addendum to item 42'` on `exchange/session-2026-10-11-claude/FOUNDER-BATCH-2026-10-11.md` finds `360:#### Addendum to item 42 (06:58 IST, 2026-10-12) — a fourth hold word with no exit, and the product question it raises …`. All three places say the file is in the hand's records, not in this tree.

## Item 2: the refusal's tail (`264adf030`)
- **The two new V1/V2 assertions:** `assertIn("'Not ours' would close the card over the people it names.", …)` and `assertTrue(str(refused.exception).endswith("Nothing was written."), …)`. The existing `assertIn("DRAFT, not locked")`, `assertIn("awaiting_confession")` and the 20-word bar are unchanged context lines.
- **My red,** the refusal cut to its first sentence in my export's `ratify.py` (`+ ").")`): `AssertionError: "'Not ours' would close the card over the people it names." not found in 'DRAFT, not locked: a harm correction on this card is not yet made right (awaiting_confession).'` in V1 and V2 / `Ran 1 test in 18.948s` / `FAILED (failures=2)`.
- **Restored:** `cmp-ok-ratify` against W, then `diff -rq` of the export against a fresh extract: exit 0.

## Item 3: my A3 (`bbfab05dd`)
- **Comment only.** Every changed line in the `Holds.tsx` diff begins with ` *` inside the `UNSTAGED` JSDoc: the count of `+`/`-` lines not matching `^[-+] \*` is 0. The `const UNSTAGED` line is unchanged, and the diff contains no ⚑ (count 0).
- **Its cite holds:** `correction.py:337–339` reads "a correction quarantined by the fold, or carrying a harmed list that is not a list, holds as `correction_unreadable`".

## Item 4: the silent words' cases, the CONTROL quote, and the note
- **`a81d101fe`:** the TRIAGE case and the no-correction case (id-less `awaiting_confession`, `reopen_not_sealed`) each gain `expect(queryByText(NEUTRAL_LINE)).toBeNull()` and `expect(queryAllByText('DRAFT, not locked')).toHaveLength(0)`. Both cases passed in the whole vitest run below.
- **`378c019eb`: append-only.** `+5 −0`, no `-` lines, one hunk `@@ -772,3 +772,8 @@` after the old file's last line (774 lines at `8eda4e00a`).
  - It quotes the CONTROL assertion before (`self.assertEqual((… _base(conn, tenant, control), … _dispositioned(conn, tenant, control)), ("closed_not_campus", 1))`) and after (the `for leg, card in (("CONTROL", …), …)` loop with its `_holds == []` precondition).
  - It says outright that the round-4 note's "none removed" was wrong for this one assertion.
- **`a9e3f5363`: append-only.** `+39 −0`, no `-` lines, one hunk `@@ -777,3 +777,42 @@` after the old last line (779 lines at `378c019eb`).
  - **The three quoted verdicts are each found in their files** (count 1 each): 5084 r2's "B1 and B2 are fixed: every word now gets a line that is true of it, or silence."; mine, r4's "Door 5084's two blockers are cured and both new reds go red under a sabotage of mine."; 5061 r4's "No checker is weakened, skipped or bypassed." (its verdict word is on line 5).
  - **"None changed in round 5",** with four added assertions quoted: the two vitest checks, applied in each of two cases, and the two V1/V2 checks.
  - **All three reds are quoted verbatim:** S4; the cut to the first sentence; "Nothing was written." dropped.
  - **The revert order** `bbfab05dd 633dd7130 fef690935 264adf030 a81d101fe` matches `git log` newest first for the non-register commits. Both register commits stay, append-only.
  - **The lock-batch extension is recorded:** four render states; the 409 as text; ceiling 4's question under item 42; `LateDisposition.tsx:96` excluded.

## Item 5: modules and checks
Each was run once from the export, one per call, with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5060 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.<m>`.

| module | result |
|---|---|
| test_terminal_correction_hold | `Ran 7 tests in 43.566s` / `OK` |
| test_ac15_worst_night | `Ran 3 tests in 79.503s` / `OK` (`[AC-15] 48 named assertions: 27 measured, 21 not-applicable by citation (interleavings run: AFTER, AT, BEFORE)`) |
| test_triage_exits | `Ran 36 tests in 20.356s` / `OK` |
| test_human_act_actor | `Ran 10 tests in 21.566s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 38.838s` / `OK` |

- **Web:** `npm --prefix <export>/web ci` exit 0, then `npm --prefix <export>/web test`: `Test Files  11 passed (11)` / `Tests  380 passed (380)`.
- **Archmap:** `PYTHONDONTWRITEBYTECODE=1 python3 -P <export>/tools/archmap.py --check` prints `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0).
- **Person-data guard:**
  - round 5, `8eda4e00a..a9e3f5363`: `added lines scanned: 105 | lines with kinds: 0 | whole-text kinds: []`;
  - whole branch `a2eed0dfb..a9e3f5363`: `added lines scanned: 2616 | lines with kinds: 0 | whole-text kinds: []`.

## BLOCKING
**None.**

## Advisory
- **A1. The exclusions TERM-1's landing carries.** TERM-1 lands with four named exclusions:
  - the read-before-lock race at the gate, the close leg and `dispose_not_campus` (P2, unwitnessed);
  - AC15-1, AC-15's two over-strict invariants (`no false-green proof` refusing lawful `closed_not_campus` and `closed_unverified` cards, and `card.reterminalized` counted as a terminal seal);
  - ceiling 4's open product question — whether the corrections route must require `corrects_notice_id` when it names harmed people — with its triage-side consequence, under founder batch item 42's 06:58 addendum;
  - `LateDisposition.tsx:96` still leaving out correction holds, a separate checker change because its strings are pinned.
- **A2. The tests' own container hygiene is still pre-existing.** `test_console_holds` and `test_stale_clock` do not call `stop_db()`. This round's module list ran neither, and no container was left.

## Could not verify
- **The triage-side consequence (item 1) and ceiling 4 were not driven,** as the code itself labels them.
- **The founder batch file's addendum** was checked by its heading line only; its body was not read this round.
- **Doors 5061's and 5084's round-5 re-reads** were not seen.
- **No browser render;** the face is door 5084's.
- **Token cost** was not measured.

## Slips, disclosed
- **One patch, inside my export only:** the first-sentence cut to `ratify.py`, restored and checked (`cmp`, then `diff -rq` exit 0).
- **`npm ci` and `npm test` ran in one shell call,** joined with `;`, each exit status printed separately.
- **No `cd` in any chain, no `&`, no shell variable named `path`, no walled path opened, no other worker's container touched.**

SAFE
