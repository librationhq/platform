*Saved verbatim by the orchestrating hand from worker 4991's round-3 SubagentHandback message (DOOR-GA-b 64(b) over 1868dfc0; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:59 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

## 64(b)

Subject: `claude/gate-a-fake-4957` at `1868dfc0`, two commits over `5b292902`. Porcelain showed 0 lines before and after. I wrote nothing in the worktree. All drives ran on a `git archive` copy in scratch, now deleted.

**(1) Enumeration.** Same definition as before: the `ast.unparse` multiset of every call whose name starts with `assert` or `fail`, inside each `def test*`. Helper calls and bare `assert` statements are 0 everywhere.

| module | `5b292902` → `1868dfc0` | from main |
|---|---|---|
| test_console | 171 → 172 | 171 → 172 |
| test_migrations | 34 → 34 | 34 → 34 |
| test_access_matrix | 11 → 11 | 11 → 11 |
| witness | 28 → 28 | absent → 28 |

- test_console from `5b292902`: one call added, none changed or removed. The added call: `self.assertEqual(options, sorted([(applier, False, True, True), ('spine_app', False, False, True)]), "the reader's memberships carry other options than 0015's plain grant (the applier: INHERIT and SET) and the Q-12 grant (the app role: SET only), or a member holds ADMIN — an inheriting app role takes on whatever is later granted to the reader")`
- From main, the one changed membership statement is still the only base change; it is byte-identical since round 1.
- test_migrations' `1868dfc0` edit (+2 −1) is a comment only. Evaluating `ALLOWED_WEAKENINGS` at both commits gives equal values, `"0129": ['GRANT']`.

**(2) Plants**, each run alone with `SPINE_TEST_WORKER=4991`:
- `WITH INHERIT TRUE, SET TRUE` → `test_console.py:246`: `Lists differ: [('postgres', False, True, True), ('spine_app', False, True, True)] != [('postgres', False, True, True), ('spine_app', False, False, True)]`, FAILED.
- `WITH ADMIN TRUE, INHERIT FALSE, SET TRUE`, so only ADMIN differs → `:246`: `[… ('spine_app', True, False, True)] != [… ('spine_app', False, False, True)]`, FAILED.
- A third member (`GRANT spine_console_reader TO spine_routing_reader WITH INHERIT FALSE, SET TRUE`) → the first pin at `:228`: `['postgres', 'spine_app', 'spine_routing_reader'] != ['postgres', 'spine_app']`, FAILED.

**(3) Where `applier` comes from.**
- It is not hard-coded. It is `SELECT current_user` on the test's own connection (`test_console.py:226-227`), which uses `db_util.DSN`, user `postgres` (`db_util.py:27`).
- The migrations are applied by `psql -U postgres` (`db_util.py:75`). So the two are the same role by construction.
- CI uses the same `db_util` container. `ai-code-gates.yml` names no postgres service, DSN or `SPINE_TEST_WORKER`, and the worker index changes only the container name and port.
- If the migrating role ever differed from the test's role, the pin would compare against the wrong name and go red. It fails closed, never open.
- The option columns need PostgreSQL 16 or later. The image is pinned to `pgvector/pgvector:pg18`; on an older server the query would error, which is also red.
- The pin is robust across environments in the open direction: nothing makes it pass when it should fail.

**(5) Modules once each at the tip:**
- witness: `Ran 1` OK
- test_console: `Ran 54` OK
- test_migrations: `Ran 10` OK
- test_access_matrix: `Ran 6` OK
- test_suite_integrity: `Ran 6` OK

Right after the test_access_matrix run, `spine-intake-test-pg-4991` was "Up 37 seconds". That confirms the module's teardown at `:127-128` never calls `stop_db`. I removed the container with `docker rm -f -v`.

## The entry

The round-3 note:
- **Before/after quotation.** It quotes the existing assertion as byte-identical, and my enumeration agrees.
- **Added assertion and query.** Its added assertion and its SQL match the source (the SQL's concatenated pieces joined).
- **Red message.** Its INHERIT-TRUE red message is character-for-character the one I reproduced.
- **Quotes of my round-2 report.** Both are verbatim: "So the grant's inheritance is now unpinned…" and "test_console `Ran 54` OK, test_migrations `Ran 10` OK, test_access_matrix `Ran 6` OK."
- **Doors owed.** Named: "one ordinary door and one ruling-64(b) bypass door, neither yet".
- **Ceilings recorded.** Round-1 A2 and A3 stand in the round-2 note. Round-2 A3 (step 0's tuple of three modules) and 4990's container ceiling are recorded in round 3, with the correct lines `:127-128`.
- **Doors line.** It now carries both round-2 verdicts.

## BLOCKING

**None.**

## Advisory

- **A1. The new pin rests on the applier row's environment.** It holds because the migrating role and the test's role are both `postgres` (shown in (3)).
  - If migrations ever run as a non-superuser role allowed to create roles (the posture Q-7's first recommendation describes), the applier row would change and the pin would go red. That needs a deliberate update, not a bypass.
  - Not driven.

## Could not verify

- The full oracle and CI (not run, by mandate).
- The non-superuser applier case in A1, which is reasoned, not measured.
- Containers for 4991 at the end: 0.

SAFE
