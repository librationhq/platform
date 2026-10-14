*Saved verbatim by the orchestrating hand from door 5101's round-4 SubagentHandback message (DOOR-STAGING1-a round 4, the ordinary door over STAGING-1's re-key `bbdc90fe2..593176d83` and the probe merge `23b1b72d9`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:57 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5101, round 4: ordinary door over STAGING-1's re-key, `bbdc90fe2..593176d83` on `claude/staging1-5100` (four commits), and the merge probe `23b1b72d9`

I am Claude Opus 5.5, worker id 5101, and I built none of this. Report-only: I edited, committed, pushed and fetched nothing, ran no `gh`, spawned no agent, and deleted nothing of the maker's.

I read the maker's round-5 report whole. I also read 5021's round-6 report and both AC-10 round-6 door reports (5074, 5075) whole. Following 5074's model, I ran nothing inside the maker's probe. Every probe run used my own `git archive` export of `23b1b72d9`.

**Clock** (local machine clock, IST, read with `date`):
- Opened `Tue Oct 13 18:42:28 IST 2026` (`13:12:28 UTC`).
- Closed `18:56:14 IST`.

**State** (read with `--no-optional-locks`):
- **W**, at open and at close: HEAD `593176d8357a51530574470d2f4734c6ed11830d`, porcelain `0`.
  - The branch is linear: 0 merges in `a2eed0dfb..593176d83`.
  - `bbdc90fe2` is an ancestor of the tip.
- **The maker's probe** (`<S>/5100/r5/probe`), at open and at close: HEAD `23b1b72d9b271b310cb1277029afcda57691622d`, parents `d7e6c0bd2` and `593176d83`.
  - Porcelain at close (`--ignored`): `0`.
- **Exports.** I took `git archive 593176d83` and `git archive 23b1b72d9`, each with `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`, plus `659efeedd`'s `db/migrations` only.
  - Walled directories absent in both full exports ("No such file or directory" ×3 each).
  - `*DOSSIER*`, `crucible/ANSWERS*` and `.env`: `0` in both.
- **The probe's indexed copy:** 1773 files, equal to the probe's tree outside the walls.

### Evidence, by mandate item

**1. Every site the re-key moved (`35b4a07cf`).** Its stat is 13 files, +56 −50, with the rename at 88% similarity.

- **The migration**, now `0131_a_staged_event_is_kept.sql`:
  - line 1 reads `-- 0131_a_staged_event_is_kept.sql — …`;
  - the number paragraph reads "**THE NUMBER IS 0131, KEYED FOR THE LANDING ORDER.**" and names main's 0129 (HARDENER-1, `659efeedd`), AC-10's 0130, and the history;
  - the record paragraph reads "(0131, provisional)";
  - the mid-fold clause reads "Before 0131";
  - the self-record reads `VALUES ('0131', …)`;
  - `COMMENT ON` occurrences in the file: `0`.
- **The SQL is unchanged** (`r4/tools/sqlcmp2.py`, `bbdc90fe2`'s 0129 against the tip's 0131):
  - the text from `BEGIN;` differs in exactly one line, the self-record literal (`'0129'` → `'0131'`);
  - with only that literal normalised, `tail equal … True`;
  - `strip_comments` output is equal, with whitespace and the literal normalised: `True`;
  - in the `-M` diff, the only non-comment changed lines are the two `VALUES` lines;
  - the probe's 0131 is byte-equal to the tip's (`True`, sha256/16 `d64c8817dbabeaa4`).
- **Remaining `0129` occurrences at the tip**, counted as lines per changed file. The base `a2eed0dfb` has 0 in each.
  - **0131 header: 4 lines** (:10, :11, :14, :17). They name main's HARDENER-1 file, say "0129 and 0130 are absent" on the branch, or give the history. All lawful.
  - **`test_migrations.py`: 6 lines**, not the "three" the brief carried (see A3).
    - :1341-1342 are round 2's warning about two `"0129"` keys, now history.
    - :1344 is the RE-KEYED note.
    - :1396, :1771 and :1774 are the anchor commit's notes naming HARDENER-1's 0129, and the branch-alone 108.
    - All lawful. Three of the six arrived in `434261a55`, so "three" is true of `35b4a07cf` only.
  - **The register: 31 lines**, all inside entry 32 (dated history).
  - **Every other file: 0.**
