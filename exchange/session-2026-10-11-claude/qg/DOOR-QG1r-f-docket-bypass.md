*Saved verbatim by the orchestrating hand from worker 4914's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:26 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR 4914 — ruling 64(b) third vantage: `test_console_panel_sentences.py`, QG-1r (`c69bedcaa`)

**Subject pinned.** The BEFORE blob is `9a610b077…`, the same at `b9eb95475`, at main `a2eed0dfb` and at `5ef842a64`. The AFTER blob is `d5f8cac17…`, the same at `c69bedcaa` and at the tip `1a1cbd007`, and its sha256 is `c6ec6498e812…` (the file as exported). `git diff --stat` shows `15 insertions(+), 2 deletions(-)`. I ran everything on a `git archive` export of `1a1cbd007` under `scratchpad/4914/after` with the walled paths removed unopened, plus minimal trees built from it (`runs/`), always with `PYTHONDONTWRITEBYTECODE=1 python3 -B -I`. The subject worktree has an empty `git status --porcelain` and 0 `__pycache__` directories.

## Mandate answers

**1. Every check, before and after.** There are 16 tests both times (4+1+2+9 across the four classes). Every helper the tests reach is unchanged by the diff: `flat`, `source`, `rendered_source`, `markers`/`markers_in`, `every_marker`, `marked_keys`, `design_row` (its `assert len(rows)==1`, :759), `human_strings`/`rendered`/`_arrow_block`, `_scan_pieces`, `surface_fragments`, `console_surfaces`, `ruled_surfaces`.

| # | test (line) | what is scanned → against what → what refuses | status |
|---|---|---|---|
| 1 | IN_ITS_FILE :1032 | TABLE fragments → `rendered_source(file)`; missing fragment; floor ≥87 | unchanged |
| 2 | carries_ITS_MARKER :1051 | TABLE keys → markers in file | unchanged |
| 3 | SITS_AT :1063 | every marker → fragment within `_NEAR`=12 | unchanged |
| 4 | NEVER_HEARD_OF :1091 | marker keys ⊆ TABLE | unchanged |
| 5 | ONE_OF_TWO_SHAPES :1105 | cites → `_CITE`, residue only `_RESIDUE` | unchanged |
| 6 | L_cite :1129 | L-cites → candidate HTML line; floor ≥14 | unchanged |
| 7 | RECORDED_IN_HIS_REGISTER :1163 | per sitting, cited == listed in DESIGN.md §11 | unchanged |
| 8 | NO_UNRATIFIED_SENTENCE :1220 | `human_strings` on ruled surfaces → that surface's fragments, by equality; shell strings may pass through `SHELL_DOCKET` (:1246); count ==111 (was 110); docket ⊆ the shell's strings (:1281) | **changed**: admits one more exact string on `ConsoleShell.tsx` only; count re-pinned; the staleness sub-check now also holds the new entry |
| 9 | RULED_or_DOCKETED :1288 | census of derived surfaces | unchanged |
| 10 | LateDisposition :1317 | exact pinned tuple | unchanged |
| 11–16 | sabotages :1325 :1336 :1347 :1360 :1378 :1393 | plant → scan or markers must see it | unchanged |

Loading both modules: `TABLE`, `UNRULED_SURFACES`, `LATE_DISPOSITION_PENDING` and `SITTINGS` are equal (all `True`). All 15 regexes are identical in pattern and flags, and `_NEAR` is 12 in both. The docket goes from 26 to 27; `added ['DRAFT, not locked']`, `removed []`. Nothing weakened; nothing new.

**2. The docket row.** Its form matches the docket's own form. Docket rows are bare exact strings under a `#` comment that names the group's basis, and the new row follows the banner's precedent (:1010, "E15.1's own sentence, not a panel row"). Keys, cites and markers belong to `TABLE` and to the surfaces. The row correctly carries no A43/A44 marker: tooth 4 (:1091) and tooth 3 (:1163) would refuse a key that is not in `TABLE` or not in the register. The shell's `RULING 147` comment (`ConsoleShell.tsx:190–198`) does not trip `_MARK`, and the guard is green.

