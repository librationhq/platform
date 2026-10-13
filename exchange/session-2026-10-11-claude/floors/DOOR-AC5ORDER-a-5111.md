*Saved verbatim by the orchestrating hand from door 5111's SubagentHandback message (DOOR-AC5ORDER-a: the ordinary door over AC5-ORDER-1 at f49fc4b61); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 12:21 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5111 · the ordinary door over AC5-ORDER-1 (ruling 264), built by maker 5104

I'm Claude Opus 5.5. I built none of this unit, and this report is all I did. I edited, committed, pushed and fetched nothing, ran no `gh`, spawned no agent and wrote nothing in H or in W. My scratch is `<scratchpad>/5111/` only. Times come from `date` (IST).

**State.**
- **W at start (07:43:24):** HEAD `f49fc4b61258fcd78c3206c4db2308d93cc00f56`, porcelain 0, six commits over `e397136c5`. That is `origin/main`; the local `main` ref is stale at `a2eed0dfb`, so the base was taken as `origin/main`.
- **W at close (08:18:01):** HEAD `f49fc4b61…`, porcelain 0. Containers whose names contain 5111: 0. H HEAD `ee828ab2a`, not moved by me.
- **Load:** `uptime` gave 13.20 / 14.79 / 12.85 at start and between 6.6 and 20.6 during the runs. No module false-redded on timing.
- **Exports:**
  - `git archive f49fc4b61 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` into `5111/tip`, and the same at `e397136c5` into `5111/main`.
  - An indexed copy, `5111/idx` (`git init` + `add -A`), with 1763 files. That equals the tip's tracked set outside the walls; there are 43 walled entries, named and never opened.
- **Interpreter:** Python 3.14.3. That is not CI's 3.12 (§3.13).
- **Disclosures:**
  - One of my shell calls chained `cd <my scratch export> && for …` (a read-only grep). The brief forbids a `cd` in a chain. It touched nothing outside scratch, but it was a slip.
  - Test subprocesses wrote 69 `__pycache__` files into `5111/tip`, all in scratch.

## Mandate 1 — what "landed for low-confidence language" means at landing time (re-derived)

**Where the LEP tier comes from:**
- `packages/spine/intake/damper.py:411-424` `priority_of`: tripwire, then `_looks_lep_or_low_confidence` (`:394-408`), then `normal`. It uses no model.
- Its results are passed to intake at `damper.py:866` and `:977`.
- `intake.py:36-50` makes the tier REQUIRED. `:131-132` only ever raises it, to tripwire.
- `:145-176` inserts the card, the report (with `intake_priority`) and `report.received` in ONE transaction. Every card is born carrying its tier before any pass begins.

**Nothing ever changes the tier:**
- The only non-test `UPDATE spine.reports` is `store/envelope.py:64`, which sets `content_text = ''` (the shred).
- No non-test `SET card_id` exists, and `understand/contracts.py:281` says "Merge is operator-ratified in v1 (§5.1), so nothing here merges."

**The pipeline does not judge language:**
- Its steps are `ROUNDS` u1–u8 (`pipeline.py:169-170`); `contracts.py:64` and the claim classes at `:189-380` are relevance, classification, resolution, urgency, duplicates, missing info, packet and impact.
- `_land_the_card` (`pipeline.py:1492-1527`) carries only `cause: card_deadline`, `card_landing_seconds` and `_actor` (`:1503-1506`).

**So the maker's fact is exact:** an `understand.card_landed` event on a card that carries a `lep_low_confidence` report is the only model-free reading of "a card landed for low-confidence language" that the record holds.

**The two edge cases the brief asked about:**
- *An LEP report that arrives after the landing* cannot happen today: one report makes one card, and nothing merges.
- *One LEP report among ordinary ones* is also merge-only. If merge ever lands, the card-keyed arm floors that card. This matches the floor's existing rule, `order.py:61` ("A CARD, NOT A REPORT … A merged card carrying one LEP report keeps the floor"), and `tier_rank`'s `min`. See A4.

## Mandate 2 — the views and the L6 allowance

