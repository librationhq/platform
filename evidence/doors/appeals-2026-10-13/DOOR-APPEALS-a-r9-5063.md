*Saved verbatim by the orchestrating hand from door 5063's round-9 SubagentHandback message (DOOR-APPEALS-a round 9 over the appeals' `3ccfd87c5..edc2b102a` and the probe `d28928c9f`; phase 2 on the hand's run word); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 21:15 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5063, round 9: the ordinary door over the appeals' rounds 10–12 (`3ccfd87c5..edc2b102a`, branch `claude/appeals-recut-4976`) and the merged probe `d28928c9f`

I'm worker 5063, the ordinary door, and I built none of this.

**What I did not do:**
- I edited, committed, pushed and fetched nothing, and ran no `gh`.
- I wrote nothing in H, W or the maker's probe. I ran nothing inside the probe: every module ran on my own `git archive` export of `d28928c9f`.
- I touched no other worker's container.

**Times and writes:**
- All times are IST, read with `date`. Phase 1 opened at 19:41:41. It was cut off by the usage limit at about 19:44 and resumed from 20:57:00 to 21:02:38. Phase 2 ran from 21:03:57 to 21:13:27.
- Every write is under `<S>/5063/r9/`.

**Verdict: SAFE.**
- Round 10's two cures hold. The seal's database fault is logged by class and card, and nothing else. My round-8 A1 sentence now sits at the seal call.
- The re-key moved every byte that names this migration, and nothing else.
- The probe merge resolves its three conflicted files by the stated rule. Every other file equals the side that moved it, or carries the same patch over both bases.
- On the merged corpus the anchor is 107 + 3 + 2 + 0 = 112, and RLS is 64.
- Every listed module is green on the probe export. The one red I measured, in `test_capability_ledger`, is MB-1's, ruling 125's (A2).

## Measured opening and close

**W:**
- HEAD was `edc2b102a94e9041dbf7a6d5182f474402f7fb09` at 19:41:41, 20:57:00, 21:03:57 and 21:13:27.
- `status --porcelain --ignored` gave 0 entries each time.
- `3ccfd87c5..edc2b102a` holds 6 commits and 0 merges.

**The probe** (`<S>/4976/r12/probe`):
- HEAD was `d28928c9f03cd4dc69ef4b8903db5a363220d1ad` at every reading.
- Its parents are `86aa496fba934cff09af536505f5455f8ead4f50` and `051965c628f62bc7ee2b21c47865b6577d8bf846`.
- Porcelain (`--ignored`) gave 0 at every reading.

**The delta:** `8 files changed, 238 insertions(+), 55 deletions(-)`, measured without rename detection.
- Walled names: 0. Sealed files: 0, in the delta, in `a2eed0dfb..edc2b102a` and in the probe's `86aa496fb..d28928c9f`. The sealed set is `tools/session.py:108-121`, plus `1_Vision.md`, `CAMPAIGN_CONTRACT.md` and `CLAUDE.md`.
- Bound files: 0 of the 14.
- **Correction to my interim:** there I wrote "+239 −58". The measured figure is +238 −55.

**The export:**
- `git archive d28928c9f` with `sheets`, both lanes, `*DOSSIER*`, `crucible/ANSWERS*` and `.env` excluded.
- 1,799 files, equal to the tree's count outside the walls; 0 walled names.
- I also made an indexed copy (`git init`, `add -A`, 1,799 files).
- At close, both copies show 0 entries against that index other than the staged additions, and 0 `__pycache__`.
- Both are deleted. Scripts and logs stay in `s/` and `out/`.

**Containers named 5063:** 0 at every reading, including after the harness and at close.

**Receipts:** 0 receipt-shaped strings across my 19 logs.

## Mandate, item by item

**1. Round 10's code, read whole.**
- **`19a181d1c`:** the seal's catch in `_contest_from_page` is split.
  - `except HTTPException: pass` stays silent for a closed card.
  - `except psycopg.Error as exc:` logs `"receipt door: the seal failed (%s) on card %s"` with `type(exc).__name__` and `st.card_id` (tip `app.py:696-703`).
  - `logging` is imported at `app.py:17`.
  - `card_id` is a field of `receipt_door.Status` (`receipt_door.py:257-259`), marked "never rendered".
  - Her page is unchanged.
- **`6032737f6`:** the comment at the call (`app.py:689-691`) reads "It records that the deflection was SENT, not that she saw it". **My round-8 A1 is cured.**
- **The witness** (`test_appeals.py:594-652`) now wraps the post in `assertLogs`. It asserts exactly one line naming the class and the card, and that the log holds no receipt and no words.
- **Assertion multisets by AST** (`s/ast_ms.txt`):
  - test_appeals: 200 → 203, with 0 removed. The three added are `assertLogs`, the one-line `logs.output`, and "no receipt or words in the log".
  - test_damper: 164 → 164. The one change is the `assertRegex` message, 0129 → 0132 (`:1222-1225`); the pattern `using appeals_by_clock\b` is unchanged.

