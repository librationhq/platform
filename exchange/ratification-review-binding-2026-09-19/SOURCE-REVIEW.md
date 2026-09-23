# Independent source review

2026-09-19 — `/root/runtime_preflight_review`; T0/off-cliff, source only. **No material source defect found. The frozen helper and tests are ready for separately reviewed bounded execution; no test pass or completed authorization/reconciliation integration is claimed.**

I read the complete helper, thirteen test methods, README and preparation/static records; read the authority map and retry contract; checked the selected ratifier payload and existing review/key/canonicalization mechanisms. Isolated stdlib SHA/AST inspection independently matched all nine declared source references, both import inventories and the exact thirteen method identities. No target module was imported or executed. I authored the earlier retry contract and operation-identity insertion seam, but authored none of this helper, tests or their prospective execution instrument. This is not an independent re-review of my earlier work.

Exact reviewed SHA-256 identities:

| File | SHA-256 |
| --- | --- |
| `ratification_review_binding.py` | `ba94da2febe421b6bce416b2b4efb26f60f10e6dc733cbb6625454eabe2e1867` |
| `test_ratification_review_binding.py` | `39203e1e95578fe5590d24ab0041f1290cd8c52e1ef41115345964dfdd027dbf` |
| `PREPARATION.json` | `2228b93203b234f12f932f8bcd4b62b3e199e54d7a63b2732bd48d25705bbd6c` |
| `README.md` | `6e091078e46975eff6f13a0b337444a82d8b7f828e4b90ae9704ab6874e4cbd3` |
| `STATIC-VALIDATION.json` | `61fbf387d0434285f9c5e3692d8ed641d6598e3aef9e3126cff8336a5bad8c10` |

The four versioned HMAC-SHA256 domains separate proposal, complete record, review state and envelope. Each content commitment includes the operation identity directly or through its exact source identity. Constant-time comparisons protect digest equality. Stable operator UUID is bound separately from the recorded actor string: a changed current handle cannot authorize a fresh write, while an otherwise authorized original receipt need not fabricate a historical handle. `verify_record` requires the actual staging UUID, tenant/card/literal/human actor and complete payload, including the distinct absent/null/positive-integer supersession shapes. It cannot match a later same-content operation or silently discard extra payload fields.

Canonical serialization preserves the admitted JSON types and verbatim strings, rejects coercions/nonfinite values, and orders dictionary keys without reordering lists. Decoder checks the 4096-character bound before base64/JSON/HMAC work; rejects alternate base64/JSON representations, duplicate keys, malformed fields/digests and noncanonical UUID strings; and converts the covered malformed/deep cases to the flat internal refusal. Issuance also bounds metadata wire size. This is the stated Python representation, not cross-language canonical-JSON qualification. Arbitrarily broad supplied proposal/review-state objects are not independently size-limited here; the future authorized request/state producer still needs ordinary resource bounds. No new business-size policy or key-strength/rotation guarantee is inferred.

The tests meaningfully reconstruct domain inputs independently, alter each context/proposal/state boundary, distinguish deliberate operations from retries, require exact complete records, and challenge signed malformed, duplicate, noncanonical, cyclic, deep and oversized inputs. They retain the intentionally separate business-validity and current-authority responsibilities. No mocks, SQL, provider or HTTP success substitutes are present. Their thirteen results remain unestablished until actual execution.

Remaining integration obligations are concrete, not helper defects: real current authentication and scoped/shield authorization on every reconciliation; actual locked source/version/predecessor reconstruction for fresh acts; exact raw/quarantine `_actor` validation and sealed actor/body reads; commit/rollback/concurrent identity handling; retained/erased evidence and key-unavailability behavior; and protected interface handling of the readable envelope metadata. The helper establishes none of these by possession of a token, and introduces no permission grant, ledger, expiry rule, source discharge or publication claim.