**0129 against 0113.** `diff -w` over CREATE … INSERT shows exactly three changes: the arm's opening parenthesis, the one OR arm (0129:95-103), and the one comment sentence (0129:124-126).
- The columns are the same.
- `ALTER VIEW … OWNER TO spine_console_owner` is restated (0129:114).
- There is no GRANT. 0018:131's grant persists under CREATE OR REPLACE.
- Both subqueries are tenant-keyed. They are served by `event_staging (tenant_id, literal, card_id)` (0013:69) and `reports_by_card`.

**0018 and 0022 are not separate views.** 0018 created `spine.card_triage_signals`; 0022 and 0113 re-stated it; 0129 re-states 0113's text. Its readers consume it and are not re-stated:
- `console.queue` uses `spine.triage_rank(g.tier_rank, g.degraded, g.refused)` and `(g.degraded OR g.refused) AS floored` (0018:154,167; last re-stated 0038:102,111).
- `order.py`'s `_ORDER_SQL` (`:83`).
- My drives below show both readers agree.

**The L6 allowance.**
- `test_migrations.py:177-188`: the comment block sits directly above `"0129": ["CREATE OR REPLACE VIEW"]`, where `_authorization_comments` reads it.
- L6 (`:1580-1613`) compares found against allowed for equality.
- Removed allowance (08:01:27): `Ran 10 tests in 0.498s` / `FAILED (failures=1)`, `AssertionError: Lists differ: ['CREATE OR REPLACE VIEW'] != []`.
- Allowance kept, a `GRANT` planted in 0129 (08:01:41): `AssertionError: Lists differ: ['CREATE OR REPLACE VIEW', 'GRANT'] != ['CREATE OR REPLACE VIEW']`.
- Every other shape is still refused.

## Mandate 3 — does the witness bite, and the ranks driven by me

**The witness:**
- On main's schema (the module copied into `5111/main`, 07:49:00): F1 fails with `AssertionError: 1 not less than 0 : triage_order: the low-confidence-language card that LANDED on its deadline sorts behind an ordinary card received earlier — the inversion ruling 264 cures (AC-5, mechanism 2)`; `Ran 2 tests in 36.067s` / `FAILED (failures=1)`.
- At the tip (07:49:45): `Ran 2 tests in 29.809s` / `OK`.
- Sabotage S1, the LEP guard removed from the arm (07:50:44): F2 fails at `self.assertFalse(lifted)` with `AssertionError: True is not false`; `Ran 2 tests in 37.903s` / `FAILED (failures=1)`.

**The ranks.** My driver is `5111/drive_ranks.py`. It runs the real `submit_report` and the real `run_pipeline` against database `spine-intake-test-pg-5111`, and the container was removed. Tip (07:53:27) on the left, main (07:54:12) on the right:

| scenario | tip rank / floored | main |
|---|---|---|
| (a) ordinary received 1st; LEP received 2nd, landed, pass still out | LEP 2/True, ordinary 3/False → **LEP first** in both readers | LEP 3, ordinary first |
| (b) ordinary 1st; ordinary 2nd landed | both 3/False, by arrival | same |
| (c) ordinary 1st; tripwire 2nd landed | tripwire **1**, first | same |
| (d) LEP that landed then concluded **healthy** (`pipeline_completed`, degraded `[]`, route `continue`) | **2/True**, ahead of an earlier ordinary card | 3 |
| (d′) LEP whose healthy pass beat the clock (never landed) | 3/False | 3 |
| (e) arrival order: ordinary outage victim, LEP victim 1, LEP landed 1 (concluded), LEP landed 2 (held), LEP victim 2 | order: victim 1, landed 1, landed 2, victim 2, then the ordinary victim. **Between LEP cards the order is by arrival.** | landed 2 at 3, last |

**The sticky floor, judged. I confirm the hand's reading: it is not a fork.**
1. It is the ruling's own words: a card that landed has landed.
2. It is the cost item 49's option (a) told him to read before choosing. 0114:21-24 reads: "a landed-but-healthy card sorts by tier/arrival like any card an operator can already see; flooring it would put every slow-thinking pass above real outage victims." A landed-but-healthy card is exactly scenario (d). Ruling 264 accepted that cost for LEP landings only, and (b) shows ordinary landings unchanged.
3. Every arm of this view is read from the record and stays (`order.py:28`: "staging carries every event forever").
4. His D-137 ruling 1 (`fix_plan.md:20322-20327`; `walk.py:72-76`) says "landing is sticky; operators are never yanked." Lifting the floor at the conclusion would re-sort an operator's queue under them.

