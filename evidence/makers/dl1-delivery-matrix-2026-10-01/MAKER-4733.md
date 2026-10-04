*Landed copy: 4 build-account prefix(s) replaced; 0 co-founder span(s) replaced; 0 unregistered email token(s) redacted; 0 verified machine-number run(s) marked; 0 digest/path line(s) prefixed with `[sha256 line, transformed at landing] `; approved transformations and disclosures only.*

*Saved by the orchestrator from maker 4733 (DL-1, the delivery states' ordered pairs and seeded sequences)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# MAKER 4733 — DL-1: G-A3's ordered state pairs and 1,000 seeded sequences per channel (report, returned as text because the harness refuses a sub-agent's report file)

## Summary
Branch `claude/dl1-delivery-matrix-4733`, worktree `~/Work/.libration-platform-worktrees/dl1-delivery-matrix-4733`. **It is not pushed:** the brief says never push, and that overrides the push in my definition.

- `8d318543031aadd20317fe71134a646bdf44db74`: test: G-A3's ordered state pairs per channel at the store and 1,000 seeded receipt sequences per channel (ruling 149)
- `6f2cfdaa35d791ec2e932fea6b297ed79ca1a9f7`: test: each 0089 guard probe compares the row with its own before (the accept-guard sabotage's cascade)
- `bd16bd18dc180d2020f23884150f8c8c7920805b`: test: name the ordered-pair and sequence witnesses' four ceilings, each with its upgrade path (comments only)
- Tip tree: `a2efb655a2d3a236333d57ad1a5f692a7acf341b`.

**What the unit now does.** For sms and email:
- **Pairs:** every ordered state pair is walked at the store and must match an independent model (0089's edges and 0006's ceiling). Every refusal must carry the store's own name, and each of 0089's seven guards must be seen refusing.
- **Sequences:** 1,000 seeded sequences per channel run through the real send path and `record_dlr`, held to the model after every step.
- **Seam:** AC-3's twelve named conditions are an empty seam with a test that says they are absent and are the founder's to publish.

No product byte changed.

## Basis
- **Base.** `aec4670ba83f7613a85f83a33628e2034ffa5c3e`. In W2, `rev-parse origin/main` printed that same sha.
  - Worktree command, run with `~` expanded: `git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" worktree add -b claude/dl1-delivery-matrix-4733 "~/Work/.libration-platform-worktrees/dl1-delivery-matrix-4733" aec4670ba83f…`
  - Its result: `HEAD is now at aec4670ba land: r16 part 8 — …`
- **Read at the base:**
  - THE_HANDOFF §2, §3, §8 (with the §8.8 index); TESTING_DOCTRINE whole; STANDING_AUTHORITY whole; RULINGS_2026-09-30 whole, including ruling 149 and its correction that the floor attributes the twelve to the sealed lane.
  - The MERGED_FLOORS AC-3 row; the ledger's header, state rules, the G-A3, AC-3 and R-S7.ceiling rows, and the rules in `test_capability_ledger.py`.
  - 0089 whole; the state and ceiling CHECKs in 0006 and 0070; in `send.py`: `_move`, `run_send`, `_drive_queued`, `_DLR_MOVE`, `record_dlr`.
  - The module and model whole; both MAKER-4650 reports (the prior matrix's history). I adopted their qualification that "seal" in these witnesses means an `event_staging` row.
  - No separate plan file or door report was named. The unit brief is the plan.
- **Verified true against the bytes:**
  - 0089 is 163 lines, with 14 edges and 7 `RAISE` guards.
  - The module is 498 lines, class `DeliveryReceiptMatrix`, and its header sentence is quoted correctly.
  - The model exports `CHANNELS, EVENTS, STATES, expected`.
  - `record_dlr` is what `POST /webhooks/email/events` calls (`api/app.py:831`).
  - Both incumbent witnesses exist (`test_send_worker.py:511`, `test_cascade_cancel.py:292`).
  - G-A3 is `ac`, `—`, `UNMEASURED`, RED.
  - `6192c2f3` is an ancestor of main and carries the rulings file.
  - `run_evals.py:267` sets `timeout=1800`.
  - The trigger is `ENABLE ALWAYS` (set in 0070, re-set in 0071; 0089 replaced only the function).
  - Nothing after 0089 redefines `delivery_moves_are_lawful`.
- **Wrong or imprecise in my briefs:**
  - (a) The worktree command writes `"~/Work/…"` inside double quotes. The shell does not expand `~` there, so as written it would create a literal `~` directory. I expanded it.
  - (b) "admitted and sealed as the law says": the store seals nothing. The move's transaction writes an `event_staging` `delivery.state_changed` row. I assert that staged row and call it staged, not anchored.
  - (c) The schema admits 8 of its 9 states for sms and email (the ceiling CHECK forbids `confirmed_read`). I walked 8 from-states × 9 to-states, so the read attempts, which are the upward coercions, are in the matrix.
  - Outside my briefs: THE_HANDOFF §2.3 ("next migration is 0124") and §2.4 ("next free id 266") are stale at this base.

## What was built
- **`packages/spine/tests/delivery_receipt_model.py`**: 53 → 107 lines, +55 −1, sha256 `6f856e8cdd180305`.
  - `READ`, `STORE_EDGES` (0089's 14 edges transcribed as canon, never read from `_DLR_MOVE`, `_move` or `_ACCEPT_STATE`), `RUNG`, `ACCEPT`.
  - `NAMED_CONDITIONS = ()`, the seam for AC-3's twelve.
  - `store_move(channel, frm, to)` returns None, "edge" or "ceiling"; `upward(frm, to)`.
  - The header now says it has an edge census. It used to say "no edge census", and that sentence is corrected in place with a line saying so.
- **`packages/spine/tests/test_delivery_receipt_matrix.py`**: 498 → 840 lines, +356 −14, sha256 `51a8410bb287bb34`.
  - A header paragraph enumerating the failure modes.
  - Constants: `SEED=20260930`, `SEQUENCES=1000`, `CROWD=100`, `MAX_WORDS=6`, `GUARD_PROBES`; a `SeededWire` subclass of the existing `FakeWire`.
  - `_notice(members=None)`: an optional crowd. `None` keeps its one fixed member exactly as before.
  - Three tests in the one existing DB class, so there is no new `start_db`:
    - **`test_every_ordered_state_pair_per_channel_at_the_store`** (brief item 1).
      - Census: the store's state CHECK must name exactly the model's 9 states, and the live `prosrc` of `spine.delivery_moves_are_lawful()` must equal 0089's function body.
      - The 7 guards are parsed from 0089's `RAISE` sentences. Each non-edge guard has a probe.
      - 144 pairs. Each row is placed by INSERT through the existing `_insert`.
      - Off-diagonal pairs go through `send._move(conn, tenant_id=T1, card_id=card, delivery_id=d, expect=from, to=to)`. That is the product's `UPDATE spine.delivery_projections SET state=%(to)s, detail=COALESCE(…), receipt_ref=COALESCE(…), accepted_at=COALESCE(accepted_at, CASE …), attempt_count=…, updated_at=now() WHERE tenant_id=%(t)s AND delivery_id=%(d)s AND state=%(expect)s`, with the freeze legs when the target is `sending`, and its `event_staging` insert in the same transaction.
      - Diagonal pairs are `UPDATE spine.delivery_projections SET state=%s WHERE tenant_id=%s AND delivery_id=%s`, because no product path asks `_move` for an identity.
      - Six probes `UPDATE … SET <write> WHERE tenant_id=%s AND delivery_id=%s`, each reading its own `before`.
      - Role: the fixture's `postgres` connection (`db_util.DSN`), which is superuser and owner. The trigger is `ENABLE ALWAYS`. RLS does not apply to that role, so every new statement carries its own tenant predicate.
      - Asserted:
        - the refusal name equals the model's;
        - a refusal or an identity leaves the row byte-equal and stages nothing;
        - an admitted move stages exactly one `(from, to)`, changes nothing outside `state/detail/updated_at/attempt_count/accepted_at`, and leaves a set `accepted_at` unmoved;
        - the visited set equals the product set, by membership and by count (144);
        - `coerced == []`;
        - per channel, the refusal names seen equal the 7 guard sentences plus `delivery_honesty_ceiling`.
    - **`test_1000_seeded_sequences_per_channel_through_the_receipt_writer`** (item 2).
      - 10 urgent notices, each with 100 fictional members (`crowd-N`, `+155501xx`, `crowd-N@example.edu`).
      - The real `run_send` runs over a `SeededWire` that answers each endpoint with the seeded outcome (weights accept 8, refused 1, ambiguous 1).
      - Then each receipt word (`delivered`, `failed`, `complaint`; 1 to 6 words, only after an accept, since nothing else carries a receipt) goes through `send.record_dlr`.
      - After every step, one statement reads the row and its staged moves. Asserted there:
        - `(refused?, state)` equals the model's `expected()`;
        - a refused step or a replay leaves the row byte-equal;
        - a move changes only `state/detail/updated_at`;
        - no upward coercion among the staged moves;
        - the staged moves equal the model's (one per state change, none on a refusal or replay);
        - at the end of each sequence, `accepted_at` equals its value after the send.
      - At the end, every reachable model cell (the 3 send outcomes and 9 receipt cells per channel) must have been visited, or it fails with "the bound … was reached before these model cells were visited".
      - Every failure prints `seed 20260930, <channel> sequence <i>, minimal failing prefix [...]`.
    - **`test_the_TWELVE_NAMED_CONDITIONS_are_ABSENT_and_the_FOUNDERS_to_publish`** (item 3).
      - It asserts `NAMED_CONDITIONS == ()` and nothing else.
      - Its docstring says the leg is absent, is the founder's to publish (ruling 149), and that the test must be rewritten into the membership assertion by an agent that did not build it.
      - It is not a skip, and its pass cannot read as coverage.

## The witnesses
All three are green at birth: this is a witness unit and changes no product byte. Green at the final tip is `Ran 16 tests in 41.568s` / `OK`. Every σ was applied uncommitted, run, restored with `git restore`, and followed by `git status --porcelain | wc -l` → `0`. Diffs are under `<S>/4733/sigma/`, with sha256 prefixes given below.

- **Pairs.**
  - **σ1** (`sigma1-0089-edge-ambiguous-to-carrier-delivered.diff`, `914ce66c09f710b3`): 0089's edge list gains `('outcome_ambiguous','carrier_delivered')`.
    - Result: `label=sigma1-pairs head=8d318543… dirty=1 exit=1 wall=26.5s | Ran 1 test in 25.952s | FAILED (failures=3)`.
    - Reds: two subTests, `(channel='sms'|'email', pair=('outcome_ambiguous', 'carrier_delivered'))`, at line 676 `self.assertEqual(error, name.get(want))` → `AssertionError: None != 'delivery % may not move % → %: the hones[92 chars]ther'`; and line 713 `self.assertEqual(coerced, [], "a pair coerced a row upward")` → `First extra element 0: ('sms', 'outcome_ambiguous', 'carrier_delivered')`.
  - **σ1b** (`sigma1b-0089-accept-guard-backward-only.diff`, `682feb8ec79942fa`): the accept guard's `NEW.accepted_at IS DISTINCT FROM OLD.accepted_at` becomes `NEW.accepted_at < OLD.accepted_at`.
    - At `8d318543` it gave `failures=9`. Three were probes whose own guards had held but that compared against a stale shared `before`. Commit `6f2cfdaa` fixes that.
    - Re-run at `6f2cfdaa`: `label=sigma1b-pairs-at-6f2cfdaa … exit=1 wall=19.4s | Ran 1 test in 18.997s | FAILED (failures=3)`.
    - Reds: line 704 `self.assertEqual(error, guard)` → `AssertionError: None != 'delivery %: the accept moment was % — it[118 chars]cept'` on sms and on email; and line 715, the census `a store refusal was never seen, or seen unnamed`.
  - σ3 (below) also reddens this test: 22 subTests at line 686, `Counter() != Counter({(from, to): 1})`, for the 11 admitted off-diagonal pairs on each channel.
- **Sequences.**
  - **σ2** (`sigma2-send-dlr-move-bounce-no-longer-demotes.diff`, `cf3ef9a06636f524`): `("email", "failed", "gateway_accepted"): "failed",` deleted from `_DLR_MOVE`.
    - Result: `label=sigma2-sequences head=6f2cfdaa… dirty=1 exit=1 wall=21.6s | Ran 1 test in 21.177s | FAILED (failures=1)`.
    - Red at line 761, `self.assertEqual((got, row["state"]), …)`: `AssertionError: Tuples differ: ('refused', 'gateway_accepted') != (None, 'failed') … : seed 20260930, email sequence 11, minimal failing prefix ['send:accept', 'delivered', 'failed']`.
  - **σ3** (`sigma3-send-move-seals-nothing.diff`, `3c9b01e42f3e17d8`): the `_seal(… "delivery.state_changed" …)` call removed from `_move`.
    - Result: `label=sigma3-sequences … exit=1 wall=20.3s | Ran 2 tests in 19.941s | FAILED (failures=23)`.
    - Red at line 738 in `held`: `AssertionError: Counter() != Counter({('queued', 'sending'): 1, ('sending', 'gateway_accepted'): 1}) : one staged event per state change, none on a refusal or replay: seed 20260930, sms sequence 0, minimal failing prefix ['send:accept']`.
- **Seam.** It covers no product code, so **no product σ can exist for it**, by construction.
  - Its can-it-fail control (`control-seam-tuple-filled.diff`, `6a06f3515d761879`) sets `NAMED_CONDITIONS = ("control: not a condition",)`.
  - Result: `label=control-seam … exit=1 wall=20.9s | Ran 1 test in 20.526s | FAILED (failures=1)`, with `AssertionError: Tuples differ: ('control: not a condition',) != ()`.

## Runs
All runs used `<S>/4733/run.py`, which records the interpreter's own exit status, HEAD, the dirty count and the wall time, on `SPINE_TEST_WORKER=4733` (container `spine-intake-test-pg-4733`, port 10234), Python 3.14.3 and psycopg 3.3.4.

**The machine was loaded throughout.** Another hand's oracle containers (`spine-intake-test-pg-1…6`) were running, with load averages from 5.17 to 16.88, so every wall time below is inflated.

- Base, 17:13 IST, before any edit: `label=base-matrix head=aec4670b… dirty=0 exit=0 wall=17.2s | Ran 13 tests in 16.888s | OK`.
- Working tree, before the first commit:
  - `label=try1-new3 … exit=0 wall=32.9s | Ran 3 tests in 32.493s | OK`
  - `label=try2-new3 … exit=0 wall=39.8s | Ran 3 tests in 39.412s | OK`
  - `label=tip-matrix … exit=0 wall=65.0s | Ran 16 tests in 64.568s | OK`
  - `label=tip-matrix-durations … exit=0 wall=88.3s | Ran 16 tests in 87.981s | OK`, with load1 11.59; the sequence test alone was 61.731s. One profile run under load 16.88 put the cost in `run_send` (10 calls, 18.98s cumulative), `record_dlr` (5,509 calls, 24.78s) and `_state` (7,509 calls, 7.65s); profiler-inflated.
- At `6f2cfdaa`, dirty=0, all exit 0:
  - `tip-test_delivery_receipt_matrix`: `Ran 16 tests in 46.460s` / `OK`
  - `tip-test_send_worker`: `Ran 20 tests in 17.618s` / `OK`
  - `tip-test_cascade_cancel`: `Ran 20 tests in 18.657s` / `OK`
  - `tip-test_suite_integrity`: `Ran 6 tests in 37.524s` / `OK`
  - `tip-test_archmap`: `Ran 13 tests in 5.281s` / `OK`
  - `tip-test_tenancy_guard`: `Ran 11 tests in 17.608s` / `OK`
  - `tip-test_fictional_register`: `Ran 13 tests in 11.413s` / `OK`
  - `python3 -B tools/archmap.py --check` → exit 0, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- Paired measurement (`<S>/4733/pair_wall.py`: the base bytes of the module against the same product tree, alternated with the tip; tip head 6f2cfdaa, the last measured change to the test's code):
  - `base: exit=0 wall=19.0s load1=6.70 | Ran 13 tests in 18.616s | OK`
  - `tip: exit=0 wall=42.5s load1=6.76 | Ran 16 tests in 42.168s | OK`
  - `base: exit=0 wall=18.0s load1=8.83 | Ran 13 tests in 17.597s | OK`
  - `tip: exit=0 wall=37.8s load1=7.54 | Ran 16 tests in 37.433s | OK`
  - **Added: about 20 to 24 s under that load, within the 60 s target.**
- At the final tip `bd16bd18` (load1 5.17 at start), dirty=0, all exit 0:
  - `final-test_delivery_receipt_matrix`: `Ran 16 tests in 41.568s` / `OK`
  - `final-test_fictional_register`: `Ran 13 tests in 11.690s` / `OK`
  - `final-test_suite_integrity`: `Ran 6 tests in 37.706s` / `OK`
  - `archmap --check` exit 0, byte-equal.
- **Shard:** `evals/statespec_shards.py::partition(discover(), 6)`, imported and never run, places `test_delivery_receipt_matrix` in **shard 2 of 6** (26 modules). The module is not in `HEAVY`, so its growth does not move it.
- Figures copied from the final run's observation lines:
  - pair-matrix, per channel: `pairs 72, admitted 19, refused 53, refusal_names_seen 8, guards_in_0089 7`.
  - sms sequences: `send:accept 784, send:refused 114, send:ambiguous 102, moved 723, same fact 564, refused 1362, cells 12`.
  - email sequences: `send:accept 816, send:refused 84, send:ambiguous 100, moved 1031, same fact 1254, refused 575, cells 12`.
  - named-conditions: `asserted 0`.
- I did not copy `web/node_modules`. This is not web work.

## Instruments
**No existing census anchor, pinned set, `tools/` or `evals/` file, or bound file moved**, so there is no register entry to draft.

The new witness does carry four pins of its own, and they will fire on purpose:
- the store's state CHECK must name exactly the model's 9 states;
- the live `delivery_moves_are_lawful` source must equal 0089's function text;
- 0089's `RAISE` sentences must each have a probe;
- the pair count is 144.

**Any later migration that redefines the delivery move law or adds a state reds this module** until the model and the probes are re-derived in the same landing. The orchestrator should brief that into any future unit touching the trigger.

## Words and screens
None. No member or operator sentence is rendered. The assertion messages are test output only.

## Departures
1. **The seam test has no product σ** (it witnesses an absence, as the brief asked). Its control is a test-module hunk, shown above.
2. **Diagonal pairs use a bare state UPDATE**, not `_move`. Asserting `_move`'s no-op staged event as law would enshrine behaviour a future cure may remove (PR58's error).
3. **"Valid event sequences"** I read as provider words the model recognises, in any order: replays, late contradictions and demotions all occur; unknown words stay with the 64 cells. Only an accepted send gets receipt words, because nothing else has a receipt. The 8:1:1 outcome weights are my choice.
4. **The invariants are asserted after every step, not only at the end.** That is stronger, and it is what lets a failure name the minimal prefix. Coverage is checked at the end.
5. I ran **two σ beyond one per test** (σ1b, σ3), because the pairs' guard leg and the sequences' staged-event class each needed their own proof of teeth.
6. **Trailers follow the unit brief exactly.** The harness's attribution reminder asked for a different `Claude-Session` line; I did not add it, because the campaign's checker reads the brief's shape.
7. My agent definition pins extra-high effort; the founder asked for high. I ran as defined.
8. **The `ponytail:` ceilings** (commit bd16bd18):
   - only sms and email are walked; add in_app, push and voice to the pairs when one gets a wire;
   - the 10 notices reuse the 555-01xx numbers; give each notice its own numbers if an sms STOP or consent leg joins;
   - a sequence is at most the send and 6 words; raise `MAX_WORDS` if a published condition needs a longer history;
   - words enter `record_dlr` directly, not through `POST /webhooks/email/events`; drive the email leg through the route if a route-level matrix is wanted.

## For the ledger
This is a claim for the landing (ruling 125: a row moves only once this is on `main` with its witnesses).

- **G-A3: RED → AMBER.** The mechanism now exists and is witnessed; the row is only part built (the twelve are absent) and its floor is `UNMEASURED`.
- **Draft row:**
  `| G-A3 | ac | Per channel, a generator over the 0089 edge list: every ordered pair, 1,000 seeded sequences, and the 12 named conditions. The ordered pairs (sms and email, at the store) and the seeded sequences (the send path and record_dlr) are built against the plain model. Only part is built: the twelve named conditions are ABSENT — their list is the founder's to publish (ruling 149), the tree asserts none, and NAMED_CONDITIONS is empty with a test that says so. The floor is UNMEASURED | migration:0089_the_accept_moment_stops_moving.sql; packages.spine.notify.send::record_dlr; packages.spine.notify.send::run_send | tests/test_delivery_receipt_matrix.py::DeliveryReceiptMatrix::test_every_ordered_state_pair_per_channel_at_the_store; tests/test_delivery_receipt_matrix.py::DeliveryReceiptMatrix::test_1000_seeded_sequences_per_channel_through_the_receipt_writer | UNMEASURED | <this landing's door report> | AMBER |`
  - I left the seam test out of the witness column so it cannot read as coverage.
- **Counts** (copied from the base's generated block, to be regenerated by `python3 -m packages.spine.tests.test_capability_ledger`): `state AMBER: 59` → 60, `state RED: 64` → 63.
- **AC-3** stays AMBER (floor UNMEASURED; the twelve absent).
- **R-S7.ceiling** stays AMBER. Its words "the exhaustive matrix is G-A3" remain true. The hand may add the pair witness to its witness column.
- These tests are not in E\*; only a dated doctrine append admits a test there. They are candidates for §5's carve-out as the only witness of AC-3's pair and sequence legs, which is also only by a dated append.

## Could not verify
- **Doctrine S2:** I ran no E\* test under σ1, σ1b, σ2 or σ3, so whether each witness is KEEP or REDUNDANT is not established.
- **CI's interpreter and Linux:** CI runs Python 3.12 on Linux; I ran none of it.
- **Seconds on an idle machine or a CI shard:** every timing was taken under another hand's oracle load; I did not measure either.
- **Store-side tenancy:** the new tests run as the superuser `postgres`, so RLS is not exercised by them.
- **The twelve named conditions:** nothing about them, including whether the seeded coverage would contain them, is established.

## Closure
- **Worktree:** `git status --porcelain | wc -l` → `0` at `bd16bd18`.
- **Container and port:** `docker ps -a --filter name=spine-intake-test-pg-4733` → 0 lines. Port 10234 has no listener.
- **Volumes:** `docker volume ls -q -f dangling=true` lists 4 volumes machine-wide, created 2026-09-12 and 2026-09-15. None is today's, so none is mine. `db_util.stop_db` removes mine with `docker rm -f -v` at each class cleanup.
- **Scratch is only under `<S>/4733/`:** `run.py`, `pair_wall.py`, `base_test_delivery_receipt_matrix.py` (a copy of the base bytes), `commit1.txt`, `commit2.txt`, `commit3.txt`, `runs/` (every log and summary), and `sigma/` (5 diffs).
- **Harness refusals:** none.
- **Not pushed; no pull request; nothing landed.**
- **Revert:** before landing, there is nothing on `main` to revert. On the branch: `git -C "~/Work/.libration-platform-worktrees/dl1-delivery-matrix-4733" revert --no-edit bd16bd18 6f2cfdaa 8d318543`. After a squash landing: `git revert <the landing commit>`. Either restores both test files to their base bytes; there is no product or migration change to undo.
