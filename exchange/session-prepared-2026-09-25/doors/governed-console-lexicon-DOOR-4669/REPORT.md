*Saved by the orchestrator, verbatim from the door's hand-back message: the harness's standing instruction to sub-agents refused the door's own report file, and the door did not route around that. The scratch files beside this file are the door's own.*

# DOOR 4669: review of maker 4666's commit `7b3456e4` (console lexicon and §11 meet 0127's three words, PR-118)

**The report file was not written.** I have no Write tool. The harness's standing instruction is "Do NOT Write report/summary/findings/analysis .md files", and the maker's identical write was refused. Writing the file through a Bash heredoc would be routing around that refusal, so I did not. This message is the whole report. Scratch files are only under `…/scratchpad/4669/`: `red_w2.txt`, `derive4669.py`, `lexicon_base.ts`, `DESIGN_base.md`, `intermediate4669.py`, `green_*.txt`, `npm_*.txt`, `commit_body.txt`, `volumes_*.txt`.

Model: Claude Opus 5.5. My definition pins xhigh effort and the founder asked for high. I ran as defined and note it here.

## Tip, as the brief orders
- `git -C "<WT>" rev-parse HEAD` → `7b3456e434c302e9a5f48ddd78caa86a4b64af9a`
- `status --porcelain` → empty (exit 0)
- `--ignored` → `!! web/dist/`, `!! web/node_modules/`, `!! web/tsconfig.tsbuildinfo`
- `rev-parse HEAD~1` → `d5ddb3f480697bb3dd35e72a67b98ec3c628c197`
- After all my runs, status was still empty and HEAD unchanged.

## Mandate, item by item

**1(a) The red at the untouched tree: confirmed as two FAILs, not three.**
- W2: `git -C "<W2>" rev-parse HEAD` → `f5c4a84db8a5d7e285c543225e583c67eb68f730`, and its status was empty.
- The unit is not in W2: `merge-base --is-ancestor 7b3456e4 HEAD` → exit 1.
- The relevant paths at W2 are unchanged from base: `git diff --quiet d5ddb3f4 HEAD -- web/src/console/lexicon.ts design/console/DESIGN.md packages/spine/tests/test_console_lexicon.py db/migrations` → exit 0.
- `env -C "<W2>" SPINE_TEST_WORKER=4669 python3 -B -m unittest -v packages.spine.tests.test_console_lexicon` → exit 1:
  - `test_the_map_is_TOTAL_over_every_registry_a_surface_reads (…) ... FAIL`
  - `**A20 QUOTES SIX NUMBERS ABOUT THE MAP AND NOTHING HELD ANY OF ... FAIL`
  - `AssertionError: Lists differ: [] != ['event:emergency_handoff.artifact_ratifie[77 chars]ess']`
  - `AssertionError: False is not true : §11-A20's count has fallen behind the schema — … Derived now: 117 in the map, 92 event literals, 122 words across the six registries, 88 still unmapped. Missing anchor: 'TOTAL over 117 words'`
  - `Ran 17 tests in 0.413s` / `FAILED (failures=2)`
  - `test_A35_carries_exactly_the_unmapped_words (…) ... ok`
- W2's status was still empty afterwards (exit 0).
- **Why A35 is green at base.** That test compares the map's own `null` keys against the row (`test_console_lexicon.py:766–777`), so a word the map lacks cannot redden it. The maker brief's expectation of three FAILs was wrong by construction.
- **The intermediate state, reproduced in scratch only.** `intermediate4669.py` runs the HEAD lexicon against the base DESIGN.md, which I wrote to scratch. It printed `FAIL: test_A35_carries_exactly_the_unmapped_words` with `A WORD IS UNMAPPED IN THE CODE AND ABSENT FROM §11-A35 … ['event:emergency_handoff.artifact_ratified', 'event:emergency_handoff.artifact_revoked', 'event:redirect.handoff_progress']`, and the A20 FAIL with `91 still unmapped`. That script does not pass the test result through its exit status, so the verdict is those printed FAIL lines, not an exit code.

