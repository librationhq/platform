# DOOR 4755 — the ORDINARY door, completing the review of the held per-card verifier fix (the founder's ruling 162), re-cut onto today's `main`

**Read `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/briefs/STANDING-DOOR-BRIEF-r17.md` whole first — it is the other half of this brief and binds you.** Your id is 4755 (scratch `<S>/4755/`; worker id 4755, container `spine-intake-test-pg-4755`). You made none of it.

## The founder's word (C: `exchange/RULINGS_2026-09-30.md`, BATCH 11, ruling 162 and the hand's reading)
"A fresh door that built none of it completes the review on today's main. If it signs SAFE the fix lands first and the new proof work builds on it: one verifier lineage, no rework. If the automatic review refuses the door's tests again, I stop and bring that refusal to you (your ruling 142); nothing is routed around."

## What is judged
Branch `claude/percard-sort-4630-r2`, one commit `1496ba3c` on `origin/main` `aec4670ba83f7613a85f83a33628e2034ffa5c3e` — the hand's plain cherry-pick of maker 4630's commit `4b28f9a3` (clean; six files, +114 −10: `packages/spine/proof/export.py`, `packages/spine/proof/verify.py`, `packages/spine/tests/test_proof_verify.py`, `packages/spine/tests/test_third_party_verifier.py`, `verifier/EXPORT_FORMAT.md`, `verifier/verify_libration_export.py`). Worktree `~/Work/.libration-platform-worktrees/percard-sort-4630-r2` (never run anything from it; make your own detached scratch worktree at `1496ba3c`). Confirm the re-cut is byte-identical in content to `4b28f9a3` (`git diff 4b28f9a3 1496ba3c -- <the six paths>` against the two bases' own diffs) and say whether anything on `main` since `5f149842` touches the six files.

## The record (in C under `exchange/session-prepared-2026-09-25/`; read in this order)
1. `doors/verifier-nesting-DOOR-4628.md` — the door whose advisories A8, A9 and A12 this fix answers (a card's own sort could make a verifier crash with a traceback where it should print one verdict line).
2. `makers/percard-sort-MAKER-4630.md` — the maker's report, a claim; its "F5" (a sequence value that is not a number, such as NaN, where removing the redundant sort is not behaviour-neutral) and its note that F5 is not pinned by a test.
3. `briefs/percard-sort-DOOR-4631.md` and `doors/percard-sort-DOOR-4631.md` — the interrupted door's brief and its partial account ("COULD NOT COMPLETE REQUESTED REVIEW"; what it did establish; its could-not-verify list, which is YOUR charge list).

## Charged — the complete review door 4631 could not finish, each in writing
1. **Red first**, run by you: the maker's new witnesses fail on the base `aec4670b` at their named assertions and pass at `1496ba3c`.
2. **Both sort-restoration sabotages** (restore the second sort in each verifier, one at a time): each reddens its witness.
3. **F5**: the behaviour of both verifiers on a bundle whose sequence value is not a finite integer (NaN, the infinities, a float) at `aec4670b` and at `1496ba3c`, by your own run. The hand's recorded reading was that such a bundle should be UNUSABLE in both verifiers; judge whether the unit may land with F5 as an advisory (door 4631: "Measured F5 is advisory, not a demonstrated blocking behavior/security regression") or whether a cure is owed first — and if owed, state the smallest cure and its witness.
4. **Acceptance does not move for a lawful bundle:** a real export from a fictional campus through the product's own route, with valid local timestamps, verifies GREEN in both verifiers before and after, pinned and unpinned; and every existing refusal suite (`test_proof_verify`, `test_third_party_verifier`, `test_proof_export`, journey 5) passes unchanged in outcome.
5. **The verdict line:** for the bundles door 4628 named, each verifier prints exactly one verdict line (never a traceback) — by your own run in both.
6. **E\* S2** for the verifier witnesses (the doctrine's sabotage over the end-to-end set) as far as your runs reach; say what you did not run.
7. **The dated documentation** (`EXPORT_FORMAT.md`'s new lines): every sentence true of the bytes.
8. **Bound files and ruling 123:** `verifier/verify_libration_export.py` and `packages/spine/tests/test_third_party_verifier.py` are bound in `tools/stranger_sources.json`; this commit changes both, so its landing owes the re-binding (the refusal recorded first; one digest per changed bound file; a second door answering "does this bind unreviewed bytes or weaken the instrument?"). Confirm the refusal today by `tools/stranger.py::check_source` at `1496ba3c` (paste it), and sign — as the ordinary door the ruling's condition 1 requires — the two files' exact bytes at this commit (their sha256).
9. **The ledger:** which row the fix bears on (door 4628's findings; R-S8.tamper names "a card's own sort can still raise … a cure owed") and what the ledger's rules admit once it lands.

## How to test — read this before writing any probe
Every test input you build is **a verification test of our own export format on fictional data**: fictional campuses (`example.edu`), bundles the product exported or the test derived from one by a single named edit, the local test timestamp authority the suite already uses. **If the harness flags or refuses any command or any content of yours, stop that step at once, record the refusal verbatim with what you were doing, say what you therefore could not verify, and do not re-issue it in another form or route around it** (the founder's ruling 142; the interrupted door was stopped this way). A could-not-complete is reported as one, never as SAFE.

Hand back the whole report as text (the harness refuses a report file). Last line exactly `SAFE` or `REFUSED`.
