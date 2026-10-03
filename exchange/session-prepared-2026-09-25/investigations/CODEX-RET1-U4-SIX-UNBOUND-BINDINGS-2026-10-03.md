# RET1/U4 — six unbound bindings: concrete source investigation

## 0. Basis, result and limits

T2, off cliff, source investigation only. Requested GPT-6.1 Sol High; serving telemetry was not supplied. Investigation began 2026-10-03 11:17:11 UTC; final source/brief check was 11:35:31 UTC. B is the investigator and frozen fixture maker, not its independent checker. Root decides the proposed engineering choices; different makers/checkers must qualify actual successors.

Controlling brief: `exchange/session-prepared-2026-09-25/briefs/CODEX-RET1-U4-SIX-UNBOUND-BINDINGS-2026-10-03.md`, 4519 bytes, SHA256 `11fd65b8c3e06e75c1ac8947c1840742a811de1f7d800cc0b08705882c07cb6c`. Main was mechanically checked at `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`. No runtime, import, SQL execution, connection, Docker, model/provider, network, Git mutation or frozen-source edit occurred. No guard refusal occurred. Every proposed behavioral control remains UNRUN.

Result: five controls have concrete reachable native/typed-state roads. The sixth, stale correction application, needs a complete ordinary producer-to-final-writer input binding and removal of both first-version-only guards. Fresh later-version work is part of that remedy. None of these six needs a new founder policy decision. A sealed U3 transport change is not selected: retain its closed sixteen run keys, three-field native result and existing public `record_step` tuple.

Aliases below are exact repository-relative source homes in the continuation record:

- P = `exchange/session-prepared-2026-09-25`.
- H = `P/source/ret1-u4-fixture-2026-10-03`.
- S = `P/source/ret1-rx2-report-2026-10-03`.
- SQL = `S/migration/UNALLOCATED.sql`.

The frozen concrete increment is unchanged: H/MANIFEST.json 4480 bytes / `25c70a926a71cc8800cfbb4aecc40eb43eb5ed3abc924b85d6d610d7ea541525`; H/BINDINGS.md 25598 / `1dcd176de081349bbb268440f1595dba1daf108ad4ab9aa570f09a3924c013b9`. Original report witnesses, their 20 methods/71 cases, OV witnesses, backend pair and product remain untouched. This report proposes successor bindings; it does not mark the six branches implemented or accepted.

## 1. Exact source basis

| Source | Bytes | SHA256 | Operative read scope |
| --- | ---: | --- | --- |
| SQL R2 | 206470 | `9ac2ae9518f10b79ccac435f24e7f2eb93a78132f2867a5d1ac1ef7054245432` | Reused prior complete product review; bounded current checks listed below |
| S/tree/packages/spine/understand/runs.py | 38404 | `3059f4311e613f02fa60c087b3860b4f95123f9c8a83a6767e54cc5c84d9d8a0` | `_prose_slice` 304–365; `record_step` 553–699; native writer delegates 702–709 |
| S/tree/packages/spine/retention/authority.py | 7550 | `b84990cdc191e962c5ec3c662b6500ca43c8d50ad53004b775cd6822483f8a03` | Actual error projection, registration and result consumers |
| S/tree/packages/spine/store/envelope.py | 23853 | `6f528856c75c07ff4c12d207bc631abcaccfa80e3d083970d43419a78bd5a6ba` | Reused actual owner/uncertain-COMMIT review |
| Main packages/spine/understand/pipeline.py | 116075 | `cd2045df7ef0b831c20ea4651ed35927bf3f1d9a1cad854e4932bbc1ac633ef2` | Newly admitted complete `_run_pass`, 1530–1880 |
| Main packages/spine/understand/prompts.py | 41007 | `de38ef49874c030eaa9e2b06afea13a3e9e30d39bba72d82a106d26f922a2a4e` | Newly admitted `prompts_for` and complete `_reports`, 636–760 |

