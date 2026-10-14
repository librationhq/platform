*Saved verbatim by the orchestrating hand from worker 5075's round-2 SubagentHandback message (DOOR-AC10-b round 2, the ruling-64(b) and ruling-123 door over AC-10's round 2, 09c46cbf5..e4717859e on claude/ac10-crash-5021; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:25 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5075, round 2: the bypass door (ruling 64(b)) and the ruling-123 door over AC-10's round-2 delta `09c46cbf5..e4717859e`, twelve commits, on `claude/ac10-crash-5021`. Report-only.

**What I measured first.** I read the clock with `date`: 07:03:21 IST at the start, 07:23:37 IST at the close.
- W HEAD was `e4717859eeee00cab91056e54fe09b6b28525ae9`. `status --porcelain --ignored | wc -l` gave `0`.
- H showed the hand's five dirty entries, unchanged. Containers named 5075: `0`.
- I read the maker's round-2 report in full, and my round-1 report.
- I exported `e4717859e` and `09c46cbf5` with `git archive … ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`. The walled-name count was `0` for each. I opened no walled path.
- **A slip, disclosed:** one read-only shell call put a `cd /tmp` in a command chain. It was a `grep -c` loop over absolute paths in my export and had no effect anywhere, but the brief forbids it.

## Item 1 — checkers touched; the assertion multiset base → tip

`git diff --name-status 09c46cbf5..e4717859e -- packages/spine/tests evals tools db/apply_harness.py web/src .github` lists ten modified files (M): `db/apply_harness.py`, `delivery_receipt_model.py`, `test_ac10_crash_replay.py`, `test_delivery_receipt_matrix.py`, journeys 3 and 4, `test_migrations.py`, `test_send_worker.py`, `tools/stranger_sources.json`, `web/src/console/lexicon.ts`. `design/console/DESIGN.md`, which the lexicon guard reads, sits outside that pathspec.

The maker's count holds. It counts ten existing files that a checker is or reads:
- seven checkers: test_migrations, the model, the matrix, journeys 3 and 4, test_send_worker, apply_harness;
- three files a checker reads: stranger_sources.json, lexicon.ts, DESIGN.md.

`test_ac10_crash_replay.py` is new in this unit.

The AST walk is the same as in round 1:

| module | tests | calls | helpers | markers | only at base → only at tip |
|---|---|---|---|---|---|
| test_migrations | 10→10 | 34→34 | 0→0 | 0→0 | the anchor `106` becomes `107` in `test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING`; data: the `"0129"` key and a new `KNOWN_WIDENINGS` row |
| test_delivery_receipt_matrix | 16→16 | 64→64 | 137→137 | 0→0 | none (2 comment lines) |
| delivery_receipt_model (data) | — | — | — | — | gains `CHANNEL_EDGES`, and `store_move` gains one refusal branch. This narrows: two more pair cells are refused |
| journey 3 | 1→1 | 57→58 | 15→15 | 0→0 | added only: `assertEqual(cur.fetchone()[0], 1, 'Tam was sent again inside the window')`; nothing removed |
| journey 4 | 1→1 | 80→80 | 44→44 | 0→0 | none (docstring correction only) |
| test_send_worker | 20→20 | 83→83 | 29→29 | 0→0 | none (docstring only) |
| test_ac10_crash_replay (new in this unit) | 9→14 | 25→55 | 27→56 | 0→0 | two removed and replaced; see A3 |

No marker was added anywhere. Every change to an existing checker is quoted before and after in entry 32's round-2 section (CHECKER_CHANGES.md:752–758), with its refusal recorded first. I reproduced the test_migrations refusals by running round 1's `test_migrations.py` over round 2's migrations: `AssertionError: 107 != 106 : the ENABLE ALWAYS TRIGGER anchor moved…`; `the widening SET moved` (`('0129', 'spine.restore_reach_tasks.reason', '0094', ('outcome_unknown',))`); and `Lists differ: ['CREATE OR REPLACE FUNCTION', 'DROP CONSTRAINT'] != ['CREATE OR REPLACE FUNCTION']`, giving `Ran 10 tests in 0.467s` / `FAILED (failures=3)`. I then restored the file (`cmp` 0).

