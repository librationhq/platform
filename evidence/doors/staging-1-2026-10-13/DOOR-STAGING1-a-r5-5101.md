*Saved verbatim by the orchestrating hand from door 5101's round-5 SubagentHandback message (DOOR-STAGING1-a round 5: the cure of its round-4 A1/A2 over `593176d83..fcffe8192` and the probe `86aa496fb`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 19:24 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5101, round 5: STAGING-1's cure of my round-4 A1 and A2, `593176d83..fcffe8192` on `claude/staging1-5100` (two commits), and the rebuilt probe `86aa496fb`

I am Claude Opus 5.5, worker id 5101, and I built none of this. Report-only: I edited, committed, pushed and fetched nothing, ran no `gh`, wrote nothing in H, and deleted nothing of the maker's.

I read the maker's round-6 report whole. Every probe run used my own `git archive` export of `86aa496fb`; I ran nothing inside the maker's probe.

**Clock** (local machine clock, IST, read with `date`):
- Opened `Tue Oct 13 19:13:25 IST 2026` (`13:43:25 UTC`).
- Closed `19:21:26 IST`.

**State** (read with `--no-optional-locks`):
- **W**, at open and at close: HEAD `fcffe81928e499c6b5470d91c9d5baca1af05ab2`, porcelain `0`.
  - Numstat equals the brief's figures: 0131 +20 −15, CHECKER_CHANGES +29 −0, test_migrations +2 −0, test_staging_kept +8 −7.
  - `a2eed0dfb..fcffe8192` has 0 merges, and `593176d83` is an ancestor of the tip.
- **The probe** (`<S>/5100/r6/probe`): HEAD `86aa496fb`, parents `d7e6c0bd2 fcffe8192`, `status --porcelain --ignored` `0` at open and at close.
- **The round-5 probe** (`<S>/5100/r5/probe`) is still at `23b1b72d9`, porcelain `0`, untouched.
- **Exports.** The tip, the probe and the round-5 probe's content, each taken with `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`.
  - The walled directories are absent from the tip and probe exports ("No such file or directory" ×3 each).
  - `*DOSSIER*`, `crucible/ANSWERS*` and `.env`: `0`.
  - The probe's indexed copy holds 1773 files, equal to `86aa496fb`'s tree outside the walls.

### Evidence, by mandate item

**1. Every cited symbol exists where the text says, on both trees.**
- `r5/tools/symbols.py` takes each `grep -n` hit and resolves its innermost enclosing `def` or module assignment by AST. These are its lines, verbatim; the probe line follows the arrow where it differs from the branch:
  - `worker.py:919` → `:1014`: `[_LIVE_RATIFICATION (module assignment)] _LIVE_RATIFICATION = (`
  - `worker.py:926` → `:1021`: `[_LIVE_RATIFICATION (module assignment)] "AND s.literal = %s AND NOT s.folded)")`
  - `worker.py:1694` → `:1789`: `[beat] def beat(conn, *, tenant_id: str, …`
  - `worker.py:1725` → `:1820`: `[organ] def organ(name, fn, seam=None, seam_name=""):`
  - `worker.py:1741` → `:1836`: `[organ] except Exception as exc:  # noqa: BLE001 — one organ, never the beat`
  - `notify/correction.py:234`: `[correction_holds] def correction_holds(…`
  - `notify/correction.py:385`: `[correction_holds] "AND literal = 'correction.issued' AND NOT folded "`
  - `triage/ratify.py:72`: `[ratify] def ratify(…`
  - `triage/ratify.py:282`: `[ratify] "          AND folded = false AND literal = ANY(%s))",`
  - `triage/handoff.py:363`: `[_proof_status] def _proof_status(cur, tenant_id, row):`
  - `triage/handoff.py:374`: `[_proof_status] …SELECT staging_id,card_id,payload,folded,created_at FROM spine.event_staging`
  - `triage/handoff.py:380`, `:393`, `:394`: `[_proof_status]` reads and branches on `folded`
  - `triage/handoff.py:625`: `[_source_stage] def _source_stage(…`
  - `triage/handoff.py:627`, `:655`, `:657`: `[_source_stage]` reads and branches on `folded`
  - `triage/handoff.py:674`: `[_source_read] def _source_read(…`
  - `triage/handoff.py:681`: `[_source_read] stages = cur.execute("SELECT staging_id,staging_seq,payload,folded,…`
  - `store/fold.py:208`: `[fold_staging] def fold_staging(…`
  - `store/fold.py:472`: `[fold_staging] "INSERT INTO spine.events (tenant_id, seq, "`
  - `store/fold.py:480`: `[fold_staging] "UPDATE spine.event_staging SET folded = true "`
  - `store/fold.py:497`: `[fold_staging] "INSERT INTO spine.staging_quarantine "`
  - `store/fold.py:506`: `[fold_staging] "UPDATE spine.event_staging SET folded = true "`
