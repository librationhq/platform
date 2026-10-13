*Saved verbatim by the orchestrating hand from door 5107's round-2 SubagentHandback message (DOOR-REG1-a round 2, the ordinary door over REG-1's delta `e3fc04f14..74ecb4351`); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 12:59 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5107, round 2: the ordinary door over REG-1 round 2 (`e3fc04f14..74ecb4351`, six commits on `claude/reg1-5103`; maker 5103). I am Claude Opus 5.5. I built none of this unit. Report-only: nothing was written in H or in the unit's worktree. Everything I wrote is under `scratchpad/5107/r2/` (scripts in `work/`, captures in `logs/`).

**Verdict: SAFE.** Round 2 answers my round-1 A1–A5 and door 5108's A2. There are no blocking findings and two small advisories. The main one: the narrowed "refuses everyone" sentence is true, but it leaves out one path I measured. The table's owner, a superuser, can DISABLE the trigger.

**Clock and where things stood (from `date`, IST)**
- Start, 12:46:52: HEAD `74ecb435176f8aa53003e145de0ccd39d2defff3`, porcelain 0. `e3fc04f14` is an ancestor. No container was named 5107.
- Numstat `e3fc04f14..74ecb4351`, matching the brief:
  - `FICTIONAL_CAMPUS_REGISTRY.md` +1 −1
  - `0129_the_campus_seats_its_roles.sql` +16 −0
  - `CHECKER_CHANGES.md` +21 −0
  - `roles.py` +24 −2
  - `test_operator_roles.py` +45 −2
- Close, 12:56:48: HEAD unchanged, porcelain 0. `docker ps -a | grep 5107` exited 1, so no container is left.
- What I tested:
  - an export by `git archive 74ecb4351` with the walls excluded (none of the three walled paths exists in it);
  - an indexed copy (`git init` + `git add -A`; 1765 paths; a diff against `ls-tree` with the walled prefixes filtered out is empty).
- How I ran things: modules as `SPINE_TEST_WORKER=5107 python3 -B -P -m unittest discover …`, as in round 1. The harness through my wrapper (`python3 -I -B`, container re-pointed to `spine-scratch-pg-5107`).

**0129 changed only in comments.** I stripped both versions with the repo's own `sqltext.strip_comments`. After whitespace normalisation they are equal (`True`). All 15 distinct added lines begin with `--`.

**(1) My A1: true, and complete except for one path**
- **What is true.** 0129's header (`:59-73`) and the witness docstring now name the actor. They say spine_app, through 0116's UPDATE grant on `spine.tenants`, can set `synthetic` to true, seat a `shield_officer`, and set it back. They say the enclosure fires on a write of a grant only, and that 0127's `eh_synthetic` rests on the same flag. They name the cure (a trigger on `spine.tenants`, or revoking the column) as a precondition for AC-16's consumer and for any real campus.

  I re-drove the flip at this tip (`logs/r2_live.txt`): flip on 1 row, flip off 1 row, `synthetic` now False, `holds` True, `holders` `['real-seat']`.

  On the header's "Both doors measured that end row and `holders` naming the seat": in round 1 I read `holds` for this case. `holders` now names the seat in my own re-drive, so the sentence holds.
- **"Two existing tests set the flag false".** Confirmed: `test_governed_handoff_races.py:1666-1668` (`_flag_false`) and `test_verification.py:1671-1675` (`_synthetic`).
- **FOLD-ROLE-1 is docketed.** H's `exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1332` reads "…DISABLE TRIGGER refused to non-superusers; plus the `synthetic` flip guard from REG-1's doors". That is H's local record and is not on main.
- **What is incomplete.** The narrowing says "It refuses everyone, the founder included" holds "for a grant written while the campus reads non-synthetic, and for nothing else". That is true but incomplete. The table's owner, `postgres`, is a superuser. After `ALTER TABLE … DISABLE TRIGGER operator_roles_shield_enclosure`, a grant written while the campus reads non-synthetic is admitted. I measured that in round 1, and again at this tip: `ADMITTED -> 1`.
  - `grep -i 'disable\|superuser\|owner'` over 0129 and `test_operator_roles.py` finds no disclosure. The only hit is the unrelated comment "0092: disabled, never deleted".
  - The register note finds nothing either.
  - In round 1 I named this path only in my mandate text, not as an advisory, so the maker had no prompt to write it down. See A1 below.

