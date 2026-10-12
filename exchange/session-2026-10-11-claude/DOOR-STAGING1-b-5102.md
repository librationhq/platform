*Saved verbatim by the orchestrating hand from door 5102's SubagentHandback message (DOOR-STAGING1-b: the ruling-64(b) bypass door over STAGING-1, `a2eed0dfb..b394962ed` on `claude/staging1-5100`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:48 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5102: the ruling-64(b) bypass door over STAGING-1. Maker 5100's branch `claude/staging1-5100`, delta `a2eed0dfb..b394962ed`. Report only. I wrote nothing in any worktree, committed nothing, pushed nothing, fetched nothing, ran no `gh` and spawned no agent. I am Claude Opus 5.5.

Clock, read with `date` on the local machine: opened Tue Oct 13 02:15:34 IST 2026, closed 02:46:19 IST.

## State, measured with `--no-optional-locks`
- **W** (`/Users/deepankerseth/Work/.libration-platform-worktrees/staging1-5100`): HEAD was `b394962ed489bcd53307d6f27747f59d53760e64` with porcelain 0, at opening and at close.
- **H**: HEAD `a2eed0dfb42a3416b5ef437168285d245d555c81` (= main), unchanged.
  - Its porcelain at close has one entry more than the session-start snapshot: `?? exchange/SHEET-DRAFTS.md`. I did not create it; I wrote nothing in H.
- **Containers:** only `spine-intake-test-pg-5102` (through `db_util`) and `spine-scratch-pg-5102` (the harness). Each removed itself. At close, `docker ps -a | grep -c 5102` gave `0`.
- **Exports:** the tip, main, the copy without 0129, the anchor-red copy, the sabotage tree, the indexed copy and the sibling `git show` files are all deleted.
  - Captures and scripts remain under `<scratchpad>/5102/out/` and `<scratchpad>/5102/tools/` (`anchor.py`, `astassert.py`, `sabotage.py`, `flipcarry.py`, `piiscan.py`).
- **Walls:** no walled path was opened.
  - Both exports used `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`. All three directories were absent from both ("No such file or directory").
  - A `find` for `*DOSSIER*`, `crucible/ANSWERS*` and `.env` returned `0` in both.

## Mandate 1: does any checker move weaken, skip or acquire a bypass?

**The anchor.** Re-counted with `tools/anchor.py`, which imports `test_migrations`' own `MIGRATIONS`, `strip_comments` and regex.
- Tip: `migrations 129 … ALWAYS stripped total 108 RLS stripped total 64`. 0129 alone: `ALWAYS 2 RLS 0 raw ALWAYS 2`, so its header prose carries no ALWAYS text.
- Main: `migrations 128 … ALWAYS stripped total 106 RLS stripped total 64`.
- The assertion is exact equality and moves by exactly the measured +2.
- Red first: main's `test_migrations.py` over the tip's corpus gave `Ran 10 tests in 0.497s` / `FAILED (failures=1)`, `AssertionError: 108 != 106 : the ENABLE ALWAYS TRIGGER anchor moved. Re-measure it here AND in the docstring above …`.
- AST: the only changed assertion in `test_migrations` is the constant 106 → 108 (34 assertions before and after). The rest of the file's diff is additions.

**The allowance `"0129": []`.**
- `_WEAKENING.findall` over 0129's stripped text gives `[]`: a plain `CREATE FUNCTION`, no GRANT.
- `ALLOWED_WEAKENINGS.get('0129')` is `[]` at the tip and ABSENT on main. Keys go 63 → 64.
- L6 reads `ALLOWED_WEAKENINGS.get(version, [])` (`test_migrations.py:1624`), so an empty entry is identical to no entry. The anchor-red run above confirms it: main's file has no key, and L6 was green over the tip's corpus.
- The entry therefore allows nothing and hides nothing; it only seats the comment block.
- `_authorization_comments()['0129']` returns a 26-line block that cites both probes (`True True`).
- `test_every_CITED_probe_name_is_a_LIVE_probe_name` is green in the tip run, so both cited names are live in the harness.

