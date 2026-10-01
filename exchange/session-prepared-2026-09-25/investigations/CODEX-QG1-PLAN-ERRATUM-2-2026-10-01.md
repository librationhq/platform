# QG-1 plan erratum 2 — remaining B3 contradictions

**Append this to the original QG-1 plan and erratum 1. Preserve both unchanged. This erratum specifies witness corrections; it authorizes no implementation or dispatch.**

## 1. Basis

I read the complete independent recheck:

- `exchange/session-prepared-2026-09-25/doors/CODEX-QG1-PLAN-RECHECK-2026-10-01.md`
- **13,664 bytes**
- SHA256 **`5c0218a86e072499da3bc238f9f412e53343c21f1abd9539a0b14825448fffb5`**

I also read **all 1,158 lines** of `origin/main:web/src/console/ConsoleShell.test.tsx`, including its fixtures and shared helpers, and the relevant ThisSeat implementation.

Main remains **`f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`**.

Requested model/effort: **GPT-6.1 Sol High**, ruling 219. Independent served-setting telemetry is unavailable.

This is **T0, off-cliff, report-only**. Clock readings: **2026-10-01 14:33:52–14:36:49 UTC**.

B1 and B2 remain accepted **at plan level**, subject to implementation and verification. This erratum cures B3.1–B3.3 without changing the privacy boundary.

All anchors below refer to the pinned main’s source.

## 2. B3.1 — separate identity loading from posture loading

### 2.1 Replace the witness specification for the pending-rail test

Current test at `ConsoleShell.test.tsx:315–325` leaves **every** fetch pending, including whoami, but requires “This seat” to exist.

Replace it with two explicit cases in the same rail group.

**Case A: identity unresolved**

- Mount the production router using `at('/console')`.
- Give `/api/console/session/whoami` its own `deferredRead()` response.
- Record calls.
- While whoami remains pending, assert:
  - shell/masthead structure exists;
  - `.rail` and “This seat” are absent;
  - no protected posture or sibling-panel request occurred;
  - no progressbar or content-mimicking loading placeholder;
  - no freeze/lift or other human-act request.

Resolve the deferred response or unmount and settle it in cleanup. Do not leave an uncontrolled pending test fixture.

**Case B: witnessed identity, posture unresolved**

- Return `jsonResponse(OPERATOR)` specifically for whoami.
- Give `/api/console/send-posture` a **different**, explicitly controlled deferred response.
- Supply valid calm sibling bodies.
- Wait for the witnessed masthead and the rail heading.
- While posture remains pending, preserve the original substantive assertions:
  - “This seat” is present;
  - “Sends” and its value have not materialized;
  - no progressbar;
  - no fabricated open/frozen result;
  - no human act fires.

Then resolve posture to the existing `OPEN_POSTURE`, and assert the actual open value materializes. This proves the pending state can finish rather than merely remaining blank.

### 2.2 Deferred-response ownership

Whoami belongs to the shell’s identity state. Posture belongs to the mounted ThisSeat child under SessionRead. They must not share a promise or canned response.

Preserve erratum 1’s retirement controls: if a context is retired before a posture response resolves or rejects, that response cannot restore the old rail facts. `ThisSeat:525–550` already has a `live` cleanup guard; the product’s SessionRead ownership must retire that child.

These tests do not promise continuous expiry observation or repair the separately owned refresh lifecycle.

### 2.3 Red and sabotage

- **Source-derived intended red:** Case A’s absent-rail assertion fails on main because ThisSeat currently mounts before identity resolves.
- Case B is an authenticated positive control; it may be green at birth. Do not manufacture a red by failing whoami.
- Removing the new ThisSeat session boundary must redden Case A.
- Removing retired-child response suppression must redden the retained delayed-response context control.

Actual outputs and ordering remain **UNMEASURED**.

## 3. B3.2 — test posture failure under a witnessed identity

### 3.1 Replace the failed-rail setup

At `ConsoleShell.test.tsx:384–399`, replace the all-fetch HTTP500 mock with explicit routing:

- whoami → `jsonResponse(OPERATOR)`;
- send-posture → HTTP500;
- protected siblings → valid existing calm bodies;
- no real provider or external request.

Wait for the witnessed masthead before observing the rail result.

Preserve:

- the Sends value exists;
- its text is **“could not read”**;
- its class contains `warn`;
- it does not falsely report `open`;
- the incumbent no-false-open body assertion remains;
- no automatic freeze/lift or other human act fires.

The test must reach **ThisSeat’s posture failure branch**, not merely the shell’s failed-whoami branch.

### 3.2 Keep shell failure separate

Retain the existing masthead test, **“admits it could not read the seat rather than showing a name”**.

Extend its relevant assertions to confirm:

- existing seat-error label;
- no sign-in form masquerading as a successful signed-out determination;
- no protected panels;
- no protected panel requests;
- no human act.

That is the shell-error case. It must not substitute for the authenticated posture-error witness.

### 3.3 Fixture contracts

Keep these contracts explicit:

- `mockConsole`: routes identity independently; default session remains OPERATOR.
- `withPosture`: remains an authenticated helper by default.
- `jsonResponse`: retains its existing body/status behavior.
- `sendsValue`: is called only after the test has established that the authenticated rail should contain Sends.

Use endpoint-specific mock branches. Provide the existing queue shape and appropriate `siblingBody` shapes, including dispatch’s `pages` and `assignments`; do not accidentally return posture to a sibling. Correct stale helper comments describing protected reads as unconditional.

