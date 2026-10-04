# FD1 remaining observations: finite continuation proposal

2026-10-04. T2 fictional frontend apparatus, off activation cliff. Proposal only under the 3246-byte brief SHA256 f874db1a2336bffe1172ed66e1aeadab2342af072d8bb60ee785f82a175212bd. Different checker/root must review any implementation and dispatch. No runtime, source correction, new attempt directory or Git action is performed by this proposal.

## Concrete observation path

R2 is frozen at b12d2e3dcdd5708e3973bdc100c0f7a8c6ab95e5. The unavailable case stopped before keyboard/help after an optional performance.timeOrigin read failed. Delayed tab creation reported “Timed out waiting for tab 749872843 to navigate to http://127.0.0.1:55443/.” Neither establishes product failure.

The delayed page existed. The documented Chrome browser.tabs.get("749872843") returned that same owned tab; url(), playwright.domSnapshot(), playwright.locator('#fd1-observations').textContent({timeoutMs:1000}) and dev.logs({limit:20}) succeeded while its module was held. Its observer-start recorded the original document/header/three anchors attached, one banner, root not rendered and BODY focus. The server separately retained entry-wait. R2 then retired that page without release or keyboard actions; its incomplete result stays unchanged.

For a newly authorized attempt, use the already documented createBrowserTab and known-tab binding. A successful create supplies the tab ID. If its navigation wait times out and reports the exact newly owned tab ID, preserve the original error and immediately select that SAME ID:

```js
var pending = await browser.tabs.get(ownedTabId);
nodeRepl.write({
  tab: pending.id,
  url: await pending.url(),
  dom: await pending.playwright.domSnapshot(),
  traceText: await pending.playwright.locator('#fd1-observations').textContent({timeoutMs:1000}),
  console: await pending.dev.logs({limit:20})
});
```

Here browser is the documented Chrome selection for ID "1"; ownedTabId must come from that single creation result/error, never a guess. Bind the native wrapper with documented cua.getTab(ownedTabId, {browser:"1"}) for AX/focus and pressKey(null,"Tab") / pressKey(null,"Return"). These calls do not navigate, reload or replace the document. No waitUntil option, browser-global evaluate, injected script or direct Playwright/CDP is proposed. Clock-tool timestamps and supported tab URL replace the abandoned optional epoch/path export. The qualified observer's existing documentEpoch/path remain evidence from its record.

Treat the navigation-wait error as an observation limitation that can be overcome by the demonstrated same-tab surface, rather than an automatic subject failure. Proceed only if the known owned tab has the exact local URL and the required pending DOM/observer/server prerequisites. Missing ownership/ID, mismatched URL, unavailable partial state, absent observer-start/entry-wait, trace overflow/deadline or an expired bound stops the case with the actual evidence. Do not release the entry merely to make tab creation return. No alternate tab, replay or extended clock.

## Two once-only journeys

Refresh/read supported CUA documentation BEFORE timed server work; name the Chrome session “🧭 FD1 R3 remaining observations”. This proposal creates no session.

**Unavailable:** one fresh top-level local tab serves the exact original 866-byte index and retains entry-unavailable 503. Record DOM/AX/banner/native hrefs and console. Traverse native keyboard focus through the two phone anchors to the original local help anchor, recording AX after each key; never activate either telephone link. Preserve the request prefix, then Return once on help. Inspect the actual local destination, request/status, DOM and usable guidance. Source-index delivery or presence of its help link alone cannot establish usable guidance. If scripts remain unavailable and only the standing header/empty application root renders, retain that as an observed help gap. No observer continuity claim belongs to this mode.

**Delayed:** before release, inspect the same partial tab as above, entry-wait, observer-start, empty root, unchanged hrefs and one banner. Reach original help through native Tab steps; preserve the focused baseline and full observer prefix. Send release-entry via the ORIGINAL owned server TTY without browser focus change. Export the existing observer record after actual report-main settlement. Require preserved prefix/documentEpoch, original header/help/all anchor identity and attachment throughout, one banner in every captured state, no original-reference/ancestor removal or banner insertion/removal, no focus loss from focused baseline through settlement, no fallback, and only the fictional posture GET. Retain the full record, not just selected final state.

