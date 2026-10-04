*Saved by the orchestrator from door 4746 (ordinary door on DL-1)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4746: ORDINARY door on DL-1 (ledger row G-A3: every ordered delivery-state pair and 1,000 seeded sequences per channel; tests only)

## Basis
- **Who I am.** Door 4746, Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high; I ran as defined. I am the ORDINARY door on a witness unit.
- **I made none of it.** Maker 4733 wrote all three commits, the model, the witnesses and the sabotages I re-applied. I wrote nothing in any tree and wrote only under `<S>/4746/`.
- **Tips.**
  - Judged: `bd16bd18dc180d2020f23884150f8c8c7920805b`, tree `a2efb655a2d3a236333d57ad1a5f692a7acf341b`. It is three commits on `origin/main` `aec4670ba83f7613a85f83a33628e2034ffa5c3e`: `8d318543`, `6f2cfdaa`, `bd16bd18`.
  - r17 (`claude/r17-integration` in W2 = `d3c31be4`) was read for charge 6 only.
  - C was at `6be19d3e`.
- **Where I ran.**
  - My own detached scratch worktree, made from W2's object store at `<S>/4746/wt`.
  - It was moved only with `checkout --detach` (to the base, to `8d318543` and to the tip) and removed at the end.
  - Nothing was run from the maker's worktree or from W2.
- **What I read.**
  - Read whole:
    - both of my briefs;
    - THE_HANDOFF §2, §3, §4.7 and §8 (with §8.8);
    - TESTING_DOCTRINE;
    - RULINGS_2026-09-30 §148–149 and its three corrections;
    - the MERGED_FLOORS AC-3 row;
    - `db/migrations/0089…` whole;
    - the model at the tip whole, and the test module at the tip whole, with the base→tip diff of each commit;
    - the maker's brief, the standing build brief, and the maker's REPORT.md.
  - Read in part:
    - STANDING_AUTHORITY lines 51–344 (every rule, 19–38 and the 2026-09-24 entries), not the preamble;
    - CHECKER_CHANGES: its heading list, entries 1–3, and the heads of entries 4 and 8, not every body;
    - 0006's ceiling CHECK;
    - 0070/0071's state CHECK and trigger;
    - in `send.py`: `_seal`, `_move`, `_DLR_MOVE` through `record_dlr`, and `mark_ambiguous`;
    - `test_capability_ledger.py`: its rules header, `_check_row`, `check` and `counts_block`;
    - CAPABILITY_LEDGER: the header, state vocabulary and law, and the AC-3, G-A3 and R-S7.ceiling rows;
    - PLAN-V4 §4 and Errata-1 E5–E9 (in C), plus a grep of both for the delivery move law.
- **Clock** (`date`): Wed Sep 30 18:08:59 IST 2026 at the start, 18:32:38 IST at closure. The machine was loaded: other agents' `spine-intake-test-pg-1`, `-4` and `-4735` were up, and load1 at my run starts ranged 3.1–8.2.
- **Environment:** Python 3.14.3, psycopg 3.3.4.
- **Runner:** every run went through `<S>/4746/run.py`, which records the interpreter's own exit status, HEAD, the dirty count, the wall time and load1.

## Findings, by the unit brief's charges (the standing charges folded in where they fall)

### 1. Green at the base and at the tip; the shard; the seconds (standing 1, 7, 11)
- **Base, whole module, worker 4746:**
  - `label=base-matrix head=aec4670b dirty=0 exit=0 wall=18.1s load1=4.77 | Ran 13 tests in 17.795s | OK`
  - `label=base-matrix-2 head=aec4670b dirty=0 exit=0 wall=20.0s load1=4.02 | Ran 13 tests in 19.705s | OK`
- **Tip:**
  - `label=tip-matrix head=bd16bd18 dirty=0 exit=0 wall=38.1s load1=6.46 | Ran 16 tests in 37.763s | OK`
  - `label=tip-matrix-2 head=bd16bd18 dirty=0 exit=0 wall=35.4s load1=5.09 | Ran 16 tests in 35.030s | OK`
