# Independent review two — three Holds server bindings

14 September 2026. T0/off-cliff, report-only. I authored none of the eight changed files. This is an independent review of audience discharge, notice ending, overdue-task review/final binding and the direct stale-task race cure. Inherited Notice/freeze/contact/Dispatch components are dependencies, not newly reviewed implementations. No maker verdict, the other reviewer’s verdict or maker test count supplies this conclusion.

**No material refusal remains in the exact eight-file delta under the supported READ COMMITTED transaction/writer contract. The source receives bounded approval with CONTRACT-PRECISION.md controlling the two overstated contract claims. This is not full R6, platform, oracle, door, enactment or deployment acceptance.**

## Exact subject

| Artifact | SHA-256 |
|---|---|
| Eight-target own-delta.patch | `0d4ae276d5a99db2518ae1c1c98fcd37940affce29424ef74efde83ebf50f485` |
| Cumulative31 candidate.patch | `88a5499af1e7a40be362a5c919051c22b7da0f2fe715ebdb2373fa9338a0a6d8` |
| source-manifest.json | `e13772753b8bdf15d76f1b46e3addb15adbdca1a835a1c4e92c5ca8c726288a2` |
| Base composition patch | `311ff185c750d2a26f6f90155d6f3f15b843398242b12547c59beaae44b342fe` |
| Base composition manifest | `2cd0f4a05434b9a9e8162ec507d540ace99589d44f4a063e2a26fecc82fbc32b` |
| API source | `b223c9c72dbd2529fc1eb24f0f573cf773ebb3eef4016c6b28c05168c5ace09c` |
| Holds review helper | `aec8c9d71a0af20454ad4e978e7bdaa0f6731d2bd658c32d0719790e763e3304` |
| Escalation source | `079cad9b3e0759412380d03f6e3bf98ba8248135b562c012cab4501123869855` |
| Notice lifecycle source | `d40c8676ae042dd3f0e73e0b51c71e4d3dc6dad56c7784ceb80ea01bf2c5d950` |
| Protect source | `f495ea001f8af60d60c99b70b2e5df6a947b6765100c35065a57cbd623d8deb6` |
| CONTRACT-PRECISION.md | `2a2320c46f844aa3190c92ddd25b9c5a00b73632d9ffd991e3954993cb3efb1e` |

I verified all 31 candidate sources, exact actual originals/absences, all 21 separately frozen originals, and the listed dependency artifacts. The 23 inherited base targets outside the delta retain their exact candidate bytes. Both patches independently reconstruct all8/all 31 targets at zero fuzz, and all source/original bindings were rechecked after execution. `_open`’s full function text is unchanged, SHA `859b8342d74bea1f35c34e282e98b74397f94a45c29a42ea0a6c81c09a8efd0a`. No actual source, Git state, prior report, parked package or protected lane was changed.

## Source findings and contract precision

Each final shares one transaction with reconstructed current review, HMAC comparison, the existing business performer and result verification. Missing commitments cannot take the previous reason-only route. Preparation does not perform the act. Target IDs, exact raw reason, proposed stored reason where applicable, all five current actor fields and hidden approval/state/membership inputs participate in the distinct Holds HMAC domain. Equivalent configured tenant UUIDs are compared by UUID identity in database receipt checks while the configured/public actor spelling remains exact. Path UUIDs retain canonical route parsing; audience index keeps its existing integer semantics.

The discharge lock order is sorted associated notices, audience UPDATE lock, then fresh membership. Ending locks its notice, sorted deliveries and audience. Task resolution locks the complete selected task set in UUID order, locks its card UPDATE, and rereads membership without acquiring new child locks while holding the parent. Cardless tasks lock only themselves. The parent UPDATE locks conflict with FK key-share insertion checks; READ COMMITTED makes a fresh membership statement see children committed during a preceding wait. The helper explicitly rejects other isolation modes. The actual database constraint query in my probe confirms event staging references the literal and tenant tables, not a hidden card FK: those remaining FK waits are covered by the explicit literal/directory locks before authentication.