Send block-documents through that same TTY; save a request prefix before ordinary help activation. Return once on focused original help. Require observer continuity/prefix, actual marked help main, no fallback and no document request. Then use the documented link locator click with modifiers:["ControlOrMeta"] once; retain the observer help-click/defaultPrevented:false and the native document GET/refusal. Identify any resulting NEW owned tab solely by a new ID/exact local URL through the supported browser tab inventory. Inspect/close only that new tab. A refused document is native-navigation evidence, not delivered guidance. No form submission. Stop an affected case on actual behavior/apparatus failure; keep its preceding observations.

The completed uninstrumented R2 smoke is referenced, not repeated. It already observed native keyboard help activation, rendered help main and no help document request after blocking. Extension console/AX effects and unattributed empty-destination requests remain disclosed; no clean-browser or request-origin inference.

## Smallest coherent source/custody change

Reuse run-r2/BUILD.json and run-r2/dist IN PLACE. Do not copy the staged source tree or traverse its node_modules symlink. Builder, observer, emitted HTML/assets, candidate inputs/import closure, cache/runtime pins, routes, selectors, controls and every timeout stay unchanged.

Only these future ordinary packet edits are proposed:

1. fixture_server.py: change ONLY attempt = OWN / ('run-r2/' + mode) to attempt = OWN / ('run-r3/' + mode). Keep its exclusive mkdir/open('x') behavior.
2. In that file, retain build_path = OWN / 'run-r2/BUILD.json' and asset reads from run-r2/dist. Replace build_bytes = build_path.read_bytes() with build_bytes = checked(build_path, manifest['retainedBuild']). Replace the comparison against SHA256 of current SOURCE-MANIFEST.json with build['sourceManifest'] != manifest['retainedBuild']['sourceManifestSha256']. Keep refusal on mismatch. This avoids falsely asserting that an old build used a newly changed serving manifest.
3. SOURCE-MANIFEST.json: update ONLY the fixture_server.py support pin and append a retainedBuild object with bytes:2624, sha256:427da2741d1dadb196713e7973a15009d5b8e48519f6e77352904780cf176341, sourceManifestSha256:41b202982627004ae3729b4d74425d0db6a5ca549a8a2b016d13dde78945f33b. The retained build pin seals its source/entry/output map; the new manifest binds the changed serving support. All existing fields, historical R1/R2 provenance and product/runtime/cache/observer/build pins remain exact.
4. PROTOCOL.md: append this two-mode continuation, retained-build prerequisite and literal commands; preserve the existing 24276-byte prefix. Add HANDOFF-R3.md with the precise three executable replacements, manifest delta, old/new pins, non-runtime checks and UNRUN status.

No new server/helper or route is needed. Current server IDENTITY already records current sourceManifest, buildManifest and servedIndex; retain that format to expose both authorities. New source/manifest/protocol/handback byte/hash identities are NOT yet available: they must be measured on the actual finite implementation and independently checked before dispatch. Do not substitute invented prospective digests. Builder run-r2 literals remain historical and are never invoked for this continuation.

### Frozen inputs to bind

| Input | Bytes | SHA256 |
|---|---:|---|
| fixture_server.py before change | 8404 | 13fc05e7083b643456b33feaabfc677c362c83d06509d1c292a98a21c7f27b11 |
| SOURCE-MANIFEST.json before change | 9788 | 41b202982627004ae3729b4d74425d0db6a5ca549a8a2b016d13dde78945f33b |
| PROTOCOL.md preserved prefix | 24276 | 53b20d7b9c3d46eca1e5b8b37952a55e0c649d768125c3c57658d8554481c338 |
| retained run-r2/BUILD.json | 2624 | 427da2741d1dadb196713e7973a15009d5b8e48519f6e77352904780cf176341 |
| run-r2/dist/index.html | 964 | ac8a8a3641506cd7e89bcc4227dea2bfc0cd8169039ac770443d510d30245230 |
| run-r2/dist/assets/index-BdBSVMQ3.js | 354308 | ca09c0aaa82867610ec7ab945c493ea7b5335f01171b246b7f7ab7529d860545 |
| run-r2/dist/assets/index-Ddrg0xJx.css | 16466 | d1f989959a2d231a2719509c8bff2a13c5a76201c4917e37405fad48d4d5d7bd |
| run-r2/dist/.vite/manifest.json | 185 | 5200b87ff1a05abee8be461c6c7c9a387cdeed4d5ead417d75e8b4a3fb4f5f5f |
| observer.js unchanged | 4649 | d960d6a45a77ea5c2c155ec52013baaa34d20c455c7886c9fbac33d8a089440f |