**(2) My A2, A4, A5 and A3**
- **A2.** `roles.py:27-32` now says a card located at a space, an entrance or an asset is refused for a zoned approver (fail closed). It says that either the caller resolves the card's place to its nearest ancestor zone or building node, or the reader walks `contains`, and that the choice "is the hand's to choose at AC-2's round". Addressed.
- **A4.** `_ROLES = ("approver", "shield_officer", "shield_backup", "on_call")` is the same four words, in the same order, as 0129's CHECK (`:75-76`). `_known(role)` runs before the tenant check in both `holds` and `holders`. Driven live, `janitor`, `Approver`, `approvers`, `None` and `'approver '` all raise `ValueError: '<role>' is not one of the four roles …`, from both functions. The four known roles still answer `[True, True, True, True]`, and `holders(approver, bldg-aspen)` gives `['dean-rivera', 'ops-lead']`.
- **A5.** Registry line 30 now reads "…will never be resolved by one of them, once AC-16's consumer reads this table. Until then nothing enforces it: both are ordinary console sign-in seats with 0092's sandbox password." Section 1's table is unchanged; `test_the_SEED_is_the_REGISTRY_FILE_byte_for_byte` is green at this tip.
- **A3.** The round-2 note under entry 32 (`CHECKER_CHANGES.md:741-760`) names the seat clash at AC-16's `0129_the_shield_officer_and_the_named_backup.sql:109,112`; I confirmed those lines on `claude/ac16-shield-5007` in round 1. It also names the ruling file's absence. I re-measured that: `git cat-file -e <rev>:exchange/RULINGS_2026-10-13.md` exits 128 at `e397136c5`, at `659efeedd` and at `74ecb4351`. Main's own 0129 at `659efeedd` is `0129_the_hardener_names_its_catalogs.sql`, as the note says.
- **The note's quotes.** Both door verdicts quoted in the note match the saved files. Mine is `DOOR-REG1-a-5107.md:5`, BLOCKING at `:143`, last line `SAFE`. 5108's RULING 123 sentence appears verbatim once (`grep -cF` = 1), with BLOCKING `**None.**` and last line `SAFE`.

