COMPLETE WEB CORRECTION — append to the saved web addendum; maker proposal only, T0/off-cliff. Original addendum and B verdict stay unchanged. This supersedes the unconditional full-document help navigation and supplies FD-W1/FD-W2 bindings. No code, runtime or file write occurred.

1. Actual API and ownership
Main/router/SafetyLine use @tanstack/react-router. The corrected brief is 7004 bytes SHA256 df05582d7589ff6bd619ed6a24aaae968bfdbf1844446f96c8c23558a7c0793b. Installed react-router is not our dependency. W contains @tanstack/react-router1.170.18 and @tanstack/router-core1.171.15. React RouterProvider installs the actual router context; its Router subclasses RouterCore. Core navigate({to:'/emergency-help'}) returns Promise<void>, not a success/blocked/render receipt. commitLocation resolves prior commit promises; load resolves its commit promise after match loading. Transitioner emits onResolved before setting idle/resolvedLocation. Match's OnRendered emits after a layout effect and only for the relevant changed resolved href. These facts rule out success inferred solely from fulfilled navigate or onResolved.

Retain the permanent native header outside #root, the exact same native help anchor with href='/emergency-help', and native telephone anchors. React never replaces that header or its anchor. Keep SafetyFrame/presence context from the prior addendum. Add one bounded EmergencyHelp.tsx change: data-emergency-help on its existing main, providing a language-independent committed-page observation. This is an explicit allowlist enlargement for that attribute only; it changes no help prose or route.

Put StandingHelpEnhancement in SafetyLine.tsx and mount it in main under the same React.StrictMode as RouterProvider, as a sibling using the actual imported router. Its effect owns only listeners, router subscriptions, a MutationObserver on #root, and a small native status span already present in the static header. It does not render/hydrate the permanent header. Missing actual static header/anchor leaves enhancement off; it does not fabricate external presence. Effect cleanup removes every listener/subscription/observer, invalidates pending callbacks and clears its own transient status. StrictMode cleanup/setup and real root unmount therefore dispose the enhancement without a new main export.

A committed enhancement effect plus router.state.status==='idle', !router.state.isLoading, nonempty successful matches and an actual rendered main in #root permits ordinary client activation. Check these at activation rather than caching a permanent ready claim. Initial setup checks the current state/DOM, so an event preceding effect installation is not required; onResolved/onRendered subscriptions schedule a microtask recheck, and the root observer sees later commits. Before that readiness, the anchor remains wholly native.

Intercept only an unprevented button0 activation with no meta/ctrl/shift/alt modifier, no download attribute and absent/_self target. Leave other button/modifier/target/download cases native. Use router.navigate({to:'/emergency-help'}) without reloadDocument or ignoreBlocker. The installed Link uses the same button/modifier/target distinction. Keep the anchor node, href, accessible name and focus identity through activation and mount.

For each enhanced attempt, retain an effect-local attempt identity. Mark the attempt pending before calling navigate; while pending, the SAME anchor's next ordinary activation is native. Never disable it or remove its href. Confirm success only when the actual router location AND resolvedLocation are /emergency-help, the corresponding match is successful, state is idle/not loading, and #root contains main[data-emergency-help]. Event callbacks/DOM observation and promise settlement all call this same check; fulfillment alone never clears pending as success. A rejection or a superseding resolved/rendered destination records an unconfirmed/failed attempt and leaves native retry available. A blocked or aborted attempt may remain unconfirmed because this API provides no reliable blocked result; the retained native activation remains available even if the promise never settles. No invented timeout or automatic reload bypasses that uncertainty. On teardown, late promise/events cannot mutate the header. On confirmed help rendering, clear pending and transient status; retain the permanent banner and anchor.

Proposed status copy, DRAFT pending the normal reviewed-language/copy mechanism: pending: 'Opening emergency guidance. If it does not open, use this link again to open it as a page. Unsaved report text may be lost.' Unconfirmed/failure: 'Emergency guidance has not opened here. Use this link to open it as a page. Unsaved report text may be lost.' The native status span is polite; it never claims a report was sent or a router blocker was absent. Existing immediate telephone guidance stays visible throughout. R201 fictional DRAFT/seating and R214 reviewed-language obligations remain; no automatic translation or unreviewed locale fallback is authorized.

