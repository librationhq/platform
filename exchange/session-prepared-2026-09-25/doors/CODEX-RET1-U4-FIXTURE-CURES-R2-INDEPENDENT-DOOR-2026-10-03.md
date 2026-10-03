# RET1/U4 fixture R2 independent source door

## Verdict and role

**NOT READY as a complete fixture package. One P1 fixture-source correction remains: the two ordinary-registration receipt controls reverse the actual SQL argument order.** CF-F2, CF-F3 and CF-F4 have supported source remedies. CF-F1 removes the earlier false attribution but leaves the real overdue-duty product capability unbound. The correction-first application boundary also remains unbound. All behavior is UNRUN.

D is different from fixture maker B and invocation maker F. This is T3 fixture source review, off the runtime cliff, under the complete 5795-byte root charge `CODEX-RET1-U4-INVOCATION-R2-AND-FIXTURE-CURES-DOOR-2026-10-03.md`, SHA256 `6bb5a3f6082d6cbfb3fdb19ce6beb5a6bbb23216a668e849d055aa54ff993ced`. Requested GPT-6.1 Sol High; served-model telemetry unavailable. This report does not accept D's own product SQL. SQL is inspected only as the literal consumer interface for B's controls.

PR298's ordinary engineering preparation supports this bounded review. It does not establish complete engineering delivery, installation, native behavior, or permission to dispatch all frozen cases while the named source and product gaps remain. No new policy choice is needed for the finite argument correction.

## Exact reviewed cut and preservation

Paths below are relative to `source/ret1-u4-fixture-2026-10-03/` in this continuation record.

| Subject | Bytes | SHA256 |
| --- | ---: | --- |
| fixture_adapter.py | 81691 | 5c56e075d2c97b2375ddd63e806b23f9c831239ca71a2628bc5fa5dfa6b59393 |
| query_observer.py | 26813 | f7943427481288f2124ab12e81dc57236fe07fdb822a381267e9bf0afdce43b1 |
| PROPOSED-R4-BINDING-R2.patch | 16239 | 590c14d532bfacbdc0239ba8ba714d0ef13b91fbdd5a5d093f8013b5dac9fd6b |
| FIXTURE-CURES-R2.md | 16253 | 4a16d11e18937ac5a331793362940293e5c6d15029fe865b844e49b75e7ab4ed |
| FIXTURE-MANIFEST-R2.json | 3896 | ca8361b4b4a7351720b6dbc08eb2b09c2cd3afe1a0bde493447c2164a99efb34 |
| BINDINGS.md | 28938 | 1c7dbd29f4173de71affd3382133cd1a1de572fc945c0e984539682efc587e7a |
| HANDOFF.md | 3757 | 8021d86f2f1caeb9f069086eda103b8cd259db0629dfa90610174bfbf3272d48 |

I read the full actual executable delta against record commit `37b9dfe1f24ea3300e929e7dde6b9fa4a1ba001e`, full replacement patch, resulting complete changed functions, full maker cure report/manifest, and the relevant unchanged r4 assertion context. Earlier completed first-source review is retained. Truncated combined displays were recovered in bounded reads; they are not treated as whole-read receipts.

All 16 manifest subjects reproduce their declared sizes and SHA256 values. The six preserved subjects equal the historical commit's bytes: allocator, original seed, driver observer, ACK proxy, first proposal and first manifest. F's four observed R3 backend/runner/db_util/manifest identities match their pins; this is identity verification, not a repeated installer verdict.

The original five r4 witness identities remain exact and the replacement patch is unapplied. Strict in-memory reconstruction of all nine hunks gives:

| Proposed reconstructed subject | Bytes | SHA256 |
| --- | ---: | --- |
| lifecycle_fixture_contract.py | 30164 | 7680cb81f25d0c267c6820ef0718c22e2761d5cb8629eae799cc3345e7f1a83b |
| test_retention_authority.py | 13134 | be4fc12e3cc4b4372d13f4f7d2dc6cb0c1588d42dbb2ad4df39baa3f382f63d6 |
| test_retention_lifecycle.py | 22289 | 4d9dd3636b754c096f686485753f4d4b4972a1a4263c82b4c5a2db39892fdfa3 |

AST-only inventory retains all 20 original test method names and adds only `test_public_u3_projection_has_no_native_object_or_echo`. Its permission/cancellation subcases are the two added declared cases: proposed 21 methods/73 cases versus original 20/71. No runtime collection or case execution is claimed. The contract's helper methods do not become duplicate TestCases.

Append histories are preserved: BINDINGS first 25598 bytes remain SHA256 `1dcd176de081349bbb268440f1595dba1daf108ad4ab9aa570f09a3924c013b9`; HANDOFF first 2896 remain `f3249b73e41fe23fcfe71548c13a9e8d5f57388075b52e2aa633b61712aace4a`.

## 1. FR2-F1 — P1: receipt controls exercise the wrong positional boundary

