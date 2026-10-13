*Saved verbatim by the orchestrating hand from door 5112's SubagentHandback message (DOOR-AC5ORDER-b, the ruling-64(b) bypass door over AC5-ORDER-1 at `f49fc4b61`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:56 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5112 · the ruling-64(b) bypass door over AC5-ORDER-1 (ruling 264), built by maker 5104

I'm Claude Opus 5.5. I built none of this unit. I edited, committed, pushed and fetched nothing, ran no `gh`, spawned no agent, and wrote nothing in H or in W. Everything I wrote is under `<scratchpad>/5112/`. Times come from `date` (IST).

**State.**
- **W:** at start and at close, HEAD is `f49fc4b61258fcd78c3206c4db2308d93cc00f56` with porcelain 0. There are six commits on `e397136c5`, no merges. The numstat is `4/2 ARCHITECTURE_MAP.md · 131/0 0129 · 17/0 CHECKER_CHANGES.md · 214/0 test_lep_landing_floor.py · 12/0 test_migrations.py`.
- **Main:** `659efeedd` exists locally. It already carries `db/migrations/0129_the_hardener_names_its_catalogs.sql` and `"0129": ["CREATE OR REPLACE FUNCTION"]` (`git show 659efeedd:packages/spine/tests/test_migrations.py`, line 1334). So this unit must re-key.
- **H:** the session's opening snapshot showed `ee828ab2a`; at close H reads `ef1f1508c`. That move is not mine.
- **Exports:**
  - `git archive` of the tip and of `e397136c5` (walls excluded) into `5112/tip` and `5112/base`.
  - An indexed copy, `5112/idx`, with 1763 files. That is 1806 tracked minus the 43 walled entries, which were named and never opened.
- **Load:** `uptime` read 6.08 at 12:28, 10.74 at 12:34, 14.24 at 12:39, 11.61 at 12:45 and 9.78 at 12:50. No run went red on timing.
- **Interpreter:** Python 3.14.3, not CI's 3.12.
- **Containers:** the tests used `SPINE_TEST_WORKER=5112`. The harness used `spine-scratch-pg-5112`. At close, `docker ps -a` shows 0 containers whose names contain 5112.
- **Disclosures:**
  - I ran Python as `-B -P -E`, not `-I`. `-I` drops user site-packages, and psycopg failed to import under it (`ModuleNotFoundError: No module named 'psycopg'`). `-P` still keeps the script directory off `sys.path`.
  - One read-only grep (the view-options check under item 4) was piped through `sed`, so its exit status was sed's. I read that result from the printed lines (none), not from the status.

## The enumeration: every check over this surface, before (`e397136c5`) and after (`f49fc4b61`)