Standalone SafetyFrame clarification: when it must supply its own standing banner, use a native-help variant of SafetyLine. Its native anchor requires no router context. Existing in-router elevated guidance may retain the TanStack Link. This prevents a standalone default-error render from failing through useRouter while keeping the production permanent anchor enhanced by the actual router.

2. Literal first witness and isolation
Use three ordinary selected test files, with the two production-entry files run separately in fresh normal Vitest processes. They remain atoms of existing F01/F02 controls, not additional policy cases. No broad resetModules, module alias, fake RouterProvider, duplicated React instance, new production mount export, or synthetic copied main.

A. FrontDoor.production-mount.test.tsx: exactly one production-entry test in its process. Load actual index.html as raw text; install its body in the fictional jsdom document, retaining production markup, and remove the module script only to make the actual dynamic import the single controlled startup. Install closed fetch fixtures, request ledger, real createRoot delegation and observations first. Observe the actual static header/anchor. If absent on unchanged main, record that as a failed product requirement and continue collecting with soft/deferred assertions; do not manufacture the expected banner. If present, focus that real native help node before startup. Only then await import('./main').

Observe ReactDOM's actual default object's createRoot by saving the original function and installing a spy that calls it with the same arguments, records the returned REAL root/container, and returns that same root. main has no mount export and the witness does not import one. Main still runs its actual createRoot, StrictMode and production RouterProvider. All React/ReactDOM/SafetyLine/router consumers use one ordinary module graph. Assert exactly one createRoot invocation and its real root; initial static protection, permanent node identity/focus, one standing banner after mount, and actual help activation/rendering. Record real effect/request activity rather than replacing mount with a witness wrapper. Actual index's missing markup on unchanged main is a behavioral red; a dependency/import/setup exception is a separate setup failure, never intended red.

B. FrontDoor.production-error.test.tsx: one test in a separate fresh process. Install actual HTML/request/createRoot fixtures as above. Dynamically import the actual './router' BEFORE main; save router.routeTree.options.component and call router.routeTree.update({component: a test component that throws the fixed fictional Error('FD1 root-render witness')}). BaseRoute.update literally Object.assigns options. Then dynamically import actual './main'; it receives that same cached production router, not another graph. This throws from the real root-route component and traverses its actual error boundary/default Stranded path. Assert the actual production error heading, permanent external banner identity and exactly one standing banner. The exception is deliberate route failure, not fake root failure. In finally, unmount the retained real root inside act, then restore the exact saved component through routeTree.update. Record only the expected controlled route error in the error ledger; other errors fail.

C. FrontDoor.test.tsx / existing a11y file: ordinary memory-history component cases using the existing production router and actual options, with testing-library cleanup per scenario. Keep production not-found, production child/root-error, and standalone error assertions distinct. For standalone error, render the actual router.options.defaultErrorComponent (already exists on main) outside external presence/context, with fictional Error props; no missing Stranded export. Its fallback must emit one native standing banner without RouterProvider. Preserve and explicitly replace the old a11y351–370 failure-subtree ownership assertion, rather than deleting failure coverage. Existing component response/posture/deflection cases continue here; they do not masquerade as new main imports. A cached main import cannot prove a second production mount.

For every production-entry finally: unmount the actual retained root under act BEFORE replacing document markup, await fixture promises/abort notifications, disconnect witness observers, verify unexpected requests/errors, restore route options and createRoot/fetch/error spies, then restore history/document. Product effect cleanup removes the enhancement and existing posture subscriptions. Fixture pending requests are explicitly settled or aborted; unresolved fixture work fails cleanup. Separate fresh processes supply entry isolation without duplicate React caused by module-reset tricks.

3. Requests and StrictMode
Closed map, exact method/path and no prefix catch-all: GET /api/intake/safety-posture for /; POST /api/reports only on the deliberate single submit, with the actual fictional reporter/content request shape; POST /api/reports/<the fixture's returned report_id>/deflection-rendered only after non-null-ID emergency deflection. The queued null-ID deflection has zero seal requests. /emergency-help and not-found/error rendering require no fetch of their own.

