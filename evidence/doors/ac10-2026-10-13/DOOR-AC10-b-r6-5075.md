*Saved verbatim by the orchestrating hand from door 5075's round-6 SubagentHandback message (DOOR-AC10-b round 6: rulings 64(b)/89/235 and 123 over AC-10's re-key `b999170f4..77b93485c` and the probe merge `d7e6c0bd2`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:39 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5075, round 6: rulings 64(b)/89/235 and 123 over AC-10's re-key `b999170f4..77b93485c` (two commits) on `claude/ac10-crash-5021`, and over the probe merge `d7e6c0bd2` (main `659efeedd` + `77b93485c`). Report-only.

**Verdict: SAFE.** I sign both journey re-bindings: each journey changes only `0129` → `0130` in its docstring or one comment, and nothing that runs moved. On the merged tree every module I ran is green and the apply harness is GREEN. No checker is weakened. The branch on its own fails `test_migrations`, as the maker says it must; it lands only merged.

**What I measured first.** I read the clock with `date`: 18:25:57 IST at the start, 18:38:26 IST at the close, 2026-10-13.
- W HEAD was `77b93485cb72ea114db6bce77ee12e40d68de54b` at start and close. `status --porcelain --ignored | wc -l` gave `0` both times.
- The probe (`…/scratchpad/5021/r6/probe`): HEAD `d7e6c0bd2784a90348f86867f471072c4295ce63`, parents `659efeedd` and `77b93485c`, porcelain `0` at start and close.
- **I wrote nothing in the probe.** I ran every check from my own `git archive` export of `d7e6c0bd2`. I also exported `77b93485c`, `b999170f4` and `659efeedd`, each with `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`; the walled-name count was `0` for all four.
- Containers named 5075: `0` at start and close.
- H now shows ` M exchange/digests/cost-ledger-2026-10-11.md` and `?? exchange/session-2026-10-11-claude/lock-bundle-5116/`. That is the hand's, and I left it alone.
- I read the maker's round-6 report in full.

## 1 — Ruling 123: the two re-bindings

**Journey 3** (`b16876069b4119d7…` → `0d02dd2609c9acc9…`).
- `git diff b999170f4..77b93485c` shows 6/6 lines. Five are in the module docstring (the ⑤ table row and four prose lines) and one is a comment (`# record says exactly that. Since 0130 …`).
- AST with docstrings removed (comments never reach it): **identical** to `b999170f4`'s. Exactly one string constant changed, the module docstring, and only by `0129` → `0130`.

**Journey 4** (`32dd9a5c376c0f24…` → `58cf8c9fb3ed6ea2…`).
- 1/1 line, in the module docstring ("PROVISIONAL 60 s); 0130 lets an ambiguous row leave …").
- AST with docstrings removed: **identical**. One string constant changed, only by `0129` → `0130`.

**Digests.**
- The tip's and the probe's files hash to `0d02dd2609c9acc9185d8ba4a409ddfad44846664c9211720cb0ed474924f1ef` and `58cf8c9fb3ed6ea293161a7bf85cb199cf452416bb2bd23a03fc26172c6f95d4`, equal to the contract.
- The probe's contract is byte-identical to the branch's (`cmp` 0).
- Going `b999170f4` → tip, and going `659efeedd` → probe, the only keys that move are those two. `reviewed_base` and `required_ids` are unchanged.
- `check_source()`: `PASS` on the probe, `PASS` on the branch.

**The refusals, reproduced in a copy of the probe export.**
- With neither journey re-bound: `check_source` raised `Refused: … test_journey_3_recipient_guided.py`, exit 1. `test_stranger` gave `Ran 34 tests in 1.397s` / `FAILED (errors=44)`, with all 44 naming journey 3.
- With only journey 3 re-bound: `Ran 34 tests in 1.417s` / `FAILED (errors=44)`, all 44 naming `test_journey_4_maintainer_recovers.py`.
- I restored the copy (`cmp` 0).
- The order rests on the maker's record; the re-key commit is dated 18:08:18 +05:30.

**Ruling 123, condition 1.** I read both files' changes in full, and I sign both re-bindings as this round's second door. My round-5 answer was "not engaged". This round both bindings moved, and neither binds bytes that change behaviour.

