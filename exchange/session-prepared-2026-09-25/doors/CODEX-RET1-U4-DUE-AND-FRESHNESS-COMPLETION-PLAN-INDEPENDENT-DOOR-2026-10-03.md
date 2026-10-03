# RET1/U4 due and freshness completion plan — independent door

## Verdict

**REFUSED for the proposed complete implementation contract, pending three finite corrections below.** The persistent due object, paired input capture and separate application disposition are useful ordinary engineering responses to the demonstrated gaps. This review does not reject those selected requirements or require a new founder decision. It identifies an incompatible existing recovery decoder, the missing concrete walk/application transaction binding, and an unresolved deferred-history predicate.

D is the different checker of F’s plan. This is a T3, off-cliff, inert source review. Nothing was imported or executed. No product, migration, witness, loader, backend, fixture or canon was changed. This report does not accept D’s own frozen SQL or R4 loader. Root adjudicates; B remains the different future product checker.

## Exact subjects and basis

Paths below are relative to P, the already established continuation record root. S means P/source/ret1-rx2-report-2026-10-03. Main is fixed f05c1bc6be77437b03643cf3e9b7aac83a8eb36b, not an inferred current remote state.

| Record | Bytes | SHA256 |
|---|---:|---|
| briefs/CODEX-RET1-U4-DUE-AND-FRESHNESS-COMPLETION-PLAN-DOOR-2026-10-03.md | 8130 | f1091fae28f863bf73a8e71ec6ccc899c37af040cbaa80fcb98e267b1bb7bba5 |
| briefs/CODEX-RET1-U4-DUE-AND-FRESHNESS-COMPLETION-PLAN-MAKER-2026-10-03.md | 8932 | 47bae606aea0b3fd47bbfd5fdbe4e9fc0da8a385d92194a10763cfe7e24c80d7 |
| plans/CODEX-RET1-U4-DUE-AND-FRESHNESS-COMPLETION-PLAN-2026-10-03.md | 33911 | ad7b1a1edcac13531f6912dae58202480c571199ad3b5f6325f435d2e6cfa59f |
| doors/CODEX-RET1-U4-FRESHNESS-AND-DUTY-PLAN-DOOR-2026-10-03.md | 27161 | 43ab2f9724b8eac85bb6ce5f7e897a59c98d15822d5af9bff0bf12c5c01a2eb1 |
| investigations/CODEX-RET1-RX2-U4-LIFECYCLE-TWO-CURES-2026-10-03.md | 33982 | 4f268e0c53a4894285b032684b9498f502b4b82b0c6cf263573d72c6ca0a5bfb |

The complete charge, maker brief and plan were read; completed prior door/specification reads were retained. These actual source identities were independently matched:

| Source | Bytes | SHA256 |
|---|---:|---|
| S/tree/packages/spine/retention/authority.py | 7550 | b84990cdc191e962c5ec3c662b6500ca43c8d50ad53004b775cd6822483f8a03 |
| S/tree/packages/spine/retention/lifecycle.py | 8735 | 0476fafbb904322b750bc31ae7f46ef138b01ee4b29492c681252cdde6820c6f |
| S/tree/packages/spine/understand/runs.py | 38404 | 3059f4311e613f02fa60c087b3860b4f95123f9c8a83a6767e54cc5c84d9d8a0 |
| S/tree/packages/spine/worker.py | 142706 | 9aa362a22a1848990f4ae5d42df8b04763c1d4d3b4e02510b845ffd65c50d7d0 |
| S/migration/UNALLOCATED.sql | 206470 | 9ac2ae9518f10b79ccac435f24e7f2eb93a78132f2867a5d1ac1ef7054245432 |
| main:packages/spine/understand/prompts.py | 41007 | de38ef49874c030eaa9e2b06afea13a3e9e30d39bba72d82a106d26f922a2a4e |
| main:packages/spine/understand/pipeline.py | 116075 | cd2045df7ef0b831c20ea4651ed35927bf3f1d9a1cad854e4932bbc1ac633ef2 |
| main:packages/spine/walk.py | 13401 | a3a2302da83f292abb816ac387052947c411ad8bf14c87c1bfdd5e9430fbc9f3 |

