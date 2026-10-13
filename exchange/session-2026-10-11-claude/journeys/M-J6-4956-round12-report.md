*Saved verbatim by the orchestrating hand from maker 4956's round-12 SubagentHandback message (J6: the duplicate PS-104 renumbered to PS-106 — the next free number measured over main and the five landing tips — in the settings file and six comments, with a dated register note, one commit ef62f2a2f, not pushed; the package re-pinned on the new tip with a MAKER_R12 input carrying this report; the handoff.py resolution's pin predicted until the resolver re-runs; the runs held at the hand's load hold; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 04:52 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. This file is the window's MAKER_R12 input. Doors 5040, 5041 and 5042 read the delta and the resolution next, by reading only while the hold stands.*

MAKER 4956, J6, round 12: the renumbering is committed and the package is re-pinned on the new tip. I am now holding at your load hold, with the stand-in re-run, the dry run, the real run and the controls still to do.

- **New tip:** `ef62f2a2f6538ad237b2e2d2907d3a5cd246541e` on `claude/j6-recut3-4956` in W (the `j6-recut2-4956` worktree). Porcelain 0; `--ignored` shows only `web/node_modules/`. Nothing pushed: the tip is not pushed, and origin is still `07cbe0da2`.
- **Boundaries kept:** no fetch, no `gh`, nothing written in H, no container named 4956.
- **Paths:** `<S>` is the session scratchpad. I kept the account-name path out of this report on purpose, because it will be carried.

## 1. The numbers measured
Measured over the `| PS-N |` rows of `exchange/PROVISIONAL_SETTINGS.md`:
- main `89416c7b7`: PS-1 to PS-103, contiguous.
- AC-10 `dd03c699c`: adds PS-104 and PS-105.
- STAGING-1 `fcffe8192`, MB-1 `db89321a7`, the appeals `9d049f2f6` and EM-1 `dc0adf8ee`: add none.
- J6 `07cbe0da2`: added PS-104.

The next free number is **PS-106**.

## 2. Every change, before → after (line numbers at `07cbe0da2`; commit `ef62f2a2f`)
J6 cites this setting in six files, and all six changed.

**`exchange/PROVISIONAL_SETTINGS.md`** (+5 −3):
- `:201`, the row's ID: `| PS-104 |` → `| PS-106 |`.
- `:203`, the round-2 correction: "PS-104's row above" → "PS-106's row above", and "PS-104 is no longer typed" → "PS-106 is no longer typed".
- `:205`, the round-3 correction: "PS-104's row" → "PS-106's row", and "outside PS-104's clock" → "outside PS-106's clock".
- New `:208-209`: one dated line appended, with its blank line, giving the reason and the measurement.
- The section heading (`:197`) carries no number, so I left it unchanged.

**Five code files, one comment each (two in `Holds.tsx`), PS-104 → PS-106:**
- `packages/spine/console/holds.py:289`
- `packages/spine/tests/test_overlay_release.py:1347`
- `packages/spine/triage/handoff.py:891`
- `packages/spine/triage/release.py:140`
- `web/src/console/Holds.tsx:183` and `:497`

That is eleven renamed occurrences: five in the settings file and six comments.

**No red is possible.** No test asserts the number: the one test line that names it (`test_overlay_release.py:1347`) is a comment. So nothing went red and no witness was added.

**`exchange/CHECKER_CHANGES.md`** (+24 −0, append-only): the round-12 note. It carries:
- the reason: AC-10's PS-104 `SEND_UNKNOWN_SECONDS` lands first in the queue, and the renumbering is the hand's under ruling 259, class 7;
- the measurement and every change above;
- that the register's own earlier PS-104 lines (`:963`, `:1169`, `:1229`, `:1235`) stay as written;
- the runs, the doors owed (5040 and 5041 over `07cbe0da2..ef62f2a2f` with the resolution), and the revert.

**Sha16 at the tip:**

| file | sha16 |
|---|---|
| register | a7b38b4342c05d72 |
| settings | cf45198250868b5e |
| `holds.py` | 835c250fb16531c8 |
| `test_overlay_release.py` | 7c7ad2251a57b04a |
| `handoff.py` | e009c53be94774cb |
| `release.py` | 31d56a99999c5e09 |
| `Holds.tsx` | d39eda85a9eda4d2 |

**The unit over `dc0adf8ee` now:** 54 commits (82 over `a2eed0dfb`); `11 files changed, 2472 insertions(+), 36 deletions(-)`. The register addition is 578 lines, the settings addition is 16, and J6's 25 register headings are unchanged.

## 3. Runs
- **Before I read the hold:**
  - `archmap --check`: byte-equal, run after the edits.
  - `npm --prefix web test` (load 4.12): `Test Files  11 passed (11)` / `Tests  389 passed (389)`.
  - `test_overlay_release` (04:27–04:46, load 6.06): `Ran 33 tests in 1109.076s` / `OK`.
  - These ran on the working tree that became the commit, minus the note.
