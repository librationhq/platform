# OV1b six literal contract cures — proposed addendum, 2026-10-03

F is the original plan maker and prospective product maker; B owns independent witnesses, D/root judge this addendum. Requested GPT-6.1 Sol High; no serving telemetry observed. T3 life-safety/privacy design at the queued-word-loss cliff. This is proposed engineering, not operative policy, accepted source, witness evidence, migration allocation or runtime authority. G's GS1 checkpoint remains frozen; no product/witness/runtime action accompanies this save.

Basis: complete original plan36314/SHA256ceb3be0371216fa6ec447a7c498b721e62f27a0e5c46474e70f6204ba75a5aee; complete D door19416/SHA256e2fb37afa2106448a4a3d78de891481138321722316e90cf668a02698c0ec0a9; complete cure brief5239/SHA256326dca759e863f83e11ea053cbfaae4b673b28952844bef1459e3d2f682049a9. The original plan is unchanged. These literal replacements prevail only over the identified proposed clauses; all other safeguards, mappings, writers, duties and independent controls survive.

| Finding | Original plan lines replaced/qualified | Controlling successor |
| --- | --- | --- |
| OB-F1 | 61–62,70,92 | §1 claim tuple/result contract |
| OB-F2 | 61,86,93 | §2 distinct unchanneled entry |
| OB-F3 | 54,88–98,115 | §3 pager allowance/writer |
| OB-F4 | 42–44,56,63–67,70,86 | §4 state/ID/once-only table |
| OB-F5 | 68,106,119,121–128 | §5 recovery; EMPTY removed |
| OB-F6 | 43–46,54,65,80,86,119 | §6 envelope birth/binding/retention |

Original line5's T2 design label is superseded by this charge's T3. Original line11's pending-question status is historical: the founder released Q33/Q35/Q36/Q37/Q38, with each exact scope retained. Q37 is DL1 only; no OV1b held-source or runtime permission follows. PR296's NOT READY remains until a different review accepts this correction. No new founder choice is needed.

## 1. OB-F1: locked input and poison-reacquisition result

The authoritative claim is the ordered tuple:

`(claim_id, tenant_id, overflow_id, payload, priority, enqueued_at, not_before, source_channel)`.

claim_id is DB-issued; every remaining value comes from the SAME locked queue row, before any output creation. not_before is returned even when SQL NULL. source_channel is the actual generated column; it may be NULL on the unchanneled arm. The six identity/input fields compared after rollback are tenant_id, overflow_id, payload, priority, enqueued_at and not_before. source_channel must also equal the generated value of that current payload; it is not independently supplied or repaired.

`claim_overflow(tenant_id, source_channel)` retains the incumbent valid-channel, active/not_before eligibility, lane order then enqueued_at, LIMIT1/FOR UPDATE SKIP LOCKED. It returns exactly one tagged result, not an ambiguous absent Python value:

`{status, claim, outcome}` with exactly these three keys. claim is the tuple above or None; outcome is §5's completed-outcome tuple or None. Fresh status CLAIMED has claim/non-null and outcome/None. NO_ELIGIBLE, BUSY, INPUT_CHANGED, NOT_FOUND, LEGACY_UNVERIFIED and UNOBSERVABLE have both None. ALREADY_FINISHED has claim/None and its validated completed outcome/non-null. No negative result echoes payload, timing, priority, contact, another tenant or exception text. Ordinary selection returns CLAIMED or NO_ELIGIBLE; SKIP LOCKED is not an assurance that no eligible row exists.

Python saves the exact claimed tuple. Its poison call is:

`reclaim_overflow_for_dead_letter(tenant_id, overflow_id, expected_payload, expected_priority, expected_enqueued_at, expected_not_before)`.

No omitted/default not_before parameter is permitted. expected values are comparison-only process/parameter data, never stored, logged or used as dead-letter source. JSONB payload comparison preserves typed values and strings while ignoring object-key ordering; all scalar comparisons use IS NOT DISTINCT FROM, with timestamps compared as typed instants. NULL/NULL is equal; NULL/non-NULL is changed. No COALESCE to an invented deferral or later unlocked reread.