Fresh complete semantic reads included authority.py and lifecycle.py; runs Prompt, prompt_hash, _prose_slice and record_step; worker _recover_sealed_strand and _understand; main prompts render_report, render_card_so_far, prompts_for and _reports; pipeline _card_lease, _round_prompts, _pii_view, run_pipeline, _seal and _seal_pipeline; and the whole walk.py. SQL reads were bounded complete declarations/functions for the relevant source/receipt/policy/authority tables, private ACL/RLS, auth/provision/capture/lock, evaluate, act approval/check, transition/correction/control/hold, work/prepare/retained attempt/erase/bound shred/attempt commit and immutable prose lineage. Truncated displays of evaluate were recovered. This is not a new whole-SQL or whole-worker acceptance.

## P1 findings and finite corrections

### DP-F1 — Control lost-ack recovery cannot use the existing PREPARED-only decoder

**Claim:** Plan lines 47 and 49 select the existing retained-attempt result and matching fresh read to recover an unknown control commit. That decoder is incompatible with the actual control producer.

**Evidence:** SQL record_transition:1093–1118 inserts a retained attempt with status APPLIED at 1106–1107. report_retained_attempt:1264–1281 authenticates the real actor, refuses READY and returns the actual retained status at 1276. Python lifecycle.retained_attempt:11–55 accepts only PREPARED at line 31; a valid APPLIED row raises RetentionTransportError and becomes a neutral recovery failure. The control’s six-cell output and the erasure attempt’s prepared output are not interchangeable status vocabularies.

**Falsifiable consequence:** Commit a lawful PAUSE or correction, lose its acknowledgement, then perform the selected fresh exact-attempt read. Native SQL returns the matching APPLIED attempt; the existing Python reader rejects it. The planned positive recovery cannot establish that otherwise observable known control outcome. Remaining UNKNOWN is truthful but does not implement the selected recovery branch.

**Required correction:** Freeze an operation-aware retained-result contract and update the actual caller/decoder together. It must validate the expected operation/report/attempt and native actor, version, revision, resolution and staging identity; accept the operation’s actual committed APPLIED result, retain PREPARED’s distinct erasure semantics, and continue refusing READY or malformed/mismatched rows. No blanket acceptance of arbitrary status and no inference of rollback from absence. Preserve fresh idle authenticated ownership, actual read exit, neutral errors/cleanup and no replay. Add a lost-ack committed-control positive, a missing-row UNKNOWN control, and a status/identity mismatch negative alongside existing erase recovery controls.

### DP-F2 — The now-admitted walk needs an exact run-set and owner binding

**Claim:** The plan’s general guard instruction does not yet bind the actual advance/routing/recovery call chain. Its own line 121 leaves the walk body owed; the complete admitted body now establishes the concrete missing interface.

**Evidence:** walk.understand_and_route calls run_pipeline at 65–72, advances the card at 102, then calls route_card at 127–131. It passes only the u2 run to routing and its returned dictionary at 148–152 omits the full run map. _advance_to_triaged:155–230 describes the intentional separation from pipeline sealing and performs the CAS UPDATE at 206 onward without the proposed source guard in a shared owner. S/worker._understand:582–683 receives this dictionary and calls assess_and_draft at 666–671. _recover_sealed_strand:484–579 establishes only existence of a pipeline-completed staged/folded event and advances at 508; it does not recover a producer-bound full run set. Main _seal_pipeline:1980–2074 currently records completion without the proposed exact run-set application binding.

**Falsifiable consequence:** A pass commits APPLICABLE runs and completion, then its source changes before walk’s separate advance. A guard placed only in the later worker draft path cannot prevent the earlier stale advance or route. A guard using guessed latest runs cannot qualify recovered completion or the full rooted dependency set.

