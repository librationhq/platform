*Saved verbatim by the orchestrating hand from worker 4991's SubagentHandback message (DOOR-GA-b, the ruling-64(b) vantage over Gate A for the fake; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:34 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

## 64(b)

Subject: `claude/gate-a-fake-4957` at `44060bf5`, base `a2eed0dfb`. Porcelain showed 0 lines before and after my work. I wrote nothing in the worktree. All drives ran on a `git archive` copy in scratch, which I have since deleted.

**What I counted.** I parsed each file with `ast` and took the `ast.unparse` multiset of every call whose name starts with `assert` or `fail`, inside each `def test*`. Helpers (any other `def`) are counted separately. Bare `assert` statements: 0 in all three existing files at both commits.

| module | `def test*` main→tip | test calls main→tip | helper calls |
|---|---|---|---|
| test_console | 54→54 | 171→171 | 0→0 |
| test_migrations | 10→10 | 34→34 | 0→0 |
| test_access_matrix | 6→6 | 11→11 | 0→0 |
| test_the_fake_on_the_app_login | absent→1 | absent→27 | →0 |

Exactly one base statement changed, in test_console:
- main: `self.assertEqual(members, [applier], '…migration applier, or by nobody — either way…')`
- tip: `self.assertEqual(members, sorted([applier, 'spine_app']), '…migration applier and the app role (Q-12, ruling 244), or one of them cannot assume it — either way…')`

No check moved in test_migrations: `ALLOWED_WEAKENINGS` is data, not an assertion.

**L6 control (I ran it myself).** The lint is `assertEqual(found, allowed)`, which compares ordered lists.
- Base `test_migrations.py` over the tip's migrations: `['GRANT'] != []`, naming 0129, FAILED.
- The tip's file: OK.

**Drives.**
- (2) Membership pin, third member planted (`GRANT spine_console_reader TO spine_routing_reader` added to 0129): `['postgres','spine_app','spine_routing_reader'] != ['postgres','spine_app']`, FAILED.
- (2) Applier missing (`REVOKE spine_console_reader FROM CURRENT_USER` added): `['spine_app'] != ['postgres','spine_app']`, FAILED.
- (3) A second GRANT line in 0129: `['GRANT', 'GRANT'] != ['GRANT']`, FAILED.
- (3) One GRANT with two grantees (`TO spine_app, spine_routing_reader`): L6 passes, OK. The membership pin catches it: three members, FAILED.
- (4) The matrix asks `has_table_privilege`, so it sees inherited privileges.
  - Live probe on PostgreSQL 18.6: the new edge is inherit and set, no admin.
  - The reader holds 3 relation privileges and 2 schema privileges. It holds no column or function privileges.
  - Reader privileges that `spine_app` does not already hold directly: none.
  - The reader is a member of no role.
  - So no cell moves. The roles total (5) and surfaces total (85) hold, and the module is green. Leaving it untouched is right.
- (5) Brief's sabotage (no `ALTER ROLE`, app DSN set to the superuser): `('postgres','postgres',True,True) != ('spine_app','spine_app',False,False)` at step 0, FAILED.
- (5) The witness as written, with the 0129 grant removed: red on the queue and evidence subtests, `FAILED (errors=2)`.

**(7) Modules whole at the tip, `SPINE_TEST_WORKER=4991`, PYTHONPATH set to the worktree:**
- test_console: `Ran 54 tests` OK
- test_migrations: `Ran 10 tests` OK
- test_access_matrix: `Ran 6 tests` OK
- test_the_fake_on_the_app_login: `Ran 1 test` OK
- test_suite_integrity: `Ran 6 tests` OK

## The entry

Entry 32 (`git show 44060bf5:exchange/CHECKER_CHANGES.md | tail -16`):
- Its line counts match `--numstat` of `7043db49`: test_console +13 −4, test_migrations +17 −0, ARCHITECTURE_MAP +5 −3.
- The witness is 229 lines, added in `264283d2`.
- `b1481d8c` and `44060bf5` touch only CHECKER_CHANGES (+1 −0 and +2 −2).
- Its two changes are worded correctly. Its claim that the second test's assertions are unchanged matches my enumeration.
- The doors line reads "none yet". Its claim that a third member still reddens the pin is confirmed by both third-member drives above.
- The entry gives no assertion totals, so none of my counts contradicts it.

## BLOCKING

**None.**

## Advisory

- **A1. The witness never checks which login the routes use.** Step 0 checks the identity of the probe connection only. The routes run on the app login only because of `os.environ["SPINE_DATABASE_URL"] = cls.app_dsn` (line 97), and nothing asserts it.
  - Drive: deleting line 97 and removing the 0129 grant gives `Ran 1 test … OK`. The routes then run as the superuser and the witness passes without the grant.
  - Q-12 itself is still covered: the membership pin reddens without the grant (the maker's control).
  - Suggested cure for the orchestrator to dispatch: in step 0, assert that the env value equals `self.app_dsn`, or probe the routes' own identity.
- **A2. The pin reads direct members only.** `spine_app`'s own members are `['postgres']` (from 0116, unchanged), and no check pins them. A future member of `spine_app` could take on the reader role, but it would gain no reach, because everything the reader holds `spine_app` already holds directly (measured).
- **A3. L6 counts GRANT statements, not grantees.** For 0129 the real guard is the membership pin; the allowlist's reason text does not enforce anything.

## Could not verify

- The full oracle and CI (not run, by mandate).
- The ARCHITECTURE_MAP regeneration check.
- The local Python version (I did not record it).
- The maker's timings.

Containers for 4991 at the end: 0.

SAFE