- **`test_migrations.py`:**
  - `"0131": []` sits at :1348, with a 31-line block directly above it.
  - Through the probe's own `_authorization_comments()`, that block cites both `named="staging_rows_are_kept"` and `named="staging_never_truncated"` (`True True`).
  - The RE-KEYED note is :1344-1347.
- **`db/apply_harness.py`: 7 occurrences of 0131.** They are the definition :297 and the call :2659 of `probe_0131_staged_event_is_kept`, the docstring :298, the marker `n-harness-0131` at :315 and :318, the assertion message :354, and the print line :359.
- **The nine test modules, 0131 by line:** test_staging_kept 6, test_schema_immutability 3, test_console_quarantine 2, test_damper 2, test_api 1, test_console 1, test_drain_worker 1, test_human_act_actor 1, test_criteria_expand 1. Every one is a comment or docstring, and these figures equal the maker's table.
- **The map on the branch:** `**129 migrations**`, the row `0131_a_staged_event_is_kept.sql | 0 | 2 | 0 | 0 | 0`, and Total ALWAYS 94. `archmap --check` on the tip export is byte-equal, exit 0.

**2. My round-3 A1 and A2 as applied (`c20efe0d4`).**
- **The reader sentence** now reads "(:374, branching at :393-394; :681, branching at :655-657 in `_source_stage`)". Its outside-population clause reads "(`0127`:308-309, :349-350)".
- **Every cited line, checked with `sed -n` at the tip and on the probe:**
  - correction.py:385 `AND NOT folded`
  - ratify.py:282 `AND folded = false`
  - handoff.py:374 and :681 SELECT `folded`
  - handoff.py:393-394 and :655-657 branch on `folded`
  - handoff.py:625 `def _source_stage`
  - 0127:308-309 and :349-350 branch on `s.folded`
  - fold.py:480 and :506 are the two flips
- **Two citations do not hold on the probe** (A1). In the merged tree that lands, `worker.py`'s re-entry probe is at :1019-1021, not :924-926. `beat`'s organ isolation is at :1836-1837, not :1741-1742.
- **FOLD-ROLE-1** now reads "(the hand's state notes, `exchange/session-2026-10-11-claude/STATE-2026-10-11.md`): ruling 262's three closures before any real campus — the fold under its own role, the chain closed to `spine_app`, DISABLE TRIGGER refused to non-superusers — plus, added by the hand, the `spine.tenants.synthetic` flip guard". That matches `STATE-2026-10-11.md:1332` ("plus the `synthetic` flip guard from REG-1's doors"). It is honest, and the founder's three closures are now distinct from the hand's addition.

**3. The anchor (`434261a55`).** The commit's only changed assertion is `stripped), 108,` → `112,`. The RLS assertion stays `64`.

Measured by the test's own definition (`r4/tools/anchor.py`: every `db/migrations/[0-9]*.sql` through the probe export's `packages/spine/tests/sqltext.strip_comments`, summing `re.findall(r"ENABLE\s+ALWAYS\s+TRIGGER", s, re.I)`, and likewise `ENABLE\s+ROW\s+LEVEL\s+SECURITY`):

| corpus | migrations | ALWAYS | RLS |
|---|---|---|---|
| main `659efeedd` | 129 | 107 | 64 |
| AC-10's 0130 alone | 1 | 3 | 0 |
| 0131 alone | 1 | 2 | 0 |
| branch tip alone | 129 | 108 | 64 |
| merged probe `23b1b72d9` | 131 (gapless `True`) | **112** | 64 |

107 + 3 + 2 = 112. No other anchor moves.

**4. The three-file resolution on the probe** (`r4/tools/mergecheck.py`).
- **Outside the three files**, the probe and the branch change the same 11 files. For every one of them, the multiset of added and removed lines in probe-against-`d7e6c0bd2` equals that of branch-against-`a2eed0dfb`: files that differ `[]`. So the merge brought exactly this unit's changes in.
- **The register:**
  - `d7e6c0bd2`'s file is a byte-prefix of the probe's: `True`.
  - The appended tail equals the branch's own appended text: `True`, 133 lines.
  - Numstat: `133 0` against `d7e6c0bd2` and `357 0` against `659efeedd`, so append-only against each base.
