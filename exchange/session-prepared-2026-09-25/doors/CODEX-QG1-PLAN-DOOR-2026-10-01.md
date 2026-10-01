# QG-1 plan door — REFUSED

The proposed privacy result is sound, and the bootstrap interpretation is supported. The saved plan needs three bounded amendments before maker dispatch.

## 1. Basis and independence

- **Review:** T0, off-cliff, report-only.
- **Independence:** I authored ACT-0; I authored none of this QG-1 plan, product or proposed witnesses.
- **Product basis:** `origin/main` at `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`, read through `git show`; current exchange records read directly.
- **Candidate:** 47,160 bytes, SHA256 `63a230bf88ea7b076952fbae31072fda65073ea29c21c91a02b7b9a2b4f20e7f`. Read completely; closing hash unchanged.
- **Clock readings:** 2026-10-01 13:51:48 UTC and 14:01:05 UTC.
- **Model:** GPT-6.1 Sol High requested under ruling219. Independent served-model telemetry was unavailable.
- **Work performed:** source and record reads only. No writes, tests, imports, runtime, network, providers, paid calls or subagents. No guard refusal occurred.

## 2. Falsifiable blockers and smallest complete cures

### B1 — P1: The new ledger ID is not registered

Plan §4 proposes RED journey row `J-QG-1` in `exchange/CAPABILITY_LEDGER.md`, but omits `exchange/CAPABILITY_LEDGER_IDS.txt` from its record allowlist and ceremony.

Current `test_capability_ledger.py::_id_refusals` at lines 751–767 refuses ledger IDs missing from that register. The existing `J-` class admission does not register a particular ID.

**Consequence:** adding the proposed row without its ID produces an instrument refusal.

**Cure:**

1. Add `exchange/CAPABILITY_LEDGER_IDS.txt` to the hand-owned record allowlist and joint revert.
2. Append `J-QG-1` using the existing format.
3. Preserve the exact pinned prefix and correct digest.

The pin is over the first **212 lines joined with LF**, not the first 212 bytes. This is an ordinary ID-register append; it needs no bound-checker edit and creates no third source re-binding.

### B2 — P1: Global route-identity deduplication can omit a distinct mounted console route

The current route census promises coverage of mounted routes. In `test_console_route_guard.py::_resolved`, lines 238–275, one global `seen: set[int]` discards a route object before its effective mount path is considered.

A concrete control is missing:

- Mount one subapp first at `/public`.
- Mount the same subapp again at `/api/console`.
- Give its shared child an ungated GET `/probe`.

The first visit records the child’s identity under `/public/probe`. The second visit can be discarded, omitting `/api/console/probe` from the guarded census. The existing greater-than-25 vacuity check, exact public exceptions and explicit existing-route inventory would remain satisfied.

**Consequence:** the instrument’s claimed mounted-route totality can miss a served console data route.

This is a source-derived failure case, **not a measured runtime result**. Current main’s four open endpoints remain correctly identified.

**Cure:** explicitly add that multiply-mounted control to W6, make it fail on the current census, and repair traversal to distinguish effective mount contexts while retaining cycle protection. Keep this within the existing `test_console_route_guard.py` witness path. Require ordinary and bypass doors and the register entry already prescribed under64. Preserve all existing census controls.

### B3 — P1: Two incumbent UI test groups contradict the proposed boundary

W5 identifies the unresolved-open-read test, but does not explicitly regrade these two current groups in `ConsoleShell.test.tsx`:

- At line **967**, `PR-34 existing gated reads follow ordinary sign-in` waits for signed-out child refusal labels and expects the sibling panels to exist before login.
- At line **1027**, the lifecycle group’s signed-out branch expects another child read and its refusal label.

The proposed `SessionRead` boundary unmounts children while signed out. Those expectations cannot survive unchanged. A generic instruction to “keep and extend PR-34 controls” leaves contradictory maker instructions.

**Consequence:** the intended product change makes these incumbent expectations fail or leaves their replacement unspecified.

**Cure:** enumerate both groups in W5. Regrade signed-out/loading/error cases to assert no child mount and no protected panel request. Preserve the substantive controls: successful sign-in refetch, observed identity/card retirement, stale-response suppression, equal-identity draft preservation and no automatic action firing. Do not delete the groups or reduce them to request counts alone. No additional path is needed.

## 3. Substantive judgments

### Bootstrap interpretation — supported, conditional

The exact four exceptions are a defensible application of ruling213:

- POST `/api/console/session/login`
- POST `/api/console/session/logout`
- GET `/api/console/session/oidc/start`
- GET `/api/console/session/oidc/callback`

Login/start/callback establish or complete authentication; logout clears the browser session. The inspected OIDC GETs perform flow/session work rather than reading report data. Guarding them with the session they create would break bootstrap.

Keep this interpretation explicitly **PRESUMED under PR-218**, with an independently pinned exact-four set. It supplies no `/session` prefix exemption. `whoami` remains guarded. It requires no new founder fork to make ordinary authentication workable.