For the deliberate /console atom use no card query, no action, and a valid fictional signed-in seat reply. Admit only GET /api/console/session/whoami, /api/console/send-posture, /api/console/queue, /api/console/escalations, /api/console/quarantine, /api/console/dispatch. Return the existing complete calm body contracts, using fictional seat data. SessionRead waits until whoami resolves before guarded children mount; Storm and ThisSeat are unconditional. No login/freeze/resolve/readmit/dispatch-action/card/ledger/late-response request is authorized by this fixture. Actual reads are traced to useSeat100–126, ThisSeat525–551, Storm202 onward and the imported siblings' read effects; incidental action-call snippets displayed while locating those effects are excluded from the evidence map.

Every fetch invocation is logged before matching, including method, normalized exact pathname/query, signal, sequence, settlement and abort observation. Unexpected calls enter a permanent assertion-visible list and reject; application catch cannot erase them. No real socket is opened. For a request held across departure, preserve both initial AbortController.signal and event history. ReportPage's existing initial posture effect has an active guard and cleanup abort; console effects use live flags and do not all supply AbortSignals. Assert those distinctions rather than asserting every request is aborted. StrictMode can initiate/replay reads: use explicit replay-aware request slots, retain all initiations and cleanup signals, and assert accepted active replies versus ignored retired replies. Do not assume exactly one initial fetch or invent an exact replay count from this static inspection. A single deliberate submit is event initiated, not an effect replay; its request count is one. Deflection's existing sealed ref keeps a non-null-ID seal once per mounted episode, including effect replay; a genuine new mount is a separate episode.

The old 'preserve departure/abort guard' wording applies ONLY to the initial posture effect. submit currently has no departure/abort guard. Add a bounded ReportPage proposal: submission attempt generation plus mounted/live guard, and an AbortController owned by that active submission; unmount invalidates the generation and aborts the client fetch. Late submit replies cannot update elevation/result/focus after departure. Abort is not evidence of server cancellation or non-receipt, and must not be presented as that fact. No abort branch may claim 'not received' solely from abort. Retain the returned-true elevation latch, late-false posture protection, observable completion identity, result live-region focus and deflection-heading focus from the original addendum. This is an explicit new proposal within ReportPage, not an assertion that main already implements it.

4. Source identities and limits
Fixed main remains f05c1bc6be77437b03643cf3e9b7aac83a8eb36b. Retain original verified source manifest: main326/dd37d6b7c1f4ee6dd7ee869afb772984d365d0cf3744f7f82d18e2991a348129; router4648/26dae1ab07c335bef0a54aae0deec57d74a6ef56f26dad4625a2966138f6ff3d; SafetyLine766/8a8ad2f2b62f504bd3ebe1d570de3d46c6bb4a310d1ea7713281c05543ccfa17; EmergencyHelp745/603462b0eaec7488b0b455c66a881ad7806979dfca0e5d3435aa66dd2f033d41; ReportPage8878/4e7012b1d368474ae382bfda8479bac7535230438bf59b5a4e1a1e7436e78c51; index327/8a0d2b445a0d2fdc913182177e01c7638f58c5be49e3bfc500ec71682618e8c7; a11y29418/14568d2d4d6d0fb9b3bcc8108d8e4a06eb61beb3c208327ca9bd10803fcb25ae; ConsoleShell47919/b75f2ca3972c514a9265f082011d8e38c6b19571526fc44b3c008df2484aa03a; Storm11280/9725f333c8b0accff71accbcaeae3675a446cd80a34ce3554f8cecdc641b0cf9. Read-only sibling read projections: Escalations24739/46c55d85ae9fb0428b7ec4046a4357631ecede1b0cc1d0df2606cd39980548b8; Quarantine24625/25f0d355fc31cd47f57f92ced385439c24c3e3a399e22f61aeb97faa0ae50df8; Dispatch33197/52d40f242383fcd645a706d27f5eed5bb0c2b3f42e0d0f78310962143b3089b9.

