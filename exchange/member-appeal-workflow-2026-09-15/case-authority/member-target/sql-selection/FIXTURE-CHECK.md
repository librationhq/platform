# Independent fixture/schema source check

T0/off-cliff; source-only. No concrete fixture insert mismatch found. This check covers the complete `new_report` and `new_notice` helpers, their relevant subcase arguments, and the complete fictional role fixture. The resolver's maker performed this schema check, not an independent review of that resolver.

`new_report` supplies a real card, receipt, and matching overflow. Report fields match the overflow's channel, tier, reporter, content, NULL occurrence time and JSONB provenance. Actual triggers derive origin and transfer transaction identity; deleting overflow after report insertion in that same transaction satisfies immediate and deferred transfer checks. Both observation flags are false, so zero ground revisions is the required shape. The no-receipt variant leaves both source references NULL. The tested alternative channels/tiers are schema-valid; future acceptance is not schema-refused and therefore reaches the resolver's temporal predicate.

`new_notice` supplies the tenant/card/audience foreign-key edge. Its tested rejected/draft/pending-approval states do not require approval or expiry. All three template-selection columns may remain NULL; post-approval content sealing is an UPDATE guard. SMS `endpoint_suppressed` is a permitted direct INSERT; the endpoint is nullable, bookkeeping defaults exist, and page-token generation is automatic. No approved delivery, guidance artifact, dispatch or read is fabricated by these fixture rows.

The role is NOSUPERUSER/NOBYPASSRLS/NOINHERIT with selected-column reads and explicit UPDATE-column grants for row locking. These are local instrument grants, not a production authorization design; they do not warrant a blanket no-mutation claim.

Bindings: test SHA256 `24cd512e32c2908877b5ca85018afbe6124b1d45357cc5f966df33ae5336c805`; fixture `a7ae66997098e2f7cbfdff6b61d6573e4160f22245b4998c5dfb5abcb411a986`; ordered 127-SQL manifest `5d51438c31ba5e3e5fca0f7b2f11f8f53ef2f164dcbf84e9cabea41e23588255`. Current hashes of selected guard files match that manifest: historical 0003, 0004, 0006, 0070–0075, 0077, 0086, 0089, 0100, 0103, 0106; selected report-origin 0131 and receipt-engagement SQL.

No imports, SQL, services or tests executed. This establishes source compatibility of fictional relationship seeds with these guards, not actual producer behavior, complete suite correctness, delivery/proof validity, current full-migration qualification, or landing acceptance.