- **`test_migrations.py`:**
  - Against `d7e6c0bd2`: `66 1`. The one removed line is `-                for s in stripped), 110,`.
  - No line of the branch's file is absent from the probe's (`[]`).
  - By AST, `ALLOWED_WEAKENINGS` has 66 keys, with duplicates `[]`: `"0129": ['CREATE OR REPLACE FUNCTION']` at :1334, `"0130": ['CREATE OR REPLACE FUNCTION', 'DROP CONSTRAINT']` at :1413, and `"0131": []` at :1445.
  - Their blocks, through `_authorization_comments()`: 17, 78 and 31 lines. Only 0131's cites the two `staging_…` probes.
  - `KNOWN_WIDENINGS` has 10 rows; the only one in the 0129–0131 range is AC-10's `('0130', 'spine.restore_reach_tasks.reason', '0094', ('outcome_unknown',))`.
  - The anchor assertions are `['112', '64']`: one ALWAYS assertion, at 112.
  - Dropping the probe's `110` is right, because one count cannot satisfy two assertions.
- **The map.** Its diff against `d7e6c0bd2` is exactly this unit's additions: `165`/`156` → `166`/`157`, `- test_staging_kept.py` added, `130` → `131 migrations`, the 0131 row added, and Total ALWAYS `95` → `97`. `archmap --check` on the probe export: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.

**5. The landing number.**
- The round-5 note says: "main's HARDENER-1 entry is 32, AC-10 takes 33, and STAGING-1 takes 34. This entry's heading is not edited; "32 (provisional)" is read as 34 from this line on."
- The probe's register carries three `## 32 (provisional)` headings, at :727 (HARDENER-1), :762 (AC-10) and :986 (STAGING-1).
- **Nothing mechanical depends on the number.** A grep for `CHECKER_CHANGES` under the probe export's `evals/`, `tools/`, `packages/spine/tests/`, `scripts/` and `.github/` matches 0 files.

**The round-5 note, other checks:**
- It is +51 −0, with 0 removed lines.
- Its round-3 verdict quotes match the saved files. `DOOR-STAGING1-a-r3-5101.md` and `DOOR-STAGING1-b-r3-5102.md` each have BLOCKING "**None.**" and last line `SAFE`, and 5102's sentence is present (`grep -c -F` = 1).
- Its literal revert line equals `git rev-list a2eed0dfb..593176d83`: 26 commits, newest first.

**6. Runs on the probe export, once each, one per shell call, `SPINE_TEST_WORKER=5101`:**

| module | result |
|---|---|
| `test_migrations` | `Ran 10 tests in 0.867s` / `OK` |
| `test_migration_release` | `migration-release: current corpus 131 hashes and repeat verified` / `Ran 18 tests in 50.033s` / `OK` |
| `test_schema_immutability` | `Ran 6 tests in 26.893s` / `OK` |
| `test_staging_kept` | `Ran 6 tests in 25.175s` / `OK` |
| `test_console_quarantine` | `Ran 25 tests in 35.654s` / `OK` |
| `test_damper` | `Ran 57 tests in 37.184s` / `OK` |
| journey 1 | `Ran 1 test in 32.540s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 45.060s` / `OK` |
| `test_fictional_register` (indexed copy) | `Ran 13 tests in 13.903s` / `OK` |

In total: 9 modules, 143 tests, all OK.

