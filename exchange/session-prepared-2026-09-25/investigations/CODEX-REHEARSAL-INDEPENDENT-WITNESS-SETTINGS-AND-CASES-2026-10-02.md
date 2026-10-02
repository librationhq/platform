## First return: settings, API and 26 witness cases

T0/off cliff; requested GPT-6.1 Sol High, without serving-telemetry evidence. The complete brief/A1 and corrected plan/reviews were read. **No code, file write or execution occurred.** These proposals await root registration and the next bounded assignment.

### Exact exercise settings

These labels are proposal labels, **not PS IDs**. PS-69/N7 and PS-70/M2048 remain unchanged.

| Setting | Exact proposed value and units | Consumer, purpose and revision trigger |
|---|---|---|
| Supervisory limits | **60 seconds per case**, including **5 seconds cleanup**; **1,800 seconds per complete 26-case run** | Owned child-process supervisor. Cleanup budget:2s graceful,2s termination,1s kill/reap. Exceeding a bound is ERROR, not a product verdict or permission to increase it. Revise through root if measured setup/cleanup requires it. |
| Forced concurrency | **2 claimant processes**; **3 A/B/C workers** for publication controls | Actual PostgreSQL claim race; actual request/start-gate interleavings. Events/barriers establish ordering; elapsed sleeps establish nothing. Revise if process or gate topology changes. |
| Owned fixture | **1 uniquely owned PostgreSQL instance;26 isolated case databases** | Test-local adapter, authenticated setup/custodian and non-owner runtime sessions. No fixed-worker container or port reuse. Ownership/setup failure is ERROR. Exact commands and dependencies require later review. |
| Local endpoint | `127.0.0.1`, OS-assigned port, HTTP/TLS=false, `/v1/chat/completions`; model `LOCAL_FAKE_ACCOUNTING_V1`; reasoning `medium` | Real factory/client against an explicit loopback fake. Synthetic key literal `LOCAL_FAKE_NOT_A_CREDENTIAL`; never retained in receipts. These settings cannot satisfy REAL. Endpoint/factory changes require requalification. |
| Synthetic charge basis | Currency `TEST`; input ceiling **65,536 tokens per slot**, completion ceiling **2,048**; input/output rates **1/1,000,000 TEST/token**, cached-input rate **1/2,000,000**; other/shared charges **known0** | Exact rational accounting only. Fake input basis conservatively assigns at most one token per serialized UTF-8 byte and refuses bodies above65,536 bytes. No tokenizer or real billing claim. Any mapping/fixture change requires reviewed replacement. |
| Allocation fixtures | Allocation **1 TEST**; prior incurred **1/10**; bounded pending liability **1/5**. Insufficient-allocation variant **7/10 TEST** | Seven-slot tranche is **7392/15625 TEST**. Assert exact liabilities and unused headroom; a second tranche cannot reuse it. Unbounded UNKNOWN is a separate refusal fixture, never zero. |
| Numeric frames | `(input,output)`: `(12,0)`, `(12,absent)`, `(absent,0)`, `(12,5)`, repeated `(12,5)`, `(12,8)`, regressive `(12,4)`, overrun `(12,2049)` | Observation/parser/accounting consumers. Cache4 is a subset of input12; reasoning2 is a subset of output8. No double counting; malformed/null/boolean/negative/exponent lexemes remain separately identifiable. |
| Stream fixtures | Canonical synthetic SSE frames; terminal `data: [DONE]\n\n`; accumulated-stream fault **8 MiB+1 raw bytes** | Actual client framing/read path. Preserve source4MiB read bound and8MiB accumulated bound; do not shrink them. A complete-event bound must not be inferred merely from `readline`’s size argument. |
| Prompt accounting | System `"Aé"`; user `"𝄞BC"`: **5 Unicode codepoints**. Mixed usage: missing input with known output **0** and **8** | Actual PR247 A/B consumers. Verify character estimate and preservation of known output; the single estimated flag remains limited. |

The inherited **6.0s progress,30.0s hard and4.5s card-landing** settings retain their source meanings. They are neither new performance thresholds nor money bounds. Root must bind their registration/status explicitly to this consumer. Watchdog expiration cannot count as successful forced ordering.