**What the operator sees:** `web/src/console/Storm.tsx:134,138` renders a floored row with the class `esc high` and the words "floored — §5.1a lifted this card". That is true and names no outage, so it does not mislead in a dangerous direction.

**Starvation:** an ordinary outage victim was already rank 3, behind every LEP outage victim, on main ((e) on main). The only new shape is landed LEP cards also sitting above it, which is 0114's named cost as ruling 264 accepted it. I found no shape the ruling did not accept. The limits of this judgment are A2 and A3.

## Mandate 4 — `test_triage`, which the maker did not run

- At the tip (07:54:49): `Ran 19 tests in 18.886s` / `OK`.
- The tripwire's regex (`test_triage.py:397`) reads only `cause'::text) @> '"…"'`, so it cannot see the arm.
- I measured what that blindness costs with **sabotage S3**: I widened the arm's literal to `IN ('understand.card_landed', 'understand.pipeline_completed')`. That floors every LEP card whose healthy pass beat the clock — the unconditional LEP hoist that `order.py:43` refuses by name. All three modules stayed green:
  - `test_triage`: `Ran 19 tests in 25.524s` / `OK` (07:56:31)
  - `test_lep_landing_floor`: `Ran 2 tests in 27.645s` / `OK` (07:57:05)
  - `test_console`: `Ran 54 tests in 25.711s` / `OK` (07:57:44)
- (An earlier, broader S2, `LIKE 'understand.%'`, was caught: two `test_triage` failures.)
- **The blindness is acceptable for this landing** because the code as built is right; (d′) above drives it. **The witness should learn this failure mode in a later round.** See A1.

## Mandate 5 — the reduced campaign, re-derived

**The records are bound to their row files:**
- `records-main/…211527.json` hashes to `01484224cb7c2d26…`; `records-cured/…212544.json` to `fd1d16502a9ec413…`.
- Their `.submissions.jsonl` files hash to `af2a585d…` and `4ce878b0…`, equal to each record's own `artifacts` entries.
- Each record's `migration_files_sha256` (`d71486b0466f1f2b`, 128 migrations; `ca5a3d61a137ffaa`, 129) equals my recomputation, by the engine's own formula, over `5111/main` and `5111/tip`.
- The engine `ac5_campaign.py` at `ffa1b9009` hashes to `160d70d0122b477d`, equal to both records' `artifact_hashes`.
- Seed 5104 in both. The database box was pinned (cpus 2.0, memory 8 GiB).

**Counts.** These come from the maker's `tally.py` and from my independent `5111/retally.py`, which agree:
- **Main:** reasons `['mode_a: 48 over 5.0 s', 'mode_a: 6 priority card(s) behind an earlier ordinary one']`. LEP landed 6, inverted 6, inverted outside LEP landings 0.
- **Cured:** reasons `['mode_a: 48 over 5.0 s']`. LEP landed 6, inverted 0. Inverted across modes A and B: 0.
- **Same (priority, landed) counts in both** (mode A): LEP True 6, LEP False 1, normal True 50, normal False 9, tripwire True 4. Mode B: normal False 2, normal True 1, tripwire False 2.
- **The "48 over" is mechanism 1, not this unit:** all 48 over-floor cards are `extreme_latency`. In both records: 12 episodes, first cards over 0, later cards over 48 of 48.

**The incomplete first attempt** (`attempt1-incomplete/…211323.json`): verdict `INCOMPLETE`, reason `FileNotFoundError … test_ac5_model_down.py`, 0 rows. It is set aside, as the maker said.

**Host load** while the two runs took their samples: main 46.6 at start and 15.3 at end; cured 13.5 at start and 35.3 at end, with 5–7 other containers running.

## Mandate 6 — the record

- `exchange/CHECKER_CHANGES.md` is `+17 −0`, a pure append after the last line (hunk `@@ -723,3 +723,20 @@`).
- The entry is headed "Provisional · 2026-10-13". It has no number. The last numbered entry is `## 31`, so 32 is the hand's to fill.
- The ruling quote matches `RULINGS_2026-10-13.md:19` verbatim. "32 of 32" matches `M-AC5-5025-report.md:72`.
- 0129's header has the dated "0114 ANSWERED, 2026-10-13" paragraph. Its quotations of 0114:21-24, 0114:7-8 and `order.py:28` are exact once lines are joined.
- The dated note gives the full revert order: `f49fc4b61`, `5dcc1577b`, `616c01aec`, `a30fe8773`, `167851103`, `839806dd0`.
- I verified the entry's claim that reverting the migration alone leaves the map refusing. With 0129 deleted in a scratch copy, `archmap --check` exits 1 with `differs … committed: **129 migrations** generated: **128 migrations**`.
- **Contiguity.** The header cites two checks:
  - `test_migrations_exist_and_gapless` (`test_migrations.py:1493-1497`);
  - `test_invalid_filenames_and_transaction_envelopes_refuse_before_connection` with `'0003_gap.sql'` (`test_migration_release.py:448-454`).
  - Both are real. I found no third; see A7.