- **The apply harness, once.** I ran `python3 -I -B -c "…h.CONTAINER='spine-scratch-pg-5101'…"` over the probe export's `db/`: exit 0, 131 `• applied` lines.
  - `• applied 0129_the_hardener_names_its_catalogs.sql · sha reconciled 919e8642d1ff…`
  - `• applied 0130_an_ambiguous_send_reconciles_or_resends.sql · sha reconciled 14a7347293bb…`
  - `• applied 0131_a_staged_event_is_kept.sql · sha reconciled d64c8817dbab…`
  - AC-10's three 0130 probe lines (output lines 148, 154, 155) are printed before the `• 0131: a staged event is kept — …` line (172). So this unit's named TRUNCATE probe held after AC-10's seal probes in one corpus.
  - Then `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.
- **The map.** `tools/archmap.py --check` is byte-equal, exit 0, on both the probe export and the tip export.
- **The person-data guard** (`pii.py`'s `non_fictional_pii`, one `git diff --no-renames --text -U0` per path, added lines only):
  - Over `bbdc90fe2..593176d83`: `paths=15 added_lines=290 hits=0`. Controls: a look-alike domain gives `['email']`; a fictional pair gives `[]`.
  - **How 290 is counted:** without rename detection the diff lists 15 paths (`numstat --no-renames: +290 -210`). The new 0131 counts whole (176 lines) and the deleted 0129 contributes 0. With `-M`, numstat is +142 −62 over 14 files, and 142 − 28 (the rename's own +28) + 176 = 290.
  - Over the whole unit, `a2eed0dfb..593176d83`: `paths=14 added_lines=911 hits=0`, which equals numstat +911.

## BLOCKING

**None.**

## Advisory

- **A1. Two line citations in 0131's header, and one in the witness docstring, are already wrong in the tree this lands into.** AC-10 adds 97 lines and removes 2 in `worker.py` (`git diff --stat 659efeedd d7e6c0bd2`), above both cited spots.
  - `0131:40` and `test_staging_kept.py:6` say "`worker.py`'s re-entry probe (:924-926)". On the probe, `NOT s.folded` is at `worker.py:1021`, inside the statement at :1019-1021.
  - `0131:115` says "`worker.beat` records it as a named error (`worker.py`:1741-1742)". On the probe, `# noqa: BLE001 — one organ, never the beat` is at :1836.
  - Every other citation holds on the probe today (correction, ratify, handoff, fold, 0127).
  - A migration header is immutable once landed, so this sentence would be false from its first day. The register's mentions are dated history and are fine.
  - Cure before landing: cite by symbol (`worker.py`'s `_LIVE_RATIFICATION`; `beat`'s `organ`), or re-cite against the landing tree (:1019-1021; :1836-1837). Citing by symbol also protects the other line citations from the next shift: the campaign's own rule is to cite by name, because line numbers rot.
  - Record, not behaviour, so advisory.
- **A2. "Provisional" survives in two places after the number was fixed.** 0131's record paragraph reads "(0131, provisional)". The `"0131"` block in `test_migrations.py` opens "the number is provisional and moves at landing". Both now contradict "THE NUMBER IS 0131, KEYED FOR THE LANDING ORDER". This is cosmetic, but the header becomes immutable at landing.
- **A3. The "three in `test_migrations.py`" count belongs to one commit, not the tip.** It is true at `35b4a07cf`. `434261a55` added three more lines naming HARDENER-1's 0129 or the branch-alone count (:1396, :1771, :1774), so the tip has six. All six are lawful. Only the figure, carried from the maker's commit-1 paragraph into the brief, names a different population.
- **A4. The branch is red alone by construction; it lands only as the merged state.**
  - The anchor 108 against 112, and L3 without 0129 and 0130; `test_migration_release` and journey 4 refuse through `infra/migrate.py`. These are the maker's statements and my arithmetic; I did not run the branch alone.
  - The landing must carry `resolve_5100.py`'s three-file resolution on top of AC-10's, and regenerate the map, as 5075's A1 said of AC-10.

## Could not verify

- **The branch alone, red.** By construction and by my counts (108; no 0129 or 0130). Not run by me.
- **Not on my list for the probe:** `test_ac10_crash_replay`, `test_hardener_names_its_catalogs`, journeys 2–5, `test_governed_handoff`, `test_living_loop`, `test_rls_probe`, `test_tenancy_guard`, and four of the six cleanup modules (`test_console`, `test_api`, `test_drain_worker`, `test_human_act_actor`). Their bytes on the probe are the branch's or main's.
- **Whether `659efeedd` is still the main the hand lands on.** I did no fetch. The probe's parent is all I measured.
- **The interpreter and the database version.** Everything ran on local Python 3.14.3 and the floating `pgvector/pgvector:pg18` image. CI's Python 3.12 is a different oracle.

**Disclosures.**
- **No walled path was opened.** In H, I read the four named reports and two lines of `STATE-2026-10-11.md`, and did read-only `git` reads. I wrote nothing in H, in W, or in the maker's probe; I ran only `git archive`, `show`, `diff`, `ls-tree`, `rev-parse` and `status` against them.
- **A convention point.** Some shell calls printed several read-only measurements together, each saving no file.
- **Containers.** I used only `spine-intake-test-pg-5101` (through `db_util`, removed by each module's `stop_db`) and `spine-scratch-pg-5101` (the harness's `finally`). At close, `docker ps -a … | grep -c 5101` gave `0`.
- **Scratch at close.** My exports, the indexed copy and the extract of main's migrations are deleted. Kept under `scratchpad/5101/r4/`:
  - `tools/`: `sqlcmp2.py`, `anchor.py`, `mergecheck.py`.
  - `out/`: `harness-probe.txt`, `archmap-probe.txt`, `archmap-tip.txt`, `pii.txt` and `m-*.txt`.

SAFE
