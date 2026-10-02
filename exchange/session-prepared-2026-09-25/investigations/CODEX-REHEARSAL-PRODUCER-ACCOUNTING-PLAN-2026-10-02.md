# Rehearsal producer and accounting implementation plan — 2026-10-02

## Basis and status

Prepared at 2026-10-02 06:39:00 UTC. T0, off cliff; maker preparation under founder219/220 and PR261. Requested GPT-6.1 Sol High; served-model/reasoning telemetry is unavailable. This is a plan, with no implementation, runtime, fixture seating, provider request or measured cost evidence.

C is /Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923; P is C/exchange/session-prepared-2026-09-25. Product readings are exclusively origin/main f05c1bc6be77437b03643cf3e9b7aac83a8eb36b. Current records are read directly. The whole original 7,283-byte brief and its 10,705-byte A1 version were read; original-prefix identity matched. The subsequently admitted tenancy fragment is identified below.

Use the existing PostgreSQL substrate for a whole-tranche reservation, one exclusive active producer per allocation pool, and one-use admissions at the actual POST site. This avoids creating another local money ledger. Parallel response streams remain possible; first request writes pass through one start gate. Store identity, privileges, durability and the implementation of that gate require independent proof.

## 1. Scope and authority

PR261 accepts source/arithmetic scope only. PR235/238/239/245/247/251/258 qualifications remain: K3/Fireworks is the selected public road; medium reasoning has its ratified meaning; static fictional context is not ratification or seating; accepted prompt/accounting corrections are specifications; audit disposition is distinct from later capability triggers.

R138 allows lawful local fakes. R143 requires measured expected cost before the applicable fire; this plan supplies no first-measurement exception. Q22 remains gated. Q33 and every existing stopped/held source or execution remain held. The full824 allocation, admitted86 semantics, pass-cubed/twin work and policy completion are separate.

No-provider mode is the default. Local-fake mode uses the actual reviewed factory/transport with an explicit local endpoint and no real credential. Real mode refuses until the frozen service/account/custody facts, lawful fixture, registered settings, accepted implementation and fresh applicable fire authority are present. A public historical model name is neither account evidence nor current dispatch authority.

## 2. Exact proposed file and interface allotment

All entries below are prospective. Source maker, independent witness maker and final checker must differ. Root allocates those roles; this plan does not supply independent witness authorship.

| Proposed source | Exact ownership and change |
|---|---|
| NEW packages/spine/understand/rehearsal.py | Own prepare_rehearsal, run_rehearsal and immutable RehearsalSpec. Construct make_openai_compat_call internally. No caller-supplied call, factory, dynamic model, retry, fallback or queued rerun. Bind frozen fixture/settings/source identities and mode. |
| NEW packages/spine/understand/rehearsal_accounting.py | Own reserve_execution, post_start, append_observation and reconcile_execution; trusted store binding, locks, one-use permissions and numeric receipts. No provider credential or prompt/reasoning body persistence. |
| NEW db/rehearsal_accounting.sql | Four narrow tables and privileges described below. Installation/rollback contract belongs to source maker; root must bind its actual authorized schema-install consumer before implementation. No invented numbered migration or automatic execution is claimed. |
| EXISTING packages/spine/understand/provider.py | make_openai_compat_call220–291 receives optional rehearsal observer and only explicitly reviewed public request settings. Preserve the actual _turns34–50/body/stream_call construction. Explicit n/tier/overflow additions, if required by resolved service terms, must be separately visible in the implementation diff. They are absent today. |
| EXISTING packages/spine/understand/client.py | Optional observer at stream_call509–678: actual serialized bytes, supervised POST start at549, request outcome, numeric usage projection, terminal and local-close events. post_start encloses the real request call, rather than a distant pipeline marker. Observer None preserves the incumbent transport path. |
| EXISTING packages/spine/understand/pipeline.py | Apply only PR247 A: Prompt system+user character sizing while preserving Prompt; and B: missing output is tested independently of missing input, retaining known output including zero. These two previously reviewed accounting changes are disclosed outside rehearsal too. Preserve rounds, U5 omission, same-slot re-await, budgets, leases and landing behavior. |
| NEW packages/spine/tests/test_rehearsal_accounting.py | Independent witness maker owns actual factory/transport local-fake controls and durable-store/concurrency faults. This filename is an allocation, not proof of gate collection or executed coverage. Bind its normal gate consumer before implementation acceptance. |

