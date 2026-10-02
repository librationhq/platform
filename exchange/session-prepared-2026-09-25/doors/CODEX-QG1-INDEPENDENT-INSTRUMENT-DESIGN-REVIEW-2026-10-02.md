# QG-1 independent instrument and design-source review

**Instrument verdict: REFUSE complete acceptance pending one finite correction.**  
**Design-source verdict: qualified PASS for the inspected changes.**

These are static judgments. They do not provide full bypass, runtime, design-rendering, unit, binding or landing acceptance.

## Scope and identity

I authored none of QG-1’s product, witness or record candidates. This review was T0/off-cliff, read-only, with no candidate execution, imports, tests, browser, DB, container, provider or paid activity. Requested model/effort: GPT-6.1 Sol High; serving telemetry was not established.

Verified committed source:

- Product: `9af00f68464b22a6a066f31b8e5426199b9acdbc`
- Independent witness predecessor: `438d4acfd2364fcbd132190d2e2e5a16bafa74b3`
- Baseline: `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`

The product’s parent is the witness revision; that revision’s parent is the baseline. Their recorded commit times are respectively 2026-10-01 21:36:14, 21:03:52 and 12:02:55, all +05:30. Review clock observed 2026-10-02 10:21:04 UTC. No fetch or live-remote claim follows.

The dispatch’s original 8,666-byte prefix retains SHA256 `5e9be514271e42ca614e87ef5df9501e7461babdfb7a9cbf117d617fbbd1d20c`. Its current 9,681 bytes include the R234 append and hash to `d61f624aeb429a0a30dcf7bea75164d73268fbc4e1525a725107467304240214`. Accordingly, the earlier absent-record/Q34-pending statement is historical. I did not review the later record candidate; F’s source scope remains separate.

## F1 — P1: a pathless dependant occurrence escapes unknown-shape refusal

**Controlling source:** committed `packages/spine/tests/test_console_route_guard.py:232–271`, with filtering at `305–323` and unknown-shape selection at `347–352`.

The walk computes:

1. `path = mount + (getattr(route, "path", "") or "")` at line235.
2. A non-null `dependant` causes a row to be emitted and the branch to return at lines251–255.
3. The pathless unknown-shape refusal at lines269–271 is therefore unreachable for that occurrence.
4. At the root, a pathless occurrence with GET metadata produces the key `GET `. `console_routes()` drops it because its empty location is outside the console prefixes.
5. No unknown diagnostic remains for `unclassifiable_console_shapes()` to reject.

Thus dependency metadata substitutes for a known serving location. Adding such an occurrence can leave both the console census and unknown-shape result unchanged.

**Falsifiable consequence:** an otherwise green instrument need not refuse an unresolved pathless serving occurrence merely because that occurrence carries dependant metadata. If its actual matcher/handler serves console traffic, the instrument can omit that surface. I did not execute such a serving control, so this establishes a static completeness defect, not an observed production bypass.

The defect is **retained from the witness predecessor**, rather than introduced by 9af’s occurrence-walk change.

### Smallest complete cure

At leaf/dependant classification, require sufficient known location metadata; otherwise retain an unknown diagnostic whose reach cannot be excluded. Preserve pathless resolver wrappers that genuinely resolve their children.

A different witness maker should supply:

- A pathless unresolved occurrence with non-null dependant metadata that must produce a refusal.
- A positive serving control establishing the actual console matcher/handler consequence, followed by the instrument refusal.
- A sabotage that restores the omission and must fail that independent control.

No blanket rejection of lawful resolver wrappers, invented exemption or policy question is needed. Root owns the ordinary correction allocation; full instrument acceptance remains withheld until its source and applicable witness obligations are satisfied.

## Checks upheld at source scope

The complete guard and before/after `_resolved` bodies were inspected.

- **Occurrence and mount context:** the new walk replaces global identity suppression with branch ancestry. Reused route objects remain visible under separate mounts and repeated sibling occurrences.
- **Cycles:** ancestry cycles produce diagnostics; noncyclic siblings remain traversable.
- **Duplicates:** rows remain lossless. Exact duplicate console keys retain both gating observations and trigger the duplicate tooth.
- **Resolver children:** ordinary candidates and low-priority routes are both traversed.
- **Bounds:** the shared occurrence budget charges before descending into each yielded occurrence; iterables are consumed lazily rather than materialized first. Exhaustion and excessive depth retain unknown remaining reach.
- **Limits remain qualified:** 10,000 occurrences and depth256 are provisional UNMEASURED settings. They cannot interrupt a resolver or iterator that never returns.
- **Existing controls:** HEAD/OPTIONS behavior, exact four bootstrap/control exceptions, empty docket, stale-exemption checks, vacuity checks and negative controls remain present.

I independently verified that all eight witness files marked untouched are byte-identical between438 and9af and match their manifest hashes. Guard bytes outside `_resolved` are also equal under an explicitly identical extraction boundary. The maker’s one-byte-shorter extraction has a different digest because it excludes a newline; that boundary difference is not a source change.

A dedicated positive low-priority occurrence and its omission sabotage remain useful evidence for the eventual full review. The current cycle/budget resolver fixtures use empty low-priority streams. Source traversal alone does not establish that sabotage reach, and I do not claim all existing controls would remain green under an executed mutation.

