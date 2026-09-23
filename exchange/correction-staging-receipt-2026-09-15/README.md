# Correction producer: exact staging receipt

Frozen T0/off-cliff exchange candidate. Root owns two changed targets; no
product/canon, Git, provider, parked-package or activation action occurred.

`stage_correction` returns the actual INSERT RETURNING staging identity with
its tenant, card, literal, declared actor and existing harm classification.
The existing `issue_correction` calls that same implementation and returns its
original boolean. Validation and event payloads are unchanged. There is one
producer implementation, not separate legacy and receipt writers.

The receipt is internal and provisional while an outer transaction remains
open. A future authenticated operation must retain it in that same transaction
and validate the exact eventual event content. This candidate adds no HTTP
lookup, durable operation store, submission deduplication, access grant,
correction review interface, source-context capture or confession authority.
Two separately requested identical corrections retain two identities; this
does not authorize blindly repeating an interrupted request.

## Evidence and review subject

The parent is the exact shared receipt v2 manifest
`8e6f7e69a91a5be3f720592b45b4979b5af743831a69e01ad69a53419f909b57`,
which already includes server54v3. All58 parent sources remain unchanged.

| Artifact | SHA-256 |
| --- | --- |
| Source manifest,60 targets | `6c1522ef744daf1cb8b224074c6ada1438beec60353c8d24315455fdf7a233dd` |
| Two-target own delta | `05ce267bc3102fb267c8f9ca66254535c69cc9f671ad8c2b387f3116c9c02b58` |
| Cumulative60 patch | `75204c7439b5e0e5d071b5cb4217d04c991c268633011c44056e0787c1a5ada7` |
| Verification | `c2ab90a65712dc0e59a690528f73b2b4d09b28cbea12f35f267044fbf9796ed7` |

`candidate-02/` records **10/10 passing actual PostgreSQL tests**, 34.00s
test-runner time: three new producer/receipt methods plus all seven existing
correction methods. They cover actual pending-to-sealed IDs for equal payloads,
exact actor/content binding, unchanged original evidence, boolean compatibility,
caller rollback, and existing correction refusal/notice-reference behavior.
The new source fixture is an actual sealed draft event, not a complete notice
journey; existing correction tests separately exercise draft/approval producers.

The bounded runner applied128 named fictional migrations using the existing
PostgreSQL18 image and Python3.12.14. All261 recorded inputs remained unchanged.
Both owned4316/9817 fixtures were label-checked and removed with their volumes;
the process exited0. `candidate-01-launch.txt` preserves the Docker-access
failure before fixture creation. No automatic-review rejection occurred.

Both patches reconstructed with zero fuzz/offsets and exact resulting hashes;
all finite candidate Python sources parsed. `PREPARATION.json` is the preserved
pre-test work declaration, not the final status. Independent reviews of this
producer and of its receipt parent remain pending. No full oracle, complete
correction journey, provider, accessibility or full-platform acceptance is
claimed. The next unit is authenticated durable correction issuance/recovery,
followed by the separately prepared pre-C1c review and partial-result recovery.
