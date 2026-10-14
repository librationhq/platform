*Saved verbatim by the orchestrating hand from door 5074's round-6 SubagentHandback message (DOOR-AC10-a round 6, the ordinary door over AC-10's re-key b999170f4..77b93485c and the probe merge d7e6c0bd2); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 18:40 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5074, round 6: AC-10's re-key, `b999170f4..77b93485c` on `claude/ac10-crash-5021`, read on the branch and on the maker's merge probe at `d7e6c0bd2`. Report-only: nothing edited, committed, pushed or fetched; no `gh`; nothing of the maker's deleted or written.

**Verdict: SAFE.** Every site that had to move from 0129 to 0130 did. The occurrences of 0129 that remain are history or name the hardener's own 0129. Merged onto main `659efeedd`, the probe is green on every run, and the apply harness prints GREEN. I measured the ALWAYS anchor myself at 107, 3 and 110. The three resolved files are exactly "main's whole, then AC-10's whole", with one stated choice: main's `107` assertion is dropped. There are four advisories and no blocking finding.

**Opening (measured).**
- Clock (`date`): 18:25:56 IST at start, 18:38:53 IST at close, 2026-10-13.
- W's HEAD: `77b93485cb72ea114db6bce77ee12e40d68de54b` at start and close. `status --porcelain --ignored`: 0 lines both times.
- Containers named 5074: 0 at start, 0 at close.
- **The maker's probe:** HEAD `d7e6c0bd2`, with parents `659efeedd` and `77b93485c`. Porcelain 0 at start and at close.
- **Where main is:** the local ref `main` still reads `a2eed0dfb`. `origin/main` reads `659efeedd` (#327, HARDENER-1), and `a2eed0dfb` is its ancestor. I did no fetch.
- **I never ran anything inside the maker's probe.** I took `git archive d7e6c0bd2 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` from it into `…/5074/r6/`. Walled names in the listing: **0**. Every probe-merge run below used that export, which has the same bytes as the commit.
- **H's porcelain:** 0 at close. I did not measure it at this round's start, and I wrote nothing there.

## 1. Every site the re-key moved (`40447c6ec`)

**Remaining `0129` occurrences**, per branch-touched file at `77b93485c`. 19 files differ from `a2eed0dfb`; each one was read with `git show`.

| File | Count | What they are |
|---|---|---|
| `exchange/CHECKER_CHANGES.md` | 51 | All inside AC-10's own entry, append-only history from rounds 1–5. The round-6 note says they mean 0130 "from that commit on". **Right.** |
| `0130_…sql` | 8 | Header lines 5, 7, 14, 22 and 23 (the older paragraphs, describing the number as it stood and naming the hardener's sibling), plus 25, 31 and 32 in the new RE-KEYED paragraph. **Right.** |
| `test_migrations.py` | 6 | All in the RE-KEYED comment and the round-6 notes, naming HARDENER-1's 0129. **Right.** |
| `tools/stranger_sources.json` | 1 | A false hit: the substring sits inside `test_third_party_verifier.py`'s digest, unchanged since base. |
| The other 15 files | 0 | — |

**The migration** (rename similarity 96%):
- line 1 now reads `-- 0130 — …`;
- the self-record is `VALUES ('0130', …)`;
- the `COMMENT ON COLUMN … reason` catalog text reads `…, 0130)`;
- the two comments inside `delivery_moves_are_lawful`'s body moved, and no RAISE line changed. `_law()` (`test_delivery_receipt_matrix.py:134`) takes that whole first body plus its `RAISE EXCEPTION` sentences, and compares the body against the live function. Both carry the same comments, and the matrix is green on the probe (16/16).
- The 0130 file's sha256 is `14a7347293bb1158` on the branch, in the probe, and in the harness's "sha reconciled" line.

**`test_migrations.py`.**
- Key `"0130": ["CREATE OR REPLACE FUNCTION", "DROP CONSTRAINT"]`, with its dated RE-KEYED comment directly above it, where `_authorization_comments()` reads.
- `KNOWN_WIDENINGS` row `("0130", "spine.restore_reach_tasks.reason", "0094", ("outcome_unknown",))`.
- Anchor `109` → `110`.

**Everything else.**
- The matrix's `LAW` path points at `0130_…`.
- `apply_harness.py`: 7 changes, including three printed lines and `resolved_reason = 'reached by hand (harness 0130 probe)'`.
- `send.py`: 12 changes. The runtime ERROR string now reads "a trigger not 0130's refused delivery".
- Journey 3 (6) and journey 4 (1), the number only.
- `lexicon.ts` 1 (a comment), `DESIGN.md` 2, `PROVISIONAL_SETTINGS.md` 2.
- Outside the records and evidence, no file in the merged tree names `0129_an_ambiguous`. A grep of the probe export finds it only in the register and in HARDENER-1's two door reports, both history.

**Should a witness assert "a trigger not 0130's"?** No, in my judgment. Pinning a migration number inside a runtime log line would add one more site every renumber must find (A-r6-2). The witnesses already assert what matters: level ERROR, the delivery id, and the trigger's sentence.

## 2. The anchor, by definition

I counted with the export's own `packages/spine/tests/sqltext.strip_comments`, then summed `len(re.findall(r"ENABLE\s+ALWAYS\s+TRIGGER", s, re.IGNORECASE))` over `db/migrations/[0-9]*.sql`. RLS is the same sum with `ENABLE\s+ROW\s+LEVEL\s+SECURITY`.

| Corpus | Migrations | ALWAYS | ENABLE RLS |
|---|---|---|---|
| main `659efeedd` | 129 | **107** | 64 |
| `0130_…` alone | 1 | **3** | 0 |
| `0129_the_hardener…` alone | 1 | 1 | 0 |
| merged probe `d7e6c0bd2` | 130, gapless `True` | **110** | 64 |

- The register's dated line correcting main's HARDENER-1 entry is accurate. Main says AC-10 "moves the anchor to 108" (`CHECKER_CHANGES.md:756` at `659efeedd`). The truth is 110: three ALWAYS statements, not one.
- The branch alone is 106 + 3 = 109 with no 0129, so it is red by construction (the gapless test and the anchor), exactly as the maker states.

## 3. The three-file resolution on the probe

- **The register.**
  - Against main: `224 0`. Main's file is a byte-prefix of the probe's (196,398 → 250,650 bytes).
  - The appended tail equals AC-10's entry byte for byte (`base..branch` = 224 lines, `True`). Main's HARDENER-1 entry comes first, whole.
- **The map.**
  - Both rows are present: `0129_the_hardener…` `0|0|0|0|0`, and `0130_…` `0|3|1|0|0`.
  - The Total row is the unit's: `**65** | **95** | **234** | **64** | **52**`.
  - The count lines read `**165 files**` / `156 match` and `**130 migrations**`.
  - `archmap --check` over the committed probe export: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **`test_migrations.py`.**
  - Against main: `128 1`. The one removed line is `                for s in stripped), 107,`.
  - Against the branch: `31 0`. That is main's HARDENER-1 lines added and nothing of the branch's removed.
  - By AST: `ALLOWED_WEAKENINGS` has 65 keys and **no duplicates**, with `"0129"` at `:1334` and `"0130"` at `:1413`. `KNOWN_WIDENINGS` carries the one `0130` row. Exactly **one** anchor assertion remains, `stripped), 110,` at `:1889`.
  - **Dropping main's `107` is right.** Both assertions measure the same merged corpus, and only one value can be true: 110.
- **Outside the three files,** the probe's diff from the branch is byte-equal to main's diff from `a2eed0dfb` (two patches, `cmp` equal: 16 files, +2298). So the merge brought exactly main's changes in, and touched nothing else.

## 4. The two entries numbered 32

**No checker depends on the number.** `grep` for `CHECKER_CHANGES` under `evals/`, `tools/`, `packages/spine/tests/` and `scripts/` finds nothing.

**Texts that do name it** (A-r6-1):
- AC-10's entry: its `## 32 (provisional)` heading, eight `### 32 · round N` sub-headings, and two in-entry mentions ("entry 32", "entry 32's");
- the 0130 header, `:22` ("the register's entry 32");
- outside AC-10: main's HARDENER-1 heading, `fix_plan.md:46`, and HARDENER-1's evidence files. All of those mean HARDENER-1's 32.

If the hand numbers AC-10's entry 33 at landing, those AC-10 mentions will still read 32 beside HARDENER-1's 32.

## 5. Runs on the probe

Every run used `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5074 python3 -P`, one module per call, from the export.

| Module | Result | Exit |
|---|---|---|
| `test_migrations` | `Ran 10 tests in 0.415s` / `OK` | 0 |
| `test_migration_release` | `migration-release: current corpus 130 hashes and repeat verified` / `Ran 18 tests in 36.380s` / `OK` | 0 |
| `test_schema_immutability` | `Ran 5 tests in 19.153s` / `OK` | 0 |
| `test_ac10_crash_replay` (full default) | `Ran 17 tests in 149.264s` / `OK` | 0 |
| `test_delivery_receipt_matrix` | `Ran 16 tests in 45.894s` / `OK` | 0 |
| `test_journey_3_recipient_guided` | `Ran 1 test in 31.080s` / `OK` | 0 |
| `test_journey_4_maintainer_recovers` | `Ran 1 test in 27.579s` / `OK` | 0 |
| `test_hardener_names_its_catalogs` (main's witness) | `Ran 3 tests in 18.685s` / `OK` | 0 |
| `test_suite_integrity` | `Ran 6 tests in 39.183s` / `OK` | 0 |
| `test_fictional_register` (indexed copy: 1,771 files, equal to the probe head outside the walls) | `Ran 13 tests in 12.823s` / `OK` | 0 |

- **The floor table** (from `test_ac10_crash_replay`): `SEED 20261011, 100 trials per point per channel, 1000 rows`. Outcomes: 400 driven once / 301 resent once / 151 reconciled / 148 resent with the duplicate visible and linked. 0 rows read FAILED.
- **The apply harness,** once: `python3 -I -B` through a wrapper that changes only `CONTAINER` to `spine-scratch-pg-5074`. Exit 0.
  - `• applied 0129_the_hardener_names_its_catalogs.sql · sha reconciled 919e8642d1ff…`
  - `• applied 0130_an_ambiguous_send_reconciles_or_resends.sql · sha reconciled 14a7347293bb…`
  - The three 0130 lines: `(0130, ruling 131)`, `(0130)`, `(0130 round 3)` with "spine_app's refused by privilege (42501)".
  - `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`
  - Containers named 5074 afterwards: 0.
- **The person-data guard** over `b999170f4..77b93485c`: `• person-data: ✓ clean over 561 added line(s) in 17 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)`.
  - **How 561 is counted:** the guard's own `git diff --no-renames`, which lists 18 paths. The deleted `0129_…` has 0 added lines and the new `0130_…` has 406, so 17 paths contribute.
  - With rename detection, numstat gives +169. And 169 − 14 + 406 = 561, which is the maker's arithmetic.
- **A container leak, outside the unit (A-r6-4).** After `test_hardener_names_its_catalogs`, `spine-intake-test-pg-5074` was left running. It was created at 18:34:13, inside that run's 18:34:12–18:34:31 window. That module's `setUpClass` calls `db_util.start_db()` (`:45`) and nothing ever calls `stop_db`. I removed the container with `docker rm -f -v`. The maker saw the same leftover.

**Close.**
- W, the maker's probe, H and containers: as measured in the opening.
- My probe export, its indexed copy, the extract of main's migrations and the comparison copies are deleted.
- Kept in `…/5074/r6/`: the logs, `apply.txt` and `branch_files.txt`.

## BLOCKING

**None.**

## Advisory

- **A-r6-1. The entry number collides in prose.**
  - Nothing mechanical reads it.
  - But AC-10's entry says 32 eleven times (its heading, eight `### 32 · round N` sub-headings, two in-text mentions), and 0130's header says "the register's entry 32" at `:22`.
  - At landing, a dated line under AC-10's heading ("written as 32, numbered 33 at landing") and one in 0130's header would keep the register append-only without leaving two "32"s ambiguous.
- **A-r6-2. A migration number lives in a runtime string.** `send.py`'s ERROR line says "a trigger not 0130's". A future renumber has to find it, and no witness would notice if it went stale. Naming the guard (`delivery_resend_is_once_and_live`) instead of the number would remove that site.
- **A-r6-3. Dated sentences were re-keyed in place in some files and kept in others.**
  - Kept: 0130's header keeps 0129 in its older paragraphs as history.
  - Re-keyed in place: the dated notes in `test_migrations.py` (disclosed by its RE-KEYED comment) and the dated corrections in journeys 3 and 4 now say 0130.
  - For the journeys, the edit is disclosed only in the register (and the files are bound, so re-bound under ruling 123: door 5075's).
  - None of these files is append-only, so it is legal. It is uneven practice.
- **A-r6-4. Main's `test_hardener_names_its_catalogs` leaks its test container.** `start_db()` in `setUpClass`, no `addClassCleanup(db_util.stop_db)`. This is HARDENER-1's, not this unit's; it is for the hand's docket.
- **Carried, unchanged:** door 5074's A-r5-1 (a foreign-refused row never closes; P2) and round-2 A5 (PS-104's 60 s below PS-9's 300 s, the founder's).

## Could not verify

- **The branch alone, red** (gapless, 109 against 110). It follows by construction and arithmetic from my counts, and it is the maker's and the hand's statement. I did not run it.
- **The two ruling-123 re-bindings** (journeys 3 and 4) are door 5075's. I did not run `test_stranger`.
- **Whether `659efeedd` is the main the hand will land on.** I read `origin/main` with no fetch.
- **The web suite.** `lexicon.ts` changed in a comment only, and the brief did not ask for the suite.
- **Multi-process workers, real adapters, CI's Python 3.12 and the full oracle.**

SAFE
