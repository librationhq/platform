## Verdict

**The proposal is suitable for bounded continuation, but its complete witness contract needs two corrections before acceptance and code dispatch.** No new founder question is established.

I read the complete candidate and its sanitized transport projection: **11343 bytes**, SHA256 `a74972b04bcac69029625b40508981cb91321a1f616cedf471d905f5d3463631`. This was T0/off-cliff, read-only review against the accepted plan, without new source inspection or execution. I authored neither proposal nor controls.

## 1. T19 does not yet witness monetary-overrun retention

The proposed `(12,2049)` frame exceeds M2048, but costs only **0.002061 TEST**, below the **0.067584 TEST** slot reservation. Blocking on that frame can demonstrate the cap violation; it cannot demonstrate retention of a charge exceeding the reservation.

D must add a monetary-overrun variant with independent accounting assertions. Diagnostic arithmetic shows:

| Uncached input/output | Actual synthetic charge | Relevant excess |
|---|---:|---:|
| `65536 / 2049` | 0.067585 TEST | Slot reservation +0.000001 |
| `65536 / 228961` | 0.294497 TEST | With prior0.3 and six remaining reserved slots: total1.000001 TEST |

These are arithmetic examples for D/root’s review, not accepted replacement fixtures.

Under the fixed rates, both examples also violate a token cap. **Do not claim an isolated monetary-trigger witness.** The discriminating assertion must independently show that:

- The exact charge remains attributed to the original attempt.
- Neither reservation clipping nor omission reduces the recorded charge.
- Pending liabilities remain included.
- Cache/reasoning subsets are not counted twice.
- A deliberate clipping/omission mutation fails the monetary assertion even if cap-triggered blocking still succeeds.

Keep the original cap-only variant separately identified. New literal frames require registration before use.

## 2. Effective privilege enforcement needs explicit controls

T01 checks installation/FORCE-RLS presence; T02 rejects invalid sessions; T03 checks custody binding. Those predicates do not explicitly test a **valid runtime session attempting forbidden operations**.

Add concrete subvariants to these existing cases that establish:

- Allowed ledger operations succeed under the intended non-owner role.
- Direct runtime ledger/origin mutation, immutable allocation/scope/generation changes and observation UPDATE/DELETE refuse.
- Runtime cannot install or replace its approved custody binding.
- Fixed SECURITY DEFINER operations enforce tenant/scope checks; wrong/null tenant attempts cannot reach the protected fixture or allocation.
- Fixture readers succeed during the sealed interval, while runtime report/release mutation refuses.

Catalog flags and preflight rejection alone cannot substitute for these effective privilege observations. No hostile-owner or arbitrary-host containment claim should follow.

## Remaining proposal

The supervisory budgets, owned-resource design, event/barrier ordering, exact rational TEST basis, natural fixture, real parsing/prior-claim use, receipt isolation and NOTRUN boundaries are appropriate.

Before code, make the allocation variants’ case placement explicit: T04 should exercise insufficient initial headroom as well as duplicate/parallel claims; T23 should exercise unbounded prior liability and unknown shared charges separately from missing authority. Their settings are already proposed, but their consumers should not depend on inference.

The API remains a prerequisite: B must freeze concrete keyword/return signatures and observable boundary records before witness imports. The owned PostgreSQL adapter’s commands, dependencies, ownership checks and cleanup remain later scoped review items. LOCAL_FAKE transport and installed fake bindings establish no REAL authority.

The shortest next step is D’s bounded case correction plus B’s separate API freeze, followed by different checking and exact registration. Existing 26-case organization may retain subvariants; runtime results must determine whether the registered watchdog budgets suffice.

PS-69/70, R138/R143, Q22, Q33 and every source/runtime/provider/account hold survive. No file, Git, test, import, DB, network or provider action occurred; no guard refusal or actual sensitive-source exposure occurred. **Stopped for preservation.**