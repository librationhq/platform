# FD1 normal frontend witness entry

**Verdict: the normal one-file Vitest entry and compatible local cache are identified. The unchanged configuration is not ready for the bounded run because it permits dotenv/PostCSS discovery and writes through a shared `node_modules` link. Ordinary candidate configuration changes below resolve those known boundaries at source scope. Runtime compatibility remains unproved.**

T0, off cliff, read-only. Requested GPT-6.1 Sol High; no serving-telemetry claim. No files changed, processes run, dependencies installed, network accessed or held sources opened. Q35’s GS1 write remains stopped; this assignment does not substitute for it.

## 1. Source and import findings

Product evidence came from fixed main **f05c1bc6be77437b03643cf3e9b7aac83a8eb36b**, using exact admitted paths.

- `web/vitest.config.ts` selects React, jsdom and `src/**/*.test.tsx`; it processes the console CSS named in that configuration. It has no setup file, fetch/socket guard, dotenv suppression or explicit cache location.
- The separate `web/vite.config.ts` contains the development API proxy. The selected Vitest configuration does not import or merge that file.
- The planned witness can import the actual TS router and use the incumbent `at()` memory-history/render seam. It must not import `main.tsx`, which mounts the application at module evaluation.
- Router import transitively includes console modules. The inspected first-party imports, module declarations and startup projections did not reach the excluded Python router, private sources or services. Network operations found in that closure occur in component effects or event handlers.
- Mounting `/` calls `/api/intake/safety-posture`; submission calls `/api/reports`. The deflection POST is conditional on the separate deflection component being mounted. The planned non-emergency W3/W3b responses avoid that branch.
- The three imported CSS files contain no `@import` or `url()` resource references.

The console closure inspection is a **startup/import-boundary inspection**, not a fresh complete behavioral review of every console function.

The required errata sections and original W3 were read. R196 and R212 resolve the historical forks. Focus loss during root replacement, paint gaps, real browser behavior, assistive-technology tasks, word seating and the named floors remain owed at their proper triggers. jsdom cannot establish those results.

## 2. Existing cache and interpreter

Existing Node locator:

`/opt/homebrew/bin/node`

Resolved executable:

`/opt/homebrew/Cellar/node/26.0.0/bin/node`

SHA256: `08dad0581f00a0cabf4d49ec92ca1f25fdfd01c2c18fa8e92b35f04d4c24c164`

This is path/byte metadata; no version or import command was run.

W’s `web/package.json` and `package-lock.json` match fixed main exactly. All **167 installed lock records** match their main-lock version, resolution and integrity fields. The 23 absent dependency entries are optional bindings for other operating systems/architectures. The installed Darwin ARM64 Rolldown and Lightning CSS bindings match the lock.

Installed versions include Vitest **4.1.10**, Vite **8.2.0**, React **19.2.8**, plugin-react **5.2.0**, jsdom **30.0.1** and TypeScript **5.9.3**. The Node locator’s version designation fits their declared engine ranges. This establishes cache compatibility from metadata, not successful native loading or complete package-byte attestation.

Root reports ed40 is clean detached main with no `web/node_modules`. A future ordinary link to W’s cache is compatible with these findings, provided **all generated files remain candidate-owned**. No link was created.

## 3. Actual runner boundaries and smallest corrections

### Environment/config discovery

Vite’s complete `loadEnv` path reads `.env`, `.env.local`, `.env.test` and `.env.test.local` when present. A clean child environment alone does not suppress those reads.

**Supported correction: top-level `envDir: false`.** This produces an empty env-file list. `envFile: false` is deprecated; no supported `--envDir` CLI option was found.

CSS processing otherwise invokes PostCSS configuration discovery. **`css.postcss: { plugins: [] }`** selects its inline branch and suppresses that search.

The installed React factory defaults to **`babelrc: false` and `configFile: false`**. The incumbent `react()` supplies no Babel overrides. With Vitest’s HMR disabled, its default configuration can skip Babel; no additional Babel discovery correction is established.

### Cache custody

Vite’s default cache directory is under `node_modules`; Vitest derives its cache/results location from Vite’s normalized cache directory.

**Use top-level absolute `cacheDir`.** `test.cache.dir` is deprecated and unnecessary.

Separately, Vite’s default bundled config loader writes temporary modules into `node_modules/.vite-temp`. Changing `cacheDir` does not relocate that write.

**Use the normal supported `--configLoader native` option.** Vitest passes it to Vite, whose native branch directly imports the explicit configuration. Native loading of this TS configuration on the identified Node remains a bounded runtime uncertainty; it has not been tested.

### Listening sockets

For this non-UI, non-API-port, non-watch selection:

