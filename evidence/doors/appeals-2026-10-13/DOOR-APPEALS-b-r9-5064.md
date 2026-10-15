*Saved verbatim by the orchestrating hand from door 5064's round-9 SubagentHandback message (DOOR-APPEALS-b round 9: rulings 64(b)/89/235 and 123 over the appeals' `3ccfd87c5..edc2b102a` and the probe `d28928c9f`; phase 2 on the hand's run word; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 21:07 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5064, round 9: rulings 64(b)/89/235 and 123 over the appeals' rounds 10–12, `3ccfd87c5..edc2b102a`, and the merged probe `<S>/4976/r12/probe` at `d28928c9f`

I am worker 5064, report-only. I wrote nothing in W, the probe or H; fetched, pushed and pulled nothing; ran no `gh`; and ran nothing inside the maker's probe. All reads went through `git archive` / `git show` into my own exports. Clock (`date`, IST):
- phase 1 opened Tue Oct 13 19:41:39;
- the usage limit cut me at about 19:44, and I resumed at 20:57:07;
- the interim report was handed back at about 20:58;
- phase 2 ran on your word from 20:59:51 and closed 21:04:22.

**Verdict: SAFE, and RULING 123: NO.** No blocking finding.
- **Nothing weakened.** Rounds 10–12 remove no assertion. The appeals never touch `test_migrations.py` or the apply harness.
- **The merged probe is green** on every module I named, and the harness is GREEN on 132 migrations.
- **The re-binding.** The only bound files moved are journeys 1 and 5, at bytes door 5063 signed.

## State (measured)
- **W:** HEAD `edc2b102a94e9041dbf7a6d5182f474402f7fb09`, `status --porcelain --ignored` 0, at 19:41, 20:57, 20:59 and 21:04.
- **The probe:** HEAD `d28928c9f03cd4dc69ef4b8903db5a363220d1ad` (parents `86aa496fb` and `051965c62`), `--ignored` porcelain 0, at the same four times.
- **Exports:** `xprobe` (`d28928c9f`) and `xtip` (`edc2b102a`) were verified after the cut byte for byte against their commits: 1,799 and 1,781 files outside the walls, 0 differ, 0 extra. `xbase` (`3ccfd87c5`), and `xidx`, an indexed copy of `xprobe` (1,799 files, 0 walled names).
  - 0 walled directories and 0 `DOSSIER` / `ANSWERS` / `.env` names in any export.
  - No `__pycache__` was written (`find` gives 0 before deletion).
  - All are deleted (`ls` answers "No such file or directory").
- **Containers named 5064:** 0 at start and at close. The release test cleaned its own `spine-intake-test-pg-5064`; the harness removed `spine-scratch-pg-5064`.
- **Ancestry:**
  - `659efeedd` (main) is in `86aa496fb`;
  - `051965c62` is in both the probe and the tip;
  - MB-1 (`db89321a7`) is not in main, so the appeals carry MB-1's register entries, and main's register holds none of them.

## (1) Nothing weakened, `3ccfd87c5 → edc2b102a` (6 commits, 7 files)
- **Untouched by the unit:** `test_migrations.py` and `db/apply_harness.py` (`git diff --name-only a2eed0dfb..edc2b102a` over both is empty). The probe leaves both, and `sqltext.py`, unchanged against `86aa496fb` (`diff --quiet` rc=0).
- **No harness probe names 0132.**
- **Assertion multisets, by AST:**

| module | sites | removed | added |
|---|---|---|---|
| test_appeals | 203 → 206 | none | 3, my round-8 A1 cured: `assertLogs(…, 'WARNING')`, the exact line `receipt door: the seal failed (OperationalError) on card <id>`, and `assertFalse` that it carries her receipt or her words |
| test_damper | 171 → 171 | none | none; only the message moved, "0129 built" → "0132 built"; `assertRegex(plan, 'using appeals_by_clock\b', …)` is unchanged |