**1(b) The counts moved beyond the brief's list: every one is right; none is wrong.** All were checked against my derivation in item 3.
- `(~~107~~ ~~114~~ **117** keys)`, lexicon.ts:37: right (117 keys). The three words change it, and §3.15 forces the move.
- `~~Eighty-eight of the 114~~ Ninety-one of the 117`, :42: right (91 null). Forced.
- `~~eighty~~ **eighty-three** event words`, :76: right as a count of `null` event keys (`null_event 83`). The same bullet's "9 of 92" forces it (92 − 9 = 83).
- The EVENT LITERALS banner inside the map body, :139–142: `**92 words, those eleven plus 0127** — re-counted 2026-09-29`. Right: my per-migration count gives 0002 75, 0076 1, 0079 1, 0084 2, 0094 1, 0095 1, 0102 1, 0114 1, 0120 3, 0122 2, 0123 1, 0127 3, a cumulative 92 over twelve migrations (eleven plus 0127). This one is outside the literal wording of PR-118 ("the header's counts … nothing else"); see A1.
- One figure the three words change was not moved; see A2.

**1(c) The history left as written.**
- lexicon.ts "(82 → 89)" is truly dated history: it is the 2026-08-29 recount paragraph's own record.
- In the A20 row, "98 words had no sentence" (past tense, "this arc"), "THE ~60 WAS AN UNDERCOUNT" and "18 came back ruled" (the sitting) are all dated.
- In the A35 row, "down from ninety-eight" and "eighteen seated, two ruled raw" are dated.
- **lexicon.ts:86–90, "The eighty-one that remain have no surface yet … The newest of them is C5-7's `quarantine.readmitted` (0102)", is not clearly history.**
  - It is present tense, and it sits in the same block whose "true shape" sentence at :66–68 both recounts treated as live.
  - `git log -S 'eighty-one that remain'` → only `fb175306`, which introduced it. The 2026-08-29 recount (`05002713`) left it too.
  - Pre-existing; see A2.

**1(d) The maker's "could not verify" items.**
- The 50/28/2 split of the 80 older words is honestly not re-derived. I did not re-derive it either.
- "NOT APPLIED" is true: 0127:1 reads `-- PR89 corrected source draft, NOT APPLIED`. It hides no defect here, because the guard parses migration text.
- **Whether `redirect.handoff_progress` folds into `spine.events`: I settled this by reading. I did not drive it.** It folds, card-scoped, and nothing refuses it:
  1. `eh_progress_payload` always writes `_actor` as `{type, ref}` (0127:708, `coalesce(who, system_job/emergency_handoff_worker)`).
  2. The word is not in `HUMAN_ACT_LITERALS` (fold.py:82–84 lists only the two artifact words from 0127), so the fold does not refuse it for a missing human.
  3. The fold's shape check passes (fold.py:443), `_actor` is stripped from the payload (fold.py:446–447), and the row is inserted with the actor columns (fold.py:457–464).
  4. `eh_event_shape_guard` (0127:1760–1772) requires a non-null `card_id`. That holds: the capture stages the episode's `card_id` (0127:742–743), and the column is `NOT NULL` (0127:144). It also requires a staged row with `payload-'_actor'` equal to the sealed payload and `_actor` equal to the actor columns, which the fold supplies.
  5. `card_scope`'s first arm admits a card-scoped `redirect.*` row (0127:1836).
  6. Only one BEFORE INSERT trigger exists on `spine.events`, and this is it: `git grep -n -i -E 'ON spine\.events( |$)' -- db/migrations` → 0127:1952 plus 0002's UPDATE/DELETE guard.
  7. `read_ledger` then keeps it for its card (ledger.py:239). Ledger.tsx renders every entry through `Headline` (:391, :415) with no literal filter.
  - So the note's "the card Ledger renders it raw" is supported by reading.
