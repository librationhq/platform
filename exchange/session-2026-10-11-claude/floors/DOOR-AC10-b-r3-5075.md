*Saved verbatim by the orchestrating hand from door 5075's round-3 SubagentHandback message (DOOR-AC10-b round 3: the ruling-64(b)/89 and ruling-123 door over AC-10's round-3 delta `e4717859e..b53f41209` on `claude/ac10-crash-5021`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:38 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5075, round 3: rulings 64(b)/89 and 123 over AC-10's round-3 delta `e4717859e..b53f41209` (six commits) on `claude/ac10-crash-5021`. Report-only.

**Verdict: SAFE.** Last round's blocking finding (B1) is cured, and no new blocking finding came up. Live on PostgreSQL, every tamper of the staged resend seal is now refused by name for `spine_app` and the owner, the fold's `folded` flip is admitted, and switching the guard off lets the tampers through again. Ruling 123 is not engaged: no bound file moved. There are six advisories (A1–A6); the first two are gaps the new guard does not cover.

**What I measured first.** I read the clock with `date`: 12:17:15 IST at the start, 12:36:15 IST at the close.
- W HEAD was `b53f412093b72166bf1264575226d4a9d9b214a5` at both start and close. `status --porcelain --ignored | wc -l` gave `0` both times.
- H showed the hand's five dirty entries, unchanged. Containers named 5075: `0` at start and close.
- I read the maker's round-3 report, door 5074's round 2 and my own round 2 (`floors/DOOR-AC10-b-r2-5075.md`, verbatim, ending `REFUSED`).
- I exported `b53f41209` and `e4717859e` with `git archive … ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`. The walled-name count was `0` for each. I opened no walled path, and every write went under `…/scratchpad/5075/r3/`.
- **A correction to my round 2:** it said "among the 15 bound files". The contract binds **14** (`len(files)` at the tip).
- I ran each database module in its own call. The capture files' birth and modify times show the calls ran one after another (12:27:49 → 12:30:11), each starting after the previous one ended.

## Item 1 — B1, option (a), re-driven live

**The guard as written.**
- `spine.a_resend_seal_is_kept()` is at 0129:282.
- `resend_seal_immutable` (0129:312–314, tgtype 27 = BEFORE ROW UPDATE|DELETE) and `resend_seal_no_truncate` (:317–319, tgtype 34 = BEFORE STATEMENT TRUNCATE) are both enabled `A` (ALWAYS).
- The firing order on `spine.event_staging`, alphabetical: `eh_existing_fact_mirror`, `eh_staging_guard`, `eh_staging_no_truncate`, `resend_seal_immutable`, `resend_seal_no_truncate`.

**The probe** (`r3/tools/probe3.py`). It ran on a fresh tip database in container `spine-intake-test-pg-5075`, with `SET CONSTRAINTS ALL IMMEDIATE`, and rolled back every write. Afterwards the rows read `('outcome_ambiguous', 0)`, 0 seals remained, the temporary role was gone, and the guard function was unchanged (`True`). Each tamper below was tried between a resend and a drive / lose / second resend.

| write | owner (superuser, `rolsuper` True) | `spine_app` |
|---|---|---|
| plain double resend | REFUSED P0001 "already resent on ambiguity once" | same |
| rewrite the staged seal's `literal` | **REFUSED `CheckViolation` sqlstate=23514 constraint=`resend_seal_immutable`** | same |
| rewrite the staged seal's `delivery_id` | **REFUSED 23514 `resend_seal_immutable`** | same |
| DELETE the staged seal | **REFUSED 23514 `resend_seal_immutable`** | REFUSED `InsufficientPrivilege` 42501 (no DELETE grant) |
| flip `folded` false → true | **ADMITTED** `[1, 1]` | **ADMITTED** `[1, 1]` |
| flip it back true → false | REFUSED 23514 `resend_seal_immutable` | same |
| flip `folded`, then drive / lose / second resend | REFUSED "already resent…" | same |
| INSERT an ordinary row, then relabel it into the literal | REFUSED 23514 `resend_seal_immutable` | same |
| INSERT an ordinary row (a lawful INSERT) | ADMITTED `[1]` | ADMITTED `[1]` |
| owner TRUNCATE with a resend seal staged | **REFUSED 23514 `resend_seal_immutable`** | — |
| owner TRUNCATE with no resend seal staged | ADMITTED (the guard does not over-refuse) | — |