**Required correction:** Specify the exact ordered completed run-set artifact produced by pipeline completion, its immutable association with that particular completion, and its propagation through walk’s return and recovery. Bind the native current-run guard to the actual advance CAS in the same owned transaction, including recovered advancement without replaying Unpack. Define the exact route and draft owner placements against their real callable transaction contracts before claiming those writes covered; do not assume that wrapping an unread mutator in a transaction is sufficient. Until those downstream producer/owner bindings are admitted and implemented, expose the bounded human-review/incomplete disposition rather than issuing an unguarded current route/draft. Preserve landed-for-human behavior, existing lawful card bases, actual lease rules and prior history. Add correction between seal and advance, between advance and route, and stale sealed-strand recovery controls that reach the real mutations; setup failure is not the red.

This is a missing ordinary caller contract, not a request for a global caller sweep or a new policy. The already identified uninspected approval/send/hold-purpose consumers remain separately owed; their absence is not newly inferred from this file.

### DP-F3 — Deferred APPLICABLE fencing and committed conflict history need different predicates

**Claim:** Lines 99 and 105 select committed structured CONFLICT/INPUT_REFUSED history followed by a sanitized exception. Line 101 requires deferred rechecking of every source/parent/key/lifetime for all qualified application rows but does not state the disposition-specific predicate needed to make that history branch executable.

**Concrete contradiction to rule out:** A valid capture at version 1 is later compared against version 2. Final evaluation correctly creates CONFLICT/VERSION_CHANGED, no prose, and a structured historical run. If the deferred guard requires current-vintage equality for every captured application row, it necessarily rejects that same CONFLICT row, rolls history back, and cannot reach line 105’s selected known historical commit. Merely retaining a tentative disposition before the deferred failure is not committed history.

**Required correction:** Freeze a closed deferred rule for each disposition. APPLICABLE, including no-prose and pending-initial output, must revalidate the complete current rooted basis and eligibility in the actual owner. CONFLICT/INPUT_REFUSED/UNQUALIFIED history must validate immutable capture/identity, the native disposition/reason and absence of new prose/key/commitment/current application, without requiring obsolete input to become current. Define the treatment of a source change or expiry that occurs after an initially APPLICABLE evaluation: either the owner truthfully rolls back, or a separately specified native transition retains unapplied history; never imply both committed history and a rolled-back row. Retained-history failure must not leak actionable claims. The known-commit exception must be emitted only after actual exit; unknown exit remains UNKNOWN. A version-change history-commit positive and a change-at-deferred-boundary control can falsify the two branches. This is plan underspecification, not an observed failure of an implemented successor.

## Requirements that stand

The selected due object has a concrete private owner, uniqueness, original receipt/clock/policy/deadline identity and append-only state history (plan 23–41). It separates recognition from an erase attempt’s READY and puts recognition before the separate erase owner. Actual current prepare_due_report_act:1241–1263 creates READY only for expired, eligible, unkept sources; attempt_commit:1392–1402 refuses standalone READY. The plan correctly does not use that uncommittable attempt as durable overdue responsibility. Late keep/lift must retain the original debt and actual native foundation; a missing clock/policy cannot create a deadline. The real native producers, not the fixture, must establish each due transition.

The paired snapshot road retains both Prompt turns and the existing hash framing, previous-round sibling deep copies, PII checks before calls, ordered rendered reports and native ancestry. Main _reports:716–760 currently reads content by received_at/report_id without the new eligibility/vintage fence; the proposed captured render must replace that second read in production. Existing _seal:1883–1920 uses original refs and augments u2 input refs with taxonomy; implementation must carry the actual step-specific complete capture rather than compare incompatible reference arrays. No latest-head read may manufacture response provenance or prior-run lineage.