Main bodies were obtained only with `git -C C show origin/main:<exact path>` after `git -C C rev-parse origin/main` matched the fixed pin. Candidate sources were read directly from their admitted exact paths. Standard-library read/hash and inert text inspection only were used. A digest identifies whole bytes; it does not expand the stated delivered reading scope. The already accepted SQL R2 source door is P/doors/CODEX-RET1-U4-PRODUCT-SOURCE-R2-DOOR-2026-10-03.md, 18887 / `659af78dd192d5d3d274d6bdc9aef829ef9a7ac58af455df99e35b6d7a589662`; its SOURCE READY status was not a runtime result.

Current SQL checks covered native schema/FKs 36–110; auth 237–255; lock_source 288–303; immutable 304–311; ingress auth 351–367; policy selection 759–783; clock evaluation 784–825; ordinary birth 874–932; registration 976–1030; act/control/correction 1040–1199; work/preparation 1227–1263; actual run/ancestry/prose core 1470–1615; deferred prose 1660–1711; immutable/receipt guards and relevant grants. An earlier large ranged display was truncated; subsequent bounded reads recovered the load-bearing omitted spans. No claim rests on the truncated display alone.

## 2. negative:foreign_receipt

### Existing fact and reachable constructor

SQL 976–1019 registration does not accept an arbitrary receipt as an original birth. It authenticates INGRESS, looks up the actual tenant/report, locks the card, fetches receipt by tenant, and requires `ordinary_birth_binding` for an ordinary report. SQL 874–900 binds receipt, original report and original received stage to the same actual transaction/backend/login, actual source commitment and row/key evidence. SQL 901–922 records this at the genuine report INSERT. A report genuinely born before R2 has no native R2 ordinary_births row. A fresh post-R2 receipt cannot repair that absence.

Use the genuine preinstalled legacy report R in the allocated case tenant T and its real original stage/card. Obtain an actual receipt in a separately allocated fictional tenant U using its lawful ingress producer/session. Under an authenticated T ingress session with current_tenant T, call the existing `spine.register_report_source(T,R,receipt_U,stage_R)`. SQL 991 cannot find receipt_U in T; SQL 995–996 emits native SQLSTATE `23514`, primary `RET_STATE_INVALID`. All source guards stay enabled. No foreign receipt is first installed into a fabricated source head.

Also exercise a genuinely captured new T receipt against the same legacy R. It is still refused because same-owner original birth is absent. This distinguishes a wrong-tenant lookup refusal from the anti-reaging promise: even a locally valid new receipt cannot restart an old report's lifetime.

### Observable requirements and positive

Query exact native T/U receipts, legacy report/stage/key rows and private sources/versions before each call. The call must fail, emit no body/UUID in primary/detail/hint, create no source/version/resolution and preserve both tenants' full retained rows. Roll back the actual owner; a failed transaction is not a success receipt. A separately born fresh T report produced after R2 must register using its original same-owner capture and stage in that producer transaction. That is the discriminating lawful positive. Then legacy record_step must retain the permitted structured run while adding no prose; no clock/receipt backfill is accepted.

Selected remedy is fixture/query binding only: H/fixture_adapter.py and observer bindings in a separately reviewed successor. Product registration requires no weakening. Actual driver class is prospectively `psycopg.errors.CheckViolation` for 23514; class/diag behavior must be observed under the real admitted driver before runtime acceptance. This is a raw native SQL privacy control, distinct from public U3 projection. No founder reservation remains.

## 3. negative:foreign_policy

### Why the proposed stored legacy state is unreachable

SQL 36–45 keys policies by `(tenant_id,policy_id)`. Sources 87–103 have a compound tenant/policy FK. Registration 998 selects policy from the actual tenant; `register_report_source` has no policy-ID argument. Policies are immutable. A legacy report has no lawful source head on which to persist a foreign policy, and a new local receipt cannot create one. Installing a made-up head, dropping the FK, disabling guards or presenting a KINDS label as a fact would invalidate this control.

### Stronger reachable control, with legacy obligation retained