- **Red first.** The three new tests do not exist at the base (13 → 16). This is a witness unit, green at birth, so red is carried by the sabotages in charges 3–5.
- **Seconds added.** The paired samples differ by +19.968 s and +15.325 s (tip `Ran` minus base `Ran`), at load1 4.0–6.5. That is consistent with the maker's "about 20 to 24 s".
- **Shard.** I imported `evals/statespec_shards.partition(discover(), 6)` and never ran `main()`.
  - `test_delivery_receipt_matrix` lands in shard 2 of 6, which holds 26 modules; there are 153 modules in all, and `check_complete` returns `[]`.
  - The module is not in `HEAVY` and no module name changed, so the unit does not re-deal the partition.
  - The cap is `timeout=1800` (`evals/run_evals.py:267`, read).

### 2. The model is independent, and it is right
- **Independent.**
  - `delivery_receipt_model.py` imports only `dataclasses` (line 19).
  - In the test module, `_DLR_MOVE` appears only in docstrings (lines 6 and 639). `_ACCEPT_STATE` never appears.
  - The product's `_move`, `run_send` and `record_dlr` are driven, never read for expectations. Expectations come from the model's `store_move`, `upward`, `expected` and `ACCEPT`.
  - No other tracked module imports the model (git grep).
- **Right.**
  - **Edges.** My own transcription of 0089:132–151 gives fourteen edges, and they equal `STORE_EDGES` as a set:
    - queued→sending, queued→endpoint_suppressed;
    - sending→dispatched, gateway_accepted, failed, outcome_ambiguous;
    - gateway_accepted→carrier_delivered, failed, confirmed_read;
    - carrier_delivered→confirmed_read;
    - dispatched→gateway_accepted, failed, confirmed_read, outcome_ambiguous.
    - The identity clause is modelled as `frm == to → None`.
  - **Guards.** 0089 has seven `RAISE` guards, and the test's `_law()` returns exactly these seven (I printed them):
    - :91, the whole tuple;
    - :100, the receipt;
    - :111, the accept moment;
    - :118, the first fetch;
    - :123, the fetch count;
    - :128, the deferral;
    - :154, the edge.
  - **Ceiling.** 0006:124–125 is `state <> 'confirmed_read' OR channel IN ('in_app','push','voice')`, so sms and email may never hold read.
  - **States.** The state CHECK at 0070:44–47 names 9 states, equal to `STATES ∪ {READ}`.
  - **Nothing later changes the law.**
    - No later migration redefines the function or the state CHECK: 0091 and 0103 mention the table in comments only.
    - r17's only new migration, 0128, does not mention either.
  - **The model agrees with the store.** Over the 144 pairs the model says: admitted 38, edge 100, ceiling 6. That is 19 admitted and 53 refused per channel. The store's own observation lines say `"admitted": 19 … "refused": 53` on both channels.
  - Two imprecisions of the model are in the advisories: see A4.

### 3. The pair matrix: exhaustive, honest, with teeth
- **Membership and count.**
  - The loop is `product(CHANNELS, STATES, STATES + (READ,))`: 2 × 8 × 9 = 144.
  - Lines 719–720 assert `visited == product` and `len == 144`; the observation line says `pairs 72` per channel.
- **The ninth origin.**
  - `confirmed_read` is walked as a destination only.
  - No sms or email row can stand there: the ceiling CHECK refuses it, and that is the same constraint the matrix sees refusing three pairs per channel.
  - The code says so, not silently: the model's READ comment, the incumbent header ("eight states … admissible store origins") and commit 8d318543 ("eight states a Phase 1 row can hold and the nine the store's state CHECK names (72 per channel)").
  - The placement refusal itself is not asserted, and the docstring's "Every (from, to) over the store's states" is broader than the loop: see A3.
- **The statements, and the role.**
  - Off-diagonal pairs go through `send._move`: the UPDATE at send.py:216–228 (compare-and-swap on `state = %(expect)s`, with the freeze legs when `to='sending'`), plus `_seal`'s `event_staging` INSERT in the same transaction (:248–251).
  - Diagonal pairs are `UPDATE spine.delivery_projections SET state = %s WHERE tenant_id = %s AND delivery_id = %s` inside a transaction (668–671).
  - The six probes are `UPDATE … SET <write> WHERE tenant_id = %s AND delivery_id = %s` (706–708).
  - The role is the fixture's `postgres`. I measured the catalog in my own database (`catalog.py`):

    ```
    current_user, rolsuper, rolbypassrls: [('postgres', True, True)]
    triggers: delivery_moves_are_lawful 'A', delivery_projections_no_delete 'A', delivery_projections_no_truncate 'A'
    rls, force: [(True, True)]
    spine_app holds UPDATE
    ```

  - So the superuser bypasses RLS and grants. It bypasses nothing the witness claims: the trigger fires ALWAYS and the CHECKs bind every role. Tenancy is not exercised, as the maker disclosed.
