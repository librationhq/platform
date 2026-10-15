*Saved verbatim by the orchestrating hand from door 5102's round-5 SubagentHandback message (DOOR-STAGING1-b round 5: rulings 64(b)/89/235 and 123 over STAGING-1's `593176d83..fcffe8192` and the probe `86aa496fb`); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 19:22 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5102, round 5: rulings 64(b)/89/235 and 123 over STAGING-1's cure of door 5101's round-4 A1/A2, `593176d83..fcffe8192` on `claude/staging1-5100` (two commits), and over the rebuilt probe `86aa496fb` (parents `d7e6c0bd2` and `fcffe8192`). Report only. I wrote nothing in W, in either probe or in H, pushed and fetched nothing, ran no `gh`, spawned no agent, and deleted nothing of the maker's. I am Claude Opus 5.5.

**Verdict: SAFE.** Round 6 changes words only. Every checker is byte-identical by AST. The SQL is byte-equal from `BEGIN;`, and its moved digest reconciles in the harness. Every module I ran on the probe is green, and the harness is GREEN.

## State
- **Clock** (local machine clock, IST, read with `date`): opened Tue Oct 13 19:13:24 IST 2026, closed 19:18:50 IST.
- **W:** HEAD `fcffe81928e499c6b5470d91c9d5baca1af05ab2`, porcelain 0, at opening and at close.
- **The probe** (`<S>/5100/r6/probe`): HEAD `86aa496fba934cff09af536505f5455f8ead4f50`, parents `d7e6c0bd2784a90348f86867f471072c4295ce63` and `fcffe81928e499c6b5470d91c9d5baca1af05ab2`, `status --porcelain --ignored` 0, at opening and at close.
- **Round 6's numstat:** the 0131 header +20 −15, `exchange/CHECKER_CHANGES.md` +29 −0, `test_migrations.py` +2 −0, `test_staging_kept.py` +8 −7.
- **I ran everything from my own exports:**
  - six `git archive` exports: `86aa496fb`, `d7e6c0bd2`, `659efeedd`, `fcffe8192` and `593176d83` from the r6 probe, and `23b1b72d9` from the r5 probe, which alone holds it;
  - each used `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`, and for all six the walled directories present were 0 and the `*DOSSIER*` / `crucible/ANSWERS*` / `.env` names were 0;
  - all exports are deleted; captures remain in `<scratchpad>/5102/r5/out/` and `r5/tools/`.
- **Containers:** only `spine-intake-test-pg-5102` and `spine-scratch-pg-5102`, each removed itself. `docker ps -a | grep -c 5102` gave `0` at close.
- **No walled path was opened.**
- **Slip, disclosed: I did not apply your load rule before the harness.** I read the load and started the harness in the same shell call, so the reading `{ 10.47 7.82 11.09 }` (1-minute 10.47, above 10) did not stop the run; I did not wait a minute. The run was GREEN.
  - Every other database module ran at 1-minute loads of 3.44–9.16 (`sysctl -n vm.loadavg`, read before each).

## (1) Nothing weakened

