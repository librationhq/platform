# RA1 cure interface addendum

Specification proposal for D/root review; no self-acceptance, code or runtime. The first plan remains unchanged.

Source inspected: builder 767a9d419ae8dfb4b1f623baa3d1c6da863add77, packages/spine/notify/living_candidate.py, 24249 bytes, SHA256 c471016bb363f0eb10f81c6aaf4124fc813d181dab554446a86f9bf82a1df808; _result366–411, acquisition443–528, cleanup414–440 and exceptions37–47.

## Literal result contract

Absent reader (None): retain exactly the existing top-level keys, spec_version="living-candidate-observation-v1", limits.B="unprovided", pipeline/execution/capture metadata and existing failures. No approved_baseline key; no baseline query.

Supplied reader: _result accepts the validated baseline as an optional argument. Preserve all existing keys; add approved_baseline with exactly approval_id, signed_snapshot_id, signed, members, withdrawn. Use spec_version="living-candidate-observation-v2" and limits.B="provided-approved-members-same-snapshot". All other limits remain unchanged, including partial candidate scope, unknown source completeness/continuity, unresolved purpose custody and unsupported P/H. capture.current_at_return remains "unknown". Freeze the added mapping/sequences through the existing opaque _freeze; do not mutate a frozen result. This B label claims only the withdrawal-filtered approved membership read, not full policy or fresh-at-commit authority.

## Reader input and validation

New keyword approved_baseline_reader defaults to None. A non-None noncallable refuses before BEGIN as CandidateUnavailable("invalid-input", "approved_baseline_reader").

The trusted observer partial is invoked once as reader(cur, context=_freeze(context)), after _context/anti-locating and before expansion, in the owned read-only RR transaction. It binds expected approval/snapshot IDs, seeds and criteria; re-fetches the original pinned snapshot, validates those bindings and the original signed-count belt, and calls real living_audience._signed_audience.

Return exactly a dict with the five named keys. IDs must be canonical UUID strings equal to context. Each membership value must be a sorted unique tuple of visible nonempty strings; empty tuples are lawful. Validate members subset signed and withdrawn == signed minus members. Reject extra/missing keys, wrong types, duplicate/order errors or mismatches. No traces enter the result.

## Failure and cleanup

Any Exception from the callback, including its own refusal or database exception, and any baseline-validation failure maps to fixed CandidateUnavailable("approved-baseline-unavailable"), field=None, after cleanup. Never propagate callback codes, text, values, cause or context. Other existing acquisition failures retain their mappings.

Discard candidate on failure. Retain existing rollback, IDLE/default checks and close/quarantine behavior; cleanup overrides with connection-unusable or completion-uncertain. Cancellation still cleans up then raises the existing fixed KeyboardInterrupt. Return only after acknowledged COMMIT and IDLE/default verification. Observer exposes only candidate:approved-baseline-unavailable; no member-bearing exception, repr, logging or lasting cache.