**The harness probes.**
- `named="staging_rows_are_kept"` is used for the 7 rewrites × 2 roles, for a folded row's rewrite and for the un-flip. `named="staging_never_truncated"` is used for the owner's TRUNCATE.
- The fold's flip is asserted to return `t` as both roles, which also guards against the folded-row probes being satisfied by a refused flip.
- Red first: the tip's `apply_harness.py` over main's 128 migrations exited `1` with `✗ expected refusal but succeeded (as spine_app):` at the `n-harness-0129` INSERT, after 128 `• applied` lines.
- Green at the tip: exit `0`, 129 applied, `• applied 0129_a_staged_event_is_kept.sql · sha reconciled 4a0ac2953f4f…`, the 0129 line, and `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.
- Main's harness writes staging only by INSERT (`apply_harness.py:239,271,2304,2310`; the wrap-safe scan found 0 UPDATE, DELETE or TRUNCATE), so no existing probe changed meaning.

**The new class and its replica leg.**
- `_KEPT_STAGED_FNS` is derived from `pg_trigger` like the other two classes. Neither existing class's tuple or pin changed.
- Red without 0129 (the tip tree with main's migrations): `FAILED (failures=1)`, `AssertionError: Lists differ: [] != ['spine.event_staging']`.
- Tip: `Ran 6 tests in 23.196s` / `OK`. AST: +2 assertions (the pin and the fixture-row flip), no other change.

**The seven cleanups.** Assertion multisets were compared by AST, main against tip, on the full unparsed call text (stronger than a count of each kind). Every one of the six modules is identical:

| module | assertions | tests |
|---|---|---|
| test_console | 171 | 54 |
| test_console_quarantine | 119 | 25 |
| test_damper | 162 | 57 |
| test_human_act_actor | 44 | 10 |
| test_drain_worker | 30 | 14 |
| test_api | 86 | 23 |

- Every removed line in the delta: 22 in total, by file: ARCHITECTURE_MAP 3, test_api 2, test_console 7, test_console_quarantine 2, test_damper 2, test_drain_worker 2, test_human_act_actor 3, test_migrations 1 (the `106`).
- Added lines contain no `skip`, `expectedFailure`, `DISABLE TRIGGER`, GRANT or REVOKE in code. All 11 pattern hits are comments, record prose, or the new replica leg.

**The two moved queries.**
- `test_damper`: the old set was every `report.received` for T staged since `setUp`'s delete. The new set is `staging_seq >` a mark taken right before the drain (`test_damper.py:1773-1781`). Nothing stages between `setUp` and the mark except an `intake_overflow` insert, so it is the same set, with the same `len == 1` and the same time assertion. `staging_seq` is a global `bigserial` (`0096:96`) and the test is serial, so the mark is a lawful high-water mark, not a count (`0096:48`). **The same claim, for the same reason.**
- `test_console`: the old banner legs read the shared T1. There, `test_RAW_is_never_rendered_as_UNDERSTOOD` (it sorts and runs earlier) leaves its own `understand.pipeline_degraded` card, so the old legs could have passed on that card. The new legs read a campus the test owns, holding only a tripwire card (`not_run`) and the degraded card. **This is stricter: it removes a cross-test confound.** The T2 "clean" leg is unchanged; the deleted row was on T1 and never touched it.
- The other sites:
  - `test_human_act_actor`: `setUp` folds leftovers instead of deleting them. Every read keys on a fresh card or on card-free literals, which were never deleted before either. The "nothing pending" premise is now established by the fold.
  - `test_api`: `_intake_rows` compares a count before with the count after.
  - `test_console_quarantine`: reads key on fresh uuid `quarantine_id`s.
  - `test_drain_worker`: never reads staging.
- **An unchanged checker read for change in substance:** `test_rls_probe` probes `event_staging` as `spine_app`. By reading, it runs `ALTER TABLE {table} DISABLE TRIGGER USER` inside its rolled-back transaction (`test_rls_probe.py:171`), so 0129's triggers are lifted there by design and what it measures does not change. Not run by me.

## Mandate 2: the witness as a witness

- **Red on main's schema:** `Ran 6 tests in 19.497s` / `FAILED (failures=34)`. All 34 are `Error not raised : ADMITTED`:
  - by statement: 7 rewrites × 4, the un-flip 2, DELETE 2, TRUNCATE 2;
  - by test: rewrite 28, DELETE 2, flip 2, TRUNCATE 2.
  - This matches the maker's table.
  - Note: the respelled-flip leg never ran on main, because the un-flip assertion ends each role's subTest first. Its bite is shown by S1.
- **Tip:** `Ran 6 tests in 19.063s` / `OK`.
- **The maker's six sabotages, all reproduced**, each on a scratch copy of 0129 that differs only by the shown diff:
  - S1 (jsonb `=`): `FAILED (failures=2)`, `ADMITTED: UPDATE … SET folded = true, payload = jsonb_set(payload, '{audience_idx}', '1.00')`, for spine_app and owner.
  - S2 (row trigger renamed `aa_staging_rows_are_kept`): `FAILED (failures=47)`, including `refused by something other than eh_proof_immutable: aa_staging_rows_are_kept: …`.
  - S3 (TRUNCATE refused only while rows are staged): `FAILED (failures=1)`, `(staged=0)` `ADMITTED: TRUNCATE spine.event_staging`.
  - S4 (any change of `folded` admitted): `FAILED (failures=2)`, `ADMITTED: UPDATE spine.event_staging SET folded = false …`.
  - S5 (plain `ENABLE`), run against `test_schema_immutability`: `FAILED (failures=2)`:
    - `test_EVERY_TRIGGER_IN_THE_CORPUS_IS_ENABLE_ALWAYS` `Lists differ: [] != ['spine.event_staging.staging_never_trunca[53 chars](O)']`;
    - `Error not raised : a staged event was rewritten (replica=True)`.
  - S6 (folded rows left writable): `FAILED (failures=16)`: the 14 folded rewrites and the flip test, for both roles.
- **My own sabotages:**
  - **D2** (a `WHEN (current_user <> 'postgres')` clause exempting the owner from the row guard): `FAILED (failures=17)`: 14 owner rewrites, 2 owner DELETEs, 1 owner flip test. Caught.
  - **D1** (the whole-row comparison silently drops one column: `(to_jsonb(OLD) - 'folded' - 'literal')::text = (to_jsonb(NEW) - 'folded' - 'literal')::text`): **NOT caught by any of the three witnesses.** See B1.

## Mandate 3: the renumber and the sibling collision (for the record, not a refusal of this unit)

**Read-only, from `git -C "<H>" show`.**
- HARDENER-1 `0a8bbce92`:
  - `test_migrations.py:1334` `"0129": ["CREATE OR REPLACE FUNCTION"],` and anchor `:1762` `107`;
  - its `0129_the_hardener_names_its_catalogs.sql` carries 1 stripped ALWAYS, `_WEAKENING` `['CREATE OR REPLACE FUNCTION']`;
  - no harness change.
- AC-10 `b999170f4`:
  - `:1390` `"0129": ["CREATE OR REPLACE FUNCTION", "DROP CONSTRAINT"],`;
  - **and a second "0129" key:** the `KNOWN_WIDENINGS` tuple at `:1537` `("0129", "spine.restore_reach_tasks.reason", "0094", …`;
  - anchor `:1836` `109`;
  - its `0129_an_ambiguous_send_reconciles_or_resends.sql` carries 3 stripped ALWAYS, `_WEAKENING` `['CREATE OR REPLACE FUNCTION', 'DROP CONSTRAINT']`;
  - it adds `resend_seal_immutable` (BEFORE UPDATE OR DELETE) and `resend_seal_no_truncate` (BEFORE TRUNCATE) on `spine.event_staging`.
- STAGING-1: `"0129": []`, anchor 108, 2 ALWAYS.
- RLS stays 64 in all three.

**Anchors.** Main 106; HARDENER-1 alone 107 (+1); STAGING-1 alone 108 (+2); AC-10 alone 109 (+3). All three landed: 106 + 1 + 2 + 3 = **112**. The intermediate value depends on the landing order.

**What the second and third landers owe:**
- the file name and the `VALUES ('0129', …)` record line, re-keyed to 0130 and 0131;
- the `ALLOWED_WEAKENINGS` key **and** its comment block, kept immediately above the key so `_authorization_comments()` attaches it;
- for AC-10, the `KNOWN_WIDENINGS` tuple's version as well;
- the ALWAYS assertion and its three dated mentions, re-measured;
- the provisional register entry number 32, which all three hold;
- STAGING-1's `probe_0129_staged_event_is_kept` and marker `n-harness-0129` (cosmetic).

**How loud is a missed re-key?**
- A duplicate key in a dict literal is silently accepted: the last value wins. `_authorization_comments()` likewise keeps the last block for a duplicated key.
- L6 is exact equality (`assertEqual(found, allowed)`, `:1625`), and the three allowances are pairwise distinct. A mis-keyed allowance therefore reds L6; it cannot pass silently.
- The `spine.schema_migrations` primary key refuses a duplicate version at apply.
- What *is* silent: one unit's authorization prose being dropped or mis-attached.

## Mandate 4: ruling 123
- `git diff --name-only a2eed0dfb..b394962ed` lists 13 files; the 14 bound files of `tools/stranger_sources.json` give `intersection []`.
- The json is byte-identical (`cmp`; `git diff --quiet … -- tools/stranger_sources.json` exit 0).
- `stranger.check_source(tip)`: `check_source: PASS 14 files`.
- **No re-binding: ruling 123 is not engaged.**

## Mandate 5: the record
- `exchange/CHECKER_CHANGES.md`: numstat `33 0`, and removed lines `grep -c '^-[^-]'` = `0`. Append-only.
- Entry 32 records before and after for each checker move, with the refusal first:
  - the anchor: "AssertionError: 108 != 106 …", then green;
  - the allowance: the dict closing on `"0109"` before and `"0131": []` after;
  - the harness: "✗ expected refusal but succeeded (as spine_app):", then "db-apply: GREEN …";
  - the census: "Lists differ: [] != ['spine.event_staging']", then OK;
  - the witness: `FAILED (failures=34)`, then OK;
  - the six cleanup modules: the `CheckViolation: staging_rows_are_kept: …` errors, then OK.
- The renumber bullet names the error: "The reason is the hand's brief error, which the hand's round-2 message names as such: the brief named 0131".
- The revert line is composed, not literal. It reads "this entry's commit, `3ba5bdb15` … `2f90f0999`", plus the correction's "every commit after `ac65f5420` … newest first". At this tip that is `b394962ed c9e6976f5 f4d04d383 38953d2e0 ac65f5420 3ba5bdb15 5bbe1a0b8 eaf45f0a0 a407bf57e 8313f1f98 a6ca72fe4 2f90f0999`, which is exactly `git log --format=%h a2eed0dfb..b394962ed` (12 commits). See A2.

## Mandate 6: runs (worker 5102, each module once, on the tip export, or the indexed copy where named)

| check | result |
|---|---|
| `test_staging_kept` | `Ran 6 tests in 19.063s` / `OK` |
| `test_schema_immutability` | `Ran 6 tests in 23.196s` / `OK` |
| `test_migrations` | `Ran 10 tests in 0.456s` / `OK` |
| `test_migration_release` | `Ran 18 tests in 50.195s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 45.095s` / `OK` |
| `test_fictional_register` (indexed copy, 1757 files = the tip's tree outside the walls) | `Ran 13 tests in 13.534s` / `OK` |
| `test_stranger` (indexed copy) | `Ran 34 tests in 5.042s` / `OK` |
| `test_capability_ledger` (indexed copy) | `Ran 3 tests in 0.730s` / `OK` |
| apply harness (`python3 -I -B`, container `spine-scratch-pg-5102`) | GREEN, as quoted above |
| `tools/archmap.py --check` | exit 0, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| person-data guard (`packages/spine/pii.py` `non_fictional_pii`, one `git diff --no-renames --text -U0` per path) | `paths=13 added_lines=698 hits=0`; controls: a look-alike domain `['email']`, a fictional pair `[]` |

The new module is swept into the gate and the CI shards by `evals/statespec_shards.py`'s glob (`:262`), not by a name list.

## BLOCKING

**B1. The witness for the one admitted write does not measure its claim: a sabotage that narrows the whole-row comparison stays green in every witness.** The unit's claim is that the one admitted write is `folded` false → true with every other column byte-equal. It is written in:
- the 0129 header ("The two rows are compared WHOLE");
- the `"0129"` authorization block ("with every other column equal");
- entry 32;
- the witness test's own name, `test_the_FOLDS_FLIP_is_the_ONE_write_and_it_carries_nothing`.

Across `test_staging_kept`, `test_schema_immutability` and the harness, the only UPDATE that sets `folded = true` beside another column is the respelled payload (`test_staging_kept.py:202-204`). Every other rewrite is driven alone, where `NOT OLD.folded AND NEW.folded` refuses it whatever the comparison says. So "every other column equal" is witnessed for 1 of the 7 non-`folded` columns. That is by reading and the wrap-safe scan of every `UPDATE spine.event_staging` in the tree; D1 measured it for `literal`.

My sabotage D1 changes only the comparison, to `(to_jsonb(OLD) - 'folded' - 'literal')::text = (to_jsonb(NEW) - 'folded' - 'literal')::text`. Under D1:
- `test_staging_kept`: `Ran 6 tests in 30.283s` / `OK`;
- `test_schema_immutability`: `Ran 6 tests in 24.333s` / `OK`;
- the apply harness: exit 0, `db-apply: GREEN …` (0129 `sha reconciled e6a2203124e1…`);
- L6 sees nothing, because there is no enumerated shape.

What D1 opens, driven live (`tools/flipcarry.py`): `spine_app flip + literal -> ADMITTED rowcount=1` and `owner flip + literal -> ADMITTED rowcount=1`. A staged `notice.drafted` becomes `notice.approved` as it is flipped, so the read model is rewritten while the row never reaches the chain. That is 5099's F2 reopened on the flip path. At the pristine tip, all 8 cases (`literal`, `card_id`, `created_at`, `payload` beside the flip, × 2 roles) are `REFUSED 23514 constraint=staging_rows_are_kept`.

**The product SQL is correct; the defect is the witness alone.** The cure is witness-only and small: in the flip test, drive `folded = true, <clause>` for every `REWRITES` clause on a fresh unfolded row, for both roles, and re-drive D1 red.

## Advisory

- **A1. The landing collision, for the record (mandate 3).**
  - All three siblings key `"0129"` in `ALLOWED_WEAKENINGS` (`[]`; `["CREATE OR REPLACE FUNCTION"]` at 0a8bbce92:1334; `["CREATE OR REPLACE FUNCTION", "DROP CONSTRAINT"]` at b999170f4:1390).
  - AC-10 also keys `"0129"` in `KNOWN_WIDENINGS` (b999170f4:1537).
  - The anchors are 108 / 107 / 109 alone and 112 together. All three hold register entry 32.
  - The second and third landers owe the re-keys listed under mandate 3, with each comment block moved together with its key.
  - A missed key reds L6, because the allowances differ; a dropped authorization block is silent.
- **A2. Write the revert line literally.** The register's revert sentence is assembled from "this entry's commit, …" plus the correction's range "every commit after `ac65f5420` (`git log --reverse ac65f5420..`)". That range resolves against whatever HEAD the reader stands on. It equals the 12 commits at `b394962ed`, but it names more commits once anything lands on top. The maker's round-2 report already carries the literal 12-sha list.
- **A3. A stale sentence in a checker.** `packages/spine/tests/test_criteria_expand.py:505-523`'s assertion message ("`spine.event_staging` carries NO insert-only trigger … six test modules DELETE from it") is now false about the tree. It is prose, not a check, and the maker disclosed it in entry 32. A dated correction beside it would stop the next reader quoting it.
- **A4. Combined-tree hazards, not measurable on this branch:**
  - `staging_never_truncated` sorts after AC-10's `resend_seal_no_truncate`, which has an EXISTS read. If AC-10's harness probes commit a resend seal before `probe_0129_staged_event_is_kept` runs, this unit's harness TRUNCATE probe would see AC-10's name: an EMPTY-WITNESS red. That would be loud, but it must be run.
  - AC-10's `test_ac10_crash_replay.py:1259` drives a `TRUNCATE spine.event_staging` tamper whose refusing name in a combined tree depends on trigger order and on which rows are staged.
  - Whoever lands second or third should run the harness, `test_staging_kept`, `test_schema_immutability` and AC-10's module on the combined tree.
- **A5. Two facts, measured.**
  - The empty allowance and the new class tuple are each confirmed to add nothing and hide nothing (mandate 1).
  - The moved `test_console` legs are stricter than main's, not weaker.
  - Neither needs action.

## Could not verify

- The combined tree with HARDENER-1 and AC-10. Not built, not run.
- The full oracle and CI (Python 3.12). Not run; that is the never-line. My runs used this machine's `python3`, whose version I did not capture, and the floating `pgvector/pgvector:pg18` image.
- Not run by me, because they were not on the brief's list: the six cleanup modules, `test_governed_handoff`, `test_rls_probe`, `test_tenancy_guard`, journeys 1–5 and `test_living_loop`.
  - For the cleanup modules I verified the assertion multisets by AST and their reads by reading.
  - For `test_rls_probe`, "unchanged in substance" is by reading only (`:171` lifts user triggers).
- D1 for columns other than `literal` (`card_id`, `created_at`, `staging_seq`, `staging_id`, `tenant_id`) is by reading only: those columns are never driven beside the flip.

REFUSED