- "No test started a container" is confirmed; see item 9.

**2. Shape.**
- `git diff --numstat d5ddb3f4 HEAD` → `2 2 design/console/DESIGN.md` and `46 12 web/src/console/lexicon.ts`; `--name-only` lists exactly those two paths.
- **DESIGN.md.**
  - `diff -U0` gives two hunks, `@@ -914 +914 @@` (the A20 row) and `@@ -930 +930 @@` (the A35 row).
  - The A35-RAT row (line 931) hashes to `0cda048b…7d90` at both base and HEAD.
- **lexicon.ts: the 46 `+` lines are 3 new `null` entries, 25 indent-2 leading-note lines (8 + 5 + 12) and 18 header or banner lines moved by the strike rule.** Each `-` line's struck content survives inside a `+` line:
  - `(~~107~~ **114** keys)` → `(~~107~~ ~~114~~ **117** keys)`
  - `Eighty-eight of the 114` → `~~Eighty-eight of the 114~~ Ninety-one of the 117`
  - `now: 114 keys · 26 · 88` → `~~…~~ 117 · 26 · 91` plus one dated sentence
  - `**114 keys, 26, 88** at 2026-08-29` → `~~114, 26, 88~~ at 2026-08-29, **117, 26, 91** at 2026-09-29`
  - `9 of ~~82~~ **89**` → `9 of ~~82~~ ~~89~~ **92**`
  - `~~seventy-three~~ **eighty**` → `~~seventy-three~~ ~~eighty~~ **eighty-three**`
  - The banner's `**89 words … 0123**` → `~~89 words … 0123~~ …; **92 words, those eleven plus 0127** — re-counted 2026-09-29`
  - The remaining `-` lines are pure re-wraps.
- **No entry's value is a sentence.** `grep -n "emergency_handoff\|handoff_progress" web/src/console/lexicon.ts` → entry lines 201, 207 and 272 each end `null,`; lines 59–60 are the header sentence.
- **No existing entry changed.** Searching the diff for a `-` line carrying `'event:` → exit 1.
- **Everything else is byte-identical:**
  - `git diff --quiet d5ddb3f4 HEAD -- db/ packages/ ARCHITECTURE.md ARCHITECTURE_MAP.md 'web/src/console/*.tsx'` → exit 0.
  - The sealed set (`tools/session.py:108–121` plus `1_Vision.md`, `CAMPAIGN_CONTRACT.md`, `CLAUDE.md`) → exit 0.
  - The rest of `web/` apart from `lexicon.ts` → exit 0.
- **Alphabetical placement:** 92 event keys, and `sorted True`. The neighbours are `delivery.suppressed_shadow < artifact_ratified < artifact_revoked < impact.assessed` and `handoff_confirmed < handoff_progress < report.dispositioned`.

**3. The parser and the numbers, re-derived.** `env -C "<WT>" PYTHONPATH=. python3 -B …/4669/derive4669.py` → exit 0. It uses the test module's own functions.
- `n_domain 117`, `n_events 92`, `n_all 122`, `n_unmapped 91`
- `sizes {'notice_state': 9, 'urgency': 4, 'delivery': 9, 'channel': 5, 'reason': 3}`
- `keys 117 with_sentence 26`, `null_event 83`, `event_with_sentence 9`
- `head_comment_indents {2: 138, 4: 3}` and `base_comment_indents {2: 112, 4: 3}`, both inside {2, 4}.
- The base file was parsed with the same `parse_lexicon`: `base_keys 114 base_with_sentence 26 base_null 88`.
- `added ['event:emergency_handoff.artifact_ratified', 'event:emergency_handoff.artifact_revoked', 'event:redirect.handoff_progress']`
- `removed []`, `value_changed []`, `block_changed []`: no existing entry's parsed block moved.
- `missing [] extra []`
- **The A20 row, grepped for the anchors, prints all four:**
  - `TOTAL over 117 words`
  - `` (`spine.event_literals` 92 · `notices.state` 9 · `notices.urgency` 4 · `delivery_projections.state` 9 · `.channel` 5 · `restore_reach_tasks.reason` 3, **122 in all**) ``
  - `it is 92 event literals and 122 words in all`
  - `91 still wait`
