# FD1 — literal web binding recheck

## 1. Verdict

**READY TO AUTHOR the bounded independent web witnesses. FD-W1 and FD-W2 are cured at specification level.**

This accepts the corrected plan’s concrete interfaces and observations. It does not establish runtime setup, intended-red results, implementation correctness, instrument acceptance, browser/assistive-technology behavior, or whole FD1 acceptance.

The queue appendix receives a separate verdict.

## 2. Exact basis

Read the complete controlling recheck brief:

```text
P/briefs/CODEX-FD1-WEB-LITERAL-BINDING-RECHECK-2026-10-02.md
3,185 bytes
SHA256 727c5d3f548852324493eb29bc0cc67c6630d2014b4d262a07958648f1aa5f4b
```

Authenticated and read the corrected web section, lines1–47, in:

```text
P/investigations/CODEX-FD1-WEB-BINDINGS-AND-RETAINED-COHORT-CORRECTION-2026-10-02.md
27,958 bytes
SHA256 cc5d8472baafa2f43e99e38762c6da5ea0536bbd09a4981bb19f51a23548b70e
```

It composes with the unchanged 15,734-byte design addendum and my preserved 19,041-byte refusal. Product basis remains fixed main:

```text
f05c1bc6be77437b03643cf3e9b7aac83a8eb36b
```

Clock: **2026-10-02 13:53:37–14:00:37 UTC**.

Requested: **GPT-6.1 Sol High**. Served-model/effort telemetry was unavailable.

## 3. FD-W1 — closed by the literal correction

Candidate lines6–18 preserve the native header and anchor while adding enhancement through the actual TanStack router.

The corrected contract now provides:

- Native behavior before readiness, during failed startup, and for modified or alternate-context activation.
- Ordinary client navigation only after checking current router state and rendered DOM.
- The same anchor, destination, accessible name and focused-node identity.
- No `reloadDocument` or `ignoreBlocker` shortcut.
- A pending-attempt identity and native retry on the same anchor.
- Success only after the help location, resolved location, successful match, idle state and actual marked help main agree.
- No success inferred solely from promise fulfillment or `onResolved`.
- Cleanup of listeners, subscriptions, observation and late callbacks.

This preserves the loaded `/emergency-help` route when a document request would fail. The pending/unconfirmed copy expressly acknowledges possible loss of unsaved text on native retry.

The proposed `data-emergency-help` attribute is a bounded observation seam on the existing `EmergencyHelp` main. It is not a second route implementation.

### Installed API evidence

The admitted installed implementation supports these distinctions:

| API fact | Verified source |
|---|---|
| React Router extends the actual `RouterCore` | `react-router/dist/esm/router.js:18–21` |
| Provider supplies the actual router context | `RouterProvider.js:12–42` |
| Subscribers return an unsubscribe operation | `router-core/dist/esm/router.js:146–159` |
| A later commit can resolve an earlier commit promise | `router.js:394–398` |
| Ordinary `navigate` delegates to client location construction; document navigation is a separate branch | `router.js:459–500` |
| `onResolved` is emitted before idle/resolved-location updates | `Transitioner.js:82–92` |
| `onRendered` comes from a layout effect observing resolved location | `Match.js:110–123` |
| The installed Link distinguishes ordinary versus modified/targeted activation | `link.js:286–308` |

The candidate’s combined state-and-DOM predicate is therefore materially stronger than a fulfilled-promise oracle.

The polite status wording remains **DRAFT** under R201/R214. Plan approval does not seat that wording or authorize an unreviewed translation. No unresolved new policy choice is created.

## 4. FD-W2 — closed by the literal correction

Candidate lines20–40 supply an existing-source-compatible first witness and explicit isolation.

### Production mounting

The two production-entry files run separately in fresh normal Vitest processes. Each intentionally imports `main.tsx` after installing the actual document and finite request fixture.

The createRoot observation delegates to the original function, retains its real returned root, and returns that same root. The witness consequently observes actual main, StrictMode and RouterProvider without a copied mounting wrapper.

On unchanged product, absent static protection is collected as a failed behavioral requirement. No new context, frame or mount export is statically imported. Import/setup exceptions remain setup failures.

### Actual root error

The error file modifies the actual router’s root component through its existing `routeTree.update`, then imports main in that same module graph. The actual installed `BaseRoute.update` performs `Object.assign(this.options, options)` at `router-core/dist/esm/route.js:58–60`.