On a fresh transaction after the failed attempt has actually rolled back, first check the retained completed outcome, then attempt the exact active-row lock with SKIP LOCKED. Recheck completed outcome after a lost selection/race. A visible same-tenant active row skipped because another transaction owns its lock yields BUSY; its contents are not returned. A locked row whose compared fields differ yields INPUT_CHANGED and no claim/output. An exact locked match issues a NEW DB claim with the complete fresh tuple. A validated committed v2 outcome yields ALREADY_FINISHED; legacy/missing/inconsistent identity follows §5, never an invented success. Transaction isolation/statement ordering must not turn a concurrent winner into an unsafe replay: acquisition itself rechecks current active state and protected uniqueness.

Tenant mismatch refuses before foreign lookup. SQL exception/refusal diagnostics are fixed machine codes, not words: OV_TENANT_REFUSED, OV_BINDING_REFUSED or OV_STATE_INVALID, SQLSTATE23514 for these explicit checks. SQL errors caused by privilege/schema/connection/constraints remain their actual errors and roll back; they never become INPUT_CHANGED or poison. Logs/handbacks expose only approved code/class plus non-person execution identity, not driver parameters or raw error detail. The original typed IntakeInputInvalid rule remains the ONLY poison-class admission. Retry states do not grant a committed pending claim; the attempted transaction ends/rolls back before another claim.

## 2. OB-F2: incumbent unchanneled acquisition

Add exactly `claim_unchanneled_overflow(tenant_id)` returning the same tagged contract, CLAIMED or NO_ELIGIBLE. Query only this tenant's `source_channel IS NULL AND drained_at IS NULL`, `ORDER BY enqueued_at LIMIT1 FOR UPDATE SKIP LOCKED`. Return the complete §1 tuple, including current priority/enqueued_at/not_before and the NULL source_channel. There is NO not_before eligibility test, lane sort, channel headroom test or channel advisory prerequisite. Equal-time ordering keeps the incumbent semantics; no new fairness order or sweep is introduced.

The existing sweep remains before/outside channel headroom and retains its existing limit/per-row transaction. Its actual raw payload is copied by finish_overflow_dead_letter under the protected claim. Neither Python nor SQL manufactures a valid channel/report. The fixed unchanneled reason remains `queue row names no usable source_channel`. A quarantine failure prevents scrub/finish and does not increment swept. A skipped/absent row returns NO_ELIGIBLE, not a claim that all remaining input is absent. No later acquisition of a channel advisory lock after the queue lock. The current generated-channel totality obligation remains independently necessary.

## 3. OB-F3: paging remains a real writer

Add current paging.py::_page to the writer map for bound overflow-shaped quarantine. The existing sweep selects `paged_at IS NULL AND reconciled_at IS NULL`; it creates spine.pages with page_one_per_subject DO NOTHING, then page.sent staging and paged_at in the SAME transaction. A newly sent page may change ONLY paged_at from NULL to that operation's DB now(). Repeated selection loses the existing page uniqueness and returns0 without a second page/stage or changing paged_at. This is not a quarantine source rewrite.

The ordinary guard permits that exact timestamp transition while all tenant/quarantine/source/overflow/payload/creation/machine-reason fields remain protected. Non-NULL paged_at cannot be cleared or replaced by an ordinary caller. Existing named reconciliation columns and the authorized QR1 scrub remain separately permitted; shield mutation concerns bound reports, not an allowance to rewrite quarantine. No new pager privilege over claim/result state, and no exclusion of the incumbent pager by the new protected-row guard.

## 4. OB-F4: exact once-only report/dead-letter state machine

Add nullable protected dek_id to the transfer: an identity only, never salt, narrative, reporter/class shadow or digest. The complete cardinalities are:

| State | card_id | dek_id | report_id | received_staging_id | quarantine_id |
| --- | --- | --- | --- | --- | --- |
| CLAIMED | NULL | NULL | NULL | NULL | NULL |
| CARD_READY | one | NULL | NULL | NULL | NULL |
| ENVELOPE_READY | one | one | NULL | NULL | NULL |
| REPORT_READY | one | one | one | NULL | NULL |
| RECEIVED_READY | one | one | one | one | NULL |
| FINISHED_REPORT | one | one | one | one | NULL |
| FINISHED_DEAD_LETTER | NULL | NULL | NULL | NULL | one |

These are the only states. No pending state may commit. Every created ID is DB-generated, unique, tenant-coherent and registered by the SAME guarded function/transaction that creates the actual artifact. Exactly one owning xid/backend plus current active queue is required for every pending step. Lock queue then transfer, preserving the original advisory-before-queue order where applicable. No caller-supplied existing card/report/envelope/staging/quarantine ID is a creation input.