- **After the hold:** no test module, web suite, `npm`, archmap or resolver. Only these:
  - git `merge-tree` previews;
  - small scripts that read and edit texts;
  - main's guard over the texts;
  - `evals/check_landing.py --message` on the filled message: `check_landing_exit=0`.

## 4. The `handoff.py` resolution for doors 5040 and 5041
- **Yes, the renumbering touches it.** One comment line in pass 1c's block changes (`:891`), so the resolved bytes move.
- **The pin is a prediction until I re-run the resolver.** `PIN_HANDOFF` is now e09b151f7f7db6e0bb9f2d76f2da90705a32c065ea563eea49ca6bfa7055b476. I derived it from round 11's resolver output (`47d4173c…`, at `<S>/4956/land/mt/t/packages/spine/triage/handoff.py`) with that single line renamed. The predicted file is `<S>/4956/land/handoff.predicted-r12.py`.
- Doors can read either file now. If the real output differs, the window refuses at `PIN_HANDOFF`.
- **The merge shape is unchanged** (git only, on `sj` with `ef62f2a2f`): four conflicts with `dc0adf8ee` as the merge base (the map, the register, the settings file, `handoff.py`), 12 under the plain merge, and three on the clean-register stand-in.

## 5. The package, re-pinned on the new bytes
Round 11's files are kept in `<S>/4956/land/round11/`.
- **Window** `free-tree-window-j6.sh`: 394db595f7e1a17e018eada7b1a9aa595ee6aa048bc9902d023713b40a1d7b60, 409 lines. The diff from round 11 is 34 lines (`r12/window-r11-to-r12.diff`):
  - `TIP=ef62f2a2f…`;
  - a second input, `MAKER_R12`, which must be exactly `exchange/session-2026-10-11-claude/journeys/M-J6-4956-round12-report.md`; the window carries it, `cmp`s it, guards it and fills its sha16 into the makers README;
  - `N_CARRIED=42` (29 doors, 13 makers);
  - the new pins.
- **Pins:**

| pin | sha256 | note |
|---|---|---|
| `PIN_MSG` | 1567253163441a5ad2d69c237c0fa4c838def32e2d21cb10eebff47e8653b563 | 72 lines |
| `PIN_BANNER` | a01dc6274a098a3dcba50b4756c3eea4cc81d07487d36b405403f9f69a3ac466 | |
| `PIN_LOGENTRY` | 62146f5c0dfa9eafa95f8036808ecf51bce2a1ba8005514ccccd55f963bf139f | |
| `PIN_README_DOORS` | d43d8eff9d0f60d2100f918a0941ff7aada693a778abc00211592449c2cbd554 | |
| `PIN_README_MAKERS` | 32b78bc8be480b9223fc1ffdb6efae1c852b940c03649c074640167394a39694 | |
| `PIN_RESOLVER` | e6c8435a095968ee… | unchanged |
| `PIN_HANDOFF` | e09b151f… | predicted |

- **Texts:**
  - the new tip, 54 and 82 commits, +2,472 −36, register +578, settings +16;
  - the duplicate-number paragraph replaced by the renumbering, with its measurement;
  - "No door has read round 12's commit yet", in the message, banner and entry;
  - the carry: 42 files, 40 reports and two READMEs; the round-11 report is not carried, and the round-12 report is carried by its fixed name;
  - the message no longer prints the `handoff.py` sha;
  - the round-12 runs added.
- **Checks on the texts:**
  - 24 quotes verbatim (`failures []`);
  - the banner wraps cleanly for 7 name lengths (47 lines, longest 78);
  - the entry is 6 lines with no "@";
  - the guard gives `[]` net for all five texts;
  - the GitHub SSH remote's spelling appears 0 times in the texts and in the 38 carried J6 records. The only J6 file that spells it is `M-J6-4956-round11-report.md`, which is not carried.
- **Derived copies, re-made:** the real-run copy (one line differs), the REFUSED-pinned-SAFE copy (one line), and the marker copy (two lines).

## 6. Held until "heavy ok"
1. The stand-in merge re-run: the resolver on `sj` with `ef62f2a2f`, to confirm `PIN_HANDOFF` e09b151f… or re-pin it. The texts no longer carry that sha.
2. The window's dry run on `sj`.
3. The real run into a throwaway. It needs this report saved in H as `M-J6-4956-round12-report.md`, because the window refuses without it.
4. The ten controls and the clean-register proof, on the new window.
5. The module runs on the new merged state, if you want them repeated beyond round 11's. The texts say the stand-in runs are of J6 at `07cbe0da2`.
6. `SUMS-j6.txt`.

## 7. For you
- The texts are true as of now. Once doors 5040 and 5041 sign the round-12 commit and the resolution, the message's door list, the basis's checker sentence, the banner and the entry must name their reports. That needs one more small re-pin.
- Not done: a checker for duplicate PS numbers. It would be a new instrument; I propose it as a follow-up rather than adding it here.

Revert: `git revert ef62f2a2f` (not run).

Tip, not pushed: `ef62f2a2f6538ad237b2e2d2907d3a5cd246541e`