The current cookie is reauthenticated after business, literal and directory waits. Full actor equality is checked against both locked directory state and fresh authentication. Even a changed-state/missing-target branch reauthenticates after its wait. The error path propagates through the transaction context, so a detected mismatch does not leave the business write committed.

The direct stale-task cure uses the same set/card/fresh-membership order inside its own enclosing transaction. It preserves raw notes and default `None` returns. The HTTP helper’s second call into that protocol is reentrant on its own locks. The mixed direct/HTTP test below establishes serialization and the difference between an honest intermediate receipt and the later overall card state. The unchanged `_open` inserts/deduplicates a task before its card update; the added maintained tests exercise both supported arrival orders and the original two-resolver defect. I inspected these tests but do not count the maker’s 103 methods as my execution.

The actual discharge and notice stores assign the tuple returned by their immediately preceding INSERT RETURNING to the optional result. They do not query a newest or matching historical row. The result helper checks persisted content, target state and expected actor/reason/count; the task result checks the actual updated task tuple and protected card state. My plausible wrong-task result probe rolls back the current target, while a normal discharge with a prior identical event returns the newly inserted stage.

**The result helper is not universal internal fault containment.** An arbitrarily substituted older event with otherwise identical target/content/state can pass its checks. This follows directly from its persisted-row/content comparison without an independent per-operation freshness identity. My tests do not assert that substitution is rejected. The exact trusted store’s direct RETURNING association is part of the qualification basis. CONTRACT-PRECISION correctly narrows the README’s unrestricted “An incorrect result rolls back” claim; the specific mismatches tested here do roll back. No new mechanism is justified solely by pretending the trusted store can be freely replaced while its qualification remains valid.

I independently accept the reason precision. Discharge/ending must submit the exact raw decoded string, validate the raw echo and the separately returned Python3.12 strip projection, and display the stored representation honestly. A finite exact cross-runtime relation check is compatible with preserving the raw request; JavaScript `trim` is not an equivalent substitute. Stale proposal/result contain only `reason`, unchanged raw, and no `recorded_reason` field should be invented. These are consumer validation obligations, not new server predicates or completed client work.

## Independent actual-PostgreSQL evidence

Five independently authored methods, eight principal scenarios, passed in 16.303 seconds on Python3.12.14 and the existing PG18 image. I reused only the established fictional fixture/setup and lock-observation helpers, not the maker’s test methods. Lock waits were established with actual PostgreSQL blocking PIDs.

| Probe | Actual result |
|---|---|
| Discharge and notice ending wait on an event-literal row; cookie expires during that late wait | Both 401; original target state; zero staged events |
| Operator display name changes while each of the three final acts waits on a business row | Each old review 409 without mutation; fresh review names the changed actor, has a different commitment and completes 200 |
| Reviewed HTTP resolution holds the task set while a direct caller resolves another task | Direct caller blocks; first receipt truthfully says stale_pending=true; after the second finishes the card is `(false, 0 open tasks)`; direct default result remains None; no event invented |
| Discharge audience index−3 through uppercase path UUID, Unicode edge whitespace and an existing otherwise matching stage | Normalized-reason substitution 409; exact raw final 200; canonical path target and index preserved; raw echo and Python projection correct; response references the new actual stage, not the earlier matching one |
| Performer returns a structurally valid persisted tuple from another resolved task with the same actor/reason/card | 500; current task and stale flag roll back; no stage; prior task unchanged; unmodified retry with the original review completes 200 |

Worker 4290 was checked absent before creation. The owned fixture used loopback 9791, 1GB/2CPU/256PID bounds, `--pull=never` and label `r6-holds-reviewer-two-4290`. Finally cleanup checked that label and verified the container absent. No other container was changed. The first default-sandbox attempt stopped at Docker inventory before setup; `startup-sandbox.txt` preserves it. The subsequent narrowly escalated run succeeded. The inherited Starlette/httpx deprecation warning remains in the capture; no package installation occurred.

## Independent D10 classification