Each public output entry returns exactly `{status, claim_id, artifact_id}`. artifact_id is its newly generated card_id, dek_id, report_id, received_staging_id or quarantine_id; report finish returns its registered report_id. status is the resulting state below. No source fields accompany that result. The private salt-bearing return needed by ensure_envelope is confined to §6.

- overflow_create_card(claim_id, overlay_state): ONLY CLAIMED/all IDs NULL → CARD_READY; create exactly one card and register it atomically. Preserve actual normal producer overlay/EM2 semantics.
- overflow_create_envelope(claim_id): ONLY CARD_READY/dek and later IDs NULL → ENVELOPE_READY; §6 creates/registers one envelope.
- overflow_record_report with the original normalization/occurred_at/priority inputs: ONLY ENVELOPE_READY/report and later IDs NULL → REPORT_READY. Derive source/tenant/card from protected input; no supplied output identity. Preserve the original upward floor, current desk received_at and queue-arrival provenance mapping.
- overflow_record_received(claim_id, receipt_payload): ONLY REPORT_READY/staging/quarantine NULL → RECEIVED_READY. Create exactly one actual report.received staging row and register its ID, validating §6 and the original receipt mapping.
- finish_overflow_report(claim_id): ONLY RECEIVED_READY/exact full report cardinality → FINISHED_REPORT. Validate actual current locked source and all actual produced rows before same-transaction queue mark/scrub.
- finish_overflow_dead_letter(claim_id, reason_code): ONLY CLAIMED/all report-arm IDs NULL → FINISHED_DEAD_LETTER. Create exactly one quarantine from current locked input, record its ID, then mark/scrub in the SAME transaction. The permitted fixed poison reason vocabulary comes from existing deterministic validation; no arbitrary exception string.

A repeated creation, ID replacement, skipped step or either arm switch raises OV_STATE_INVALID before inserting anything. A statement/function failure undoes its complete statement; Python rolls back the entire row-transfer attempt, including earlier artifacts and pending claim. If a lawful savepoint caller catches a refusal, the pre-call state remains intact, but it cannot commit that pending state or continue as a successful drain. A repeated finish on a committed token is not a success-return API: recover through §5. No orphan/overwritten artifact may commit; ordinary direct SQL cannot create result-origin rows for a protected card/claim or change registration fields. ALWAYS/deferred current-row checks enforce exact state/IDs, rather than trusting transient trigger NEW or final non-null counts alone.

Initial finish and its commit validate the actual live receipt/envelope/report/source. After a valid completed transition, outcome identity survives approved report shredding and staged folding/bookkeeping/pruning. Subsequent legitimate lifecycle operations preserve the protected final relation and do not require raw queue words or a permanently live staging row. This phase distinction is required source/runtime composition, not a claim that unread folding/verifier code is sound.

## 5. OB-F5: recovery precedence; EMPTY is removed

`overflow_outcome(tenant_id, overflow_id)` opens a fresh lawful read-only REPEATABLE READ transaction after the uncertain connection has been closed. Tenant match is checked first. All metadata/queue observations use that one consistent snapshot. It never locks in a new claim, creates output, reconstructs words or normalizes a historical finish.

Return exactly `{status, outcome}`. outcome, when non-null, is the ordered wordless tuple `(tenant_id, overflow_id, claim_id, binding_version, kind, card_id, dek_id, report_id, received_staging_id, quarantine_id)`. kind is REPORT or DEAD_LETTER with §4's finished cardinalities. No input fields, salt, actor/contact or reason narrative are returned.

| Lookup, in this precedence | Status | outcome | Permitted response |
| --- | --- | --- | --- |
| Valid committed protected v2 transfer/outcome, whether queue retained or lawfully removed | COMPLETED_REPORT / COMPLETED_DEAD_LETTER | actual stored tuple | Return actual identity; never replay |
| Transfer/queue linkage inconsistent, durable pending state, mismatched version/IDs or known attempted identity not verifiably resolved | UNOBSERVABLE | None | Preserve responsibility; stop/retry lawful lookup, no replay/success |
| No completed transfer; positive same-tenant current active row, no completion IDs/time and no inconsistent durable claim | ACTIVE | None | Only fresh guarded acquisition of current input; not reuse old claim/words |
| Visible finished legacy/unproved record | LEGACY_UNVERIFIED | None | No v2 acceptance/backfill/replay |
| No visible same-tenant queue or protected transfer | NOT_FOUND | None | No conclusion about attempted commit; no replay/success |
| Lookup permission/schema/connection failure | exception, sanitized existing unobservable reporting | no result | No outcome claim or replay |

