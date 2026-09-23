# Independent beat-log boundary tests — prepared, not run

T0/off-cliff, exchange-only. Eight independently authored stdlib test methods
target the frozen logger in `candidate01/worker.py` (`beda7be1…`). The test
author did not implement the logger. The separate `SOURCE-REVIEW.md` is source
approval, not a passing test claim.

The future root-owned instrument must provide the module alias
`beat_log_privacy`, containing exactly the three selected functions and five
constant assignments bound by the candidate's `SOURCE-BINDINGS.json`. Preserve
future annotations. The only runtime globals are the actual stdlib `json`
module and a real `logging.Logger`; never import full worker or substitute a
projection. The suite alias is `beat_log_contracts`.

The test file imports only `json`, `logging`, `unittest` and that exact supplied
alias. It requires no PostgreSQL, application dependencies, network or services.
Each test supplies a real `logging.Logger` and `logging.Handler`, captures actual
`LogRecord` formatting, and restores the prior selected logger afterward. No
logger, JSON encoder or projection behavior is mocked. A future run must discover
exactly eight methods, allow no skips, retain all failures and have an owned
process bound. This packet supplies no executable extraction/runner.

| Contract | Discriminating evidence sought |
| --- | --- |
| Exact counters | Every approved organ mapping, inclusive zero/max integer bounds, actual list lengths, and names that distinguish dispatch returns from sends. |
| Known privacy paths | Unsupported-channel and suppression-shaped error fixtures retain a fixed failed status but disclose neither member reference nor detail; cyclic/opaque nested fields stay absent. |
| Opaque objects | Hostile string/repr/bool/numeric/iteration hooks and list elements are never called merely to log a beat. |
| Envelopes and keys | Unknown names, invalid error maps, exact-key rejection before colliding equality, and mapping subclasses produce only fixed diagnostics. |
| Malformed counters | Booleans, non-finite/fractional numbers, strings, negative/overrange integers, missing values and hostile subclasses are not coerced or replaced by zero. |
| Statuses | Valid empty/all-unconfigured envelopes stay quiet; only four seam wrappers apply; stops/errors/conflicts and returned zero counts stay visible. |
| Stopped input | Duplicates, unknown names, hostile entries and list/string subclasses do not get echoed or coerced. |
| Nonmutation | The raw mappings, counters, error details, private/cyclic objects and list identities/content remain intact. |

Hostile objects deliberately raise if touched. They and all sentinel text are
fictional. Exact expected output assertions check the approved schema, not a
second implementation of the projector. Error-message shapes are direct
boundary fixtures: they do not establish actual restore-reach, beat, delivery,
PostgreSQL or provider execution. A passing future run would not approve raw
return consumers, other loggers, all upstream data flows, covert channels,
timing/resource bounds, the full worker or a landing.

No tests, extracted functions or target imports have run during preparation.
Only finite stdlib AST parsing and byte/hash checks are recorded. Prior source
packets and the independent source review remain unchanged.
