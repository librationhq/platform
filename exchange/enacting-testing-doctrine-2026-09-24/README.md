# The founder's act: the testing-doctrine pointer in `AGENTS.md` and `CLAUDE.md` (ruling 99 of 2026-09-24)

`AGENTS.md` and `CLAUDE.md` are in the §22 sealed set; only his commit changes them (ruling 20). This package makes that commit one guarded command.

    cd "<a worktree at current origin/main>"
    python3 "<this package>/apply_pointer.py"     # one paragraph, byte-identical in both files, after "The constitution binds first."; runs the mirror test
    git diff                                        # read the two hunks
    git add AGENTS.md CLAUDE.md
    git commit -F "<this package>/COMMIT-MESSAGE-DRAFT.txt" --cleanup=strip      # his identity; edit freely; keep the trailers
    git push -u origin <branch>; gh pr create --fill; one door; CI green; merge on his word

The two files carry no digest pin; the mirror test (`packages/spine/tests/test_door_files.py`) is the guard, and the deterministic checker requires his dated word in the commit's `Landing-Basis` for a sealed path.
