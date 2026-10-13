*Saved verbatim by the orchestrating hand from door 5063's round-9 phase-1 SubagentHandback message (DOOR-APPEALS-a round 9, the read before the run word; interrupted by the usage limit at 19:44 and resumed at 20:57; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 21:03 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. The run word was given at 21:03, with both optional items; the full round-9 report follows in its own file.*

# READ — awaiting the run word

**Door 5063, round 9, phase 1:** the ordinary door over the appeals at `3ccfd87c5..edc2b102a` and the probe `d28928c9f`.

I am report-only. I edited, committed, pushed and fetched nothing, ran no `gh`, ran no module, started no container, and wrote nothing in H, W or the probe. Every write is under `<S>/5063/r9/`.

The first stretch ran from 19:41:41 until the usage limit cut me off at about 19:44. I resumed at 20:57:00 and stopped at 21:02:38 IST, all times read with `date`. I reused my scratch from before the cut, `s/reg-base.md` and `s/reg-tip.md`, after checking that each one's `git hash-object` equals the blob of the register at `3ccfd87c5` and at `edc2b102a`.

## State, measured twice (19:41:41 and 21:02:38)

**W:**
- HEAD is `edc2b102a94e9041dbf7a6d5182f474402f7fb09`.
- `status --porcelain --ignored` shows 0 entries.
- `3ccfd87c5..edc2b102a` holds 6 commits and 0 merges: `19a181d1c`, `6032737f6`, `1f069b85a`, `8d9a76ba6`, `051965c62`, `edc2b102a`.

**The probe:**
- HEAD is `d28928c9f03cd4dc69ef4b8903db5a363220d1ad`.
- Its parents are `86aa496fba934cff09af536505f5455f8ead4f50` and `051965c628f62bc7ee2b21c47865b6577d8bf846`.
- `status --porcelain --ignored` shows 0 entries.
- `objects/info/alternates` holds one line, the shared object store.

**Containers named 5063:** 0. The 1-minute load was 6.38 at 20:57 and 7.61 at 21:02.

## Verified by reading

**1. The delta.**
- 8 paths without rename detection: +239 −58 in total, and +158 −0 on the register.
- 0 walled names, 0 sealed files and 0 of the 14 bound files are in it.
- No sealed file is touched in `a2eed0dfb..edc2b102a` or in probe `86aa496fb..d28928c9f` either. The sealed list is `tools/session.py:108-121`, plus `1_Vision.md`, `CAMPAIGN_CONTRACT.md` and `CLAUDE.md`.

**2. Round 10's code (`19a181d1c`, `6032737f6`), read whole.**
- In `app.py`, the catch in `_contest_from_page` is split at tip lines 692–703:
  - `except HTTPException: pass`;
  - `except psycopg.Error as exc:` logs `"receipt door: the seal failed (%s) on card %s"` with the exception's class and `st.card_id`.
  - `logging` is imported at `app.py:17`.
  - `card_id` is a field of `receipt_door.Status`, at `receipt_door.py:257-259`, marked "never rendered".
  - The log line carries no words and no receipt.
- My round-8 A1 is cured. The comment at the seal call (`app.py:689-691`) now reads "It records that the deflection was SENT, not that she saw it".
- The witness is at `test_appeals.py:594-652`.
- **Assertion multisets by AST** (`s/ast_ms.txt`):
  - test_appeals goes 200 → 203, with 0 removed. The three added are the `assertLogs`, the exact one-line `logs.output`, and "no receipt or words in the log".
  - test_damper stays at 164, one removed and one added. The only change is the `assertRegex` message at `:1222-1225`, 0129 → 0132; the pattern `using appeals_by_clock\b` is unchanged.

**3. The re-key `8d9a76ba6`, read whole, at every site.**
- **The migration:**
  - `git mv` to `0132_the_appeal_count_has_an_index.sql`.
  - Line 1 now reads 0132. Lines 2–7 are the struck, dated RE-KEYED paragraph.
  - The self-record at `:49` reads `VALUES ('0132', …)`.
  - The SQL from `BEGIN;` is unchanged: one `CREATE INDEX` at `:46`.
  - sha256 is `8719f14e0c728db1…`. The blob `b1d8422ea` is identical at W's tip, at `051965c62` and at M.