No runs.py schema or CallResult-shape change is required for this cut. Existing ai_runs rows remain legacy estimates/aggregates, not billing settlement. Report, taxonomy, graph and session helpers are read through the existing prompt path; no new corpus sweep or full harness import is proposed.

### Closed inputs and output projections

| Interface | Required literal content and refusal |
|---|---|
| RehearsalSpec | Execution and applicable authority IDs; pool/store generation and allocation ID; fixture tenant/card/report/release identities and hashes; source/runtime bundle; mode; selected service/model/version provenance; exact host/port/path/TLS and reasoning; settings-record identity; allowed steps U1,U2,U3,U4,U6,U7,U8; count/completion bound; charge basis. Unknown required real-mode cell refuses REAL. |
| AccountTerms | Currency; exact rates and cache/reasoning accounting mappings; input ceiling and output/overflow semantics; other charge ceilings; already-incurred and unresolved liabilities; exclusive custodian allocation interval and headroom provenance. Missing current usage is UNKNOWN, never zero. |
| Attempt observation | Original execution/attempt/step ID, event sequence, event kind, serialized body length/hash, numeric-field path/type/presence/raw numeric lexeme/value, frame order, usage interpretation version and local terminal/write certainty. No authorization headers, keys, account identifiers, reasoning prose or whole SSE frames. |
| Run receipt | Reserved exposure, admitted POST count, immutable observation references, proved incurred amount, remaining possible liability, unreconciled fields, card-landing state separately, and next-write permission. Never label expected cost or settled invoice from a local close. |

The actual factory is fixed by construction and the reviewed source/runtime closure. A callable tag or source hash alone does not contain arbitrary replacement code. Wrong bundle, callable substitution or unexpected POST site is a refusal/control failure; no arbitrary custodian callable inherits the seven-entry bound.

## 3. Reservation and exact accounting

Four tables separate responsibilities: pool (exclusive allocation, liability and block state); execution (unique authority/execution/card identity and frozen tranche); attempt (unique execution+allowed step, one-use admission and derived status); observation (append-only numeric/effect evidence with unique event sequence). Derived rows may change; original observations never do. Use exact integer/rational money representation and one documented billing-rounding rule, not the incumbent float approximation.

For known compatible terms, reserve the complete tranche:

    L_tranche = sum over seven allowed steps of
                (I_max_i * r_input_max_i + M2048 * r_output_max_i + extra_max_i)
                + separately bounded shared charges.

I_max, rates, overflow, discount eligibility and extra/shared terms are resolved inputs, not fabricated constants. Use an undiscounted upper input rate when a proved applicable basis allows it; never add cache/reasoning subsets twice. Missing applicable ceiling/price/charge coverage means no defensible numeric real exposure bound and REAL refusal. A later actual body must satisfy its input-ceiling basis before POST. Unknown future-round claim length cannot justify reserving only the first prompt.

Reservation admission requires known prior incurred exposure plus retained unresolved liability plus this tranche to fit the custody allocation. Existing tenant/month spend remains an additional incumbent gate; it is not this account-wide pending balance. All other users must be excluded from the custodial tranche or accounted through the same authoritative pool. An unobserved competing account consumer invalidates REAL readiness.

Use one authoritative store generation bound to the custodian's allocation. A fresh file, restored copy, new process or changed execution ID cannot create headroom. Recovery/backup and generation attestation remain prerequisites; this design makes no arbitrary database-copy/rollback-containment claim.

## 4. Locking, request boundary and recovery

Lock order is pool, execution, then attempts in stable allowed-step order. Short explicit transactions on dedicated AUTOCOMMIT/IDLE ledger connections finish before provider work. Never hold a database transaction across request/stream/landing work. The pipeline gets its own dedicated connection; session advisory-lock reentrancy must not permit sharing it between simultaneous passes.

Only one active execution owner can occupy a pool. Whole-tranche allocation and unique execution/authority/card claims commit together. No automatic expiry, process-death release, restart or new-execution budget reset exists.

Within that owner, one synchronized start gate serializes POST initiation and accounting block notifications. Before the actual request, it validates the frozen body/route/settings, acquires the short ledger transaction, consumes the step's permit and durably records POSSIBLE_ENTRY. After acknowledged commit, with no transaction open, the same gate encloses the actual request call until that call returns/raises. Streams then proceed in parallel. This explicitly changes only rehearsal POST-start scheduling.