- **Only `worker.py` shifts between the trees, by +95**, matching the maker's table.
- **The descriptions hold:**
  - `organ` is nested inside `beat`: beat spans 1694–1854 (probe 1789–1949), and organ 1725–1754 (probe 1820–1849). So "`beat`'s per-organ `except …`" is exact.
  - `_source_read` (674–718) loops `for stage in stages` at :695 and calls `_source_stage(cur, tenant_id, card_id, stage)` at :696. So "`_source_read`, whose rows `_source_stage` branches on" is exact.
  - In the fold, the seal flip (:480) follows the `spine.events` INSERT (:472), and the poison flip (:506) follows the `staging_quarantine` INSERT (:497), both inside `fold_staging`. The header's description is exact.

**2. No `.py` line citation remains.**
- A grep for `:[0-9]{2,}` finds exactly one hit in the 0131 header (`:46`) and one in `test_staging_kept.py`'s docstring (docstring line 12). Both are `(`0127`:308-309, :349-350)`.
- A second grep, for the `.py…NNN` and `line NNN` forms, finds nothing in either.
- **0127 still reads as cited**, on both trees (`cmp` of the two 0127 files: 0):
  - :308 `IF n=0 AND NOT s.folded THEN RETURN 'pending'`
  - :309 `IF n<>1 OR NOT s.folded …`
  - :349 `IF count_event=0 AND NOT s.folded …`
  - :350 `IF count_event<>1 OR NOT s.folded …`

**3. A2.**
- The header's record paragraph now reads "From this migration (0131, keyed / for the landing order)". It sits at **:92-93** at the tip; ":90-91" is its pre-edit position (A1).
- No "provisional" remains in the 0131 header (grep: 0 hits).
- In `test_migrations.py`, `_authorization_comments()['0131']` returns **33 lines** on both the branch and the probe. It cites both `named="staging_rows_are_kept"` and `named="staging_never_truncated"` (`True`).
- The block's first line is the new dated line "# (DATED 2026-10-13, round 6: the number below was provisional in …". The block spans :1317–1349 directly above `"0131": [],` at :1350 on the branch, and :1414–1446 above :1447 on the probe.
- **Witness and checker unchanged in behaviour.** With docstrings stripped, the ASTs of `test_staging_kept.py` and `test_migrations.py` are identical to `593176d83`'s (`True`, `True`). Assertions are 15 → 15 and 34 → 34.

**4. The SQL is unchanged.**
- From `BEGIN;`, the text is equal to `593176d83`'s: `True`.
  - My unit: 1229 bytes from the newline before `BEGIN;`. That is 1226 *characters* from `BEGIN;`, or 1228 bytes, because the RAISE message's `—` is 3 bytes.
  - So the maker's "1226" is a character count; see A2.
- The diff has 35 changed lines, all comments (non-comment changed lines: `[]`).
- **The digest:**
  - sha256/16 moves from `d64c8817dbabeaa4` (`593176d83`) to `c429cad1bbebb4e9` (tip), and the probe's file is identical to the tip's.
  - `shasum -a 256` of the probe's file: `c429cad1bbebb4e9c8a5e296d60307b7a4ac3caeca0cc846a2359333fe04527f`.
  - The harness on the probe printed `• applied 0131_a_staged_event_is_kept.sql · sha reconciled c429cad1bbeb…`. That matches.

**5. The register.**
- Numstat `29 0`, removed lines `0`: append-only.
- The note's round-4 quotes match the saved files. `DOOR-STAGING1-a-r4-5101.md` and `DOOR-STAGING1-b-r4-5102.md` each have BLOCKING "**None.**" and last line `SAFE`. 5102's report has "**Verdict: SAFE.**" (1) and "RULING 123: `[]`" (1).
- The literal revert line (the appending commit, then 27 shas) equals `git rev-list a2eed0dfb..fcffe8192`: **28 commits**, newest first. The report's list is equal too.

**6. The probe's resolution** (`r5/tools/mergecheck6.py`).
- **Outside the three conflicted files**, the probe and the branch change the same 11 files. Their added and removed line multisets match, probe-against-`d7e6c0bd2` and branch-against-`a2eed0dfb`: files that differ `[]`.
- **The register:**
  - `d7e6c0bd2`'s file is a byte-prefix of the probe's: `True`.
  - The appended tail equals the branch's appended text, 162 lines: `True`.
  - Numstat `162 0` against `d7e6c0bd2` and `386 0` against `659efeedd`.
- **`test_migrations.py`:**
  - Against `d7e6c0bd2`: `68 1`. The one removed line is `-                for s in stripped), 110,`.
  - No line of the branch's file is missing from the probe's.
  - `ALLOWED_WEAKENINGS` has 66 keys, duplicates `[]`: `"0129"` at :1334, `"0130"` at :1413, `"0131"` at :1447.
  - The blocks are 17, 78 and 33 lines.
  - The anchor assertions are `['112', '64']`: one ALWAYS assertion, at 112.
  - `KNOWN_WIDENINGS` has 10 rows; the only one in the 0129–0131 range is AC-10's 0130 row.
