# Independent review-one — APPROVE the bounded read-error cure

15 September2026. T0/off-cliff, report-only. **I approve this eight-target delta for its stated scope.** I authored none of these changed decoder/error-copy bytes. I previously authored parts of the inherited Dispatch/Contact/session/shared-confirmation work; those are frozen dependencies here, not subjects of fresh independent approval. CaseRoom and the separately prepared CaseRoom focus cure are expressly outside this review.

## Exact subject and verification

| Artifact | Independently verified SHA-256 |
|---|---|
| source-manifest.json | `6fb95a9013e9f540880bf4a3b8eec4bfa07e36cb8a7ca3c326cff554e83fc72d` |
| Eight-target own-delta.patch | `a72860f2f6a294153c9fd411d6c2fe74e05c721213ac78d72b4dd6f4853b21d2` |
|56-change cumulative candidate.patch | `7d1df5c6c56b89a982429bec92f4e0cd2d9bd16a88a44676989a81c221841772` |
| Dispatch.tsx | `a172b8a57354c1408efa26e29c4a50a41fc9b11dcb71727648d903f3b9350ed6` |
| Quarantine.tsx | `912854168eb810ff2185c940fcfa3bd1563487f852848b137fc769ee15b1ca5f` |
| Escalations.tsx | `edeb1ce3bb5a20c482374874187444dd0b46bf4eb9aac8e247d70f745ca05491` |
| lexicon.ts | `971d86bec0aa29c897c895955170c5604b320c98f1a019bd228b07c23b81ad1c` |

I read the README, own delta and surrounding read/session branches. All60 submitted source hashes matched. The delta and cumulative patch independently reconstructed all60 targets at zero fuzz and without offsets. All four backend sources are byte-identical to the predecessor. A final source check found no candidate drift after testing.

I independently executed **21/21 cases in1.19seconds**: the nine submitted regression cases and12 new discriminating controls. Strict TypeScript, including those probes and the finite client composition, exits0. The same21 tests against the exact predecessor produce **6 failures and15 passes**,1.23seconds. The six failing cases are the submitted malformed/undecodable response expectations; all12 added compatibility controls pass on both versions. Thus the new controls verify preservation, rather than masquerading as additional regressions cured by this patch. The original baseline failures and output remain in baseline.txt. No qualified test failure occurred on this candidate. I did not independently rerun or claim the maker's535-case result.

## Assessment

Each change attaches a catch to successful-response JSON decoding, converts a decoder rejection to null and lets the **existing outer-shape predicate** choose the refusal branch. The new lexicon key exists and yields the specified sentence. Accepted-shape conditions, request paths, successful values, non-success handling, session origins and action logic are unchanged. The three maintained test edits change only the corresponding message expectation; their scenarios and calm/refusal checks survive.

This is a truthful distinction: an unavailable or unverified response does not establish that the real record is absent. The successful decode path no longer renders the decoder's error message, which may include response bytes. It does not turn the failed response into a valid empty container, create action controls, issue a POST or qualify a session.

The added controls verify, separately for all three components:

- Current401 calls the existing revocation callback before invoking the body decoder. It does not borrow the new verification message, show calm or offer action controls, and it preserves a surviving outside focus owner.
- An old successful response whose decoder later rejects cannot replace a new session generation's valid empty read or display its private decoder marker.
- A declared503 server reason retains its existing server-error presentation, distinct from parser refusal.
- Valid empty outer containers with unrelated surplus properties remain accepted; the unused surplus marker is not rendered.

The last control is deliberately **not** a full-row privacy proof. These readers still accept their existing outer array containers and do not completely validate each row. An accepted container can still carry malformed rows, and these tests do not establish safe rendering of every such row or arbitrary server-supplied data. Likewise, the decoder-body limit is restricted to successful-read decoding. Non-success server details and other error paths retain their prior semantics and exposure boundaries. The README makes these limits explicit, so no broader claim is approved by this review.

## Exact D10 classification

I classify **“the response could not be verified”** as routine factual refusal wording at these three invalid-container/failed-decoder branches, under the selected D10 boundary for truthful implementation-limit and recovery states. It describes the client declining the response, not proof of record absence, safety, delivery, completeness or a cryptographic verification process. The existing surface headings identify which read failed. It changes no reader class, authority, approval consequence, data purpose or threshold.

The lexicon comment and Quarantine/Escalations branch comments correctly identify this as candidate replacement wording. They do not transfer the historical A43/A44 founder attribution to the new sentence. This classification is limited to the exact sentence and branches bound above; it supplies no file-wide exemption, initial D10 enactment, catalog/safeguard merge permission or founder authorship. The second independent classification remains separate.

## Scope and reproducibility

This review used the existing Node22.23.2/Vitest4.1.10 and fictional mocked transport. No browser, server, database, dependency installation, full oracle, scanner, product/canon/Git mutation, protected/parked resource, provider or real person-data was used. All writes and caches are inside this assigned reviewer-one directory. Root owns coherent composition and any native witness. Quarantine's unfinished untimed/whole-operation work and inherited reconciliation limits remain owed.

From the repository root, using the existing Node executable:

```sh
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node web/node_modules/vitest/vitest.mjs run --configLoader native --config exchange/console-read-failure-2026-09-15/reviewer-one/vitest.config.mjs
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node web/node_modules/typescript/bin/tsc -p exchange/console-read-failure-2026-09-15/reviewer-one/candidate/web/tsconfig.json
```

Independent probes: `27f7e32ab3169a03d1942aa5f3f765590fe1d2e3c3feb80c36ea626838dba14a`. Passing capture: `30673ecb3583c899f07253f410e0a3ca25253bf35b571914e06f9baba6423846`. Preserved red capture: `f1a7f3acd3f4cdccf2a20de25ad70fe10b71c74ae74aba1d59a3f495b432fe49`. evidence-manifest.json binds source verification, reconstruction, probes, configuration, captures and this report.

**APPROVE — this bounded preparation delta and exact D10 classification. No formal door, enactment or deployment authority.**