- **The maker's sabotage, re-done in the database.** I replaced the function with the row branch's `RAISE` turned into `RETURN NEW`, inside the probe transaction. The literal rewrite, then drive / lose / second resend, was then **ADMITTED `[1, 1, 1, 1, 1]`** for the owner and for `spine_app`; so was the `delivery_id` rewrite for the owner.
- **The red-first record.** I ran the tip's witness `AmbiguityReconciles.test_the_SCHEMA_holds_the_once_the_live_notice_and_the_rung` over the `e4717859e` tree: `Ran 1 test in 16.150s` / **`FAILED (failures=6)`**. Each failure read "ADMITTED (rowcount 1)": owner literal, owner `delivery_id`, owner DELETE, `spine_app` literal, `spine_app` `delivery_id`. The sixth was **`owner: the staging table truncated ADMITTED (rowcount -1)`**. The maker's `failures=5` was recorded before it added the TRUNCATE leg, as its own report says (A3).
- **My two questions.**
  - *Does 0127's truncate trigger, firing first, leave a TRUNCATE refused under the wrong name or not refused at all?* Statement-level BEFORE triggers ignore their return value, so 0127's trigger can only add a refusal, never cancel the next one.
    - With 0 emergency-handoff rows staged (measured), the refusal comes under `resend_seal_immutable`.
    - With such rows staged, by reading the code, the TRUNCATE is refused first under 0127's `eh_proof_immutable`: refused, but under the other name. I did not measure that case.
    - **There is one path where the TRUNCATE is not refused at all** (A2): a non-superuser table owner whose tenant setting differs.
  - *Does the both-sides check refuse any lawful INSERT?* No. The trigger fires on UPDATE or DELETE only. A lawful INSERT and the trigger's own seal INSERT are both admitted (measured).
- **The ceiling the maker names (a forged seal can only block a lawful resend, never admit a second): measured, and it holds.**
  - A forged seal INSERTed naming an untouched row: that row's first lawful resend is REFUSED "already resent…", for both roles.
  - After a real resend, a forged seal adds nothing: the second resend is still REFUSED.

## Item 2 — the checker changes (rulings 64(b)/89; registered under ruling 235)

`git diff --numstat e4717859e..b53f41209` touches these checkers: `test_migrations.py` +26/−1, `db/apply_harness.py` +49/−10, and the new module `test_ac10_crash_replay.py` +118/−12. Round 3 touches no other test file.

- **The anchor, 107 → 109.** It is registered in entry 32 round 3, part 2, item 1 (CHECKER_CHANGES.md:778), quoted before and after.
  - I reproduced the refusal by running round 2's `test_migrations.py` over round 3's migrations: `AssertionError: 109 != 107 : the ENABLE ALWAYS TRIGGER anchor moved…`, giving `Ran 10 tests in 0.459s` / `FAILED (failures=1)`.
  - Measured: 109 over 129 migrations, 3 of them in 0129.
  - `_WEAKENING.findall(0129)` is still `['CREATE OR REPLACE FUNCTION', 'DROP CONSTRAINT']`, equal to the key. The `KNOWN_WIDENINGS` row is unchanged.
  - By `ast.unparse` these are all unchanged: the counting tripwire, `_SELECT_INTO`, `_ANY_CREATE`, `_CREATE`, `_WEAKENING`, the L6, L7, gapless and cited-probe tests.