- **`damper.py:486`** reads 0132.
- **`ARCHITECTURE_MAP.md:1323`** carries the row. The branch count stays `**129 migrations**` (`:1191`).
- **Every remaining `0129` outside the register**, by `git grep` over the tip with the walls excluded:
  - the 0132 header's history lines 2–16;
  - `appeal.py:14`, `:156` and `:227`, all three inside `~~…~~`.
  - The other hits are 0129 as part of commit shas, digests or other units' history.
- **`test_migrations.py`** has no key, and needs none: L6 reads `ALLOWED_WEAKENINGS.get(version, [])` (probe `:1754`). `"0129"` is at `:1334`, `"0130"` at `:1413` and `"0131"` at `:1447`.
- **The harness** has no probe that names this migration, and at M it is byte-equal to `86aa496fb`'s.

**4. The notes are append-only.**
- The register at `3ccfd87c5` is a byte-prefix of the tip's (`cmp` rc=0). The register goes from 1,575 to 1,733 lines: +31, +50 and +77, all −0.
- **The quotes of my round-8 report are exact:**
  - "**Verdict: SAFE.**" (`DOOR-APPEALS-a-r8-5063.md:7`; `grep -F` count 1);
  - 5064's "**Verdict: SAFE, and RULING 123: NO.**" (their `:7`);
  - the seal-call comment, which matches `app.py`.
- The round-11 and round-12 notes do not quote my report. They cite only my signatures: journey 1 at `754072608…` and journey 5 at `01591afc…`.

**5. The probe merge, from git objects only** (`s/merge_check.py`, output in `s/merge_check.txt`).
- The merge-base is `a2eed0dfb`. 45 files changed on the probe side, 48 on the appeals' side, and 5 on both.
- **Auto-merged:** `test_damper.py` and `test_human_act_actor.py` were changed on both sides. Each carries the same patch over both bases, as added and removed line multisets in both directions: `True`, `True`.
- **Every other file** equals the side that moved it. Exceptions: `[]`. M differs from `86aa496fb` only in files the appeals changed (48), and from `051965c62` only in files the probe side changed.
- **The register:**
  - M is exactly `86aa496fb`'s register followed by the appeals' 119,097-byte addition over `a2eed0dfb`: `M == P1 + addition` is `True`, with an empty separator.
  - It begins with main's register.
  - It is +931/−0 against `86aa496fb`.
- **The contract, `tools/stranger_sources.json`:**
  - journeys 3 and 4 come from `86aa496fb`: `0d02dd26…` and `58cf8c9f…`;
  - journeys 1 and 5 come from the appeals: `754072608…` and `01591afc…`;
  - `reviewed_base` and `required_ids` were moved by neither side;
  - numstat against `86aa496fb` is 2/2.
- **The map:** 43/7 against `86aa496fb`, as the maker said:
  - 98/496 → 100/516 modules and public symbols;
  - 166 → 168 test files;
  - 131 → 132 migrations;
  - 63 → 66 routes;
  - `GET /api/reports/{report_id}` → `GET` and `POST /r/{receipt}`.
- **The migrations at M:** 132 files, numbered 0001–0132, contiguous: `True`.

**6. The anchor**, by the test's own definition: `MIGRATIONS = sorted(db/migrations/*.sql)` (`test_migrations.py:35`), then the probe's `sqltext.strip_comments`, then both regexes with IGNORECASE (`s/anchor.txt`):

| corpus | files | ALWAYS | RLS |
|---|---|---|---|
| main 0001..0129 | 129 | 107 | 64 |
| 0130 | 1 | 3 | 0 |
| 0131 | 1 | 2 | 0 |
| 0132 | 1 | 0 | 0 |
| merged (M) | 132 | **112** | 64 |

- Main's 129 files are present in M byte-equal.
- The probe asserts `112` (`:1956`) and `64` (`:1962`).

## Already noted (none blocking so far)