Keep the genuine legacy branch: establish absent native source/version and observe real record_step withholding prose, with exact original report/key/history preserved. Separately create a genuine post-R2 T report/source by its normal producer, and a real installed U policy. Under exclusively owned fixture installer custody, inside an actual rollback transaction, attempt to set that genuine T source's policy_id to the real U policy UUID while retaining tenant T. Do not change tenant_id or disable any trigger/constraint. The compound FK must reject the attempted persisted cross-tenant authority: native SQLSTATE `23503`, prospective driver class `psycopg.errors.ForeignKeyViolation`. The actual constraint name must be obtained from the qualified catalog/diagnostic, never guessed.

This second assertion is an owner-only restrictive integrity control; it is not a public error-projection control. Native FK detail can contain identifiers. Capture required class/state and redacted structural evidence without publishing those values, and do not assert that an unsanitized owner-only FK error meets the public noecho contract. A valid runtime session must separately be denied direct private source/policy writes; installer access cannot stand in for that privilege witness.

Positive: the genuine T source selects its real T policy; an eligible response can store prose under that local retained authority. Before/after rollback, exact T/U policy/source/version/clock/report/run/key rows remain unchanged. Legacy words remain unbackfilled throughout. This directly protects tenant-qualified authority and preserves the original historical no-reaging obligation rather than silently replacing it with a different positive.

Selected remedy: explicit paired legacy/integrity assertions in the future H adapter/case binding, with an independently reviewed witness description separating the two boundaries. Do not add a fake native `RET_POLICY_*` exception or broaden the privacy error loop. No product guard change or founder decision is needed.

## 4. negative:missing_version

Versions 104–110 reference a genuine source; immutable trigger 1865/1869 prevents deleting/changing a retained version. A genuine legacy report has neither source nor version. That is already the real missing authority; there is no need to fabricate a source with a missing version.

Use the actual legacy case tenant/report/card and a qualified T OPERATOR login. Call `spine.propose_report_act(T,R,1,'SCOPE','SINGLE_SEGMENT',actual_person_ref,NULL)`. Native auth 1045 runs first. lock_source 288–298 locks the actual card, finds no source and returns NULL. SQL 1046–1049 emits `23514 / RET_ACT_REFUSED` before inserting an act. Observe exact absence of source/version before and after; no new act/resolution/stage/prose or replacement clock is created. Native primary/detail/hint must contain no supplied person/reference values. The driver class is prospectively CheckViolation, qualified by actual runtime later.

Paired positive: a genuinely born registered T source with native version 1 can receive its valid initial SCOPE act/correction. SQL correct_report_source 1119–1153 distinguishes initial scope (scope_act_id previously NULL, version stays 1) from genuine SOURCE/POLICY correction (advances version and appends immutable version membership). Use the original receipt/clock in both; do not synthesize replacement words. A separate attempted delete of a genuine version must be refused by the real immutable trigger, with all guards intact. That guards future loss of membership without manufacturing the forbidden stored state.

The legacy response still retains lawful structured output and no prose. Selected remedy is actual operator/act/query construction in the future fixture successor, not deleting versions or treating setup failure as red. Missing-source act refusal is a raw native control; authority.py may project an existing closed code through its `_query` boundary, which is a separate public projection observation. No founder matter remains.

## 5. race:correction_stale_version:winner_first — full source road

### Present gap, including the positive later-version failure

Current record_step 553–699 has no original-input/version argument. It parses the actual response at 610, chooses source refs at 604, resolves report ancestry in `_prose_slice` 304–365, then constructs the closed sixteen-key run at 639–645. Native ordinary/protected delegates at 647–648 and 702–709 receive only tenant/card/run/canonical prose. Current public result remains `(run_id, parsed_output)` at 652/699.

Actual prompt producer also loses the needed vintage. Main prompts_for 682 calls `_reports`; its complete query 753–760 selects received_at/channel/tier/content_text, ordered by received_at/report_id, but does not return report_id/source_version/revision or native input lineage. It rereads per step. Main _run_pass retains exact built prompt bytes by step at 1559–1562/1680 and forwards them through `_seal` 1823–1828, but carries no per-step report vintage. The permitted span proves those call sites, not the unseen `_seal` implementation.

