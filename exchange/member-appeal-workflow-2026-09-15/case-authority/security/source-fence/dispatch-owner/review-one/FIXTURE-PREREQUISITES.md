# Independent dispatch fixture prerequisites

T0/off-cliff, source-only. I authored neither the dispatch implementation nor these planned tests. **No impossible positive fixture or necessary guard bypass was found in the stated design.** This audits prerequisites, not a finished fixture or runtime result. Findings were sent to the test maker.

## Concrete requirements and traps

- **Privileges:** selected `0116` gives ordinary `spine_app` the required table SELECT/INSERT/UPDATE, schema usage, function access and sequence USAGE/SELECT. `0096` adds `event_staging.staging_seq` with its real `nextval` default; table INSERT alone would be insufficient, but these selected sequence grants cover it. Restore only the explicitly revoked fence SELECT/UPDATE(tenant_id) and three mode/entry function EXECUTEs. Do not grant witness-table mutation or a privileged role. These are broad historical application privileges, not a least-privilege production conclusion.
- **Bootstrap and deferred checks:** administrative status does not bypass source-fence marker/tenant guards. Use actual tenant ownership and early source admission for card/notice seeds. A triaged card with default protect and an unserved audience satisfies retained `0126` I1/I5/I6; a terminal or protect-complete seed can fail at COMMIT before the intended test fault. The invoker checks also require readable parent/audience/notice rows and parent lock privileges, covered by `0116`.
- **Snapshot, artifact, audience:** `0006` requires a real release FK, criteria version, membership digest, threshold JSON, recipient count and same-tenant card. Use one latest ordinary snapshot per card: dispatch independently compares that snapshot identity against the artifact. Use canonical UUID strings, all 13 actual hash inputs and the selected hash implementation. Distinct signed people, trace entries and stored recipient count must agree. Membership reason UUIDs must resolve to distinct intended people; contacts require source/as-of/mirrored-at, one live member/channel row and no future as-of. Fake reason strings or duplicate people can refuse before delivery entry.
- **Lawful historical shape:** `0103:436` permits all three template fields NULL; the four notice content values must equal the artifact. This tests structural ownership without a renderer claim. Ordinary snapshots may retain all four NULL origins under `0127`; its origin-capture branch is then untested. Never seed an already-open tenant freeze row: retained `0125` refuses that non-act. An absent tenant row is read as unfrozen; retain the real global policy rows.
- **Downstream operations:** notice state/expiry-only updates avoid the case source-context fence; their tenant coherence and `0126` deferred checks remain. Delivery queued→sending is allowed by `0089`, with identity/endpoint/token immutable. Staging's selected receipt guard returns immediately for notice/delivery literals. Thus the unchanged legacy `_begin_delivery` path is not made impossible by these selected guards.

Fault tests must distinguish their exact late/deferred SQLSTATE from permission, FK, source-mode, content and hold failures; assert actual prerequisite rows before firing. Do not count sequence gaps as retained staging. Concurrent token changes must obey the one-live-token-per-kind index. Freeze changes cannot witness a mid-preparation commit while the subject holds the shared freeze locks.

## Binding and limits

Read design `8709b057f412ebe78100ac2622953c325274c783391ad85ca2e3132d5d206275`, schema selection `8907ff1c811072f937e6809fc29eadecfdeee39db974bc4f2c29374eaddf74ce`, and candidate manifest `be8be442a554dfbf3104a7f120ddc0653921f97b36429040bdb3e27dc8c03631`. Verified all 132 prefix digests against case manifest `5c8d53f0d30a1fb187f1a764a0ba583a3dcbea0a3a834e401ee727944f21111a`; this is custody, not a full schema audit. Relevant table/trigger spans were read, plus retained SQL in full:

- 0125: `2a033f2e4d0c6ac24a86a3ecc179fcbcbd99215565a111e7879fad6966c40ecf`
- 0126: `4c4717fae88d152fac2fafac5c9b09c1f5f9287fa4f17cbe8c85610ec217c044`
- 0127: `5f7dabc2f9939f5833ded581cd37ddbd420f70c5ff820dd697c21c95af3b1a88`

No imports, SQL or tests executed. No final test-file review, renderer/origin producer, provider, parser closure, whole application or production authorization qualification is conferred.
