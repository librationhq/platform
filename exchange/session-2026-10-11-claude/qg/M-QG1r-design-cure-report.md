*Saved verbatim by the orchestrating hand from worker 4883's SubagentHandback message (design-cure round; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:18 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed.*

All four items are done on `claude/qg1r-code-4883`, one commit each, and every requested run is green at the new tip `1a1cbd007d46921bbd051863eebf3e9e1e7ab497`. Not pushed. Worker 4883, 06:06–06:17 IST by `date`.

## Commits (parent `5ef842a64`; each ends in the two trailers)

1. **`b9eb954753d24abb7fd37878d0c090f83d8f553c`** — the DRAFT mark scoped (door A1).
   - Numstat: ConsoleShell.test.tsx 43/0, ConsoleShell.tsx 8/2.
   - The mark leaves the top of the shell, where it showed on every seat state as `.quiet`. It now sits inside the sign-in card as `<p className="exportnote">DRAFT, not locked</p>`. The sign-in card mounts only when `seat.at === 'out'`.
2. **`c69bedcaae3cdd8981ceddfa59424d9eb905599d`** — the sentence guard (B1), a checker change.
   - Numstat: test_console_panel_sentences.py 15/2.
3. **`cb69393f706e2f83ac2ee4278f8d3202108798c4`** — the stale prose (A2).
   - Numstat: ConsoleShell.tsx 36/9, ConsoleShell.test.tsx 4/0. Comments only.
4. **`1a1cbd007d46921bbd051863eebf3e9e1e7ab497`** — the FreezeSwitch note (A4).
   - Numstat: ConsoleShell.tsx 6/0. Comment only.

**sha256 at the tip:**
- `ConsoleShell.tsx` `e51c69bcb7273df47617acaabfb50cc3a9252dce9d28398335a29926cf0d3bf3`
- `ConsoleShell.test.tsx` `e6793360a94e860c41422d6ff581f3e7630e55032171132633e7f07c68b04042`
- `test_console_panel_sentences.py` `c6ec6498e8129a96a465af462720350d4be836c6638d5d6465c93ccea2dde47e`

## Red and green

**Item 1.** I wrote the three witnesses first, pinned the way the Ledger's mark is pinned: exactly one mark inside the sign-in region and not `aria-hidden`; none when signed in; with a card, exactly one, inside the Ledger's form.
- Red against the old shell, `npm --prefix web test -- src/console/ConsoleShell.test.tsx -t 'ruling 147'`: `Tests  3 failed | 76 skipped (79)`
  - "expected false to be true"
  - "expected [ …(1) ] to have a length of +0 but got 1"
  - "expected [ Array(2) ] to have a length of 1 but got 2"
- Green: `Tests  3 passed | 76 skipped (79)`. The whole file: `Test Files  1 passed (1)` / `Tests  79 passed (79)`.

**Item 2.**
- Red at the old tip `5ef842a64`: `Ran 16 tests in 0.098s` / `FAILED (failures=1)`. After item 1, at `b9eb95475`: `Ran 16 tests in 0.098s` / `FAILED (failures=1)`.
- Both say: `ConsoleShell.tsx renders a human-readable string that is in no ratified row FOR THAT SURFACE: 'DRAFT, not locked'`.
- Green: `Ran 16 tests in 0.094s` / `OK`.
- **Measured count:** 32 shell strings and a scan total of 111. That was the same at `5ef842a64` and after each commit. The `SHELL_DOCKET` list goes from 26 entries to 27.
- **It still catches both kinds of mistake.** I checked in scratch copies holding only `packages/spine` and `web/src`; the 3 errors in each run come from the design files left out of the copy.
  - A planted 28th sentence: `FAILED (failures=1, errors=3)`, "…'Fictional planted sentence nobody ruled'".
  - The mark removed: `FAILED (failures=1, errors=3)`, "111 != 110".

**Item 4.** The guard caught my first draft, which wrote the A43 key in its marker form without a cite: `FAILED (failures=1)`, "noseat:freeze is marked and cites NOTHING". I reworded the comment. Green: `Ran 16 tests in 0.101s` / `OK`.

**Final runs at `1a1cbd007`:**

| check | result |
|---|---|
| test_console_panel_sentences | `Ran 16 tests in 0.120s` / `OK` |
| test_console_route_guard | `Ran 21 tests in 0.100s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 37.158s` / `OK` |
| `npm --prefix web test` | `Test Files  11 passed (11)` / `Tests  385 passed (385)`, the earlier 382 plus the 3 new; ConsoleShell 79, Dispatch 26, Ledger 43 |
| `npm --prefix web run build` | exit 0, `✓ built in 108ms` |

## Drafted CHECKER_CHANGES.md entry (for you to apply; I did not edit that file)

