# Independent source review — first fictional stage acceptance

2026-09-20. **T0, off-cliff, source-only review of prospective T2 preparation. No remaining material source defect found in the exact files below.** They are suitable for the independently authored, bounded database/loopback qualification being prepared. This is not a runtime pass, execution-instrument review, landing approval, production qualification or completed Q5 claim.

I authored none of this packet's schema, completion, helper, composition successor or run-writer delta. I previously authored the unchanged retained-pass helper/schema and the run-writer predecessor, and some older fixture ancestry. I am not independently reapproving those earlier subjects. Their selected identities and prior reviews are reused; this review examines the new implementation, its actual interactions and explicit limits.

## Exact reviewed sources

Paths below are relative to this packet.

| File | SHA-256 |
| --- | --- |
| candidate01/completion.py | `b45616aeeb31f8f9a6ec43acad750dcbe0c90963cb0f9437a31c9bb62ae41003` |
| candidate01/helper.py | `2d35be776d51f6cc1d11599c0f42dba7192c99b449701c8684a811220e2e4187` |
| candidate01/composition.py | `c22776eb6dee6686990a135f3bb8fe4e18cce6b87e75cab695e573bb576cade0` |
| candidate01/runs.py | `ff4ebae85979a99ff5698f64645385f0fb3e313918015ffd19030f9bca5ef48d` |
| candidate01/schema.sql | `95261408a27a1a53e74fdd4d53a35911298a9c94ff6b6f4a3168ec59af7f1558` |
| BINDINGS.json | `477c49beac2b5496b15e22de623a83d9ca00033ca2298e87d7c67d699d83e89e` |
| INTERFACE.md | `7da6b486f0815cd266c38fb61bdf24fabe1838989e636549547880c0080c438a` |
| README.md | `a39e3228c96ad25a13ed7dba736eadd6fd80f10ad42812a26ecb92b10987862f` |

I read the complete new SQL, completion and helper, the complete actual composition/run-writer deltas and their affected call paths, interface and README. Relevant selected attempt/registry, source inspector, retained-pass, fold-source and evidence-view mechanisms were checked against the already reviewed predecessors. Static stdlib reads/hashes verified all **41 bound reference occurrences, 38 unique paths**, with no mismatch. All four Python sources parsed statically. Both published patches exactly reproduce their full-file predecessor differences. No target was imported or executed; no SQL, provider, Docker, Git, private source or parked package was accessed.

## Findings corrected before this freeze

1. **Nullable raw event card.** The draft's `e.card_id <> x.card_id` could yield NULL rather than refusal for a card-free staging row. The final check uses `IS DISTINCT FROM` for card, literal and relevant identities. Actual staging permits a NULL card, so this was a concrete boundary, not stylistic advice.

2. **Mutation and reuse of an associated raw source.** The draft froze only the acceptance tag and checked INSERT assembly. The final member guard freezes the associated event's tenant, staging/card identity, literal, payload, sequence and creation time while permitting its ordinary folded update. The actual deferred AFTER INSERT/UPDATE check also rejects an untagged insertion or identity move into a retained result's original-tenant staging identity. This happens after unique-key arbitration, using the existing READ COMMITTED staging admission contract. A later tagged reinsertion cannot pass the original birth-owner check. Lawful later raw deletion remains possible.

   Reservation is deliberately tenant-qualified. The actual fold selects and updates by tenant/staging; fold outcomes and their resolver join tenant/staging throughout; result history is tenant/attempt plus exact IDs. Foreign-tenant untagged reuse after deletion is not original-tenant evidence. Global raw UUID/association uniqueness can refuse a conflict, but does not justify a new global tombstone authority.

3. **Early constraint flush followed by birth-transaction deletion.** Root and maker identified that a deferred reciprocal check alone can be flushed with `SET CONSTRAINTS ALL IMMEDIATE`, followed by raw DELETE before COMMIT. The final schema has one server-assigned top-level `assembling_xid` on the immutable association. The BEFORE INSERT trigger overwrites supplied values; the fixed insertion entry and existing owner-only immutable-history trigger prevent ordinary spoofing or alteration. A tagged DELETE refuses when its exact association is absent or belongs to the current top-level transaction. This covers the same assembly owner across savepoints without duplicating transaction IDs on each member. A later transaction can perform its otherwise lawful raw cleanup. Real early-flush, savepoint and later-cleanup controls remain required tests.

The final SQL also preserves the root-identified corrections for explicit JSON enum types, branch-specific trigger record fields, registered requested model/version and reverse member IDs. These are source dispositions; no draft counterexample or cure has been executed in this review.

## What the implementation establishes structurally