- **Every Python file of the delta, by assertion count:** `app.py` 0 → 0, `damper.py` 0 → 0, `test_appeals.py` 200 → 203, `test_damper.py` 164 → 164.
- **`app.py`:** `HTTPException` still passes silently; `psycopg.Error` now logs a warning by class and card. Her answer is unchanged.
- **The re-key `8d9a76ba6`:**
  - The file was renamed 0129 → 0132 and line 1 struck and dated.
  - `VALUES ('0129'` → `('0132'`.
  - The comment in `damper.py` and the message in `test_damper.py` changed.
  - Nothing else in the file names the number.

## (2) The probe, with its own code (`r9/migcheck.py`)
- **The corpus:** 132 migrations (0001..0132), gapless `True`.
- **ALWAYS:** 112 = 0001..0129 **107** + 0130 **3** + 0131 **2** + 0132 **0**, measured through the probe's own `sqltext.strip_comments`. RLS 64.
- **The anchor assertions:** the source holds one ALWAYS assertion, `for s in stripped), 112,`, and one RLS assertion at 64.
- **0132's SQL**, comments and blanks removed, is exactly `BEGIN;` · `CREATE INDEX appeals_by_clock ON spine.appeals (tenant_id, created_at);` · `INSERT INTO spine.schema_migrations … VALUES ('0132', …);` · `COMMIT;`.
- **`ALLOWED_WEAKENINGS`** (source literal): 66 keys, no duplicates, tail `'0109', '0129', '0130', '0131'`, with `'0132'` absent.
  - L6 reads `ALLOWED_WEAKENINGS.get(version, [])` (`test_migrations.py:1754`), so a missing key means empty.
  - L6 per migration: 0129 `['CREATE OR REPLACE FUNCTION']`, 0130 `['CREATE OR REPLACE FUNCTION', 'DROP CONSTRAINT']`, 0131 `[]` and 0132 `[]`, each equal to what is allowed.
- **`KNOWN_WIDENINGS`:** 10 rows, no duplicates.
- **The register** (407,797 bytes):
  - `86aa496fb`'s (288,700 bytes) and `659efeedd`'s (196,398 bytes) are byte prefixes;
  - it ends with the appeals' whole addition over `a2eed0dfb` at `051965c62` (119,097 bytes), with nothing between the two.

## (3) Ruling 123 and SEALED

| delta | files changed | ∩ the 14 bound files | ∩ SEALED (12) |
|---|---|---|---|
| the unit, `a2eed0dfb..051965c62` | 48 | journeys 1 and 5 | `[]` |
| this round, `3ccfd87c5..edc2b102a` | 7 | `[]` | `[]` |
| the probe against `86aa496fb` | 48 | journeys 1 and 5 | `[]` |
| the probe against main `659efeedd` | 72 | journeys 1, 3, 4 and 5 | `[]` |

- **Door 5063's signatures, read verbatim:**
  - Round 6: "**I sign `packages/spine/tests/test_journey_1_member_reports.py`'s bytes at `754072608c3c362de18dc1012e740428e37100d13335e8f91b8d408a78526a5d` on this base (`db89321a7`, tip `82fb510fa`).**"
  - Round 4: "**I sign `packages/spine/tests/test_journey_5_verifier_establishes.py`'s bytes at `01591afc7dd4af6929c1535fca92eef0781a8c496b18ec9b4c17df0dd4ed9abb` on this base.**"
  - Round 8 repeats that both stand.
- **The digests, by `shasum`:** journey 1 `754072608c3c362d…` and journey 5 `01591afc7dd4af69…`, at `edc2b102a`, at `051965c62` and on the probe alike.
- **The probe's contract, each bound line traced:**
  - journeys 3 and 4 equal the STAGING-1/AC-10 probe's (`0d02dd2609c9…`, `58cf8c9fb3ed…`) and were moved only by it (door 5075's re-bindings);
  - journeys 1 and 5 equal the appeals' and were moved only by them; journey 1 merged clean;
  - `reviewed_base` and `required_ids` are unchanged.
- **check_source:** `PASS: 14 files, required_ids 6 reviewed_base ac26388c` on the probe export, and the same on the tip export.