| # | check | before → after | weakened, skipped or bypassed? |
|---|---|---|---|
| 1 | L6 `test_no_silent_weakening_after_migration_zero` | `ALLOWED_WEAKENINGS`: 63 keys → 64. Added `['0129']`, removed none, changed none (AST). Every other top-level node of the file is AST-identical. The comparison is still `assertEqual(found, allowed)` per version (`test_migrations.py:1602-1613`). | **No.** Driven below. |
| 2 | `test_every_CITED_probe_name_is_a_LIVE_probe_name` | Unchanged. 0129's block cites no `named=`. | No |
| 3 | `test_a_vocabulary_WIDENING_DECLARES_THE_WORDS_IT_ADDED` / `KNOWN_WIDENINGS` | Unchanged. 0129 states no CHECK and no generated vocabulary. | No |
| 4 | `test_migrations_exist_and_gapless`, `test_each_migration_records_itself` | Unchanged. 129 contiguous; `'0129'` self-record present. | No (re-key: see A2) |
| 5 | The other L-tests: counting tripwire, RLS law, tuple checks, fictional seeds | Unchanged. 0129 creates no table. | No |
| 6 | `test_triage`'s trigger-set tripwire (`:397`, `cause'::text) @> '"…"'`) | Bytes unchanged; the pinned cause set is unchanged. It is **blind to the new arm** (S3 below). | Not weakened. Its reach did not shrink: it never read literals, and the existing `s.literal = 'understand.pipeline_degraded'` keys were already outside it. See A1. |
| 7 | `test_triage`'s behavioural floor witnesses, e.g. `test_a_NON_degraded_queue_is_NOT_reordered` | Unchanged, 19 OK | No |
| 8 | `apply_harness` 0113 probe and the two-tenant anti-witness | Unchanged. Both still measure what they measured (item 3). | No |
| 9 | `test_console`, `test_suite_integrity`, `test_schema_immutability`, `test_migration_release`, `test_fictional_register`, `test_stranger` | Unchanged, green | No |
| 10 | NEW: `test_lep_landing_floor` | 2 tests and 14 assertion calls. F1: a landed LEP card floors, in both readers. F2: a landed ordinary card does not. No `skip`, `expectedFailure` or `patch` on any added line (grep printed nothing). | Adds coverage. F3 is missing (A1). |

## Item 1: the L6 allowance

- **The comment block is attached.** `_authorization_comments()` at the tip returns the 0129 block: 11 lines, from "# 0129 re-states the same view…" to "…if another 0129 lands first." It reads 64 keys, and 0113's 13-line block is intact.
- **The `_WEAKENING` regex is unchanged.** The AST of every top-level node outside the dict is identical between base and tip, and the dict is the only difference.
- **A planted GRANT is refused (12:44:41).** In 0129, after `ALTER VIEW … OWNER`, I added `GRANT SELECT ON spine.card_triage_signals TO PUBLIC;`. `test_migrations` gives `AssertionError: Lists differ: ['CREATE OR REPLACE VIEW', 'GRANT'] != ['CREATE OR REPLACE VIEW']`, `Ran 10 tests in 0.490s` / `FAILED (failures=1)`. This reproduces 5111.
- **The allowance is keyed by version (12:44:57).** I planted `CREATE OR REPLACE VIEW spine.door_5112_probe …` in 0128, with 0129's allowance still present. Result: `0128_the_reporter_is_asked.sql: L6 — weakening shape(s) not enumerated in ALLOWED_WEAKENINGS: ['CREATE OR REPLACE VIEW'] vs []`, `FAILED (failures=1)`. The lookup is `ALLOWED_WEAKENINGS.get(version, [])` with `version = p.name.split("_")[0]` (`:1588`, `:1605`). The "0129" key admits nothing in any other migration.

## Item 2: S3 and the tripwire's blindness

**S3 reproduced.** I changed 0129's `AND s3.literal = 'understand.card_landed')` to `AND s3.literal IN ('understand.card_landed', 'understand.pipeline_completed'))` in scratch copy `sab-s3`. All three modules stayed green:
- `test_triage`: `Ran 19 tests in 19.004s` / `OK` (12:45:51)
- `test_lep_landing_floor`: `Ran 2 tests in 19.172s` / `OK` (12:46:19)
- `test_console`: `Ran 54 tests in 21.966s` / `OK` (12:46:44)

**Do F3 and a taught tripwire close it?** I drove both as a scratch probe, `5112/f3/test_f3_5112.py`. It is never for the repository and is my addition, there to answer this question by measurement. It holds two tests:
- (a) **F3:** an LEP card admitted by the real `submit_report`, with `understand.pipeline_completed` staged and no landing, sorts behind an earlier ordinary card in `triage_order`, with `floored` false in both readers.
- (b) **A literal-set tripwire:** `set(re.findall(r"'(understand\.[a-z_]+)'", pg_get_viewdef(...)))` must equal `{'understand.pipeline_degraded', 'understand.card_landed'}`.

The runs:
- At the tip (12:47:13): `Ran 2 tests in 18.915s` / `OK`.
- Under S3 (12:47:39): `FAILED (failures=2)`. F3 gave `AssertionError: 1 not less than 0 : a never-landed LEP card was hoisted`; the tripwire gave `Items in the first set but not the second`.

So each closes S3 by itself. Neither is complete alone:
- The literal regex cannot read a `LIKE` pattern.
- F3 sees only the literal it stages.

The behavioural F3 is the necessary one. The tripwire line is a cheap second witness, but it is a checker change and needs its own register entry.

**My framing, which binds: this blindness is NOT a bypass that blocks this landing. It is a checker gap for the next round.**
1. No check lost reach. The tripwire's domain, the cause set, is unchanged and still pinned. It was already blind to every literal key in the view.
2. Once this lands, any edit to the arm has to come as a new `CREATE OR REPLACE VIEW` migration. L6 refuses that without a version-keyed, reviewed allowance; the 0128 plant above was refused. An in-place edit of a shipped 0129 breaks the immutable-history law, and the release runner reconciles `file_sha256` on any applied database. So no silent path to S3 exists after the landing.
3. The bytes as built do not over-widen. My X3 below (LEP card, pipeline completed, never landed) gives `degraded False`, rank 3, console `floored False`. 5111's (d′) drove the same through the real pipeline.
4. The witnesses measure exactly what they claim. The allowance comment claims F1 and F2. F1 is red on main (5111, maker). F2 is red under S1 (5111, maker). Nothing in the bytes contradicts ruling 264's words, and no claim says F3 is witnessed.

What S3 does show is that this arm is the floor view's first arm whose over-widening direction has no behavioural witness. That is A1.

## Item 3: the apply harness

- **Run (12:39:27 → 12:40:35):** `python3 -B -P -E -c "…h.CONTAINER = 'spine-scratch-pg-5112'…"` exits 0. It prints 129 `• applied` lines, including `• applied 0129_a_card_landed_for_low_confidence_language_keeps_its_floor.sql · sha reconciled 6da5f15be947…`, then `• 0113: card_deadline floors gated (true) and honors the guard ungated (false) — the widened §5.1a(iv) law holds live` and `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.
- **The 0113 probe still measures what it measured.** Its two cards (`apply_harness.py:2293-2328`) carry `intake_priority 'normal'` and only `understand.pipeline_degraded`. Neither has a `card_landed` event or an LEP report, so 0129's arm is false for both:
  - CD1 is true only by 0113's gated arm.
  - CD2 is false by both arms.
  - The probe reads the installed (0129) view.