### Route inventory and dependency order — supported statically

Current declarations yield **51 console decorators: 20 GET and 31 POST**. Two GETs are OIDC bootstrap, leaving **18 data/identity GET declarations** intended to require the witnessed operator after QG-1.

The four newly protected handlers are:

| Handler | Current open read |
|---|---|
| `app.py::console_queue` | Queue projection |
| `app.py::console_card_evidence` | Card evidence |
| `console_api.py::console_send_posture` | Send posture |
| `console_api.py::console_card_notices` | Card notices |

Their data connections are opened inside the handlers. Adding the existing `require_operator` dependency makes authentication precede those connections. The incumbent resolver verifies the cookie, rejects foreign tenant claims and resolves an active local seat before returning the witnessed operator.

These are declaration and source-order findings. Resolved runtime totals and zero unauthorized data access remain unmeasured.

### UI scope — appropriately bounded

The proposed boundary retires children when the shell **observes** loss, error or identity/card change. Existing child cleanup suppresses retired replies.

It does not establish continuous expiry observation, copied-token revocation, in-flight cancellation or complete refresh-race repair. PR-218 assigns those limitations to named follow-ons. Keep them there and preserve their visibility; QG-1 must not claim them solved.

### Journeys and act1 — correctly identified

Both `test_journey_1_member_reports.py` and `test_journey_3_recipient_guided.py` are actually named in the fourteen-file stranger manifest.

The planned changes preserve the important journey content:

- JourneyOne retains real report intake, worker progression, authenticated schemas/privacy assertions and stranger verification, while replacing anonymous console success.
- JourneyThree authenticates notice-content/privacy success and preserves member-page behavior and deliberate unauthorized-approval refusals.

Exactly **two bound source digests** therefore require re-binding. Act1 remains a specific landing dependency. Ruling219 supplies no physical manifest permission. An isolated candidate may be prepared under separately authorized work, but it cannot land with stale bindings.

### Ownership and ceremony — supported after amendments

The three product paths and nine witness paths form a finite cut. Witness maker must build no product; product maker must write no witness. The changed census predicate requires ordinary and bypass doors under64. Bound journeys require ruling123’s separate exact-byte ceremony. Two independent landing checkers, design door, DRAFT marking, per-hunk sabotage, actual real-clock acceptance and stranger-clone verification remain required.

No floor, E* membership, GREEN row, seated wording or real-use readiness follows from this plan review.

## 4. Presumed-ruling challenge table

| Record | Judgment |
|---|---|
| **PR-17** | Supported. Existing in-memory “can it fail?” controls must survive; B2 adds a missing case rather than treating controls as disposable. |
| **PR-34** | Supported as bounded observed-context behavior. B3 requires explicit regrading of signed-out expectations while preserving its substantive controls. Older open-read expectations cannot override ruling213. |
| **PR-192** | Supported. QG-1 keeps the larger roadmap visible; it awards no broader completion. |
| **PR-193** | Conditional. The added RED journey is appropriate; B1 is necessary for its complete ledger registration. |
| **PR-196** | Supported. Named authentication follow-ons remain owned and visible; “smallest complete” cannot shrink the promised QG privacy result. |
| **PR-197** | Supported. No signature stripping, historical-fiction replacement or unrelated language/export expansion is proposed. |
| **PR-207** | Supported as future verification obligations. Every hunk needs sabotage and explicit E* treatment; real-clock/clone results cannot be credited now. |
| **PR-208** | Supported. Two independent landing checkers remain necessary; this plan door is not a product-landing signature. |
| **PR-216** | Supported conditionally. The ownership/landing structure is sound; the missing ordinary ID-register path must be added. |
| **PR-217** | Supported within recorded status limits. ACT ownership and incomplete activation capabilities supply no QG runtime or real-use permission. |
| **PR-218** | Supported as a **presumed decision**, not founder ruling218. Exact bootstrap exceptions, observed-session UI scope, RED row, two bound journeys and named follow-ons are defensible; B1–B3 qualify dispatch. |

Rulings198/199/201/209 still require truthful canon/map, ledger and words records in the same landing. Preserve unknown seating provenance and the design mark. No pending founder answer is presumed.

## 5. Could not verify and closure

I did not measure runtime route resolution, dependency execution, the multiply-mounted control, UI timing, unauthorized data-access counts, targeted reds/greens, sabotage reach, six-shard duration, full oracle or stranger-clone behavior. Fake/local OIDC remains the only permitted later OIDC evidence; no provider procedure was verified.

Act1’s physical permission installation remains unresolved. Q21/ruling218 remains unanswered; Q23–25 remain pending BATCH27. Other previously unverified act statuses receive no completion credit.

The earlier ACT-0 fixture-output disclosure remains on record: irrelevant fictional phone-shaped literals were printed then; they were not activation values. This QG review used redaction and printed no such values.

**Disposition:** amend B1–B3, preserve the privacy scope and ceremonies above, then submit the amended plan for a fresh independent door. No maker dispatch or runtime approval is awarded by this report.