### Test and fixture API

Allocated module: `packages/spine/tests/test_rehearsal_accounting.py`.

Use `unittest.TestCase`, with exactly26 named `test_*` methods corresponding to T01–T26 below. Flat discovery and normal package invocation are source-bound; actual collection/import remains NOTRUN.

The accepted source interfaces remain:

- `prepare_fixture(setup_connection, fixture_bytes, admission_evidence, custody_grant)`
- `open_fixture_session(receipt, authenticated_connection)`
- `prepare_rehearsal`, `run_rehearsal`
- `validate_custody_binding`
- `import_validated_custody_grant`, `bootstrap_store`, `validate_store`
- `reserve_execution`, `post_start`, `append_observation`, `reconcile_execution`

B must freeze their concrete keyword/return contracts before witness code imports them. Tests require observable immutable execution/attempt identities, exact rational amounts, publication/admission records and append-only observations—not caller-supplied “approved” flags.

A test-local `_OwnedPGFixture` will allocate unique resources, retain immutable resource ID/ownership nonce, apply the authorized sorted migration/version-SHA path and open distinct authenticated sessions. It will clean up only resources whose ownership still matches. **It will not call `db_util.start_db/stop_db`**, whose fixed-resource deletion and superuser/GUC setup do not meet this contract. Missing dependencies or safe ownership produce ERROR, not skip/green.

A closed test-only boundary probe needs these checkpoints:

`reserved`, `permit_commit_ack`, `before_L`, `after_L`, `block_published`, `before_block_persist`, `request_entered`, `first_byte`, `terminal`, `local_close`.

Every blocking probe operates outside S; no callback/logging/database/network work runs while S is held. Probes do not replace factory, prompt, parser or ledger behavior and cannot authorize REAL. Use original execution/attempt/sequence IDs throughout.

### Natural response fixture

Serve valid synthetic JSON through the real factory/client and `parse_response`. Every claim carries confidence1.0 and an explicitly synthetic rationale.

- U1: relevant=true, emergency_like=false, person_implicating=false.
- U2: leaf `access.entrance`, validated against the actual fixture vocabulary.
- U3: frozen graph release; candidate `fc2-entr-library-access`, rank1/score1.0, no_match=false.
- U4: urgent, safety_adjacent=true, person_implicating=false.
- U6: empty missing list, null drafted question.
- U7: fictional locked-library description; responsible_team/priority=null.
- U8: affected entrance entity; group `campus access users`.

Use the complete165,675-byte fixture, including24 nodes/48 edges, original seed tenant and NULL activation. Only admission/custody authority seams are explicitly LOCAL_FAKE. Natural report/taxonomy/graph/prompt readers and prior parsed claims remain real. Database presence or labels establish no legitimate ratification.

Response framing is `data: <UTF-8 JSON>\n\n`. Body digest assertions use the bytes actually serialized/transmitted by the client, preserving its encoding behavior rather than hashing a reconstructed approximation.

### Finite case manifest

Each case must reach its intended positive path before a mutation/fault can earn discriminating red evidence.