**2. The sabotage of `19a181d1c`, in my export only.**
- I replaced the three-line warning call with `pass` (a unique anchor; `sab.py` printed `applied app.py`).
- The witness `test_a_FAULT_before_the_SEAL_still_answers_the_DEFLECTION` went RED: `AssertionError: no logs of level WARNING or higher triggered on packages.spine.api.app`, `Ran 1 test in 19.549s`, `FAILED (failures=1)`.
- I restored the file from `d28928c9f:packages/spine/api/app.py`: `cmp` rc=0, and rc=0 against the indexed copy too.
- The green is the test_appeals module run before the sabotage (item 6).

**3. The re-key `8d9a76ba6`, read whole, at every site.**
- **The migration:**
  - `git mv` to `0132_the_appeal_count_has_an_index.sql`.
  - Line 1 now reads `-- 0132 — …`. Lines 2–7 are the struck, dated RE-KEYED paragraph.
  - The self-record at `:49` is `VALUES ('0132', …)`.
  - The SQL from `BEGIN;` is unchanged: one `CREATE INDEX appeals_by_clock` at `:46`.
  - sha256 `8719f14e0c728db1766c9fa7fb4e2cb245f6ad0e7de8efdeef999e7a88aa0728`. The blob `b1d8422ea` is identical at `edc2b102a`, `051965c62` and `d28928c9f`.
- **`damper.py:486`** and **`test_damper.py:1225`** read 0132. The test's change is in the message only.
- **The map's row** is at `ARCHITECTURE_MAP.md:1323`. The branch count stays `**129 migrations**` (`:1191`).
- **Every other `0129`** at the tip outside the register, from `git grep` with the walls excluded:
  - the 0132 header's history, lines 2–16;
  - `appeal.py:14`, `:156` and `:227`, all inside `~~…~~`;
  - the rest are 0129 inside shas, digests or other units' history.
- **`test_migrations.py`** has no key, and needs none: L6 reads `ALLOWED_WEAKENINGS.get(version, [])` (probe `:1754`). `"0129"` is at `:1334`, `"0130"` at `:1413` and `"0131"` at `:1447`.
- **The harness:** no probe names 0132, and the harness at M is byte-equal to `86aa496fb`'s.

**4. The notes.**
- **Append-only.** The register at `3ccfd87c5` is a byte-prefix of the tip's (`cmp` rc=0), and both kept copies hash to their blobs. The register goes from 1,575 to 1,733 lines: +31, +50 and +77, all −0.
- **The quotes of my round-8 report are exact:**
  - "**Verdict: SAFE.**" is at `DOOR-APPEALS-a-r8-5063.md:7` (`grep -F` count 1);
  - 5064's "**Verdict: SAFE, and RULING 123: NO.**" is at their `:7`;
  - the quoted seal-call comment matches `app.py`.
- The round-11 and round-12 notes cite only my signatures, journey 1 at `754072608…` and journey 5 at `01591afc…`. Both stand: the files' sha256 in the export are `754072608c3c…` and `01591afc7dd4…`.
- The notes' figures I re-derived all agree:
  - the register's +931/−0;
  - 119,097 bytes;
  - the map's 43/7;
  - the contract's 2/2;
  - 48 paths;
  - 9,859 added lines.

**5. The resolution of the three files** (`s/merge_check.py`, from git objects; output in `s/merge_check.txt`).
- The merge-base is `a2eed0dfb`. 45 files changed on the probe's side, 48 on the appeals' side, and 5 on both.
- **The register:**
  - `M == P1 + addition` is `True`: the probe parent's register byte for byte, followed by the appeals' 119,097-byte addition over `a2eed0dfb`.
  - It begins with main's (`659efeedd`) register.
  - It is +931/−0 against `86aa496fb`.
- **The map:** `tools/archmap.py --check` on the export printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (rc=0).
- **`tools/stranger_sources.json`:**
  - journeys 3 and 4 come from AC-10's side: `0d02dd26…` and `58cf8c9f…`;
  - journeys 1 and 5 come from the appeals: `754072608…` and `01591afc…`;
  - journey 1 has only the appeals' move, so it merged clean;
  - `reviewed_base` and `required_ids` were moved by neither side;
  - `check_source` on the indexed copy: **PASS**.
