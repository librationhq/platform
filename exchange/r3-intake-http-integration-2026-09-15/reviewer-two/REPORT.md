# Independent HTTP harness review — reviewer two

**REFUSE the exact runner's claimed packet-confined execution pending its config-loader correction.** The three test methods otherwise form a coherent, bounded HTTP/client/PG witness by source inspection. This is a review of the new harness and tests only; I authored none of them. I ran no tests, server or database and read no peer current review. No backend or real-browser result is credited here.

## Frozen subjects

- `run.py`: `d1bc472f31eb81d73855c62312c3cec4ad67d4d947f0eae1175759872ba0a4a3`.
- `ReportHttp.test.tsx`: `4a787d85324afe78f1e7b6d8505a127d0b46cbfc88bd77433fa7757f0e63f09a`.
- `web/vitest.config.mts`: `9a9c059ab371aa5d5b09fdf0a0a84b072ea9056456ecb33690665d0c3d115963`.
- Named provisional backend iteration-03 manifest: `a2b9429ba3a370cccc5e9457af503c8eca8b46a3891b3e5b1bd77724b9c32981`.

The copied test equals its named original. ReportPage `a5063a45…ee585` and submission owner `ef4db843…af32a` equal the previously reviewed client v3. All exact hashes, supporting sources, package/config inputs and selected source observations are in SOURCE-CHECKS.json. Python AST parsing succeeded; this is not execution or TypeScript qualification.

## P2: default config bundling writes through the shared dependency symlink

The runner invokes Vitest with `run --reporter=verbose` and omits `--configLoader runner`. The installed Vite source defaults to `configLoader="bundle"` and its ESM loader creates a temporary file under the nearest `node_modules/.vite-temp`, imports it, then unlinks it. The packet's `web/node_modules` is an actual symlink to the repository's shared `web/node_modules`. The configured `cacheDir: './.vite-http'` does not govern this config-loader temporary path.

The falsifiable consequence is an attempted write/import/unlink in the shared dependency tree, rather than confined packet cache activity, when this exact invocation loads the ESM .mts config. `vite-loader-evidence.txt` captures the specific installed dependency lines and SOURCE-CHECKS binds their file hash and the symlink. This is source-derived, not an assertion that I observed a particular completed run writing there. It does not by itself invalidate the test assertions or their HTTP results. If the runner already executed, disclose that boundary and preserve its exact inputs/output instead of describing the run as packet-confined.

The smallest correction is an explicit `--configLoader runner` in the Vitest invocation, keeping the existing local cache. Make it a separately bound successor; do not rewrite this runner or its results under the old digest. No production source, grant, protocol, privilege or new test policy is needed.

## What the harness can establish

The fixture imports a pinned bounded helper, checks assigned worker absence, loopback port and cached image, adds no-pull/resource caps, uses a unique ownership label and label-checked volume cleanup. It binds an already-open ephemeral loopback listener. The test checks a random run marker on that exact origin before any intake request. The wrapper exposes only the marker and actual POST /api/reports; all other HTTP paths return 404. Lifespan and workers are not activated. Application connections use effective `spine_app` and a statement timeout, while a privileged fixture connection performs synthetic seeding and verification. This is effective-role fixture coverage, not qualification of production credential custody or pooling.

The fresh Python process installs the candidate overlay before importing the API; for this exact iteration, the previously imported db_util is not replaced by the later selection. Candidate sources override historical aliases. The harness retains its inherited finite source/migration bindings, checks changed inputs and late unbound repository Python imports, and refuses success on test/type process failure, cleanup failure, live HTTP thread or changed inputs. The 130-entry fixture is the explicitly historical composition plus prospective SQL, not a current gapless migration proof. I did not requalify its backend dependencies or the unrelated unresolved transfer-constraint edge.

The wrapper's `wire` is the captured native global fetch, addressed only to the marker-verified loopback origin. It records the real response metadata and returns the original Response to the unchanged client. Its clone decoding occurs before the client sees the response, so it is a real HTTP integration adapter but not a faithful slow-body/latency or native-browser timing test. The lost-response case deliberately throws after an actual accepted response has been read: it simulates loss at the adapter boundary, not packet loss observed on the network.

Assertions inside the injected transport can be caught by the client's ordinary uncertainty handler. In these exact three methods this does not provide a false green: a failed pre-observation assertion leaves no required observation; the intentional-loss method requires exactly one observation before retry; successful paths require visible Received and matching receipt IDs; final runner verification requires all five observations, the run ID, admitted state, exact persisted receipt/request/report/card association and four receipts. The retry must reuse the same body/receipt; two deliberate submissions must have different request and receipt identities. Fixed report/revision/engagement counts and ground-kind counts then check the tested effects; outbox must remain empty. No failed assertion is explicitly suppressed by the harness.

Those checks can support four admitted reports from five HTTP attempts in this isolated run, including one idempotent retry. They do not establish universal duplicate prevention, concurrent retry behavior, queued/unavailable admission, event-ledger uniqueness, recovery across process death, human reading/response, or any outward delivery. An empty outbox is not a general network-monitoring proof.

## Authority and conclusion

The harness adds test-only marker/observation/error text, not member-facing policy or copy. Existing client affirmative/help/responsibility/separate-report copy remains reserved, and exact D5 approval is not expanded. RLS/privacy, backend receipt durability, current migration integration, native browser/assistive technology and the whole platform remain outside this approval. No actual product/canon/Git, provider, installation, protected or parked resource action occurred.

**NOT APPROVED as a packet-confined harness at these exact bytes.** Cure the isolated P2 runner invocation and bind any subsequent execution separately; the three test methods themselves need no source-derived correction from this review.