**Completion ownership and time.** The actual composition serializes the parsed output before sampling `done_at`, applies the original hard deadline to that instant, and creates the exact immutable-byte completion before database settlement. Latency derives from that same instant. Settlement latency cannot move a timely completion's timestamp. Unknown settlement keeps the same completion and generated attempt/dispatch/request/settlement IDs in the uncertain receipt. A later mutation of the exposed Pydantic output is not the source of acceptance bytes. Failure/refusal snapshots cannot become usable results; process-control handling and the original bounded settlement path remain distinct.

**Actual recording, not another health outcome.** The helper requires the exact type, valid U1 parse or `low_confidence` decline, matching immutable settlement facts and dispatch identities, real captured metadata and manifest, and consistent fictional model-echo evidence. It invokes the actual `record_step` parser/minimizer/INSERT pair with fixed run and staging UUIDs. The optional versioned path preserves legacy NULL association behavior; no historical row is attached afterward. There is no new provider call, health sample, COMMIT or retry loop. A returned insertion is pending its caller's outer COMMIT.

**Ordered current checks.** The caller's real typed READ COMMITTED owner enters source admission before sorted current registry heads, card/pass and attempt locks. The shared-writer path cannot silently upgrade. Current epoch/generation/routing/manifest and qualification time are rechecked through existing fixed functions, including fresh clock checks after waits. The actual source inspector runs again under admission. Deferred SQL member validation repeats the bounded report/origin/ancestry/receipt/DEK/version checks. Ordinary report/receipt edits and vocabulary growth are not blanket withdrawals; missing/shredded/unknown DEK lifecycle evidence is not positive permission. Source freshness at eventual pass/tail consumption remains separately owed.

**Reciprocal evidence and privileges.** New run, exact event and result association must agree on tenant/card/pass/U1, actual attempt/settlement/dispatch, literal, source/input references, registered requested model/version, metering, actor and closed event payload. Both reverse member IDs are checked. Deferred FKs and member checks prevent orphan tagged members and attachment of a legacy bare run. The result relation is forced-RLS, immutable and non-truncatable; ordinary table/function grants are revoked. The fixed definer relies on the existing synthetic scope, actual runner identity and currentness checks. Disposable tests must seat actual minimum reader/executor rights and prove ordinary-role behavior; these files do not install a production role.

**Historical versus current.** Exact historical reads survive qualification withdrawal, pass supersession and lawful raw cleanup without claiming publication or current usability. A same-snapshot retry additionally compares original IDs, minimized output/prompt hash, captured basis, manifest and metering. A different snapshot under the same identity refuses. Current-use checking instead re-enters current registry/source checks and returns only exact association metadata for U1 of an open same pass, valid while those owner locks are held. It does not recover omitted protected prose or confer transferable permission.

**Identity, metering and view preservation.** Version1 persists closed observation facts and explicit raw-identity omission, not wire identity strings or hashes; version0 retains its historical meaning. Echo equality is expressly fictional rather than identity attestation. Each missing token count is estimated independently without replacing a reported counterpart, including reported zero; bigint columns preserve the accepted int64 range. I mechanically compared the recreated `console.card_evidence` definition, owner, security options and comment to selected 0131: exact equality. The known 0028 reader and 0116 app grants are restored. DROP has no CASCADE; unexpected dependencies stop this prospective schema rather than silently disappearing.

## Limits and next evidence

The SQL proves structural/currentness relationships, **not the authenticity of model output, protected prompt issuance, clock readings or ephemeral wire observations** supplied by an authorized writer. A caller-constructed completion is not a positive producer. There is no hostile-Python or universally hostile-SQL wire-authentication claim, no raw-content commitment ledger, and no production verifier. Existing prompt-hash privacy limits are unchanged.

The eight-family test plan is an appropriate basis for independent finite qualification: actual owned completion before delayed settlement; successful and declined atomic recording; both withdrawal orders and expiry/ABA; real INSERT/deferred-COMMIT failures and lost ACK; ordinary-role/direct-member negatives and birth-survival cases; exact history/current-use separation; no raw identity leakage; and integer/provenance controls. Source inspection does not establish PL/pgSQL runtime correctness, wait schedules, permissions, physical cleanup or test success. The final test selection and execution instrument need their own reviews.

This slice still leaves failure/refusal/qualification-unavailable priced-run projection, crash-safe missing-estimate treatment, later usage adjustments, accepted-dependency DAG/structural U5 handling, actual pipeline/worker/queue/final-effect integration, late safety consumption, verified served identity and production flow authority unfinished. A previous composition pass is predecessor evidence only. No activation, sealed enactment, migration numbering, parked-package advancement or comprehensive buildout completion follows from this review.

**Disposition: no remaining material source finding at these hashes; proceed to independently reviewed bounded qualification.**
