*Saved verbatim by the orchestrating hand from maker 5103's SubagentHandback message (M-REG-1: the fictional campus registry under ruling 259 class 5, on `claude/reg1-5103` off main `e397136c5`, tip `e3fc04f14`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:23 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5103 — REG-1, the fictional campus registry (ruling 259, class 5). I am Claude Opus 5.5; the commits carry the hand's trailers as the brief asked.

**Bottom line:** all five items are built and committed on `claude/reg1-5103` in worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/reg1-5103`. The tip is `e3fc04f142a9e9c1263a87530355189ab265c515`. Every run the brief asked for is green at that tip. Nothing was pushed. Two deviations need your eye before the doors: I added a trigger (ruling 140 forced it, so the ALWAYS anchor moved), and I seeded two new operator seats.

**Your mid-run message.** The cut you describe did not stop this run; it continued past that line. I measured at 07:19:55 IST: HEAD `e3fc04f14`, porcelain empty, no uncommitted edits. My leftover container `spine-intake-test-pg-5103` was removed by name at 07:20:26 IST. A recheck found no container named 5103.
- All five items were done and committed: the registry file, migration 0129 with `spine.operator_roles` and the seed, `roles.py`, the witnesses, and the register entry.
- "The pin moves" meant the anchor numbers in three test modules: `test_migrations`, `test_tenant_coherence` and `test_access_matrix`. None of them is one of the 14 files `tools/stranger_sources.json` binds. Ruling 123's check: 14 bound, 10 changed, intersection `[]`. So no bound file had to move.
- After your message I ran only the two checks still outstanding (the person-data guard and ruling 123), hashed the files, and removed the container.

**State**
- Start, 02:27:41 IST: main `e397136c5`, worktree created from it, porcelain 0, no container named 5103. Pins verified: CARD_SHA256 `e6859954…923a`, `1_Vision.md` sha256 `512407f882187748…`.
- Close, 07:20:26 IST: HEAD `e3fc04f14`, porcelain 0, no container named 5103.
- Cliff status: 6 (it grants roles, and adds two sign-in seats) and 7 (a migration). Tier T2, handled with the higher tier's ceremony (E2.4): maker ≠ checker, two doors.

**Commits, oldest first**
1. `36ede0d39` (1): `db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md`. Section 1 holds the seated roles, the rows that are seeded. Section 2 holds the member and seat fixtures the journeys use; it is not seeded.
2. `062acffb0` (2): `test_operator_roles.py`, written red first. It names six failure modes before any code.
3. `ec7c36e9a` (3): `packages/spine/roles.py`, with `holds` and `holders`.
4. `3997ebd8b` (3b): fixes one witness's structure. The enclosure witness's message check sat outside its subtest, and the red run showed it breaking the loop with an AttributeError.
5. `117a14602` (4): `db/migrations/0129_the_campus_seats_its_roles.sql`.
6. `cc41a83e9` (5): the three anchor modules' pins move. Each gets a dated record prepended; every earlier record is kept.
7. `78498f4f7` (6): `db/apply_harness.py` gains one named probe, `probe_0129_operator_roles`.
8. `88ba336bb` (7): `ARCHITECTURE_MAP.md` regenerated.
9. `e3fc04f14` (8): `exchange/CHECKER_CHANGES.md` entry 32, appended, number provisional.

**What was seated (section 1 = the seed, 8 grants on Meridian Ridge)**
| Seat | Role | Zone |
|---|---|---|
| dean-rivera | approver | `*` (campus-wide) |
| ops-lead | approver | zone-north, bldg-aspen, bldg-cedar, floor-aspen-2 (one row each; these are the four zone and building nodes 0032's graph names) |
| r-okafor | on_call | `*`; holds no approver role, so AC-2 has a seat with no approval right |
| shield-officer | shield_officer | `*` |
| shield-backup | shield_backup | `*` |

**The table's laws**
- **Composite foreign key:** `(tenant_id, handle)` must point to a real seat in `spine.operators`, so a grant can never name another campus's seat. There is no separate `tenant_id → tenants` edge.
- **Role CHECK:** exactly four roles are allowed.
- **Shield seats:** must be campus-wide, at most one officer and one backup per campus.
- **Row security:** ENABLE and FORCE RLS, with 0116's `tenant_isolation` policy shape. No GRANT is written; spine_app's read/insert/update access comes from 0116's default privileges.
- **The enclosure:** a trigger refuses a shield seat on any campus that is not synthetic.

**The reader**
- A campus-wide grant answers for every zone and for `zone=None`.
- A zoned grant answers for its own zone only; containment is not walked (marked `ponytail:` with the upgrade path).
- A seat that has left (`active` false) holds nothing.
- Both calls run `assert_session_tenant(cur, tenant_id)` first.
- No consumer is wired. The docstring names the callers to come: AC-2's cure 5 through `record_approval`, and AC-16's fork F-2.

**Reds and greens, verbatim**
- Red at `062acffb0`: `ModuleNotFoundError: No module named 'packages.spine.roles'` / `Ran 1 test` / `FAILED (errors=1)`.
- Red at `ec7c36e9a`: `FAILED (errors=10)`, of which 9 were `psycopg.errors.UndefinedTable: relation "spine.operator_roles" does not exist`. The tenth was the AttributeError that 3b fixed.
- Green at `117a14602`: `Ran 6 tests in 28.558s` / `OK`.
- Anchor reds at `117a14602`, before the pins moved:
  - test_migrations: `AssertionError: 107 != 106 : the ENABLE ALWAYS TRIGGER anchor moved.` The RLS count, measured with the same regexes, is 65; without 0129 it is 106/64, and 0129 alone gives 1/1.
  - test_tenant_coherence: `AssertionError: 460 != 456 : the internal RI trigger count moved to 460` and `AssertionError: 54 != 53 : the governed foreign-key count moved to 54`.
  - test_access_matrix: `AssertionError: 86 != 85 : the surface count moved to 86.`
- After the pins moved, all three modules were green at `cc41a83e9`.
- Sabotage runs, done in the worktree and restored each time with `git checkout -- <file>`; every one turned the witnesses red:
  - (A) reader ignores `active` → 2 FAIL, including `a seat that has left still approves`.
  - (B) a zoned grant answers a no-zone question → 2 FAIL, including `a zoned approver answered for None`.
  - (C) registry row drifts → 1 FAIL in the seed comparison.
  - (D) enclosure trigger removed → `CheckViolation not raised`, twice.
  - (E) policy opened to `USING (true)` → `8 != 0`.
  - (F) role CHECK removed → `CheckViolation not raised`.

**Runs at the tip `e3fc04f14`, one per shell call, worker 5103**
| Module or check | Result |
|---|---|
| test_operator_roles | `Ran 6 tests in 21.007s` OK |
| test_rls_probe | `Ran 5 tests in 26.757s` OK |
| test_tenancy_guard | `Ran 11 tests in 25.962s` OK. Separately confirmed: roles.py is a subject of both tenancy checks, both tables are in the derived tenant-table set, and the unscoped-statement check finds nothing. |
| test_migrations | `Ran 10 tests in 0.477s` OK |
| test_migration_release | `Ran 18 tests in 68.836s` OK (`current corpus 129 hashes and repeat verified`) |
| test_schema_immutability | `Ran 5 tests in 44.100s` OK |
| test_suite_integrity | `Ran 6 tests in 75.225s` OK |
| test_fictional_register | `Ran 13 tests in 33.082s` OK |
| test_stranger | `Ran 34 tests in 13.051s` OK |
| journeys 1–5 | each `Ran 1 test`, OK: 83.955s, 175.435s, 112.961s, 139.737s, 118.877s |
| test_living_loop | `Ran 20 tests in 142.710s` OK |
| test_tenant_coherence (touched module) | `Ran 6 tests in 61.138s` OK |
| test_access_matrix (touched module) | `Ran 6 tests in 44.977s` OK |
| db-apply | exit 0, `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`, with the line `• 0129: the campus registry's 8 grants are read by their own campus as spine_app …` |
| `tools/archmap.py --check` | `ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| person-data guard (`non_fictional_pii`) | `[]` on all 10 paths, 611 added lines, one diff per path |
| ruling 123 | intersection `[]` |
| sealed set | no sealed path touched |

Two notes on these runs:
- db-apply's container: the harness hard-codes the shared name `spine-scratch-pg`. I ran it unchanged through a scratch wrapper that re-points that one name to `spine-scratch-pg-5103` (the precedent in the record). The harness's own cleanup removed that container.
- I did not separately print that test_rls_probe probed `operator_roles`. Coverage rests on its query reading every table from the catalog, and on its rule that any table it could not probe fails the run.

**Files changed (numstat, sha256 first 16)**
| File | Lines | sha256/16 |
|---|---|---|
| ARCHITECTURE_MAP.md | +13 −4 | dde8291ca3470c0f |
| db/apply_harness.py | +46 −0 | 20e82e1f543cfe7d |
| db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md | +48 −0 | ebf95d4dc13692fe |
| db/migrations/0129_the_campus_seats_its_roles.sql | +154 −0 | e86a04136fd82678 |
| exchange/CHECKER_CHANGES.md | +14 −0 | 2fd1d58cfc8d5d20 |
| packages/spine/roles.py | +62 −0 | b0d7583e78eda530 |
| packages/spine/tests/test_access_matrix.py | +8 −2 | c19620fc717b1ccc |
| packages/spine/tests/test_migrations.py | +18 −2 | b58e0126da4a6f2a |
| packages/spine/tests/test_operator_roles.py | +234 −0 | a1a41f996418f43c |
| packages/spine/tests/test_tenant_coherence.py | +14 −4 | 029a5679c1d2f769 |

Assertion counts by AST, base → tip:
- test_migrations: 34 → 34 assertion calls, 10 → 10 test methods.
- test_tenant_coherence: 10 → 10 and 6 → 6.
- test_access_matrix: 11 → 11 and 6 → 6.
- apply_harness: bare asserts 72 → 75; the three new ones are inside the new probe, and no existing harness line changed.

The eight deleted lines are the five pinned numbers (85, 106, 64, 53, 456) and three message openings. The old record text survives verbatim after each new record; I checked this by parsing the files.

**What the brief asked that I did not do, or did differently, and why**
1. **The ALWAYS anchor moved, 106 → 107.** The brief expected no trigger. Ruling 140 says "the build refuses to seed them outside the fictional enclosure". A shield role in this table with no enclosure would let one be granted on a real campus. A CHECK cannot read another table, and a foreign-key approach would have broken two existing tests that set the fixture campus's synthetic flag to false. So I added one trigger, `operator_roles_shield_enclosure`, ENABLE ALWAYS. Its ceiling, also marked `ponytail:` in 0129's header: a campus flipped from synthetic after its shield seats exist keeps them.
2. **Two new operator seats seeded in 0129: `shield-officer` and `shield-backup`.** I seeded them, sandbox password, instead of putting the shield roles on dean-rivera, ops-lead or r-okafor. Reasons:
   - Ruling 140 says the hand "seeds a fictional shield officer and a fictional named backup".
   - The own-chain shield needs an officer outside the dispatch and approval chain.
   - The handles match AC-16's branch, so both units name one campus.

   Collision: AC-16's 0129 seeds the same handles. Its re-cut must drop its own seed, or it will hit the UNIQUE (tenant_id, handle) on `spine.operators`. This is your call. The alternative is shield roles on existing seats, which would mean no new seat.
3. **Pins moved in two modules outside the brief's list, and I ran them.** test_tenant_coherence (53 → 54, 456 → 460) and test_access_matrix (85 → 86) are not on the brief's run list. Without the moves the oracle would go red, and editing a pin without running its module would be an unverified claim. I treated them as touched modules.
4. **No zone was named `space-north-hall`.** No such name appears in `packages/spine` or `db/`. The zones I used are the four that migration 0032's graph names.
5. **Two numbers are provisional.** Migration 0129 collides with HARDENER-1, AC-10, STAGING-1 and AC-16. Register entry 32 collides with AC-16's own entry 32. The later landing renumbers and re-measures the anchors.
6. **The cited ruling file is not on main.** `exchange/RULINGS_2026-10-13.md`, which the registry, the migration and the entry cite, exists only untracked in your tree H, not on main at `e397136c5`.

**Revert, newest first** (the register entry is append-only and stays; a later dated entry records any reversal):
`git revert --no-edit 88ba336bb 78498f4f7 cc41a83e9 117a14602 3997ebd8b ec7c36e9a 062acffb0 36ede0d39`

**Branch:** `claude/reg1-5103` at `e3fc04f142a9e9c1263a87530355189ab265c515`, not pushed.

**Doors owed, both fresh, neither the maker:**
- An ordinary door over the whole unit.
- A 64(b) door charged only with the bypass question, over the three anchor moves (`cc41a83e9`) and the harness probe (`78498f4f7`).

The scratch captures of every red, green and sabotage run are in `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5103/`, together with `db_apply_5103.py` and `astcount.py`.