## Mandate 7 — modules, one per shell call, `SPINE_TEST_WORKER=5111`, at the tip

| run | time | verbatim |
|---|---|---|
| test_lep_landing_floor | 07:49:45 | `Ran 2 tests in 29.809s` / `OK` |
| test_triage | 07:54:49 | `Ran 19 tests in 18.886s` / `OK` |
| test_migrations | 08:01:14 | `Ran 10 tests in 0.460s` / `OK` |
| test_migration_release | 08:01:54 | `Ran 18 tests in 42.579s` / `OK` |
| test_schema_immutability | 08:02:44 | `Ran 5 tests in 20.688s` / `OK` |
| test_pipeline (module form) | 08:04:44 | `Ran 82 tests in 70.980s` / `OK` |
| test_damper | 08:06:11 | `Ran 57 tests in 22.802s` / `OK` |
| test_living_loop | 08:06:42 | `Ran 20 tests in 35.560s` / `OK` |
| journeys 1, 2, 3, 4, 5 | 08:07–08:09 | `Ran 1 test in 21.369s` · `20.724s` · `28.806s` · `27.203s` · `20.361s`, each `OK` |
| test_console | 08:10:18 | `Ran 54 tests in 17.823s` / `OK` |
| test_suite_integrity | 08:10:45 | `Ran 6 tests in 38.482s` / `OK` |
| test_fictional_register (indexed copy) | 08:11:32 | `Ran 13 tests in 12.090s` / `OK` |
| test_stranger (indexed copy) | 08:11:52 | `Ran 34 tests in 4.755s` / `OK` |
| test_tenancy_guard | 08:12:05 | `Ran 11 tests in 18.451s` / `OK` |
| apply harness (`python3 -I -B`, `CONTAINER='spine-scratch-pg-5111'`) | 08:12:58 | exit 0; 129 `• applied` lines, including `• applied 0129_… · sha reconciled 6da5f15be947…` and `• 0113: card_deadline floors gated (true) and honors the guard ungated (false)…`; `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL` |
| `tools/archmap.py --check` | 08:14:16 | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 |
| person-data guard (`check_landing.check_person_data` with `pii.py` and the register's exemption, read-only git on W, `e397136c5..f49fc4b61`) | 08:14:54 | `• person-data: ✓ clean over 378 added line(s) in 5 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)`, exit 0. Numstat 4+131+17+214+12 = 378. W's `check_landing.py`, `pii.py` and the register are byte-equal to my export. |
| SEALED / NEVER_OPEN against the 5 changed paths (`tools/session.py`) | — | `SEALED 12 … []`, `NEVER_OPEN 4 … []` |

The table holds 21 runs, all green: the 15 module rows (journeys listed one per run), the apply harness, archmap, the person-data guard, and the SEALED / NEVER_OPEN check that the brief did not name. Beside them sit the 4 red-first and refusal runs from mandates 2 and 3 (witness on main, S1, L6 with the allowance removed, L6 with a planted GRANT), each red as intended, and the 3 S3 runs from mandate 4, each green as reported there.

## BLOCKING

**None.**

## Advisory

- **A1. Nothing pins the arm's literal.** Sabotage S3 (`s3.literal IN ('understand.card_landed','understand.pipeline_completed')`) floors every LEP card whose healthy pass beat the clock — the hoist `order.py:43` refuses. It stayed green under `test_triage` (19), `test_lep_landing_floor` (2) and `test_console` (54).
  - The maker's failure list has F1 (LEP landing not floored) and F2 (ordinary landing floored). It lacks F3: "an LEP card that did not land is floored".
  - The allowance comment cites `test_lep_landing_floor` as the re-witness. 0022's precedent also leaned on the trigger-set tripwire, which is blind here. 0113's precedent was a live `apply_harness` probe.
  - Cure for a later round: an F3 test in the witness module (an LEP card whose healthy pass concludes before the card clock, rank 3, `floored` false), and/or teach the tripwire the set of literals the view's `degraded` reads. That is a checker change with its own register entry. The 64(b) door owns the bypass framing.
- **A2. Two docstrings now have an exception they don't state (§3.7).**
  - `order.py:35-49` ("THE FLOOR IS CONDITIONED ON DEGRADATION … a non-degraded LEP card is NOT hoisted") and `test_triage.py:150`'s docstring ("Sorting by tier unconditionally … inventing extra safety is still inventing") say nothing of 0129.
  - The view's comment and 0129's header do carry the exception, and `order.py` says the rule "now lives in one place".
  - Suggest an append-only dated note in `order.py` pointing at 0129.
- **A3. In production the sticky floor may cover most LEP cards.** 0114:7-8 says a lawful judgment takes 3–25 s against a 4.5 s card promise, so in the real latency regime many LEP passes will land. Each then holds rank 2 for as long as it sits in the queue, which approaches unconditional LEP hoisting.
  - This is inside the cost ruling 264 accepted (mandate 3). It is worth one line of after-the-fact disclosure in his weekly batch, with 0129:56-62's upgrade path.
  - The single word "floored" now has two causes the operator cannot tell apart (an outage, or a landing). Whether the console should say which is his wording act; nothing here waits on it.
- **A4. Merge would widen the arm, and that is fine today.** If the merge slice ever re-points an LEP report onto a card whose ordinary pass landed, the card-keyed arm floors that card. That is consistent with `order.py:61`, over-floors in the fail-safe direction (0113:19-21), and is unreachable now (`contracts.py:281`; no non-test `SET card_id`). Name it to the merge slice.
- **A5. "The campaign re-measures" is not yet discharged.**
  - Only the reduced, one-run campaign exists, and its two records sit in scratch, not under `evidence/`.
  - AC-5's ordering clause is not established green until the full graded campaign runs under the pinned-box law.
  - Both reduced runs sampled host load between 13 and 47, with the API and worker unpinned.
- **A6. Counts to fix before they reach a record.**
  - The brief's "19 runs green" appears nowhere in the maker's report. The maker's table has 21 rows: 20 green, 1 red (the 03:13 `test_pipeline`). Define the count or drop it (§3.3, §3.18).
  - `test_pipeline.py` defines `DegradedLandingTest` (`:2106`) after its `if __name__` guard (`:2102`). Run by file path it reports `Ran 65 tests`; run as a module, `82`. Any hand running it by path under-runs it.
- **A7. The third contiguity check is unidentified.** The brief says three checks enforce contiguity. The maker and I each found the same two, and the header claims only those two, so the header is accurate. The third is the brief's claim to source or withdraw.

## Could not verify

- Whether any module other than `test_triage`, `test_lep_landing_floor` and `test_console` refuses sabotage S3. I did not run the rest under it.
- The full AC-5 campaign with 0129 in place: not run, by me or by the maker.
- Whether the timing differences between the reduced runs are driven by load. Not established.
- CI's interpreter (3.12). Every run here was 3.14.3.
- The cost of the extra arm on an aged tenant: not measured. The index `event_staging (tenant_id, literal, card_id)` at 0013:69 serves its lookup.
- Ruling 123's 14-file intersection: not re-run by me. I ran only SEALED / NEVER_OPEN.
- The 64(b) "weaken, skip or bypass" enumeration belongs to that door.

SAFE
