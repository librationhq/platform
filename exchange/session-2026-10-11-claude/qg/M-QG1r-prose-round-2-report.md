*Saved verbatim by the orchestrating hand from worker 4883's SubagentHandback message (prose round 2; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:33 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed.*

The four comment-only corrections are in one commit on `claude/qg1r-code-4883`. No code, test or docket row changed: the guard's syntax tree is identical to its parent's, and the shell file is identical once comments are removed. Worker 4883, 06:32 IST by `date`. Not pushed.

**Commit:** `40a26aeed034b2ad9b657608ca99db77584b44a7`. Its parent is `1a1cbd007`. It ends in the two trailers.
- Numstat: `12	4	packages/spine/tests/test_console_panel_sentences.py`, `3	2	web/src/console/ConsoleShell.tsx`
- The 4 deleted lines in the guard are my own docket comment from `c69bedcaa`, rewrapped after the "His words" change you asked for. No other old words were removed.

**Comment-only proof:**
- `ast.dump equal (guard, parent blob vs edited): True`
- `ConsoleShell.tsx equal with /* */ comments struck: True`

**The diff, every hunk inside a comment:**
- **Guard header, after :25** (`#`): "2026-10-11 · QG-1r: 27 entries — 26 un-ruled plus ruling 147's `DRAFT, not locked`; a twenty-eighth reds."
- **After the bullet holding :109 and :115** (`#`): the same line.
- **After `_scan_pieces`'s docstring** (`#`): "2026-10-11 · QG-1r: the scan reads 111 now (the count control below); the 111th, ruling 147's `DRAFT, not locked`, is matched by SHELL_DOCKET, not by a row."
  - It sits after the docstring, not inside it, because docstrings are in the syntax tree and a docstring edit would break the equality check.
- **The docket entry's comment** (`#`): "His words, not a panel row: §147 says…" now reads "Not a panel row: the option he selected (§147) says…". Nothing calls the docket ruled or his.
- **`ConsoleShell.tsx:196`**, inside the mark's `{/* */}` block: "quiet-note face (`.exportnote`)" now reads "the Ledger mark's `.exportnote` face (console-shell.css:251-255)".
- **`ConsoleShell.tsx:961–962`**, inside the PR-34 note's block: "every console read is gated" now reads "every console data read is gated (the OIDC start and callback GETs stay public by RATIFIED_PUBLIC)".
- **Voice:** the guard's header and bullet are `#` comments, so I wrote those lines in `#`, matching the block around them, not `#:`.
- **Colour words:** none in the added lines.

**Runs at `40a26aeed`:**
- `test_console_panel_sentences`: `Ran 16 tests in 0.101s` / `OK` (scan total 111, docket 27, both unchanged).
- `npm --prefix web test -- src/console/ConsoleShell.test.tsx`: `Test Files  1 passed (1)` / `Tests  79 passed (79)`.
- The 14 postimage digests equal their HEAD blobs (14 of 14).
- `git status --porcelain --ignored` is empty; the `node_modules` link was removed after the run.

**Two more lines of the same kind are still in the shell.** I left both alone because they were outside your set:
- The login-seam note I added (around `ConsoleShell.tsx:818`) says "Every console read, the rail's send-posture included, refuses without a witnessed session". That is the same overclaim door 4913 named at :961, since the OIDC GETs are public.
- The mark's comment says "His phrase verbatim". That is the same point as door 4914's "His words"; `Ledger.tsx` carries the same phrase on main.

Want either corrected in another round?

## Re-drafted CHECKER_CHANGES.md entry (yours to apply)

> **## <next> · 2026-10-11 — QG-1r: ruling 147's mark joins the shell's sentence docket**
> Checker: `packages/spine/tests/test_console_panel_sentences.py`, `c69bedcaa` (comments corrected in `40a26aeed`), on `claude/qg1r-code-4883`.
> - **Change:** `"DRAFT, not locked"` joins `SHELL_DOCKET`. That list holds strings nobody has ruled on; the file says so of every entry. Basis: ruling 147 (`exchange/RULINGS_2026-09-30.md` §147); the option he selected says derived operator screens "land marked 'DRAFT, not locked'". Precedent: the Ledger's identical mark passes only because `Ledger.tsx` is in `UNRULED_SURFACES`, while `ConsoleShell.tsx` is a ruled surface. The docket goes from 26 entries to 27; the count control (`:1283`) goes from 110 to 111, re-measured. No other row changed.
> - **Scope:** the sentence guard does not hold the signed-out-only scope. `web/src/console/ConsoleShell.test.tsx:1381–1414` does: inside the sign-in region when signed out (`:1389`), none when signed in (`:1397`), and with a card only the Ledger's.
> - **Refusal first:** design door 4907, B1 (`exchange/session-2026-10-11-claude/qg/DOOR-QG1r-design.md`); `FAILED (failures=1)` at `5ef842a64`.
> - **Both directions:** a planted 28th sentence fails; removing the mark fails with `111 != 110`.
> - **Doors:** 4913 (ordinary), 4914 (64(b) bypass), 4907 (design re-check).
> - **Revert:** `git revert c69bedcaa` only together with removing every `DRAFT, not locked` from `ConsoleShell.tsx`. That means reverting `b9eb95475` and the mark hunk of `3953e142c`: the hunk, not the commit, which also carries the route guard. The count control (`:1283`) and the staleness check (`:1289–1291`) refuse any other pairing.

The line numbers are measured at `40a26aeed`; this commit's comment lines moved the brief's `:1274` and `:1281` down by 9. Your `:1391–1396` falls inside the witness block at `:1381–1414`.

**New tip:** `40a26aeed034b2ad9b657608ca99db77584b44a7`.

**Revert:** `git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/qg1r-code-4883" revert --no-edit 40a26aeed`
