# Confession phase draft: integration failures can become domain refusals

T0/off-cliff independent source review only. No candidate import, execution, database, service, or runtime qualification. This records the draft as read, before its final freeze.

The root reviewer identified a material classification gap; this reviewer independently confirmed it in the actual guards. In `_confession_phase`, the body savepoint catches plain `ValueError`, rolls back, rechecks the actual cookie, and raises `ConfessionRefusal`, which the HTTP endpoint maps to 409. The exclusions cover three source-fence exception types, but the captured `assert_session_tenant`, `assert_tenant_transaction`, and owner guards use plain `ValueError`. `assert_session_tenant` also wraps a backend query exception in that type.

A body tenant-context failure whose savepoint rollback restores usable context can therefore pass the later identity check and be mislabeled as a domain refusal. For example, a body-local malformed tenant setting followed by the real session guard raises `ValueError`; rollback restores the valid setting before the callback. A recoverable backend guard failure has the same classification path. This is not a demonstrated authorization bypass; it contradicts the draft's stated integration-error boundary. No runtime reproduction is claimed.

Recommended correction: a narrowly captured `TenantContextError(ValueError)` successor for the shared tenancy module, preserving guard messages, causes, and existing `ValueError` compatibility; exclude that type before domain translation. Do not infer exception provenance from message text. The successor still needs exact source review and eventual behavioral evidence.

Separately, the inherited HTTP cheap expiry comparison accepts a Pydantic timezone-naive datetime and then compares it with an aware current time, raising `TypeError` before the producer's timezone refusal. Root authorized a one-line timezone predicate cure using the existing 422 response. The old route doc's direct-query/`ValueError` explanation also needs to reflect the new typed flat-miss path.

Read-time SHA-256 bindings:

- `candidate01/confession.py`: `3d301f8cd77b6a7a79106251c717546ea9d8641cedd5568e7d22fd5aadf539a0`
- `candidate01/console_api.py`: `653bf84cd7434279208a8f7a0f9ffec5a864fa77d9d7f9ebd4f63fce7f8b3d44`
- Captured tenancy predecessor: `bca1aee2214b29b47b7657806dee6b43cf78b9e8e0a93732885fab32642dd784`
- Investigation: `ff07076e3d778762c58baea0be36d98c7f14566e235486fc88cc859fd31682c4`

No final source approval is issued for this draft. Other reviewed structure preserves separate phase durability, the current correction signer, source-before-identity order, the existing mutex/idle/session-lease mechanics, and pre-commit result capture; those observations do not resolve this finding or qualify runtime behavior.