SQL prose_core 1540–1615 finds and locks the current source, then requires `s.source_version=1` at 1582. SQL deferred prose_commit 1660–1706 independently rejects `s.source_version<>1` at 1695. Thus a correction winner can prevent stale v1 prose only by withholding every later version as well. Removing just one guard does not support fresh later work. Refetching current source_version after the response would instead relabel stale model work as fresh.

The immutable stored lineage already distinguishes original receipt, version/revision, policy, clock, source resolution, locked projection/deadline and evaluation (1601–1605). Deferred 1681–1695 checks the real current source/lineage and retained version membership. Preserve these facts; they are the appropriate final fence, not an invitation to rewrite old runs from latest head.

### Selected smallest complete implementation

1. Add a closed per-step `CapturedReportInputs` companion data object in the ordinary producer layer. It contains tenant, card, step, exact ordered input_refs/source_refs, exact rendered prompt identity, and a sorted complete set of root report identities. Each root pins native source version/revision, original receipt, policy/clock/resolution, original source commitment, applicable key identity/state and the observed locked projection/deadline. It contains no copied member words beyond the already existing transient prompt. Include immutable upstream run-lineage identities for any card-so-far words actually used in that step. No fresh head may substitute for a retained historical parent.
2. Build report blocks and capture the root/native authority rows in one genuinely owned, short REPEATABLE READ snapshot on the tenant-bound idle/autocommit connection. Read every actual report row that supplies words; bind report IDs in the same order. Render the exact step prompt before closing that snapshot, then freeze the data object together with that prompt. If a required root/parent is absent, foreign, expired, erased or unobservable, retain an explicit ineligible input result. Do not declare it freshly qualified by omission. No transaction or source/card lock is held during a provider call.
3. Preserve prompts_for's returned Prompt and graph/taxonomy behavior. Add an ordinary companion capture/build path, with an optional explicitly supplied captured-report input to prompts_for; retain its current call signature compatibility for existing plain callers. _run_pass maintains a second per-step captured-input map alongside `built`; callable builders return a paired internal envelope that the ordinary adapter unwraps before the actual `_spawn`. Static prompt dictionaries may supply an explicit paired capture map. Never accept an arbitrary dictionary plus a newly fetched version as equivalent to captured report input.
4. Carry the same retained packet through the actual per-step slot/result and _seal→record_step. Add an optional ordinary `input_snapshot` keyword to record_step, defaulting to no qualification, without changing parser, response transport, public tuple or sixteen run keys. Its normal producer receives the exact packet captured before dispatch, including the exact prompt hash that record_step seals. No re-render/re-read occurs after the response. This binds actual producer execution to the original input; it is not a cryptographic attestation of the provider's computation or a defense against arbitrary hostile replacement of trusted producer code.
5. Bind a strict separate native expected-input argument at the ordinary/protected entry wrapper, outside the sealed run JSON. It must contain the complete root set and exact typed values from the captured packet. Unknown/duplicate/missing roots, boolean integers, mismatched tenant/card/step/prompt hash and inconsistent parent lineage fail qualification. Keep the existing closed sixteen-key run and three-field U3 result unchanged. This separate input binding requires a concrete ordinary SQL/Python interface review; it does not silently alter U3's public dictionary/tuple.
6. Under the existing ordered transfer/card/source locks, compare every captured root against actual current version/revision/resolution/policy/clock/projection/key state and retained immutable version membership. Compare the complete ancestry, not just the tenant-local subset left after `_prose_slice` skips unresolved refs. Reject foreign/missing report roots; lawful non-report references must have an explicitly defined classification rather than silently count as report lineage. Re-evaluate actual lifetime/key eligibility under those locks. For a complete matching qualified packet, permit any positive native retained version, including real versions 2 and 3; remove both hardcoded v1 predicates. For stale/unqualified input, retain structured metadata and return the existing native WITHHELD result with no new prose/key/member.
7. Persist the existing immutable derived lineage from the captured and final matched facts. At owner COMMIT, the deferred guard must again require exact version/revision/resolution/authority, retained version membership, original receipt/clock, key state and deadline eligibility. It must permit qualified later versions and reject correction/erase/expiry/key-loss that won before final acceptance. Never rewrite the source clock or historical derived vintage. Preserve existing uncertain-COMMIT/recovery behavior and neutral error projection.

