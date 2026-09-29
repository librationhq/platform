*Saved by the orchestrator, verbatim from the door's hand-back message: the harness's standing instruction to sub-agents refused the door's own report file, and the door did not route around that. The scratch files beside this file are the door's own.*

# DOOR 4665: maker 4662's unit (`577b9b5b` on `claude/gh-instruments-4662`, off `d5ddb3f4`)

**The report is here, not in a file.** The harness's standing instruction to sub-agents is not to write report or findings `.md` files, and it refused maker 4662's `REPORT.md` for that reason. I treat that as the refusal the brief anticipates, so the whole report is in this message.

- **One slip, disclosed.** Before I noticed the refusal applied to me, I wrote an empty skeleton to `…/scratchpad/4665/REPORT.md` through Bash. I then deleted it (`rm` → exit 0).
- **What remains in `…/scratchpad/4665/`:**
  - Tool inputs and outputs: `ARCH_base.md`, `ARCH_head.md`, `parse_door.py`, `db_literals.txt`, `green_head.txt`, `red_w2.txt`, `integrity.txt`, `lexicon.txt`, `commit_msg.txt`, `numstat.txt`, `manifest.txt`.
  - Extracts: `sec57_head.txt`, `table_head.txt`.
- **Effort.** My definition pins xhigh effort; the founder asked for high. I ran as defined.

**Pre-flight**
- `git -C <WT> rev-parse HEAD` → `577b9b5b4aea170b0ca050c1d66e316e81bf804d`.
- `git -C <WT> status --porcelain` → empty (exit 0).
- The same two checks after all my work: HEAD unchanged, and `status --porcelain --ignored` empty.
- W2 at the end: `d5ddb3f4…`, `status --porcelain` empty.

**Item 1(a): the shape guard. The maker's correction of the brief is right.** From 0127's bytes:
- `CREATE FUNCTION spine.eh_event_shape_guard()` (0127:1758–1775) governs only these two literals:
  ```
  IF NEW.literal='redirect.handoff_progress' OR (NEW.literal='redirect.contact_attempted'
    AND (NEW.payload->>'schema'='emergency-handoff/v1' OR NEW.payload->>'variant'='governed_staff_fake')) THEN
  ```
  It is armed as the `eh_event_shape` BEFORE INSERT trigger on `spine.events` (0127:1952).
- The artifact literals are held by three things:
  - `card_scope`'s new arm (0127:1849–1850): `OR (card_id IS NULL AND payload ? 'scope' AND literal IN ('emergency_handoff.artifact_ratified','emergency_handoff.artifact_revoked'))`.
  - `ADD CONSTRAINT eh_artifact_event_shape CHECK (spine.eh_artifact_shape(tenant_id,card_id,literal,payload))` (0127:1852–1853). Inside it, `eh_artifact_shape` (0127:1609–1624) refuses `c IS NOT NULL` and requires `j->>'scope'='tenant'` (0127:1613).
  - At staging, the ELSE arm of `eh_staging_guard` (0127:1671–1675) refuses with the same name.
- The incumbent arms are byte-identical to 0120's (`0120_the_page_lane.sql:69–83`), so 0127 adds exactly one arm.

**Item 1(b): grounding for each phrase in the two new citations (ARCHITECTURE.md:992–1007 at HEAD).**
- **"never a human acknowledgment"** and **"no live activation"**: 0127's own `event_literals` notes.
  - 0127:1829: `'PR81/82: bounded fictional handoff state and recovery, never human acknowledgment'`.
  - 0127:1827: `'PR81/82: named fictional standing authority, no live activation'`.
  - 0127:1828: `'PR81/82: named reversal of standing authority'`.
