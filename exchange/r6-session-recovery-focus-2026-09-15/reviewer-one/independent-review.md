# Independent implementation review one — operator-session recovery focus

2026-09-15. T0/off-cliff report-only. The root authored the implementation; another reviewer authored the design advice. I authored neither. **The exact frozen candidate passes this bounded technical review.** No material runtime defect was established in the examined change. This is not a formal oracle/door review, enactment or permission to land, provider qualification, or whole-console/platform acceptance.

## Exact subject

| Artifact | SHA-256 |
| --- | --- |
| README | `d8542edcdf78d813348d287c2d651fb0553186485f5dcceb6b466f06e95bd0fb` |
| source-manifest.json | `81d7c107a105f198b10e215a21bf38542770ad1a6de5d74e3da940e3d8225c12` |
| focus-only.patch — two changed targets | `5a54855b4ff5eb87b5423214c40d876138cabac4db31086c613cd1fba55ee907` |
| cumulative candidate.patch — 46 changed targets, 51 source bindings | `cb1ed20c96caad80053d3dc07bb6be6ff320bc6413ed7484a9e63863d3abdd6b` |
| final ConsoleShell.tsx | `8641e844e6a3b54d45958012e87b00d3727c484b78bfd03aefaf012f9a658e10` |
| new SessionRecoveryFocus.test.tsx | `4b98723734db3e1f92068478fd5dd797a14b666fd2b3a6ab768d779c23b60428` |
| independent design review | `c19593d8b020317adcf6e86a46a88665398159ed7f57540ae5348c08e9399641` |

I read the runtime delta before maker reasoning, then the complete README, design advice and focused test source. The design opinion is not substituted for implementation verification. I independently reconstructed both patches at zero fuzz and verified every resulting file. All 51 finite manifest-listed candidate, predecessor and actual-original presence/absence bindings were checked before and after execution. Only ConsoleShell runtime and the added test differ from the preserved Holds v3 composition. No inherited runtime is rewritten or newly qualified merely by appearing in the cumulative patch.

Important exact inherited bindings include Holds `7d353a74b756226545df90da54159aa9e0b9a9ddec0d4c1704877ca92837fe2b`, CampusSends `58bcf70341e5a50ee54babe59122afc981c8f811c86de1710ddf1a213c818ae0`, consoleSession `e114ca4e6ae66f7605f91cfaa09f310bad49387981454226942f46e903460f77`, ReviewConfirm `ea36ea82e30dc681d9ece82eee894f2640a28f2b00cdce1d7a0ee96ed5e272e1`, and shared CSS `f04a743e14ab2163ba16b7ee4e34e73fafbb64295b789cd11908c0b08f6dffe0`. Previous review/refusal records remain unchanged.

## Source assessment

The change keeps only the initiating reload button or SignIn subtree present during its own pending identity read. This does not retain prior authority: children still receive a null seat while loading, and the masthead does not invent an identity. Only the current structurally validated WhoAmI200 is admitted; login success merely initiates that read. WhoAmI401, failed transport/decoding and invalid200 remain distinguishable signed-out/error paths. The raw login body and provider route are unchanged.

Pending buttons remain native buttons in the focus order, with aria-disabled and handler enforcement instead of native disabling that could drop focus. Login fields become read-only, retaining their native input/form identity and current focus. The synchronous `submitting` ref prevents a second login before React has rendered the first pending state, and it stays set through WhoAmI. The refresh origin's expected-generation check similarly prevents two reload events in one batch from starting two reads. Aria-disabled is therefore an exposed pending state, not the duplicate guard.

Focus is sampled immediately before the current result replaces the originating surface. A generation-bound one-shot records the actually focused node only when it still belongs to that recovery UI. Layout transfer requires that exact node to have disappeared and current focus to be BODY. Surviving/outside focus is left alone. This handles Tab or equivalent movement within the SignIn form while rejecting the misleading start-time-focus pattern: an outside element that later disappears does not revive the older recovery claim. Re-entering the retained control before settlement gives it current ownership, which is consistent with sampling at settlement rather than permanently disqualifying it after any focus excursion.

Terminal destinations are existing elements: sign-in heading, reload button, verified identity text or the campus-account link. Startup has no origin and no autofocus. A same-form signed-out outcome preserves the surviving input/submit focus and enables retry after the completed identity check. The generation check and SignIn attempt serial suppress obsolete header/body/error continuations after unmount. Retirement410 samples focus after its body wait and checks attempt ownership before applying it. These UI guards do not cancel already-sent login requests or their browser cookie effects.