Installed identities under W/web/node_modules/@tanstack, bytes/SHA256: react-router/package.json3464/abac3b033f0be5f97fe69662b2f1d720e5d7afbc702b30de39392641ad13c455; router-core/package.json5857/d2f30d8770b5379495f2fa66d6151a27ba5c4d3e459e73a287d18c9800e7e55a; react-router/dist/esm/router.js872/71af7aa58138ab0de1ffe71a478ac819434d273a692183d808d6fca9e1da3ea8; RouterProvider.js1431/5faab8d24409cbb8b2916208a071c6fc4925091884d1229cf0f56b3fa3654def; Transitioner.js3054/e7670cf7b69748e141f45ed8c2f99e675221b535068b2e4545ffb59f576662f5; Match.js12912/92bc5714719a993935906f012f4316111edefc33a4304243cf54d59916d0ee6b; link.js17645/1902f5ef7f03448ca6c529316e52b4242f5b72ce5dbf4226955eef965a4e0ab3. router-core/dist/esm/router.js48182/7ac0d92fafac06f37b4f3ce533fd1119e2aa4a6d420121b8529407e539b57e4f; router.d.ts37967/6aafbd49c727b16918240dd6b766058675011ab4fd74d2d0733cd372104f49d4; route.js2853/bed7dac657b261d7108cf3d9ea086e9e612bd2901b392897e23111dea1fb1c86; RouterProvider.d.ts1483/1993bb31a003e8b913ee4dbbc861bf946de37317e69a3efa662f8c8f34cd49ac. Exact executable API projections only; no imported/executed dependencies, package sweep or settings/environment-value read. Index exports were used solely to resolve these files; unrelated type lines displayed are excluded.

Portable config stays exactly cacheDir '.cache/vitest', web/.gitignore '.cache/vitest/', envDir:false, css.postcss:{plugins:[]}, incumbent React/jsdom/CSS, direct normal Vitest --configLoader native. F owns entry qualification; no repeated bootstrap or cache mutation. Candidate ed40 unchanged. This is a source-bound plan, not a measured browser/AT/floor or runtime verdict. Next ready act: different B/root checks this literal correction, then an independently assigned maker freezes the ordinary selected frontend witnesses. I now continue only the finite queue retained-cohort correction.

---

## Finite queue appendix — retained real-path cohorts

**Status:** maker correction for different B/root review. Supersedes only the original successor §7.3 construction and corresponding preparation clauses in F10/F11/F12/F19/F22. The original successor, four-cure report and interim verdict remain unchanged. The four accepted specification cures retain their process ordering, canonical keys, mutation obligations and transparent observer.

### Q1. Correct source basis

At fixed main `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`:

- `packages/spine/intake/damper.py`: 78102 bytes, SHA256 `27ccc8febd7da386d3a5915c40009f9c81243988927bc394c6cd2f7de51f9a7a`.
- `packages/spine/intake/worker.py`: 13178 bytes, SHA256 `d9e504c85decadd2af58825673c0deea66c1a9a0bb5f03bd3fda9571cab9be4c`.

The complete actual `submit_report739–903` was reread. Lines796–807 drain existing overflow when `cap - landed > 0`, before evaluating and enqueuing the arriving report. `window_counts548–576` reads landed reports for the channel/window, but its backlog pressure is **tenant-wide**, bounded at cap and without an age filter. `headroom726–736` uses landed count only. Worker132–188 uses the real advisory try-lock and real drain path.

Consequently:

1. Waiting after O but before E can drain O on E’s arrival.
2. Filling a second channel after creating a first channel’s tenant backlog can queue those supposed admission-window fillers.
3. Queue pressure cannot substitute for zero admission headroom during preparation.

The unsuccessful `packages/spine/damper.py` locator was an absent-path error, not a harness refusal. It yielded no source content and was not retried. Only the corrected admitted path contributes evidence.

### Q2. Exact settings proposal

For retained-cohort cases **F10, F11, F12, F19 and F22**, use:

| Setting | Exact value |
|---|---:|
| Admission cap, per tenant/channel window | 20 |
| Admission window throughout preparation and exercise | 60 seconds |
| Previously proposed scaled overdue bound | 2 seconds |
| Maximum complete preparation interval | 30 seconds |
| Real aging wait after the final cohort enqueue commits | At least 60.4 seconds |
| Whole cohort-case envelope, including preparation/wait/commands | 240 seconds |
| Child ready/individual-command deadline | Existing 10 seconds |
| Worker `MAX_ROWS_PER_CHANNEL` | 1 |
| Arrival `_DRAIN_BATCH` in F12/F19 | 1 |

