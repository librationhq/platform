# OV1b independent physical interface door

## Verdict and authority

**READY FOR COMPLETE INDEPENDENT WITNESS SOURCE**, against the composed physical addendum including §§7–8. No remaining concrete physical-interface plan blocker was established. This is a static specification verdict. No proposed schema, SQL function, wrapper, grant, decoder or recovery path was implemented, imported or executed by this review. It grants no product or runtime authority and does not accept OV1b, PR225 C16, retention, QG, EM2 or QR1 behavior.

D is the independent checker; F authored the contract and remains the prospective product maker; B separately makes witnesses. PR294 and the retained plan doors support this finite physical binding review. They do not turn a declared function name into an installed capability. Q37's DL1 release supplies no OV1b execution authority. Cost remains paused and Q39's held reader consumption remains stopped. This is T0/off-cliff report work; the review brief describes a T2 protective contract while the subject retains its underlying T3 word-loss protection. This report changes neither underlying classification nor acceptance ceremony. Requested worker: GPT-6.1 Sol High; no served-model telemetry is claimed.

## Exact subjects

All identities below were authenticated from actual bytes:

| Subject relative to P | Bytes | SHA256 |
|---|---:|---|
| briefs/CODEX-OV1B-PHYSICAL-TRANSPORT-DOOR-2026-10-03.md | 4031 | 1dcf6ba542f089dd61194611a9047c4d8acd747fe8876dad8e5d1a4a0279e526 |
| briefs/CODEX-OV1B-PHYSICAL-TRANSPORT-ADDENDUM-2026-10-03.md | 5104 | a8cbc52ec70f883c38844c4aead9c12dfc8da8990c0a7cfd5fe9d39e188dc382 |
| investigations/CODEX-OV1B-PHYSICAL-TRANSPORT-ADDENDUM-2026-10-03.md, composed | 37246 | 7232cd985d6a6622aac7565b3710fcf4df0efc04e5b3c7105da8c56888f44857 |
| Same subject, preserved original prefix | 30513 | 81bafa4c7e7505d2da4fade84f30c6857bf441bfd5e8b026e9ac0690513b2c63 |
| Same subject, new append only | 6733 | 0a1e52017b5e2538d6f367a211bc37041c6ac3c5c64f8cb93e81f674a6755c1e |

The complete original subject and complete append were read. The original prefix is unchanged. The prior six-cure recheck remains 9473 bytes / e3b7564c844a164486e878c41939f7884e16b6ac54515d62fc2116e629977ad0, against the 27986-byte six-cure addendum / badcd415eb91bf47abf7373f469b6ec5673355464768f1a2d4bdf6a3c2322312. Those completed semantic findings were retained rather than recommissioned.

## Physical call and observation coverage

The eleven SQL entries at subject lines39–49 have exact positional PostgreSQL signatures, named result columns and one-row cardinality. Their Python entry points at lines91–111 use the actual admitted producer modules. The crosswalk is complete:

| SQL entry in spine | Exact SQL arguments, in order | Python producer and result |
|---|---|---|
| claim_overflow | uuid, text | intake.damper.claim_overflow(conn, *, tenant_id, source_channel); A |
| claim_unchanneled_overflow | uuid | intake.damper.claim_unchanneled_overflow(conn, *, tenant_id); A |
| reclaim_overflow_for_dead_letter | uuid, uuid, jsonb, text, timestamptz, timestamptz | intake.damper.reclaim_overflow_for_dead_letter(conn, *, tenant_id, overflow_id, expected_payload, expected_priority, expected_enqueued_at, expected_not_before); A |
| overflow_create_card | uuid, text | intake.intake.overflow_create_card(conn, *, overflow_claim, overlay_state); P |
| overflow_create_envelope | uuid | store.envelope.overflow_create_envelope(conn, *, overflow_claim); E |
| overflow_record_report | uuid, text, jsonb, timestamptz, text | intake.intake.overflow_record_report(conn, *, overflow_claim, normalized_reporter_ref, normalized_provenance, occurred_at, intake_priority); P |
| overflow_record_received | uuid, jsonb | intake.intake.overflow_record_received(conn, *, overflow_claim, receipt_payload); P |
| finish_overflow_report | uuid | intake.damper.finish_overflow_report(conn, *, overflow_claim); P |
| finish_overflow_dead_letter | uuid, text | intake.damper.finish_overflow_dead_letter(conn, *, overflow_claim, reason_code); P |
| overflow_outcome | uuid, uuid | intake.damper.overflow_outcome(open_connection, *, tenant_id, overflow_id, closed_attempt=None); R |
| shred_bound_slice | uuid, uuid | store.envelope.shred_bound_slice(conn, *, tenant_id, dek_id); S |