## (4) Phase 2 runs (`SPINE_TEST_WORKER=5064`, one per shell call, `load_gate.sh` first)

| # | check | 1-minute load before | result |
|---|---|---|---|
| 1 | `test_migrations` | 4.79 (20:59:59) | `Ran 10 tests in 0.437s` / `OK` |
| 2 | L3 and L6 by name | 4.25 (21:00:32) | `test_migrations_exist_and_gapless … ok`, `L6: the ENUMERATED weakening spellings cannot land unreviewed. ... ok`, `Ran 2 tests in 0.117s` / `OK` |
| 3 | `test_migration_release` | 4.25 (21:00:32) | `migration-release: current corpus 132 hashes and repeat verified`, `Ran 18 tests in 37.479s` / `OK` |
| 4 | `test_schema_immutability` | 5.01 (21:01:10) | `Ran 6 tests in 18.162s` / `OK` |
| 5 | `test_stranger` (indexed copy) | 4.67 (21:01:28) | `Ran 34 tests in 4.744s` / `OK` |
| 6 | `test_appeals` | 4.46 (21:01:33) | `Ran 42 tests in 41.087s` / `OK` |
| 7 | `test_suite_integrity` | 7.16 (21:02:15) | `Ran 6 tests in 38.584s` / `OK` |
| 8 | apply harness (`r9/harness5064.py`, `CONTAINER='spine-scratch-pg-5064'`) | 7.43 (21:02:54) | exit 0 (see below) |
| 9 | the person-data guard | 8.79 (21:04:00) | `a2eed0dfb..051965c62`: 48 paths, 9,862 added lines, findings `[]`; `3ccfd87c5..edc2b102a`: 8 paths (the rename counts twice with renames off), 238 added lines, findings `[]` |

- **The harness:** `ROOT …/xprobe/db migrations 132 container spine-scratch-pg-5064`, then:
  - `• applied 0129_the_hardener_names_its_catalogs.sql · sha reconciled 919e8642d1ff…`
  - `• applied 0130_an_ambiguous_send_reconciles_or_resends.sql · sha reconciled 14a7347293bb…`
  - `• applied 0131_a_staged_event_is_kept.sql · sha reconciled c429cad1bbeb…`
  - `• applied 0132_the_appeal_count_has_an_index.sql · sha reconciled 8719f14e0c72…`
  - `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`
  - It pulled nothing; the image was local.
- **The load stayed under 10 throughout**, so no bounded wait was needed.
- **One disclosure: items 2 and 3 started in the same second** (21:00:32), because I issued them in one batch. L3/L6 is static, with no database (0.117 s), so it could not collide with the release test's container. Every later item started after the previous one ended.
- **Person-data count:** my 9,862 against the maker's 9,859 comes from a different line-counting script; both find nothing.
- **No receipt printed:** my 8 logs hold three 43-character runs. All three are snake_case migration-name fragments in the harness log (masked `005…ved`, `006…red`, `006…son`, identifier-shaped). No receipt is printed in any log.

## BLOCKING
**None.**

## Advisory
- **A1. The branch alone is red by construction.**
  - It holds 0001–0128 and 0132, without 0129–0131, so the gapless and release laws refuse it on its own (the maker measured this in round 11).
  - It lands only as the merged state, which I measured green above.
  - The landing must carry the register, map and contract resolution exactly as on the probe (`<S>/4976/resolve_4976.py`).

## Could not verify
- **Other oracles:** CI's Python 3.12 (everything here ran on 3.14.3), the full oracle, a real `tools/stranger.py` replay, and a real browser.
- **Modules not on my list:** journeys 1 and 5, `test_damper`, `test_member_door` and `test_human_act_actor` on the probe. The maker ran them; I did not.
- **Door 5063:** I have not seen its round-9 read.

**RULING 123: NO.** The bound files the unit moves are journeys 1 and 5 alone, each at the bytes door 5063 signed (`754072608…`, `01591afc…`). The probe's other bound lines come from AC-10's signed re-bindings. `check_source` PASSes on the probe and on the tip, and SEALED ∩ diff is `[]`.

SAFE