## 2 — Runtime text that moved

- **No test, code or tool keys on the old wording.** `grep` over the probe's `*.py`, `*.sql`, `*.ts`, `*.tsx` and `*.json` finds no "not 0129's", no "harness 0129 probe", no "2026-09-30, 0129)" and no `0129_an_ambiguous`.
- **The new text appears once each:** `send.py:1979` (the ERROR string), `apply_harness.py:1472` (`resolved_reason`) and `0130_…sql:400` (the column comment).
- **No witness asserts the ERROR phrase.** Nothing under `tests/` matches "a trigger not" or "refused delivery"; the witnesses match the delivery id and the trigger's sentence.
- **No test reads the reason column's catalog comment.** The only `obj_description` readers in the tree target `spine.forbid_notice_content_change_after_approval()`, `console.queue` and `spine.endpoint_suppressions`.
- **What the merged schema installs** (fresh database from the probe export, worker 5075, `r6/tools/catalog.py`):
  - the reason comment ends `…(outcome_unknown — ruling 131 of 2026-09-30, 0130). Never free text…`: it names 0130 (`True`) and not 0129 (`False`);
  - `schema_migrations` holds `0128`, `0129` and `0130`, 130 rows in all;
  - AC-10's three triggers are present, and the resend function carries both constraint names (`True`).
- **The harness run** printed `• applied 0130_an_ambiguous_send_reconciles_or_resends.sql · sha reconciled 14a7347293bb…`, which equals the file's own sha256/16.

## 3 — Nothing weakened (64(b)/89/235)

**`test_migrations.py`.**
- **Branch, `b999170f4` → tip (AST):** 10 tests and 34 calls on both sides, markers 0 → 0. The only changed call is the anchor `109` → `110`.
- **Probe against main `659efeedd` (AST):** 10 tests and 34 calls on both sides. The only changed call is main's `107` → `110`.
  - The resolved file holds **one** anchor assertion (`:1889`, `110`).
  - The allowlist literal has 65 keys with **no duplicate key**: `"0129"` at `:1334`, `"0130"` at `:1413`.
  - `KNOWN_WIDENINGS` has 10 rows, no duplicates.
- **Measured with each tree's own `strip_comments` (`r6/tools/mig6.py`):**

| corpus | migrations | ALWAYS | ENABLE RLS |
|---|---:|---:|---:|
| main `659efeedd` | 129 | 107 | 64 |
| the branch | 129 | 109 | 64 |
| the probe | 130 | **110** | 64 |

  - 0129, the hardener's: ALWAYS 1; `_WEAKENING` `['CREATE OR REPLACE FUNCTION']` equals its key.
  - 0130, AC-10's: ALWAYS 3; `['CREATE OR REPLACE FUNCTION', 'DROP CONSTRAINT']` equals its key.
  - Main's `"0129"` value and its authorization comment are preserved byte for byte in the probe; every main key keeps its value; main's `KNOWN_WIDENINGS` is a subset, and the probe adds only the `0130` row.
  - So 110 is the right anchor for the merge. Dropping main's `107` assertion is lawful: one count cannot satisfy two assertions.
- **The branch alone**, run from the tip export: `FAILED (failures=2)`, `AssertionError: 109 != 110` and `test_migrations_exist_and_gapless` (`… 128, 130] != …`). It fails by construction, as the maker says.
- **HARDENER-1's 0129** replaces only `spine.harden_graph_ri()`, with a pinned `search_path`. It does not touch any function or table AC-10's 0130 replaces.

**The matrix's `LAW`** (`:83`) now points at `0130_…sql`.
- The body `_law()` pins (the first `AS $$…$$;`) differs from round 5's in two comment lines only.
- The 7 RAISE sentences it parses are **identical**.
- I did not run the matrix this round; it is not on my list. The maker reports 16 green on the probe.

**The register.**
- On the branch: `68 0`, and round 5's register is a byte-prefix of the branch's.
- On the probe: `224 0` against main, and main's register is a byte-prefix of the probe's (`True`).
- The round-6 note quotes my round 5 (`:5` "**Verdict: SAFE.**", `:122` "**None.**", `:140` "RULING 123: not engaged (measured)") and 5074's (`:5`, `:146`). All five quotes match the saved files.
- Two entries headed `## 32 (provisional)` now stand side by side (`:727` HARDENER-1, `:762` AC-10). The note says the hand numbers this one at landing.