- **The apply-harness probes.** Registered (:779).
  - Comparing `named=` sites at base and tip: none appear only at base; two `resend_seal_immutable` sites appear only at the tip (executed five times: two rewrites × two roles, plus the owner's DELETE). `expect_fail` sites go 122 → 124.
  - The `may still be served` probe moved after the lawful resend, my round-2 A4: it was removed and re-added unchanged.
  - The maker recorded no red first for these probes. I measured one: the tip's `apply_harness.py` over the `e4717859e` schema fails with `✗ expected refusal but succeeded (as spine_app)` at the first tamper, exit 1 (A3).
- **My round-2 A3, the two loosened assertions, now exact.** The register (:781) and the bytes (AST) agree:
  - *ended witness:* before `assertEqual(out['resent'], 0, out)`, after `assertEqual({k: out[k] - base[k] for k in out}, {**dict.fromkeys(out, 0), 'ended': 2}, (base, out))`;
  - *bound:* before `assertEqual(again['resent'], 0, again)` and `assertGreaterEqual(again['exhausted'], 2, again)`, after `assertEqual({k: again[k] - base[k] for k in again}, {**dict.fromkeys(again, 0), 'exhausted': 2}, (base, again))`.
  - Each new form pins every count's difference, which is stricter than even round 1's `(ended, resent) == (2, 0)`.
- **My round-2 A2.** The per-row catch is at `send.py:1942` (`except RaiseException:` counted `refused`). `restore_reach.py:297` gives `_EXHAUSTED`, keyed on the count OR the seal in staging or in `spine.events`. The reds and sabotages are registered (:784).
- **The 60 s.** The harness reads `UNKNOWN = timedelta(seconds=send_mod.SEND_UNKNOWN_SECONDS)` (`test_ac10_crash_replay.py:162`), registered (:781).
- **The AST multiset, round-2 tip → round-3 tip.**
  - `test_migrations`: 10 tests and 34 calls on both sides; the only change is the anchor `107` → `109`.
  - `test_ac10_crash_replay`: tests 14 → 15, calls 55 → 62, markers 0 → 0. Three removed calls (the two `resent == 0` and the `exhausted >= 2`) are replaced by the two exact difference assertions above. The rest are additions (the tamper chain's 4 calls; the new witness's 4).
  - Nothing else was removed. No marker anywhere.
- **For the integrator: the HARDENER-1 collision.** I re-read the local ref; it is unchanged. `claude/hardener1-5081` (at `0a8bbce92`) carries `0129_the_hardener_names_its_catalogs.sql` with the anchor `107` and the key `"0129": ["CREATE OR REPLACE FUNCTION"]`. **Whichever of the two lands second renumbers to 0130, re-keys `ALLOWED_WEAKENINGS` (and, for AC-10, its `KNOWN_WIDENINGS` row and `'0129'` version insert), and re-measures the anchor**: AC-10 is now at 109, so landing after the hardener it reads 110 or more (door 5086's A1). For AC-10, a renumber also re-binds journeys 3 and 4 under ruling 123.

## Item 3 — ruling 123

- `git diff --name-only e4717859e..b53f41209` lists 8 files: the map, `apply_harness.py`, 0129, the register, `restore_reach.py`, `send.py`, `test_ac10_crash_replay.py`, `test_migrations.py`.
- Its intersection with the tip contract's 14 bound files is `[]`.
- `tools/stranger_sources.json` is byte-identical at both tips (`cmp` 0).
- `check_source()` over the tip: `PASS`, exit 0.

RULING 123: not engaged (measured)

## Item 4 — the corrections, append-only

- **The register.** `git diff --numstat e4717859e..b53f41209 -- exchange/CHECKER_CHANGES.md` gives `25 0`. Measured against `main` the file is still a pure append: `main` is a byte-prefix of the tip (188774 → 212328 bytes).
  - The HELD/CEILINGS correction (:751) is placed right after the sentences it corrects. It says the `folded` flip is "the ONE write admitted", "staged seal … folded or not" (5074's A7), and names the remaining ceilings: a resettable `attempt_count`, a forged INSERT, and a superuser.
  - The `Digest:` correction (:763) is dated and placed after the `Digest:` line.
- **0129's header.** +85/−0. Its dated corrections are placed after the sentences they correct, and the rename list now names journey 4 (my A1) along with the other files that name 0129.
- **The allowlist comment.** It gains a dated correction (+11 lines). The only line removed from `test_migrations.py` is the anchor's own `107`.
- **My round-2 A5, the revert line. It is complete.** The register's literal line (:787), with `b53f41209` added at its head, equals `git log --format=%h a2eed0dfb..b53f41209`: 22 commits, `diff` empty. The record names `b53f41209` in words, since a commit cannot carry its own hash. The maker's report gives the same 22.

## Item 5 — modules, one per call, from the export, worker 5075

| module | result | exit |
|---|---|---|
| `test_ac10_crash_replay` (full default) | `Ran 15 tests in 137.085s` / `OK`. Table: `SEED 20261011, 100 trials per point per channel, 1000 rows`, 0 FAILED rows, no SMOKE line. 400 driven once / 301 resent once / 151 reconciled / 148 resent with the duplicate visible and linked | 0 |
| `test_migrations` | `Ran 10 tests in 0.445s` / `OK` | 0 |
| `test_schema_immutability` | `Ran 5 tests in 18.428s` / `OK` | 0 |
| `test_send_worker` | `Ran 20 tests in 17.131s` / `OK` | 0 |
| `test_restore_reach` | `Ran 16 tests in 17.324s` / `OK` | 0 |
| `test_delivery_receipt_matrix` | `Ran 16 tests in 46.550s` / `OK` | 0 |
| `test_suite_integrity` | `Ran 6 tests in 39.692s` / `OK` | 0 |
| `test_fictional_register` (indexed copy: 1757 files, equal to the tip tree outside the walls) | `Ran 13 tests in 12.440s` / `OK` | 0 |
| `test_stranger` (the same indexed copy) | `Ran 34 tests in 4.767s` / `OK` | 0 |

- **The apply harness.** I ran it with `python3 -I -B`, through a wrapper that changes only `CONTAINER` to `spine-scratch-pg-5075`. Result: exit 0, `• applied 0129_… · sha reconciled aa8dc0ba722d…`, the four 0129 lines including `• the resend's seal is kept (0129 round 3): …`, and `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.
- `archmap --check`: byte-equal, exit 0.
- **The person-data guard** (`non_fictional_pii` from the export's `pii.py`, one `git diff --no-renames --text` per path): `clean over 352 added line(s) in 8 file(s)` over `e4717859e..b53f41209`. 352 is the sum of the numstat additions. Over the whole unit `a2eed0dfb..b53f41209`: `clean over 2359 added line(s) in 19 file(s)`.

## BLOCKING

**None.**

## Advisory

- **A1. The one write the guard admits can keep a resend seal out of the chain. Measured; this is a gap that already exists for every staged literal.**
  - The fold selects `AND folded = false` (`store/fold.py:349`).
  - I ran it on a fresh tip database, rolled back (`r3/tools/probe4.py`). `spine_app` flipped `folded = true` on the staged seal before the fold (rowcount 1). `fold_staging` then returned `{'sealed': 3, 'quarantined': 0}`, with **0** resend seals in `spine.events`, the staged row still `(1, True)`, and the second resend still REFUSED.
  - The control, with no flip, gave `{'sealed': 4, …}` and 1 seal in `spine.events`.
  - So the once-bound holds, but 0129's new sentence "A folded seal is also in `spine.events`" is false for a flip made by anyone other than the fold.
  - The class is older than this unit. Before the fold, any writer with UPDATE can change any staged event except 0127's guarded literals; 0127 admits the same flip.
  - Cure for this unit: one dated correction of that sentence. The general gap (the staging area is writable by the app role until the fold) is a separate unit to docket, outside AC-10.
- **A2. The TRUNCATE guard reads the table under the invoker's FORCE RLS** (0002:166–167). Measured, rolled back: I made a non-superuser role `door5075_owner` the table owner (`NOSUPERUSER NOBYPASSRLS`).
  - With `app.tenant_id` set to the other tenant, its TRUNCATE was **ADMITTED** while T1's resend seal was staged.
  - With T1 set, it was REFUSED by name.
  - 0127's `eh_staging_no_truncate` has the same shape.
  - In this tree the owner is the superuser (measured `rolsuper` True), so the path is not reachable here.
  - Any table owner can also `ALTER TABLE … DISABLE TRIGGER`. The ceiling list should therefore read "the table owner or a superuser", not "a superuser" alone.
- **A3. Two red-first records are missing from the register.**
  - Item 1's recorded red (`failures=5`) predates the TRUNCATE leg. Measured with the final witness on `e4717859e`: `failures=6`, the sixth being `owner: the staging table truncated ADMITTED (rowcount -1)`.
  - The new harness probes have no recorded red. Measured: the tip's harness over the `e4717859e` schema fails with `✗ expected refusal but succeeded (as spine_app)`, exit 1.
- **A4. The allowlist correction says more than the harness witnesses.** It says "every other UPDATE, a DELETE and a TRUNCATE are refused named="resend_seal_immutable", LIVE in db/apply_harness.py as spine_app and as the owner".
  - The harness has no TRUNCATE probe; the maker explains why: 0127's rows would refuse it under their own name.
  - `spine_app`'s DELETE is refused by privilege, not by the guard.
  - The new witness (`test_ac10_crash_replay`) carries the owner's TRUNCATE.
- **A5. "Exact" covers only the two restored witnesses.**
  - The new `test_a_REFUSED_row_…` asserts `refused >= 2`, not an exact count.
  - The baselines are `reconcile_ambiguous` calls, which act on the campus's leftover rows rather than only counting them. Interference turns the exact assertions red, never green, so this is fragility, not a false pass.
- **A6. Round 3's own count is not stated.** Part 1 adds the map to the round-1 and round-2 counts under its definition, but part 2's "no other existing checker moved in round 3" leaves out round 3's own change to `ARCHITECTURE_MAP.md` (+2/−2, read by `test_archmap.py`). Under the register's definition, round 3 touched three existing files: `test_migrations.py`, `apply_harness.py` and the map.

## Could not verify

- Door 5074's round-3 verdict.
- A TRUNCATE with 0127's emergency-handoff rows staged (the wrong-name path). I read it from the code; I did not measure it.
- Whether any deployment makes the table owner a non-superuser (A2's reach).
- Modules outside my list, which I did not run: journeys 3 and 4, `test_console_lexicon`, `test_workorder`, `test_governed_handoff_races`, `test_cascade_wire`, `test_tenancy_guard`, and the web vitest suite.
- Existing tests that delete every staged row (`test_console_quarantine.py:155,180`, `test_damper.py:70`) would now be refused if a resend seal were staged in their database. By reading, none of them reaches a resend.
- The maker's item-2 and item-3 sabotages. I did not re-run them; I re-did item 1's in the database.
- Remote refs: the hardener measurement covers local refs only, with no fetch.
- CI's Python 3.12. Every run here used local `python3` 3.14.3.

SAFE