Current-child401 redaction remains immediate and generation-bound; local child recovery keeps priority. Consequential child components remain at stable positions, without a new key/remount on identity refresh. My full-Shell cross-flow confirms an unknown campus final remains locked through child401, explicit reload401, SignIn, and validated readmission of the same actor. The old private reason is redacted and the returned visit sees the neutral prior-attempt limitation; no new final is sent. This is parent-lifetime retention, not durable reconciliation.

## Independently executed evidence

Existing Node22.23.2, installed packages, Vitest/jsdom and finite owned copies only. No browser/API/provider, service, PostgreSQL, oracle or protected scanner was used. Strict TypeScript includes the qualified independent probes and exits 0 without diagnostics.

| Execution | Observed result |
| --- | --- |
| Maker's focused SessionRecoveryFocus suite | 18 passed |
| Maintained ConsoleShell suite | 16 passed |
| Existing actual-component SessionPropagation probe | 1 passed |
| New independent boundary probes | 11 passed after the disclosed observation-order correction |
| Deliberate duplicate-guard negative control | 2 failed as expected; 9 unrelated probes not selected |
| Qualified strict TypeScript | exit 0 |

The first three rows form `maintained-selected-tests.txt` (35 passes). The maintained Shell suite mocks several children; it is not evidence of the entire child composition. My own tests and the SessionPropagation probe use the actual Shell/child components with fictional fetch responses.

The 11 new probes establish: same-React-batch reload events start one new read; same-batch form events start one login and remain fenced during body decoding; valid/invalid/throwing decoded WhoAmI does not reclaim an outside node removed during the wait; returning focus to the pending control is sampled correctly; invalid/throwing login-WhoAmI body transfers the latest focused input to recovery without admitting an actor; delayed410 leaves relinquished BODY focus alone; old decoded WhoAmI cannot replace/focus a newly signed-out successor; and the full unknown-action/readmission flow described above. DOM form events are not a claim of native Enter, Space, pointer or assistive-technology behavior; root owns that separate browser qualification.

The negative control changes only two guard expressions in an explicitly labelled owned disposable copy. Removing the refresh generation guard produces three WhoAmI reads instead of the required two including startup. Removing the login submitting guard produces two logins instead of one. Both exact qualified probes fail on those counts. The frozen candidate is never modified. Negative-control early failures also log React act warnings from unfinished work; they are not claimed as a runtime qualification run.

**Reviewer harness correction preserved:** the first own run had 10 passes and one failure because `expect(document.activeElement)` was evaluated before an awaited admission lookup in its comparison argument. It captured the still-pending button before waiting, not the focus at admission. `reviewer-session-boundaries-before-await-fix.tsx` and `own-boundaries-tests.txt` preserve that source/run. The successor first awaits the identity node, then samples current focus; all 11 pass with no candidate or behavior-assertion change. This is disclosed as an observation-order error, not a candidate defect or hidden passing total.

`prepare.py`, reconstruction captures, `source-verification.json`, `post-run-verification.json`, probe files, configs and complete logs are bound by `verification.json`. I did not claim the maker's 94-case regression total, repeat every submitted file, or treat a mock as served integration evidence.

## Exact copy classification and remaining limits

The sole new product string is **“Reading operator session”**. Independently classified **routine D10 loading copy**: the existing reload button shows it only while its explicit WhoAmI read is pending. It states neither authenticated identity nor success, human attention, delivery, restored action authority or a response deadline. The selected D10 boundary at `/Users/deepankerseth/Work/libration-campaign/BUILDOUT-WORDING-DECISION-2026-09-14.md:38–48` was read and hash-checked (`2ec9dda0a3a1a5e6c3e52f0b84558a6fdf78e1ed9ba7547acb6973dc8ce8bff9`). Existing sign-in/retirement wording is unchanged. No candidate text is attributed to founder authorship. This classification does not enact the initial reserved D10 guard/catalog mechanism or approve other consequential wording.

The actual browser/API/cookie witness is separate. Native focus under keyboard/pointer operation, assistive-technology announcements, full visual/accessibility acceptance, actual SSO/provider operation, navigation/remount durability, historical outer-review proof, other known consumer/policy gaps, reserved consequences/enactment and the complete platform remain outside this verdict. There was no product/canon/Git mutation, provider action, protected/parked package access, or formal landing activity.

For the exact operator-session focus technical candidate and dependencies identified above, within these explicit limits: SAFE TO LAND