- **Each refusal carries the store's own name.**
  - `_refusal` returns `diag.constraint_name`, or the single 0089 sentence that fullmatches (each `%` as `.+?`). Anything else becomes `"unnamed: …"`, which can match nothing.
  - The assertions are `error == name.get(want)` (684) and `error == guard` per probe (712).
- **Every guard is visited.**
  - Six probes cover the non-edge guards.
  - 656–657 refuse any `RAISE` that has no probe, and `_one` requires each probe phrase to name exactly one guard.
  - Per channel, `seen == set(guards) | {ceiling}` (722–724); the observation line says `refusal_names_seen 8, guards_in_0089 7`.
- **Zero upward coercions.** A coercion is recorded when the store admitted a move, the model refused it, and it is upward (682–683); `coerced == []` is asserted at 721. Lawful climbs are not coercions.
- **Admitted moves:**
  - exactly one staged `(from, to)` (694);
  - nothing changes outside state, detail, updated_at, attempt_count and accepted_at (691);
  - a set `accepted_at` does not move (692–693).
  - Refusals and identities leave the row byte-equal and stage nothing (685–687).
- **Maker's σ1, re-applied** (`cmp` 0 against the maker's file; sha256 `914ce66c…`):
  - `label=sigma1-pairs head=bd16bd18 dirty=1 exit=1 wall=18.2s load1=4.48 | Ran 1 test in 17.861s | FAILED (failures=3)`
  - Red at line 684 on sms and email: `AssertionError: None != 'delivery % may not move % → %: the hones[92 chars]ther'`.
  - Red at 721: `Lists differ: [('sms', 'outcome_ambiguous', 'carrier_del[57 chars]ed')] != []`.
  - Restored; `git status --porcelain` 0.
- **Maker's σ1b** (`cmp` 0; `682feb8e…`):
  - `label=sigma1b-pairs head=bd16bd18 dirty=1 exit=1 wall=17.3s load1=4.01 | Ran 1 test in 16.912s | FAILED (failures=3)`
  - Red at 712 on sms and email: `None != 'delivery %: the accept moment was % — it[118 chars]cept'`. Red at 723: the census.
  - I also re-ran it at `8d318543`: `label=sigma1b-at-8d318543 head=8d318543 dirty=1 exit=1 wall=16.8s load1=3.17 | Ran 1 test in 16.490s | FAILED (failures=9)`. That is 2 reds at line 704, 6 at 705 and 1 at 715: exactly the cascade 6f2cfdaa's message describes.
  - 6f2cfdaa only moves `before = self._row(delivery)` into the probe loop. It refuses no less: a probe whose write lands still reds at its own `error == guard`.
- **Maker's σ3** also reds 22 pair subTests at line 694 (charge 4).
- **My own sabotages: guards the maker did not weaken.**
  - **D2:** `'endpoint'` added to 0089's mutable array, so the tuple guard no longer protects the address (`door-sigmaD2…diff`, `430d3552…`).
    - `label=door-sigmaD2-module head=bd16bd18 dirty=1 exit=0 wall=33.1s load1=3.40 | Ran 16 tests in 32.876s | OK`
    - The **whole module stays green**.
  - **D3:** the first-fetch guard narrowed to `NEW.first_fetched_at > OLD.first_fetched_at`, so backdating is allowed (`11806bae…`).
    - `label=door-sigmaD3-pairs head=bd16bd18 dirty=1 exit=0 wall=17.2s load1=3.12 | Ran 1 test in 16.943s | OK`
  - Both restored; porcelain 0.
- **What that answers.** A guard wholly removed reds the witness. A guard narrowed outside the one column or direction its single probe writes does not.
  - By reading only, the oracle's db-apply gate probes both cases as `spine_app`: `db/apply_harness.py:1091–1094` (`SET endpoint`, `expect_fail`, named "all history, not fields") and `:1148–1153` (a first fetch re-dated to `'2026-01-01'`). I did not run it.
  - No stated claim is false: the header's failure mode is "a guard in 0089's text that never refuses". See A2.