Exact-key duplicate reporting also retains its documented limit: parameter aliases, catch-all intersections and low-priority serving order are not fully described by its “served/shadowed” wording. This review does not upgrade that diagnostic into a complete matcher-order proof.

## Design-source judgment

I read the applicable DESIGN loading, layout, refusal, motion, scaffolding and DON’T rules, including A5b; the complete changed ConsoleShell source; relevant independent UI controls; and LateDisposition’s complete session/context-bearing component.

No new blocking design-source defect was established in the inspected changes.

### Supported behavior

- `SessionRead` renders children only for an observed `in` session.
- Tenant, operator and handle identity determine its key; applicable card identity also participates. Equal identity preserves drafts, while an observed changed identity/card replaces the owner.
- Storm, CaseRoom and ThisSeat now sit behind that owner. Existing protected siblings retain their ownership.
- The shell can display its structural surface while identity is unresolved without rendering the protected rail/panels.
- Signed-out sign-in remains outside the protected owner. Its region, explicit input labels, autocomplete attributes, pending-state disabling, status messages and bootstrap affordances are present.
- DRAFT appears outside the sandbox strip. The sandbox sentence retains its exact existing wording.
- LateDisposition, although outside `SessionRead`, independently checks session identity and card during rendering, suppresses loading facts, avoids a read without identity and rejects retired responses through its effect lifetime flag.
- Rendering itself does not initiate the freeze/stamp acts examined by the independent UI controls.

### Evidence correspondence

The preserved first UI run genuinely failed the exact sandbox wording test: DRAFT had been placed inside the strip. Its source hash was the earlier UI hash, and its result was 75 passes/one failure.

`W5-corrected.json` binds the final UI hash and records 76 passes, exit0. The final source places DRAFT outside the strip. This is a retained failure and correction, not an erased failure.

The actual UI witness assertions cover substantive refusal, stale-success, stale-rejection, identity/card retirement, equivalent-identity draft preservation and absence of automatic acts. Their private ThisSeat lifecycle harness places the production shell under an **outer** owner. Real-router tests cover its entry loading/out/error/sign-in boundary; they do not establish every internal private `useSeat` refresh transition.

The seven saved run-index entries independently match their artifact digests. W6’s historical21-test result and W1–W4’s six-method result carry the earlier UI hash while matching the final Python sources. The corrected UI, final typecheck and session/OIDC captures bind the final UI hash. Those are historical maker observations, not tests I ran.

### Remaining design and behavior limits

- No continuous session-expiry observation, copied-token revocation, cancellation of already-started requests or complete overlapping-refresh guarantee is established.
- AUTH-R1/INS-1/SEC-7 obligations remain separate.
- No browser layout, keyboard/assistive-technology, physical focus or measured contrast acceptance was performed here. The axe witness itself distinguishes incomplete checks from passes.
- Visible-word seating/provenance remains unresolved where already recorded. This review seats no words.
- Existing freeze ceremony and unchanged design residuals are not newly accepted by reading their source.

## Source receipts

| Source at9af | SHA256 |
|---|---|
| `packages/spine/api/app.py` | `bec586bfcfdfee4e46da3f53943efbf68b67b840a687845ff7c23bca3236134b` |
| `packages/spine/api/console_api.py` | `477a5509009f757c7c8a95ff0343760bc9c09f38f7509bba715843eb6ced23c7` |
| `web/src/console/ConsoleShell.tsx` | `903b73615113d07787108396f3109a2ce8574cb6f1f3c716be30fc2aff2841ab` |
| `packages/spine/tests/test_console_route_guard.py` | `9781be2ebeae43425328776846d52a80f2c616dcc284cb1d7096613d71d44459` |
| `web/src/console/ConsoleShell.test.tsx` | `5308d62b05b4619d0f04514c669b53f8a79c4c1a0c8c6bbe8e428a04d987b011` |
| Stored `candidate.diff` | `a1b4c61c978ad75d20270b88f65b17a5351228d19f536ad4d75f6b4165aecd3f` |

The complete plans, both errata, second plan recheck, product maker/checkpoint records, restore map and ordinary-record brief were read. Governing canon came from the fixed admitted main object. Blob hashing is distinct from full raw-source reading: large API files received complete relevant-function/call-site review, not a claim that every unrelated line was semantically accepted.

One mistaken public test-path lookup returned no bytes; the existing source manifest supplied its correct path. No held-source recovery or guard refusal occurred.

## Handback and stop

Root can allocate **F1’s bounded location-classification correction and distinct witness**. The inspected UI/design-source changes can retain their qualified PASS.

Still owed are full targeted sabotage and complete E*202 reach or lawful NONE accounting; appropriate ordinary/bypass/design runtime evidence; architectural-map obligations without bypassing held inputs; the two stale Journey bindings and physical act1; oracle/CI, clone and two final checker gates. Historical worker220 evidence establishes no present resource state.

Cost remains paused. Q22 remains retired/superseded. Q33’s exact LED1 save hold and every unrelated source/operation hold survive. No files were written, and no final instrument, design, unit or landing signature is issued.

**Stopped for preservation and root adjudication.**