| Case/method suffix | Observable predicate and rejected fault |
|---|---|
| T01 `installation` | Actual migration version/SHA, four tenant relations and FORCE RLS; reject missing/changed installation. |
| T02 `sessions` | Authenticated non-owner, dedicated idle/autocommit sessions; reject wrong tenant, privileged, busy or shared connection. |
| T03 `custody` | Protected installed fake binding validates; reject caller approval metadata, missing custody and generation mismatch. |
| T04 `parallel_claim` | Two processes yield one owner and exact reservation; authority/card/execution duplicates and reused headroom refuse. |
| T05 `recovery` | Complete conservative predecessor liabilities survive; missing predecessor evidence stays UNKNOWN, old authority cannot rearm. |
| T06 `reserved_death` | Death after reservation retains encumbrance; replacement process admits no request. |
| T07 `blocked_request` | A stalls inside actual request while holding G; B publishes through S; C refuses despite delayed/failed persistence. |
| T08 `B_before_L` | Permit committed, then B precedes L: no request; consumed liability retained until proved no-entry. |
| T09 `L_before_B` | L precedes B, first byte delayed: original admission retained; every later admission refuses. |
| T10 `commit_uncertainty` | Lost acknowledgement after committed/rolled-back permit: no request, conservative ambiguity retained. |
| T11 `admission_death` | Death immediately before/after L and during request destroys permission, never liability. |
| T12 `factory_positive` | Real factory/client reaches loopback endpoint; exact body/route/settings and transmitted digest agree. |
| T13 `substitution` | Changed factory, bundle, route, body or settings refuses before first write. |
| T14 `fixed_slots` | Duplicate, U5, eighth/unknown step and execution re-entry create no additional admission. |
| T15 `transport_faults` | HTTP refusal, stall and EOF retain correct entry/uncertainty; terminal is not settlement. |
| T16 `presence_zero` | Known0 differs from absent/null/partial fields; missing usage never becomes zero. |
| T17 `cumulative_subsets` | Repeated cumulative values replace; regression becomes UNKNOWN; cache/reasoning subsets are not added twice. |
| T18 `provenance` | Raw numeric path/type/lexeme, original attempt and sequence persist; misbinding/conflicting replay refuses. |
| T19 `late_overrun` | Late2049 output retained without clipping on original attempt; block prevents later starts. |
| T20 `natural_pass` | Complete fixture and seven real parsed responses produce natural later prompts containing earlier claims. |
| T21 `gate_reawait` | U1 gate avoids later requests; U5 absent; same-slot re-await makes no duplicate POST. |
| T22 `fixture_interval` | Seed/NULL activation and complete frozen rows survive; report/release mutation or lost immutability refuses. |
| T23 `mode_refusal` | Default has no provider; REAL missing each required fact/authority refuses. |
| T24 `cleanup_liability` | Card landing/local cleanup cannot settle uncertainty, reopen permission or replay. |
| T25 `prompt_estimates` | Actual A/B paths count both Unicode turns and preserve known output0/8 with missing input. |
| T26 `receipt_isolation` | Whitelisted numeric receipts exclude synthetic header/key/reasoning canaries and whole frames. |

### Handback and remaining gates

A1 resolves the parser and helper source requests; **no additional source request is presently indispensable**. Safe owned setup remains a proposed adapter whose exact commands, dependencies, ownership checks and cleanup need later scoped approval.

Normal gate collection, actual PostgreSQL behavior, factory/transport evidence and adversarial/bypass proofs remain measured obligations. Missing-module/setup errors alone are not discriminating red witnesses. No arbitrary hostile-copy containment or real authority is claimed.

Await root’s settings registration, API check and bounded write assignment. B remains source maker; F/root remain different checkers. R138/R143, Q22/Q33 and every held-source/runtime/provider/private/paid boundary survive.

## A2 controlling witness correction — 2026-10-02

T0/off cliff; record preparation only. This append preserves the original11,343 bytes and retains exactly26 cases with the explicit subvariants below. All controls remain NOTRUN. Requested GPT-6.1 Sol High; no serving telemetry. Root’s complete16,343-byte brief/A2 and different F’s4,376-byte review were read. No executable witness, source implementation, role/custody grant, fixture seating or runtime result exists by this correction.

### Monetary retention is independently asserted

Keep T19.cap_only=(input12,output2049), charge2061/1000000 TEST. It breaches M2048 but remains below the slot reservation67584/1000000 TEST; it earns no monetary-overrun witness.

The following new literal fixtures and their expected quantities are **UNREGISTERED**, pending root’s R209 append. Existing rates/allocation fixtures retain their earlier proposed status. Standard-library Fraction arithmetic independently reproduced both F examples: uncached65536/2049 costs13517/200000 TEST, exceeding one slot by1/1000000; uncached65536/228961 costs294497/1000000 and gives a1.000001 TEST known-plus-retained subtotal. Select the first as the minimal slot-overrun control. For the pool/subset control, independently choose output228963 with cached-input4 and reasoning-output2: the cache discount restores the same294497/1000000 charge, while reasoning is already included in output and earns no extra charge.