**Branch, `593176d83` → `fcffe8192`, with my own tool** (`r5/tools/astsame.py`: the module's AST with every docstring replaced; comments never reach the AST):
- `test_staging_kept.py` is identical (`True`).
- `test_migrations.py` is identical (`True`).
- By `r5/tools/astdiff.py` (full call text): `test_staging_kept` 15 → 15 calls with `_refused(` 15 → 15; `test_migrations` 34 → 34 calls; both multisets identical.

**Probe, round-5 probe `23b1b72d9` → `86aa496fb`:** the ASTs without docstrings are identical for `test_staging_kept.py`, `test_migrations.py`, `db/apply_harness.py` and `test_schema_immutability.py`.

**`test_migrations` on the probe:**
- 34 → 34 calls against AC-10's probe, where the only change is `110` → `112`, and 34 → 34 against main, where the only change is `107` → `112`.
- `git diff -U0 d7e6c0bd2 86aa496fb` removes exactly one line in the file, `for s in stripped), 110,`.
- The source holds one anchor assertion: the regex finds `['112', '64']`.

**Measured with the probe's own `MIGRATIONS` and `strip_comments`** (`r5/tools/migcheck.py`):
- 131 migrations, gapless `True`, ALWAYS **112** (0129: 1, 0130: 3, 0131: 2), RLS 64.
- The allowlist SOURCE literal has 66 keys, no duplicates, and the tail is `'0109', '0129', '0130', '0131'`.
- `KNOWN_WIDENINGS` has 10 rows with no duplicates.
- L6 per new migration:
  - 0129 found `['CREATE OR REPLACE FUNCTION']` = allowed;
  - 0130 found `['CREATE OR REPLACE FUNCTION', 'DROP CONSTRAINT']` = allowed;
  - 0131 found `[]` = allowed `[]`.
- **The blocks are 17 / 78 / 33 lines.** 0131's now opens `# (DATED 2026-10-13, round 6: the number below was provisional in`.
- `r5/tools/blocks.py`:
  - block 0129 equals main's, block 0130 equals AC-10's probe's, and block 0131 equals the tip's;
  - every key of main, of AC-10's probe and of the tip keeps its value in the probe, and the probe adds no other key;
  - the 0131 block cites `named="staging_rows_are_kept"` and `named="staging_never_truncated"` (`True True`).

**`test_staging_kept` on the probe** (`r5/tools/countrun.py`):
- 15 assertions, as above;
- refusals per test and role: flip test 13 / 13, rewrite test 16 / 16, 0127 test 8 (spine_app) and 10 (owner), DELETE test 2 + 1, TRUNCATE test 2 + 1;
- total **82**, unchanged from rounds 4 and 5.

**Every auto-merged file:** for all 11 files that merged clean, the probe's `-U0` patch over `d7e6c0bd2` is the same as the branch's over `a2eed0dfb`. That includes `apply_harness.py`, so AC-10's harness lines are preserved whole.

**The register:**
- branch: `29 0`, and `593176d83`'s register is a byte-prefix of the tip's;
- probe: main's register (`True`), AC-10's probe's (`True`) and the round-5 probe's (`True`) are each a byte-prefix, and the probe ends with the tip's round-6 addition (`True`); 1146 lines against AC-10's 984;
- the round-6 note's literal revert line (`b170850df 593176d83 … 2f90f0999` after "the commit that appends this note") equals `git log --format=%h a2eed0dfb..fcffe8192` after its first entry, `fcffe8192`: 28 commits.

## (2) The SQL is unchanged
- From `BEGIN;` to the end, `593176d83`'s 0131 and `fcffe8192`'s are byte-equal (`True`, 1228 = 1228 bytes).
- Comment-stripped, ignoring blank lines: 29 = 29 lines, equal (`True`).
- `git diff -U0` over the file has 0 non-comment, non-blank changed lines.
- **The digest:** sha256/16 `d64c8817dbabeaa4` → `c429cad1bbebb4e9`. The tip's file and the probe's file are byte-equal.
- **The harness on the probe:**
  - `• applied 0129_the_hardener_names_its_catalogs.sql · sha reconciled 919e8642d1ff…`;
  - `• applied 0130_an_ambiguous_send_reconciles_or_resends.sql · sha reconciled 14a7347293bb…`;
  - `• applied 0131_a_staged_event_is_kept.sql · sha reconciled c429cad1bbeb…`.
  - The 0131 line equals the probe file's own sha256 prefix.
  - 0129 and 0130 are byte-unchanged from the round-5 probe (`True`, `True`); their prefixes are `919e8642d1ff` and `14a7347293bb`.

## (3) Ruling 123 and SEALED
- Round 6, `593176d83..fcffe8192`: 4 files ∩ the 14 bound files = `[]`.
- The whole unit, `a2eed0dfb..fcffe8192`: 14 ∩ 14 = `[]`. The branch's contract is unchanged this round.
- The probe against AC-10's probe: 14 changed ∩ bound = `[]`.
- The probe against main: 29 changed; ∩ bound = `test_journey_3_recipient_guided.py` and `test_journey_4_maintainer_recovers.py`. Those are AC-10's re-bindings, signed by door 5075, and not this unit's.
- The probe's `tools/stranger_sources.json` is byte-identical to AC-10's probe's (`cmp` 0).
- `check_source`: `PASS 14 files` on the probe and on the tip. Each loaded its own tree's `stranger.py`.
- **SEALED ∩ diff = `[]`** for round 6, for the unit, for the probe against AC-10's probe and for the probe against main. The 12 entries were read from the probe's `tools/session.py`.

## (4) Runs on the probe (worker 5102, each once, one per call)

| check | result |
|---|---|
| `test_migrations` | `Ran 10 tests in 0.448s` / `OK` |
| L3 and L6 by name | `test_migrations_exist_and_gapless … ok`, `L6: the ENUMERATED weakening spellings cannot land unreviewed. ... ok`, `Ran 2 tests in 0.113s` / `OK` |
| `test_migration_release` | `migration-release: current corpus 131 hashes and repeat verified`, `Ran 18 tests in 37.998s` / `OK` |
| `test_schema_immutability` | `Ran 6 tests in 18.676s` / `OK` |
| `test_staging_kept` (instrumented run) | `Ran 6 tests in 17.929s` / `OK`, 82 refusals |
| `test_stranger` (indexed copy of the probe, 1773 files, equal to the probe's tree outside the walls) | `Ran 34 tests in 5.036s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 46.669s` / `OK` |
| apply harness (`python3 -I -B`, `CONTAINER='spine-scratch-pg-5102'`) | exit 0, 131 applied, the three sha lines above, `• 0131: a staged event is kept — …`, `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL` |
| `archmap --check` on the probe | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 |
| person-data guard over `593176d83..fcffe8192` | `paths=4 added_lines=59 hits=0`; controls: a look-alike domain `['email']`, a fictional pair `[]` |

## BLOCKING

**None.**

## Advisory

- **A1. The landing is the merged state, as in round 4.** The branch alone still fails `test_migrations` by construction: 108 against 112, and the gap. Its CI is red unless it is carried with `resolve_5100.py` over AC-10's landed tree and the map regenerated. Not re-measured this round, because round 6 moves no checker or migration number.

## Could not verify
- Remote refs and CI (Python 3.12). Nothing was fetched.
- Not on my list, so not run: AC-10's `test_ac10_crash_replay`, `test_hardener_names_its_catalogs`, journeys 1–5, the six cleanup modules, `test_governed_handoff` and `test_rls_probe` on this probe.
- The symbol citations in the header and docstring (door 5101's wording charge). I did not check them.
- Door 5101's round-5 verdict.

RULING 123: `[]` — round 6's 4 files, the unit's 14 files and the probe against AC-10's probe (14 files) each intersect the 14 bound files in nothing. The probe's contract is byte-identical to AC-10's probe's (its journey 3/4 re-bindings are AC-10's, signed by door 5075). `check_source` PASS on the probe and on the tip. SEALED ∩ diff `[]`.

SAFE