This road adds a typed data packet and native fence, not a new durable input-ticket ledger, model call, crypto system or normative floor. SQL verifies source concurrency and trusted producer bindings; it cannot independently prove what an external model mentally used. Original report receipt/lifetime remains fixed. Fresh later-version answers are newly derived work under the original governing source, not a re-aged historical report or rewritten prior answer.

### Safe compatibility and exact observable grammar

Unchanged plain record_step callers remain executable and return the same tuple. Without an original-input packet they cannot newly qualify prose; they retain structured output and truthful WITHHELD. This is a disclosed compatibility change for prose positives, not a silent export/setup error or a permanent prohibition on fresh work. The product maker must migrate every lawful ordinary/protected producer and positive fixture that needs prose to the paired captured-input road before claiming completion. Missing packet must not masquerade as the intended stale-response behavioral red.

A winner-first stale application is not currently a public `CONFLICT` result. record_step returns a run/output tuple; native U3 uses STORED/WITHHELD. Select the honest assertion: actual structured run returned/retained, no prose, application disposition WITHHELD from an explicitly bound native/read-only stored-result observer. Do not fabricate CONFLICT or add it to U3 merely to fit the draft. The frozen race witness's CONFLICT assertion therefore needs a narrowly reviewed successor grammar change; it remains unchanged now. If a higher-level ordinary operation later needs a separate application receipt, it must be separately specified and cannot be claimed today.

### Independent discriminating controls

- Capture qualified v1 input; correction genuinely commits v2 before final writer; apply actual v1 response → WITHHELD, structured run retained, original historical members unchanged.
- Capture after that real correction and use fresh v2 input/response → STORED with immutable lineage version 2 and the original receipt/clock. Repeat a genuine correction and fresh version 3 positive. Neither positive may borrow a current head for an older response.
- Application wins with qualified v1 before correction: actual v1 stored lineage remains unchanged after correction. Owner/deferred fence and subsequent read still distinguish historical v1 from current v2.
- Race correction after precheck but before final owner acceptance; then actual expiry/erase/key-loss variants. Observe actual lock order/owner outcome; no barrier boolean substitutes for native state.
- Static/callable builders: retained prompt hash and complete root order equal what was dispatched; upstream stored words carry their actual historical lineage. Mixed local/foreign/missing roots, wrong tenant/card/hash, absent packet and duplicate root each withhold; a matching all-local lawful positive stores.

Actual requeue/rearm after a correction remains a caller integration fact. The known worker path is `packages/spine/understand/worker.py` (`_pending_cards`/assembly references in admitted comments); it is held and was not opened. Exact pending-card scheduling and the unseen _seal body are unproved seams requiring their separately authorized bounded read/actual interface qualification. The proposed ordinary capture and native fence can be implemented without inventing those bodies; whole corrected-version dispatch capability cannot be accepted until those integrations are bound. This is a finite ordinary source obligation, not a new founder policy question or a reason to accept perpetual version>1 withholding.

### Ownership

Product makers: ordinary prompts/pipeline/runs bindings and SQL private core/deferred guard; F/D allocations must be fixed by root before edits. Witness/fixture maker: exact successor capture/rendezvous and result observer, separate from product. No frozen r4 edit occurs here. The native result observer must expose existing actual STORED/WITHHELD without relabeling parsed output or guessing from a caller flag. Different source/witness review and actual runtime controls remain required.

## 6. privacy:clock_mismatch