- **Exactly this delta over round 5's content.** `diff -rq` between the `23b1b72d9` and `86aa496fb` exports lists exactly four files: 0131, the register, test_migrations and test_staging_kept. For each, the sorted change lines hash equal to the branch's own `593176d83..fcffe8192` change (`SAME` ×4). The map does not differ from round 5's.

**7. Runs on the probe export, once each, one per shell call, `SPINE_TEST_WORKER=5101`.** I read the 1-minute load before each module (`sysctl -n vm.loadavg`).
- Load readings in order: 4.86, 4.86, 5.30 and 8.98, then **11.21** before `test_suite_integrity`. After one bounded minute (an until-loop) it read 8.96. Later readings were 7.31 and 7.07.

| module | result |
|---|---|
| `test_migrations` | `Ran 10 tests in 0.427s` / `OK` |
| `test_migration_release` | `migration-release: current corpus 131 hashes and repeat verified` / `Ran 18 tests in 39.558s` / `OK` |
| `test_schema_immutability` | `Ran 6 tests in 19.536s` / `OK` |
| `test_staging_kept` | `Ran 6 tests in 25.212s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 37.148s` / `OK` |
| `test_fictional_register` (indexed copy) | `Ran 13 tests in 11.646s` / `OK` |

In total: 6 modules, 59 tests, all OK.

- **The apply harness, once** (`python3 -I -B`, `CONTAINER='spine-scratch-pg-5101'`, over the probe export's `db/`): exit 0, 131 `• applied` lines.
  - `• applied 0129_the_hardener_names_its_catalogs.sql · sha reconciled 919e8642d1ff…`
  - `• applied 0130_an_ambiguous_send_reconciles_or_resends.sql · sha reconciled 14a7347293bb…`
  - `• applied 0131_a_staged_event_is_kept.sql · sha reconciled c429cad1bbeb…`
  - the `• 0131: a staged event is kept — …` line
  - `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`
- **The map.** `tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0, on both the probe export and the branch export.
- **The person-data guard** (`pii.py`'s `non_fictional_pii`, one `git diff --no-renames --text -U0` per path, added lines only) over `593176d83..fcffe8192`: `paths=4 added_lines=59 hits=0`.
  - 59 = 20 + 29 + 2 + 8, the numstat additions. There is no rename this round, so the two counts agree.
  - Controls: a look-alike domain gives `['email']`; a fictional pair gives `[]`.

## BLOCKING

**None.**

## Advisory

- **A1. One citation in the round-6 note is a pre-edit line number, which is harmless in an append-only record.** The register note (and the maker's report) cite the record paragraph as "0131:90-91". That is right for `593176d83`. At the tip the paragraph sits at :92-93, because the reader sentence grew by three lines above it. The note is framed "before → after", so it reads as the before position, and nothing in a landed file depends on it.
- **A2. "1226 = 1226 bytes" is a character count.** From `BEGIN;` the text is 1226 characters and 1228 bytes, because the RAISE message's `—` is UTF-8 three bytes. The equality the note asserts holds in either unit; only the unit word is wrong, in an append-only line. No action needed beyond reading it as characters.

## Could not verify

- **Modules not on this round's list**, on the probe: journeys, `test_ac10_crash_replay`, `test_hardener_names_its_catalogs`, the cleanup modules, `test_governed_handoff`, `test_living_loop`, `test_rls_probe`, `test_tenancy_guard`. Round 6 changes comments only: the SQL from `BEGIN;` is equal, and the test ASTs are identical without docstrings. My round-4 probe runs stand for the modules I ran then.
- **Whether `659efeedd` is still main at landing.** I did no fetch.
- **The interpreter and the database version.** Everything ran on local Python 3.14.3 and the floating `pgvector/pgvector:pg18` image. CI's Python 3.12 is a different oracle.

**Disclosures.**
- **No walled path was opened.** In H, I read the maker's round-6 report and grepped and tailed the two round-4 door reports. I used read-only `git` against W and both maker probes: `archive`, `show`, `diff`, `ls-tree`, `rev-parse`, `status` and `log`.
- **A convention point.** Some shell calls printed several read-only measurements together, saving no file.
- **Containers.** I used only `spine-intake-test-pg-5101` (through `db_util`, removed by each module's `stop_db`) and `spine-scratch-pg-5101` (the harness's `finally`). At close, `docker ps -a … | grep -c 5101` gave `0`.
- **Scratch at close.** My exports, the indexed copy and the round-5 content export are deleted. Kept under `scratchpad/5101/r5/`:
  - `tools/`: `symbols.py`, `mergecheck6.py`.
  - `out/`: `symbols.txt`, `mergecheck.txt`, `harness-probe.txt`, `archmap-probe.txt`, `archmap-tip.txt`, `pii.txt` and `m-*.txt`.

SAFE
