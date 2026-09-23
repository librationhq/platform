# Beat log privacy boundary — prospective source only

T0/off-cliff exchange preparation. The frozen successor changes only the beat
logger and adds a fixed projector. `beat`, all organ returns and exception
collection, and every other worker function are byte-identical. This closes the
named path from private exception prose/nested result fields to `_log_beat`; it
qualifies neither upstream results, other loggers nor authorized raw consumers.
No target import, test, SQL, provider or service has run.

The emitted JSON schema is `beat-log/v1`, with a fixed `organs` map and optional
`invalid_output: true`. Organ entries have `status`, optional `counters`, and
optional `invalid_output: true`. Names are understanding, lifecycle, dispatch,
last_inch, chain, ratified, stale and page. Last-beat errors use the fixed
`last_beat` entry. Status `returned` means only that an organ produced a result;
it does not mean successful, complete, delivered, qualified or healthy.

| Organ | Projected counters and exact local source |
| --- | --- |
| understanding | `_understand`: understood (completed walk returns), recovered (narrow recovery returns), drafted (notice results), to_a_human (non-continue results); failures is the length of its per-card failure list. |
| lifecycle | `_expire`: expired, returned only after notice commits and connection close. |
| dispatch | `_dispatch`: armed from `_arm_approved` rowcount; dispatch_returns is length of the list appended after run_send returns; refused_items is length of caught/refused entries. Neither means sent or delivered. |
| last_inch | `_sweep`: its locally computed opened, standing and refused task counts. |
| chain | `_seal`: locally computed anchored and tenant_anchored only; external folded fields and configuration tags are omitted. |
| ratified | `_route_ratified`: routed, drafted, unclaimed, deferred_at_queue and deferred_during_route; failures is length of its per-card failure list. Ratification identities are omitted. |
| stale, page | No counters established by this finite source; returned status only. |

Counters require exact built-in int in 0..2**63-1. This is an encoding bound,
not an operating threshold. Booleans, subclasses, negative/overrange values and
missing required counters are omitted and marked invalid, never converted to
zero. Length counters require an exact built-in list; its elements are never
examined. No IDs, exception prose, arbitrary string values or dynamic keys are
emitted. Opaque external values and extra exact-string result fields are
intentionally omitted, not declared invalid merely because they are omitted.

Every mapping inspected for fields must be an exact dict with exact string keys
before any lookup; otherwise hostile key equality or subclass methods could
run. Invalid beat/error envelopes and unknown beat/error/stopped names produce
a fixed invalid marker. Exact stopped-name lists are checked without echoing
bad entries. Known error-key presence wins over a competing result or stop;
conflicts are marked. Failed status does not inspect the error value.

Only the beat's four seam organs (understanding, dispatch, ratified, page) can
use its exact single-key string `unconfigured` wrapper. The seam description is
omitted. The all-unconfigured/empty valid envelope remains quiet. Returned,
failed, stopped or invalid output emits once. JSON receives only newly built
plain fixed fields; there is no fallback stringifier. The input is not mutated.

Independent tests can extract exactly `_beat_log_string_keys`,
`_beat_log_projection`, `_log_beat` and the five `_BEAT_LOG_*` constants bound in
SOURCE-BINDINGS, with only real stdlib json and a real recording logger. This
qualifies the logger boundary alone, not a fabricated full worker or real
restore-reach/dispatch execution. Root and independent review/test preparation
are separate from this maker. Complete upstream producer, sensitive diagnostic
consumer and whole-worker/privacy qualification remain owed.

The privacy claim is finite payload-content exclusion under this schema, not
covert-channel, timing, comprehensive logging or raw-consumer safety proof.