Pending segmentation alone must not block lawful first understanding. Missing original receipt/policy/clock/key/access, erasure, expiry or stale vintage must still refuse actual source-word use. A matching pending-initial input may yield current structured output with zero new prose; storage WITHHELD is neither permission to dispatch ineligible words nor permission to apply a stale returned classification. Genuine qualified fresh v2/v3 must retain original receipt/clock and earlier immutable history. Corrected work cannot rewind approved, in-flight or terminal cards to received.

PR298 is engineering authority for completing these duties, not proof of implementation and not authority to weaken CONFLICT/application-ineligible into prose-only WITHHELD. The fixed U3 row and successful record_step tuple can be preserved through a separate native disposition and fixed post-known-commit exception, provided DP-F2/3 are closed. No supported reserved policy conflict was established; these are ordinary corrections within the selected promise.

## Reading and acceptance limits

The maker’s historical omission ledger cannot be reconstructed from its line-145 statement. Root reports fresh rereads of the specified authority, SQL, runs, worker, prompts and pipeline spans; those are new receipts, not proof that every previously omitted line was only metadata. Operative SESSION_USER/tenant/control statements were potential filter matches. This checker read the admitted complete authority/lifecycle functions and relevant native authentication/control/ownership clauses directly, so the findings above do not depend on that unsupported historical full-reading inference. Private/contact values and held sources were not used. No general reread is required by this disposition.

Once the three finite corrections are frozen and differently checked, useful implementation increments can proceed under a separate maker charge. Actual snapshot/due/application schemas, ACLs, transaction/deferred behavior, input/output privacy, genuine red-first controls, unchanged 20 methods/71 cases, and complete real downstream owner mappings remain to be proved. Installer/driver/backend qualifications are distinct subjects. The uninspected approval/dispatch/hold-purpose joins, metadata retirement schedules and full RET-1/RX-2 classes remain open. No source-only GREEN, installation, runtime, whole-unit, gate, CI, landing or production acceptance follows.

Only this new ordinary door was written. The frozen plan/product/SQL/Python/R4 loader/witness bytes and previous failed-run evidence remain untouched. Q39–Q42 and specific stopped receipt/checkpoint, raw37, private/vault/transcript/client-state/provider/paid boundaries remain. No guard refusal occurred. STOP for root preservation and finite adjudication.


## A1 independent recheck — 2026-10-03

**SOURCE_PLAN_READY at the bounded corrected plan scope. DP-F1, DP-F2 and DP-F3 are closed by F’s A1 specification.** This disposition supersedes the initial refusal for the composed plan only. It does not accept implemented source, native ownership, installer, runtime or product behavior. D is F’s different checker; B remains the future product checker. T3, off the execution cliff.

### Exact composed subject

- Recheck charge: briefs/CODEX-RET1-U4-COMPLETION-PLAN-A1-RECHECK-2026-10-03.md, 3022 bytes, SHA256 cc0c0098e189587d48b18028c97faffb6b351c5de39bd28560c38e5440824d0f.
- Complete F plan: 63993 bytes, SHA256 b381613fbbe9fb26dd1e23bf88831c71ada6099b6d7c13a5fd3d7d6c27b4d4b1.
- Preserved original plan prefix: 33911 bytes, SHA256 ad7b1a1edcac13531f6912dae58202480c571199ad3b5f6325f435d2e6cfa59f.
- Complete controlling A1 append: 30082 bytes, SHA256 c890a2bb624244f172862bf7271b1e5a96aa1affb04f4585b4936f2904a86db1; all89 append-local lines read.
- This door’s historical prefix remains exactly14955 bytes, SHA256 879ca4168fc5cab33208826682b96c624d8b7188a811b4e9044ad3a05a3d7eed.

A1 citations below count lines within that append. Earlier exact source receipts remain operative. Additional main source identities were independently matched through the fixed origin/main blobs:

