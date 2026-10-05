# FD1c 416106a2 independent repair source door — 2026-10-05

## Verdict and role

SOURCE REPAIR STILL REQUIRED for the complete local stop/restore barrier. F1 and F3 are repaired in source. F2 now retains every successfully acquired mapped-drain lease through the actual enclosing commit/rollback, but it does not register the already-started operation before the helper lookup. This door is source reasoning, not a test result or product acceptance.

I authored the independent FD1c plan/witness source and the binding proposal, not this product. I do not accept that witness apparatus or any of its behavior here. Root and a different apparatus checker retain those duties.

Normal unaccepted source backup is READY within the examined disclosure/ancestry scope. That preservation does not close the remaining barrier defect or authorize execution, main integration, or serving.

## Frozen identities and actual checks

Candidate 416106a2ade1a8987a5ca6474fb76cb1f44ffa02; tree b14f9a77d565f98cb09a497989c14f07c830a4bc; sole parent 6afb6538be230431db50323901ffd265063133c3. Parent product and records remain intact. Generic Codex author and committer use codex@users.noreply.github.com. The actual message explicitly says unaccepted source and all runtime duties owed.

| Changed relative path | Bytes | SHA256 |
|---|---:|---|
| packages/spine/intake/damper.py | 78823 | a2a55e51ce7e0c1515f692227e2077fe6ab690568b6874e90c7e457e887e50f5 |
| packages/spine/intake/web_attempts.py | 31275 | fb2a092956bfbe45cf5e790b658dec10590025d0e3ef81117f924f2a9c4a22f9 |
| exchange/fd1c-native-reporting-20261005/HANDOFF-R2.md | 6832 | 6a5e99a384d1099dd3086b7fce32e654334f76f1de4f4cf6a8dfcf5dc24cfb0b |
| exchange/fd1c-native-reporting-20261005/MANIFEST-R2.json | 3805 | 498f8f41104854c17c491ab2cf4b62977838688da71fb9430b742fb8996f39ca |
| exchange/fd1c-native-reporting-20261005/STATIC-CHECKS-R2.json | 2210 | 8cca48f3dd2dead23e6153931265805b0f25bc5923cb1c71a79d402f8372ecdb |

Actual 2c9327/f35d84 bound graph/status and complete new manifest/static records. Complete two-module diff and handback were read in 4e1ba2; relevant numbered bodies in a447ec/d76521/fa61ee; governing plan spans in df1157. Independent inert check aad8a8 confirmed exactly five changed paths, all five HEAD:index:working bytes equal these pins, empty status, and mode/type/OID equality for every tree entry outside those five. No unrelated body read was used for the outside-five comparison.

AST changes are limited to damper submit_report, drain_overflow, _drain_locked; web_attempts submit, link_ordinary_receipt, and two added lifetime helpers. Imports add the corresponding helper, ExitStack and ContextVar. No subject import/evaluation, SQL, test, browser, connection, resource query or mutation ran in this review.

## Governing accepted requirements

- exchange/session-prepared-2026-09-25/investigations/CODEX-FD1C-R249-COMPLETE-PLAN-R2-2026-10-04.md, 39454 bytes / 837d501800eaacb9c03eb3a203f3417db95ea33c20c86fe37ee7e53ab8e8a1da: lines 87–100 require committed-invalid conflict, closed/expiry protection, owned quiescence and waiting in-flight transactions before generation advance/restore; lines 117–127 define canonical outer transaction, ordinary hook, cursor/lineage failure boundary and legacy behavior; lines 160–164 preserve worker readiness, rollback waiting and separate runtime qualification.
- exchange/session-prepared-2026-09-25/doors/CODEX-FD1C-COMPLETE-PLAN-INDEPENDENT-DOOR-2026-10-04.md, 25403 / 500563ea3c7fcd3f65e0f4f0d62f87581bf433f88aa6ff60e437dd6d490e7769, accepted successor portion 79–113, especially 107.
- exchange/session-prepared-2026-09-25/briefs/CODEX-FD1C-NATIVE-REPORTING-PRODUCT-MAKER-2026-10-05.md, 9461 / dd0d8ec42deb1834074fce7e644b4e348af3be45b8d362298d29a65cfcefdfad.
- Original different source door CODEX-FD1C-PRODUCT-SOURCE-INDEPENDENT-DOOR-2026-10-05.md, 10144 / 14277994b025989abe325d2c9e314f3f9edd0dbf20367fb97e39746f040fe634, is retained without alteration.