These are **explicit proposed witness settings**, awaiting root’s registration. The 60-second admission window is the incumbent production value; retaining it avoids racing a two-second preparation window. The scaled two-second overdue bound remains an exercise setting. PS16’s600/86400 values, production floors and R212 remain unchanged. Flood cases’ separately frozen settings and bounds are unchanged.

The240-second envelope replaces the earlier60-second cohort envelope for these cases because it now includes a30-second maximum preparation interval,60.4-second wait and up to twelve10-second command slots. It is a witness deadline, not a user-facing latency promise.

Do not switch admission settings mid-case, patch clocks, backdate reports/overflow, manufacture queue rows or replace intake/selection. Source maker and witness must receive the same frozen settings; every process records them.

### Q3. Complete construction and release qualification

Use the previously scoped owned fictional fixture and real paths.

1. Start with empty relevant queue/admission/content-key state, qualified sessions and no independent drainer. Establish the exact tenant/channel scope manifest first.
2. **Before creating any overflow row, fill all participating scopes.** For every selected tenant/channel, make20 distinct, valid, unverified normal submissions through real `submit_report`. Require20 actual `admitted` results and20 corresponding committed report records for that scope. Fill all channels of a tenant before any of its overflow cohorts.
3. Begin the30-second preparation interval before the first filler submission. Complete every filler and cohort enqueue within that interval.
4. Through real `submit_report`, enqueue the entire ordered cohort while all filler reports remain inside the60-second window. Enqueue all O rows before all E rows; use the prescribed actual priority-classifying fictional texts. Require every cohort result to be `overflowed`, with its returned ID retained.
5. The observer must show **zero nonempty queue selections during preparation**. Empty claim attempts made by early filler arrivals are allowed and retained; they are not row claims or phase advances.
6. Take a fresh committed snapshot: exact returned IDs all remain active, no extra cohort rows, correct tenant/channel, actual priority, strictly ordered enqueue times, and eligibility. `not_before` must be absent or already eligible. No filler has expired and no queued row has been admitted/quarantined/deleted.
7. Only after the complete snapshot, perform the real monotonic wait of at least60.4 seconds measured from the final enqueue’s committed completion. No arriving submission occurs during this wait.
8. Immediately before child release, obtain a **fresh transaction snapshot**. Confirm all cohort IDs still present, exact lanes/order, strict overdue eligibility using actual DB time and the registered bound, and landed count zero/headroom20 for each selected scope. Confirm the original filler records still exist; their age merely removes them from the current window.
9. Release the continuing children in the already frozen order. The established selection/transaction observer and independent post-commit DB checks remain controlling.

A time tie, unexpected priority, deferred row, lost row, preparation expiry, positive landed count, unexpected drainer/claim, missing ownership/session proof or missed deadline is **FIXTURE_PREPARATION_FAILED**. Preserve receipts and stop that exercise visibly. Do not refill, re-age, splice replacement rows or count this as an intended fairness red. A selection mismatch after a qualified release is a product/witness observation and remains eligible for the existing intended-red verdict.

The wait makes E overdue too. That is lawful for this fixture: O remains strictly older and therefore the overdue minimum, while E retains tripwire law priority. Neither expectation depends on E being young.

### Q4. Exact case allocations

**F10 and F11:** each case has one selected tenant/channel,20 admitted fillers, six normal O rows followed by six tripwire E rows. Exact overflow cohort size12. Retain the existing three continuing processes, four rounds and sequential P0→P1→P2 release order:

- Round1: O1/O2/O3.
- Round2: E1/E2/E3.
- Round3: O4/O5/O6.
- Round4: E4/E5/E6.

One real worker claim per released command; total twelve claims, within initial headroom20. F10 uses web; F11 uses SMS. No arrival is used between release commands.