A present completed transfer with contradictory retained queue is UNOBSERVABLE, not a usable completed result. A legitimately removed queue is compatible only with the protected retained outcome and recorded v2 final cardinality; queue absence alone proves nothing. Current existing result rows may be lawfully shredded/pruned; stored protected identities and approved lifecycle phase remain the historical linkage, not proof of present narrative or universal retained-history completeness. A missing result outside such established lifecycle is inconsistency, not assumed retention.

A foreign overflow UUID and a nonexistent UUID supplied within the current tenant both yield the same NOT_FOUND/null shape. A foreign tenant argument fails the pre-lookup tenant check without disclosing existence. ACTIVE is a snapshot observation, so a concurrent finish may occur before acquisition; the guarded fresh claim must recheck and refuse/recover, never duplicate. No EMPTY status remains. A fresh submission with a new queue identity is outside uncertain-transfer recovery/FD2, not an automatic answer to NOT_FOUND. Unavailable legacy evidence remains unproved; counts/timestamps/same-campus FKs do not rehabilitate erased input.

## 6. OB-F6: protected envelope birth, validation and later erasure

Select DB-owned envelope birth for the queued claim; reuse the existing envelope format and existing content_commitment algorithm, not a second fingerprint. Proposed overflow_create_envelope(claim_id) accepts NO salt, person_ref, class, card or dek_id supplied by a caller. It derives tenant/card from the fresh claim and person_ref from the exact §4/original canonical reporter normalization, using `anonymous` only for NULL normalization; data_class is fixed `report_content`.

It creates one fresh32-byte cryptographically random salt through a fixed schema-qualified cryptographic primitive, stores the current DEV-IDENTITY bytes in wrapped_dek, stores SHA256(raw salt) bytes as salt_commitment, hold_scoped_rewrap=false, shredded_at=NULL and existing created_at default. DB-generated dek_id and protected transfer registration commit together. The function-owner/ALWAYS birth guard denies ordinary runtime creation or adoption of an envelope for a protected fresh card, including another class/person. Existing nonqueued ensure_envelope's lookup/create semantics remain unchanged.

For the optional queued path, ensure_envelope's keyword interface gains `overflow_claim=None`; absence is byte/behavior-compatible ordinary intake. Presence contains only opaque claim_id, uses the same connection/outer transaction and calls guarded envelope creation. It compares the existing tenant_id/person_ref/data_class/card_id arguments to the derived result; mismatch refuses before returning material. Its internal result is `(dek_id:str, salt:bytes)` as today; the private guarded SQL return additionally identifies the resulting state/claim/card for validation. Salt is returned only to that producer for current commitment construction, never a public outcome/refusal/log/report. A second queued invocation refuses instead of silently reusing an existing envelope; ordinary nonqueued idempotent reuse remains intact.

At envelope creation, receipt registration, initial finish and commit validate actual live: tenant_id, dek_id, normalized person_ref, report_content class, exact fresh card_id, created identity, shredded_at=NULL, hold_scoped_rewrap=false,32 raw salt bytes and SHA256(raw salt)==salt_commitment. The receipt commitment is exactly `{alg:'sha256-salted-v1', hex:lowercase SHA256(raw_salt || original_content_text.encode('utf-8')).hexdigest(), dek_ref:str(actual_dek_id)}`. Compare its actual payload/card with the actual new report/card/envelope; no caller digest asserts correspondence. Reporter normalization is lawful transformation, not an unchanged raw-payload equality requirement. Nonqueued falsy content still takes its existing no-envelope arm. Normal queued _validate rejects empty/invisible content; no valid-empty queued report or unrelated empty-case family is invented.

The composition must bind the qualified random/digest primitives, extension ownership/schema and installation/effective privileges in the allocated migration, without writable resolution or fallback. Their presence is not asserted by this report; it is part of the original digest/install/source acceptance work. Missing/incompatible crypto aborts safely before finish. This keeps the existing32-byte random-salt/SHA256 algorithm; it does not introduce an unsalted content commitment, copy salt into transfer state, or assert that DEV-IDENTITY is deployed KEK wrapping.