- **Actor default:** 0127:708, inside `eh_progress_payload` (0127:698–709), reads `'_actor',coalesce(who,jsonb_build_object('type','system_job','ref','emergency_handoff_worker'))`.
- **Human actors only for owner_claimed and human_confirmed:**
  - `who jsonb` is declared at 0127:761 and assigned only twice: 0127:865 (`op:='owner_claimed' … who:=jsonb_build_object('type','human','ref',actor.handle)`) and 0127:948 (`human_confirmed`, `who:=fact.payload->'_actor'`, with type `human` enforced at 0127:939).
  - Every other `eh_progress_payload(` call (0127:967, 1067, 1097, 1115, 1120, 1128, 1142, 1150, 1157, 1246, 1263, 1273, 1277, 1287, 1317) passes no `who`.
  - The event's actor columns must equal the staged `_actor` (0127:1764).
- **Both artifact literals in the human-act census:** `HUMAN_ACT_LITERALS` is at `packages/spine/store/fold.py:82–84` (`"emergency_handoff.artifact_ratified", "emergency_handoff.artifact_revoked",`). **The brief's path `packages/spine/triage/fold.py` does not exist.** That file is unchanged: `git diff --quiet d5ddb3f4 HEAD -- packages/spine/store/fold.py` → exit 0.
- **"CARD-FREE and TENANT-SCOPED, payload `scope` tenant":** 0127:1613 plus 0127:1849–1850.
- **"which names exactly these two literals and no blanket namespace":** the arm uses `literal IN (…)`, not `split_part` (0127:1850).
- **"the episode's own card, bound by eh_event_shape_guard":** true by composition (see advisory A3).
- **Result: no phrase is unsupported by the bytes.**

**Item 1(c): contract 4650.**
- `git -C <WT> ls-files | grep -i 'CONTRACT-4650'` → nothing (exit 1).
- `git grep -n -i 4650` finds it cited only at ARCHITECTURE.md:998 and :1006.
- **The neighbouring citations in the table cite nothing out of tree by document name.** A scan of lines 972–1052 for contract, `exchange/`, ratification, council, ruling and `.md` finds only ruling and act ids: Q-18 at :981, the 4AM council at :981, "his supersession ruling" at :1012, R6 at :1033, C5-7 at :1037, and "ratified by the founder 2026-08-28" at :1045.
- No written convention in the table forbids an out-of-tree citation, so this is advisory (A2).

**Item 1(d): the maker's disclosures are honest.**
- The maker disclosed the fourth trailer, the untested lexicon module ("Not established"), and that the contract and PR-116 are absent from the tree.
- **One prediction was wrong.** The maker said three lexicon tests were "likely red"; I measured two (item 7). It was labelled a hedge.
- **Not disclosed:** the "timing constants" imprecision (A5).

**Item 2: shape.**
- `git diff --numstat d5ddb3f4 HEAD` → `16 1 ARCHITECTURE.md` and `16 2 packages/spine/tests/test_access_matrix.py`.
- **The test hunk** (`@@ -251,9 +251,23 @@`) changes `len(self.surfaces), 76,` to `84,`. The old line `"view entered or left the system. (75→76 on 2026-09-15 is 0124's "` becomes the dated 0127 entry and is carried after `Before: ` as `"75→76 on 2026-09-15 is 0124's "`.
  - Every other changed line is prose inside the assertion message.
  - No regex, threshold, scanner, filter, `_surfaces` query, `_is_owner` or exclusion changed.
- **ARCHITECTURE.md:** the one removed line (base :992) is `contact_attempted · handoff_confirmed · **\`protect.\``.
  - The added span starts with `contact_attempted · handoff_confirmed · ` → True, and ends with `· **\`protect.\`` → True (my script).
  - The line prefix is byte-equal: `cmp <(head -n 991 base) <(head -n 991 head)` → exit 0.
  - The line suffix is byte-equal: `cmp <(tail -n +993 base) <(tail -n +1008 head)` → exit 0.
- **Marker lines:** `git diff d5ddb3f4 HEAD -- ARCHITECTURE.md | grep -c '⌁\|⚑'` → `0` (exit 1).
  - The one marked line moves from :1434 at base to :1449 at HEAD, with the same sha256 at both (`cdae1e44e8f234a9…`).
