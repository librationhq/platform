*Saved verbatim by the orchestrating hand from door 5102's round-4 SubagentHandback message (DOOR-STAGING1-b round 4: rulings 64(b)/89/235 and 123 over STAGING-1's re-key `bbdc90fe2..593176d83` and the probe merge `23b1b72d9`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:55 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5102, round 4: rulings 64(b)/89/235 and 123 over STAGING-1's re-key, `bbdc90fe2..593176d83` on `claude/staging1-5100` (four commits), and over the probe merge `23b1b72d9` (AC-10's probe `d7e6c0bd2` + `593176d83`). Report only. I wrote nothing in W, in the probe or in H, pushed and fetched nothing, ran no `gh`, spawned no agent, and deleted nothing of the maker's. I am Claude Opus 5.5.

**Verdict: SAFE.** On the merged tree, every module I ran is green and the apply harness is GREEN, with 0129, 0130 and 0131 applied in order and each sha reconciled. No checker is weakened. The branch alone fails `test_migrations` by construction, as the maker says, so it can land only merged.

## State
- **Clock** (local machine clock, IST, read with `date`): opened Tue Oct 13 18:42:24 IST 2026, closed 18:54:00 IST.
- **W:** HEAD `593176d8357a51530574470d2f4734c6ed11830d`, porcelain 0, at opening and at close.
- **The probe** (`<S>/5100/r5/probe`): HEAD `23b1b72d9b271b310cb1277029afcda57691622d`, parents `d7e6c0bd2` and `593176d83`, `status --porcelain --ignored` 0, at opening and at close. `d7e6c0bd2`'s parents are `659efeedd` and `77b93485c`.
- **I ran everything from my own `git archive` exports**, never from the probe directory:
  - the five exports were `23b1b72d9`, `d7e6c0bd2`, `659efeedd`, `593176d83` and `bbdc90fe2`, each with `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`;
  - for all five, the walled directories present were 0 and the `*DOSSIER*` / `crucible/ANSWERS*` / `.env` names were 0;
  - my probe export's file list equals the probe's tracked tree outside the walls (1773 files, `cmp` 0).
  - All exports are deleted; captures remain in `<scratchpad>/5102/r4/out/` and `r4/tools/`.
- **Containers:** only `spine-intake-test-pg-5102` and `spine-scratch-pg-5102`, each removed itself. `docker ps -a | grep -c 5102` gave `0` at close.
- **No walled path was opened.**
- **Slip, disclosed:** one read-only comparison had `cd /dev/null 2>/dev/null;` inside a process substitution. It failed harmlessly in a subshell and moved nothing, but it is the `cd`-in-a-chain shape.

## (1) Nothing weakened (rulings 64(b)/89/235)

**`test_migrations.py`.** AST comparison of the full call text, with each tree's own module:
- **Branch, `bbdc90fe2` → `593176d83`:** 34 → 34 calls, 10 → 10 tests. The only changed call is the anchor `108` → `112`. No assertion is added, removed or loosened.
- **Probe against AC-10's probe:** 34 → 34. The only changed call is `110` → `112`. `git diff -U0 d7e6c0bd2 23b1b72d9` removes exactly one line, `for s in stripped), 110,`.
- **Probe against main:** 34 → 34; the only change is `107` → `112`.
- **Branch → probe:** 0 lines removed.
- **The source holds one anchor assertion:** the regex over the source finds `['112', '64']`.

**The anchor, measured with each tree's own `MIGRATIONS` and `strip_comments`** (`r4/tools/migcheck.py`):

| corpus | migrations | gapless | ALWAYS | RLS | per new file |
|---|---:|---|---:|---:|---|
| main `659efeedd` | 129 | True | 107 | 64 | 0129: 1 |
| AC-10's probe `d7e6c0bd2` | 130 | True | 110 | 64 | 0129: 1, 0130: 3 |
| branch `593176d83` | 129 | **False** | 108 | 64 | 0131: 2 |
| **the probe `23b1b72d9`** | **131** | **True** | **112** | **64** | 0129: 1, 0130: 3, 0131: 2 |

- 107 + 3 + 2 = 112, and the probe's one assertion reads 112. Dropping 110 is lawful, because one count cannot satisfy two assertions.

**The allowlist, read from the SOURCE literal**, so duplicate keys would show:
- the probe has 66 keys with no duplicates; the tail is `'0109', '0129', '0130', '0131'`;
- `KNOWN_WIDENINGS` has 10 rows with no duplicates; the probe's set equals AC-10's probe's, and main's is a subset;
- L6 on the probe:
  - 0129 found `['CREATE OR REPLACE FUNCTION']` = allowed;
  - 0130 found `['CREATE OR REPLACE FUNCTION', 'DROP CONSTRAINT']` = allowed;
  - 0131 found `[]` = allowed `[]`.