**(3) The UPDATE witnesses (5108's A2) and the savepoint fix**
- **Re-driven live, as the superuser.** Each case was refused with `CheckViolation 23514`, message "a shield seat outside the fictional enclosure is the founder's to create (ruling 140); …":
  - an approver row on the non-fictional campus UPDATEd to `shield_officer` with `zone = NULL`;
  - campus 1's `shield_officer` row moved onto that campus by an UPDATE of `tenant_id`;
  - the same move of `shield_backup`.

  spine_app's role UPDATE was refused the same way. No row was left behind: 0 on the non-fictional campus, 8 on campus 1.
- **The savepoint fix, read.** In `test_operator_roles.py:237-262`, both the INSERT loop and the UPDATE loop run each case under `self.conn.transaction(force_rollback=True)`, nested inside the test's outer rolled-back transaction. Each case is therefore a savepoint that always rolls back, so a success leaked by a sabotage cannot carry into the next case.
- **Sabotage G, my own edit** (the trigger narrowed to `BEFORE INSERT`, in a scratch copy, then restored): `FAILED (failures=2)`, with `(update='role') AssertionError: CheckViolation not raised` and `(update='campus') AssertionError: CheckViolation not raised`. There was no `UniqueViolation`, so the leak the maker's first G run hit is gone.
- **Sabotage H, also mine** (`_known` removed from `holders` only, so `holds` still refuses): `FAILED (failures=3)`, `ValueError not raised` for `janitor`, `Approver` and `approvers`.

**(4) The multisets, by my own AST walk** (`work/ast_walk.py`: calls of `self.assert*` and `self.fail*`, and functions named `test*`, at both revisions)
- Assertion calls 26 → 30; test methods 6 → 7. The new method is `test_the_READER_REFUSES_a_role_outside_the_four`; none was removed.
- By name: `assertRaises` 4 → 7 and `assertIn` 1 → 2; every other name is unchanged.
- Base calls missing at the tip, compared as a multiset of their source text: `{}`. Added: 2 × `assertRaises(ValueError)`, 1 × `assertRaises(psycopg.errors.CheckViolation)`, 1 × `assertIn('fictional enclosure', …)`.
- The register is append-only: numstat `21 0`, and the hunk `@@ -739 +739,22 @@` starts at the file's last line.

**(5) Runs at the tip, one per shell call, worker 5107.** Every row is green.

| Module or check | Result |
|---|---|
| test_operator_roles | `Ran 7 tests in 20.545s` OK |
| test_rls_probe | `Ran 5 tests in 29.103s` OK |
| test_tenancy_guard | `Ran 11 tests in 23.895s` OK |
| test_migrations | `Ran 10 tests in 0.462s` OK |
| test_schema_immutability | `Ran 5 tests in 22.480s` OK |
| test_suite_integrity | `Ran 6 tests in 41.972s` OK |
| test_fictional_register (indexed copy) | `Ran 13 tests in 13.657s` OK |
| apply harness | exit 0, `migrations: 129`, the `• 0129: the campus registry's 8 grants …` line, then `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL` |
| `tools/archmap.py --check` | exit 0, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| person-data guard (`non_fictional_pii`), one diff per path over `e3fc04f14..74ecb4351` | `kinds=[]` on every path: 5 paths, 107 added lines (1+16+21+24+45) |

Sealed set and ruling 123: the five round-2 paths are a subset of round 1's ten, whose overlap with both was `[]`.

## BLOCKING
**None.**

## Advisory
- **A1. The narrowed sentence leaves out the owner's DISABLE TRIGGER path.** 0129's header now says "It refuses everyone, the founder included" holds "for a grant written while the campus reads non-synthetic, and for nothing else". It also does not hold when the table's owner (`postgres`, a superuser) has run `DISABLE TRIGGER operator_roles_shield_enclosure`. Re-driven at this tip: a shield seat on a non-synthetic campus was admitted, rowcount 1.
  - Nothing in 0129, the witness docstring or entry 32's notes names this path. FOLD-ROLE-1's "DISABLE TRIGGER refused to non-superusers" would still leave it open, because the owner is a superuser.
  - Weight is low: a superuser can do anything in PostgreSQL, and no real campus exists. One clause in 0129's header would make the sentence complete, for example "…and while the trigger is enabled (its owner, a superuser, can disable it; ruling 262 / FOLD-ROLE-1)".
  - The gap is partly mine: in round 1 I named this path only in my mandate text, not as an advisory.
- **A2. Polish in the round-2 note.** `CHECKER_CHANGES.md` says the ruling file is "cited by the registry, 0129's header and entry 32". Entry 32 cites ruling 259 class 5 but not the path `exchange/RULINGS_2026-10-13.md`; a grep of entry 32's body for `RULINGS_2026-10-13` finds nothing. The registry (`:3`) and 0129 (`:5`) do cite the path. "Cited by the registry and 0129's header; entry 32 cites the ruling" would be exact. No behaviour depends on it.

## Could not verify
- Not run by me this round, because they were not on the brief's list: `test_migration_release`, `test_tenant_coherence`, `test_access_matrix`, `test_stranger`, journeys 1–5 and `test_living_loop`. I ran them green at `e3fc04f14` in round 1. Round 2 touches no anchor module, and 0129 only in comments, but 0129's bytes did change and `test_migration_release` hashes the corpus. The maker reports it green at this tip; I did not observe that run.
- The re-key to 0130 and the anchor re-count over `659efeedd` belong to the landing; I did not measure them. The full oracle and CI on 3.12 were not run; they are not mine to run.
- FOLD-ROLE-1 is docketed only in H's working-tree STATE file. I verified that the line exists, not that the item has landed or been scheduled.
- I did not read door 5108's round-2 report, which is being written in parallel.

Disclosures:
- **Walled paths.** I opened none. The archives excluded them. `ls-tree` name listings were filtered by those prefixes: names only, no content.
- **What I wrote.** Nothing in H or in the unit's worktree. Every write is under `scratchpad/5107/r2/`.
- **Containers.** I used only `spine-intake-test-pg-5107` and `spine-scratch-pg-5107`. Neither exists at close.
- **The sandbox password.** It is not reproduced here.
- **Cost.** I did not measure my token use.

Files relevant to this report:
- Migration: `/Users/deepankerseth/Work/.libration-platform-worktrees/reg1-5103/db/migrations/0129_the_campus_seats_its_roles.sql`
- Reader: `/Users/deepankerseth/Work/.libration-platform-worktrees/reg1-5103/packages/spine/roles.py`
- Witnesses: `/Users/deepankerseth/Work/.libration-platform-worktrees/reg1-5103/packages/spine/tests/test_operator_roles.py`
- Captures: `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5107/r2/logs/` (`r2_live.txt`, `sab-G.txt`, `sab-H.txt`, `m-*.txt`, `dbapply-tip.txt`, `archmap.txt`)

SAFE
