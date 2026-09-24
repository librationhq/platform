# THE ENACTING PACKAGE — 2026-09-24 — for the founder's one commit (ruling 66)

*Prepared by the accountable hand after every piece of work that needs no hand of his
(ruling 87: "bring me your final word on each after doing all the work"). It carries
DRAFTS. He reads, edits in his own words, and commits with his own authorship; the hand
never writes his authorship for him and never edits a sealed file. Nothing in this
directory enacts anything.*

## The final word on each act

1. **The R1/R2 addenda (rulings 66, 67).** *Your step:* run the applier (below), read the
   two hunks (`CAMPAIGN_CONTRACT.md` Amendment 2; `exchange/STANDING_AUTHORITY.md` R2 and
   the 2026-09-24 entries), amend as you wish, commit. Both addenda are the texts answer 30
   approved, verbatim from their headings (the applier refuses unless each file's sha256 is
   the one answer 30's record binds, `c5de9fac…` and `18f25e79…`), each under a dated lead-in
   and followed by a READ WITH note that changes no approved word. The door-identity sentence
   is struck and ruling 13's rule put in its place, disclosed in the R2 lead-in, as you
   ruled (67).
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
   the vault's pin ceremony (`verify-pins.sh`). The word sits outside §22's executable
   blocks, so it moves no seal by itself; `CANON_SECTION22_SHA256` is re-sealed in this same
   commit by act 10 (item 10), for the workflow block.
6. **The co-keeper's seat (answer 36; ruling 87).** *Your step:* the same commit adds one
   paragraph to `1_Vision.md` and one amendment-log line; read them as the keeper and
   write them as you would; `reseat_pins.py` re-seats the Vision pin from your final bytes
   at all seven live sites (`evals/check_pins.py`, `tools/session.py`, the §18 covenant file
   pin row in `3_Engineering.md`, the contract's START MANIFEST row, INITIATE step 1 in
   `AGENTS.md` and `CLAUDE.md`, and `exchange/THE_HANDOFF.md` §9.1). *After the merge:*
   mirror the master Vision and re-pin the master's §18 covenant pin row (E4.1), place the
   declaration in the vault (`VISION-DECLARATION-DRAFT.md` is the hand's draft of it) and run
   the pin ceremony; the witness office attests at its next run (ruling 82).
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
11. **Floors law 4 for Phase 1 (ruling 96).** *Your step:* the same commit appends one dated
   amendment to `exchange/MERGED_FLOORS_PROPOSAL.md`, recorded under its law 7; law 4's words
   are not rewritten and now read with AC-12's "the pinned small box". Read it and write it as
   you would; no floor number changes. `reseat_pins.py` re-seats `FLOORS_SHA256` in
   `evals/check_pins.py` from your final bytes (the floors digest's one live site: the
   contract's START MANIFEST floors row names the constant, not its value) and adds the
   floors line to D-078.

> **Before the vault command:** the vault's own tooling may auto-commit and push its working tree within minutes of a change (the hand's memory of the Docs repository says so; it read no vault path to confirm). `vault-mirror.py` checks everything first and then writes its three files in one pass and commits nothing, but if the vault auto-publishes, its writes stand as soon as they are written: run it only when you are ready, read `git diff -- 1_Truth` at once, and write the declaration yourself at the path it prints (it no longer copies the hand's draft).

## The sequence (about twenty minutes at a terminal)

Your checkout may be busy with the other hand's gate; use a worktree outside every
checkout (ruling 86). `HAND` is this package's directory in the hand's worktree; run the
scripts from `HAND` as set below, not from a copy on `main` (#179 landed an earlier version
there).

    HAND="/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/enacting-2026-09-24"
    cd "/Users/deepankerseth/Work/Libration AI Platform"
    git fetch origin
    git worktree add -b founder/enactment-2026-09-24 \
        "/Users/deepankerseth/Work/.libration-platform-worktrees/founder-enactment-2026-09-24" origin/main
    cd "/Users/deepankerseth/Work/.libration-platform-worktrees/founder-enactment-2026-09-24"

    # 0. act 10, FIRST, on the untouched tree (refuses on a dirty tree or a missing anchor;
    #    touches three files; runs the seal tests and the pin check; ACT-10-SECTION22.md)
    python3 "$HAND/apply_section22.py"   # expect "Ran 12 tests … · OK" and every row ✓

    # 1. Step 1 is gone: the records land on `main` before you cut this branch; if
    #    `git ls-tree origin/main exchange/RULINGS_2026-09-24.md` prints nothing, STOP and tell the hand.
    git ls-tree origin/main exchange/RULINGS_2026-09-24.md
    #    #179 put that file on `main` ending at ruling 91; your commit also rests on rulings
    #    92–93, 96 and 98 (the supervised exception, #204) and the 2026-09-14 records the drafts
    #    cite. Any MISSING line: STOP and tell the hand.
    for r in 93 96 98; do git show origin/main:exchange/RULINGS_2026-09-24.md | grep -q "^## $r " || echo "MISSING ruling $r"; done
    for p in exchange/decision-enactment-2026-09-14/public-selections-preview.md \
        exchange/buildout-sequence-preparation-2026-09-14/{contract,standing}-addendum.md \
        exchange/wording-enactment-2026-09-14/section22-preparation/{README,independent-review-one,independent-review-two}.md
    do git cat-file -e "origin/main:$p" 2>/dev/null || echo "MISSING $p"; done

    # 2. the drafts (refuses on a tree dirty beyond step 0's three files, on an addendum whose
    #    sha256 is not answer 30's, or on a missing anchor; touches six files)
    git stash list >/dev/null; python3 "$HAND/apply_drafts.py"
    git diff            # read every hunk; edit each file in your own words

    # 3. the pins, from your FINAL bytes: the Vision pin at all seven live sites (check_pins.py,
    #    session.py, the §18 covenant row, the contract's manifest row, AGENTS.md and CLAUDE.md,
    #    THE_HANDOFF.md §9.1), CONTRACT_SHA256 after the manifest row, FLOORS_SHA256 (act 11),
    #    and the D-078 append.
    #    Every anchor is counted before it writes; after any later edit, simply run it again.
    python3 "$HAND/reseat_pins.py"
    python3 evals/check_pins.py && python3 -m unittest packages.spine.tests.test_section22_seal
                        # every row ✓; "Ran 12 tests … OK" on your final bytes
    python3 -m unittest packages.spine.tests.test_door_files   # the CLAUDE.md/AGENTS.md mirror holds
    python3 tools/session.py verify | grep ' PIN '
                        # two PASS rows: the Card, and the Vision prefix it now wants; its STATE
                        # rows FAIL in any worktree but your main checkout, on untouched main too
    git diff --stat HEAD  # expect exactly thirteen: CAMPAIGN_CONTRACT.md, exchange/STANDING_AUTHORITY.md,
                        # ARCHITECTURE.md, 3_Engineering.md, 1_Vision.md, evals/check_pins.py,
                        # .github/workflows/ai-code-gates.yml, tools/session.py, AGENTS.md,
                        # CLAUDE.md, exchange/THE_HANDOFF.md, DECISIONS.md,
                        # exchange/MERGED_FLOORS_PROPOSAL.md

    # 4. your commit (edit the message freely; keep the three trailers)
    git add -A
    git commit -F "$HAND/COMMIT-MESSAGE-DRAFT.txt" --edit
    #    in the editor, append the two attribution trailers directly under the Landing-Basis
    #    line, no blank line between; this prints exactly those two lines to copy:
    #    git log -1 --format=%B origin/claude/checkpoint-continuation-20260923 | git interpret-trailers --parse | grep -E '^(Co-Authored-By|Claude-Session):'
    git log -1 --format='%an %ae'     # must name you

    # 5. the pull request; CI (the oracle and the checker) runs on GitHub
    git push -u origin founder/enactment-2026-09-24
    gh pr create --fill --title "the founder's enactment of 2026-09-24"

    # 6. one independent review (ruling 89): tell the hand the PR number; it dispatches a
    #    door of the checking lineage. You merge (sealed files; ruling 20) when CI is green:
    gh pr merge <N> --rebase --delete-branch
    #    then tell the hand the merge sha, and do the vault acts by your hand (items 5, 6, 10):
    #    act 5's word (four → five) in the master's §22 bootstrap sentence; act 6's master
    #    Vision, the master's §18 covenant pin row and the declaration; act 10's §18 seal row
    #    and the master's template block; then `verify-pins.sh`. `vault-mirror.py` does the
    #    Vision, the covenant row and the ceremony's constant and prints act 10's row; it does
    #    not do act 5's word.

## What the hand did and did not do
The hand wrote the drafts and the first two scripts and dry-checked every anchor, read-only,
against `origin/main` at `50e5fd61` (each anchor found exactly once); `main` moved to
`555d21e4` (P0) and touches none of the files the scripts write. A preparer (worker 4433,
Opus 5.5) then wrote act 10's applier and ran the WHOLE sequence — steps 0, 1, 2, 3 — in a
disposable overlay of `555d21e4` outside every checkout (`PREPARER-REPORT-4433.md`): every
anchor applied once, the seal tests `Ran 12 … OK`, every pin row ✓, the drift and Card
guards ✓, the seal `ae2e290f…` equal to the 2026-09-14 derivation; the overlay was removed.
A second preparer (worker 4440, Opus 5.5) cured five defects a sweep then found (acts 1 and 2a
now carry the approved texts verbatim with READ WITH notes; the Vision re-seat reaches all
seven live sites; the two-line trailer command; this README's text; the door's charter in
`ACT-10-SECTION22.md`) and re-ran the whole sequence in a disposable overlay of `main` at
`b3c9bc5a` (`PREPARER-REPORT-4440.md`).
It also found and cured a defect in the sequence (the draft applier refused the tree after
step 1's copied record files), so the sequence as written now runs end to end.
A third preparer (worker 4441, Opus 5.5) added act 11 (ruling 96) and re-ran the whole
sequence in a disposable overlay of `main` at `b3c9bc5a`: thirteen files, every pin row ✓,
the seal tests and `test_door_files` OK, the drift and Card guards ✓, both PIN rows PASS,
and the floors' prior digest `7b3892ba…` left only in history; the overlays were removed.
The hand did not run
the applier anywhere, did not touch any of the files the scripts write in any tree, and wrote nothing
in the vault. The person-data screen, re-run after the records door's refusal of 2026-09-24:
no key, account or domain appears in this package; the commit-message draft carries no
attribution address (you append the two attribution trailers yourself, step 4), so the
repository's own scanner is green on it.

*Note, 2026-09-24 20:36 IST (records door 4515, A3): the "Before the vault command" caution above was written before the vault was measured; `vault-mirror.py` in this package records the measurement of 18:1x IST — nothing in the vault commits or pushes on a write; the only automation is a six-hourly stall checker and the pre-commit pin hook. The vault acts completed at 15246b26; the caution stays as written, superseded by the measurement.*
