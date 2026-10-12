*Saved verbatim by the orchestrating hand from worker 4969's SubagentHandback message (; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:14 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4969, QG-1r records round. Local only: nothing pushed or fetched; no `tools/session.py`, no `land.sh`. Built on `d466a9d4b`; the tree was clean beforehand (0 porcelain lines). Finished 15:12 IST by `date`.

**Commits**
1. `e3d5fe508`: `2 2 tools/stranger_sources.json`
2. `22e94a80d`: `10 0 exchange/PROVISIONAL_SETTINGS.md`
3. `b3d9bf33b`: `57 0 exchange/CHECKER_CHANGES.md`

On all three, `interpret-trailers --parse` reads both trailers.

**Digests compared** (sha256 of the `git show d466a9d4b:` blobs, which equal the files on disk)
- Journey 1: `65c7ab56…` → `56ab5b5eb6553316c959a7f32b77c1c8c95e1f5677fefb21c8121fa112866c10`
- Journey 3: `6a16e7bf…` → `82588d5132deb48fc23e0b39004250e25bf9a4e45c2052651bce0d2d9fa7edd9`
- These match door 4902's `56ab5b5e…` and `82588d51…` (`DOOR-QG1r-c-ruling123.md:48–49`). The other 12 digests did not move.
- Both journeys are byte-equal to door 4902's tip `b6b0eef4f` (`git diff --quiet` exit 0).
- The edited file is byte-equal to `REGISTER-POSTIMAGE.json` (`cmp` exit 0, sha256 `74d8b039…`).

**The guard's answer on the re-bindings.** There was no refusal. Both Edit calls returned: "The file /Users/deepankerseth/Work/.libration-platform-worktrees/qg1r-code-4883/tools/stranger_sources.json has been updated successfully. (file state is current in your context — no need to Read it back)"

**test_stranger:** exit 0, `Ran 34 tests in 4.914s` / `OK`. Re-run at `b3d9bf33b`: `Ran 34 tests in 4.945s` / `OK`.

**PROVISIONAL rows** (`exchange/PROVISIONAL_SETTINGS.md:195–203`). QG-1r adds no new number. It carries the census limits PS-88 and PS-89, which were registered against `9af00f684`, a commit not on main. It also carries the session clock from PS-21. The rows are verbatim at lines 201–203:

- `| PS-104 (carries PS-88) | census maximum 10,000 route occurrences/yielded children within one traversal, unchanged from PS-88 | `occurrence_limit` at `packages/spine/tests/test_console_route_guard.py:203` @ `d466a9d4b`, introduced by `3953e142c` (the re-cut of `9af00f684`) and marked "provisional metadata limits" at `:199-201`; exhaustion appends an unknown with location None, which refuses a green census; witness `test_QG_F1_visit_exhaustion_stops_enumeration_and_REFUSES_partial_rows` (`:716`) | As PS-88: an app whose real route occurrences approach the limit, or a door's adequacy finding, revises it by an appended entry; never a silent increase |`
- `| PS-105 (carries PS-89) | census maximum 256 ancestry levels, branch-local, unchanged from PS-89 | `depth_limit`, same line and commit as PS-104; depth exhaustion appends an unknown with location None; witness `test_QG_F2_depth_exhaustion_REFUSES_without_silent_truncation` (`:735`) | As PS-89: concrete nesting deeper than the limit, or a door's coverage finding, revises it by an appended entry |`
- `| PS-106 (carries PS-21's `SESSION_TTL 12 h`) | `SESSION_TTL_SECONDS = 12 * 3600` (43,200 s), the operator session's life, unchanged | `packages/spine/api/session.py:208` @ `d466a9d4b`, read by `require_operator` (`:533`); since QG-1r the four console data reads refuse a session older than it (ruling 213); witnesses `qg_refusal_matrix`'s expired case (`packages/spine/tests/test_session.py:72-73`) and the token-life assertion (`:593`) | His strike, or a real campus's value set with its staff at seating (ruling 209); a change moves the witnesses' expired case with it |`

**Module runs at `b3d9bf33b`** (one process each, `SPINE_TEST_WORKER=4969`)
- `test_console_route_guard`: exit 0, `Ran 21 tests in 0.106s` / `OK`
- `test_console_panel_sentences`: exit 0, `Ran 16 tests in 0.107s` / `OK`
- `test_suite_integrity`: exit 0, `Ran 6 tests in 39.103s` / `OK`
- `archmap --check`: exit 0, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`

**Register entry** (`CHECKER_CHANGES.md:727`)
- Heading: `## 32 · 2026-10-11 — every console read requires a witnessed session: the route census's open list is emptied, the session matrix and journeys 1 and 3 witness the four guarded reads, the named replay re-binds journeys 1 and 3, and ruling 147's mark joins the shell's sentence docket (QG-1r; rulings 64, 89, 123, 147, 213 and 235)`
- Doors lines (`:759–768`), verbatim apart from the dropped citations: `4895 · disclosure · d87ac506f, the first cut · REFUSED`; `4900 · ordinary · b6b0eef4f · SAFE`; `4901 · ruling 64(b) bypass · b6b0eef4f · SAFE`; `4902 · ruling 123's second door · b6b0eef4f · NO; SAFE`; `4903 · re-cut delta · 09b93092b · SAFE`; `4907 · design, round 1 · 248571be4 · REFUSED; round 2 · 1a1cbd007 · SAFE`; `4913 · ordinary on the design cure · 1a1cbd007 · SAFE`; `4914 · ruling 64(b) bypass on the sentence guard · c69bedcaa at tip 1a1cbd007 · SAFE`; `No door on record for 40a26aeed and d466a9d4b … or for this records round`.

**Not done, and things you should know**
- `OIDC_FLOW_TTL_SECONDS = 600` (`session.py:218`) is unregistered on main. I did not add a row for it: QG-1r neither changes it nor reads it.
- The cited door reports are not on main or on this branch. The entry says so.
- The number 32 is provisional; the heading's note says how a landing renumbers it.
- Slips:
  - Two `cd`s in command chains. Both took effect: one was the first test_stranger run, the other a read-only grep.
  - One `git show` printed a commit author's identity to my console. It is in no record.
- The tree is clean (0 lines with `--ignored`) and container count for 4969 is 0.

**Revert:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/qg1r-code-4883 revert --no-edit e3d5fe508^..b3d9bf33b`. Never revert `e3d5fe508` alone: it brings back the state doors 4900 and 4902 measured, `FAILED (errors=44)`.

Branch sha: `b3d9bf33b54f12624cd7599ed58a59cb8f358462` (local `claude/qg1r-code-4883`, not pushed)