- **No probe is needed for the new arm, on precedent.**
  - L6's bar (`test_migrations.py:129-130`) asks for a harness re-witness. But 11 of the 17 earlier view-replacing allowances cite only test witnesses, with no harness citation: 0018, 0021–0024, 0029, 0030, 0033, 0039 and 0052 (my tabulation over `_authorization_comments`). 0022 and 0113 are the precedents the brief names. 0129 follows 0022's shape.
  - The harness's two-tenant anti-witness already covers every relation generically, including this view.
  - If the hand wants 0113's assert-shaped precedent, see A3.

## Item 4: the view's own bypasses, driven on a worker-5112 database (12:43:48; `5112/drive_5112.py`; fictional tenant `door-5112-b`)

| card | tier_rank, degraded, refused, triage_rank |
|---|---|
| X1: A, LEP + `card_landed` | (2, True, False, 2) |
| X2: A, normal + `card_landed` | (3, False, False, 3) |
| X3: A, LEP + `pipeline_completed`, never landed (F3's state) | (2, False, False, 3) |
| X6: A, LEP + `card_landed` with cause `door_5112_other_cause` | (2, True, False, 2) |
| X7: A, merged shape (normal + LEP reports) + `card_landed` | (2, True, False, 2) |
| X4: A's LEP card; a B-tenanted `card_landed` row naming A's card_id ("B row inserted"; `event_staging.card_id` has no FK, 0002:159) | (2, False, False, 3) |
| X5: A's landed normal card; a B-tenanted LEP report on A's card_id | the insert was REFUSED: `ForeignKeyViolation … "reports_tenant_id_card_id_fkey"`; A's card (3, False, False, 3) |
| XB: B's landed LEP card, read from B / from A's context | (2, True, False, 2) / `None` (RLS) |

**The other landing cause.** `_land_the_card` (`pipeline.py:1492-1527`) is the only non-test producer of `understand.card_landed`, and its cause is the constant `card_deadline` (`:1503`). The arm keys on the literal, not the cause (X6). See A4.

**Cross-tenant.**
- **Through the view:** RLS binds the NOSUPERUSER, NOBYPASSRLS owner (0018:46-50), and XB is invisible from A.
- **The tenant keys alone, with no RLS:** I ran the installed view text raw as a superuser (`rolsuper, rolbypassrls = (True, True)`). X4 gives `False` and X5 `False`. With the arm's two tenant keys removed (`re.subn` replaced 2), X4 becomes `True`. So the s3 key is load-bearing and present.
- **The operator's queue:** `console.queue` as `spine_console_reader` in A has B's card present `False`; X1 floored `True`, X2 `False`, X3 `False`.
- **No cross-tenant leak is reachable.**

**Indexes and cost.** Tenant A had 30,076 staging rows over about 3,000 cards.
- The single-card read is index-only on `event_staging_card_literal` for s3 and uses `reports_by_card` for r3. `Execution Time: 0.135 ms`.
- The whole-tenant ranking took `Execution Time: 209.949 ms`. s3 is index-only; r3 uses `reports_admission_window`. The seq scans are `cards c` and `reports r2`, both parts that predate this arm.
- I did not baseline against main, so the arm's marginal cost is not established. No read in the arm is unindexed.

**`tier_rank`'s `min` with a merged card** (X7): the card-keyed arm floors it at rank 2. This is unreachable today: `contracts.py:281` reads "Merge is operator-ratified in v1 (§5.1), so nothing here merges.", and there is no non-test `SET card_id` (grep printed nothing). 5111's A4 stands.

**View options.** No migration sets options on this view, so the replace drops none. The grep for `WITH`, `SET (`, `security_barrier` and `security_invoker` against `card_triage_signals` printed no lines. Owner `ALTER VIEW` lines: 0018:130, 0022:67, 0113:64, 0129:114.

## Item 5: the AST multisets, the register, append-only, the revert order

- **`test_migrations.py`:** 10 tests → 10, none added or removed. Assertion calls 34 → 34, delta `{}`. Every top-level node outside `ALLOWED_WEAKENINGS` is identical. The dict gains only `"0129": ['CREATE OR REPLACE VIEW']`.
- **The new module:** tests `test_F1_a_LANDED_LEP_card_is_NOT_behind_an_EARLIER_ordinary_one` and `test_F2_a_LANDED_ORDINARY_card_still_sorts_by_arrival`, with 14 assertion calls: assertEqual 2, assertFalse 5, fail 1, assertLess 2, assertTrue 2, assertGreater 2. They measure F1 and F2. F3 is absent, which is 5111's A1 and my A1.
- **The register:**
  - `CHECKER_CHANGES.md` is a pure append. Base is 188,774 bytes; the tip is 193,138 bytes and starts with the base bytes; 17 lines are added; numstat `17 0`.
  - The entry's "Checks before and after" names L6 and the tripwire's blindness, matching my enumeration.
  - Its "Nothing else" claim holds: the diff touches no other checker (AST above).
- **The revert order:** the dated note lists `f49fc4b61, 5dcc1577b, 616c01aec, a30fe8773, 167851103, 839806dd0`. That equals `git rev-list --first-parent e397136c5..f49fc4b61`, with 0 merges. A newest-first revert of a linear series applies cleanly by construction.
  - Per commit: `839806dd0` touches the module; `167851103` the migration and `test_migrations`; `a30fe8773` the map; `616c01aec` and `f49fc4b61` the register; `5dcc1577b` the migration.
  - In the diff `167851103..5dcc1577b`, the migration's changed lines are all SQL comment (`--`) lines.

## Item 6: ruling 123

**RULING 123:**
- `git diff --name-only e397136c5..f49fc4b61` (5 paths) ∩ the 14 bound files of `tools/stranger_sources.json` = `[]`.
- `tools/stranger.check_source` on the indexed tip: **PASS**.
- `SEALED` (12) ∩ diff = `[]`. `NEVER_OPEN` (4) ∩ diff = `[]`.

Run as `5112/r123.py`, exit 0.

## Item 7: modules, once each, one per shell call, at the tip

| run | time | verbatim |
|---|---|---|
| test_lep_landing_floor | 12:34:41 | `Ran 2 tests in 18.889s` / `OK` |
| test_triage | 12:35:09 | `Ran 19 tests in 23.048s` / `OK` |
| test_migrations | 12:35:39 | `Ran 10 tests in 0.454s` / `OK` |
| test_migration_release | 12:35:46 | `Ran 18 tests in 44.637s` / `OK` |
| test_schema_immutability | 12:36:38 | `Ran 5 tests in 21.602s` / `OK` |
| test_console | 12:37:05 | `Ran 54 tests in 20.013s` / `OK` |
| test_suite_integrity | 12:37:33 | `Ran 6 tests in 43.051s` / `OK` |
| test_fictional_register (indexed copy) | 12:38:25 | `Ran 13 tests in 13.956s` / `OK` |
| test_stranger (indexed copy) | 12:38:44 | `Ran 34 tests in 5.694s` / `OK` |
| apply harness (`spine-scratch-pg-5112`) | 12:39:27 | exit 0; 129 `• applied`; 0129 sha `6da5f15be947…`; the 0113 probe line; `db-apply: GREEN …` |
| person-data guard (`check_landing.check_person_data`, `pii.py`, the register's exemption, read-only git on W) | ~12:42 | `• person-data: ✓ clean over 378 added line(s) in 5 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)`, exit 0. `added_lines()` summed to 378, which equals the numstat 4+131+17+214+12. |

**Counts:** 11 green runs (9 modules, the harness, the guard), plus the ruling-123 script (exit 0) and the item-4 drive (exit 0). There were 7 sabotage runs:
- red as intended: 2 L6 plants and 1 F3 probe under S3;
- green as reported in item 2: 3 S3 runs;
- green at the tip: 1 F3 probe.

## BLOCKING

**None.**

## Advisory

- **A1. The new arm's literal is not behaviourally pinned (S3). This is a checker gap for the next round, not a bypass of this landing** (framing in item 2).
  - S3 floors every LEP card whose healthy pass beat the clock. That is the hoist `order.py:43-46` refuses ("a non-degraded LEP card is NOT hoisted"). It stays green in `test_triage` (19), `test_lep_landing_floor` (2) and `test_console` (54).
  - Cure, driven in scratch: an F3 test in `test_lep_landing_floor`. An LEP card with `understand.pipeline_completed` and no landing sorts by arrival with `floored` false in both readers. It is red under S3 and green at the tip.
  - Optionally teach `test_triage`'s tripwire the literal set the view reads. That is red under S3 and green at the tip, but it is a checker change with its own register entry, and it cannot read `LIKE` patterns.
  - If F3 is added inside this landing, the added test needs a re-door of those bytes.
- **A2. The re-key: a clean merge leaves a duplicate `"0129"` key, and nothing refuses it.**
  - I ran `git merge-file` (scratch) of `test_migrations.py` over base `e397136c5`, ours `f49fc4b61` and theirs `659efeedd`. It reports 0 conflicts. The result holds `"0129": ["CREATE OR REPLACE VIEW"]` at line 188 and `"0129": ["CREATE OR REPLACE FUNCTION"]` at line 1346: 65 keys, duplicates `['0129']`. A Python dict literal keeps the last value silently.
  - Every outcome I traced fails closed:
    - The file is renamed but the key is not: the renamed migration has no key, so L6 goes red. The FUNCTION entry wins and the hardener stays green.
    - The order is reversed: the hardener reds on VIEW ≠ FUNCTION.
    - The file is not renamed: the gapless test reds.
  - So this is not a bypass. The landing must move everything together: the key, the comment's "0129", the file name, the `'0129'` self-record, the header's provisional paragraph, the map row and count, and the register entry's `"0129"`. Next round: a duplicate-key guard over `ALLOWED_WEAKENINGS` (AST) would make this explicit. That is a checker change.
- **A3. The harness: nothing is required. One optional probe would serve two purposes.**
  - The 0113 probe still measures 0113's law with 0129's view in place (item 3).
  - If the hand prefers 0113's assert-shaped live re-witness, one three-card probe would re-witness the arm live and close S3 in one place: LEP + landed true, normal + landed false, LEP + completed-never-landed false.
  - Under the testing doctrine, take one of F3 or this probe, not both.
- **A4. The arm keys on the literal, not on `cause`.**
  - Any `understand.card_landed` floors an LEP card (X6, cause `door_5112_other_cause` → rank 2).
  - Today the only producer is `_land_the_card` with the constant `card_deadline`. That fits the ruling's words ("a card landed").
  - Name it to whoever adds a second producer, for example a manual landing.
- **A5. The cost is indexed but not baselined.**
  - Single-card: 0.135 ms. Whole-tenant ranking: 209.949 ms over about 3,000 cards and 30,076 staging rows, at host load about 11–14.
  - The arm reads through `event_staging_card_literal` (index-only) and `reports_by_card` / `reports_admission_window`.
  - The marginal cost against main was not measured.
- **A6. 5111's advisories stand. I re-derived A1 and A4.**
  - Its A2 (the `order.py` and `test_triage.py:150` docstrings do not state 0129's exception) bears on A1: the docstring sentence S3 would contradict is exactly the one no test now pins for the landed-healthy case.
  - Its A3, A5, A6 and A7 I did not re-derive.

## Could not verify

- Whether `test_pipeline`, `test_full_loop_rehearsal`, the journeys or the AC-5 campaign refuse S3. I did not run them; they are outside the brief's named runs. Of these, only `test_pipeline` and `test_full_loop_rehearsal` contain both floor readers and staged `pipeline_completed`.
- The re-keyed landing's bytes do not exist yet. My verdict binds `f49fc4b61` only. I simulated only `test_migrations.py`'s merge onto `659efeedd`; `ARCHITECTURE_MAP.md` and `CHECKER_CHANGES.md` were not simulated. The re-key changes bytes, and at least `test_migrations`, `archmap --check` and the harness should be re-run on it.
- `tools/archmap.py --check`: not in my run list and not run by me (5111 ran it green).
- The arm's marginal query cost against main.
- CI's interpreter (3.12). Every run here was 3.14.3.
- The full AC-5 campaign with 0129 in place: not run.

SAFE