*Does a hand extending this list weaken what it means? The rule I apply, and my answer.* The brief's premise that the docket is "the shell's ratified sentence list", with membership his by A43/A44, does not match the files:
- The file says "NONE OF THEM IS RULED AND THIS FILE DOES NOT PRETEND OTHERWISE — an exemption is not a cite" (:967–968).
- The docket was born in `7324642a4` (#20) on 2026-08-21, after A44 (2026-08-16). At birth it equals main's (26, `equal True`).
- A44's register row records "`ConsoleShell.tsx` was deliberately NOT widened into" (`DESIGN.md:940`).
- What he ratified is the four teeth (`DESIGN.md:939`) and `TABLE`'s sentences. Both are unchanged here, and tooth 7 still holds cited == listed.

Under ruling 64 (`RULINGS_2026-09-24.md:78–90`), instrument changes land by the hand under a third door, a register, a revert path and his digest. His reserved set is the §22 blocks, the Card, the Vision, the manifest, `check_pins.py` and branch protection. This file is not in `SEALED` (`tools/session.py:108–121`). So this is the hand's change, reported to him in the digest. It is not his act, and it claims none of his authority.

Ruling 147's selected option says derived operator screens "land marked 'DRAFT, not locked'" (`RULINGS_2026-09-30.md:176`). Whether this face is "derived" is the hand's reading under 147. His act is the weekly lock or strike. When he acts, the row must leave with the mark, and the guard enforces that (run V3 below).

**3. The count, re-measured.** The scan finds CaseRoom 41 + ConsoleShell 32 + Escalations 18 + Quarantine 20 = **111**, with 1 occurrence of the mark on the shell. It is checked both ways:
- V2, a planted 28th sentence on the shell → `FAILED (failures=1)`, "…'Fictional planted sentence nobody ruled'".
- V3, the mark removed → `AssertionError: 111 != 110`.
- V4, the mark reworded → red on `'DRAFT, not locked yet'`.
- V5, the mark duplicated → `111 != 112`.
- V0, the BEFORE guard on the tip tree → red on `'DRAFT, not locked'`.
- V1, the AFTER guard → `Ran 16 tests … OK`, exit 0.

The count's definition (:1265–1273) names what it counts: occurrences, not distinct strings, of human-readable strings across the ruled surfaces, with the per-surface split and "the shell's 32nd string".

**4. Bypass hunt.** The docket is consulted only when `where == SHELL` (:1246, unchanged). I appended the mark to each other surface as an arrow component:

| surface | AFTER guard | BEFORE guard (mark removed from shell) |
|---|---|---|
| Quarantine (also planted in-render), CaseRoom, Escalations | red, naming the surface | Quarantine red (only Quarantine re-run this way) |
| Dispatch, Holds, Storm, Entry, Ledger | OK | OK |
| LateDisposition | red (pending tuple) | red |

The unruled-surface escape is pre-existing and stated in the file (:157–165), not gained. The maker's Ledger precedent holds (`Ledger.tsx:363`, which is in `UNRULED_SURFACES` at :182). Inside the shell the docket is file-scoped, as all 26 earlier entries are; see A3.

**5. Shape.** The 17 lines are:
- :972–975, 4 added comment lines;
- :1015–1020, 5 added comment lines and 1 entry;
- :1271–1273, 3 added comment lines;
- :1275–1276, 2 lines replaced (`110`→`111` in the literal and in the message's "it reads 110").

4+6+3+2 = 15 added; 2 removed. No row is removed, no regex changed, `UNRULED_SURFACES` is unchanged, and the messages are unchanged apart from that one number.

## BLOCKING

**None.**

## Advisory

- **A1. The drafted register entry's revert path is wrong.**
  - "`git revert c69bedcaa` together with `b9eb95475`; the guard and the mark go back as a pair" does not take the mark away. It returns the shell to `5ef842a64`, where the mark stands unscoped (`5ef842a64:web/src/console/ConsoleShell.tsx:744`, `<div className="quiet" role="note">DRAFT, not locked</div>`; it came in with `3953e142c`), under the BEFORE guard (same blob) → red. That is the maker's own Item 2 red at `5ef842a64`. The maker's whole-branch revert has the same property.
  - It fails safe, because the gate reds.
  - Cure: the Revert line reads "`git revert c69bedcaa` only together with removing every `DRAFT, not locked` from `ConsoleShell.tsx`: revert `b9eb95475` and the mark hunk of `3953e142c` (the hunk, not the commit, which also carries the route guard); the count control (:1274) and the staleness check (:1281) refuse any other pairing."
- **A2. Stale counts left in the same file.**
  - :25 says "a twenty-seventh sentence on that surface reds".
  - :109 and :115 say "26 UN-RULED strings" and "26 exact strings".
  - :940 says "every one of the 110 scanned strings". The docketed shell strings were never pieces of a fragment, which was already imprecise before this change.
  - Cure: add a dated line under each, as at :972. "2026-10-11 · QG-1r: 27 entries — 26 un-ruled plus ruling 147's `DRAFT, not locked`; a twenty-eighth reds" for :25, :109 and :115, and "111" at :940.
- **A3. The signed-out-only scope is not this guard's work.**
  - Moving the mark beside the SANDBOX banner (every face) → `OK`. Turning it into an `aria-label` → `OK`. Only a second copy reds, through the count.
  - The scope rests on `web/src/console/ConsoleShell.test.tsx:1391–1396` ("carries none of the shell's own on the signed-in console").
  - Cure: the register entry names that test as the scope's guard. No code change.
- **A4. The record must not call the docket his.**
  - Do not write in the register or the digest that `SHELL_DOCKET` is founder-ratified (answer 2).
  - The guard's "His words" (:1016) is better as "the option he selected says". The phrase is offered text (`RULINGS_2026-09-30.md:176`), which :193 records as his ruling.

## Could not verify

- I did not run `ConsoleShell.test.tsx` or any npm command; the brief did not name them. A3's reliance on that test is read, not run.
- I did not run `test_console_design`, the gate, the full oracle or CI.
- I did not run the guard at `5ef842a64`. A1's red there follows from the blob identity and the mark at :744, plus the maker's report, not from a run of mine.
- The docket's membership history between birth and main: I compared the two ends only (equal).
- Whether the signed-out face is a "derived operator screen" under ruling 147 is a product reading and not this door's to make.

SAFE
