*Saved verbatim by the orchestrating hand from door 5064's round-9 phase-1 SubagentHandback message (DOOR-APPEALS-b round 9, the read before the run word; interrupted by the usage limit at 19:44 and resumed at 20:57; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 20:59 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. The run word was given at 20:59; the full round-9 report follows in its own file.*

# READ — awaiting the run word

**DOOR 5064, round 9, phase 1.** The rulings-64(b)/89/235 and ruling-123 door over the appeals, `3ccfd87c5..edc2b102a` (`claude/appeals-recut-4976`), and over the merged probe `<S>/4976/r12/probe` at `d28928c9f`.

I am worker 5064, report-only. I wrote nothing in W, the probe or H, and fetched or pushed nothing. All reads of the probe went through `git -C <probe> archive` and `git show` into my own exports; nothing ran inside it. Clock (`date`, IST):
- phase 1 opened Tue Oct 13 19:41:39;
- the usage limit cut me at about 19:44;
- I resumed at 20:57:07 and stopped at 20:58:39.

**Phase-1 result: every reading agrees with the maker.** I found nothing weakened and nothing blocking. RULING 123 reads NO so far; the full verdict waits for phase 2.

## State, re-measured after the cut
- **W:** HEAD `edc2b102a94e9041dbf7a6d5182f474402f7fb09`, `status --porcelain --ignored` 0 lines (at 19:41 and again at 20:57).
- **The probe:** HEAD `d28928c9f03cd4dc69ef4b8903db5a363220d1ad`, parents `86aa496fb` and `051965c62`, `--ignored` porcelain 0, at both times. It is its own clone (origin `<S>/5100/r6/probe`).
- **Ancestry:**
  - `659efeedd` (main, HARDENER-1) is an ancestor of `86aa496fb`;
  - `051965c62` is an ancestor of both the probe and the tip;
  - MB-1 (`db89321a7`) is **not** in main (rc=1), so the appeals carry MB-1's register entries and main's register holds none of them (0 matches).
- **Containers named 5064:** 0. Load at 20:57: `{ 6.18 5.91 5.19 }`.
- **My scratch, reused after a check:**
  - `/private/tmp/claude-501/5064/xprobe` (from the probe at `d28928c9f`) and `xtip` (`edc2b102a`) were re-verified byte for byte against their commits: 1,799 and 1,781 files outside the walls, 0 differ or missing, 0 extra files (so no `__pycache__`).
  - `xbase` (`3ccfd87c5`, `packages db`) is also present.
  - `<S>/5064/r9/` holds `migcheck.py`, `harness5064.py`, `load_gate.sh` and the four delta name lists.
  - 0 walled directories and 0 `DOSSIER` / `crucible/ANSWERS*` / `.env` names in either export.
- **Read whole:** the maker's round-12 and round-11 reports, my round-8 report, `DOOR-STAGING1-b-r5-5102.md` (its tools and export method are my model), and door 5063's round-4, round-6 and round-8 signing lines.

## Nothing weakened, `3ccfd87c5 → edc2b102a` (6 commits, 7 files)
- **`test_migrations.py` and `db/apply_harness.py`** are never touched by the unit: `git diff --name-only a2eed0dfb..edc2b102a` over both is empty. The probe merge leaves them, and `sqltext.py`, unchanged against `86aa496fb` (`diff --quiet` rc=0).
- **No harness probe names 0132.**
- **`test_appeals`:** 203 → 206 sites by my AST walk; **none removed**. The 3 added pin the seal-fault warning:
  - `assertLogs(… 'WARNING')`;
  - the exact line `receipt door: the seal failed (OperationalError) on card <id>`;
  - `assertFalse` that the line carries her receipt or her words.
  - This is my round-8 A1, cured.
- **`test_damper`:** 171 → 171. The only change is the plan test's message, "0129 built" → "0132 built". The assertion itself (`assertRegex(plan, 'using appeals_by_clock\b', …)`) is unchanged.
- **Every Python file of the delta, by assertion count:** `app.py` 0 → 0, `damper.py` 0 → 0, `test_appeals.py` 200 → 203 (simple count), `test_damper.py` 164 → 164.
- **`app.py`'s change:** the catch splits. `HTTPException` still passes silently; `psycopg.Error` now logs a warning by class and card only. It is wider for observability, with the same answer to her.

## On the probe, with its own code (`r9/migcheck.py`)
- **The corpus:** 132 migrations (0001..0132), gapless `True`.
- **ALWAYS:** 112 = 0001..0129 **107** + 0130 **3** + 0131 **2** + 0132 **0**, through the probe's own `sqltext.strip_comments`. RLS 64.
- **The anchor assertions:** the source holds one ALWAYS assertion, `for s in stripped), 112,`, and one RLS assertion at 64.
- **0132's SQL**, with comments and blank lines removed, is exactly:
  - `BEGIN;`
  - `CREATE INDEX appeals_by_clock ON spine.appeals (tenant_id, created_at);`
  - `INSERT INTO spine.schema_migrations … VALUES ('0132', …);`
  - `COMMIT;`