- **The A35 list equals the map's `null` keys:** `listed 91 nulls 91 equal True`, and the test is `test_A35_carries_exactly_the_unmapped_words … ok`.

**4. The buckets, against the bytes.**
- **(a) Card-free words can never reach the card Ledger.**
  - `ledger.py:239` reads `mine = [r for r in rows if r["card_id"] == wanted]`, and `read_ledger_as_recorded` filters the same way.
  - The artifact words are forced to be card-free by `eh_artifact_shape` (0127:1613, `IF c IS NOT NULL … RETURN false`), which is checked by `eh_artifact_event_shape` (0127:1852–1853). `card_scope` admits NULL for them (0127:1849–1850), and their producers stage NULL (0127:653–654 and 0127:676–677).
  - The only event-word lexicon callers in `web/src` are `Ledger.tsx:210` and `CaseRoom.tsx:350`.
- **(b) `redirect.handoff_progress` is card-scoped, and nothing in production reaches it today.**
  - It is card-scoped: 0127:144, 742–743, 1650, 1762.
  - It is staged by `eh_stage_capture` (0127:731–744), fired by `z_eh_stage_capture` on the episode, attempt, outbox and permit tables (0127:1884, 1894, 1899, 1904).
  - `git grep -n -i 'insert into spine.emergency_handoffs' -- packages/ db/migrations` → only `packages/spine/tests/test_governed_handoff.py`, eight lines.
  - The wider search adds `db/apply_harness.py:260`, which is a harness. The production code in `triage/handoff.py` only SELECTs from the table and UPDATEs it (:768 `claim_handoff`).
- **(c) No web caller.** The brief's `git grep -n 'emergency-handoff\|emergency_handoff\|handoff_progress' -- web/src` exits **0 at HEAD, because it matches the unit's own `lexicon.ts` lines**.
  - It exits 1 at `d5ddb3f4`.
  - It exits 1 at HEAD with `':!web/src/console/lexicon.ts'`.
  - The precedent holds: `git grep -n '/ratify' -- web/src` → exit 1 (the `claim.reratified` route is `console_api.py:1112`).
- **Verdict: the bucket is right today.** The 83 event literals split as 50 + 31 + 2, and "with no surface" is 81. The C-P performer will move `handoff_progress` into the "reaches a real surface" bucket when it lands (A6).

**5. Red then green, re-run by me in WT at HEAD.**

| run | result | exit |
|---|---|---|
| `SPINE_TEST_WORKER=4669 python3 -B -m unittest -v packages.spine.tests.test_console_lexicon` | 17 `... ok` lines, `Ran 17 tests in 0.399s` / `OK` | 0 |
| `test_console_design` | `Ran 20 tests in 0.139s` / `OK` | 0 |
| `SPINE_TEST_WORKER=4669 … test_suite_integrity` | `Ran 6 tests in 30.905s` / `OK` | 0 |
| `python3 -B tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` | 0 |
| `npm --prefix "<WT>/web" ci` | `added 167 packages, and audited 168 packages in 2s` (plus `4 vulnerabilities (3 moderate, 1 high)`, already present) | 0 |
| `npm --prefix "<WT>/web" test` | `Test Files  11 passed (11)` / `Tests  369 passed (369)` | 0 |
| `npm --prefix "<WT>/web" run build` | `✓ 117 modules transformed.` / `✓ built in 400ms` | 0 |

I read `scripts/land.sh:532–536` first; these three web commands are its non-`LAND_VERIFY` branch. Node is v26.0.0 and npm is 11.12.1, both at `/opt/homebrew/bin`. I ran neither the full oracle nor `land.sh`.