Before any server, independently bind those retained bytes to the accepted R2 record; require current product/observer/support/runtime pins, new source qualification and fresh exclusive destinations. No builder, cache walk or selected-test rerun. Python stays 3.14.3, 52448 bytes / cbf84109626aa1013bbe408fbb9590bd0f1c1548f038b2221c6b8b87de26ca43, with -I -S -B.

## Literal future commands and custody

After separate source review and root dispatch, from the exact ed40 checkout, create ONLY exchange/fd1-browser-journey-2026-10-04/run-r3 using exclusive mkdir. Existing destination is a stop; no adoption/overwrite. Then each launch uses upfront scoped escalation, login:false, tty:true, explicit ed40 workdir and yield_time_ms at most30000. Literal shell commands:

```sh
set -o noclobber
/usr/bin/env -i PATH=/opt/homebrew/bin:/usr/bin:/bin NODE_ENV=production CI=1 NO_COLOR=1 TMPDIR=/private/tmp /opt/homebrew/Cellar/python@3.14/3.14.3_1/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -I -S -B exchange/fd1-browser-journey-2026-10-04/fixture_server.py unavailable > exchange/fd1-browser-journey-2026-10-04/run-r3/SERVER-unavailable.stdout 2> exchange/fd1-browser-journey-2026-10-04/run-r3/SERVER-unavailable.stderr
```

```sh
set -o noclobber
/usr/bin/env -i PATH=/opt/homebrew/bin:/usr/bin:/bin NODE_ENV=production CI=1 NO_COLOR=1 TMPDIR=/private/tmp /opt/homebrew/Cellar/python@3.14/3.14.3_1/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -I -S -B exchange/fd1-browser-journey-2026-10-04/fixture_server.py delayed > exchange/fd1-browser-journey-2026-10-04/run-r3/SERVER-delayed.stdout 2> exchange/fd1-browser-journey-2026-10-04/run-r3/SERVER-delayed.stderr
```

Exact listener check before/between/after modes: /usr/sbin/lsof -nP -iTCP:55443 -sTCP:LISTEN; retain output/exit, require no listener. No ps/PID guessing/adoption. Record clock before launch; ready:true within30s, every tool wait at most30s. The entry wait180s, observer300000ms/20ms/2000events, server600s, socket10s and serve poll0.1s are unchanged. Immediate same-tab recovery and focus baseline/release must fit the ORIGINAL running deadlines. Do not reset or lengthen them.

Controls use tools.write_stdin on the original returned session_id with exact newline-terminated {"command":"release-entry"}, {"command":"block-documents"} or {"command":"stop"}. Close only owned tabs; stop original server once and observe that same handle to terminal, retaining server-retired and exact port absence before the next mode. On observed budget expiry Ctrl-C only that owned handle; unresolved retirement stays owed. Any guard refusal stops verbatim; no alternate invocation.

Fresh outputs: run-r3/unavailable/{IDENTITY.json,REQUESTS.jsonl}, run-r3/delayed/{IDENTITY.json,REQUESTS.jsonl}, the four named SERVER captures, and ordinary run-r3/{UNAVAILABLE-OBSERVATIONS.json,DELAYED-OBSERVATIONS.json,RESULT.json,EVIDENCE-MANIFEST.json}. Store immutable trace/request cuts as named ordinary files under each corresponding case directory; retain every original CUA call/error, clock/tab/URL, console/DOM/AX/focus observation and tool terminal receipt. Screenshot evidence uses documented screenshot/tool image and any returned artifact reference; otherwise disclose tool-surface-only retention. No invented export API.

Pin all new regular evidence files and original source/retained R2 references. Inspect raw evidence before an ordinary local evidence commit containing only newly authorized packet source changes and run-r3 captures, with normal hooks/signing, no push or acceptance claim. Preserve every R1/R2 byte and original commit, including R2 smoke (16819 bytes / a4f7e39ba62c7c04fdf5c443398de95a2e26843f6b62282ec96ae8b0fe6f65a1) and R2 RESULT (4905 bytes / d68efd47b241349f79a4575426eaff0038c7fa14f7e584bf42033bba52f3925f).

The supported same-tab continuation is established by R2's actual partial read. Its keyboard/focus/bootstrap/help/modified observations remain UNRUN. This report grants no execution or acceptance. Existing holds, including unanswered Q47, remain.
