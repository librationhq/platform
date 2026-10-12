*Saved verbatim by the orchestrating hand from worker 4957's round-2 SubagentHandback message (M-GA cures on doors 4990/4991; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:28 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4957, round 2: Gate A for the fake, cured

All five cures are in. Both doors' advisories are answered: four cured, one corrected, and two (4991 A2 and A3) left as disclosed ceilings. I made five new commits on `claude/gate-a-fake-4957` over `44060bf5`, worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/gate-a-fake-4957`. Nothing is pushed or fetched, the tree is clean (`git status --porcelain --ignored` gives 0 lines), and 0 containers exist for 4957. I read both door reports whole.

**Commits and numstats:**
- `f8625b7c`, 4991 A1: `test_the_fake_on_the_app_login.py` +12 −2
- `2892fdb4`, 4990 A2: `0129_the_app_role_may_read_the_console.sql` +8 −4; `test_migrations.py` +3 −1 (the allowlist's reason text)
- `c37ea9ef`, 4990 A3: `console/queue.py` +9 −7
- `48bca7ae`, 4990 A1: `exchange/ACTIVATION_SHEET.md` +1 −1
- `5b292902`, 4990 A4 and the entry: the migration +5 −3, `CHECKER_CHANGES.md` +12 −2, `test_migrations.py` +2 −1 (comment only)

Files at the tip (sha256/16, lines):
- `da4aa8c99dcc5766`, 49, the migration
- `559faba7a668fa86`, 391, `ACTIVATION_SHEET.md`
- `5b50bf5ddb6aa675`, 748, `CHECKER_CHANGES.md`
- `057dc29fe9c204f3`, 472, `queue.py`
- `265d5305961b31b2`, 1988, `test_migrations.py`
- `2d9477d33eebb4b5`, 239, the witness

**1. 4991 A1: the witness now checks which login the routes use.** Step 0 opens the `_conn` of each API module (`app`, `console_api`, `session`), which is the connection each handler opens per request, and asserts `current_user, session_user == ('spine_app','spine_app')`. The other seven steps are unchanged. I drove the door's exact sabotage (deleted `os.environ["SPINE_DATABASE_URL"] = cls.app_dsn`, removed the grant line), then restored both files with `git checkout --`. The red:
`AssertionError: Tuples differ: ('postgres', 'postgres') != ('spine_app', 'spine_app')` … `: packages.spine.api.app` · `Ran 1 test in 18.483s` · `FAILED (failures=1)`.
The cured witness: `Ran 1 test in 18.630s` · `OK`.

**2. 4990 A2: the grant no longer inherits.** It now reads `GRANT spine_console_reader TO spine_app WITH INHERIT FALSE, SET TRUE;`. The console routes still work under it, and the membership pin is unchanged. The `pg_auth_members` probe on a fresh database (PostgreSQL 18.6), columns role, member, admin, inherit, set:
- `('spine_console_reader', 'postgres', False, True, True)`
- `('spine_console_reader', 'spine_app', False, False, True)`

`pg_has_role(spine_app, reader, USAGE/SET)` gives `(False, True)`. The runs:
- the witness: `Ran 1 test in 21.843s` OK
- `test_console`: `Ran 54 tests in 24.271s` OK
- `test_migrations`: `Ran 10 tests in 0.467s` OK
- `test_schema_immutability`: `Ran 5 tests in 19.206s` OK
- `test_access_matrix`: `Ran 6 tests in 20.480s` OK

**3. 4990 A3: the refusal in `queue.py` is reworded.** Both texts now read: "0015 makes the migrating role its member, and the Q-12 grant (ruling 244), where it has been applied, makes the app role spine_app one; connect as spine_app or as a login that is a member of it." The comment's lead-in now reads "MADE LEGIBLE FIRST AND DECIDED SINCE". I measured that a login that is a member of `spine_app` (`IN ROLE spine_app`) gets a successful `read_queue` under the narrowed grant. `test_console`: `Ran 54 tests in 20.834s` OK.

**4. 4990 A1: the sheet line now warns about the intake worker.** It gains this clause: "until unit OV-1 lands, a report the damper queues past the cap does not drain on the login, because the intake worker reads the same `SPINE_DATABASE_URL` (`packages/spine/intake/worker.py:266`) and `spine_app` holds DELETE on no spine table". It is marked "(DRAFT, awaiting his word)".

**5. The register entry.**
- Entry 32's doors line now names door 4990 and door 4991, each SAFE with "**None.**" blocking, with a quoted line from each.
- A dated round-2 note points back to entry 32. It records the cures as #5–#9, the sabotage's red, the probe, the runs, the ceilings that are not cured (4991 A2 and A3) and the revert line.
- 4990 A4 is corrected in the entry's intro, the migration header and the allowlist reason. The command `for r in $(git for-each-ref --format='%(refname)' refs/heads refs/remotes); do git ls-tree --name-only "$r" db/migrations/ | grep '/0129_'; done | sort | uniq -c`, run over 721 refs, shows six other `0129_*` names:
  - `member_web_attempts` (3 refs)
  - `notification_activation_store` (9)
  - `the_chain_has_a_head` (2)
  - `the_flood_queue_is_never_deleted_from` (2)
  - `the_living_audience_is_compared` (2)
  - `the_render_is_a_capability` (1)
- Which of these will land is not established.

**Other runs at the tip `5b292902`:**
- the witness: `Ran 1 test in 21.435s` OK
- `test_api`: `Ran 23 tests in 47.624s` OK
- `test_suite_integrity`: `Ran 6 tests in 41.284s` OK
- `test_migrations` (after #9): `Ran 10 tests in 0.470s` OK
- `tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`

**Person-data scan:** I ran `pii.non_fictional_pii` over every added line of `a2eed0dfb..HEAD`: "added lines scanned: 365; files with a non-fictional hit: 0".

**Disclosed:**
- Local Python is 3.14 and CI runs 3.12, so these runs are not the same oracle.
- I applied the sabotage with `sed -i` on two files in my own worktree, and `git checkout` restored both afterwards (porcelain showed clean).
- The probes were scratch scripts in `scratchpad/4957/`. Each started and removed its own 4957 container.

**Revert lines:**
- Round 2 alone: `git revert 5b292902 48bca7ae c37ea9ef 2892fdb4 f8625b7c`
- The whole unit: `git revert 5b292902 48bca7ae c37ea9ef 2892fdb4 f8625b7c 44060bf5 b1481d8c 7043db49 264283d2`

5b2929020f61da0e6ec7e31fe8bb2ebe6ba4e7d9