**6. The register's voice.**
- **The quotes are exact.** "named fictional standing authority, no live activation", "named reversal of standing authority" and "bounded fictional handoff state and recovery, never human acknowledgment" match 0127:1827–1829 after its `PR81/82: ` prefix.
- **"At most one per episode revision"** is supported by the `eh_progress_once` unique index (0127:1862–1863), plus 0127:1652–1653 and 1768–1770.
- **The pointer to `redirect.handoff_confirmed`** is supported by `triage/release.py:36` ("the named human's acknowledgment").
- **No sentence is minted in the founder's voice.**
  - All three values are `null`.
  - No `A35-RAT` cite was added; the ratification test is green.
  - The A35 parenthetical's backticked words carry no `event:` colon, so the test's list regex cannot read them as listed words.
- **The strike rule is followed exactly:** old struck, new beside it, dated 2026-09-29. DESIGN.md uses plain replacement, following the precedent of `05002713`: `git show --word-diff` shows `[-113-]{+114+}`, `[-**EIGHTY-SEVEN-]{+**EIGHTY-EIGHT+}` and so on. The anchors force it: "TOTAL over ~~114~~ 117" would miss the anchor.
- **Two claims are a little looser than the bytes;** see A4 and A5.

**7. The commit.**
- `git log -1 --format=%B > …/commit_body.txt`, then `git interpret-trailers --parse < …` → exit 0:
  - `Landing-Basis: founder 2026-09-29 · PR118 console lexicon reconciliation under live continuation`
  - `Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1`
  - `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>`
  - `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`
- The `Work manifest:` lines `2	2	design/console/DESIGN.md` and `46	12	web/src/console/lexicon.ts` match the numstat.
- **The fourth trailer is lawful.** `evals/check_landing.py:190` reads `SINGULAR_TRAILERS = frozenset({BASIS_TRAILER})`, so only `Landing-Basis` must be single.
- **The names cited in the body exist:** `eh_progress_once` (0127:1862), `read_ledger` (ledger.py:204), `ratify_artifact`/`revoke_artifact`/`claim_handoff` (handoff.py:249/287/726).

**8. Bypass question: nothing is weakened, skipped or bypassed.**
- No ratified sentence became `null`: `value_changed []`, `removed []`.
- No count was made to agree with prose. `packages/` is byte-identical, so the test module and its functions are untouched, and every moved figure equals the derivation from the migrations.
- No block boundary moved: indents stay inside {2, 4}, and `block_changed []` over all 114 existing entries.
- No test was edited; `DELIBERATELY_RAW`, `RULED_RAW` and `DRAWN` are unchanged.
- The A35-RAT row is hash-identical.
- No web test pins the lexicon's size (369 passed).
- The one moving tooth, the A35 list, still bites: see the scratch intermediate in 1(a).

**9. Resource closure.**
- `docker ps -a --filter name=spine-intake-test-pg-4669` printed nothing, both before and after (exit 0).
- By volume id: `docker volume ls -q` gave 6 ids before and 6 after. Sorted, `cmp` → exit 0 (identical sets), and none is owned by a `-4669` container.

**My own slips, disclosed.**
- One `git grep '/ratify' … | cut` hid its exit status and printed `exit=0` over no output. I re-ran it without the pipe: exit 1.
- In the intermediate run, `${pipestatus[1]}` printed empty, so that run's verdict is its printed FAIL lines, as said in 1(a).
- No search printed a line from a walled path.

## BLOCKING

**None.**

## Advisory

- **A1. Scope beyond the letter of PR-118, all correct.** The EVENT LITERALS banner inside the map body (lexicon.ts:139–142) is outside "the header's counts … nothing else". So are `(~~114~~ **117** keys)` (:37), "Ninety-one of the 117" (:42) and "eighty-three" (:76), which are header figures beyond the brief's explicit list.
  - Each equals the derivation, and §3.15 forces each: without them the file would state 88 and 91, or 89 and 92, as current at once.
  - The maker disclosed them. The integration record should name them as part of the extension.