The selected boundary is the wording packet lines38–48; selection is not source/guard enactment. New text remains maker-proposed, independently classified here, never founder-authored by inference.

| Exact new text | Classification and behavioral basis |
|---|---|
| “This review cannot be used for this action. This attempt did not record the action. Review it again before confirming.” | Delegated routine refusal/recovery. This current rejected attempt is read-only or rolled back; it makes no claim about a prior uncertain request. No permission or policy changes. |
| “No open escalation task is readable for this action in this campus.” | Delegated routine state/access limitation. Same response for absent, cross-campus or already-answered task; exposes no other campus identity and preserves the existing 409 class. |
| “The task set changed. Read the current tasks before resolving this escalation.” | Delegated routine concurrency/recovery instruction. Describes the fresh-membership refusal and requires another current review; grants no cancellation or automatic resolution. |
| “Escalation resolution requires one enclosing transaction.” | Routine internal primitive requirement. It states the newly enforced engineering precondition needed to retain the locks; it is not a new human authority or reason requirement. |
| “Escalation resolution requires READ COMMITTED isolation.” | Routine internal primitive supported-mode requirement. Other modes refuse; it makes no unsupported snapshot guarantee. The HTTP review intercepts unsupported mode with its generic refusal. |

“The recorded Holds action could not be verified.” is a new internal RuntimeError diagnostic, not a new successful response or proposed public explanation; normal production error handling returns 500. Its implementation does not justify the universal claim discussed above. Existing reason refusals retain their existing authority and limits. The changed tests’ generic state refusal assertions still check in-flight/served/discharged eligibility and no write; removing the earlier “never will”/state-specific route hint does not establish a permanent send ban or ratify old inaccurate prose.

## Limits retained

The terminal I1/I5 gaps, merge/proof correctness, possible prior stale flags with no open tasks, later notice creation after discharge, and truthful operational reconciliation remain platform obligations. This delta does not backfill old state or establish any absence of affected data. It does not prove that a served audience received guidance, that a task’s incident was fixed, that a discharge permanently bars sends, or that a staged event folded into the chain.

The actual Holds UI has not acquired the selected native review design from these server edits. Browser-independent/durable operation identity, unknown-outcome reconciliation, navigation recovery, complete outer-review/actor history, historical receipt reconstruction, and the selected R3/handoff/10a implementation remain unfinished. No legacy handoff wrapper is accepted as a substitute. The current one-way supported lifecycles and explicit isolation mode are the boundary; arbitrary privileged SQL edit-and-restore history and future reopening/authority epochs need their own qualified binding.

This review ran no full oracle, protected scanner, real-data/provider service, production deployment or formal door. No new source approval of inherited components is implied.

## Evidence bindings

All following files are under this report’s reviewer-two directory. `verification.json` SHA `20a198cc9bad6593d149ba3e54b850406cb181a3f04141aac71223f05f45ce85` records exact source/original/dependency/doc hashes, `_open` equality and execution bounds.

| Evidence | SHA-256 |
|---|---|
| source-verification.json | `3fb54cc4aa2fc494595e2ca954c727d721ae23038472cd42f9eb8d1f6ea5d226` |
| probes.py | `156344fa9fe87edc87688ff9b4e2df2587d674bf46a52d2b1404e256d020e439` |
| run.py | `e6de61f37e9ebc778bd9dc3b23e7bd3bf95c258f7421d26f5c5193fb6d721856` |
| probe-results.txt | `38ec7b62d90a597e1168a342f8bfa2ed8e3def04f7f011525817f93e72389f67` |
| observations.json | `b271cf4db991b555c0f950238eabc835627dc7920ff5f1a745c6a7407cbddd94` |

Exact finite test command: `/private/tmp/libration-r6-py312-olh27u7l/bin/python -B exchange/r6-holds-review-binding-2026-09-14/reviewer-two/run.py --worker 4290`. The runner verifies the frozen candidate before loading and runs only this independent class. A repeat requires fresh ownership/port checks and the same bounded Docker authorization.

Bounded source-review verdict for the exact eight-file delta: SAFE TO LAND