## F1 and F3 repair dispositions

F1: damper lines 984–985 set lineage_phase before acquiring the new linkage cursor. A non-WORLD exception at its acquisition now reaches the original re-raise at 997–999 before poison classification. Only successful NO_WEB_MAPPING clears the flag at 988–989. Matched, closed, expired, lookup/update, DELETE and transaction-exit errors retain that phase. Original intake failures before the hook still use incumbent poison/WORLD handling.

The future F1 cut must fail this particular new linkage cursor after real intake_report; “no helper query entered” means no query on that failed cursor. Earlier claim/eligibility lookups are legitimate and must be retained as pre-cut evidence. The expected original fault belongs in cut evidence; it is not an apparatus error merely because a witness deliberately injects it.

F3: web_attempts lines 503–511 authenticate eligibility and challenge before calling validate. Only known InvalidFields on COMMITTED becomes RequestConflict; ISSUED keeps InvalidFields. The unchanged front-door conflict branch remains the fixed read-only 409 contract; other unavailable/transport failures are unchanged. A malformed changed body cannot become an editable ISSUED correction. These are source facts; HTTP behavior is UNRUN.

## F2 acquired-lease behavior

web_attempts 603–629 creates a connection-bound lifetime scope and stacks mapped leases; same-connection nested callers reuse it. submit at 498–499 additionally holds its admission/read lease around the canonical outer transaction. submit_report at damper 784 places the lifetime context before its real transaction; its opportunistic _drain_locked savepoints reuse that scope. Standalone drain_overflow at 927–929 encloses all per-row transactions.

Python context exit order releases conn.transaction first and ExitStack second. Successfully acquired leases therefore survive helper return, overflow DELETE, and commit/rollback, including CLOSED/expired paths and errors after lease acquisition. The ContextVar token resets in finally while the enclosing ExitStack still owns release. Failure to acquire a lease does not fabricate participation. Unknown pre-existing transaction status gives owns_exit false; a mapped helper refuses at 627–628 instead of treating a savepoint as completion. NO_WEB_MAPPING returns before requiring any web lease, preserving genuinely unbound legacy drainage.

## Remaining concrete P1: pre-helper operation is outside the local barrier

Authority's source claims serialization with every attempt transaction (210–216) and stop_and_wait waiting this owner's transactions (279–285). Its only participation counter increments in lease at 294. ordinary_receipt_transaction (603–622) records the connection/context but does not increment that counter. A standalone drain or legacy submit_report can begin its transaction, claim overflow, run intake_report and wait on the mapping SELECT before acquiring the first lease at 642.

A falsifiable schedule is:

1. Bound owner G1; genuine queued mapped input. Pause the owned drain after its actual transaction begins and before _retain_drain_lease (including a cut inside the mapping lookup).
2. stop_and_wait sees _active zero, returns, and disables serving while the original DB transaction remains open.
3. bind is allowed at 242–255 and installs G2/owners before that transaction has exited.
4. Resume it. The new lease can now be acquired under reopened G2. In particular CLOSED returns at 643–644 before eligible/read_scope, so the old operation may DELETE/commit without any row-generation eligibility check. For COMMITTED, a newly permissive read owner can likewise certify historical minimum scope; that certification does not establish that the pre-restore write operation was quiesced.

If it resumes while serving remains stopped, lease acquisition refuses and matched lineage rolls back. That useful refusal does not prove stop waited the still-open transaction, nor protect a later rebind after stop has already returned.