- Every key of main, of AC-10's probe and of the branch keeps its value in the probe, and the probe adds no other key.
- `_authorization_comments()` in the probe:
  - block 0129 equals main's (17 lines);
  - block 0130 equals AC-10's probe's (78 lines);
  - block 0131 equals the branch's (31 lines); it cites both `named="staging_rows_are_kept"` and `named="staging_never_truncated"`, and names `probe_0131_staged_event_is_kept`.
- Every one of main's blocks is preserved.

**`test_staging_kept`** (+11 −9):
- `assert*` 15 → 15, identical in full text; `_refused(` 15 → 15.
- With docstrings removed, the AST is identical to `bbdc90fe2`'s, so only comments and docstrings moved.
- Refusals counted per test and role on the probe (`r4/tools/countrun.py`), equal to round 4 at every point:
  - flip test 13 per role;
  - rewrite test 16 per role;
  - 0127 test 8 (spine_app) and 10 (owner);
  - DELETE test 2 + 1 and TRUNCATE test 2 + 1;
  - total **82**.
- **Nothing is narrowed.**
- The other nine test modules the round touches have identical assertion multisets, and their ASTs without docstrings are identical, so comment swaps only:

| module | assertions |
|---|---|
| test_schema_immutability | 16 |
| test_api | 86 |
| test_console | 171 |
| test_console_quarantine | 119 |
| test_damper | 162 |
| test_drain_worker | 30 |
| test_human_act_actor | 44 |
| test_criteria_expand | 96 |

**`db/apply_harness.py`** (+7 −7): with docstrings removed, the AST is identical to `bbdc90fe2`'s once `0129` → `0131` is applied to the left's names and string constants. So the probe is renamed, the marker and messages are renamed, and the assertions are the same.

