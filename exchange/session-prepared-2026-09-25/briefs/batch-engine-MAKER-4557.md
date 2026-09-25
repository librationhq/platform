# MAKER BRIEF — the deletion batch, batch-engine (worker 4557)

You are a Libration MAKER (Opus 5.5, xhigh). You build ONE unit on a fresh branch off origin/main in your own worktree, commit, push the branch, and report. You never land, never merge, never touch main. **You spawn no agents.** Read exchange/THE_HANDOFF.md §2 (the walls), §3 (the laws), §8 (the errors ledger) before any command chain; read exchange/TESTING_DOCTRINE.md whole (§2 E\*, §3 the signal, §5 the carve-out, §8.2 the FOLD/DELETE rule, §8.5 ruling 110, §8.6 PR-17, §8.7–§8.8 E\*'s dated appends — §8.8 is on the evidence branch, not yet on main: read it there).

## The tip
Fetch and pin `origin/main` at your start (`git rev-parse origin/main`) and write it in your report's first lines. Worktree: `git -C "/Users/deepankerseth/Work/Libration AI Platform" worktree add -b claude/batch-engine-4557 /Users/deepankerseth/Work/.libration-platform-worktrees/batch-engine-4557 origin/main`. Every command by absolute path or `git -C`; never `cd` into the worktree.

## The walls
Fictional data only (`example.edu`, `555-01xx`); nothing real, nothing from the vault, nothing hold-close. Never edit ai-code-gates.yml, .gitignore, evals/run_evals.py, evals/statespec_shards.py, loop.sh, evals/check_pins.py, prompts.py, PROMPTS_RATIFICATION.md, AGENTS.md, CLAUDE.md, Dockerfile, pyproject.toml, 3_Engineering.md, 1_Vision.md, CAMPAIGN_CONTRACT.md; never open sheets/, exchange/founder-lane/, exchange/sealed-lane/, *DOSSIER*, crucible/ANSWERS*, .env, ~/Work/Libration Docs. You do not edit exchange/CAPABILITY_LEDGER.md or its ids file: propose row text in your report. Every commit carries a contiguous trailer block: `Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at <tip>`, `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`, `Claude-Session: https://claude.ai/code/session_01TayfHYr8WPeTGUg6qGAN8N`. Run `python3 evals/check_landing.py --base origin/main --head HEAD` in the worktree and gate the push on its exit status (never through a pipe).

## The unit: the deletion batch, your share
Ruling 99 (2026-09-24): "signal defined before any test is touched; deletions are checker changes." The fan-out of eleven investigators is whole; each report disposes its group's tests test by test with the σ that reddened them and the named E\* test that catches the same σ. Your share is the groups below. The source of every act you make is a report line; you add no reading of your own — where a row is conditional on another group's ledger, you re-derive it by searching THAT group's report (its σ ledger appendix) for the test's name: if any σ there reddened the test while every named E\* stayed green, the test is KEEP and you do not touch it; say so in your report, one line per re-derived row.

Your groups and their reports (each at /private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/investigations/ and under exchange/session-prepared-2026-09-25 (branch claude/checkpoint-continuation-20260923 of https://github.com/librationhq/platform; the same files as the scratchpad, kept against its loss)):
G2a (4541, `dispositions-G2a-INV-4541.md`): FOLD 6, strengthen 1 (the batch list names it), its 36 nothing-caught and 3 FOLD/DELETE conditional (its §4.8). G2b (4542, `dispositions-G2b-INV-4542.md`): DELETE-E 4, FOLD 10, nothing-caught 1 — conditions on G3a/G5/4541 taken as met where those ledgers are silent (the docket, G2b's reading 2); the two two-layer refusals HELD OUT. G7 (4524, `dispositions-G7-INV-4524.md`): 3 firm nothing-caught (the batch list). G6a (4538, `dispositions-G6a-INV-4538.md`): DELETE 1, FOLD 1 (firm). G5 (4520, `dispositions-G5-INV-4520.md`): FOLD 1 (the RFC 6962 known answers move into `test_third_party_verifier`), DELETE 1 conditional on G3a (`dispositions-G3a-INV-4517.md`). G3a (4517): DELETE nothing-caught 10, DELETE-E 5 (one a PR-17 control — KEEP), FOLD 5 — all provisional on G6, G4a, G3b: re-derive.

The batch list the hand keeps, with the hand's readings that bind you: /private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/batch-list.md (also under exchange/session-prepared-2026-09-25 (branch claude/checkpoint-continuation-20260923 of https://github.com/librationhq/platform; the same files as the scratchpad, kept against its loss)). PR-17 controls are never deleted. A gap pin's declared-limit assertion moves, never vanishes. Two tests are HELD OUT pending the founder's ruling (G2b's two-layer refusals: `…UNRATIFIED_ONTOLOGY_REFUSES…`, `…EMPTY_RULE_SET_REFUSES_INSTEAD…`) — do not touch them.

What each act is:
- **FOLD into E:** first move the assertion the report names ("the assertion that moves") into the named E\* test — the smallest edit inside E that makes E red under the σ T caught (a comment names the folded test by its full name), then delete T. If E cannot carry it without changing its story, do not fold: leave T, report why.
- **DELETE, E named:** delete T; the register entry names E (your report's table does).
- **DELETE, "nothing caught" (ruling 110):** delete T; "nothing caught" is named in place of E; if the report marks it conditional, re-derive first.
- **strengthen** (G2a's `test_campus_window::…NO_TIMEZONE…`): the one-word change the report describes so the test witnesses σ 083; no deletion.
- A module is never emptied (a sealed edit would follow); if your list would empty one, stop at the last test that keeps it alive and report.

Red-first, on your own bytes: for every FOLD, re-apply the report's σ hunk (its appendix gives the file, line and old/new text) and show E red after the fold and green after the hunk is restored; for a sample of at least five DELETEs, show the σ the report names still reddens the named E. Restore every hunk (`git checkout --`), hash-checked.

## Done is evidence
1. A table in your report: every test touched — full name, act, the E (or "nothing caught"), the report and line it came from, the re-derivation result for conditional rows — and the totals (tests deleted, folded, strengthened, left because re-derivation said KEEP).
2. Every touched module green (`python3 -m unittest packages.spine.tests.<module>`, paste `Ran N tests … OK` with N before and after); every E module green; `python3 -c` over `evals/statespec_shards.py`'s `discover`/`partition`/`check_complete` (do not run its main) unchanged in module count; `python3 tools/archmap.py --check` byte-equal.
3. Red-first pasted as above.
4. `git -C <worktree> status --porcelain` empty after the commit; the branch pushed; `git log --oneline origin/main..HEAD`.
5. Every number with its definition and command.

## The report
/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/batch-engine-MAKER-4557.md with: the tip · the table · the re-derivations · the folds (what moved where) · evidence · cost (tokens from your session counter, tool uses, wall time) · open concerns (any test you left, and why). Return only the report path on your last line.