### 4. The sequences are what the floor asks
- **Seeded, 1,000 per channel.** `random.Random(f"{SEED}:{channel}")`, 1,000 per channel, send outcomes weighted 8:1:1 (accept, refused, ambiguous), then 1 to 6 words after an accept only. The observation lines from my tip run, copied:
  - sms: `send:accept 784, send:refused 114, send:ambiguous 102, moved 723, same fact 564, refused 1362, cells 12`
  - email: `send:accept 816, send:refused 84, send:ambiguous 100, moved 1031, same fact 1254, refused 575, cells 12`
- **Independent re-derivation.** `simulate.py` runs the module's own `_sequences` through the model alone, with no database. It reproduces both channels' tallies exactly, so the store run and the model agree in aggregate.
- **"Valid" is a reading.** The maker reads it as recognised provider words in any order, after a real `run_send` outcome (its Departure 3). From the same simulation:
  - Sequences with no refused word: sms 376 and email 610 of 1,000. Of those, 216 (sms) and 184 (email) carry no word at all: their send was refused or ambiguous.
  - Every other sequence carries at least one refused word: a late contradiction, a replay, or an sms complaint.
  - The reading is defensible, because a generator of lawful moves only would make "zero upward coercions" true by construction. But it is a reading: see A5.
- **The invariants hold after every step:**
  - `(refused?, state)` equals the model's (769–770);
  - a refusal or identity leaves the row byte-equal (776);
  - a move changes only state, detail and updated_at (771–774), so receipt_ref, accepted_at and attempt_count are held;
  - `held()` (742–747): the staged moves equal the model's cumulative list, with no extra upward move;
  - the send's landing is checked (750–752), and the anchor at the end of each sequence (781).
  - A non-`ValueError` from `record_dlr` (a store refusal, or `EpochStale`, which subclasses `Exception` at dispatch.py:223) is a failure, never counted as "refused" (766–767).
- **Coverage.** Cells are recorded as the run drives each step (731, 757) and compared at the end with the model's `_reachable` set (12 per channel). So coverage is a fact of the run, asserted at the end. With 12 cells and 1,000 sequences it guards against a generator shrinking, not a hard target.
- **Maker's σ2** (`cmp` 0; `cf3ef9a0…`):
  - `label=sigma2-sequences head=bd16bd18 dirty=1 exit=1 wall=18.0s load1=3.31 | Ran 1 test in 17.660s | FAILED (failures=1)`
  - Red at line 769: `AssertionError: Tuples differ: ('refused', 'gateway_accepted') != (None, 'failed') … : seed 20260930, email sequence 11, minimal failing prefix ['send:accept', 'delivered', 'failed']`.
  - The prefix reproduces from the seed alone. `simulate.py` prints `email[11] = ('accept', ('delivered', 'failed', 'failed', 'delivered', 'failed'))` and finds sequence 11 as the first email sequence to reach (gateway_accepted, failed).
- **Maker's σ3** (`cmp` 0; `3c9b01e4…`):
  - `label=sigma3-sequences head=bd16bd18 dirty=1 exit=1 wall=17.9s load1=4.74 | Ran 2 tests in 17.529s | FAILED (failures=23)`
  - 22 pair subTests red at 694, and the sequences at 746: `Counter() != Counter({('queued', 'sending'): 1, ('sending', 'gateway_accepted'): 1}) : one staged event per state change, none on a refusal or replay: seed 20260930, sms sequence 0, minimal failing prefix ['send:accept']`.
- **What a failure prints:** the seed, the channel, the sequence index and the failing prefix of the first failing sequence. The test has no subTest, so it stops there. See A10.

### 5. The named-conditions seam
- `NAMED_CONDITIONS = ()` (model:54). The test asserts `== ()` and nothing else (838–840).
- Its observation line says `asserted 0` and `whose: the founder's to publish (ruling 149)`. Its name, docstring and message all say ABSENT and the founder's. It is not a skip.
- **Control** (`cmp` 0; `6a06f351…`):
  - `label=control-seam head=bd16bd18 dirty=1 exit=1 wall=16.6s load1=5.54 | Ran 1 test in 16.281s | FAILED (failures=1)`
  - Red at 838: `Tuples differ: ('control: not a condition',) != ()`.
  - Restored.
- **It invents nothing.** The tuple is empty. The header's failure-mode list is the doctrine's enumeration and is not labelled as the twelve. The model says it "invents none".
- The ledger draft keeps the seam out of the witness column, and nothing in these bytes can read as coverage. Its standing under ruling 110 is A6.