- **(a) The probe merges `051965c62`, not the tip.** `051965c62..edc2b102a` touches only `exchange/CHECKER_CHANGES.md` (+77, the round-12 note). The landing must merge `edc2b102a`, so that its register is the probe's plus the round-12 note. That register is not proven by any probe, but it is the same mechanical rule.
- **(b) The merged state carries MB-1's known red in `test_capability_ledger`.**
  - `exchange/CAPABILITY_LEDGER.md:238` (J-1.outsider) still cites `route:GET /api/reports/{report_id}`, and M no longer serves it (see the map, item 5).
  - The records call this "red by design (ruling 125)" until the hand writes MB-1's drafted rows (`journeys/M-MB1-RECUT-5080-report.md:13`; `M-MB1-LAND-5092-round2-report.md:71`).
  - It is not on the maker's round-12 list or on mine, so "green on every run" on M does not cover it. If you want it measured, I can add it to phase 2: under a second on the indexed copy.
- **(c) The maker's disclosed slips**, recorded as the maker wrote them:
  - the round-11 local `git fetch` of its own worktree path into the r11 probe. That probe is not the one under review, and the r12 probe used alternates;
  - two round-12 modules run above load 10 without the bounded wait. My phase 2 re-runs both under the rule.
- **(d) My own slips:**
  - My two `git status` reads at 19:41:41 ran without `--no-optional-locks`, which can refresh index stat data in W and the probe. No content changed: porcelain 0 at both, HEADs unmoved. Every read since has used `--no-optional-locks`.
  - One `echo ==` was rejected by zsh, with no effect.
  - The compact hook asked for a write under H's `.claude/.oriented/`. I did not make it, because a door writes nothing in a worktree.

## Prepared, in `<S>/5063/r9/s/`

| script | what it does |
|---|---|
| `export.sh` | `git archive d28928c9f` with all six walls excluded, plus a walled-name count; I then make an indexed copy (`git init`, `add -A`) |
| `run1.sh` | one module per call with `SPINE_TEST_WORKER=5063`; reads `vm.loadavg` first; logs to `out/` |
| `hx.py` | loads the export's `db/apply_harness.py`, sets `CONTAINER='spine-scratch-pg-5063'`, asserts that name and 132 migrations, then calls `main()` |
| `cs.py` | `check_source(root=<indexed copy>)` |
| `pii.py` | runs `non_fictional_pii` over the added lines, one `git diff --no-renames --text -U0` per path, with two controls |
| `sab.py`, `restore.sh` | apply one unique-anchor sabotage, then restore with `cmp` |

**Why `hx.py` instead of the harness as it stands:** `db/apply_harness.py:109` sets `CONTAINER = "spine-scratch-pg"`, and `:385` runs `docker rm -f -v` on that bare name. Run as-is, it would remove a container that is not mine.

## Phase 2, on the probe export (once each, one per call, the load read first, a bounded minute when it is above 10)

| # | check | expected duration |
|---|---|---|
| 1 | test_migrations | ~0.5 s |
| 2 | test_migration_release ("current corpus 132 hashes") | ~40 s |
| 3 | test_schema_immutability | ~20 s |
| 4 | the harness once via `hx.py`: 132 `• applied`, the four `sha reconciled` lines for 0129–0132, GREEN | ~1–3 min (no recorded figure; my estimate) |
| 5 | test_appeals (42) | ~40–45 s |
| 6 | test_member_door | ~20–25 s |
| 7 | test_journey_1_member_reports | ~21–25 s |
| 8 | test_journey_5_verifier_establishes | ~21–25 s |
| 9 | test_damper | ~23 s |
| 10 | test_human_act_actor | ~18–30 s |
| 11 | test_suite_integrity | ~40–45 s |
| 12 | test_fictional_register (indexed copy) | ~12–15 s |
| 13 | `tools/archmap.py --check` | seconds |
| 14 | `check_source` (indexed copy) | under 1 s |
| 15 | the person-data guard over the delta `3ccfd87c5..edc2b102a` and over the unit `a2eed0dfb..edc2b102a` | seconds |
| opt. | one sabotage of `19a181d1c`: the warning call removed in the export; I expect red on `assertLogs` ("no logs of level WARNING…"); restored with `cmp` | ~20 s |
| opt. | test_capability_ledger, item (b) | under 1 s |

- **Total:** about 6–8 minutes of runs, plus any load waits.
- **Containers:** only `spine-intake-test-pg-5063` (through `db_util`) and `spine-scratch-pg-5063` (the harness's `finally`). Both are removed at close and confirmed with a count.
- **Close:** the export and the indexed copy are deleted at close.

No verdict yet. I am waiting for the run word.