**After completion:** ordinary runtime cannot replace tenant/dek/person/class/card/created_at/salt_commitment/hold_scoped_rewrap, rewrite wrapped_dek, fabricate shredded_at, delete a bound envelope or redirect the immutable receipt dek_ref/commitment. Report shield_level remains its separate lawful mutable field. No generic caller GUC, arbitrary byte pair, owner-membership or future rekey flag is an authorization escape.

**Named lawful shred transition:** adapt existing shred_envelope to a narrowly privileged bound-slice operation `shred_bound_slice(tenant_id, dek_id)`, invoked through the existing admitted retention/shred caller rather than inventing a new human act. Tenant/session comparison is mandatory. It resolves and locks the actual envelope and whole same-tenant/person/card slice in current data_class order; the source's cardless/unregistered-class/no-content-erased refusals remain. It executes ONLY the registered fixed report_content and ai_prose scrub statements with the current anonymous/NULL sentinel mapping, requires actual nonzero scrub rowcounts, then sets the slice's wrapped_dek to empty bytes and shredded_at to that operation's DB now in the SAME transaction. This preserves the current primitive's repeat-call behavior, including its operation timestamp assignment; it does not claim a new once-only shred timestamp policy. Fixed SQL cases replace no policy and introduce no arbitrary dynamic identifier/template. Failure rolls back the entire slice, never reports partial erasure.

The bound guard recognizes only the narrowly granted private function-owner execution for those exact erasures, never caller-set flags. It changes no tenant/person/class/card/created/salt_commitment/dek linkage, and grants no unrelated report/contact rewrite. Existing lawful non-bound operations remain compatible. Outcome metadata and immutable historical salted receipt remain; after salt destruction they do not claim current commitment recomputability or retained words. Stage fold/prune and R172 queue removal preserve the final identity, not a second narrative copy. QR1/R174's separate report-making/quarantine scrub remains in its actual transaction; no envelope function substitutes for it.

No rekey/rewrap mutator appears in the complete admitted envelope source. This proposal grants none. Any actual future KMS/retention rewrap uses its separate reviewed authority/interface and must preserve this protected linkage; blanket key mutation is not an exception here. No actual retention act, key access, deletion grant or new permanent private storage follows this design.

## 7. Exact independent witness amendments; all UNRUN

Preserve original families1–10 and every original ordinary/direct-runtime/bypass/failed-dead-letter/atomicity/headroom/legacy/operator/EM2/QR1 obligation. Add these discrimination legs inside those families, not a new suite or runtime grant:

- F1/families4,6: return actual locked NULL/non-NULL not_before; forward the exact tuple. Change only deferral after rollback alongside existing same-id payload/priority/time controls; demand INPUT_CHANGED with no payload echo/claim/outcome. Competing locked current row → BUSY; genuine completed retry → ALREADY_FINISHED actual IDs. Sabotage dropping not_before comparison must fail.
- F2/family3: deferred NULL-channel row precedes an undeferred later row despite competing lane order/full channel headroom; it is actually claimed/copied/finished under the incumbent enqueued order. Second worker skips its lock. No synthetic channel or report; filing failure leaves input and count unchanged.
- F3/families3,8: real pager creates one page+page.sent+non-null paged_at on a bound DL in one transaction; second call returns0. Payload/source/reason/ID alteration in that transaction refuses; failure preserves all prior fields and no partial page. Reconciliation and QR1 remain separate positive controls.
- F4/families1,5,7: repeat each card/envelope/report/received creation and each finish, replace an ID, skip a stage and switch both arms at each pending state. Observe actual row counts/orphans/registrations, immediate refusal and pending-commit refusal; successful real report and DL paths exercise exact return shapes. Sabotage nullable-field/step guards must expose duplicate output.
- F5/families6,10: lose acknowledgement after actual commit; remove only the lawful finished queue while retaining transfer; return exact completed outcome without replay. Contrast positive ACTIVE, genuinely absent/foreign UUIDs, unavailable lookup, contradictory queue/transfer, durable illegal pending metadata and erased legacy. No negative status permits output creation or counts as success; snapshot race still guarded by fresh acquisition.
- F6/families1,5,7,8: independently check actual salt_commitment and UTF-8 salted hex/dek_ref, anonymous/visible-ref mapping, class/card/person/tenant/salt/created reassignment, forged envelope/receipt, ordinary direct SQL birth/update/delete and repeated queued ensure. Each illegal alteration refuses with original words retained. A real lawful slice shred erases source/prose+salts together and leaves protected final IDs/receipt unchanged; unknown-class/zero-scrub/failing member rolls back. Ordinary nonqueued reuse/falsy-content compatibility remains; no invalid queued-empty positive. Source/default-grant and private-owner bypass controls remain necessary.