Permission linearizes at this supervised request boundary. Already-started requests remain possible liabilities when a later fault arrives; they are not retrospectively called refused. A newly observed unknown/overrun/ledger failure closes the start gate before any subsequent admission. The witness must challenge the boundary between durable admission and first write, including request-call stalls and death. A distant slot.dispatched flag cannot establish entry. No atomic transaction with an external service or arbitrary-native containment is claimed.

| State/trigger | Required transition and evidence |
|---|---|
| No committed reservation | No POST permission. Concurrent pool/execution claims have at most one winner; losers refuse. |
| Reserved, not admitted | Full tranche stays encumbered. Dead owner cannot be automatically replaced. Recovery is bookkeeping-only until reconciliation/fresh authorization. |
| Before request, consumed permit | POSSIBLE_ENTRY durable even if write never occurs. Missing commit acknowledgement means no request; retain ambiguity until store recovery proves the result. |
| Duplicate step/execution, U5 or extra POST | Refuse at the client request boundary. No new attempt ID resets the fixed allowed-step set. |
| Request exception, ambiguous write, usage absence | Preserve possible exposure; close later admission if liability cannot be bounded. Local close/landing may continue. |
| Valid cumulative usage | Append original evidence; interpret cumulative replacement, not sum repeated snapshots. Derived incurred/remaining amounts update under the common locks. |
| Conflicting/regressive/unmapped usage | Retain observations and UNKNOWN interpretation; no invented zero or premature release. Known numeric zero remains known. |
| Late usage/terminal evidence | Append to the original attempt, with interpretation provenance. Reconciliation may improve knowledge but does not authorize another request. |
| Actual charge above ceiling | Retain actual amount without clipping; pool BLOCKED. Preserve prior events and stop subsequent POST starts. |
| Proven no-entry or settled amount | Release only the proved unused liability. U1 early gate may establish unused later slots; structural U5 was never one of seven permits. Terminal/close alone is insufficient. |

Observation writes or ledger availability failures fail closed for later requests. Transport cleanup, human landing, accounting and lawful reconciliation remain available. Independent recovery must establish the original attempt's status; not re-run it.

## 5. Natural fixture and prompt closure

The accepted 165,675-byte fictional context is source-bound data, not current DB rows or ratified release admission. Producer seating must bind a fresh fictional tenant, card and report to that exact fixture; preserve actual received-at/channel/verification metadata and lawful taxonomy/graph provenance. No fabricated ratifier or real person data.

| Incumbent binding | Concrete proposed acceptance obligation |
|---|---|
| _card_lease1164–1284 | AUTOCOMMIT and IDLE, dedicated connection, actual lease acquisition/refusal. Its session lock alone does not prevent sequential reruns. Durable execution claim supplies that refusal. |
| enter_understanding1932–1977 and _seal_pipeline1980–2074 | Preserve actual CAS/start states and atomic local landing. Card state is not accounting settlement or reusable fire authority. |
| prompts._reports716–760; tenancy.session_tenant126–149 | session_tenant must equal frozen fictional tenant; establish lawful setup/role/privileges separately. A non-null current_tenant value is not independent authentication. Preserve actual report ordering/rendering. |
| taxonomy.load_release56–89 | Existing release-kind/nonempty-leaf checks remain. They do not establish ratifier/admission/completeness; require those source-bound facts. |
| graph_release_in_force496–516; campus_list519–533 | Bind the actually selected latest ratified release and natural node list to the admitted fictional snapshot. Unknown graph release cannot be silently substituted. |
| prompts_for636–713 and _round_prompts1287–1358 | Build naturally from actual prior-round claims, with copied snapshots. Freeze report/releases against mutation during the pass and verify captured source identities before each body. No gold answer or empty later-round replacement. |
| assert_no_person_data208–232 | Retain the incumbent guard and its non-value error projection. No claim of broader detection proof from the wrapper alone. |
| spend_ceiling_reached193–205 and helpers87–176 | Preserve existing tenant/month policy refusal. NULL-as-zero legacy summation and monthly floats cannot authorize this rehearsal allocation. |

Two exact ordinary interfaces remain to establish before source implementation: lawful fixture seater and session/role/setup contract, and schema-install/store-generation/privilege/recovery contract. The frozen JSON names packages/spine/tests/corpus_harness.py::seat_the_case2486–2522; its underlying source was not admitted/read here. Root may admit that bounded writer or allocate a narrow seater with the already verified row contract. No implied broad corpus access follows. The session setter/DDL is also unadmitted; do not guess its locator.