There is no emitted `RET_CLOCK_MISMATCH` in this exact SQL successor. An allowlist in Python is not an emitter. SQL evaluate_source 784–825 returns UNOBSERVABLE with NULL deadline when native source projection/clock facts disagree. SQL prepare_due_report_act 1241–1263 authenticates WORKER, locks the actual source, compares expected version/revision, then at 1251 returns exactly `(UNOBSERVABLE,NULL,NULL)` for that unobservable evaluation. It inserts no attempt/act/stage there. lifecycle._prepare consumes this real typed result, not an exception.

Selected fixture: a genuine registered/scoped T source with a native clock. Retain full original rows. Under exclusively owned fixture custody change only its projected_deadline by a real one-microsecond offset from the independent clock arithmetic; do not set an adapter mismatch flag or alter native clock/policy/receipt. With all guards intact, use the authenticated T WORKER endpoint `prepare_due_report_act` at the actual unchanged expected version/revision. Native result and public typed consumer must both observe UNOBSERVABLE/NULL IDs. There is no CheckViolation/SQLSTATE/primary to assert on a successful typed refusal. Capture byte/value-free typed evidence; no model/person words are returned.

Positive: before the owned inconsistency, the same valid source has independently correct arithmetic and native WAITING (or, at its actual independently observed due point, READY); after exact owned cleanup restoration it again matches the original source. The producer call itself must preserve the corrupted-before-call state, create no act/attempt/stage/prose, and never manufacture a deadline. Compare complete source/clock/policy/resolution/history around each phase, with the deliberate fixture-only mutation separately disclosed.

Selected remedy: remove this branch from the draft throw-only ERROR_BINDINGS grammar in a proposed independently reviewed successor; add an exact typed-refusal observation. Preserve direct native permission/cancellation noecho controls and separately named public-U3 errors. No synthetic RET_CLOCK_MISMATCH exception, expanded SQLSTATE union, or weakened positive arithmetic is selected. H fixture/query and proposed witness binding only; product evaluator already has the appropriate refusal arm. No founder reservation remains.

## 7. privacy:foreign_tenant

Use the actual authenticated runtime boundary, not a caller-edited tenant flag or owner/superuser session. Provision a legitimate non-superuser, non-bypass T login with the required WORKER purpose and current_tenant T. Allocate real fictional U separately. Call direct native `spine.report_retention_work(U)`. SQL 1227–1239 invokes auth before querying private source rows; auth 237–255 rejects the mismatch at 246 with SQLSTATE `23514`, primary `RET_TENANT_REFUSED`, neutral DETAIL/HINT. The prospective exact driver class is CheckViolation; actual class/diag behavior still needs driver/runtime qualification.

Positive: the same authenticated login calls `report_retention_work(T)` and receives only actual T work rows. Query observers independently retain T/U report/source/clock/act/run/key members and show full equality after the failed owner and rollback. Observe effective runtime inability to write private authority, not just catalog FORCE RLS or an invalid session. Do not use an endpoint that reads/locks U before authentication to claim this pre-query property.

The public lifecycle `_work` currently catches psycopg errors and projects `RetentionDatabaseError('RET_DATABASE_FAILURE',sqlstate)`. It does not retain the native RET_TENANT_REFUSED code. Thus the selected original privacy branch is explicitly the direct SQL boundary: exact native class/state/primary/detail/hint and no echo. A public `_work` projection may be a separately named assertion with its actual code `RET_DATABASE_FAILURE` and SQLSTATE 23514; it must not impersonate native diag or be substituted for the original control. Similarly, U3 ingress_auth has its distinct OV_TENANT_REFUSED boundary; do not union these codes.

Selected remedy: exact authenticated T/U fixture session and native work endpoint in H adapter/query/driver successor. No product authority change or founder fork. Genuine foreign-tenant response ancestry in the freshness road remains a separate all-root validation requirement.

## 8. Finite implementation order and closure predicates