### 6. The four pins
- **The four pins:**
  - the state CHECK names exactly the model's nine states (645–650);
  - the live `prosrc` equals 0089's function text (646–652);
  - every `RAISE` has a probe (655–657, with `_one`);
  - the pair count is 144 (720).
- **The pins are teeth that belong.** The matrix's claims of every pair and every guard are true only of the law it transcribed. Without them, a redefinition that skipped re-deriving the model would leave a stale matrix green. The failure messages name the cause.
- **No trap for the send-crash unit, by reading.**
  - PLAN-V4 §4.1 row 1: its 01NN migration changes:
    - `pages_subject_kind_check`;
    - `restore_reach_tasks_reason_check`;
    - one outbox column;
    - the outbox dead-letter guard function and trigger;
    - one literal row.
  - Errata-1 E5 and E8 add `send_ended` to the reason CHECK.
  - A grep of both files for `delivery_moves_are_lawful`, `delivery_projections_state_check`, `delivery_honesty` and `ALTER TABLE spine.delivery` finds nothing. PLAN-V4:205 says "Delivery edges were last defined at 0089."
  - r17's 0128 does not touch the law either.
- **Behavioural dependencies, not pins.** The unit changes `run_send` (a claimant lock, §4.1 row 3) and `claim_for_send`'s WHERE (row 2), and the sequence witness drives both. The plan also names a later G-A10-b (resend on ambiguity), which would need an edge out of `outcome_ambiguous` and would red this module by design. See A7.