A has exactly19 typed columns and the closed three-key result with eight-field claim or ten-field outcome. P has three columns/keys; E has five including the sole32-byte raw salt; R has eleven columns and two keys; S has the single SHREDDED status and preserves the existing public None return. Version2, report versus dead-letter ID cardinality, negative-state NULL patterns and entry-specific transitions are literal. There is no EMPTY recovery result, default expected_not_before, report-ID finish argument, extra salt-return entry or permissive tuple/UUID/timestamp/hex bridge.

The shared adapter is explicitly one private envelope._overflow_sql_result, with cursor-local tuple rows, exact metadata names/order/OIDs, one fetch followed by an empty second fetch, and native UUID/aware datetime/bytes/finite numeric validation. Outbound queued JSON uses the specified exact Decimal serializer. Ordinary intake's existing codec remains on its ordinary branch. The proposed poison validator receives malformed JSON roots rather than a dict-only transport silently dropping them.

Storage fields at lines13–31 permit independent tenant/overflow/claim/version/state/origin and artifact-ID checks. Pending states cannot be committed. The source row's completion marker and the wordless transfer row have different lifecycle duties. The direct queries at lines136–167 inspect real identifiers, table counts and origin/version pairs. They do not reproduce the production mapping as an oracle. Counts are expressly taken before lawful fold/prune; a later missing staging row is not recertified as complete evidence.

## Two literal gaps discovered and cured

### PT-F1 — Unenumerated poison code vocabulary: closed by §7

The original line51 referenced a fixed vocabulary without enumerating it. A witness otherwise had to invent reason_code values or accept arbitrary symbols. Lines190–204 now define exactly13 internal codes: payload-object, missing-required-field, two unhashable membership operands, two invalid channel/tier values, content, provenance object/source/chain, occurred ISO/type, and unchanneled.

The extraction and first-failure order are fixed at lines186–188. The mapping agrees with admitted damper._validate441–475 and keyed forwarding933–962: channel and tier membership precede content/provenance/occurred validation; source precedes chain. The separate NULL-channel sweep1082–1101 selects actual source_channel IS NULL and writes exactly the retained human reason. Lines206–210 preserve fixed class suffixes without values, key names or driver exception strings. SQL must independently verify the matching defect, arm and current locked claim. A known code on valid input, a later-error substitution, NULL/unknown code or wrong arm refuses; passing a vocabulary member cannot authorize destruction of valid words.

Independent witness obligations remain literal: real protected claims with matching malformed input and the real unchanneled claim must produce the fixed quarantine/finish outcome; wrong-code/valid-input controls must retain input and show the fixed refusal. Errors in privilege, schema, connection, priority/EM2 or unrelated programming must not be relabeled poison. The accepted SQL Unicode predicate and ISO interpretation still require actual implementation and comparison to existing behavior; this enum does not itself prove equivalence.

### PT-F2 — SQL NULL versus JSON null collapsed by the proposed decoder: closed by §8

Original lines59/79 allowed top-level JSON null as public Python None but prohibited SQL NULL for CLAIMED. With the ordinary JSON loader both produce None; status and other cells cannot distinguish otherwise identical rows. A decoder could accept forbidden SQL NULL or reject valid JSON-null poison. This was a real transport contract gap.

Lines216–220 now choose exactly one cursor-local private _OV_JSON_NULL singleton, produced only for a top-level parsed JSON null. Nested null stays None. Raw fetched payload None on CLAIMED refuses before constructing a claim; the singleton is normalized to public None only after that check. Negative states require actual SQL NULL and reject the singleton. The sentinel never becomes a public variant, stored value or log field. Jsonb(None, dumps=...) sends JSON null on expected_payload reacquisition, with SQL NULL separately refused. This retains the19-column/eight-field public shape and real JSON-null poison path.

