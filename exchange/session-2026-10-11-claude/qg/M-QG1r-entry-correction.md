*Saved verbatim by the orchestrating hand from worker 4969's round-2 SubagentHandback message (M-QG1r entry correction on doors 4984/4985; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:27 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4969, round 2 of the QG-1r records. Entry 32 and PS-106 are corrected in one new commit on `claude/qg1r-code-4883`. Nothing pushed or fetched; finished 16:20 IST by `date`.

**Commit** `1425c79a0b8181a2769b186248b85779c1fbe239` (parent `b3d9bf33b`), "Correct entry 32 on the reading of doors 4984 and 4985 (QG-1r)". `interpret-trailers --parse` reads both trailers.
- Numstat: `10 7 exchange/CHECKER_CHANGES.md` and `1 1 exchange/PROVISIONAL_SETTINGS.md`.
- Neither file has landed, so I corrected them in place. The first wording stays in `b3d9bf33b` and `22e94a80d`, and the commit message says so.

**Corrections, each checked against the tip's bytes**
- **4984 A1, the no-door line.** It now names `248571be4`, `5ef842a64`, `40a26aeed` and `d466a9d4b`, and also this correction commit.
  - Check: no door file names these commits as judged.
  - `248571be4` (HANDOFF +9) was the subject of door 4907's round 1, but that round judged only the two shell files (`DOOR-QG1r-design.md:5`).
  - `5ef842a64` (route guard +6 −2): door 4907 says "I did not judge HEAD `5ef842a64`." (`:121`).
  - `40a26aeed` and `d466a9d4b` appear only in the records doors' text. Door 4984 confirmed the syntax trees are equal (`DOOR-QG1r-records-a.md:26`).
  - I added rows for doors 4984 (ordinary, SAFE) and 4985 (ruling 123's second door, NO, SAFE). A 64(b) door on this entry is still not on record.
  - Condition 2 now cites door 4985's NO on `e3d5fe508` (`:54`, `:63`).
  - The "Cured since" line adds door 4900's A2 in part (the route guard's `:15` and `:143`, cured by `5ef842a64`) and door 4903's A1 (cured by `248571be4`).
- **4984 A2, the heading.** It now reads "every console data read requires".
  - Check: the OIDC start (`session.py:729`) and callback (`:779`) GETs have no `require_operator`. They are listed in `RATIFIED_PUBLIC` at `test_console_route_guard.py:104` and `:107`, and pinned at `:588–589`. Login and logout are POSTs (`:632`, `:864`).
  - The "Why" bullet cites these lines.
- **4984 A3, PS-106.** It now reads: "read by `mint_token` (`:316`) into `exp`, which `require_operator` (`:533`) enforces through `_verify_token` (`:347–348`, called at `:549`), and by the cookie's `max_age` (`:628`)".
  - **The door's `:351–352` is wrong.** At the tip the `exp` check is `:347–348` (`grep -n`), so I wrote the measured lines.
- **4984 A4, the docket revert.** The entry now says "now with `40a26aeed` reverted first".
  - I drove it in a sparse scratch clone at `b3d9bf33b`, with the walled paths never checked out. The clone was made from the local worktree path, not the network, and has been deleted.
  - Alone, `git revert c69bedcaa` exits 1 with `CONFLICT (content): Merge conflict in packages/spine/tests/test_console_panel_sentences.py`.
  - Reverting `40a26aeed` first exits 0 (`2 files changed, 6 insertions(+), 15 deletions(-)`). Then `c69bedcaa` exits 0 (`1 file changed, 2 insertions(+), 15 deletions(-)`). The guard file then equals its `b9eb95475` blob (`git diff --quiet` exit 0).
  - With the mark still rendered, the guard reds: `Ran 16 tests in 0.099s` / `FAILED (failures=1)` on `'DRAFT, not locked'`. So reverting the docket row still only works paired with removing the mark.
- **4984 A5 and 4985 A1, the struck range.** The entry never quoted `e3d5fe508^..b3d9bf33b`. It now carries one sentence striking that range from my handback (`M-QG1r-entry-rebindings-report.md:48`): it leaves the same 44 `source differs` errors as reverting `e3d5fe508` alone (4985 `:36–37`; 4984 A5 `:51`).
  - **Do not use the revert line in my round-1 report.** Only the whole-unit line stands, which door 4985 drove to `OK` (`:38`).
  - That line's endpoint now reads `<the branch's last commit>`.
- **4984 A6.** One line names `OIDC_FLOW_TTL_SECONDS = 600` (`session.py:218`) as the hand's ruling-209 debt, not this unit's.
- **4985 A2.** The unbound-import bullet stays and now also cites door 4985's A2 (`:49`).

**Person-data scan:** `non_fictional_pii` over the 11 added lines finds 0 hits. No account paths in the added lines.

**Runs at `1425c79a0`**, one module per call, `SPINE_TEST_WORKER=4969`:
- `test_stranger`: exit 0, `Ran 34 tests in 5.150s` / `OK`
- `test_console_route_guard`: exit 0, `Ran 21 tests in 0.096s` / `OK`
- `test_suite_integrity`: exit 0, `Ran 6 tests in 40.951s` / `OK`

**End state:** `git status --porcelain --ignored` prints 0 lines, there are 0 containers for 4969, and the scratch clone is removed.

**Revert this commit:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/qg1r-code-4883 revert --no-edit 1425c79a0`. That restores the first wording. For the whole unit, use only the entry's line: `git revert --no-edit 1624cb220^..1425c79a0`.

Branch sha: `1425c79a0b8181a2769b186248b85779c1fbe239` (local, not pushed)
