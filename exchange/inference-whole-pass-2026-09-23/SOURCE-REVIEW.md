# Independent whole-pass source review — 2026-09-23

Reviewer: `/root/whole_pass_independent_review`; I authored none of the candidate sources or tests. T0, off-cliff, report-only review of prospective T2 fictional execution. The only artifact I write is this report. No target module was imported, no target SQL or tests were executed, and no Git, canon, provider, production or parked-package action was taken.

**Verdict: source correction is required before whole-pass qualification.** There are two new P1 findings below and one already-known predecessor dependency. This is not a runtime result or a landing review.

## Exact subject and instruments

`BINDINGS.json` SHA-256: `c14c2cc7bd5bfa0e7e4c5b8cd867552fe001068b2ebf53f8eef7b32ac14952a2`.

The subject is the ten Python successors and additive SQL in `candidate01/`, their eleven patches, README, STATIC report, selected predecessor implementations and the connected source/qualification/pass/receipt helpers. I read the changed control flow and SQL functions with their callers and relevant predecessor contracts. The manifest's 76 selected Python modules are an import inventory, not a claim that every unchanged product behavior was audited here.

Independent, isolated standard-library inspection using `/private/tmp/libration-living-loop-runtime-a616srbn/venv/bin/python -I -S -B` measured:

- 131 path/hash references in this binding, covering 111 unique paths; every declared hash and byte count matched. This counts this binding's structured references, not an unbounded recursive manifest census.
- All ten Python predecessor-to-successor patches exactly reproduced `difflib.unified_diff` of their named whole files. The eleventh patch exactly reproduced the SQL addition from `/dev/null`.
- All 76 selected Python sources parsed with `ast.parse`; eleven had an empty AST body. A static internal-import-name scan found no unresolved internal module name in the declared inventory. This is not an import or circular-initialization execution test.
- The seven replaced SQL function bodies were separately extracted and compared against their named predecessors. Their deltas match the described stage generalization, taxonomy ancestry, diagnostic field, breaker cause and current dependency check. SQL syntax and execution remain unestablished by this review.