## Item 2 — ruling 123, twice

- **Journey 4** (`e67c26d64`).
  - The tip file's sha256 is `32dd9a5c376c0f2428b89f910a2443a2468dff091ba8c5e45f54d1f7c25425fe`, equal to the contract. The base's is `0856af7b…6618`.
  - With only that digest reverted in a copy, `check_source` raised `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_4_maintainer_recovers.py`, exit 1.
  - The maker's refusal clock is 2026-10-12T00:46:06Z; the commit is dated 06:17:00+05:30 (00:47:00Z), so the refusal came first.
  - The assertions are AST-identical, so they are at least as strong. The change is one dated correction in the docstring, and it is accurate against the tip's code.
- **Journey 3** (`de6b94150`).
  - The tip's sha256 is `b16876069b4119d79917c90cee153d2e0a190d27ff29ba9fb41bb306fbdb4adb`, equal to the contract. The base's is `7c60ec26…40b5`.
  - With only that digest reverted, `check_source` raised `Refused: … test_journey_3_recipient_guided.py`, exit 1.
  - The clock is 00:51:23Z and the commit 06:22:18+05:30 (00:52:18Z).
  - It is strictly stronger: ⑤ gains the `attempt_count == 1` pin and nothing is removed. The re-sabotage record is now in the docstring.
- With the tip contract, `check_source` printed `PASS`, exit 0. `stranger.py`, `required_ids` and the coverage set are unchanged. No other bound file moved: the numstat touches only journeys 3 and 4 among the 15 bound files.
- Ruling 123's other conditions are met: entry 32 item 6, a revert path, and a `Digest:` line naming both re-bindings. The ordinary door's signature on these bytes is beyond what I can verify.

## Item 3 — `test_migrations`