> **## <next> · 2026-10-11 — QG-1r: ruling 147's mark joins the shell's sentence docket**
> Checker: `packages/spine/tests/test_console_panel_sentences.py`, commit `c69bedcaa` on `claude/qg1r-code-4883`.
> - **Change:** `"DRAFT, not locked"` is added to `SHELL_DOCKET`. Its basis is ruling 147 (`exchange/RULINGS_2026-09-30.md` §147: derived operator screens "land marked 'DRAFT, not locked'"). The precedent is the Ledger's identical mark, which passes only because `Ledger.tsx` is in `UNRULED_SURFACES`; `ConsoleShell.tsx` is a ruled surface. The docket now has 27 entries, and the count control moves from 110 to 111 (re-measured). No other row changed.
> - **Refusal first:** design door 4907, B1 (`exchange/session-2026-10-11-claude/qg/DOOR-QG1r-design.md`). The hand ran it at `5ef842a64`: `FAILED (failures=1)`.
> - **Both ways:** a planted 28th sentence fails; removing the mark fails with `111 != 110`.
> - **Doors:** <ordinary door>, <bypass door: "does this weaken the instrument?">.
> - **Revert:** `git revert c69bedcaa` together with `b9eb95475`; the guard and the mark go back as a pair.

## Every prose line changed (each line gives the original spot as the door numbered it, then the added text)

Each spot keeps its old words and gains a `2026-10-11, QG-1r:` line.

- **:771 (the rail):** "no longer unconditional. The rail (ThisSeat) mounts only for a signed-in seat, inside SessionRead (ruling 213)."
- **:806–807:** "no read stays open now. Every console read, the rail's send-posture included, refuses without a witnessed session (ruling 213), so a signed-out room shows this sign-in card alone (with a ?card=, LateDisposition's own refusal stands beside it)."
- **:815–816 and :824–826 (Escalations, one note for both):** "this panel mounts only for a signed-in seat (SessionRead, ruling 213): a signed-out browser meets the sign-in card, not the amber admission, and the prop is always a seat here."
- **:840–843 (Quarantine):** "it no longer stands for a signed-out seat; it mounts only for a signed-in seat (SessionRead, ruling 213), so a signed-out browser meets the sign-in card, not the amber admission."
- **:877–878 (Storm):** "it no longer stands for a signed-out seat; the queue read refuses without a witnessed session (ruling 213) and Storm mounts only for a signed-in seat, inside SessionRead."
- **:891–893 (Dispatch):** "it now meets the sign-in card instead; this panel mounts only for a signed-in seat (SessionRead, ruling 213)."
- **:921–922 (Ledger):** "the ledger read is gated (since 2026-08-27, as the note below says) and mounts only for a signed-in seat."
- **:923–926:** "no longer. Queue, notices and send-posture refuse without a witnessed session too (ruling 213); every console read is gated."
- **:944–946 (Holds):** "a signed-out browser now meets the sign-in card, not the amber admission; this panel mounts only for a signed-in seat."
- **:959–960 (ThisSeat):** "the rail's send-posture read is gated too (ruling 213), and ThisSeat mounts only for a signed-in seat."
- **The new mark's own comment:** I added a line saying that with a `?card=`, LateDisposition's refusal also stands beside the sign-in card, and that door A5 leaves that seam to the founder.
- **ConsoleShell.test.tsx:823–824:** "since ruling 213 no calm sentence renders here either. A signed-out seat gets the sign-in card alone: no rail, no freeze box, no protected request and no act, which is what this test asserts."
- **A4, above `if (!seat)` in FreezeSwitch:** a defensive face, kept as ratified at the A43 sitting and unreachable from the shell since QG-1 under ruling 213. ThisSeat is its only caller (FreezeSwitch is not exported) and mounts only for a signed-in seat. It is not dead code and not a live face, and the sentence guard keeps its words pinned.

## Checks, state and what I did not do

- **Bound files and postimage:** `test_console_panel_sentences` and `ConsoleShell` appear 0 times in `tools/stranger_sources.json`. The 14 postimage digests equal their HEAD blobs at `1a1cbd007` (14 of 14).
- **Colour words:** none of CSS's named colour words appear in any added line (grep). `test_console_design` scans these files and is not on my list, so I did not run it; it is worth running.
- **Clean tree:** I removed the `node_modules` symlink, `web/dist` and `tsconfig.tsbuildinfo`. `git status --porcelain --ignored` is empty, and container `spine-intake-test-pg-4883` is gone (count 0).
- **Not done:** A3 (refreshing the shell on a panel's 401) and A5. I did not touch `test_console_route_guard.py`, `exchange/CHECKER_CHANGES.md`, or the old worktree.

**Revert:** `git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/qg1r-code-4883" revert --no-edit b9eb95475^..1a1cbd007`. To drop the whole branch, which is unpushed: `worktree remove` on that path, then `branch -D claude/qg1r-code-4883`.
