# THE ENACTING PACKAGE — 2026-09-24 — for the founder's one commit (ruling 66)

*Prepared by the accountable hand after every piece of work that needs no hand of his
(ruling 87: "bring me your final word on each after doing all the work"). It carries
DRAFTS. He reads, edits in his own words, and commits with his own authorship; the hand
never writes his authorship for him and never edits a sealed file. Nothing in this
directory enacts anything.*

## The final word on each act

1. **The R1/R2 addenda (rulings 66, 67).** *Your step:* run the applier (below), read the
   two hunks (`CAMPAIGN_CONTRACT.md` Amendment 2; `exchange/STANDING_AUTHORITY.md` R2 and
   the 2026-09-24 entries), amend as you wish, commit. The door-identity sentence is
   struck and disclosed in the R2 entry, as you ruled (67).
2. **§AMENDMENT and the authority test (ruling 66).** *Your step:* the same commit; the
   drafts are in the same file. After it, your selection in session enacts.
3. **The 4 s → 6.0 s seed (ruling 72; ruling 26 item 4 of 2026-09-03).** *Your step:* the
   same commit; one line in `ARCHITECTURE.md`.
4. **Lock 1's words (ruling 77).** *Your step:* the same commit; read the new lock-1
   sentence and the AS BUILT note in `ARCHITECTURE.md` §5.6 and change any word. After it
   lands, the hand puts AC-2's type check on the send path as engineering.