**SEALED ∩ diff = `[]`**, for the branch (18 paths, rename both sides) and for the probe against main (19 paths). The 12 SEALED entries were read from the probe's `tools/session.py`.

## 4 — Ruling 235: the unit's own witness, once, on the probe

- `test_ac10_crash_replay`: `Ran 17 tests in 151.040s` / `OK`.
- The table reads `AC-10 crash-replay table — SEED 20261011, 100 trials per point per channel, 1000 rows`, with no SMOKE line and 0 FAILED rows: 400 driven once / 301 resent once / 151 reconciled / 148 duplicate visible and linked. That is unchanged from rounds 3–5.
- Its 0130 references are five lines, all docstrings (`:905`, `:907`, `:962`, `:974`, `:1095`); no `0129` remains in it.

## 5 — Modules on the probe, once each, one per call, worker 5075

The capture times show the runs were one after another (18:30:14 → 18:36:17).

| module | result | exit |
|---|---|---|
| `test_migrations` | `Ran 10 tests in 0.493s` / `OK` | 0 |
| `test_migration_release` | `migration-release: current corpus 130 hashes and repeat verified` · `Ran 18 tests in 41.693s` / `OK` | 0 |
| `test_stranger` (an indexed copy of the probe: 1771 files, equal to the probe tree outside the walls) | `Ran 34 tests in 5.136s` / `OK` | 0 |
| `test_journey_3_recipient_guided` | `Ran 1 test in 30.016s` / `OK` | 0 |
| `test_journey_4_maintainer_recovers` | `Ran 1 test in 28.189s` / `OK` | 0 |
| `test_schema_immutability` | `Ran 5 tests in 19.722s` / `OK` | 0 |
| `test_suite_integrity` | `Ran 6 tests in 40.616s` / `OK` | 0 |
| apply harness (`python3 -I -B`, `spine-scratch-pg-5075`) | `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`; both migrations applied and sha-reconciled; the three 0130 probe lines printed | 0 |

- `archmap --check` on the probe export: byte-equal, exit 0.
- **The person-data guard.** Over `b999170f4..77b93485c`: `clean over 561 added line(s) in 17 file(s)`; `--no-renames` counts the renamed file's 406 lines whole, as the maker explains. Over the probe merge against `659efeedd`: `clean over 2795 added line(s) in 19 file(s)`.
- **Another worker's container,** `spine-scratch-pg-5100`, was running during my harness run. It was not mine, and I did not touch it.

## BLOCKING

**None.**

## Advisory

- **A1. This branch cannot land by itself.** It fails `test_migrations` (gapless, and 109 against 110), and a merge with main conflicts in `test_migrations.py`, the register and the map.
  - The landing has to carry the probe's resolution: `resolve_5021.py`, then regenerate the map.
  - The maker's alternative is to merge `659efeedd` into the branch first, which leaves the PR head green on its own.
  - Either way, CI on the branch as it stands will be red. The landing is a merged state, not this tip.

## Could not verify

- Door 5074's round-6 verdict.
- The maker's clocks for the refusals: its report gives no times. I reproduced both refusals; I could not see when they were first recorded.
- `test_delivery_receipt_matrix`, `test_hardener_names_its_catalogs`, `test_fictional_register`, the web suite and the remaining modules: not on my list this round. They rest on the maker's runs.
- Remote refs and CI's Python 3.12. Every run here used local `python3` 3.14.3.

RULING 123: `packages/spine/tests/test_journey_3_recipient_guided.py` (`b16876069b4119d7…` → `0d02dd2609c9acc9…`) — NO; `packages/spine/tests/test_journey_4_maintainer_recovers.py` (`32dd9a5c376c0f24…` → `58cf8c9fb3ed6ea2…`) — NO. Both re-bindings signed: each binds only reviewed bytes whose single change is `0129` → `0130` in a docstring or comment, and the instrument is not weakened.

SAFE