| Public main source | Bytes | SHA256 | Semantic read |
|---|---:|---|---|
| packages/spine/walk.py | 13401 | a3a2302da83f292abb816ac387052947c411ad8bf14c87c1bfdd5e9430fbc9f3 | Prior complete receipt retained; actual caller/CAS edges rechecked |
| packages/spine/route/apply.py | 33883 | 0bfd1c908fae178e3af9e1a977634e22ffd0cccd02e83b8fb3cbf3858480eb3f | Whole624 lines |
| packages/spine/notify/draft.py | 17207 | 1414913a3e0b7c754ca476a5be6f4fc038cd8358fee0d4567b6cbd2a04ea4ff1 | Whole301 lines |
| packages/spine/notify/compose.py | 53354 | ddec23b8b4692840b36ee30fa03a5110fed5a8d409702ea34176da5e47dc9452 | Complete compose_notice395–570; module imports/constants, no record_approval body |
| packages/spine/criteria/people.py | 68081 | 2e243784c103a2cf73da08e6c7a6bdd15a6a7ac320c4cf8adaee13938a461808 | Complete seal_assessment950–1260; module imports/constants, no follow-on bodies |

Complete main pipeline._run_pass1530–1880 was also read this recheck; its whole-blob identity is unchanged from the initial door. Current SQL.correct_report_source1119–1153 was rechecked within the already admitted frozen SQL. No import or imported dependency body was followed. The corrected complete people.py digest at A1:87 controls its preceding typographical truncation; actual blob matches that correction.

### Three finding dispositions

**DP-F1 — CLOSED at plan scope (A1:9–23).** The existing PREPARED-only erase reader is preserved. A separate report_control_receipt endpoint and retained_control reader select actual APPLIED control results with closed types/cardinality and native act/actor/report/resolution/staging/version/revision joins. ControlExpectation is captured inside the real control owner and cross-checked against its six-cell result before exit; recovery compares that exact expectation on a fresh authenticated read-only RR owner. Missing attempt remains UNKNOWN; wrong found identity/status refuses; read-exit/cleanup failure cannot claim known commit. The repeat-SCOPE exception is supported by actual correct_report_source1141–1147: an existing scope makes v_correction true, increments version, and records SOURCE_CORRECTION while the act’s declared operation remains SCOPE. The new endpoint must prove this retained transition, not infer it from a later head. Failure before a usable exact receipt remains expressly unresolved; no latest-attempt guess or replay is introduced. These literal producer/decoder changes resolve the initial APPLIED incompatibility without weakening erase recovery.

**DP-F2 — CLOSED at plan scope (A1:27–59).** The proposed pass/run/completion relations, exact native entries and closed completion object now bind the particular pass and complete direct run set. Actual _run_pass seals one ID per step, returns the claims/runs together, and only breaks early at its genuine u1 gate1854–1855; A1’s full ordered set or genuine gated prefix matches that producer. Structural no-call rows remain real associations. Partial/unbound failures cannot produce a qualified completion.

The new walk owner holds the shared complete current-root locks, executes the real advance CAS and entire route_card resolve/mutation chain, records consumption and defers validation before acknowledging success. This is compatible with actual route/apply.py: commit_action opens conn.transaction at302, stages the move and event together336–342, and raises an ActionRefused only after that inner context343–344. Inside the proposed outer owner this is a savepoint; propagated refusal can roll back the earlier advance. route_card’s resolve read479–482 and all three commit branches512–513,556–557,569–570 remain inside that same owner. No generic engine semantics or human override rule is replaced.

The complete artifact/run map is carried through walk to a separate whole draft owner. Actual draft._assess reads the audience and calls seal_assessment; seal_assessment1190–1260 opens its own transaction and inserts snapshot/event. The seating/protect transaction at draft120–139 and compose_notice495–570 likewise nest on the same connection. A1:53–57 therefore binds an implementable outer transaction across the real assessment, seating/protect and composition producers, including the zero-audience path, rather than mistaking those inner exits for committed success. Exact DRAFT consumption supports recovery without duplicate composition or guessed snapshot selection. Imported template/criteria implementations were not reaccepted here; actual integration still must demonstrate their behavior under the selected owner.