The implementation must close mutation races through an actually enforced immutable fixture interval and validate captured prompt/source identity. Merely checking a hash before a separate mutable read is insufficient. Actual interpreter/library/import, TLS/client/PostgreSQL behavior, role isolation and callback/thread safety remain runtime prerequisites.

## 6. Independent red-first witness obligations

These are required outcomes, not independently authored controls. All are NOTRUN. Distinct witness maker chooses concrete faults and registered exercise settings; use the actual factory and client against local fakes, not only a parser.

| Control family | Positive and negative observable predicates |
|---|---|
| Parallel claim/start | Two processes race for one tranche; one exclusive owner. Two allowed slots start without duplicate reservation; durable sum/count stay correct. |
| Factory/body substitution | Reviewed factory/serialized bytes bind; arbitrary callable, changed route/model/settings/body or unexpected POST site refuses before its first write. |
| Duplicate/re-entry/excess | Same authority/card/execution, repeated step, U5 and eighth POST refuse; no local counter reset or same-slot re-await creates another request. |
| Crash windows | Kill after reserve, after permit commit, before/during request; durable liabilities persist, recovery cannot auto-retry. Test ambiguous commit separately. |
| Actual request faults | Local endpoint stalls, refuses and dies; POST/write certainty differs from pipeline dispatch and local close; later starts honor the closed gate. |
| Usage and late receipts | Known zero versus absence; partial fields; cumulative repeats/regression; mapped cache/reasoning subsets; usage after landing. Append original-ID evidence, avoid duplicate charge/release. |
| Overrun and missing custody | Actual amount exceeds bound, missing price/usage/store, competing consumption or wrong generation: retain liability, refuse new starts. |
| Natural pipeline | Real prior-round claims reach later prompts; U1 gate avoids later calls; U5 stays absent; same slots are re-awaited without replay. |
| Fixture and connection faults | Wrong current tenant, missing lawful role/release admission, changed report/release, busy/non-autocommit/shared connection refuse without provider work. |
| Mode/receipt isolation | Default no provider; real mode lacks a fact/authority and refuses; numeric receipt has no key/header/reasoning prose. Evidence loss cannot yield settled/zero. |

Source maker must demonstrate normal gate collection of these independent controls; checker then judges both positives and bypass attempts. Pure source reasoning and this plan are not runtime acceptance.

## 7. Provisional settings before implementation

Root owns exact append-only R209 registration; invent no new PS IDs. Every exercised value needs reason, consumer, revision, observation/replacement trigger and settings-record identity. Existing ratified floors remain unchanged.

| Proposed/inherited value | Scope, basis and revision trigger |
|---|---|
| N7 | This fixed single-pass seven-entry rehearsal only, derived from rounds and structural U5 omission. Revise/refuse if call graph, factory or replay behavior changes. |
| M2048 | Proposed bounded rehearsal completion setting only. Not a universal production/quality ceiling or proof K3 completes promised work. Observe truncation/refusal; never force an answer or completion claim. |
| First-progress6s, hard30s, card-landing4.5s | Existing source settings, not measured end-to-end or charge bounds. Root must bind actual applicable registration/status for the new consumer; no silent exemption or changed floor. |
| Existing 4MiB/8MiB transport limits | Preserve exact current meanings and source/settings binding; they are not automatically token/cost ceilings. |
| Independent fault timing/load/store limits | Witness maker proposes exact values/reasons; root registers before their implementation. No borrowing prior offline PS28–68 limits or inventing IDs. |

## 8. Finite sequence and present gates

1. Root binds only the two missing ordinary implementation interfaces above and exact settings registration; no new founder policy fork.
2. Different checker reviews this complete plan and PR261's qualifications.
3. Distinct witness maker writes concrete red-first controls; source maker implements the approved narrow manifest under the unit ceremony.
4. Independent positive/negative/runtime evidence closes source, schema, import/session/store, transport and normal gate bindings.
5. Custodian supplies nonsecret current service/route/account billing, exclusive allocation/liability, lawful fixture and interpreter/store attestations. They are evidence inputs, not permission to read account/config/held sources now.
6. Measure the applicable expected workload/cost and assemble the fresh-fire package. No Q22 numeric maximum/expectation from unknown rates/usage, no paid fire in this task.

Plan assignment can be complete while implementation, numeric real exposure and measured expected cost are incomplete. Accepted offline evidence is a separate stage. Nothing here grants a paid request.