| Branch | Selected next implementation | Acceptance discriminator | Status now |
| --- | --- | --- | --- |
| foreign_receipt | Genuine U receipt and local-new-receipt registration attempts against native legacy R | Both native refusals; fresh same-owner T registration positive; no reaging/prose | Source construction specified, UNRUN |
| foreign_policy | Preserve legacy non-backfill plus genuine T-source/U-policy FK attempt | 23503 guarded rejection; lawful T policy/prose positive; exact T/U equality | Stronger paired control proposed, not substituted into frozen witness |
| missing_version | Legacy absent-source SCOPE act attempt, plus immutable version protection | Native RET_ACT_REFUSED; genuine version/scope positive; no fabricated head | Source construction specified, UNRUN |
| correction winner first | Capture actual pre-dispatch packet, propagate to final SQL/deferred fence; support later versions | Fresh v2/v3 STORED; stale WITHHELD; original clocks/old lineage retained | Product/input/result interfaces still to implement and independently review |
| clock_mismatch | Real owned deadline inconsistency and typed prepare consumer | UNOBSERVABLE/NULL IDs, no write; correct arithmetic positive | Typed grammar proposal required, UNRUN |
| foreign_tenant | Valid T WORKER session calls native work(U) | 23514 RET_TENANT_REFUSED before query; T-only positive/effective privilege checks | Source construction specified, UNRUN |

First root/different review should adjudicate these precise grammar/construction proposals against the frozen witness. Then fixture maker can bind the five reachable controls without changing product guards. Product maker separately implements captured-input/final-fence compatibility and fresh corrected-version work. Bind missing ordinary caller/result interfaces before actual source acceptance. Keep native error contracts separate from typed refusal and public projection contracts. Do not classify a missing API, absent installed backend, installer failure or unauthorized role as a behavioral red.

The original report clock/prose lifetime, immutable history, real birth custody, permission/cancel noecho, person scope, owner transaction, cleanup, uncertainty/recovery and all other retained promises survive. No numerical completeness or runtime-readiness promotion is made here. No cost/ceiling work, held-supplier access, archival/publication permission or Q39–Q42 act is inferred. Remaining facts are concrete engineering bindings and actual execution qualification; none of the six presents a surviving reserved founder policy delta.

## 9. Closure and disclosure

Only this named investigation report is authored in this charge. Frozen H, S, witness, backend, baseline and seed bytes were not modified. Accepted seed/baseline/native probe work was reused, not repeated. The known held worker source was not opened. No adverse state was manufactured in a DB; all constructors here are prospective native fixture operations.

Explicit account/fictional-contact masking preceded displayed source spans. One procedural exception occurred in the brief identity recheck: its ordinary public body was displayed without the explicit account-path masking step. No held/private source, contact literal or guard refusal was involved. The locator metadata is not reproduced here. This limited display deviation is not product evidence or a new authority. Other outputs retained source identities separately from sanitized display coverage.

The new report completes the finite investigator assignment at source/proposal scope. It does not accept B's fixture, F/D's product successors, later runtime, fresh-version capability or the frozen 71 behavioral cases. Stop after direct handback for root preservation and different review.

## Appendix A1 — worker locator and reading-scope correction

This corrects §5's worker-path assertion and §9's corresponding held-source description; the original 30942-byte report is preserved unchanged above.

Root independently checked names using `git ls-tree origin/main -- packages/spine/worker.py packages/spine/understand/worker.py packages/spine/understand/pipeline.py`. Root reports that fixed main contains `packages/spine/worker.py`, blob `26e2455e49142b38e4daa05378509e4e3cdd76db`, and does not contain `packages/spine/understand/worker.py`. The original report's claimed known held path is unsupported and is withdrawn. This is attributed root names-only evidence, not a body read by B.

The `_seal` implementation and the actual worker binding were outside B's admitted read spans and remain uninspected. The admitted `_run_pass` and prompt-builder references establish call-site obligations, not either implementation's body or a source hold. No hold is asserted for those bodies without an exact controlling record. Any later source inspection must receive its own bounded admission; this correction opens neither body.

The five native/typed-control proposals remain intact. The complete input/version road remains a proposed implementation requiring actual caller/interface qualification; no additional missing behavior is inferred from the locator correction. No source inspection, runtime, frozen-source edit or founder question accompanies this appendix.