5. **The five files (ruling 87; FORK_SECTION22_2026-09-05).** *Your step:* the same commit
   changes one word in sealed `3_Engineering.md` (four → five). Verify it yourself with
   the anchored form of the fork's command: `grep -oE '^<!-- EXECUTABLE: \S+ BEGIN -->$'
   3_Engineering.md | sed 's/<!-- EXECUTABLE: //; s/ BEGIN -->//' | sort` prints exactly the
   five paths (the unanchored form also prints two regex fragments quoted inside the canon). *After the
   merge:* mirror the same word into the vault master's copy by your hand (E4.1), and run
   the vault's pin ceremony (`verify-pins.sh`). §22's executable blocks are unchanged, so
   `CANON_SECTION22_SHA256` is NOT re-seated (the fork's own finding).
6. **The co-keeper's seat (answer 36; ruling 87).** *Your step:* the same commit adds one
   paragraph to `1_Vision.md` and one amendment-log line; read them as the keeper and
   write them as you would; `reseat_pins.py` re-seats `VISION_SHA256` from your final
   bytes. *After the merge:* place the declaration in the vault
   (`VISION-DECLARATION-DRAFT.md` is the hand's draft of it) and run the pin ceremony; the
   witness office attests at its next run (ruling 82).
7. **The pii-report-gap rule (ruling 87).** *No step:* standing by your selection; it is
   recorded in the STANDING_AUTHORITY entries this commit carries.
8. **The vault's owed rows.** *No step today*, as you chose.
9. **The SES test-mail domain (ruling 85).** *Your steps:* `SES-STEPS.md`, on your own
   accounts, this week; then tell the hand only "the SES domain is verified".
10. **The §22 workflow seal (rulings 70, 92, 93).** *Your step:* the same commit, run FIRST
   (step 0 below): `apply_section22.py` applies the preparation of 2026-09-14 (the six
   oracle shards gain Node 22 and `npm ci` in `web/`; §22's workflow block and §18's row in
   `3_Engineering.md`; the two seal constants in `evals/check_pins.py`) and runs the seal
   tests and the pin check itself. Read `ACT-10-SECTION22.md` and the three hunks; write the
   §18 row and the history entry as you would. *After the merge:* mirror the §18 row and the
   master's template block into the vault by your hand (E4.1), run `verify-pins.sh`; the
   witness office attests at its next run (ruling 82).

## The sequence (about twenty minutes at a terminal)

Your checkout may be busy with the other hand's gate; use a worktree outside every
checkout (ruling 86). `HAND` is this package's directory on the hand's branch; if the
records landing has already merged, the same files are on `main`.

    HAND="/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/enacting-2026-09-24"
    cd "/Users/deepankerseth/Work/Libration AI Platform"
    git fetch origin
    git worktree add -b founder/enactment-2026-09-24 \
        "/Users/deepankerseth/Work/.libration-platform-worktrees/founder-enactment-2026-09-24" origin/main
    cd "/Users/deepankerseth/Work/.libration-platform-worktrees/founder-enactment-2026-09-24"

    # 0. act 10, FIRST, on the untouched tree (refuses on a dirty tree or a missing anchor;
    #    touches three files; runs the seal tests and the pin check; ACT-10-SECTION22.md)
    python3 "$HAND/apply_section22.py"   # expect "Ran 12 tests … · OK" and every row ✓

    # 1. the basis must be retrievable at your commit (rule 38): if the records landing is
    #    not on main yet, carry the two record files in this commit
    git ls-tree origin/main exchange/RULINGS_2026-09-24.md | grep -q . || \
      git checkout origin/claude/checkpoint-continuation-20260923 -- \
        exchange/RULINGS_2026-09-24.md exchange/SEATED_SENTENCES_2026-09-24.md

    # 2. the drafts (refuses on a tree dirty beyond steps 0 and 1, or a missing anchor;
    #    touches five files)
    git stash list >/dev/null; python3 "$HAND/apply_drafts.py"
    git diff            # read every hunk; edit each file in your own words

    # 3. the pins, from your FINAL bytes (evals/check_pins.py and tools/session.py's
    #    VISION_SHA_PREFIX, so `session.py verify` stays green), and the D-078 append
    python3 "$HAND/reseat_pins.py"
    python3 evals/check_pins.py && python3 -m unittest packages.spine.tests.test_section22_seal
                        # every row ✓; "Ran 12 tests … OK" on your final bytes
    git diff --stat HEAD  # expect: CAMPAIGN_CONTRACT.md, exchange/STANDING_AUTHORITY.md,
                        # ARCHITECTURE.md, 3_Engineering.md, 1_Vision.md, evals/check_pins.py,
                        # .github/workflows/ai-code-gates.yml, tools/session.py,
                        # DECISIONS.md (+ the two record files if step 1 copied them)

    # 4. your commit (edit the message freely; keep the three trailers)
    git add -A
    git commit -F "$HAND/COMMIT-MESSAGE-DRAFT.txt" --edit
    #    in the editor, append the two attribution trailers exactly as every commit carries
    #    them, directly under the Landing-Basis line (git log -1 --format=%B origin/main | tail -2)
    git log -1 --format='%an %ae'     # must name you

    # 5. the pull request; CI (the oracle and the checker) runs on GitHub
    git push -u origin founder/enactment-2026-09-24
    gh pr create --fill --title "the founder's enactment of 2026-09-24"

    # 6. one independent review (ruling 89): tell the hand the PR number; it dispatches a
    #    door of the checking lineage. You merge (sealed files; ruling 20) when CI is green:
    gh pr merge <N> --rebase --delete-branch
    #    then tell the hand the merge sha, and do the two vault acts (items 5 and 6 above).

## What the hand did and did not do
The hand wrote the drafts and the first two scripts and dry-checked every anchor, read-only,
against `origin/main` at `50e5fd61` (each anchor found exactly once); `main` moved to
`555d21e4` (P0) and touches none of the files the scripts write. A preparer (worker 4433,
Opus 5.5) then wrote act 10's applier and ran the WHOLE sequence — steps 0, 1, 2, 3 — in a
disposable overlay of `555d21e4` outside every checkout (`PREPARER-REPORT-4433.md`): every
anchor applied once, the seal tests `Ran 12 … OK`, every pin row ✓, the drift and Card
guards ✓, the seal `ae2e290f…` equal to the 2026-09-14 derivation; the overlay was removed.
It also found and cured a defect in the sequence (the draft applier refused the tree after
step 1's copied record files), so the sequence as written now runs end to end. The hand did not run
the applier anywhere, did not touch any of the five files in any tree, and wrote nothing
in the vault. The person-data screen, re-run after the records door's refusal of 2026-09-24:
no key, account or domain appears in this package; the commit-message draft carries no
attribution address (you append the two attribution trailers yourself, step 4), so the
repository's own scanner is green on it.