- **The allowlist** (`ALLOWED_WEAKENINGS`, source literal): 66 keys, no duplicates, tail `'0109', '0129', '0130', '0131'`; `'0132'` is absent.
  - L6 reads `allowed = [… for a in ALLOWED_WEAKENINGS.get(version, [])]` (`test_migrations.py:1754`), so a missing key means empty, and 0132 is lawfully absent.
  - L6 per migration: 0129 `['CREATE OR REPLACE FUNCTION']` = allowed; 0130 `['CREATE OR REPLACE FUNCTION', 'DROP CONSTRAINT']` = allowed; 0131 `[]` = `[]`; 0132 `[]` = `[]`.
- **`KNOWN_WIDENINGS`:** 10 rows, no duplicates.
- **The register** (407,797 bytes):
  - `86aa496fb`'s register (288,700 bytes) is a byte prefix (`True`);
  - `659efeedd`'s (196,398 bytes) is a byte prefix (`True`);
  - it ends with the appeals' whole addition over `a2eed0dfb` at `051965c62` (119,097 bytes, `True`), with nothing between the two (`b''`).

## Ruling 123 and SEALED (bound and sealed lists read from the probe export's own files)

| delta | files changed | ∩ the 14 bound files | ∩ SEALED (12) |
|---|---|---|---|
| the unit, `a2eed0dfb..051965c62` | 48 | journeys 1 and 5 | `[]` |
| this round, `3ccfd87c5..edc2b102a` | 7 | `[]` | `[]` |
| the probe against `86aa496fb` | 48 | journeys 1 and 5 | `[]` |
| the probe against `659efeedd` | 72 | journeys 1, 3, 4 and 5 | `[]` |

- **Door 5063's signatures, read:**
  - Round 6: "**I sign `packages/spine/tests/test_journey_1_member_reports.py`'s bytes at `754072608c3c362de18dc1012e740428e37100d13335e8f91b8d408a78526a5d` on this base (`db89321a7`, tip `82fb510fa`).**"
  - Round 4: "**I sign `packages/spine/tests/test_journey_5_verifier_establishes.py`'s bytes at `01591afc7dd4af6929c1535fca92eef0781a8c496b18ec9b4c17df0dd4ed9abb` on this base.**"
  - Round 8: "my signature at `754072608…` stands on this tip. Journey 5 also did not move, and my signature over it stands too."
- **The digests, by `shasum`:** journey 1 is `754072608c3c362d…` and journey 5 is `01591afc7dd4af69…` at `edc2b102a`, at `051965c62` and on the probe alike.
- **The probe's `tools/stranger_sources.json`, each bound line traced to its source:**
  - journeys 3 and 4 (`0d02dd2609c9…`, `58cf8c9fb3ed…`) equal the STAGING-1/AC-10 probe's and were moved only by it;
  - journeys 1 and 5 equal the appeals' (`051965c62`) and were moved only by them. Journey 1 merged clean: main's line equals `a2eed0dfb`'s.
  - Every other key (`reviewed_base`, `required_ids`) equals `86aa496fb`'s.
- **check_source:** `PASS: 14 files, required_ids 6 reviewed_base ac26388c` on the probe export, and the same on the tip export.

**RULING 123 (phase-1 reading): NO, pending phase 2.** The only bound files moved are journeys 1 and 5, each at bytes door 5063 signed, and the contract reproduces.

## Prepared for phase 2 (nothing run)
- **Scripts:**
  - `r9/harness5064.py` imports the probe export's `db/apply_harness.py`, sets `CONTAINER = "spine-scratch-pg-5064"`, asserts the `-5064` suffix, and then runs `main()`. The harness would otherwise `docker rm -f -v` the bare `spine-scratch-pg`.
  - The image `pgvector/pgvector:pg18` is local (`docker image inspect` gives `sha256:2ba9ca5f2e7da…`), so the harness will not pull.
  - `r9/load_gate.sh` prints the 1-minute load and, if it is above 10, waits up to one minute in 10 s steps.
  - `r9/migcheck.py` is as above. `<S>/5064/pii_scan.py` is the person-data guard.
- **The indexed copy:** `/private/tmp/claude-501/5064/xidx`, an APFS clone of `xprobe` with `git init` and `add -A`, lists 1,799 files and 0 walled names.
- **The modules I will run on my probe export, one per shell call, `SPINE_TEST_WORKER=5064`, with `load_gate.sh` before each:**
  1. `test_migrations`
  2. L3 and L6 by name (`test_migrations_exist_and_gapless`, and the L6 enumerated-weakening test)
  3. `test_migration_release`
  4. `test_schema_immutability`
  5. `test_stranger` (on the indexed copy)
  6. `test_appeals`
  7. `test_suite_integrity`
  8. the apply harness once, via `harness5064.py`, with `CONTAINER='spine-scratch-pg-5064'`
  9. the person-data guard over `a2eed0dfb..051965c62` and over `3ccfd87c5..edc2b102a`
- **At close:** 0 containers named 5064, every export and the indexed copy deleted, W and the probe re-measured.

## Findings so far
- **BLOCKING:** none.
- **Advisory (provisional): the branch alone is red by construction.** It holds 0001–0128 plus 0132, without 0129–0131. The maker discloses this, and it lands only as the merged state. Phase 2 measures that merged state.
- **Could not verify (yet):**
  - every module run (phase 2);
  - CI's Python 3.12, the full oracle and a real browser (never on my list);
  - door 5063's round-9 read.

Awaiting the hand's word `run`.