| Existing case / added subvariant | Exact fixture and independent expectation |
|---|---|
| T19.money_slot | Input65536, output2049, cached0, reasoning0. Preserve13517/200000 TEST on the original attempt; slot excess1/1000000 TEST. With prior1/10, pending1/5 and six remaining slots, subtotal773089/1000000 TEST: below the pool allocation. |
| T19.money_pool_subsets | Input65536, output228963, cached4, reasoning2. Charge=(65532+2+228963)/1000000=294497/1000000 TEST. Preserve prior1/10 + pending1/5 + six slots405504/1000000 + this charge: subtotal1000001/1000000 TEST, exceeding allocation1 by1/1000000. |

For each subvariant, assert original execution/attempt/sequence and raw numeric evidence; the full exact charge; all separately pending liabilities; immutable prior observations; and refusal of later admissions. Terminal/local close cannot erase additional uncertainty. The displayed subtotal is before any additional unresolved liability, not a settled invoice or assumed zero residual.

Both monetary fixtures also breach the output cap. No isolated money-trigger witness is claimed. Deliberately clipping the recorded charge to the reservation, omitting the charge, losing pending liabilities or double-counting cache/reasoning must fail the independent numeric/state assertions even when cap blocking still succeeds. A blocked flag alone is insufficient.

### Effective privileges, headroom and natural fields

| Existing case / explicit subvariants | Required actual result and durable-state oracle |
|---|---|
| T01.allowed_runtime / direct_ledger | Correct authenticated non-owner runtime successfully uses permitted fixed reservation/admission/observation operations. Direct INSERT/UPDATE/DELETE attempts against each ledger relation, origin creation and observation UPDATE/DELETE refuse; compare privileged before/after snapshots and immutable event digests. Catalog flags alone cannot pass. |
| T02.effective_scope | Invoke the actual fixed privileged operations under valid runtime authentication with wrong/null effective tenant and mismatched supplied tenant/pool scope. They refuse without reaching/mutating the protected seed fixture/allocation. A preflight rejection alone cannot satisfy this subvariant. |
| T03.immutable_origin / custody_replace | Runtime attempts to alter allocation, period, scope, generation or origin and to install/replace its approved custody binding refuse through the concrete storage/installer paths. Approved binding and durable origin remain identical; caller metadata cannot substitute for trusted installation. |
| T04.initial_headroom | Place allocation7/10 TEST here: prior1/10 + bounded pending1/5 + tranche7392/15625 cannot fit. Refuse before new reservation/admission; pending liability and allocation remain unchanged. Keep parallel/duplicate controls separately named. |
| T22.sealed_reader_writer | Natural readers succeed through the correctly authenticated runtime session during the sealed interval. Runtime INSERT/UPDATE/DELETE against report and every consumed release/taxonomy/graph relation refuse; observed complete fixture digests remain unchanged. Successful reads precede negative mutation claims. |
| T23.prior_unknown / shared_unknown | Separate REAL-refusal subvariants: unbounded prior liability; unknown shared charges. Neither is zero, bounded pending1/5 or missing-authority shorthand. No reservation/POST permission is created. |

T02.cross_tenant_existing additionally requires a separately authorized second synthetic tenant/pool fixture and authenticated session to challenge actual cross-tenant visibility/operations. Its identity, rows and seating permission are not supplied or assumed here. Without them this subvariant is setup ERROR, never a skip/PASS; the positive frozen fixture retains its original seed and NULL activation. Wrong/null effective-scope controls do not manufacture that second fixture or prove arbitrary hostile-host containment.

The natural U1 JSON field is **campus_relevant=true**, not relevant=true. Preserve emergency_like=false and person_implicating=false. Keep access.entrance and fc2-entr-library-access; their physical rows/admission remain unproved. No graph reconstruction occurred.

B’s independent literal API freeze/compatibility check precedes imports. Owned adapter commands, dependencies, protected installation and cleanup still require later scoped review. No new policy question, code, test/import, DB/container/provider/private/held/Git activity or Q33 retry occurred. PS69/70 alone are registered; every other proposed value remains unregistered. All holds survive. Stop for preservation and different checking.