**F12A:** one tenant/web scope;20 fillers and24 O +24 E, total48 overflow rows. Retain the four previously specified commands and canonical/uppercase tenant spellings. `_DRAIN_BATCH=1` and worker bound1 apply. Expected selected rows remain O1, E1, O2, E2. The two arrival commands each enqueue their separately identified new arriving report after their one opportunistic claim: these IDs are outside the original48-row manifest. Expected final overflow count46; exactly four new admitted records derive from selected cohort rows.

**F12B:** three actual namespaces—T/web, T/SMS and U/web—each with20 fillers and24 O +24 E. Total60 filler records and144 initial overflow rows; these additional namespaces have the sole purpose of proving actual tenant/channel phase independence. Fill all three before creating any overflow. Retain the four real-arrival commands: T/web O1, T/SMS O1, U/web O1, then uppercase-T/web E1. Each arrival is bounded to one claim and its own incoming report must be separately identified and `overflowed`. Each namespace ends with48 overflow rows: selected cohort rows are replaced by the independently identified arriving rows. Exactly four cohort-derived records are newly admitted.

This is an explicit count allocation for the existing F12B scope atom, not a new case or hidden reserved tree.

**F22N, F22L and F22T:** each remains a separate existing lane atom with its own owned fixture. Each has20 fillers and four overflow rows. First enqueue the intended oldest lane, then the other two lane representatives, then a later tripwire row. Thus:

- N: normalN1, LEPL1, tripwireT1, later tripwireE1.
- L: LEPL1, normalN1, tripwireT1, later tripwireE1.
- T: tripwireT1, normalN1, LEPL1, later tripwireE1.

After qualification, the initial overdue claim must select N1/L1/T1 respectively. The next law claim selects T1 in N/L and E1 in T. Both are real bounded drain commands. These preserve the explicit three-lane omission controls and later tripwire-priority controls; all four becoming overdue does not change either expectation.

### Q5. F19 holder, targets and counts

Use one tenant with web and SMS, **20 fillers per channel prepared first**, then six normal O and six tripwire E per channel. Initial total:40 committed filler records and24 overflow rows.

Both P0/P1 real arrivals use `_DRAIN_BATCH=1`; both worker passes use `MAX_ROWS_PER_CHANNEL=1`. No other channel participates.

1. **P1 preclaim:** real web arrival claims webO1 and enqueues its distinct incoming rowA1. P1’s web phase becomes law.
2. **P0 holder:** a fresh continuing process makes its real web arrival and pauses immediately after the successful actual blocking advisory lock, before headroom/claim execution. It has selected no row at the pause.
3. **P1 contention beat:** uppercase-alias tenant; actual SMS try-lock succeeds and selects SMSO1. Actual web try-lock returns false while P0 holds it: no web row selection or web phase advance.
4. **Release P0:** its real arrival selects webO2, bounded to one row, then enqueues its distinct incoming rowA0. Its observed claim and outer transaction completion remain separate facts.
5. **P1 recovery beat:** actual SMS law selection chooses SMSE1; actual recovered web law selection chooses webE1.

Expected complete selected sequence by commanded operation: webO1; SMSO1; webO2; SMSE1 and webE1. Total **five cohort rows**, web3/SMS2. Neither incoming arrival may be admitted directly; both are overflowed and retained with separate IDs. Tenant-wide backlog remains at least20 during both admission decisions.

After successful outer commits, expected overflow counts are web11 and SMS10, total21. Five cohort-derived report/card/staging results are added; A0/A1 remain queued. Current admission headroom is web17/SMS18. All other original cohort IDs and original filler records remain preserved.

The canonical advisory-key correction, scope-map correction, actual lock receipts and existing fixture hash-collision check remain required. A failed try-lock is a positive contention observation, not a missing command or phase advance. Memory phase changes still represent observed nonempty claims—not committed global progress, rollback synchronization or a durable multiprocess turn. FD1b remains owed under R212.

### Final boundaries and next act

No file write, import, runtime, test, DB/container/browser/provider/network/Git mutation or new agent occurred. No guard refusal occurred. No measured latency/fairness/AT claim is made. Cost remains paused; Q33/Q35/worker219 and every private/held-source boundary remain intact.

Next ready act: root preserves this whole final and registers any accepted fixture values; different B/root checks the retained-cohort appendix and web bindings. Independent witness/source-maker dispatch follows that review. **STOP.**