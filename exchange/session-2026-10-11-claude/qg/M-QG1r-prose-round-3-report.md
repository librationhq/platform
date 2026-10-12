*Saved verbatim by the orchestrating hand from worker 4883's SubagentHandback message (prose round 3; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:35 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed.*

Both corrections are in one comment-only commit on `claude/qg1r-code-4883`, with every old word kept. Worker 4883, 06:34 IST by `date`. Not pushed.

**New tip:** `d466a9d4b952f8b3c8595cbbc22fa8c0f75585d2`, parent `40a26aeed`, ending in the two trailers.

**Numstat:** `8	2	web/src/console/ConsoleShell.tsx`. The 2 removed lines are each comment's last line: the closing `*/}` moved down to the new line, and the words on those lines are unchanged.

**What was added:**
- **Login-seam note (around :829–833).** After the old line I added: "2026-10-11, QG-1r, correcting the line above: every console data read, the rail's send-posture included, refuses without a witnessed session (the OIDC start and callback GETs stay public by RATIFIED_PUBLIC)."
- **The mark's comment (around :199–200).** "His phrase verbatim" stays, and I added: "2026-10-11, QG-1r: for "His phrase verbatim" above, read: the phrase the option he selected carries (§147), as the Ledger's mark does on main."

**Proof and runs:**
- `ConsoleShell.tsx equal with /* */ comments struck: True`
- `test_console_panel_sentences`: `Ran 16 tests in 0.106s` / `OK`
- `npm --prefix web test -- src/console/ConsoleShell.test.tsx`: `Test Files  1 passed (1)` / `Tests  79 passed (79)`
- The 14 postimage digests equal their HEAD blobs (14 of 14).
- No colour words in the added lines.
- `git status --porcelain --ignored` is empty; I removed the `node_modules` link after the run.

**Revert:** `git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/qg1r-code-4883" revert --no-edit d466a9d4b`

Stopping here as you asked; no further rounds unless the hand asks.
