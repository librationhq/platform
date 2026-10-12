*Saved verbatim by the orchestrating hand from maker 5100's SubagentHandback message (M-STAGING-1: investigator 5099's shape (a) — every staged row kept by the schema — plus the record (d), on `claude/staging1-5100` at `f4d04d383` off main; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 14:13 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5100 — STAGING-1, shape (a) plus the record (d). Every staged row is now kept by the schema. Report only; the harness refuses report files, so this text is the report.

**Identity and the frame I worked in**
- I am Claude Opus 5.5. The commit trailers are the hand's attribution, as briefed: `Co-Authored-By: Claude Fable 5.1` and the session line.
- Clock: the local machine clock (IST), read with `date`. Start 13:09:51 IST (07:39:51 UTC); close 14:11:30 IST.
- Cliff and tier, declared before editing: cliff (5), proof-log integrity, and cliff (7), migrations. Tier T3, gated lane.
- Pins verified in the worktree:
  - `CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"`
  - `shasum -a 256 1_Vision.md` gave `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21`

## 1. State at start and at close

**The hand's tree H**
- At start and at close, HEAD was `a2eed0dfb42a3416b5ef437168285d245d555c81`, equal to `main`.
- Porcelain was the hand's five entries, unchanged both times: ` M session/HANDOFF_LOG.md`, `?? exchange/FLOOR-ENUMERATIONS.md`, `?? exchange/RULINGS_2026-10-11.md`, `?? exchange/digests/cost-ledger-2026-10-11.md`, `?? exchange/session-2026-10-11-claude/`.
- I wrote nothing in H. I used `git -C "<H>"` only to:
  - add the worktree (its registration lives in the common git directory, not in H's files);
  - run read-only `show`/`diff` of `f2ae64dbd` and `0a8bbce92`.
- I read H's untracked files `exchange/session-2026-10-11-claude/INV-STAGING-1-5099.md`, `FOUNDER-BATCH-2026-10-11.md` (item 52) and `exchange/RULINGS_2026-10-11.md` (ruling 235).

**My worktree**
- `/Users/deepankerseth/Work/.libration-platform-worktrees/staging1-5100`, branch `claude/staging1-5100`.
- Start: HEAD `a2eed0dfb`, porcelain 0 lines.
- Close: HEAD `f4d04d3832b16cbca1bb6734550864b4c1925d2f`, porcelain 0 lines.

**Containers**
- At start: 5074, 5075 and 5041 were up; 1019 and 732 had exited. None was mine.
- Mine were `spine-intake-test-pg-5100` (through `db_util`) and `spine-scratch-pg-5100` (the harness, with `h.CONTAINER` set by the `-c` form other makers used). Each removed itself (`stop_db`, the harness's `finally`).
- At close, `docker ps -a | grep -c 5100` gave `0`. I touched no other container.

**Push: nothing.** The brief narrows the standing rule. No `gh`, no fetch, no agent spawned.

## 2. Commits, oldest first, all on `a2eed0dfb`

1. `2f90f0999` — **the witness**, new `packages/spine/tests/test_staging_kept.py` (6 tests). It runs as `spine_app` with a tenant set and as the owner, on an ordinary staged row and on a 0127-guarded row seated the lawful way (0127's own trigger on an artifact INSERT). It asserts:
   - every rewrite of literal, payload body, payload `_actor`, card_id, created_at, staging_seq and staging_id is refused by name, unfolded and folded;
   - the flip false → true is admitted, and the flip back is refused;
   - a flip with a respelled number beside it (`1.0` → `1.00`) is refused;
   - the owner's DELETE is refused by name; `spine_app`'s is refused by privilege, 42501;
   - the owner's TRUNCATE is refused by name with no rows staged and with one; `spine_app`'s is refused by privilege, 42501;
   - 0127's refusals keep 0127's name, `eh_proof_immutable`;
   - a lawful INSERT is admitted, and `fold_staging` run as `spine_app` returns `{'sealed': 1, 'quarantined': 1}`, exercising both of `fold.py`'s flips.
2. `a6ca72fe4` — **migration** `db/migrations/0131_a_staged_event_is_kept.sql`:
   - one function, `spine.a_staged_event_is_kept()`;
   - `staging_rows_are_kept`, BEFORE UPDATE OR DELETE, per row, ENABLE ALWAYS;
   - `staging_never_truncated`, BEFORE TRUNCATE, per statement, ENABLE ALWAYS;
   - UPDATE is admitted only for `folded` false → true with `(to_jsonb(OLD)-'folded')::text = (to_jsonb(NEW)-'folded')::text`;
   - every other UPDATE (a no-op included), every DELETE and every TRUNCATE is refused unconditionally, with ERRCODE 23514 and `CONSTRAINT = TG_NAME`.
3. `8313f1f98` — **checker, the anchor.** In `test_migrations.py` the ALWAYS anchor moves 106 → 108, dated in its 3 places. `ALLOWED_WEAKENINGS` gains `"0131": []` with an authorization comment in 0034's shape.
4. `a407bf57e` — **checker, the harness.** `db/apply_harness.py` gains `probe_0131_staged_event_is_kept()`, called before `probe_0127_governed_handoff()`. The 0131 comment cites the live `named=` probes.
5. `eaf45f0a0` — **checker, the immutability census.** `test_schema_immutability.py` gains a third tuple, `_KEPT_STAGED_FNS`, and one test: the class pinned by name, then UPDATE, DELETE and TRUNCATE refused by name as the owner, in ordinary and in replica mode.
6. `5bbe1a0b8` — **the seven test cleanup sites**, re-shaped (section 4).
7. `3ba5bdb15` — **`ARCHITECTURE_MAP.md` regenerated** (+5 −3).
8. `ac65f5420` — **register entry "32 (provisional)"** in `exchange/CHECKER_CHANGES.md`. It carries the record (d), the dated corrections for 5099's F6, and the canon sentence named for you.
9. `38953d2e0` — **correction** to the 0131 header and the register entry: the provisional number reddens three contiguity checks, not one (section 6). The SQL is unchanged. Whitespace-normalised and comment-stripped, the two SQL texts are equal (`True`), and every changed line is a comment.
10. `f4d04d383` — the register's revert sentence now names the commits after `ac65f5420` by their range.

## 3. Every red and green, verbatim

**Item 1 — the witness on main's schema** (at `2f90f0999`, no 0131)
- `Ran 6 tests in 17.522s` / `FAILED (failures=34)`. Every failure was `AssertionError: Error not raised : ADMITTED: …`:

  | statement | failures |
  |---|---|
  | `UPDATE … SET card_id = gen_random_uuid()` | 4 |
  | `UPDATE … SET created_at = '2020-01-01T00:00:00Z'` | 4 |
  | `UPDATE … SET literal = 'notice.approved'` | 4 |
  | `UPDATE … SET payload = jsonb_set(payload, '{_actor,ref}', …)` | 4 |
  | `UPDATE … SET payload = jsonb_set(payload, '{notice_id}', …)` | 4 |
  | `UPDATE … SET staging_id = gen_random_uuid()` | 4 |
  | `UPDATE … SET staging_seq = staging_seq + 1` | 4 |
  | `UPDATE … SET folded = false` | 2 |
  | `DELETE FROM spine.event_staging …` | 2 |
  | `TRUNCATE spine.event_staging` | 2 |

- The 0127-names leg and the fold leg were green on main, as designed: they guard against over-reach.
- **One fixture defect of mine, cured before commit.** The first red run had 35 failures. One was `(role='spine_app', column='staging_seq')` on the 0127 row: 5099's rewrite `staging_seq = 1` was a no-op on the first row a fresh database stages, and 0127 admits a no-op. The rewrite is now `staging_seq + 1`.
- At `a6ca72fe4`, with 0131: `Ran 6 tests in 17.407s` / `OK`.

**Item 3 — the anchor**
- Before (0131 present, anchor unmoved): `Ran 10 tests in 0.448s` / `FAILED (failures=2)`. The two failures:
  - `AssertionError: 108 != 106 : the ENABLE ALWAYS TRIGGER anchor moved. Re-measure it here AND in the docstring above (and in `_WEAKENING`'s note) — a count that lives only in prose is one nobody recomputes`
  - L3: `Lists differ: [… 128, 131] != [… 128, 129]`
- Re-counted with the test's own `strip_comments` and regex:
  - ALWAYS: 129 migrations give 108; without 0131, 106; 0131 alone, 2.
  - RLS: 64 / 64 / 0.
  - `_WEAKENING.findall` over 0131 gives `[]`.
- After: `FAILED (failures=1)`, L3 only.
- `_authorization_comments()['0131']` returns a 19-line block that cites both `named="staging_rows_are_kept"` and `named="staging_never_truncated"`.

**Item 4 — the harness**
- The tip's harness over main's schema (a `db/` export without 0131, container `spine-scratch-pg-5100`): exit 1, `✗ expected refusal but succeeded (as spine_app):` at the first new probe, after 128 applied migrations.
- At the final tip: exit 0, 129 applied, `• applied 0131_a_staged_event_is_kept.sql · sha reconciled 300e0cfb3d23…`, the 0131 line printed, then `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.

**Item 5 — the immutability census**
- Without 0131 (an export): `Ran 6 tests in 18.115s` / `FAILED (failures=1)`, `AssertionError: Lists differ: [] != ['spine.event_staging']`.
- At the final tip: `Ran 6 tests in 18.944s` / `OK`.

**Item 6 — the six modules.** Red under 0131 before the re-shape; each red was `psycopg.errors.CheckViolation: staging_rows_are_kept: a staged event is kept as it was staged — never rewritten, deleted or truncated; the one write it admits is the fold's flip of folded from false to true`. Green after; tip runs at `ac65f5420`.

| module | red | green at tip |
|---|---|---|
| test_console | Ran 54, FAILED (errors=1) | Ran 54 in 17.956s, OK |
| test_console_quarantine | Ran 25, FAILED (errors=25) | Ran 25 in 20.773s, OK |
| test_damper | Ran 57, FAILED (errors=54) | Ran 57 in 21.900s, OK |
| test_human_act_actor | Ran 10, FAILED (errors=9) | Ran 10 in 17.702s, OK |
| test_drain_worker | Ran 14, FAILED (errors=13) | Ran 14 in 20.084s, OK |
| test_api | Ran 23, FAILED (errors=19) | Ran 23 in 37.060s, OK |

**Sabotages of 0131** (scratch exports; each turns a witness red)

| sabotage | module | result |
|---|---|---|
| S1 jsonb `=` instead of text | test_staging_kept | FAILED (failures=2) — the respelling, both roles |
| S2 row trigger renamed to sort before 0127's | test_staging_kept | FAILED (failures=47), including every 0127 rewrite refused under the wrong name |
| S3 TRUNCATE refused only while rows are staged | test_staging_kept | FAILED (failures=1) — `staged=0` |
| S4 any change of `folded` admitted | test_staging_kept | FAILED (failures=2) — the un-flip |
| S5 `ENABLE` instead of `ENABLE ALWAYS` | test_schema_immutability | FAILED (failures=2) — the ALWAYS census and the replica leg |
| S6 folded rows left writable | test_staging_kept | FAILED (failures=16) |

**The RUNS list**
- Runs at `ac65f5420`. Its packages, db, tools and verifier trees equal `5bbe1a0b8`'s, and its 0131 SQL equals the final tip's; only comment lines differ.
  - `test_governed_handoff`: `Ran 91 tests in 630.227s` / `OK`
  - `test_rls_probe`: `Ran 5 tests in 19.644s` / `OK`
  - `test_tenancy_guard`: `Ran 11 tests in 20.679s` / `OK`
  - `test_suite_integrity`: `Ran 6 tests in 37.673s` / `OK`
  - `test_stranger`: `Ran 34 tests in 4.729s` / `OK`
  - journey 1: `Ran 1 test in 24.137s` / `OK`
  - journey 2: `Ran 1 test in 23.559s` / `OK`
  - journey 3: `Ran 1 test in 31.483s` / `OK`
  - **journey 4: `Ran 1 test in 27.630s` / `FAILED (errors=1)`, `ValueError: migration versions must be contiguous from 0001` (`infra/migrate.py:144`)**
  - journey 5: `Ran 1 test in 26.224s` / `OK`
  - `test_living_loop`: `Ran 20 tests in 37.785s` / `OK`
  - **`test_migration_release` (I added it after journey 4's red): `Ran 18 tests in 35.555s` / `FAILED (failures=1)`, `AssertionError: 1 != 0 : migrate: REFUSED: migration versions must be contiguous from 0001`**
- Runs at the final tip `f4d04d383`:
  - `test_migrations`: `Ran 10 tests in 0.436s` / `FAILED (failures=1)`, L3 only
  - `test_staging_kept`: `Ran 6 tests in 17.727s` / `OK`
  - `test_schema_immutability`: `Ran 6 tests in 18.944s` / `OK`
  - `test_fictional_register`: `Ran 13 tests in 12.401s` / `OK`
  - `tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0
  - the apply harness: GREEN, as in item 4
- **Renumber control.** On scratch copies of the tip with 0131 renamed 0129 (the file name and its `INSERT INTO spine.schema_migrations` version string):
  - `test_migrations`: `Ran 10 tests in 0.434s` / `OK`
  - journey 4: `Ran 1 test in 29.222s` / `OK` (the import path was confirmed to be the copy)
  - `test_migration_release`: `Ran 18 tests in 44.883s` / `OK`
- **Person-data guard** (`packages/spine/pii.py`'s `non_fictional_pii`) over every added line of `a2eed0dfb..HEAD`, one `git diff --no-renames --text` per path: `paths=13 added_lines=688 hits=0`. Control: a look-alike domain is flagged `['email']`.
- **Ruling 123:** `git diff --name-only a2eed0dfb..HEAD` gives 13 files; its intersection with the 14 files in `tools/stranger_sources.json` is `[]`. `stranger.check_source()` returned: `check_source: PASS`.

## 4. Numstat at the tip

13 files, +688 −22. Line count and sha256 (first 16 hex) per file.

| file | +/− | lines | sha256/16 |
|---|---|---|---|
| ARCHITECTURE_MAP.md | +5 −3 | 1620 | 29d98f5dd0728d5a |
| db/apply_harness.py | +62 −0 | 2660 | 21bf000d766ec794 |
| db/migrations/0131_a_staged_event_is_kept.sql | +140 −0 | 140 | 300e0cfb3d236065 |
| exchange/CHECKER_CHANGES.md | +32 −0 | 757 | bcfe77e69aa96a80 |
| packages/spine/tests/test_api.py | +7 −2 | 660 | 0510cbc6391d13e9 |
| packages/spine/tests/test_console.py | +19 −7 | 2343 | efae819c0de88139 |
| packages/spine/tests/test_console_quarantine.py | +8 −2 | 1264 | 63b1fe3f88c70a0a |
| packages/spine/tests/test_damper.py | +11 −2 | 2212 | 340894fc3a90d90c |
| packages/spine/tests/test_drain_worker.py | +5 −2 | 473 | e506ffe3efc33723 |
| packages/spine/tests/test_human_act_actor.py | +8 −3 | 1058 | b24f029838957c55 |
| packages/spine/tests/test_migrations.py | +36 −1 | 2003 | 95a6fc6a21fe0a25 |
| packages/spine/tests/test_schema_immutability.py | +68 −0 | 580 | 73704622eb9d097e |
| packages/spine/tests/test_staging_kept.py | +287 −0 | 287 | f2e44fc7c3a6b526 |

**Assertion counts.** I counted every call to `assert*` or `fail` with Python's syntax-tree parser, at `a2eed0dfb` and at `5bbe1a0b8`. The output files are identical, including the count of each assertion kind per module.

| module | assertions | tests |
|---|---|---|
| test_console | 171 | 54 |
| test_console_quarantine | 119 | 25 |
| test_damper | 162 | 57 |
| test_human_act_actor | 44 | 10 |
| test_drain_worker | 30 | 14 |
| test_api | 86 | 23 |

No removed line is an assertion. Two queries now read a different set of rows, and the doors should read them:
- `test_damper`'s provenance read takes rows with `staging_seq >` a mark taken before its drain. This is the clean slate `setUp` used to give it.
- `test_console`'s banner legs read a campus the test owns, with a tripwire card seeded ahead of the degraded one, instead of the shared T1.

The other sites:
- `test_console_quarantine`: the staging DELETE is dropped in `setUp` and in `_the_window_rolls`.
- `test_human_act_actor`: leftovers are folded by `fold_staging` (the fold's own write) instead of deleted.
- `test_drain_worker` and `test_api`: `event_staging` is dropped from the cleanup tuple.

No site uses `DISABLE TRIGGER`.

## 5. What the brief asked that I did not do, or did differently

1. **The provisional number 0131 leaves three checks red at the tip.** I kept 0131 as the brief instructs. Three contiguity checks are red as a result: L3; `infra/migrate.py`'s `capture`, which reddens **journey 4** (a bound file, unchanged); and `test_migration_release`. All three are green when renumbered (section 3). So the brief's expectation that `test_migrations` and journeys 1–5 are green at the tip is not met on this branch. The landing must renumber to the next free number on `main`, or land after both siblings.
   - My first search for gap checks used "gapless" and "gaps" and missed "contiguous". The 0131 header and register entry first named only L3. Both are corrected in `38953d2e0`. The earlier commit messages `a6ca72fe4` and `8313f1f98` still say only L3 and stand as written.
2. **"The fold still folding" in the harness.** The harness has no dependencies, and the fold is Python. The harness probe drives the fold's one statement byte for byte; the full fold runs in the suite (the witness's fold leg, the journeys, the living loop).
3. **The 0127-guarded row is refused under 0127's names, not mine.** That is the ordering requirement working, and it is what the witness asserts.
4. **`spine_app`'s DELETE and TRUNCATE die by privilege (42501) before any trigger fires.** So my trigger names are witnessed for the owner only on those two statements.
5. **The allowlist has an entry after all.** The brief said none is needed unless the bytes say otherwise; the bytes show no weakening. I still added `"0131": []`, the corpus's empty-allowance shape (0034–0044), so the authorization comment that `_authorization_comments()` reads exists.
6. **Item 52, decision 3, is answered for TRUNCATE only.** The TRUNCATE branch reads no table, so it needs no definer. The row branches read only OLD and NEW, so RLS cannot blind them; that is by reading. A non-superuser owner was not measured. `DISABLE TRIGGER` by any table owner stays open.
7. **`test_criteria_expand.py:505-523`'s assertion message** ("six test modules DELETE from it") is now historical. I left it unchanged and named it in the register entry.
8. **`ARCHITECTURE.md` §5.7** is root canon, so I did not edit it. Its sentence "on the sealed store: INSERT-only by privilege + trigger guard" is named for you in the entry.

## 6. Ceilings left as `ponytail:` lines in 0131's header

- **The hide.** A writer's own `folded` flip before the fold is admitted. Upgrade: an `events.staging_id` link, and the flip admitted only when an events row or a quarantine row names the staging row (a later unit).
- **A forged or backdated INSERT.** Upgrade: check the producer's attribution at the boundary that stages the row.
- **`spine_app`'s direct INSERT into `spine.events` and UPDATE of `chain_state`** (5099's row 47). Upgrade: shape (b wide), item 52 decision 2 — yours.
- **The owner's `DISABLE TRIGGER` and a superuser.** Upgrade: Q-7's posture, item 52 decision 3.

The test module carries a `ponytail:` line for the hide and points to the header for the rest. `staging_quarantine` (5099's F5) is not covered by this unit; the register entry names it.

## 7. Slips, disclosed

- Two `cd` in command chains, both read-only and in my own worktree:
  - `cd <W> && python3 -P -m unittest …`. It failed anyway: `-P` dropped the working directory from the import path. Every later run used `PYTHONPATH=<W>`.
  - `cd /tmp 2>/dev/null; for …`, a grep loop.
- Scratch is kept under `scratchpad/5100/`: `astcount.py`, `sabotage.py`, `piiscan.py`, and every capture (`w1-*`, `red-*`, `green-*`, `tip-*`, `final-*`, `renum-*`, `sabotage-results.txt`, `pii.txt`). The exports are deleted.

## 8. Revert, newest first

Unpushed and unlanded:

`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/staging1-5100 revert f4d04d383 38953d2e0 ac65f5420 3ba5bdb15 5bbe1a0b8 eaf45f0a0 a407bf57e 8313f1f98 a6ca72fe4 2f90f0999`

Reverting 0131 alone re-reddens the witness and the immutability leg. Reverting one cleanup alone while 0131 stands re-reddens that module. No data moves.

## 9. Branch

`claude/staging1-5100` at `f4d04d3832b16cbca1bb6734550864b4c1925d2f`, local, not pushed. Doors owed: one ordinary door and one 64(b) bypass door. Neither has run.
