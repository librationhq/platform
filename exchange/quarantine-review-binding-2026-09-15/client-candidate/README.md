# Quarantine native re-admission client candidate — 2026-09-15

Frozen maker preparation, T0/off-cliff, exchange-only. This packet implements the client side of the parent’s adopted `PROTOCOL-PROPOSAL.md` (SHA-256 `c5381b256158fe0b3913611e2201084700341293c9f665ec3defddecccde7539`). It is not an approving review, enactment, landing, or end-to-end qualification. No actual product, canon, shared dependency, backend source, Git state, provider, or parked package was changed here.

The timer becomes the exact Q6 **Review re-admission → Re-admit this report** interaction. Review shows the server’s eight-field redacted target, named actor and seat, original reason, and its recorded form when different. Confirmation sends only the original reason and reviewed commitment. The reviewed data is not the private intake payload. The existing intake consequence remains: capacity and classification decide again at performance time.

Before the final request, a synchronous parent latch retains the immutable review and takes sole ownership of pending/result presentation. Row disappearance, another row’s completion, failed rereads, and identity changes cannot release a pending or uncertain target. There is one status per submitted attempt; a late result cannot replace a new identity’s draft, trigger its reread, or take its focus. Known refusal permits explicit Back/Cancel and a fresh review. Unknown-outcome dismissal hides details but retains the lock. A successful response is a strictly validated HTTP 200 historical `admitted` or `overflowed` result; malformed success, HTTP 202, transport failure, and malformed refusal remain unknown. Row absence is never completion evidence.

Current authenticated GET, preparation and final 401 revoke the current visit and propagate to the Shell before body decoding. Old visit callbacks settle only their retained attempt. No public read or local response restores authority. The same-visit **Reload quarantine** control remains mounted during rereads, and late results preserve unrelated focus. None of this means logout cancels an in-flight server transaction.

## Scope and frozen bytes

The base is the exact 61-target composition with manifest SHA-256 `6567b65caa7440f5b24d6fb44714b1eec94c05d1b54756d3d873b4420d3f2891`. `base/` preserves every source target. Five new client targets make the candidate manifest 66 targets. Nine targets differ here: two runtime files, three maintained test files, three new test files, and one new fixture file. `source-manifest.json` lists each base/actual/candidate digest and both reconstruction witnesses.

| Artifact | SHA-256 |
| --- | --- |
| `source-manifest.json` | `434ff1e1b94033450bb2d2bff30d3acb86f4f99ec67fda901bdefe9e40a3ae46` |
| `own-delta.patch` — nine targets over the 61-target base | `8849faa98bd0194b2586050a7de68ee46b200c744ba98d891040a2acecb7028b` |
| `candidate.patch` — cumulative candidate against actual originals | `6f75c9ddb7617897c7fb2728341e426dd31772a9b708cae26fa698f0078f82d4` |
| `candidate/web/src/console/Quarantine.tsx` | `5886a39c659657f1a9e5d98211de1da7fb5f4e876f8f1782953d339c45fd9844` |
| `candidate/web/src/console/quarantineReview.ts` | `173159d825dd3270e670a445af7754e73abcdfe0289248e187c6025d1b5aa305` |

Both patches were applied to separate finite copies with `patch --batch --fuzz=0 -p1`, no fuzz or offset, then all 66 resulting target digests matched the candidate. Captures remain under `reconstruction/1/`. No patch was applied to the actual tree. `freeze_packet.py` is the instrument that produced this record; running it again creates a new reconstruction record and rewrites the manifest. Use `verify_frozen.py` for a read-only check. `write_component.py` preserves the initial generator, **not** the final source or a reconstruction command; do not run it over the frozen candidate.

The parent’s original protocol documented a legacy full-row validation gap. Root explicitly expanded this client task to reuse the new exact eight-field parser for GET. The complete list wrapper now rejects extra/malformed rows and duplicate UUID identities as an unverified read, without partial controls or silently dropping records. UUID comparison is case-insensitive for target/campus identity; five-field actor comparisons preserve exact reviewed spelling. Timestamps use the frozen Gregorian and microsecond-aware helper. Arbitrary machine reason/source/claim strings remain strings, not a newly invented classification registry. This closes a structural row-validation gap; it cannot prove semantic privacy of arbitrary text in an allowed string field.

## Verification

Existing Node 22.23.2 and installed dependencies only; no installation or service. The final finite selection passed **637/637 tests in 20 suites, 8.52 seconds**, and strict TypeScript exited 0. This is 73 new Quarantine behavior/parser/predecessor cases, 12 maintained Quarantine cases, and 552 selected compatibility cases. It is not every test in the source inventory, not the full oracle, and not a backend test run.

From this packet’s `candidate/web/`:

```sh
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node node_modules/vitest/vitest.mjs run --configLoader native --reporter=default --reporter=json --outputFile.json=../../tests-final.json
```

From the repository root:

```sh
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node web/node_modules/typescript/bin/tsc --project exchange/quarantine-review-binding-2026-09-15/client-candidate/candidate/web/tsconfig.json
python3 exchange/quarantine-review-binding-2026-09-15/client-candidate/verify_frozen.py
```

`tests-final.txt` / `.json` preserve the final run. `types-final.txt` is the empty successful compiler capture. The same four predecessor probes fail on the old runtime and pass on the candidate: malformed 409 detail allowed a second timed final request; malformed claim arrays, duplicate UUID identities, and an extra private-shaped field were admitted into the old list. `predecessor-red.txt` retains all four failures. Those probes use mocked transport and demonstrate requests/DOM behavior, not actual server effects. The baseline run retains the real legacy 900ms timer.

Coverage includes exact raw/recorded reasons, immutable actor/target, impossible date and microsecond mismatches, both result branches, malformed/refused/unknown results, immediate 401 redaction, double activation, explicit cancellation, target retention through sibling refresh and A→B→A, and focus ownership. One axe scan found no violations in the review DOM; its jsdom canvas limitation and inherited React `act(...)` warnings remain in the capture. Native browser keyboard, visual/reflow and real assistive-technology qualification remain separate.

See `COPY-AND-COVERAGE.md` for exact candidate wording, changed test expectations, and preserved initial failures. `evidence-manifest.json` binds those records. Root has separately reported a 69-source combined client result of 675/675 and strict TS 0; that is root’s composition evidence, not a second maker result claimed here.

## Outstanding boundaries

Two independent source/protocol/copy reviews and root’s actual API/browser integration are still owed. The server candidate is independently owned under `../server-candidate/`; frontend validation does not create server authority or prove its transaction/receipt behavior. No public event receipt, sealed-chain proof, current overflow status, or durable whole-application-unmount reconciliation is introduced. Retained client memory is not durable evidence. Existing overflow-reversal proof and broader canonical enactment remain open. Exact Q6/D10 selections do not themselves complete the reserved enactment or authorize a landing.