- Using the export's own `_WEAKENING.findall(strip_comments(0129))` gives `['CREATE OR REPLACE FUNCTION', 'DROP CONSTRAINT']`, which equals the key. The new `CREATE FUNCTION`, the `CREATE TRIGGER` and the `ENABLE ALWAYS TRIGGER` are not flagged shapes, so nothing wider is admitted.
- The `KNOWN_WIDENINGS` row `('0129', 'spine.restore_reach_tasks.reason', '0094', ('outcome_unknown',))` is not an allowance. The L7 test measures the widening and compares the whole set, so the row records exactly the measured widening.
- **The anchor.** Measured over 129 migrations it is `107`, and 0129 carries exactly 1. It is dated in all three places: the `_WEAKENING` note, the test's docstring, and the comment above the assertion.
- **The tripwire is untouched.** By `ast.unparse`, these are equal at base and tip: `test_counting_tripwire_no_invisible_shapes`, `_ANY_CREATE`, `_SELECT_INTO`, `_CREATE`, `_WEAKENING`, `MIGRATION_ZERO`, the L6, L7, gapless and cited-probe tests. 0129 has 0 `SELECT … INTO` hits and 0 CREATE TABLE shapes.
- **The HARDENER-1 collision, for the integrator.** `claude/hardener1-5081` (at `0a8bbce92`) carries `0129_the_hardener_names_its_catalogs.sql` with the anchor at `107` and the key `"0129": ["CREATE OR REPLACE FUNCTION"]`.
  - That key is what I measured. It is identical to AC-10's round-1 key, **not** to its round-2 key. Under AC-10's round-2 key the hardener's file is refused loudly: `['CREATE OR REPLACE FUNCTION']` against the two-shape list.
  - **Whichever of the two lands second renumbers to 0130, re-keys `ALLOWED_WEAKENINGS` (and, for AC-10, its `KNOWN_WIDENINGS` row and `'0129'` version insert), and moves the anchor to 108**, re-measured (door 5086's A1).
  - On local refs, six more branch heads also move the anchor from 106 to 107: ac16-shield-5007, fd1c-python-4855, -4908 and -4937, j2-render-token-4944, th1-whole-chain-build-4823 and wire-twilio-4979. Each landing after the first has to re-measure.
  - Across local refs there are now 14 distinct `0129_*.sql` names. Every one except AC-10's is refused loudly under its key.

## Item 4 — the lexicon guard and DESIGN.md

- `lexicon.ts` adds `'reason:outcome_unknown': null`, with the DRAFT sentence in a comment.
- I recounted with the guard's own functions (`parse_lexicon`, `registry_words`, `event_literals`, `the_domain`):
  - BASE: domain 118, events 93, sizes `{notice_state 9, urgency 4, delivery 9, channel 5, reason 3}`, all 123, unmapped 92.
  - TIP: domain **119**, reason **4**, all **124**, unmapped **93**.
  - The A20 anchors are present at both. The A35 list equals the unmapped set at both, and `reason:outcome_unknown` is listed at the tip.
- I reproduced the refusal with base `lexicon.ts` and base `DESIGN.md` over the tip schema: `AssertionError: Lists differ: [] != ['reason:outcome_unknown']` and `Missing anchor: 'TOTAL over 119 words'`, giving `Ran 17 tests in 0.525s` / `FAILED (failures=2)`. Restored (`cmp` 0).

## Item 5 — the trigger that stages the seal (`60f34bc55`)

- **Other SQL writers of `spine.event_staging`.** 0127 has four trigger functions that do it (`eh_artifact_record`, `eh_revocation_record`, `eh_stage_capture`, `eh_attempt_mirrors`). They are the precedent, and their literals are protected by 0127's `eh_staging_guard`: no DELETE, and no UPDATE except `folded`. 0129's seal has no such guard.
- **What the seal carries.** It holds `_actor` `{type: system_job, ref: spine.an_ambiguous_send_is_resent_once}` and `attempt = OLD.attempt_count + 1`, and it drops round 1's `window_minutes`, which nothing reads.
  - The function is not SECURITY DEFINER (`prosecdef` False), so it runs as the writer.
  - The fold admits it: `_actor` is exactly `{type, ref}` (fold.py), `system_job` is in the CHECK in 0002, the literal is not in the human-act set, and it is registered in 0002:69.
  - The folded result rests on the maker's beat witness (`quarantined 0`, two seals in `spine.events`).
- **Live probe.** Fresh tip database, `SET CONSTRAINTS ALL IMMEDIATE`, every write rolled back; the row read `('outcome_ambiguous', 0)` afterwards and 0 seals remained.
  - `spine_app` INSERT/UPDATE/DELETE on `spine.event_staging`: `(True, True, False)`.
  - `spine.events` is insert-only by `events_insert_only` (0002:141–153), so a folded seal is permanent.
  - A plain resend, drive, loss and second resend is **REFUSED** "already resent on ambiguity once", for both roles.
  - **The same chain with the staged seal's `literal` rewritten to `delivery.state_changed`, or its `delivery_id` rewritten, is ADMITTED `[1, 1, 1, 1, 1]` for `spine_app` and for the owner.** That is one resend left unsealed and a second resend admitted.
  - Owner DELETE of the staged seal, then the second resend: **ADMITTED**. `spine_app` DELETE: `InsufficientPrivilege`.
- **The named ceiling (the owner's DELETE) was only stated.** No test and no harness probe exercises it; this probe is its first witness. The UPDATE path is not named at all (B1).

## Item 6 — apply-harness probes (`3dc0aec96`)

- I read them. Every probe runs as `spine_app`, and each `named=` matches the mechanism that refuses:
  - the swapped reconcile pair and the `→ carrier_delivered` control: `no such edge`, the edge sentence of `delivery_moves_are_lawful`;
  - the resend under an `approved` notice: `may still be served`, the trigger's notice sentence;
  - the second resend: `already resent on ambiguity once`, the trigger's once sentence;
  - a lawful resend stages exactly `1` seal.
- The order is not as the comment says (A4): the "may still be served" refusal runs before the lawful resend under a live notice.
- **I ran it once from the export**, through a wrapper that changes only `CONTAINER` to `spine-scratch-pg-5075`. The harness hard-codes `spine-scratch-pg` and `rm -f`s that name. Result: exit 0, `• applied 0129_an_ambiguous_send_reconciles_or_resends.sql · sha reconciled 6304f2d35b3e…`, both 0129 probe lines printed, and `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`. Containers named 5075 afterwards: 0.

## Item 7 — entry 32's extension

- **The count is defined** (:749), and it matches item 1.
- **The `Digest:` line is present** (:761).
- **Both doors are quoted by the hand's saved paths, and the quotes are exact.** `H/exchange/session-2026-10-11-claude/floors/DOOR-AC10-a-5074.md:5` reads "**Verdict: REFUSED, on one blocking finding.**". `DOOR-AC10-b-5075.md` ends "NO" / "SAFE" and carries `**None.**` under BLOCKING.
- **The revert.** The register's literal line (:760) stops at `98e8d5970`. It names `8384c370b` only as "the commit carrying this section", and :763 adds `c090188ef` and `e4717859e` in words. The full literal line is in the maker's report, and it **matches** `git log --format=%h a2eed0dfb..e4717859e` (`diff` empty).

## Item 8 — modules, one per call, from the export

All runs used worker 5075.

| module | result | exit |
|---|---|---|
| test_migrations | `Ran 10 tests in 0.440s` / `OK` | 0 |
| test_schema_immutability | `Ran 5 tests in 18.622s` / `OK` | 0 |
| test_console_lexicon | `Ran 17 tests in 0.444s` / `OK` | 0 |
| test_journey_3_recipient_guided | `Ran 1 test in 31.523s` / `OK` | 0 |
| test_journey_4_maintainer_recovers | `Ran 1 test in 28.860s` / `OK` | 0 |
| test_suite_integrity | `Ran 6 tests in 43.505s` / `OK` | 0 |
| test_stranger, from an indexed copy (`git init` + `add -A`; 1757 files, equal to the tip tree outside the walls) | `Ran 34 tests in 5.200s` / `OK` | 0 |

- `archmap --check`: byte-equal, exit 0.
- Person-data guard (check 5's logic with the export's `pii.py`): `clean over 2036 added line(s) in 19 file(s)` over `a2eed0dfb..e4717859e`, and `clean over 942 added line(s) in 18 file(s)` over the round-2 delta.

## Item 9 — close

- W HEAD is `e4717859e…`; porcelain plus ignored gives `0`.
- H is unchanged; containers named 5075: `0`.
- All exports, copies and tarballs are deleted. Only scripts and captures remain in `…/scratchpad/5075/`.

## RULING 123

Journey 4 re-binding (`e67c26d64`, `0856af7b…` → `32dd9a5c…`): **NO**
Journey 3 re-binding (`de6b94150`, `7c60ec26…` → `b1687606…`): **NO**

## BLOCKING

**B1. The resend guarantees 0129 claims for `spine_app` have an undisclosed bypass through `spine.event_staging`. Measured: `spine_app` can resend a row twice, the first time unsealed.** The claims, in three places plus the founder's digest:
- 0129's header: "HELD BY THE SCHEMA, for the owner and `spine_app` alike: at most one resend per row, ever; … every resend carries its `delivery.resent_on_ambiguity`". Its ceilings name only "The owner can DELETE an unfolded staged seal (0116 grants `spine_app` no DELETE)".
- The allowlist comment: "the once-bound, the live notice, the seal and the rung are the schema's for every writer".
- Entry 32 (CHECKER_CHANGES.md:750): "HELD BY 0129, for the owner and `spine_app` alike …", with "CEILINGS: … the owner can delete an unfolded staged seal". The `Digest:` line (:761) carries "the two schema-held guarantees" to the founder.

What I measured (item 5): `spine_app` holds UPDATE on `spine.event_staging` (`True`), and `eh_staging_guard` protects only the emergency-handoff literals. In one transaction, a `spine_app` writer that resends, rewrites the staged seal's `literal` (or its `delivery_id`), drives and loses the row, then resends it again is **admitted** at every step. The owner gets the same result, and also by DELETE.

No witness in the branch covers this. `test_the_SCHEMA_holds_…` and the harness probe each test only an untampered double resend.

The cure is the orchestrator's to dispatch. Either:
- (a) **Close it, recommended.** Guard `delivery.resent_on_ambiguity` rows in `spine.event_staging` the way 0127 guards its own schema-staged seals: refuse DELETE, and refuse any UPDATE except `folded` going false → true. Add probes showing `spine_app` UPDATE and owner DELETE refused by name.
- (b) Correct the claim in all three places and the digest line: name `spine_app`'s UPDATE, and the owner's UPDATE and DELETE, of an unfolded staged seal as ceilings that reopen the bound and unseal the resend until the next fold.

Neither cure touches the bound journeys.

## Advisory

- **A1. Renumbering costs two re-bindings, and the header's rename list is short.** 0129's header lists what moves with the number but omits journey 4. Journey 4 is bound and now names 0129 once; journey 3 names it six times. A renumber at landing therefore forces two ruling-123 re-bindings.
  - It also touches: `apply_harness.py` (5 mentions), `send.py` (6), `restore_reach.py` (2), `test_migrations.py` (10, plus the anchor), the matrix (4), the model (2), `test_send_worker.py`, `test_ac10_crash_replay.py`, `lexicon.ts`, `DESIGN.md`, `PROVISIONAL_SETTINGS.md` and the map (1 each).
  - The HARDENER-1 rule is in item 3.
- **A2. A ceiling's consequence is understated. Read in the code, not run.**
  - A reset `attempt_count` (a named ceiling) or a stray staged seal makes the code try a resend that the trigger refuses with `RaiseException`.
  - `reconcile_ambiguous` catches only `EpochStale` (send.py:1937), so the tenant's whole reconcile loop aborts at that row on every beat.
  - `restore_reach._EXHAUSTED` keys on `attempt_count > 1`, so that person gets no task either.
  - Cure: count the trigger's refusal per row, and key exhaustion on the seal, or make `attempt_count` forward-only.
- **A3. Two assertions in the new harness were loosened without a quote** (the module is new on `main`, so ruling 64's register does not strictly require it).
  - The ended witness's `assertEqual((out['ended'], out['resent']), (2, 0), out)` became `assertEqual(out['resent'], 0, out)`. The `ended` classification is no longer counted, and no comment says why.
  - `(again['exhausted'], again['resent']) == (2, 0)` became `exhausted >= 2`, plus `resent == 0`, plus this notice's own rows. A comment gives the shared-campus reason, and the per-row assertion compensates.
- **A4. The harness comment says "each lawful move proven first".** For the resend, the `approved`-notice refusal runs before the lawful live-notice resend. Discrimination holds because both run in one harness, but the comment overstates the order.
- **A5. The register should carry the literal revert line itself**, newest first through `e4717859e`. Today the full line lives only in the maker's saved report, which is on no ref.

## Could not verify

- Door 5074's round-2 verdict on these bytes, which is ruling 123's ordinary-door condition.
- Modules outside my list, which I did not run: `test_ac10_crash_replay` (the floor's 1,000 trials and the beat witness folding the schema-staged seal with `quarantined 0`), `test_delivery_receipt_matrix` after `CHANNEL_EDGES`, `test_restore_reach`, `test_send_worker`, `test_tenancy_guard`, `test_governed_handoff_races`, and the vitest web suite after the `lexicon.ts` change.
- The other readers of DESIGN.md (`test_console_design`, `_panel_sentences`, `_notices`, `_ledger`, `test_landing_control`) were not run. grep finds no pin on the changed numbers.
- The refusal clocks are the maker's. I reproduced each message and checked each commit time comes after its clock.
- A2 is read from the code, not driven.
- Remote refs: the collision counts cover local refs only, with no fetch.
- CI's Python 3.12. Every run here used 3.14.3.

REFUSED
