*Saved verbatim by the orchestrating hand from worker 4954's SubagentHandback message (round 2; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:10 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 4954, round 2. I am the second door, under ruling 123, on the re-binding of `tools/stranger_sources.json` at `3762bdd41`. The worktree showed 0 porcelain lines before and after; containers matching 4954: `0`.

## The second door's answer

- **The bound bytes were reviewed.** Journey 1 at `3762bdd41` hashes to `361c512a582780acfb86ecea42a23d97ef97a3aab2f8a5d795122eaba3adeb95`. It is byte-identical to `8d3990a42` (`git diff 8d3990a42 3762bdd41` on the file: `0` lines). That is the tip doors 4953 and 4954 judged. Its whole delta from `a2eed0dfb` is six lines:
  - one `held = {...}` line;
  - two existing assertions that now pass `json=held`, expecting exactly the same values;
  - one added assertion, that a bare id gets 404 (`"a bare id sealed the deflection"`).
  4953 lists these line for line (DOOR-J2-a-ordinary.md:85-90). My round 1 attacked the route these lines exercise; I read the six lines themselves only now.
- **The journey did not get weaker.** The bare-id seal that main asserted is now asserted refused. The later checks, `_staged(fire,…)==1` and `("received","contact_attempted")`, are unchanged.
- **One digest per file.** The commit changes one value (1+/1−) and nothing else. The file has 14 entries, the journey-1 key appears once, and a duplicate-key parse reports `False`. The old value `65c7ab56…` is main's hash of this file.
- **`check_source` on the tip:** `check_source OK; files 14`, exit 0.
- **The joint revert** is entry 32's line: "the unit whole, newest first: `git revert` of this records commit, then `b39d25eb1`, `8d3990a42`, `d667a96d9` as landed. Reverting the re-binding alone re-reds `test_stranger` with the 44 refusals above." The maker's report gives the same as `git … revert --no-edit 3762bdd41` (M-J2-round4-entry-report.md:27).

Does the re-binding bind unreviewed bytes or weaken the instrument? NO

## BLOCKING

**None.**

## Advisory

- **A1. I have not reviewed `b39d25eb1`**, the round-3 trigger. It changes neither the bound file nor the sources file; 4953's round 2 covers it.

## Could not verify

- I did not run `test_stranger` or the journey; I ran only `check_source`.

SAFE