External coordinated worker quiescence remains necessary across processes/nodes and before actual restoration (plan 98–100). It is unbound here. It cannot silently supply the missing guarantee in the current local stop_and_wait contract. Conversely this review does not claim a correctly quiesced external adapter would fail, or demand a global host/process proof.

Required source cure: one complete owned-operation admission/quiescence boundary must be established atomically with stop before database work in every bound possible mapped-drain path, remain owned through true outer commit/rollback, and prevent an already-started old operation from becoming a new-generation operation after stop/rebind. Preserve legacy unbound NO_WEB_MAPPING, matched unknown-outer refusal, original poison/error rules and finite returned tags. Specify which external worker entry/quiescence adapter owns any remaining unregistered callers; do not call it implemented. CLOSED/expired may retain their no-link semantics, but cannot bypass the operation barrier. I do not prescribe a new controller or reinterpret minimum-read certification as write authority.

## Single witness/interface successor requirements

The existing binding proposal CODEX-FD1C-PRODUCT-WITNESS-BINDING-QUALIFICATION-2026-10-05.md, 17991 / b8ad16c7980833eb0c8e2a84d3e821f2d795cd7903865098d40ae828c66a53c8, remains intact. Its F1 and F3 interfaces bind to the repaired functions above, and its post-helper transaction-exit schedules still apply. Its complete F2 dependency cannot be called sound/frozen for 416 until the operation boundary is cured.

Add to the same coherent fixture/witness source charge:
- Owned transaction cut before mapping lookup/lease: stop completion remains unset while that operation is live; original generation stays fixed until actual transaction exit. Observe actual backend/transaction/barrier ordering, not sleeps or a declared boolean.
- stop then attempted bind while the cut is live: bind must refuse or remain ordered behind completed quiescence; no old operation may inherit reopened generation.
- Genuine CLOSED mapping from the earlier generation at that cut: no-link must preserve the barrier and cannot commit its queue/report work across restore/reopen.
- COMMITTED/expired, canonical web submit, standalone drain and opportunistic legacy submit_report cases bind the same true outer-exit boundary; matched failures preserve original exceptions and queue rollback without quarantine.
- No-mapping legacy drainage with unbound web owner remains a positive; arbitrary caller-owned nesting with a mapping remains a refusal. Successful post-quiescence new-generation work supplies a positive restoration control.

These are design requirements for a different-qualified apparatus, not authored/executed tests or permission to run. The existing 13-family fixture/import/role/policy/generation/resource qualification debts remain; no new apparatus acceptance is inferred.

## Erasure, disclosure and remaining duties

The separately admitted envelope.py _CONTENT_OF_CLASS 62–81 and shred_envelope 84–189 at original 17aec remain the decisive erasure seam: report_content scrubs reports.content_text and clears the wrapped DEK; it preserves the report row. Thus the current report FK is not shown to obstruct that primitive. Actual source-class lifecycle must still invoke close/remove attempt metadata and enforce current read scope/clock under plan 96. That linkage, retention minima, generation custody, key/cleanup/readiness adapters and migration allocation are unbound; no physical-delete compatibility claim is made.

All newly changed source and record text was read within the finite admitted scope. The added records contain relative repository references and fictional/unbound interface descriptions, no concrete account coordinates, private inventory/captures, keys or credentials. Both modules retain admitted predecessor disclosure scope; complete diff introduces no such payload. Generic metadata and exact parent preserve the already reviewed source ancestry; original 12-path product and outside-five objects remain unchanged. Normal backup readiness is for this unaccepted source branch only, not a held checkpoint export or main landing.

The original maker's pre-commit 24b908 mechanical assertion and partial preparation history remain disclosed in HANDOFF-R2; neither it nor this review was a guard refusal. All 13 product families, real app imports/roles/DB/browser, full gates/CI, binding/serving and product acceptance remain UNRUN/unearned. No new supplier or external adapter was read or accepted. Root must commission the finite barrier cure and a different source/operation review before dispatch.

Signed: Codex, independent product-source checker A; 2026-10-05.
