# Independent review one — correction staging receipt

**Bounded APPROVE** of the exact two-target producer change, manifest `6c1522ef744daf1cb8b224074c6ada1438beec60353c8d24315455fdf7a233dd`. No material defect was established in this delta. This is T0/off-cliff exchange review, not a door, enactment, landing, full correction/R3 completion or authorization to use real data. I authored none of this delta and read no other review.

The receipt-parent review was completed and reported separately first: `exchange/r3-receipt-engagement-2026-09-15/reviewer-one/independent-review.md`, SHA `9704873da55e4462ee95748cdbaca7505325777dda6410aee62eab8f11c1f928`. Its source boundary and limitations are not enlarged by this producer approval.

## Exact source and compatibility

Producer source: `af9fbd18203d35927d0fe85e877ac72f6e0211a0b1fc14a4a9f82ef4fdbcd54d`. New maker tests: `79ad1ef87be14c3590e69ac11ed9bfcbeb84a0416fcfd59dced1619023eff0ad`.

I read the full producer, two-target patch, existing correction tests, new tests, README, runner and verification. All60 source/original bindings match, and all58 receipt-v2/server54v3 parent files remain exact. Both patches independently reconstruct with zero offset/fuzz and exact declared output hashes:

- own2: `05ce267bc3102fb267c8f9ca66254535c69cc9f671ad8c2b387f3116c9c02b58`;
- cumulative60: `75204c7439b5e0e5d071b5cb4217d04c991c268633011c44056e0787c1a5ada7`.

AST comparison verifies unchanged arguments, actor/reason checks, transaction/cursor contexts, source/notice checks, recipient handling and payload construction before INSERT. The SQL adds RETURNING staging_id; the actual fetched ID forms FoldBinding. The old boolean function delegates to that one producer and returns only its harm classification. There is no second implementation, extra insert, implicit fold, authorization grant or changed validation/copy policy.

A direct autocommit call stages within its transaction. Within a caller-owned transaction, the nested context returns a provisional identity and does not commit the caller's operation. The returned identity says which row was inserted, not that the caller committed, the event was sealed or anyone was notified. Those limits are explicit and material.

## Independent PostgreSQL checks

**3/3 passed**,0 failures/errors,16.513s test-runner time, on actual PostgreSQL18/Python3.12.14 with128 exact migrations. These are my independently authored methods, not a replay of the maker's10:

1. The returned identity is locally pending but unavailable to a second actual app-role connection before outer commit. After commit it is pending to that connection, then folds to the exact event whose source and corrected-event ID match.
2. A nested nonexistent-source refusal preserves an earlier staged receipt; a boolean sibling with no harmed recipients returns exactly False. The outer transaction commits both legitimate corrections, and they seal once each.
3. Boolean and receipt paths preserve identical raw actor/reason text and the existing filtered/duplicate recipient semantics. Mutating the caller's recipient list afterward does not alter either stored payload. The returned binding matches the exact eventual actor and event content.

Only owned `spine-intake-test-pg-4317` on localhost9818 was used, with the existing image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, no pulls,1GiB,2CPU,256PIDs, exclusive absence/free-port checks and label-checked removal including volumes. All262 run inputs were unchanged; final worker absence was verified and the runner exited0.

`launch.txt` preserves my initial CLI syntax error (`--record` instead of the runner's required `--record=`). It failed before fixture creation. `launch-02.txt` and `candidate-01/` record the actual successful run. No candidate bytes were changed. Existing dependency deprecation warnings remain in the capture; no installation or automatic-review rejection occurred.

The maker's separate10-case run and261 input hashes were verified as artifacts, not counted as my executions. Source/reconstruction evidence is in `source-verification.json`.

## Copy and limits

No new product labels, action consequences, HTTP response wording or policy diagnostics are added. Existing validation diagnostics are unchanged; the new comments describe internal receipt/transaction limits. No fresh consequential wording ratification is supplied or required by this narrow technical delta. Reserved enactment still remains separate.

This stage function is an internal producer, not a current-session or protected-reader boundary. Its actor is the existing caller declaration. Future authenticated operation code must bind current actor, subject, full expected content, authorization and this actual source identity in the same durable transaction; the in-memory receipt alone does not supply that store, review or authority. Identical separate calls intentionally produce different IDs; interrupted-request deduplication/recovery remains unimplemented. Missing/unavailable receipt evidence is not permission to repeat an act.

No full notice/correction/confession journey was claimed from the sealed-draft source fixture. Pre-C1c review, source-context capture, partial-result recovery, protected access, freeze concurrence, durable operation storage, actual engagement/receipt consumers, exported proof and full-platform acceptance remain owed. No full oracle, HTTP/provider/browser/assistive-technology or performance qualification ran. Product/canon/Git, protected/vault/parked sources, secrets, providers and other workers were untouched.