No new production abstraction or path is needed.

### 3.4 Red and sabotage

The corrected authenticated posture-error case may already pass on main. Its substantive failure-mode assertions remain necessary.

A sabotage that turns a failed posture into `open`, suppresses its warning/text, or allows a retired failure to overwrite a newer success must redden the appropriate retained witness.

The new shell-error no-panel/no-request assertions are source-derived reds against main’s unwrapped rail/other formerly open panels. Runtime results remain **UNMEASURED**.

## 4. B3.3 — signed-out freeze helper and witness

### 4.1 Replace `withFreeze`’s unconditional readiness wait

Current `withFreeze` at 630–632 always waits for `.freezebox`. Change its readiness contract:

**Authenticated `session`**

- Preserve the existing default OPERATOR.
- Wait for the witnessed shell and `.freezebox`.
- Return the same rendered view and recorded `calls`.
- Preserve posture, answer/status and POST-response semantics.

**`session: null`**

- Wait for the actual signed-out masthead and **Operator sign-in** region.
- Do **not** wait for `.freezebox`, a child refusal label or an unsigned rail.
- Return the same view and recorded `calls`.

Do not skip the signed-out test, catch a timeout as success or fabricate the missing freeze child.

### 4.2 Replace the signed-out test’s expectations

At 757–763, retain the test’s **no act at all** purpose, but replace `.freezebox .unsigned` presence with:

- signed-out shell/sign-in state is present;
- `.rail` is absent;
- `.freezebox` is absent;
- `.freezebox .unsigned` is absent;
- `.freezecover` is absent;
- `.signhold` is absent;
- no protected send-posture GET occurred;
- no freeze or lift POST occurred;
- no other automatic human-act request occurred.

Whoami remains the permitted guarded identity check; login is not fired merely by rendering its form.

Do not call `uncover` on the signed-out view or simulate interaction with nonexistent controls.

### 4.3 Preserve authenticated freeze ceremonies

`throws(calls)` continues to include both freeze and lift URLs. `uncover` remains an authenticated ceremony helper and still requires a real cover.

Keep all incumbent authenticated assertions:

- cover before arming;
- consequence remains visible;
- typed reason required;
- early release commits nothing;
- full hold posts the reason without a caller-supplied thrower;
- Enter does not throw;
- existing hold duration and reduced-motion marker;
- named server-resolved human on the button;
- correct throw/lift direction, including platform-freeze distinction;
- standing posture updates from the act’s response;
- cover resets after the act;
- refused act leaves the prior switch state;
- refusal detail handling;
- existing accessibility checks.

A changed signed-out setup must not weaken any authenticated ceremony or its real-wait bounds.

### 4.4 Red and sabotage

With the corrected helper:

- **Source-derived first intended red:** absent-rail/freezebox assertion fails on main because the signed-out rail currently mounts.
- The no-protected-posture assertion should also expose main’s anonymous child request.
- Existing no-act checks can remain green at birth; they are retained as substantive safety controls.

Removing the new rail session boundary must redden the absence/request assertions. Removing authenticated ceremony barriers must still redden their incumbent witnesses.

Runtime outputs remain **UNMEASURED**.

## 5. Full-file reconciliation and ownership

After reading the complete named file, I found **no additional contradictory behavioral expectation** beyond:

1. original unresolved-open-read test;
2. the two PR-34 groups covered by erratum 1;
3. pending rail;
4. failed rail;
5. signed-out freeze and its readiness helper.

This is a bounded static finding, not a guarantee that the built suite will pass.

The falsy-posture test remains compatible because `withPosture(null)` supplies OPERATOR independently to whoami. Other rail/freeze cases use authenticated defaults. Permanent strips, masthead identity, retired-password crossing and accessibility assertions retain their substantive purpose.

**Path changes: none.**

The independent witness maker owns all changes described here in:

`web/src/console/ConsoleShell.test.tsx`

The different product/instrument maker:

- implements the accepted production boundary;
- changes no witness assertions or helper contracts;
- returns any necessary assertion correction to the witness maker.

Preserve erratum 1’s sequential hunk ownership for the census implementation and controls.

B1’s row/ID pairing, exact 212-line LF-joined digest, LED-1 serialization and selective revert remain unchanged. B2’s mount-context traversal, cycle/budget refusal, retained teeth, provisional registration and ordinary/bypass ceremony remain unchanged.

All substantive PR-34 identity/card retirement, delayed-response suppression, equal-identity DOM/draft preservation, authenticated refetch and no-human-act controls remain required.

## 6. Recheck and closure

The next candidate is **original plan + erratum 1 + this complete erratum 2**, with all refusals preserved.

A different independent checker must recheck it before witness/product dispatch. This author supplies no acceptance or landing signature.

Existing design/DRAFT, instrument ordinary+bypass, two bound journey re-bindings, unresolved physical act1, full E* sabotage reach, real-clock acceptance, stranger clone, full oracle and two independent landing-checker requirements remain in force.

No floor, GREEN state, seated wording, runtime result or real-use authority is earned here.

No writes, product/test imports, runtime/tests, containers, network/provider/paid calls, worktrees, commits/pushes, held sources, secrets or agents occurred. No guard refusal occurred. Displayed source spans were redacted before output; no phone-shaped fixture or provider identifier was displayed.

**Erratum 2 is complete for independent recheck.**