- Vitest resolves its API server to middleware mode.
- Its plugin sets HMR and WebSockets false.
- Vite creates no HTTP server in middleware mode.
- The WebSocket-disabled branch supplies inert methods.
- `createVitest` calls `server.listen()` only when an API port is configured.

Thus the inspected normal path **does not require an HTTP/WebSocket listener**. Local worker processes and IPC remain ordinary runner behavior. This is not a universal assertion that arbitrary test code cannot open sockets.

## 4. Concrete proposed entry package

These are proposed configuration additions, preserving the incumbent React/jsdom/CSS settings:

```ts
envDir: false,
cacheDir: '/Users/deepankerseth/.codex/worktrees/ed40/Libration AI Platform/exchange/fd1-web-witness-2026-10-02/cache',
css: { postcss: { plugins: [] } },
```

Proposed cwd:

`/Users/deepankerseth/.codex/worktrees/ed40/Libration AI Platform/web`

Proposed direct command, after the ordinary configuration and witness changes receive independent review:

```sh
/opt/homebrew/Cellar/node/26.0.0/bin/node \
  "/Users/deepankerseth/.codex/worktrees/ed40/Libration AI Platform/web/node_modules/vitest/vitest.mjs" \
  run src/FrontDoor.test.tsx \
  --config "/Users/deepankerseth/.codex/worktrees/ed40/Libration AI Platform/web/vitest.config.ts" \
  --configLoader native \
  --reporter=verbose \
  --pool=forks \
  --maxWorkers=1
```

Proposed literal child environment:

```text
CI=1
NODE_ENV=test
NO_COLOR=1
TMPDIR=/Users/deepankerseth/.codex/worktrees/ed40/Libration AI Platform/exchange/fd1-web-witness-2026-10-02/tmp
```

Use pipes, closed stdin and no PTY. Retain dependency checks: a missing dependency must stop the run rather than enter the installer’s interactive installation branch. Do not set installation-check bypasses.

Install the planned fetch spies before mounting. Accept only the fixture’s expected posture/report requests; record and reject unexpected URLs, then assert the unexpected-call list is empty even if application code catches a rejection. Existing fetch mocks are not a process-wide socket firewall.

Freeze witness/config/product/cache/executable identities and literal argv/environment before the run. Capture stdout, stderr, timestamps, exit/timeout and the selected-file/test inventory into fresh candidate-owned evidence. Unexpected selection, setup failure or omission must stop the finite sequence. No watch, UI, browser mode, coverage, snapshot updates, npm script or full-suite run is proposed.

## 5. Controlling source receipts

Complete current brief: **4919 bytes**, SHA256  
`3050015488c246b190089c7ea5429c5a922c6fd330b297444a96e2dbb6c7a668`

Key main identities:

| Source | SHA256 |
|---|---|
| `web/package-lock.json` | `b30a76703eeea7bfed2cfbe86d07b469f69c5982fbf2c4df32f0d558372310ad` |
| `web/vitest.config.ts` | `36673cf8fe3c717b0a81d5f828b75b9fef82276ee6c2d72d9b33872ce35f5ce2` |

Installed source files under W’s `web/node_modules`:

| Source | SHA256 |
|---|---|
| `vitest/dist/chunks/cac.DdICfEr1.js` | `9516d4611b7f7ce624d66d41de5eb67093ad6f95690d41cddc8e1ed318e0a499` |
| `vitest/dist/chunks/cli-api.BK8pd4xc.js` | `a2d629ec07fbaf58055bca9858076c6c13763042d97196272c45ccfdb727f498` |
| `vitest/dist/chunks/coverage.DM_a_rWm.js` | `e509f3cc1bd81ae6426265253fa926cbde02be5cebfe35b1df422017bffdca31` |
| `vite/dist/node/chunks/node.js` | `0eba9987d27b11fd04456a04875e6afd2468f683a3b06fe023d894d7f6f08a97` |
| `@vitejs/plugin-react/dist/index.js` | `cc933d62eb636fe7920b57eded02a38e8400ed64ecbd9a99e005661bf256d892` |

Relevant complete functions read include API resolution, Vitest plugin/bootstrap/server wrapper, installer, CLI run, Vite configuration/env/PostCSS/config-loader/server creation, and React factory/Babel defaults. Targeted cache/default branches supplement those receipts.

One early display included admitted fictional contact text before minimization; no private source access or guard refusal occurred. The literals are omitted here.

**Next action:** independently review the ordinary config additions and frozen one-file witness, then explicitly dispatch the bounded run. No DB, global map, cost, floor closure or landing prerequisite is established for this independent web evidence. **STOP.**