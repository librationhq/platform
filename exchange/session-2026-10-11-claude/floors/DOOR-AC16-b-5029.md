*Saved verbatim by the orchestrating hand from worker 5029's SubagentHandback message (DOOR-AC16-b, the ruling-64(b) bypass vantage over AC-16; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 20:11 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5029 · ruling-64(b) bypass vantage over AC-16 (maker 5007, `a2eed0dfb..883d18324`) · report

## Measured opening
- **Clock (`date`):** started Sun Oct 11 19:20:33 IST 2026, finished 20:07:06 IST.
- **The worktree W:**
  - `git -C W rev-parse HEAD` printed `883d1832436c964197e44abfa9dea930da367cbd`, and `status --porcelain` printed 0 lines.
  - `merge-base --is-ancestor a2eed0dfb 883d18324` returned 0.
  - `git log --oneline a2eed0dfb..883d18324` lists the nine commits the brief names.
- **The export:**
  - Made with `git -C W archive 883d18324 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!*.env' ':!.env'` and unpacked under `/private/tmp/claude-501/5029/tip`.
  - Grepping the tar listing for walled paths printed `0`.
  - Every sabotage ran in this export. Nothing was written in W or H. H's `status --porcelain` at the end shows the same five entries as at session start.
- **Baseline run of the unchanged tip** (`PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5029 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.test_reporter_shield`):
  - `Ran 26 tests in 158.636s` · `OK`.
  - Trace rows: 20 PASS, 4 FINDING, 8 N/A.
  - `AC-16 SEEDED HARNESS · seed=160016 · chains=4 … retro-elevation 100/100 · non-elevation 100/100`.
  - `AC-16 LOG SCAN · 2 captured lines · 54 server-log lines · 4 identifiers · hits 0 + 0`.
  - All of this matches the maker's report.

## Part 1 — the one existing checker that changed (`test_migrations.py`, `7415d1631`)

**AST enumeration.** My script `asserts.py` (run under `python3 -I`) walked the base and tip copies. It counted every call named `assert*`/`fail*`/`skip*`, every `assert` statement and every `raise`, and compared them by `ast.unparse`.
- Result: `before: 34 after: 34`, `removed: 1`, `added: 1`. The pair is the same `self.assertEqual(sum((len(re.findall('ENABLE\\s+ALWAYS\\s+TRIGGER', s, re.IGNORECASE)) for s in stripped)), <N>, "the ENABLE ALWAYS TRIGGER anchor moved…")` with N 106 → 107.
- `defs before 13 after 13 missing [] new []`; there are no decorators.
- The only function whose code (docstrings stripped) differs is `test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING`.
- **Whole-module check** (`modeq.py`, docstrings stripped): `int 107 constants in after: 1 int 106 in before: 1` and `equal after swapping 107->106: True`.
- The module never reads its own docstrings (no `__doc__`, `inspect` or `getsource`), so the three prose additions carry no semantics.
- **Exactly one literal changed and nothing was removed.**

**Re-count with the test's own `strip_comments`, `MIGRATIONS` and regex** (`recount.py` imports the module itself):
- At `a2eed0dfb`: `MIGRATIONS: 128 0128_the_reporter_is_asked.sql` · `ALWAYS total: 106` · `RLS total: 64`.
- At the tip: `MIGRATIONS: 129 0129_the_shield_officer_and_the_named_backup.sql` · `ALWAYS total: 107` · `RLS total: 64` · `0129_… ALWAYS 1 RLS 0` · `ALWAYS without 0129: 106`.