The installed match implementation selects the route/default error component and wraps the actual rendered component in its catch boundary at `react-router/dist/esm/Match.js:69–108`.

This is a concrete real-route failure path, not an ordinary not-found page presented as a root-error witness. The retained root is unmounted before restoring the exact saved route component.

### Cleanup and module identity

The corrected sequence requires:

1. Unmount the retained real root under `act`.
2. Settle or observe aborts of fixture work.
3. Disconnect witness observers.
4. Verify permanent unexpected-request/error ledgers.
5. Restore route options and spies.
6. Restore history and document.

Fresh processes replace broad module-reset tricks. A cached main import is expressly excluded as proof of another production mount.

Standalone fallback uses the actual existing default error component. Its native-help variant avoids an unsupported router-context dependency. Memory-history cases remain separate from production-entry evidence.

## 5. Exact selected-case boundary

The phrase “FrontDoor.test.tsx / existing a11y file” must be read under this controlling selection:

- `FrontDoor.production-mount.test.tsx`: its one production-entry case, in its own process.
- `FrontDoor.production-error.test.tsx`: its one production-entry case, in a different process.
- `FrontDoor.test.tsx`: bounded component cases.
- In the incumbent `a11y.test.tsx`, run **only the explicitly named replacement** of:

```text
the FAILURE paths — never rendered by any test until now
the stranded page carries the line IN ITS OWN SUBTREE
```

All other incumbent a11y bytes remain retained. The source/capture freeze must prove that the chosen selector reaches the replacement and selects no other historical cases. This does not authorize running the whole incumbent a11y suite.

The replacement must preserve the stronger distinctions already specified: production not-found, actual production root error, and standalone error ownership. It remains subject to the instrument ceremony; approval of this plan does not itself retire or accept an instrument.

## 6. Requests and response cleanup

The corrected finite request map includes the actual applicable posture, deliberate report submission, conditional deflection seal, and six console reads. Unexpected calls are logged before matching and remain assertion-visible even if application code catches their rejection.

The contract correctly distinguishes:

- StrictMode read initiation from accepted active replies.
- Retired posture replies from live replies.
- Console live flags from actual AbortSignals.
- Event-initiated submission from effect replay.
- One seal per mounted deflection episode from a genuine new episode.
- Client abort from server cancellation or nonreceipt.

Candidate line40 expressly proposes new submission generation/live/abort cleanup. It no longer misrepresents the incumbent posture cleanup as protection already present for submissions. Late submission replies cannot update result, elevation or focus after departure.

The earlier response latch, repeated-completion, live-region, redirect-focus and immediate standing protections remain intact.

Exact fixture bodies, replay slots and selectors can now be frozen in ordinary witness source and reviewed before runtime. No further prose design round is required merely to specify every test line.

## 7. Source identity correction

Candidate line45’s historical `RouterProvider.d.ts` cell is **rejected as incorrect**.

The exact admitted file is:

```text
W/web/node_modules/@tanstack/react-router/dist/esm/RouterProvider.d.ts
1,736 bytes
SHA256 9e2013a8934317fb8ca09d82e114b3475fd7268e52c13897b645633cab34329e
```

The candidate’s **1,483-byte / `1993bb31…`** cell must not be used as its identity.

The executable provider identity matches:

```text
RouterProvider.js
1,431 bytes
SHA256 5faab8d24409cbb8b2916208a071c6fc4925091884d1229cf0f56b3fa3654def
```

The other ten named installed identities in the candidate manifest matched my byte/hash checks. Relevant executable functions were read; hashes are not whole-file reading claims. The corrected declaration cell does not change the supported executable findings above.

## 8. Remaining limits and next act

Portable entry remains the previously reviewed:

```text
cacheDir: '.cache/vitest'
web/.gitignore: .cache/vitest/
envDir: false
css.postcss: { plugins: [] }
```

Retain actual React/jsdom/CSS behavior and normal native configuration loading. No shared dependency-cache mutation or bypass is selected.

**Next ready act:** assign the different witness maker to author and freeze this bounded source/capture. Independently review that source and its selected entry before the unchanged-product run. Setup failure cannot substitute for behavioral red.

Native loading, actual request/focus behavior, controlled root-error behavior and cleanup remain unexecuted. Browser/assistive-technology evidence, later floor/map/binding work, queue acceptance, clone/CI and landing remain separately owed.

No code, file, import, test, database, browser, container, network, provider or Git action occurred. Public source was read inertly and displayed with bounded redaction. All holds remain. **STOP.**