**Claim.** Adapter lines 704–705 and 711–712 call `spine.register_report_source(tenant, report, receipt, legacy_stage)`. Actual selected SQL R2 `migration/UNALLOCATED.sql` lines 1015–1018 declares `(p_tenant uuid, p_report uuid, p_stage uuid, p_receipt uuid)` and forwards that order to `retention_private.register_source`. The selected SQL is 206470 bytes, SHA256 `9ac2ae9518f10b79ccac435f24e7f2eb93a78132f2867a5d1ac1ef7054245432`.

The genuine U receipt and newly captured local T receipt are currently supplied as `p_stage`; the genuine legacy staging UUID is supplied as `p_receipt`. All four parameters have the same SQL type, so this does not produce an early type error. Instead it reaches registration with an unrelated staging identity. The expected neutral `RET_STATE_INVALID`/23514 is therefore compatible with failure at a different identity boundary. Full rollback equality and fresh native-birth positives are useful but cannot correct this call-site discrimination error.

**Falsifiable consequence.** A registration implementation that mishandles the selected receipt/backfill condition but still rejects the wrong staging identity can pass both adverse attempts. The claim that these attempts demonstrate foreign/new receipt refusal is unsupported by the frozen calls.

**Minimal different-maker cure.** In both calls, pass the exact `subject.legacy_stage_id` as argument 3 and the selected foreign or newly captured local receipt as argument 4. Preserve the real legacy report/stage, actual receipt capture, same owning transaction, expected native refusal and complete before/after T/U state comparisons. Retain the lawful fresh T birth/receipt xid/backend/login positive. Refresh source/manifest and append the corrected attribution; do not rewrite the original freeze or alter a witness predicate. A missing setup/native error remains setup failure, not intended red.

## 2. Supported finite source remedies

### CF-F2: actual public projection surface

Adapter `public_u3_projection` 588–629 and `_public_error_surface` 663–668 now return actual exception instance fields, args and reflected public attributes. The new witness independently inspects that same object: exact `OverflowDatabaseError`, fixed `OV_DATABASE_FAILURE`, SQLSTATE 42501/57014, neutral args, exactly `code/sqlstate/world_failure`, no extra public/instance fields, no native diag/pgresult/cursor, and no cause/context or marker echo. It no longer accepts a fixture constant as proof of an empty surface.

The faults are genuine permission denial and server cancellation reached from the actual public U3 consumer cursor. They do not substitute a fabricated consumer result. Native protected SQL, owner-only FK diagnostics, typed clock refusal and public Python projection remain distinct contracts. Root's authenticated pinned driver source (`psycopg/errors.py`, 46355 bytes, SHA256 `1ffb960395cc66eb6e5f4702fbaf8f58f48db8c6a84b810c6577a8de1489f2bb`) establishes `QueryCanceled(OperationalError)` at 1550 and `OperationalError(DatabaseError)` at 351. Thus prospective cancellation `world_failure=True` is supported; actual cancellation/projection remains UNRUN.

### CF-F3: complete retained effects and real traces

Adapter `_lost_ack` 873–944 records coherent full-tenant state before erase, after the upstream owner is actually gone, and after fresh retained-attempt recovery. Query `retained_tenant` 233–242 covers the closed private/native families independently of performer IDs. `ack_effects` 245–300 rejects member removal/duplication, extra operations/origins, changes to immutable families, foreign mutations, and unexpected fields. Its committed branch binds the single real ERASE act, attempt, resolution and staging row mutually to the actual result, and restricts native body/key/head/bridge mutations. Its non-forwarded branch requires exact full-state equality. Counts are derived after these checks.

Operation hooks require actual prepare/erase followed by one retained-attempt read. Recovery state must equal post-owner state; source/version/receipt/clock/lineage history remains exact. The proposed lifecycle assertions additionally check these complete captures, not only the old original-ID counts. This supports the source remedy. A runtime native ACK/rollback/commit/recovery observation has not occurred. The owner-exit wait, fresh authorized read and exact ACK-proxy variant remain setup obligations.

### CF-F4: selected adverse custody and independent positives

Adapter negative construction 392–420 retains exact subject, selected column and before/after head, and requires exact restoration custody. Query `controlled_adverse` 58–74 accepts only the named controlled constructions. The proposed contract independently checks those facts before any NULL-deadline exemption. Positive observations still enforce ordinary receipt/duration/toll/projection arithmetic; an unexpected defect cannot label itself intentional. Native no-scope birth is separately identified, rather than inferred from a disagreement.

### Other four native/typed controls

- **Foreign policy:** actual installed U policy versus genuine T source; active compound FK rejects the owner-custodied UPDATE in a rollback transaction. Full T/U equality and genuine local-policy prose positive remain. A real 23503 diagnostic may contain identifiers and is explicitly outside public noecho; no public disclosure authority follows.
- **Missing version:** real operator act against absent legacy source/version must refuse; genuine current version DELETE must hit immutable protection. Whole retained equality and version-1 positive remain.
- **Clock mismatch:** owned 1-microsecond projection mutation reaches real `prepare_due_report_act`, with typed UNOBSERVABLE/null IDs; exact corrupted state, restoration and WAITING positive are independently checked. No nonexistent clock-error emitter is fabricated.
- **Foreign tenant:** real authenticated T runtime requests U work, with native tenant refusal and full T/U equality. The positive T work is nonempty and confined to actual T source IDs. No installer session is substituted for runtime authentication.