Fresh door-pin command output included:

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
19c6fc0a82a088af9187140b6eb7cd487ab3a40eaf833ab08d9e736ec1838ac0  1_Vision.md
c14c2cc7bd5bfa0e7e4c5b8cd867552fe001068b2ebf53f8eef7b32ac14952a2  exchange/inference-whole-pass-2026-09-23/BINDINGS.json
```

## F1 — P1: a collected terminal can discard a known unconfirmed final observation

Evidence: `candidate01/composition.py:592–614` retains the exact `late_observation` and its UUID in a `DispatchReceipt`. If the original terminal committed but final-observation persistence fails or its COMMIT acknowledgment is lost, line 613 raises `DispatchUncertain(receipt)` with `settlement_status='committed'` and `late_status='unconfirmed'`.

`candidate01/pipeline.py:137–141` copies that receipt into the slot. `_collect_durable_stage` at lines 144–178 saves it only in the transient `state.receipts`, discovers the original terminal, and can successfully project its nonpositive run. It never reads, retries or otherwise disposes of `receipt.late_status` or `receipt.late_observation`. The collection loop at lines 248–261 handles a slot's error specially only when it is outside `Exception`; `DispatchUncertain` is an ordinary exception. Successful terminal projection therefore appends no unresolved attempt ID. Lines 282–287 can conclude the pass and return no recovery obligation, while `state.receipts` has no owner outside this invocation. The worker's additional recovery page at `worker.py:400–404` excludes concluded passes. Its remaining historical discovery cannot recover an observation that did not commit or reconstruct its lost UUID and final snapshot.

Concrete counterexample: a U2 watchdog terminal commits with a prefix count, the actual final observer supplies a changed count or a new refusal, and the final observation's INSERT/COMMIT is unconfirmed. Terminal projection succeeds. The pass may truthfully be degraded for the timeout, but it falsely treats this persistence obligation as resolved; the actual final evidence can be discarded while the process remains alive. Its loss can leave the effective spend based on the older prefix and can remove the evidence a later safety consumer needs. This is separate from the openly deferred Q5 event/queue/human consumer: the integration must preserve and reconcile the observation it already owns before that later consumer can use it.

Minimal cure: reconcile the existing typed final observation and **same UUID** under an owned short transaction using the existing exact-ID observation protocol. Treat confirmed persistence, known refusal and still-unknown outcome distinctly. Do not create another UUID, POST, terminal settlement or health sample. If confirmation remains unavailable, retain the actual protected typed receipt in a responsible live worker/recovery interface and expose the unresolved obligation; merely returning an attempt ID while dropping its uncommitted snapshot is insufficient. A human-facing pass conclusion can coexist with unresolved accounting/observation work only if that work has an actual continuing owner and cannot disappear from recovery enumeration. No new policy, event vocabulary, table or queue is demanded by this finding. Never claim that process death preserves facts which never committed.

Discriminating qualification: after an actual watchdog prefix, hold or fail final-observation persistence through the real driver. Exercise both committed/lost-reply and rolled-back/absent cases. Prove retry uses the original observation UUID and exact snapshot, stores one final observation, causes zero extra POSTs or health samples, updates effective accounting when confirmed, and retains an explicit owned obligation when the database remains unavailable. Also exercise a new final refusal with unchanged counts. Inspect the result after the whole worker collection/conclusion, not just the Flight helper in isolation.

## F2 — P1: the launch and collection lifecycle does not drain all started stages on process-control interruption

Evidence: the round's submission loop is outside the protected collector (`pipeline.py:222–231`). Its `Thread` object is not retained. The `except BaseException` branch marks `slot.ready` at line 230 even though an interruption of `Thread.start()` does not establish that no child was started: the operating-system thread may already be running while the caller is interrupted waiting for startup acknowledgment. A control exception can also occur between submissions, before line 231, without entering the collector at all. Collection itself has per-item protection but no round-wide `finally`; interruption between its iterations can likewise skip remaining receipts.

Only the wait body's exceptions are deliberately retained at lines 234–247. Marking a live slot ready lets the loop stop waiting before its target's own `finally` has executed. `_collect_durable_stage` can then see no terminal and record an unresolved ID, or the outer `run_pipeline` exception path can attempt an error conclusion before another launched stage finishes. The lease unwinds and the original exception propagates without transferring or draining that stage's eventual receipt. Its daemon thread may still be executing actual transport or settlement. The README's claim that every live receipt is drained on process-control interruption is therefore not established by this implementation.

Minimal cure: give the whole round one lifecycle owner spanning submission, wait and collection, with explicit owned thread references and a guaranteed unwind path. Preserve the original control exception; stop authorizing further launches after cancellation. Distinguish never-started, ambiguous-start, actually running and actually completed states. The parent must not publish a worker-completed event while that worker may still run. A launch/admission handshake can ensure a late or ambiguous starter sees cancellation before transport; an already-authorized child must still drain its actual receipt. Keep the existing Flight watchdog and settlement ownership. Unknown cleanup completion must be reported as unknown, not converted into ready/success or solved by inventing another wire timeout. A new executor framework is unnecessary to meet these obligations.

Discriminating qualification: interrupt after one parallel stage has actually started but before its caller finishes submission, between submissions, and between receipt-collection iterations. Include interruption while a child has an actual outstanding request. Prove no further dispatch is authorized after cancellation, every started child's real completion is drained or explicitly transferred, the original control object is re-raised, and the pass/lease cannot report orderly cleanup while a child still owns uncollected work. Include an ordinary, provably failed start separately; it must not be conflated with ambiguous startup.

## Known dependency — select the corrected ordered-observation SQL

The whole-pass manifest still selects `exchange/inference-ordered-observer-2026-09-20/candidate01/schema.sql`, hash `7f21e029998367e62474dc41fb5a5b42ee1b3f1f682f77bc8790ab2cbfba8402`, at `BINDINGS.json:556`. The whole-pass extension does not replace `inference_observation_follows`.

The preserved predecessor rehearsal already exposed `operator does not exist: boolean -> text` in `NOT (f->k @> previous_facts->k)`. I read the correction and its independent review. The reviewed source successor binds `candidate03/schema.sql`, hash `b9852faf293cf4b4c0969ad2b996baca5709f3d7bbcd1865274150ff524cf57a`, through `BINDINGS-v3.json`, hash `e243d22aca14ae66f562b95f79fc3620b1333616e1946a795b5fe3f62cb8a05d`; it parenthesizes both JSON operands. Update the whole-pass successor's explicit assembly/bindings to the corrected, independently qualified predecessor. Do not silently change this frozen manifest or inherit a runtime pass before that run actually finishes. This is one known dependency, not a third newly discovered whole-pass finding.

## Substantive source assessment and remaining proof

The existing pass/worker/Flight architecture is the appropriate integration home. The candidate avoids a second transport or health owner, preserves explicit fictional loopback scope and production refusal, and uses structural U5 without an attempt. I found no additional source-level defect in the following reviewed paths, subject to the two findings above and runtime qualification:

- The exact previous-round run map is checked before current-stage dispatch, with usable answers and valid model declines distinguished from immutable absence projections. The SQL helper checks captured ancestry, stage membership, the dependency DAG and scope/generation, and acquires the complete sorted current-head set before card/pass locking. Python then checks the same current candidates and transient typed claims under that owner. Expiry is checked again after relevant waits.
- The final `effect` path takes an exact conclusion ID and run map; it does not turn a concluded pass back into a transport grant. The machine tail additionally checks the current pass basis and receipt. Early human state changes prevent automatic card effects. Restart takes the retained head, projects only supported historical negatives and avoids rebuilding withheld positive rationale or resending requests. Advance-only completed-pass recovery remains intentionally narrower than replaying routing/drafting.
- `parse_captured_response` preserves the graph-release and entity/person-shape guards. U2 carries the captured taxonomy identity in `input_refs` while report ancestry remains in `source_refs`. Prompt construction keeps the existing source capture, prose minimization and injection boundary.
- The acceptance history correction uses database JSONB numeric equality for identity/metering/output, avoiding default-driver rounding of admitted integral-decimal history. It still binds the exact attempt, settlement, prompt, manifest and capture; exact historical retry is not current-use authority.
- The nullable diagnostic remains a closed local validation vocabulary tied by SQL to the permitted U3/U8 invalid-output cases. It does not become raw provider text or an extra health fact. The breaker projection depends on the actual immutable denied admission and no-call terminal facts, rather than guessing an outage from a local exception.

These observations are a source assessment, not proof of successful whole-pass execution. Necessary runtime discriminators include the seven-called-stage/U5 happy path; usable decline and mixed genuine negatives; graph/entity diagnostic roundtrips and wrong-step/outcome rejection; U2 taxonomy provenance; current qualification/source changes at each boundary; expired qualifications after lock waits; the exact concluded tail; human takeover; interruption/unknown COMMIT recovery; no duplicate POST or health sample; and decimal `1.0`/int64-limit history retries with changed-value refusal. Use ordinary restricted roles and the explicit fictional fixture grants; this source supplies no production grant.

The moved timer includes setup starting at `run_pipeline` entry, but neither its code nor this review establishes the complete intake-to-visible-console five-second journey, interruptibility of an unavailable database owner, or eventual operational readiness. Full Q5 late-safety consumption, the operator recovery surface, founder-reserved enactments and real-provider qualification remain separately owed. No claim of platform completion, production safety or landing readiness follows from this packet.

Next action: preserve this candidate and report; prepare a separately bound successor addressing F1/F2 and the corrected predecessor, then obtain independent source review and bounded whole-pass qualification. No founder policy question is introduced by these implementation defects.

**SOURCE REVIEW REFUSED — NOT SAFE TO LAND**