- **The auto-merged files:**
  - `test_damper.py` and `test_human_act_actor.py` were changed on both sides. Each carries the same patch over both bases, compared as added and removed line multisets in both directions: `True`, `True`.
  - Every other file equals the side that moved it. Exceptions: `[]`.
  - M differs from `86aa496fb` only in files the appeals changed, and from `051965c62` only in files the probe side changed.
- **The migrations at M:** 132 files, 0001–0132, contiguous.

**6. The anchor**, by the test's own definition: `MIGRATIONS = sorted(db/migrations/*.sql)` (`test_migrations.py:35`), then the probe's `sqltext.strip_comments`, then both regexes with IGNORECASE (`s/anchor.txt`).

| corpus | files | ALWAYS | RLS |
|---|---|---|---|
| main 0001..0129 | 129 | 107 | 64 |
| 0130 | 1 | 3 | 0 |
| 0131 | 1 | 2 | 0 |
| 0132 | 1 | 0 | 0 |
| merged (M) | 132 | **112** | 64 |

- Main's 129 files are in M byte-equal.
- The probe asserts 112 (`:1956`) and 64 (`:1962`).

**7. Runs on the probe export.** One per shell call, with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5063 PYTHONPATH=<export or indexed copy> python3 -P -m unittest …`. The load is the 1-minute figure, read before each run.

| check | load before | result | wall |
|---|---|---|---|
| test_migrations | 8.08 | `Ran 10 tests in 0.433s` / OK | 21:04:16 |
| test_migration_release | 7.75 | `migration-release: current corpus 132 hashes and repeat verified` / `Ran 18 tests in 36.771s` / OK | 21:04:21–21:04:58 |
| test_schema_immutability | 6.67 | `Ran 6 tests in 17.409s` / OK | 21:05:01–21:05:19 |
| apply harness (`hx.py`, `CONTAINER='spine-scratch-pg-5063'`) | 7.08 | rc=0, 132 `• applied` lines, `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL` | 21:05:25–21:06:27 |
| test_appeals | 7.43 | `Ran 42 tests in 38.573s` / OK | 21:06:31–21:07:10 |
| test_member_door | 6.87 | `Ran 6 tests in 23.456s` / OK | 21:07:14–21:07:38 |
| test_journey_1_member_reports (first run) | **12.78**, no wait (my slip, below) | `Ran 1 test in 26.802s` / OK | 21:07:42–21:08:10 |
| test_journey_1_member_reports (re-run under the rule) | 10.61 → waited 15 s → 9.92; 9.53 at start | `Ran 1 test in 21.911s` / OK | 21:08:38–21:09:01 |
| test_journey_5_verifier_establishes | 8.19 | `Ran 1 test in 21.350s` / OK | 21:09:08–21:09:30 |
| test_damper | 7.72 | `Ran 58 tests in 26.824s` / OK | 21:09:37–21:10:05 |
| test_human_act_actor | 10.20 → waited 5 s → 9.70; 10.05 at start | `Ran 10 tests in 17.738s` / OK | 21:10:17–21:10:36 |
| test_suite_integrity | 8.30 | `Ran 6 tests in 38.465s` / OK | 21:10:41–21:11:20 |
| test_fictional_register (indexed) | 7.10 | `Ran 13 tests in 12.472s` / OK | 21:11:24–21:11:36 |
| test_capability_ledger (indexed) | 5.89 | `Ran 3 tests in 0.635s` / `FAILED (failures=1)`, see A2 | 21:11:52–21:11:54 |
| `archmap --check` | — | byte-equal to regeneration | — |
| `check_source` (indexed) | — | PASS | — |

- **Totals:** 12 distinct modules, 172 tests, counting journey 1 once. 171 passed and 1 failed: the ledger's, which is MB-1's.
- **The harness's four lines**, which match the maker's:
  - `• applied 0129_the_hardener_names_its_catalogs.sql · sha reconciled 919e8642d1ff…`
  - `• applied 0130_an_ambiguous_send_reconciles_or_resends.sql · sha reconciled 14a7347293bb…`
  - `• applied 0131_a_staged_event_is_kept.sql · sha reconciled c429cad1bbeb…`
  - `• applied 0132_the_appeal_count_has_an_index.sql · sha reconciled 8719f14e0c72…`
- **The bounded minute** (`s/waitload.py` polls every 5 s for at most 60 s):
  - I waited 15 s before journey 1's re-run.
  - I waited 5 s before `test_human_act_actor`. That call ended at 9.70, and the module began 4 s later at 10.05.

**8. The person-data guard.** `non_fictional_pii`, one `git diff --no-renames --text -U0` per path, added lines only:

| range | paths | added lines | line hits | joined |
|---|---|---|---|---|
| the delta, `3ccfd87c5..edc2b102a` | 8 | 238 | 0 | `[]` |
| the unit, `a2eed0dfb..edc2b102a` | 48 | 9,936 (= 9,859 + the round-12 note's 77) | 0 | `[]` |
| the probe merge, `86aa496fb..d28928c9f` | 48 | 9,859 | 0 | `[]` |

- **Controls:** a look-alike address gives `['email']`; a fictional `example.edu` pair with a 555-01xx number gives `[]`.
- My first look-alike control had no `@` in it and did not bite. I replaced it before relying on the result (`out/pii-controls.txt`).

**Ruling 123:** journeys 1 and 5 have not moved since my signatures (`754072608c3c362de18dc1012e740428e37100d13335e8f91b8d408a78526a5d`; `01591afc7dd4af6929c1535fca92eef0781a8c496b18ec9b4c17df0dd4ed9abb`). The contract's lines for them are the appeals'; `check_source` PASS on M.

## BLOCKING

**None.**

## Advisory

- **A1. The probe proves `051965c62`, and the landing merges `edc2b102a`.**
  - `051965c62..edc2b102a` touches only `exchange/CHECKER_CHANGES.md` (+77, the round-12 note).
  - At landing the register should be the probe parent's followed by the appeals' addition through `edc2b102a`.
  - The hand has ruled that the package round proves the tip by the same rule. Nothing in this round contradicts that.
- **A2. `test_capability_ledger` is red on the merged probe, and the red is MB-1's (ruling 125).**
  - Measured on the indexed copy: `Ran 3 tests in 0.635s`, `FAILED (failures=1)`.
  - `FAIL: test_the_LEDGER_tells_the_truth`, with exactly one element: `"J-1.outsider: route `GET /api/reports/{report_id}` is not in the app's served routes"`.
  - The source is `exchange/CAPABILITY_LEDGER.md:238`, J-1.outsider's row, which cites `route:GET /api/reports/{report_id}`. MB-1 deleted that route; M's map shows it replaced by `GET`/`POST /r/{receipt}`.
  - This is the by-design red the records name (ruling 125; `journeys/M-MB1-RECUT-5080-report.md:13`). The cure is the drafted rows the hand writes at MB-1's landing, which comes before the appeals' landing in the queue.
  - Until those rows are on the base, the merged state is not oracle-green on this module. That module is one of the stranger contract's `required_ids`.
  - So the package round's proof of the tip should include this module **with** the rows.

## Could not verify

- **CI's oracle:** I ran local Python 3.14 and the local `pgvector/pgvector:pg18` image (PostgreSQL 18.6). I did not run CI's 3.12, the full oracle or the shards.
- **The landing's own register and its ledger rows:** the merge of `edc2b102a`, and the merged state with MB-1's drafted ledger rows, are not built on any probe. I saw neither.
- **Whether `659efeedd` is still main:** I did no fetch.
- **Per-test names in `test_migrations`:** my log is not verbose. "Ran 10 / OK" covers the gapless test and L6, but I did not print their lines.
- **J6's pass 1c taking a card whose seal faulted:** by reading only. It is unlanded, ruling 246's lane.
- **A real database fault at the seal:** simulated in-process by the witness, not reproduced.
- **Door 5064's read:** not observed.

**Disclosures.**
- **My slip, journey 1:** its first run started at load 12.78 without the bounded minute. I re-ran it under the rule, with a 15 s wait, and both runs passed. `test_human_act_actor` began at 10.05, 4 s after my wait ended at 9.70.
- **Phase 1:**
  - My two `git status` reads at 19:41:41 lacked `--no-optional-locks`. Porcelain was 0 and the HEADs did not move. Every later read used the flag.
  - One `echo ==` was rejected by zsh, with no effect.
  - I did not make the compact hook's requested write under H.
- **The harness's container name:** `db/apply_harness.py:109` sets `CONTAINER = "spine-scratch-pg"`, and `:385` runs `docker rm -f -v` on that name. I ran it only through `hx.py`, which sets and asserts `spine-scratch-pg-5063`.
- **Containers I used:** `spine-intake-test-pg-5063` (through `db_util`) and `spine-scratch-pg-5063`. Both are removed: the count is 0 at close.
- **Kept under `<S>/5063/r9/`:**
  - `s/`: `merge_check.py`, `anchor.py`, `ast_ms.py`, `pii.py`, `cs.py`, `hx.py`, `sab.py`, `restore.sh`, `export.sh`, `run1.sh`, `waitload.py`, and their `.txt` outputs;
  - `out/`: the module logs, `harness.txt`, `archmap.txt`, `cs.txt`, `pii.txt`, `pii-controls.txt`, `sab-19a181d1c.txt`.
- **No walled path was opened.**

SAFE