### 7. No product, bound, sealed or instrument byte; archmap; suite integrity; the fictional register
- `git diff --name-only aec4670b bd16bd18` lists only the two test files.
- Nothing changes under `exchange/`, `evidence/` or `session/`, and no canon file changes.
- Each of the fifteen sealed files: `git diff --quiet` exit 0.
- Neither changed file is among the fourteen bound files in `tools/stranger_sources.json` (listed), so the diff over those fourteen is empty.
- No census anchor or pinned set moved. By the register's precedent (entry 2's note on T-1: a test that moves no check's teeth is not a checker change), no register entry is owed.
- The 13 incumbent tests are byte-unchanged, except `_notice`, whose `members=None` default reproduces its old single member exactly (diff read).
- **Runs at the tip:**
  - `label=tip-suite-integrity head=bd16bd18 dirty=0 exit=0 wall=33.9s load1=8.23 | Ran 6 tests in 33.714s | OK`
  - `label=tip-fictional-register head=bd16bd18 dirty=0 exit=0 wall=11.1s load1=5.91 | Ran 13 tests in 10.959s | OK`
  - `label=tip-archmap head=bd16bd18 dirty=0 exit=0 wall=5.0s load1=5.28 | Ran 13 tests in 4.895s | OK`
  - `label=tip-capability-ledger head=bd16bd18 dirty=0 exit=0 wall=1.7s load1=5.10 | Ran 3 tests in 0.566s | OK`
  - `python3 -B tools/archmap.py --check`: exit 0, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- **Not run:** `test_send_worker` and `test_cascade_cancel`. Neither imports a changed module (the model's only importer is this module), and no product byte changed, so the unit cannot move them.

### 8. The ledger
- **Method.** I judged the maker's draft row, copied from its report by script, with `test_capability_ledger`'s own `check()` and `_id_refusals()`. This was done in memory over the tip's ledger and id file, with the counts regenerated by `counts_block` (`ledger_draft.py`).
- **Results:**
  - The draft with `evidence` empty: **0 refusals**. Counts `state AMBER: 59 → 60`, `state RED: 64 → 63`. The base block printed by the same code: GREEN 59, AMBER 59, RED 64.
  - The draft as written, with `<this landing's door report>`: 1 refusal, "not a tracked file". The landing must put the landed report's tracked path there, or leave the cell empty.
  - RED with the mechanism named: refused ("RED names a mechanism the tree has").
  - GREEN: 3 refusals (no evidence, an UNMEASURED floor, no green run).
- **AMBER is therefore the only state the rules admit.** The witnesses establish the "only part is built" clause:
  - the pairs and the sequences, on sms and email;
  - the twelve absent;
  - in_app, push and voice unwalked.
- **Nothing in the draft reads as the twelve being covered.** It says ABSENT, the founder's to publish, `NAMED_CONDITIONS` empty. The seam test is left out of the witness column, and every mechanism item exists.
- **But** at the base, G-A3 is the only ledger row that names the twelve (grep: one hit, RED). After the move, no RED row carries them: see A1.

### The standing charges not covered above
- **2 (witnesses untouched by a builder).**
  - There is no builder; all three commits are the witness maker's.
  - 6f2cfdaa changes a witness and refuses no less (charge 3).
  - bd16bd18 is comments only: every line it adds is a comment, and it removes nothing.
- **3 (the build against the plan; the unit brief is the plan).**
  - Items 1–5 are in the bytes as shown above, and the maker's Departures 1–8 are named and lawful.
  - "Sealed" is correctly read as staged: `_seal` inserts into `event_staging` (send.py:156–161).
- **4 (what the machine may not do).** The unit adds no product path. Its only wires are `FakeWire` and `SeededWire`, with no network.
- **5 (privacy and tenancy).**
  - The new data is fictional: `crowd-N`, `+155501xx` and `crowd-N@example.edu`, and the register is green.
  - The new observation lines print counts only.
  - Every new write carries `tenant_id`, and so does the new `_state` read. The probes' `before` uses the incumbent `_row`, keyed on `delivery_id` alone (A9, a nit).
- **10 (lean).**
  - `SeededWire` is a six-line subclass of the existing `FakeWire`.
  - Each helper carries its load, and the four `ponytail:` ceilings are named.
  - Two ceilings are not named: A2 and A5.

## What a person sees
Nothing. The unit renders no member or operator sentence and touches no surface. The `RECEIPT_OBSERVATION` lines and the assertion messages are test output only.

## BLOCKING
**None.**

## Advisory
- **A1. After G-A3 moves to AMBER, no RED row carries the founder-owed twelve.**
  - The ledger's completion law quotes design §0: "Functional completion = the capability ledger (§2.1) has no red row". After this move it would stop counting the twelve's absence.
  - Evidence: at the base, a grep of the ledger for `named condition|twelve|12 named` finds only G-A3 (RED). My in-memory check shows the AMBER draft passes with 0 refusals.
  - Cure: in the same landing, append one RED `ac` row for the twelve. It would have mechanism `—` and the capability "AC-3's twelve named per-channel conditions as mandatory members of G-A3's generated coverage; the founder publishes them (ruling 149)". Its id goes at the end of `CAPABILITY_LEDGER_IDS.txt` and the counts are regenerated; the ledger's rules admit this.
  - If the hand instead reads AMBER as enough, it should say so in the landing and the digest as the question it is, because it bears on ruling 108's completion claim.
  - Separately, the draft's evidence placeholder must become a tracked path or be empty; as written it is refused (measured).
- **A2. Each guard gets one probe, in one column and one direction.**
  - My D2 (`endpoint` made mutable) leaves the whole module green, and my D3 (first-fetch backdating allowed) leaves the pair witness green.
  - By reading, the db-apply gate covers both (`apply_harness.py:1091–1094`, `:1148–1153`; not run by me).
  - Cure: either name the ceiling with a `ponytail:` comment that points at those lines, or reach the whole predicate:
    - one write per immutable column (the live `to_jsonb` keys minus the mutable array parsed from the same 0089 text `_law()` reads);
    - the backward direction for the accept-moment and first-fetch guards.
  - It is about a dozen lines, with no new database class.
- **A3. The ninth origin is not accounted for by assertion.**
  - The docstring at line 632, "Every (from, to) over the store's states", is broader than the 8 × 9 loop.
  - The model's comment "The one state no Phase 1 row may hold" is broader than the truth: the store admits read on in_app, push and voice, as the test's own `ponytail:` says.
  - Cure: assert per channel that an INSERT at `confirmed_read` is refused naming `delivery_honesty_ceiling`. Then all 81 cells per channel are accounted by membership (72 walked, 9 unplaceable). Say "8 origins × 9 destinations" in the docstring, and "no sms or email row" in the comment.
- **A4. Two predicates in the model are looser than their sources.**
  - `store_move`'s ceiling is `to == READ and channel in CHANNELS`, not 0006's own predicate (read only on in_app, push and voice). The `ponytail:` upgrade (adding in_app to `CHANNELS`) would make the model contradict 0006; it would fail loudly, not silently.
  - `upward('failed', 'queued')` is `True`: a move from an off-ladder state to queued or sending counts as upward. A future re-queue edge (G-A10-b) would then be reported as "a pair coerced a row upward" beside the edge mismatch.
  - Cure: transcribe 0006's predicate, and start the evidence ladder at `dispatched`.
- **A5. Record how "valid event sequences" was read.**
  - Record the maker's reading and the measured split in the landing and in the ledger row: of 1,000, 376 sms and 610 email sequences are wholly lawful, and 216 and 184 of those carry no word.
  - That way the founder sees how "valid" was read. If he reads "valid" as lawful-only, drawing only admitted words per state is a small change, and both can be kept.
- **A6. The seam test's standing.**
  - No product sabotage can redden it, so by ruling 110's letter it is "nothing caught".
  - The doctrine's §8.6 precedent keeps it: the two a11y disclosure pins, V013 and V014.
  - Cure: the landing names it a disclosure pin, so a later deletion sweep does not remove the one in-code record that the twelve are absent.
- **A7. The queue.**
  - Brief the send-crash builder (G-A10-a) to run this module, since its `run_send` claimant lock and `claim_for_send` WHERE are driven by the sequence witness.
  - Docket that G-A10-b's likely edge out of `outcome_ambiguous` reds this module by design, until `LAW`, `STORE_EDGES` and `GUARD_PROBES` are re-derived in that landing.
- **A8. Two DL-1s in one tree.**
  - This unit's landed comments say "DL-1": model:12 and :15; test:13, :56, :175 and :600.
  - The queued send-crash plan names its witness `test_DL_1_a_send_REFUSED_past_its_COUNT…` (PLAN-V4:972, in `test_send_deferral`).
  - Cure: cite "G-A3 (ruling 149)" in these comments instead.
- **A9. A tenancy nit.** The probe loop's `self._row(delivery)` (lines 702 and 713) reads by `delivery_id` alone. Cure: use `self._state(card, delivery)[0]`, which carries its tenant.
- **A10. The failure print.**
  - The assertion at line 807 and an exception from `run_send` (805) print no seed and no block index.
  - "Minimal failing prefix" means the shortest failing prefix of the first failing sequence, not a shrunk counterexample.
  - Cure: add `seed {SEED}, block {start}` to 807's message, and word the phrase as it is.

## Could not verify
- **Doctrine S2.** I ran no E\* test under any sabotage, and neither did the maker. Whether each new witness is KEEP or REDUNDANT is not established.
- **The db-apply gate.** Its coverage of D2 and D3 is established by reading `db/apply_harness.py` only; I did not run it.
- **CI (Python 3.12 on Linux).** Not run. Whether `random.Random(str)`'s stream, and so the seeded plans and the sequence indices a failure prints, is identical on 3.12 is not established.
- **Idle and CI seconds.** Not measured. Every sample ran under load1 3.1–8.2, with other agents' containers up.
- **r17 (`d3c31be4`).** The module was not run there. By diff, r17 changes `notify/freeze.py` and `notify/templates.py`, not `send.py` or this module.
- **The send-crash unit.** Its effect on the sequence witness is not established, because it is not built.
- **Store tenancy.** RLS and the `spine_app` role are not exercised by these tests. I established nothing beyond the catalog read.
- **The twelve named conditions.** Nothing about them is established.
- **The maker's other runs.** Its `test_send_worker`, `test_cascade_cancel` and `test_tenancy_guard` runs at `6f2cfdaa` were not re-run by me.

## Closure
- **Container and port.** `spine-intake-test-pg-4746` was removed by `db_util.stop_db` (`docker rm -f -v`) at each class cleanup. `docker ps -a --filter name=spine-intake-test-pg-4746` prints no line, and port 10247 has no listener.
- **Volumes.** There are four dangling volumes, created 2026-09-12 and 2026-09-15. None is from today, so none is mine.
- **Processes.** No process of mine is running (`ps` for my scratch path: none).
- **Scratch worktree.** Porcelain was 0 at the tip; `git worktree remove` exited 0; `worktree list` shows no 4746 path.
- **Scratch left under `<S>/4746/`:**
  - `run.py`, `catalog.py`, `simulate.py` and `ledger_draft.py`;
  - `runs/`, with every log and summary;
  - `sigma/`, with the five maker diffs as I applied them (each `cmp` 0 against the maker's file) and my two sabotages: `door-sigmaD2-0089-endpoint-made-mutable.diff` (`430d3552…`) and `door-sigmaD3-0089-first-fetch-backdate-allowed.diff` (`11806bae…`).
- **Walls.** No other agent's container was touched. I used no network and no `gh`. No walled path was opened, and no search printed a walled line.
- **Harness refusals:** none.

SAFE