The auxiliary tenants are genuine fictional producer subjects inside the exclusively owned fixture backend; immutable histories remain for backend disposal. These source mechanisms are supported, subject to actual installation/driver/clock execution. The foreign-receipt control remains excluded from that supported list until FR2-F1 is corrected.

## 3. Capability and authority boundaries retained

CF-F1's false generic-resolution duty claim is withdrawn by source, not repaired by a fixture-created duty. Adapter 280–310 refuses late start before mutation; `act_details` 769–772 and delayed-COMMIT branch 835–836 name the product binding debt. Four late causes (hold/discovery/restore/exit), delayed-COMMIT follow-up, and correction-first remain UNBOUND. Their original assertions stay active. No setup refusal, skip, missing API or callback error counts as a product red or successful duty observation.

The future stale-WITHHELD recommendation in FIXTURE-CURES-R2 line 78 and BINDINGS line 357 is **not the current acceptance contract**. The accepted freshness/duty door (20473 bytes, SHA256 `ff330e5d127492b1074be4663d407e8c909b94081d6f1a7f51637d9271f4469d`) and controlling root charge preserve stale **CONFLICT/application-ineligible** behavior, including prevention of downstream claims/gating/routing and later prompts becoming current actionable state. Withholding prose alone does not satisfy it. The existing frozen historical statement is preserved and explicitly qualified here; no response tuple is fabricated as CONFLICT. A real original-input/lineage/final application fence and genuine fresh-v2/v3 paths remain product-owned requirements.

This report does not alter C27, ACK proxy, native setup, independent witness expectations, schedules or numerical bounds. No original immutable input or accepted history was edited. The first-source door remains preserved as evidence. Exact current error/transaction/custody source readiness is separate from actual ABI/import/installation and full-suite readiness.

## 4. Separate invocation result and stop

The narrow F invocation R2 check was completed first and appended to the existing installation-invocation door. Whole report: 11060 bytes, SHA256 `73c3cb89d086fea19ff1ac6a0972eb43d9aa513151380a4412eef16b4dcf4283`; original 7793-byte prefix remains SHA256 `2cd9fbd8ca5817c52e8987705f150096413208a620ae647490b9069776aa98c5`. Its single environment-block source successor is READY for separately bound root dispatch; no installation ran in this review.

Only inert reads, hashing, AST parsing and in-memory patch reconstruction were performed. No subject import/compile execution, test collection/run, SQL, database, Docker, network, provider, paid activity, source edit, Git mutation, raw archive, client-state or held input access occurred. No guard refusal occurred. Specific Q39–Q42/private/vault/transcript/raw37 holds survive. This new ordinary report is the sole fixture-review write.

STOP — one finite receipt-call correction remains before complete fixture-source qualification; genuine product duties/freshness and all runtime evidence remain owed.

## R3 — narrow FR2-F1 source resolution

The separate B tuple successor is independently checked under the first-install driver investigation charge (4531 bytes/SHA256 `1a8ee6babe22d7eed76e4ebb0104f875427b6ff7ee97c8f9d1c97c5f2eeaf325`). Actual fixture_adapter.py remains81691 bytes; new SHA256 `074ecee81b02901f2de49983eeeb0cbad60f533c01fc2d745ba961cb9d44bf94`. Lines705/712 now put the genuine legacy staging UUID in argument3 and the genuine foreign/new-local receipt UUID in argument4, matching actual SQL1015–1018 `(p_tenant,p_report,p_stage,p_receipt)`.

Inverse replacement of exactly those two once-only tuples reproduces the entire R2 adapter bytes/SHA256 `5c56e075d2c97b2375ddd63e806b23f9c831239ca71a2628bc5fa5dfa6b59393`; no other executable change is present. Full FIXTURE-RECEIPT-CURE-R3.md4379/SHA256 `4c4935562b473d0d6d65cc908f4f50d8b2f945860f336b7e104b8ad5e321caae` and FIXTURE-MANIFEST-R3.json4327/SHA256 `334c745fd46a5888206f0dc54b103a4b2741cca492929cf87d6cb8a37011b8fc` were read. All16 preserved manifest subjects reproduce their actual pins, including the original R2 manifest. Original witnesses/proposals, case counts, native receipt capture/transactions, full rollback comparisons and lawful birth positive remain unchanged.

**FR2-F1 is resolved at literal call/source scope.** This is not observed receipt isolation or native registration proof: both controls still need actual native attribution through the combined registration guard. CF-F2/F3/F4 source conclusions stand. The four late causes, delayed-COMMIT product duty, correction-first/application-ineligible CONFLICT and full fixture runtime remain unbound/UNRUN. Prose-only WITHHELD is still insufficient for stale actionable claims. This append does not accept any SQL product or dispatch the fixture.

The full original13486-byte door is preserved unchanged. No imports/runtime/SQL/DB/Docker/source edits or guard refusal occurred. STOP after this finite resolution; separate diagnosis of the captured driver-load failure follows in its named investigation.