Primary installed source, inspected inertly, supports the distinction:

- /Users/deepankerseth/Library/Python/3.14/lib/python/site-packages/psycopg/_py_transformer.py: 11903 bytes, SHA256 1c4c15a30262578fd6ebfbee782d08089103a79d73359d1e1e27d7c719772b78. load_rows300–315 and load_row319–333 initialize cells to None and call loaders only for non-None PGresult values; load_sequence335–345 likewise bypasses loaders for None.
- /Users/deepankerseth/Library/Python/3.14/lib/python/site-packages/psycopg/types/json.py: 9711 bytes, SHA256 c7d429e702d634ba472246f9e510364276e940d7b9579d4ce641dafe82a78daa. _JsonLoader247–260 delegates non-null bytes to its selected loads function; JsonbLoader267–268 inherits this; binary Jsonb loader275–283 also delegates after its version byte.

These establish the pure-Python source path, not an observed or selected runtime backend. The independent source must include direct real-driver discrimination: an actual SQL-NULL CLAIMED payload must refuse transport, while an actual JSON-null claim must reach OV_INPUT_PAYLOAD_OBJECT and the lawful poison path. Nested null and negative-state sentinel rejection must retain the stated meanings. A fake tuple-only decoder test cannot establish the driver boundary by itself. No such witness was run here.

## Transaction, producer and lifecycle consistency

The connection-bearing thin writers require INTRANS and own no begin/commit/rollback/close. The actual outer attempt owns advisory→queue→transfer→artifact custody. Decoder failure after a write must roll back that attempt. Poison requires leaving the entire failed outer transaction before exact-input reacquisition; a nested savepoint exit cannot authorize a fresh claim or covert commit. Statement success is not durable completion, and uncertain commit is not an empty selection or permission to replay.

Recovery has one zero-argument new-connection factory, invokes it once, rejects incompatible/reused attempts, establishes a new read-only REPEATABLE READ transaction before any query, binds tenant inside that snapshot, validates one R row, then commits/rolls back and closes. The literal worker._connect binding matches its actual autocommit/tenant initialization source, but its name proves no effective runtime role. Privileges and actual freshness/cleanup remain witness/runtime duties.

intake_report and ensure_envelope retain their existing keyword-only calls and ordinary return shapes when overflow_claim is absent. The queued branch uses the same connection and protected producers; the occurred_at parameterized PostgreSQL cast preserves incumbent database interpretation rather than inventing UTC or rewriting ordinary timestamps. The real shred_envelope entry finds a protected origin anywhere on its resolved slice and delegates the bound branch; it preserves the existing unbound fixed scrub branch. This does not claim that unread downstream retention callers, clocks, seals or folded evidence have been qualified.

Relevant fixed-main producer identities: damper.py78102/27ccc8febd7da386d3a5915c40009f9c81243988927bc394c6cd2f7de51f9a7a; intake.py9666/a824b638ede717a63996de2ae8636d4e2e7bf4467bdc7edb4ad92898928b2844; envelope.py10417/ff55ac9dd6558a7230a49b770bcba06852ba469488015bc803adb26aae2e3382; worker.py13178/d9e504c85decadd2af58825673c0deea66c1a9a0bb5f03bd3fda9571cab9be4c. Reads remained the exact admitted functions/spans on f05c1bc6be77437b03643cf3e9b7aac83a8eb36b.

The newly admitted DDL resolves the staging identifier precisely: 0002_sealed_store.sql145–169, blob12625/784601f174778ec302a3201839f4693f4edd100686395b3fcf0684fff2b23476, declares staging_id UUID primary key; 0096_the_staged_seals_learn_their_order.sql95–110, blob6958/071184ae403391a3618c7ecb7b1970b83fa2e213c4d8b38b240fcc1c47fca157, adds staging_seq for ordering. Using staging_id for the received pointer is correct. Neither DDL read proves applied schema, future origin guards or folding acceptance.

## Remaining acceptance boundary and stop