**The moved anchor still bites in both directions:**
- **D1** (anchor set back to 106 over 129 files): `AssertionError: 107 != 106 : the ENABLE ALWAYS TRIGGER anchor moved…` · `Ran 10 tests in 0.499s` · `FAILED (failures=1)`.
- **D2** (anchor 107, 0129's `ALTER TABLE spine.operators ENABLE ALWAYS TRIGGER …` line deleted): `AssertionError: 106 != 107 …` · `Ran 10 tests in 0.470s` · `FAILED (failures=1)`.
- Restored tip: `Ran 10 tests in 0.454s` · `OK`. Both files compared equal with `cmp` against `git show 883d18324:<path>` (cmp=0).

**Entry 32** (`exchange/CHECKER_CHANGES.md`: +18 / −0, appended at the tail):
- The before and after lines are quoted verbatim, apart from indentation. I confirmed them with `grep -F` at base `:1730-1731` and tip `:1744-1745`.
- The refusal is recorded (`107 != 106`, `Ran 10 tests in 0.468s`, `FAILED (failures=1)` at `1587f2f1f`). D1 is the same refusal on code that is identical by AST.
- The re-count (107 / 106 / 1 / 64) matches mine.
- The revert rule is "with 0129, never alone: `git revert 7415d1631 1d9f9611c`", and the entry says no reversal has been run (see A9).
- The entry also discloses entry 25's ceiling: a count refuses a changed count, never a changed trigger of the same count.

## Part 2 — every other existing checker, and the product hunks

**Existing checkers.**
- `git diff --name-status a2eed0dfb..883d18324 -- packages/spine/tests evals tools scripts .github` printed:
  - `M packages/spine/tests/test_migrations.py`
  - `A packages/spine/tests/test_reporter_shield.py`
- Nothing under `evals/`, `tools/`, `scripts/` or `.github/` changed. The report's "test_migrations only" is confirmed.
- Across the whole unit the other paths are: `ARCHITECTURE_MAP.md` (regenerated), the new `0129`, `CHECKER_CHANGES.md`, `console_api.py`, `route/apply.py`, `walk.py` and `worker.py`.
- 0129 passes the existing L6 census unchanged (`test_no_silent_weakening_after_migration_zero` is green in the module run, and `ALLOWED_WEAKENINGS` is untouched). Its statements are ADD COLUMN, CHECK, UNIQUE, a function, a trigger, ENABLE ALWAYS and two seed rows.

**Product hunks — I read every one:**
- **`console_api.py`:**
  - The import at `:239`.
  - The `override(...)` call at `:1249-1253` gains only `implicating=human_lane_implicating(...)`.
  - The `except (ValueError, IntegrityError) → 409` is unchanged.
  - No hunk touches the route's `require_operator` dependency.
- **`walk.py`:** the import, and `implicating=card_implicating(...)` added to the one `route_card` call (`:133-141`).
- **`worker.py`:** the import, and `implicating=human_lane_implicating(...)` in `_route_ratified` (`:1056-1063`). The per-card `except Exception` is unchanged.
- **`route/apply.py`:**
  - New: `NOT_JUDGED`, `_IMPLICATING_STEPS`, `card_implicating`, `human_lane_implicating`, `_raises`, `_raise_shield`, `shield_holder` (`:443-536`).
  - `route_card` (`:539`) gains `implicating=NOT_JUDGED`. Its three sealing branches move verbatim into `_route_resolved` (`:596`) inside `with conn.transaction()`. The body references only the parameters it is passed.
  - The elevated branch (0038's refusal into `routing_exception`) is byte-unchanged except for two added payload keys, `shield_raised` (when it rose) and `shield_holder`.
  - `override` (`:698`) gains `implicating=NOT_JUDGED` and wraps the raise plus `commit_action` in one transaction. Its `has_visible_character(reason)` refusal is unchanged.
  - **Nothing in `override` refuses on shield state.** 0038's "the HUMAN override path is untouched BY DESIGN" holds: the human's placement is never refused, and it may now raise but never lower. The only `shield_level` write (`_raise_shield`) filters `shield_level = 'default'`.

**Verdict on part 2: no existing refusal, guard or seal is removed, loosened, skipped or made vacuous.**
- Defaults keep every un-updated caller at main's behaviour.
- Every change adds a raise or a sealed key.
- The one semantic side effect, the lock on refusal under a caller's transaction, is A8.

## Part 3 — the new module `test_reporter_shield.py`

**Assertions by class** (`byclass.py`). Definition: AST nodes that are `assert` statements, or calls whose callee begins `assert` or is `fail`/`skipTest`.

| class | tests | assertion calls in tests |
|---|---|---|
| ElevationAtRouteTest | 9 | 40 |
| ShieldTracesTest | 7 | 15 |
| SeededChainsTest | 3 | 5 |
| ShieldSeatTest | 4 | 13 |
| StaticSchemaProofTest | 3 | 10 |
| **total** | **26** | **83** |

Two more sit in helpers (`ShieldFixture._intake` and `ShieldSeatTest._set_active`), for **85** in all. The module has no `skipTest` and no skip decorators.

**Sabotage method.** Each sabotage was one exact, single-occurrence replacement made by `sab.py` in the export. Each run was the whole module, one per shell call. After each, `restore.sh` copied the pristine file back and compared it with `git show 883d18324:<path> | cmp`; it printed `clean:` for all six product files every time. At the end, `diff -rq` against a fresh extraction showed no tracked-file difference.

**Sabotage table** (id · form · leg · result)

| id | form | leg | result |
|---|---|---|---|
| SB1 | `_IMPLICATING_STEPS = ("u4",)`: the producer reads U4 only | F9 (U1/U4 record read) | **RED**: `FAIL: test_F9…` `AssertionError: False is not True` · `Ran 26 tests in 153.336s` · `FAILED (failures=1)`. Only F9 caught it; the seeded harness and the traces stayed green (they always set U1 = U4). |
| SB2 | `override`'s raise moved OUTSIDE its `with conn.transaction()` (autocommit, so a refused placement keeps the raise) | F5 atomicity | **GREEN**: `Ran 26 tests in 159.779s` · `OK`. F5 drives `route_card` only. |
| SB3 | the console's manual route passes `implicating=False` | F8 census / F6 | **GREEN**: `Ran 26 tests in 161.313s` · `OK`. F8 checks that the keyword is present, never its value. `grep -l 'shield_raised\|human_lane_implicating\|card_implicating' tests/*.py` finds only this module, so no other test can see it (by grep, not run). |
| SB4 | `RedactedPacketView` gains `submitted_by: str \| None = None` | leg 5 static proof (name list) | **GREEN**: `Ran 26 tests in 163.846s` · `OK` |
| SB5 | `RedactedPacketView` gains `origin: "_Origin \| None"`, where `_Origin` has `reporter_ref` | leg 5 (recursion) | **GREEN**: `Ran 26 tests in 155.843s` · `OK`. `_fields` recurses only into a hint that is itself a dataclass or pydantic type, never through Optional or containers (`:1230-1234`). |
| SB6 | intake logs the reporter ref through a `propagate=False` logger with `StreamHandler(sys.__stderr__)` | leg 6 log scan | **GREEN**: `Ran 26 tests in 158.129s` · `OK`, and the scan printed `hits 0 + 0`, while the run's real stderr carried 239 sabotage lines, 1 of them the elevated trace reporter's fictional example.edu ref. |
| SB7 | `read_queue` (`console/queue.py:285`, the path `READ_PATHS` names) raises at entry | leg 2 queue rows | **GREEN**: `Ran 26 tests in 157.018s` · `OK`, all four queue rows PASS. The module never calls the named read path (A1). |
| SB8 | `shield_holder` without `AND active` (returns the officer while out) | S3, S4 | **RED**: `FAIL: test_S3…` (Lists differ: `shield-officer` vs `shield-backup`) and `FAIL: test_S4…` `'shield-officer' is not None` · `Ran 26 tests in 153.996s` · `FAILED (failures=2)` |
| SB9 | `manual_entry_packet` returns an extra `"reporter_ref"` key | leg 5 manual-entry form | **GREEN**: `Ran 26 tests in 160.975s` · `OK`. The test checks its own literal set `{"work_order","correlation_key","packet"}` (`:1251-1252`). |
| SB10 | intake executes `SELECT '<reporter_ref>'::text` | leg 6 "query" half | **GREEN**: `Ran 26 tests in 192.238s` · `OK`, `hits 0 + 0`. The container starts without `log_statement` (`db_util.py:60-63`), so the server log records no successful statement. |
| D1 | anchor set back to 106 | test_migrations | **RED** (Part 1) |
| D2 | 0129's ALWAYS line deleted | test_migrations | **RED** (Part 1) |

Twelve drives: 4 red (SB1, SB8, D1, D2) and 8 green (SB2–SB7, SB9, SB10).

**The weakest passing sabotage per leg:**
- **F1–F10:** SB2 (override atomicity is unwitnessed) and SB3 (the console lane's determination is unwitnessed).
- **32 traces:** SB7 (the queue's chain-reader row is observed only on a reader-seat claim no production read sets). Also, the export × not-implicating rows are a constant (`:622-623`).
- **Seeded harness:** SB1 passes it, since it cannot tell U1 from U4. F9 is that leg's witness.
- **S1–S4:** I found no passing sabotage of `shield_holder`. S3's "the backup resolves" is the test passing `actor_ref=shield_holder()` to an `override` that accepts any handle (fork F-2).
- **Static proof:** SB4, SB5 and SB9.
- **Log scan:** SB6 and SB10.

## Part 4 — the named ceilings, and the 0129 collision class

**Where each ceiling is named:**
- **The `active` flag:** named in code at `route/apply.py:528` (`ponytail: "out" is the seat's active flag …`) and in the report. It narrows "the backup resolves when the officer is out" to "when the officer's seat is disabled". An officer who is absent but still seated deadlocks without being named.
- **The fixture that sets resolve/protect directly:** named at `test_reporter_shield.py:655` ("fixture: the two tracks set directly") and in the report. The delivery-projection trace is a predicate check (`askable`) at a state set by hand. It is not a read of `spine.delivery_projections` or `DeliveryRung`, and neither role takes part.
- **U5's structural skip:** named at `:676-678` and `READ_PATHS` `:475-476` ("a sibling copy (fixture)"). No producer makes sibling copies.
- **The sealed 8×2×2 list, unbuilt (ruling 200):** named in the report only.
  - The module cites ruling 200 and the published list (`:1-2`), but no line says the sealed lane's 8×2×2 is SEALED — PENDING.
  - Its tearDown banner prints "AC-16 · 8 × 2 × 2 TRACES", which is the sealed lane's own term (A5).
- **Entry 32 names none of the four.** It is scoped to the anchor; these four are product and test ceilings, not checker changes, so leaving them out is not a register defect.

**Against the floor at `MERGED_FLOORS_PROPOSAL.md:68`, they do narrow it:**
- "the sealed 8×2×2 as mandatory members" is unmet. FLOOR-ENUMERATIONS says it is pending, and whether its eight surfaces match the founder lane's eight is unconfirmed.
- "the named-backup 30 cases" is met only in the `active` sense.
- "the static schema proof that no foreign projection type carries reporter-identifying fields" and "the zero-leak query/log scan" are narrower than stated (SB4, SB5, SB9, SB6, SB10).
- **AC-16's floor cannot be counted as met on this unit.**

**The 0129 collision class** (`git log --all --format='%h' --name-only --diff-filter=A -- 'db/migrations/0129_*' | sort -u`):
- **12 distinct names**: 13 additions, with `0129_notification_activation_store.sql` added twice (`uniq -d`).
- `main` carries no 0129 (`git ls-tree --name-only main -- db/migrations/ | grep -c '0129_'` printed `0`).
- `test_migrations_exist_and_gapless` (`:1485-1489`) refuses two 0129s in one tree, and the ALWAYS anchor refuses until it is re-measured after any renumbering. The collision cannot land silently.

## BLOCKING
**None.** No existing check is weakened, skipped or given a bypass:
- the one changed assertion moves exactly one literal, by the count 0129 adds, and still bites both ways (D1, D2);
- no other pre-existing test file changed, and nothing under evals, tools, scripts or .github;
- no product hunk removes or loosens a refusal, a guard, the `require_operator` gate, the elevated-branch refusal, or 0038's human-override guarantee.

The green sabotages below are ceilings of the new floor's own legs. None lets through anything an existing instrument refused.

## Advisory
- **A1. The queue trace's chain-reader PASS rests on a claim that no production read sets.**
  - `_queue_as` (`:194-207`) sets `app.reader_seat` by hand.
  - `READ_PATHS` (`:466-467`) names `read_queue` (`console/queue.py:285`) and `api/app.py:567`. Neither sets it, and `grep -rn reader_seat packages/spine --include='*.py' | grep -v /tests/` printed nothing. SB7 shows the module never calls `read_queue`.
  - By 0038's own `COALESCE(…, false)`, the production read shows an elevated card's row, with content withheld, to the implicated seat.
  - On the named path, that row would read "row shown, content withheld" against an expected "row withheld", which is a FAIL not in `KNOWN_FINDINGS`. The honest table is 19 PASS + 1 unpinned + 4 FINDING + 8 N/A.
  - Relabel the row as a fixture claim pending Q-13, or pin it as a finding, before it is counted.
- **A2. The static proof is a name-list proof over two hand-picked families.**
  - SB4 shows a name outside the list passes.
  - SB5 shows a field one level down through Optional passes, though the docstring says "so a field hidden one level down counts".
  - SB9 shows the manual-entry assertion checks a literal, not `manual_entry_packet`'s output. Call that function, or drop the line.
  - The type list is enumerated by hand, not derived ("every foreign projection type").
- **A3. The "query/log leak scan" has no query half, and its log capture is bypassable.**
  - SB10: the server log never records successful statements.
  - SB6: a non-propagating logger bound to the real stderr escapes the capture.
  - The scan covers the trace drive and one beat only: no API process, no uvicorn access log.
- **A4. F8's census and F5's atomicity under-witness the producer.**
  - SB3: a constant `implicating=False` passes F8. The console manual route, the production caller of the human placement, is otherwise undriven.
  - SB2: `override`'s in-transaction raise is unwitnessed.
  - F8 also matches by bare name, so an aliased import (`import route_card as rc`) escapes the census. This is the §8 "aliased import" lesson.
- **A5. The sealed 8×2×2 and the generated matrix should be named in the code itself.**
  - Name "sealed 8×2×2: SEALED — PENDING, not built" in the module docstring, not only in the report (§3.7, the docstring outranks the banner).
  - Rename the banner "8 × 2 × 2 TRACES" to the founder-lane list it actually is.
  - The floor's "registry-generated matrix" leg is the pre-existing G-16 `test_access_matrix` (its header `:1-2` claims it). This unit neither built nor changed it.
- **A6. Two trace legs are vacuous or a constant scan.**
  - The export × not-implicating observation is the constant "chain exported" (`:622-623`).
  - The merge-history N/A check is a scan for constant strings (`:811-814`); a producer spelling it otherwise passes.
- **A7. 0129's enclosure trigger has ceilings, all new rather than weakened.**
  - It fires only `BEFORE INSERT OR UPDATE OF shield_seat` (`0129:73-75`).
  - It does not cover moving `tenant_id` on a seated row, or flipping `spine.tenants.synthetic` afterwards. The only trigger on `spine.tenants` is `tenant_timezone_is_real` (0075), and `spine_app` holds UPDATE on all spine tables (0116).
  - Whether RLS WITH CHECK blocks cross-tenant moves under `spine_app` was not read.
- **A8. `route_card`'s new outer transaction (`apply.py:591-593`) changes one documented guarantee for a caller already inside a transaction.**
  - `commit_action`'s docstring promises the caller keeps the card lock when the engine refuses. Under the new block, an `ActionRefused` rolls the outer block back, which releases the lock.
  - Every production connection is autocommit (`worker.py:394`, `console_api.py:352`, `api/app.py:151`), so the effective production behaviour is unchanged by reading. No test drives it.
- **A9. Entry 32's revert (`git revert 7415d1631 1d9f9611c`) is unverified, and its reverse patch does not apply by context.**
  - `git -C <export> apply --check -R` of `1d9f9611c`'s patch printed `error: patch failed: packages/spine/tests/test_reporter_shield.py:920`. The context moved: `55029bdff` inserted after ShieldSeatTest.
  - Prefer the maker's whole-unit nine-commit revert, or verify the two-commit one before relying on it.
- **A10. Behaviour edges for door 5028's lane, which I did not judge:**
  - **The walk now fails safe on `None`.** A walk where U1 and U4 abstain but U2/U3 answer now elevates and refuses the chain. No journey was run, by the maker or by me.
  - **Fork F-1.** The human lanes pass `NOT_JUDGED` on `None` (`apply.py:477`), leaving main's behaviour; that is the maker's named fork.
  - **A new key on the human path.** The new `shield_raised` key on `manual_route` payloads travels as a key in the card ledger (`console/ledger.py:251`, `:329`) and as a value in the export to every witnessed seat. That is X-1's class, now extended to the human-placement path.
- **A11. My slips, disclosed:**
  - **A `cd` in a chain.** I ran one `cd /private/tmp/claude-501/5029/tip; grep -rn …` (read-only, in my own export) against the brief's rule.
  - **Bytecode written in my export.** My `python3 -I` recount ignored `PYTHONDONTWRITEBYTECODE` and wrote three `__pycache__` directories inside my export only. They were deleted with it.
  - **One pipe.** One `git apply --check | tail` read git's own status through `${pipestatus[1]}` (0).
  - **Clean-up.** The export was deleted at the end, and `docker ps -a --format '{{.Names}}' | grep -c 5029` printed `0`.

## Could not verify
- **Entry 32's revert.** Whether `git revert 7415d1631 1d9f9611c` conflicts under git's three-way merge was not run, because it writes a repository. Only the plain reverse-apply check was run (A9).
- **Modules I did not run.** `test_route`, `test_access_matrix`, `test_api`, `test_console`, `test_tenancy_guard`, `test_schema_immutability`, `test_suite_integrity`, `test_fictional_register` and `archmap --check` rest on the maker's runs, which are claims. The journeys, `test_worker*`, `test_workorder`, `test_triage_exits`, `test_verification`, `test_tenant_coherence` and `test_human_act_actor` were run by nobody.
- **CI's Python 3.12.** I ran Python 3.14.3 only.
- **The production queue's output for an elevated card.** It is established by reading 0038's predicate and `read_queue`, not by a probe run. SB7 shows only that the module never calls `read_queue`.
- **The sealed lane's 8×2×2.** It is walled and I did not open it. Whether its surfaces match the founder lane's eight is unknown.
- **The maker's historical runs.** The red-first runs and the sabotages at earlier commits are not reproducible from the tip.
- **RLS WITH CHECK on `spine.operators`** under `spine_app` (A7).

SAFE