Strand recovery now reads the particular producer-bound, unconsumed completion and current strand, refuses missing/multiple/legacy associations, and performs only guarded advancement. It preserves the incumbent continue behavior and never reruns Unpack, routing or drafting. Fresh exact phase-consumption recovery leaves absence UNKNOWN. ADVANCE_ROUTE/RECOVERY_ADVANCE exclusivity and private origin/phase writers prevent a caller’s generic success marker from supplying that proof. Implementation must actually establish the strand association and native uniqueness/ACL/deferred rules; their current existence is not inferred.

Historical citation correction: the initial DP-F2 references were shifted. At the authenticated fixed-main walk blob the advance call is100, route call133–137, complete return149–152 and CAS217–221. The complete function spans and underlying advance-before-route/missing-full-run-set finding remain unchanged; this append corrects coordinates without rewriting the first report.

**DP-F3 — CLOSED at plan scope (A1:63–79).** APPLICABLE rows, including structured/no-prose/pending-initial cases, retain the complete deferred currentness fence. A change or expiry before owner exit selects rollback, not invented committed conflict history. Genuine captured CONFLICT/INPUT_REFUSED rows instead preserve a native immutable evaluation witness, closed reason precedence, exact capture/run/application identity and zero new prose/key/commitment/current consumption. Their history guard does not demand that obsolete roots become current. NO_CAPTURE remains explicitly UNQUALIFIED, not a fabricated empty-current capture. Malformed capture fails transport rather than silently choosing history. The post-known-commit fixed exception remains before _seal returns claims; rollback advertises no retained new run, ambiguous exit remains UNKNOWN, and recovered unapplied history cannot become actionable. This makes the selected history-commit positive and current-boundary rollback branches distinct and falsifiable.

### Readiness, ceremony and retained limits

No new P0/P1 plan conflict was established. The three cures are ordinary completion of PR298’s existing promises. They preserve lawful pending-scope first understanding with no new prose, actual source-word eligibility, complete ancestry and prompt hash, source correction/original clock history, and application-ineligible stale output. PR298 is not implementation evidence or permission to narrow those guarantees.

This passed plan supports independent witness completion/source authoring and coherent bounded implementation preparation. Settlement Part V’s red-first ceremony remains: independently freeze compatible real-behavior controls, obtain the required observed old-source reds through an explicitly qualified dispatch, and secure different review before successor product build. Missing new API/schema, import/fixture/driver failure, latch/owner setup error or a skipped case is not an intended behavioral red. Original20 methods/71 cases and proposed73 are still UNRUN; this door neither changes those witnesses nor waives their predicates. No full installation, native fixture run or further loader run is authorized by plan acceptance. There is no concrete conflict in that sequence; stopped prerequisites remain stopped and useful inert witness preparation can continue separately.

The exact current-strand/pass association, producer-only private writes, complete lock ordering, no-echo transports, actual COMMIT/savepoint behavior, unknown-outcome recovery and real mutation controls must still be proved in successor source and native evidence. Approval/send vintage joins, genuine hold-purpose consumers, metadata retirement and broader retention classes remain explicitly owed. Source-plan readiness does not confer gate/CI/clone/landing or whole-unit acceptance. A1’s fresh reading note accurately distinguishes new receipts from the unreconstructable historical omission ledger.

Only this bounded ordinary recheck was appended. No product, witness, driver, source/config/admission, installer, runtime, Git or canon action occurred. In particular the refused R5 three-file write and Q43 remain stopped; this different report charge neither releases nor retries them. Q39–Q42, private/vault/transcript/client-state/raw37/provider/paid and exact stopped receipt/checkpoint boundaries survive. No guard refusal occurred in this recheck. STOP for root’s independent byte check and adjudication.
