*Saved verbatim by the orchestrating hand from worker 4907's second SubagentHandback message (the re-check at 1a1cbd007; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:22 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DESIGN DOOR 4907, re-check at `1a1cbd007d46921bbd051863eebf3e9e1e7ab497`

The cure holds, and B1 is lifted: the mark is now only on the signed-out face, it is pinned there, and it is absent from the signed-in console. I read the four commits over `5ef842a64` with `git diff` and `git log`. I exported the tip to my scratch folder and linked the shared `node_modules` entries. Then I re-ran my probe and the two suites, and sabotaged a scratch copy once to see whether the new tests catch a misplaced mark. Nothing was written in the worktree.

## The five questions

**1. Is B1 cured?** Yes.
- **Where the mark is:** the page-level `<div className="quiet" role="note">` is gone. The mark is now `<p className="exportnote">DRAFT, not locked</p>` inside SignIn's card (`ConsoleShell.tsx:186–199`), and SignIn renders only for a signed-out seat.
- **Probe at the tip:**

  | State | What the page shows |
  |---|---|
  | Signed out, no card | the sign-in card alone, mark inside it ("Sign in to the console**DRAFT, not locked**Operator handle…"); no other `role="note"` |
  | Signed out, with a card | the same card, plus LateDisposition's refusal |
  | Signed in, with a card | only the Ledger's mark (inside the `ledgrid` form); none from the shell |

- **Pinned:** three new tests (`ConsoleShell.test.tsx:1374–1413`) check that the mark appears once inside the sign-in region and is not hidden, that the signed-in console shows none, and that a signed-in seat with a card sees only the Ledger's mark.
- **The tests catch a misplaced mark:** in a scratch copy I moved the mark back to page level. All three tests failed (`Tests 3 failed | 76 skipped (79)`, exit 1). I then restored the file (`cmp` printed `restored`).
- **Suites:** at the tip, `ConsoleShell.test.tsx` and `Ledger.test.tsx` passed (`Test Files 2 passed (2)`, `Tests 122 passed (122)`, exit 0).
- **The sentence guard:** `SHELL_DOCKET` now lists the sentence, citing ruling 147, and the count control moves from 110 to 111 (`test_console_panel_sentences.py:972–975`, `:1015–1020`, `:1271–1277`). The guard's own wording says the twenty-eighth string will fail it. This edit changes a checker, as B1's cure (a) said it would, and that is disclosed.

**2. A1, place and class.** Right on both counts.
- **Place:** the mark sits inside the sign-in card, which is the face this change produced. That follows the Ledger's precedent of putting the mark inside the derived control.
- **Class:** `.exportnote` (`console-shell.css:251–255`) is the Ledger's quiet text style: fine size, muted ink, a maximum width. It is not §5.1's `.quiet` button atom (`DESIGN.md:352`). No `.signin p` rule overrides it (`console-shell.css:516–560`).
- **With a card:** exactly one mark appears (the probe and the third test agree).

**3. A2, the eleven corrections.** They are honest and append-only.
- **Append-only:** every removed line is a comment's closing line, put back unchanged with a dated `2026-10-11, QG-1r:` line added. No old wording was deleted. The commit message says there are ten notes covering eleven places (Escalations' two places share one note), plus one note in the test comment (`:825–828`).
- **Honest:** each note matches the code at the tip. Each panel and the rail sit inside `SessionRead` (`:850`, `:874`, `:910`, `:927`, `:990`, `:994`, `:1000`). The note at `:820` mentions LateDisposition, which also matches the probe.
- **One part I did not check:** where a note says the server refuses every read without a session (ruling 213), that is about the server, and the other doors are judging it.

**4. A4, the FreezeSwitch note.** It is right.
- FreezeSwitch has one caller, ThisSeat (`:708`), and ThisSeat mounts only inside `SessionRead` (`:1000–1001`). So `seat` is never null at that point today.
- The ratified marker is still there (`:429`, `A43 noseat:freeze`). The sentence is still checked for presence by the guard (`test_console_panel_sentences.py:397`).
- Calling it "not dead code to delete and not a live face" (`:420–425`) is accurate.

**5. Anything new the cure introduced on the face.** Nothing that blocks. One small gap is A1 below.

**A3 and A5:** I agree with the hand's decision. A3 is disclosed at `:76`, and A5 is now named at `:196–198` and `:826–827`.

## BLOCKING

**None.**

## Advisory

- **A1. The error face carries no mark.**
  - When whoami fails with something other than a 401, the shell now shows only the masthead's "the seat could not be read". QG-1 produced this state too: on main, Storm, CaseRoom and the rail rendered there.
  - The mark lives in SignIn, which does not render on that face, so this face has no mark.
  - Whether the founder's weekly screenshot review should cover this face is his call.
  - Cure, if it is wanted: render the same `.exportnote` under the masthead when the seat cannot be read, plus one test pinning it.
- **A2. Two words in a comment could confuse the next reader.**
  - The comment at `:192` calls the mark's style a "quiet-note face". The next reader could mistake that for the `.quiet` atom the cure moved away from.
  - Cure: say "the Ledger mark's `.exportnote` face" and drop "quiet". This is about the comment only; what renders is unaffected.

## Could not verify

- **The Python guards:** I did not run `test_console_panel_sentences` or `test_console_design`. That they pass rests on the hand's run ("both OK") and the maker's commit message (`Ran 16 tests … OK`), not on mine.
- **Visual check:** jsdom does no layout, so I judged the mark's weight from the CSS. I did not see it in a browser.
- **The server:** I did not judge the server's 401 wording or how ruling 213 gates the reads.
- **Out of scope:** the other files outside the shell, the test and the guard.

SAFE