## 9. Exact source manifest and closure

| Record/source | Identity or exact fixed-main span |
|---|---|
| Whole brief, original/current A1 | 7283 bytes SHA256 19def4fe0d2a328a1dc5ee59aad39e647974db73293bf7a1fa09b7242f2e8c46; 10705 bytes SHA256 3fc0042405154947a1477c32b61c612a8242d8306f9246e0d5078361475543f0. |
| Qualified prior packet | P/investigations/CODEX-SELECTED-SERVICE-REHEARSAL-EXPOSURE-PACKET-2026-10-02.md,24410 bytes SHA256 3dcc62fb0e24bf1a4a59d75bb5bed91422db5f6bdb41ae35e832ef8b1c7fbb66. |
| Different verdict / root review | P/doors/CODEX-SELECTED-SERVICE-REHEARSAL-INDEPENDENT-VERDICT-2026-10-02.md,5132 bytes SHA256 9914e896978c509987d02563a289403d4ae1f2957710704e450f68e7576f20af; P/doors/CODEX-SELECTED-SERVICE-REHEARSAL-ROOT-REVIEW-2026-10-02.md,5474 bytes SHA256 982f842375ce89757b7bd2fff3b43f34eae7ba7c311d7d5b2afb70831a2d2d97. Both whole reads. |
| PR261 | C/exchange/PRESUMED_RULINGS.md2496–2502; read snapshot694664 bytes SHA256 d28e33a2b35084ba796e28f13518efa5337be6cfa218ddc76c403c5a6a4c887a. |
| Settings / R209 | C/exchange/PROVISIONAL_SETTINGS.md whole17953 bytes SHA256 a7b45cd03e8d756021cdbb698bbf257c2dd3a4bf02904a9d7444bf2f64dccac3; C/exchange/RULINGS_2026-09-30.md488 only,179664 bytes SHA256 3b69bc5ac0a8c59d06e5b5449bfc9410aa5d5f74b678b864633e3f09c45d285d. |
| provider.py / client.py | packages/spine/understand/:16149 bytes SHA256 655afe9a5720d628742cf849a1442ba014640a9b5f01bcbad86555768730b184;33457 bytes SHA256 7affff7973b5058c1202f24e8faa259eb337a909f02fb91e5cdc823d499286f8. Previously admitted spans and exact POST549 reused, no wider read. |
| pipeline.py / runs.py / prompts.py | Same directory:116075 bytes SHA256 cd2045df7ef0b831c20ea4651ed35927bf3f1d9a1cad854e4932bbc1ac633ef2;38195 bytes SHA256 1f8f4f7a8801cc39ecd810e757a30d49d2c0b05f4e7758237876836520bc51ac;41007 bytes SHA256 de38ef49874c030eaa9e2b06afea13a3e9e30d39bba72d82a106d26f922a2a4e. Original scopes reused; A1 pipeline1164–1284,1932–2074 and prompts496–533,716–760 read. |
| taxonomy.py / pii.py / spend.py | packages/spine/understand/taxonomy.py56–89,5412 bytes SHA256 6e64844f65938607dd337430912f534e6f5eb882325f865472848044d08228d2; packages/spine/pii.py208–232,12848 bytes SHA256 a7a18a8f8cd5e5b275cbf51f5a92db137355a2e16c42b99dfd2e176c13f1b93e; packages/spine/understand/spend.py87–176,193–205,11039 bytes SHA256 7344284c6b50cd1592668539f156f2004c778a0a4b18af9ee820762b17a641d0. |
| Explicit tenancy admission | packages/spine/tenancy.py126–149,8226 bytes SHA256 8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24. Parent admitted exact fragment by message; no setter or DB/config admission. |
| Frozen context | P/investigations/CODEX-FIRST-FIRE-VALID-FICTIONAL-CONTEXT-2026-10-02.json,165675 bytes SHA256 e307bcbab8d4bb010e6ca9d3a91db8135df9f61f87470b3a89b3f6bec22436ef. Qualified prior evidence reused; writer locator extracted only. |

Closure: original source identities bind raw bytes; sanitized displayed spans are not complete raw reading receipts. No source-output exposure or guard refusal occurred in this plan task. Earlier recorded deviations stay historical and confer no authority. No other report, product, schema, witness, runtime, provider or Git mutation was made. The single report is handed to root for preservation and a different plan checker; stop here.
