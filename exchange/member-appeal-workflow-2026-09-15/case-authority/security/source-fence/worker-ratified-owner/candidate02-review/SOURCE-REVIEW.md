T0/off-cliff independent bounded source review. I built none of candidate02. **Bounded source approval: no concrete blocking defect found in this delta.** No imports, SQL, tests or services executed; this is not runtime, whole-worker or landing approval.

| Exact reviewed artifact | SHA256 |
|---|---|
| candidate02/worker.py | `b53d4f3d2a52a3fd9e09238850b24da7a3ecb5b896425ef131e593be6dd825e8` |
| candidate02/worker.patch | `a3b16ef386adf2e14032dee9193cc64c259af29ee5c53d804eeea94823591432` |
| candidate02/SOURCE-BINDINGS.json | `6b8809089b23e74e6aa9e8c977efbf15c049bf3fce9a480dcee9498a1731a2fc` |
| candidate02/README.md | `41e4e4174565c5e4746498aab317d689e914bbaee00cf7020aead6e91bdad4c0` |
| CLAIM-VISIBILITY.md, including appended supplement | `7ae27e16cdfba67e29eb77a11b7c8b5c4b7d704d6de7b024373908a736790611` |

All nine manifest source/artifact sizes and hashes match. The patch exactly reproduces the parent-to-successor difference; outside the three named functions and one SQL constant the parsed AST is identical. Read the complete patch, README, manifest, retained-metadata supplement and named0128 SQL (`87f6fbd6dd29d14d6669a1462428f657d09cc8f549d4e27385ec4c517fe8c517`). The earlier design note's read-time investigation hash remains accurate history.

The shared predicate binds tenant/card/literal to retained stages and requires a matching outcome/event through tenant, staging ID, event ID and nonnull fold origin. Pending stages defer independently of matching evidence. Completed quarantine, absent outcome, unbound legacy completion and changed card/literal cannot masquerade as publication. The outcome's exclusive event/quarantine constraint, exact-origin FK and immutable outcome/event rules support that interpretation. Creation-time actor/payload matching is inherited from0128; the new reader neither reads staging content nor claims to revalidate changed raw payload.

The owned read observes uncertainty and newest folded `seq` in one statement. Its subject always produces one row; the lateral event selection supplies no claim when deferred. Source X precedes the read; returning a defer leaves through the owner and connection contexts without routing/drafting. No new base precheck is introduced: the existing route CAS remains authoritative, so a duplicate caller can still fail rather than become an idempotent success. Expected uncertainty is a returned state; SQL, ownership and malformed-claim exceptions retain the existing failure path.

The materialized queue snapshot computes ready IDs and disjoint unclaimed/deferred card counts together. Filtering precedes LIMIT10; created_at priority and UUID tie-breaking are explicit. First-only pending claims remain unclaimed. Later owned deferrals are counted separately. Route/draft counts and bounded selected event identities follow owner commit and cleanup, including the pre-existing routing-exception counting convention. The added result exposes IDs/seq/literal, not claim or staging payload; it does not seal a route-to-claim proof.

No retained absence establishes deleted/reclassified-stage history. Source X does not serialize every publisher or all graph-related sources; legacy completion may remain indefinitely deferred, and repeated ordinary failures can still consume ready slots. These limits are disclosed. Actual ordinary-role SQL, exact-origin transitions, over-ten deferred queues, races, route/draft rollback and commit behavior remain owed, alongside intact reviewed runtime imports. Existing error strings gain no new privacy qualification from this approval.