- **A2. One figure the three words change was not moved: lexicon.ts:86–90, "The eighty-one that remain have no surface yet … The newest of them is C5-7's `quarantine.readmitted` (0102)".**
  - It was pre-existing (introduced in `fb175306`, left by `05002713` and by this unit).
  - It reads as current, and "newest" has been false since 0114.
  - The same block's "true shape" sentence (:66–68) was moved by both recounts.
  - A later strike-and-date by the header's own rule would cure it.
- **A3. "eighty-three event words reach it" (:76–77) counts `null` event keys, not words that reach the ledger headline.**
  - The framing was already there: the old figure already included words that `card_scope` admits card-free, such as `degrade.*`, `appeal.*` and `page.*` (0127:1841–1846).
  - It now sits beside new notes saying the card Ledger never meets the two artifact words (:199, :204). The maker disclosed this.
- **A4. Note 3 (:266–267) and the commit body say a sentence that read like an acknowledgment "would claim an act no human did". That overstates one case.**
  - For the `human_confirmed` operation, 0127:934–948 stages a `redirect.handoff_progress` proof whose `_actor` is the confirming human (`who:=fact.payload->'_actor'`, :948).
  - "Never human acknowledgment" (0127:1829) is right. In that case, though, such a sentence would record a second time an act a human did do, and that act is already recorded as `redirect.handoff_confirmed`.
  - The `null` the note justifies is unaffected.
- **A5. Note 1's "(`card_id` NULL, 0127's own `card_scope` arm)" (:198–199) is true but cites the weaker clause.**
  - The arm at 0127:1849–1850 *admits* NULL.
  - What *forces* NULL is `eh_artifact_shape` (0127:1613) through `eh_artifact_event_shape` (0127:1852–1853), together with the producers (0127:653–654, 676–677).
- **A6. The bucket is right today and will move, unguarded.**
  - Once the C-P performer (PR-119) creates episodes in production, `redirect.handoff_progress` seals card-scoped (item 1(d)) and `read_ledger` renders it raw.
  - Row A35's figures then become stale: 31 becomes 30, TWO becomes THREE, 81 becomes 80, and "no organ code creates an episode yet" becomes false.
  - The test derives only the four A20 anchors and the A35 list, so these bucket figures will go stale with nothing turning red. The performer's unit, or the hand integrating it, should move them.
  - The canon lag in ARCHITECTURE.md §5.7 and §5.9 remains as PR-118 docketed it.
- **A7. The A35 heading's list of additions does not add up to NINETY-ONE.** "down from ninety-eight, plus 0114's new word, 0123's supersession word and 0127's three" was already incomplete before this unit: it omits at least 0120's three and 0122's two, as the maker disclosed. This unit added to that incomplete list. I did not settle the exact shortfall.
- **A8. For future briefs: the maker brief's three-FAIL expectation cannot happen by construction** (item 1(a)). A register-equality guard keyed on the map cannot see a word the map lacks, so its red appears only at the intermediate state.

## Could not verify

- The 50/28/2 split of the 80 older event literals is carried forward. Neither the maker nor I re-derived it.
- The claim that `redirect.handoff_progress` folds into `spine.events` and renders on the card Ledger is **settled by reading only** (fold.py:376–464; 0127:708, 742–743, 1760–1772, 1836). I did not drive it against a database, and I did not run the governed module, as the brief ordered.
- That no organ code creates an episode was established by a text search of `packages/`, `db/migrations` and the wider tree. An episode created through a spelling other than `INSERT INTO spine.emergency_handoffs` would not show in that search. I found no trigger in 0127 that inserts episodes (the non-SELECT mentions in 0127 are UPDATEs at :747, :1453, :1467).
- Whether 0127 is applied to any live database is not established; its line 1 says "NOT APPLIED".
- The full oracle and CI were not run, by the walls.

SAFE