**Do 0131's TRUNCATE probe and AC-10's seal probes interfere?** No, read and measured.
- **By reading:**
  - Every AC-10 harness step that stages a `delivery.resent_on_ambiguity` seal runs inside `live … ROLLBACK;`: the lawful resend count (`:1938-1945`), the twice-refused chain (`:1956-1959`), every tamper (`:1986-1995`) and the flip (`:1996-1999`).
  - The probe's other committed writes are `delivery_projections` INSERTs and reconciles, which stage no seal.
  - AC-10's `spine.a_resend_seal_is_kept()` refuses a TRUNCATE only `IF EXISTS (… literal = 'delivery.resent_on_ambiguity')`.
  - So when `probe_0131_staged_event_is_kept()` runs (`:2786`, after AC-10's probes at `:1897-2006`), no seal is committed, AC-10's trigger returns NULL, and 0131's refuses.
- **Measured:** the harness on the probe is GREEN. Its `named="staging_never_truncated"` check would have exited with EMPTY WITNESS had AC-10's name answered.
- **The other direction, by reading:** AC-10's `test_ac10_crash_replay` checks `assertIn("resend_seal_immutable", tampered)` on the refusal's first line (`:1266`). 0131's message begins `staging_rows_are_kept:` / `staging_never_truncated:`, so 0131 cannot answer AC-10's witness for it. If AC-10's trigger were broken, that witness would still go red.
- **Product writes:** in the merged corpus, the only non-INSERT writes to staging are `store/fold.py`'s two `SET folded = true`. 0130's SQL only adds triggers on staging. So 0131 newly refuses no AC-10 code path.

**Every auto-merged file:** for all 11 files that merged clean, the probe's change over AC-10's probe is the same `-U0` patch as the branch's change over `a2eed0dfb`. That includes `apply_harness.py`, which both units touch: AC-10's harness lines are preserved whole.

**The register:**
- branch: `bbdc90fe2` → tip is `51 0`, and `bbdc90fe2`'s register is a byte-prefix of the tip's;
- probe: main's register is a byte-prefix (`True`), AC-10's probe's register is a byte-prefix (`True`), and the probe ends with this unit's entry, 984 + 133 = 1117 lines;
- the round-5 note's literal revert line ("the commit that appends this note, then `434261a55 … 2f90f0999`") equals `git log --format=%h a2eed0dfb..593176d83` after its first entry, `593176d83`: 26 commits.

## (2) Ruling 123 and SEALED
- Round 5, `bbdc90fe2..593176d83`: 15 paths with `--no-renames` (14 with renames, as the maker counts) ∩ the 14 bound files = `[]`.
- The whole unit, `a2eed0dfb..593176d83`: 14 ∩ 14 = `[]`. The branch's contract is unchanged in round 5.
- The probe against AC-10's probe: 14 changed ∩ bound = `[]`.
- The probe against main: 29 changed; ∩ bound = `test_journey_3_recipient_guided.py` and `test_journey_4_maintainer_recovers.py`. Those are AC-10's two re-bindings, signed by door 5075 in `DOOR-AC10-b-r6-5075.md`, and not this unit's.
- The probe's `tools/stranger_sources.json` is byte-identical to AC-10's probe's (`cmp` 0).
- `check_source`: `PASS 14 files` on the probe and `PASS 14 files` on the tip. Each loaded its own tree's `stranger.py`.
- **SEALED ∩ diff = `[]`** for round 5, for the unit, and for the probe against main. The 12 SEALED entries were read from the probe's `tools/session.py`.

## (3) The SQL is unchanged
- From `BEGIN;` to the end, the only differing line against `bbdc90fe2`'s 0129 is the self-record: `- VALUES ('0129', '(computed by the apply harness at apply time)');` → `+ VALUES ('0131', …)`.
- Comment-stripped, ignoring blank lines: 29 = 29 lines, with the same single difference.
- That line has to move: L3's `test_each_migration_records_itself` requires it.
- The tip's file and the probe's file are byte-equal, sha256 `d64c8817dbab…`.
- **The harness on the probe** (`python3 -I -B`, `CONTAINER='spine-scratch-pg-5102'`): exit 0, 131 applied:
  - `• applied 0129_the_hardener_names_its_catalogs.sql · sha reconciled 919e8642d1ff…`;
  - `• applied 0130_an_ambiguous_send_reconciles_or_resends.sql · sha reconciled 14a7347293bb…`;
  - `• applied 0131_a_staged_event_is_kept.sql · sha reconciled d64c8817dbab…`;
  - each equals its file's own sha256 prefix;
  - AC-10's two 0130 probe lines, then `• 0131: a staged event is kept — …`, then `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.

## (4) Modules on the probe (worker 5102, each once, one per call)

| check | result |
|---|---|
| `test_migrations` | `Ran 10 tests in 0.553s` / `OK` |
| L3 and L6 by name | `test_migrations_exist_and_gapless … ok`, `L6: the ENUMERATED weakening spellings cannot land unreviewed. ... ok`, `Ran 2 tests in 0.278s` / `OK` |
| `test_migration_release` | `migration-release: current corpus 131 hashes and repeat verified`, `Ran 18 tests in 50.535s` / `OK` |
| `test_schema_immutability` | `Ran 6 tests in 26.984s` / `OK` |
| `test_staging_kept` (instrumented run) | `Ran 6 tests in 24.970s` / `OK`, 82 refusals |
| `test_stranger` (indexed copy of the probe, 1773 files) | `Ran 34 tests in 6.346s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 45.589s` / `OK` |
| apply harness | GREEN, as above |
| `archmap --check` on the probe | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 |
| person-data guard over `bbdc90fe2..593176d83` | `paths=15 added_lines=290 hits=0` |
| person-data guard over the probe merge against `d7e6c0bd2` | `paths=14 added_lines=911 hits=0`; controls: a look-alike domain `['email']`, a fictional pair `[]` |

- **The branch alone** (tip export), measured: `FAILED (failures=2)`, `AssertionError: 108 != 112 : the ENABLE ALWAYS TRIGGER anchor moved.` and `Lists differ: […, 128, 131] != […]`. It is red by construction, as stated.

## BLOCKING

**None.**

## Advisory

- **A1. The landing is the merged state, not this tip.**
  - The branch fails `test_migrations` on its own: gapless, and 108 against 112. Its CI will be red unless it is carried with the probe's resolution: `resolve_5100.py` over AC-10's landed tree, then the map regenerated.
  - Two `## 32 (provisional)` headings and this one stand side by side in the probe's register. The round-5 note says to read this one as 34, while its heading still reads 32. That is append-only by design; the hand numbers it at landing.

## Could not verify
- Remote refs and CI (Python 3.12). Nothing was fetched; that `659efeedd` is `main` rests on the brief and its `(#327)` subject.
- Not on my list, so not run: AC-10's `test_ac10_crash_replay`, `test_hardener_names_its_catalogs`, journeys 1–5, the six cleanup modules, `test_governed_handoff` and `test_rls_probe` on the probe. They rest on the maker's and door 5075's runs. My reading of AC-10's TRUNCATE witness under 0131 (above) is by reading only.
- Door 5101's round-4 verdict.

RULING 123: `[]` — round 5's diff (15 paths `--no-renames`), the unit's 14 files and the probe against AC-10's probe each intersect the 14 bound files in nothing. The probe's contract is byte-identical to AC-10's (the journey 3/4 re-bindings are AC-10's, signed by door 5075). `check_source` PASS on the probe and on the tip. SEALED ∩ diff `[]`.

SAFE