- **Everything else unchanged:**
  - `git diff --quiet d5ddb3f4 HEAD -- db/ packages/spine/triage packages/spine/worker.py packages/spine/tests/test_governed_handoff.py packages/spine/tests/test_assignment_words.py ARCHITECTURE_MAP.md` → exit 0.
  - The same check on the brief's 15 sealed paths → exit 0.
  - All 19 named files are tracked (`ls-files --error-unmatch` → 0 each), so these checks are not vacuous.
  - `tools/session.py` `SEALED` (:108–121) is a subset of the brief's sealed set.
  - `python3 -B tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.

**Item 3: the total.**
- The module's own query (`test_access_matrix.py:162–167`), run against my store after the HEAD green run, returned **`84`**. The latest `schema_migrations` row is `0127`.
- **The eight surfaces** (the catalogue returned 27 rows for `emergency_handoff%`; 19 are indexes, relkind `i`, which the count excludes):

| surface | relkind | rls | forced | tenant_id | owner (super) |
|---|---|---|---|---|---|
| spine.emergency_handoff_artifacts | r | t | t | t | postgres (t) |
| spine.emergency_handoff_attempts | r | t | t | t | postgres (t) |
| spine.emergency_handoff_heads | r | t | t | t | postgres (t) |
| spine.emergency_handoff_outbox | r | t | t | t | postgres (t) |
| spine.emergency_handoff_permits | r | t | t | t | postgres (t) |
| spine.emergency_handoff_revocations | r | t | t | t | postgres (t) |
| spine.emergency_handoff_settings | r | f | f | f | postgres (t) |
| spine.emergency_handoffs | r | t | t | t | postgres (t) |

- **Only 0124 and 0127 create tables or views.** `grep -inE 'CREATE (UNLOGGED )?(TABLE|VIEW|MATERIALIZED VIEW)|CREATE OR REPLACE VIEW|DROP (TABLE|VIEW|MATERIALIZED VIEW)|PARTITION OF' db/migrations/012[4-9]*.sql` finds:
  - 0124:91, `spine.ai_prose` (the 75→76 step);
  - 0124:152, `CREATE OR REPLACE VIEW console.card_evidence`, which already existed since 0028 and so adds no surface;
  - the eight `CREATE TABLE` lines in 0127 at :80, 93, 120, 126, 141, 180, 208 and 229;
  - nothing in 0125 or 0126.
  - So 84 − 8 = 76, the old pin.
- **Grants:** `grep -c GRANT 0127` → `0`.
  - Among non-superuser, non-`pg_` roles, only `spine_app` holds anything on the eight: SELECT 8, INSERT 8, UPDATE 8, no DELETE.
  - The ACL on every table is `{postgres=arwdDxtm/postgres,spine_app=arw/postgres}`. That comes from 0116:67–68, `ALTER DEFAULT PRIVILEGES IN SCHEMA spine GRANT SELECT, INSERT, UPDATE ON TABLES TO spine_app`.
- **What `test_every_GRANTED_cell_is_PINNED_with_a_reason` excludes:** `live = {cell for cell, ok in self.matrix.items() if ok and cell[0] != "spine_app" and not self._is_owner(cell)}` (:224–226). `_is_owner` (:476–478) is `self._owners().get(surface) == role`, where the owner comes from `c.relowner::regrole`.
  - The owner here is the superuser `postgres`, which is not in `_roles` (`NOT rolsuper`).
  - This matches the maker's description.

**Item 4: the table, read through the test's own parser.**
- `parse_door.py` slices the test's parsing body **verbatim at run time** from `test_assignment_words.py` lines 98–111 and prints what it executed. It compares against `SELECT literal FROM spine.event_literals` from my store (92 rows).
- **HEAD:** `namespaces: 24 canon: 92 db: 92`, `only in DB: []`, `only in canon: []`. The new cells read as `emergency_handoff.artifact_ratified`, `emergency_handoff.artifact_revoked` and `redirect.handoff_progress`, beside the incumbent `redirect.` words.
- **Base (`git show d5ddb3f4:ARCHITECTURE.md`):** `namespaces: 23 canon: 89 db: 92`, `only in DB: ['emergency_handoff.artifact_ratified', 'emergency_handoff.artifact_revoked', 'redirect.handoff_progress']`, `only in canon: []`.
- **Nothing in the two new citations can split a cell or strip a word.** They are 408 and 490 characters. Each has 0 `)` and 0 `·`, and neither has a `` `ns.` `` token. The only backticked token is `` `scope` ``, which has no dot, so the namespace split never matches it.
- **No sentence in §5.7 announces the table's size or namespace count.**
  - Searching §5.7 (lines 884–1328) for `89|92|23|24`, the spelled-out numbers and "namespaces" finds only :941 ("across all namespaces") and :944 ("enumerated system-scoped namespaces (§5.9)"). Neither is a count.
  - A whole-file count-announcing pattern → `0` (exit 1).
- **The heading "The closed taxonomy (one table)" (:946) is still true:** the cells were added inside the same table, which runs from :972 to :1052.

**Item 5: red, then green, re-run by me.**
- **HEAD, WT, worker 4665:** exit 0. All 11 tests `… ok`, `Ran 11 tests in 36.915s`, `OK`.
- **W2** (`rev-parse` → `d5ddb3f480697bb3dd35e72a67b98ec3c628c197`), same command, worker 4665: exit 1.
  - `AssertionError: 84 != 76 : the surface count moved to 84. A table or view entered or left the system. (75→76 on 2026-09-15 is 0124's …`
  - `… canon/store drift — only in DB: ['emergency_handoff.artifact_ratified', 'emergency_handoff.artifact_revoked', 'redirect.handoff_progress']; only in canon's table: []`
  - `Ran 11 tests in 33.593s` / `FAILED (failures=2)`.
  - W2's `status --porcelain` was empty afterwards. I never touched containers 1–6.

**Item 6: regression.**
- `SPINE_TEST_WORKER=4665 python3 -B -m unittest packages.spine.tests.test_suite_integrity` → exit 0, `Ran 6 tests in 34.686s`, `OK`.
- `archmap --check` → exit 0, as in item 2.
- By reading: only two tests open the real ARCHITECTURE.md.
  - `test_assignment_words.py:96` was run above.
  - `test_criteria_seal.py:316` anchors at `### 5.6 Notify`, which sits inside the byte-identical prefix.
  - `evals/check_pins.py:31–35` `CANONICAL` checks only that the file exists.

**Item 7: the lexicon module at HEAD.** Exit 1, `Ran 17 tests in 0.433s`, `FAILED (failures=2)`:
- `FAIL: test_the_map_is_TOTAL_over_every_registry_a_surface_reads` → `AssertionError: Lists differ: [] != ['event:emergency_handoff.artifact_ratifie[77 chars]ess']`. The three missing entries are `event:emergency_handoff.artifact_ratified`, `event:emergency_handoff.artifact_revoked` and `event:redirect.handoff_progress`.
- `FAIL: test_A20_carries_the_DERIVED_counts_and_not_last_months` → `AssertionError: False is not true : §11-A20's count has fallen behind the schema … Derived now: 117 in the map, 92 event literals, 122 words across the six registries, 88 still unmapped. Missing anchor: 'TOTAL over 117 words'`.
- `test_A35_carries_exactly_the_unmapped_words` → `ok`, which is not what the maker predicted.
- **This unit cannot have caused it.** The module's inputs are `web/src/console/lexicon.ts`, `db/migrations`, `design/console/DESIGN.md`, the `design/console/variants` candidate, and `web/src/console/*.tsx` (:66–69, :923). `grep -c 'ARCHITECTURE\|test_access_matrix'` on the module → `0`. The numstat names neither input, so this red is the tree's, identical at d5ddb3f4.
- **The maker's reading of the lag holds.**
  - `lexicon.ts` has none of the three words (grep → 0, exit 1); neither does DESIGN.md.
  - DESIGN.md:914 (the A20 row) carries `TOTAL over 114 words` and `event_literals` 89.
  - DESIGN.md:930 (the A35 row) carries `EVENT LITERALS (80 of his 89)`.
  - §5.7's prose list (ARCHITECTURE.md:948–966) lacks `emergency_handoff.*` and `page.*`.
  - §5.9 (:1543–1546) names only `degrade.*`, `restore.*` and anchor/checkpoint as `card_id = NULL`.

**Item 8: the commit.**
- `git log -1 --format=%B | git interpret-trailers --parse` →
  ```
  Landing-Basis: founder 2026-09-29 · PR116 instrument reconciliation under live continuation
  Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
  Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```
- **A second `co-authored-by` is lawful to the gate.** `evals/check_landing.py:190` is `SINGULAR_TRAILERS = frozenset({BASIS_TRAILER})`, and only it is refused when repeated (:480). `ATTRIBUTION_TRAILER` is checked for presence only (:704–705). This is by reading; I did not run the checker.
- **The body's `Work manifest:` matches the numstat.** `cmp` of the manifest block against `git diff --numstat d5ddb3f4 HEAD` → exit 0, tabs included.
- No remote-tracking ref or upstream exists for the branch locally.

**Item 9: the bypass question. No instrument is weakened.**
- **The moved pin is derived to a named migration.** 76→84 is 0127's eight named tables: the catalogue shows exactly eight relkind `r` rows, and no other table or view DDL exists in 0124–0127.
- **Canon carries no literal the store lacks.** `only in canon: []` at HEAD.
- **No non-literal token became visible to the parser.** The four new tokens it reads are all store literals, and the parser's set-equals the store in both directions.
- The GRANTED-cell test and its exclusions are unchanged and green. The set-equality test is unchanged. Neither diff touches a derivation.

**Item 10: resources.**
- Before, `docker volume ls -q | wc -l` → `12`, while oracle containers 1, 3, 4, 5 and 6 and 4664 were live.
- My container's volume was `a18365b0…`.
- `docker rm -f -v spine-intake-test-pg-4665` → exit 0. The name filter then printed nothing, and `grep -c a18365b0…` over the volume list → `0` (exit 1).
- **After, the count is `7`, so before ≠ after.** The difference comes from other workers: containers 1–6 finished and removed themselves, and 4664 replaced its volume.
- **None of the seven is mine.** They are the six long-standing volumes the maker listed (`7e6cf19d`, `9cd26430`, `892c55f8`, `b68ff35d`, `d8b0b02e`, `d79c49f5`) and 4664's current `da08e189`.
- Every intermediate container of mine was recreated through `db_util.start_db`'s `docker rm -f -v` (db_util.py:49, 53). I touched no other container.

## BLOCKING
**None.**

## Advisory
- **A1. The full oracle stays red after this unit alone: `test_console_lexicon` has 2 failures at HEAD, and its inputs are identical at d5ddb3f4.**
  - Evidence is in item 7. This is a finding about the tree, not against this unit.
  - PR-118 (maker 4666) is the planned cure.
  - Correct one premise before it is relayed: `test_A35_carries_exactly_the_unmapped_words` is **green** today. A35's "EIGHTY-EIGHT" still equals the derived 88 unmapped, because the three words are absent from the map rather than `null`. The A35 edit becomes forced only once PR-118 adds three `null` entries, which makes the unmapped count 91.
- **A2. The two new citations name "the adopted governed-handoff contract 4650, its §3 literal table". Neither that document nor its adopting record is in the tree.**
  - `ls-files | grep -i CONTRACT-4650` → nothing.
  - The tree's `exchange/PRESUMED_RULINGS.md` has neither `## PR-81 ` nor `## PR-116 ` (`git grep -F` → exit 1); both exist only in C's worktree. C's `## PR-81 ` entry is at line 1016.
  - The citation's content matches the contract: its §3 table rows are at `…/governed-handoff-CONTRACT-4650.md:47–51`, and §3 also says "Migration enumerates **only the two artifact literals** as additional card-free acts" (:57).
  - Every other new-namespace citation in the table names a founder ratification or the D-059 act. These name an engineering contract that PR-81 calls "root's disclosed engineering interpretation, not a claim that the founder personally minted the words".
  - The rows do not overclaim, because they never say founder-ratified. But "adopted" does not say who adopted it, and a fresh clone cannot follow either citation.
  - Two options for the hand: land the contract, or name PR-81 and its own qualifier. 0127's own notes already cite `PR81/82` out of tree.
  - Whether canon's authoritative table may admit words on a presumed ruling is his to confirm. PR-116 already routes integration through his live word.
- **A3. "CARD-SCOPED, the episode's own card, bound by 0127's eh_event_shape_guard" is true by composition, but the citation names only the event-side guard.**
  - The equality with the episode's card is checked at staging by `eh_staging_guard` (0127:1649–1656) and set by `eh_stage_capture` (0127:741–744).
  - `eh_event_shape_guard` (0127:1760–1765) binds the sealed event to that staging row's card and actor.
  - `card_scope`'s first arm (0127:1836) also forbids a NULL card for this literal.
  - If a further additive commit happens, name both guards.
- **A4. "each a declared human's act, seated in the fold's human-act census" states the word's class, not a store guarantee.**
  - It is consistent with `store/fold.py:83–84` and with the table's own phrasing for `claim.reratified` (:1023–1024) and `page.acknowledged` (:1048–1049).
  - However, 0127:1672–1673 records that "An explicit machine counterexample or missing actor remains fold-visible; it is never usable authority".
  - The staging guard strips `_actor` before the shape check (0127:1674). What refuses such a row as authority is the authority reader `eh_artifact_proof` (0127:292–316; human `ratified_by` at :313).
  - The same shape exists for the handoff_progress row. It carries a human actor for `human_confirmed` yet is "never a human acknowledgment": it records the incumbent `redirect.handoff_confirmed` actor (0127:936–948) and does not constitute a new acknowledgment. Both statements are true; the juxtaposition may read as tension.
- **A5. The test message's "one provisional version-1 row of timing constants that its own trigger keeps immutable" is slightly imprecise.**
  - Twelve of the fourteen settings keys are durations; `max_starts` and `batch_limit` are counts (0127:84, 87–88).
  - The trigger `eh_settings_immutable` refuses UPDATE, DELETE and TRUNCATE (0127:89–90). A second row is refused by `PRIMARY KEY CHECK (version = 1)` (0127:81), not by the trigger.
  - This is prose in a test message, not canon (P3).
  - The message's other claims check out against the catalogue and 0116/0127. That includes "GRANTED TO NO MATRIX ROLE" with the spine_app caveat, which follows the file's own 0120 and 0124 entries (:277, :286–289).
- **A6. Canon lag, per §3.15's second-site rule: pre-existing, extended by one namespace, correctly left alone by this unit, and docketed by PR-118.**
  - §5.7's prose shorthand list (:948–966) lacks `emergency_handoff.*`, which is the omission class its own parenthesis names (:966–970).
  - §5.7:943–944 and §5.9:1543–1546 enumerate the card-nullable namespaces as degrade, restore and anchor only. The schema's `card_scope` also admits card-free `access.*`, `appeal.*` and `page.*` members (0127:1842–1846, carried from 0120) and now the two artifact literals (0127:1849–1850).
- **A7. The brief had two errors of its own.**
  - `packages/spine/triage/fold.py` does not exist. The file is `packages/spine/store/fold.py`, which I checked separately: diff exit 0.
  - The brief's "volume count before equals after" cannot hold on a shared daemon while other workers churn. Item 10 establishes closure by volume id instead.

## Could not verify
- Whether the founder's live word covers `Landing-Basis: founder 2026-09-29 · PR116 …`. By reading, the trailer is well-formed to `BASIS_FORMS` (`check_landing.py:238`); his word is not something I can observe.
- That the lexicon red exists at d5ddb3f4 in W2 was not run there. The brief named HEAD only. I established it by input identity: the numstat names neither of the module's inputs.
- The full oracle, `scripts/land.sh`, `evals/check_landing.py --base/--head` and `--message` were not run: they are forbidden or were not named. Item 8 is by reading.
- Whether contract 4650's "adopted" status equals a ratification in his eyes (A2). PR-81 is a presumed ruling, and I read it only in C's worktree.
- That the branch was never pushed: I checked local refs only (no remote-tracking ref, no upstream), with no network query.

SAFE