B alone authors witness source after D/root accept the complete effective plan. Actual runtime must separately qualify privileges, crypto/Unicode installation, transaction/savepoint boundaries, folding/pruning and source composition. No test, import, DB, migration, provider, paid or held operation was performed here.

## Source receipts and finite stop

Fresh inert git-show reads used GIT_NO_LAZY_FETCH=1, GIT_NO_REPLACE_OBJECTS=1, GIT_ALLOW_PROTOCOL=''; no fetch/ref sync. Current public envelope.py was read whole189lines:10417/SHA256ff55ac9dd6558a7230a49b770bcba06852ba469488015bc803adb26aae2e3382; it equals admitted historical bytes. Current paging.py232–294 (whole _page249–294):16774/48f60d0db8489b607fa2e5a8b6ab0ab7754257ca79530c3425e0679917fe8a95. Historical damper.py _CLAIM_SQL533–541 and complete unchanneled definition1112–1175:82622/1d932d7914268b1ca9543e63082c52e33be49deb28270239eaa850f2934e04ea. Historical intake_report36–177:9666/a824b638ede717a63996de2ae8636d4e2e7bf4467bdc7edb4ad92898928b2844. Current0007 envelope table151–173:11927/3cf852bc440ea536972ea7842d81624c50473fa2755d742f747d579b10bfbf92; current0021:1–58:5810/d09946a123862d782f3092e3c7461298a28f48eec4f7f91c44034c1f68b239e7; current0004:1–105:11447/ec8c1c7458462fab436eb3a1b73d036b95aa91ee40b8ed84de14257f9f573d04. Historical basis985fec6261d7caeb23a35f2f5d65fd6588fa0039; cached mainf05c1bc6be77437b03643cf3e9b7aac83a8eb36b. Whole hashes establish identity, not broader read scope, remote freshness or runtime proof. Git temp-directory warnings are tooling limitations only.

No held app/router/proof/verifier/archmap/private/key/environment-data read. Exact shared-source composition, installed objects/effective grants, lifecycle compatibility, Unicode ranges and actual observations remain implementation acceptance duties. They do not create another audit/prerequisite campaign or an unprovided policy decision. Root assigns later migration/source/runtime on their lawful scope. Freeze this one addendum for D/root review; no self-acceptance or OV1b completion claim.

## Literal interface precision before first independent freeze

This paragraph prevails over §4's common return shape only for overflow_create_envelope. That SQL entry returns exactly `{status, claim_id, card_id, artifact_id, salt}`: status=ENVELOPE_READY; claim/card are the protected owning identities; artifact_id is the new dek_id UUID; salt is the actual32-byte bytea just generated/stored, never hex or a caller value. No extra unnamed private return/function is required. ensure_envelope verifies these identities/state and the four existing scoped arguments, then returns its existing `(str(artifact_id), bytes(salt))` pair. All other public output entries retain exactly §4's three-key shape. Negative envelope calls raise the same fixed refusal/rollback contract and return no salt. The optional overflow_claim keyword is keyword-only and defaults to None; its non-null representation contains exactly claim_id, with no asserted xid/tenant/card/salt authority.

For §3, the new bound-row guard must also require the real same-transaction page and page.sent staging leg when paged_at first becomes non-null: exact tenant, fold_quarantine subject id, actual page_id, literal/page payload relation and operation timestamp. The current _page's transaction supplies them; a standalone marker UPDATE cannot suppress a page. Validate this at initial marking/commit against actual fresh page/stage creation, not an old unrelated page or caller flag. Later approved stage folding/pruning need not retain the staged page forever. Add the direct-marker-only negative and actual three-write positive to the existing F3 paging controls; no new sweep, alarm or person-facing wording.