B may complete and freeze the independent witness source against these literal interfaces for separate source review. Existing-path behavioral reds must remain distinct from later new-interface green and direct-SQL controls: an absent future function/column on old code is a setup gap, never an intended red. F still must supply actual protected SQL/storage/grants/wrappers, exact canonical mapping/digest/Unicode/ISO implementations and ordinary-call preservation. Real forged/reused authority, effective non-owner rights, poison/commit/crash/concurrency, whole-slice erasure, paging/EM2/QR1 and retention/fold/prune behavior remain unexecuted acceptance obligations.

Only this new report was written. No product or witness edits, repository imports, tests, DB/container/process fixture, Git mutation, held-source/private/transcript access, network or provider action occurred. No guard refusal occurred. STOP for root's separate exact-byte review; no automatic implementation or runtime step is armed by this verdict.

## A1. Withdrawal, reachable-route correction and finite recheck

The original 13807-byte door above remains unchanged, SHA256 e3fbc5cbaca17f699adfa5fd51cc98d1151dd57d6fe93cb97fa8617dd1262de1. Its READY verdict was withdrawn when root identified the following concrete reachability conflict. The statements in PT-F2 requiring a real JSON-null queue claim to reach OV_INPUT_PAYLOAD_OBJECT, including the independent real-driver poison-path obligation, were inaccurate for the admitted generated source_channel. This append corrects those statements; it preserves the separately established SQL-NULL/JSON-null transport distinction.

D independently read fixed main f05c1bc6be77437b03643cf3e9b7aac83a8eb36b:db/migrations/0100_the_overflow_column_learns_the_founders_sms.sql131–137, complete blob8508 bytes/SHA25680db6a5a2d94f3ce2f3da871e5b5ef6bfa39d608352368cae5c1a58d4d81e5e4. The generated CASE returns a channel only when payload->>'source_channel' matches one of the seven allowed strings. Top-level JSON null therefore produces SQL NULL source_channel and takes the actual unchanneled acquisition, as retained in the admitted sweep and the selected separate claim interface. This is static source reachability, not a measured queue outcome or applied-schema observation.

F's new §9 is the exact finite cure. The complete composed physical report is now38275 bytes/SHA256094b8773a955bd6c59cfe37c073c88200a8e56ca6061649aa411c82f4b231457. The preceding37246 bytes remain7232cd985d6a6622aac7565b3710fcf4df0efc04e5b3c7105da8c56888f44857; the original30513-byte prefix remains81bafa4c7e7505d2da4fade84f30c6857bf441bfd5e8b026e9ac0690513b2c63. The final1029-byte append hashes83be7c721a844d1c1726a858c3ba9cd24b03b6610305fa399a2791547708542f. D authenticated those boundaries and read the entire §9.

The corrected real JSON-null positive is claim_unchanneled_overflow → finish_overflow_dead_letter with OV_UNCHANNELED and the exact unchanged reason `queue row names no usable source_channel`. The actual driver must preserve JSON null through the private sentinel and public normalization; the real claim/finish must show the unchanneled arm and resulting quarantine/terminal binding. Separately, a SQL-NULL CLAIMED payload must refuse OV_TRANSPORT_INVALID before a public claim is constructed. Nested JSON null, negative-state NULL checks and sentinel privacy remain unchanged. These are future actual witness obligations, still UNRUN.

Pure root-object validation with OV_INPUT_PAYLOAD_OBJECT remains a separate contract. It is not a reachable valid-channel JSON-null direct-finish positive under this generated column. The closed13-code vocabulary and matching-defect/arm refusal remain intact; neither the witness nor the product may manufacture a valid-channel claim to demonstrate that otherwise unreachable positive. This correction alters no public19-column/eight-field shape, decoder distinction, fixed reason or accepted preservation control.

**Final composed verdict: READY FOR COMPLETE INDEPENDENT WITNESS SOURCE**, against the38275-byte subject including §9. No further concrete physical-interface blocker was established in this finite recheck. The prior two gaps are closed at specification level with this reachable-route qualification. Actual source implementation, direct real-driver behavior, effective grants, transaction/poison/recovery/shred behavior and full OV1b acceptance remain unperformed duties exactly as stated above. No runtime, imports, DB, source/witness edits, held access or repeated full review occurred. Only this authorized append was written; no guard refusal. STOP for root's independent verification before B's source freeze is released.
