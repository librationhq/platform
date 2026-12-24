// @vitest-environment node
/// <reference types="vite/client" />
// Adversarial review attack test for PR #3838 (`ui/hold-legibility`, head dff7dc93).
// Intended repo-relative path: web/src/console/HoldLegibility.attack-3838.test.tsx
//
// Proves in real headless Chromium (`forced-colors: active`, dark & light) that
// PR #3838's `@media (forced-colors: active)` rule on `.console .signhold:disabled`
// omits `:not(.holding)` and fails to preserve `ButtonText` on `:disabled.holding`:
// clearing `#freeze-reason` mid-hold on FreezeSwitch (Stop or Lift) leaves the
// 3,000 ms hold timer armed and committing while painting action title, signer
// `<small>`, border, and filling `.holdring` in `GrayText` (disabled system ink).
import { spawn } from 'node:child_process'
import { execFile } from 'node:child_process'
import { mkdtempSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { setTimeout as delay } from 'node:timers/promises'
import { promisify } from 'node:util'
import { afterAll, beforeAll, describe, expect, it } from 'vitest'

import { chromiumPlatformArguments, findChromium } from '../a11y.chromium.mjs'
import consoleShellCss from './console-shell.css?raw'

const execFileAsync = promisify(execFile)

const buildSource = `
  import { build } from 'vite'
  const { output } = await build({
    configFile: 'vite.config.ts', configLoader: 'runner', envDir: false, logLevel: 'error',
    plugins: [{
      name: 'attack-3838-entry',
      resolveId(id) {
        if (id === 'attack-3838-entry' || id === 'attack-3838-history') return id
      },
      load(id) {
        if (id === 'attack-3838-entry') return "import 'attack-3838-history'; import '/src/main.tsx'"
        if (id === 'attack-3838-history') return \`
          import { createMemoryHistory } from '@tanstack/react-router'
          import { router } from '/src/router'
          router.update({ history: createMemoryHistory({ initialEntries: ['/console'] }) })
        \`
      }
    }],
    build: {
      write: false, cssCodeSplit: false, modulePreload: false,
      rolldownOptions: { input: 'attack-3838-entry', output: { format: 'iife', codeSplitting: false } }
    }
  })
  const code = output.find(file => file.type === 'chunk' && file.isEntry)?.code
  const css = output.find(file => file.type === 'asset' && file.fileName.endsWith('.css'))?.source
  if (!code || !css) throw new Error('Missing entry or styles')
  process.stdout.write(JSON.stringify({ code, css: Buffer.from(css).toString('utf8') }))
`

type BuiltApp = { code: string; css: string }
type CdpCall = (method: string, params?: Record<string, unknown>) => Promise<Record<string, unknown>>

function consoleFixtures(frozen: boolean): Record<string, unknown> {
  const at = '2026-12-20T18:12:03.000Z'
  return {
    '/api/console/session/whoami': {
      operator_id: 'op-1', handle: 'desk-patel', display_name: 'Desk R. Patel',
      tenant_id: 't-1', seat: 'dean',
    },
    '/api/console/send-posture/serious-event': {
      active: false, campus_wide_active: false, automation_suspended: false,
      episodes: [],
      this_seat: { posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] },
    },
    '/api/console/send-posture': frozen
      ? {
          sends_open: false, frozen_for_campus: true,
          campus_episode: '30000000-0000-4000-8000-000000000001',
          thrown_by: 'desk-patel', reason: 'Fictional corridor check', at, last_beat_at: at,
        }
      : {
          sends_open: true, frozen_for_campus: false,
          thrown_by: null, reason: null, at: null, last_beat_at: at,
        },
    '/api/console/beat-alarm': {
      page_id: null, raised_at: null, delivery: null, seat_ref: null,
      hold_scope: null, acknowledged_by: null, acknowledged_at: null, observer_looked_at: null,
    },
    '/api/console/queue': {
      total: 0, rows: [], assist_banner: null,
      backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 },
    },
    '/api/console/escalations': { escalations: [] },
    '/api/console/quarantine': { quarantined: [] },
    '/api/console/dispatch': { pages: [], assignments: [], follow_ups: [] },
    '/api/console/record-requests': { requests: [], floods: [], second_seat: true, reference_is: 'ref' },
    '/api/console/appeals': { appeals: [] },
    '/api/console/oncall/roster': { revision: null, primary: null, backup: null },
    '/api/console/pages/manual-required': { pages: [], prompt: 'No manual path needed.' },
    '/api/console/emergency-handoffs?scope=open&limit=50': { items: [], next_cursor: null },
    '/api/console/health': {
      db_reachable: true, last_beat_at: at, last_beat_age_seconds: 15,
      provider_breaker_open: false, spend_ceiling_reached: false,
      spend_this_month_usd: 1.25, mind: 'configured',
    },
    '/api/console/stale': { tasks: [] },
    '/api/console/retention': {
      active_policy: null, policy_history: [], pending_proposals: [],
      legal_holds: [], clocks: [], can_manage_policy: true,
      can_manage_holds: true, can_manage_person_holds: true,
    },
  }
}

async function withCdpPage<T>(command: string, fn: (cdp: CdpCall) => Promise<T>): Promise<T> {
  const dir = mkdtempSync(join(tmpdir(), 'libration-attack-3838-'))
  const child = spawn(command, [
    '--headless', ...chromiumPlatformArguments(), '--disable-gpu',
    '--remote-debugging-pipe', '--no-first-run', '--disable-background-networking',
    '--disable-component-update', '--disable-sync', '--disable-background-timer-throttling',
    '--host-resolver-rules=MAP * ~NOTFOUND',
    `--user-data-dir=${join(dir, 'profile')}`,
    'about:blank',
  ], {
    env: { PATH: process.env.PATH, HOME: dir, TMPDIR: dir, MAC_CHROMIUM_TMPDIR: dir },
    stdio: ['ignore', 'ignore', 'pipe', 'pipe', 'pipe'],
  })
  const tx = child.stdio[3] as NodeJS.WritableStream
  const rx = child.stdio[4] as NodeJS.ReadableStream
  let nextId = 1
  let buf = Buffer.alloc(0)
  const pending = new Map<number, { resolve: (v: Record<string, unknown>) => void; reject: (e: Error) => void }>()
  rx.on('data', (chunk: Buffer) => {
    buf = Buffer.concat([buf, chunk])
    let nul
    while ((nul = buf.indexOf(0)) !== -1) {
      const msg = JSON.parse(buf.subarray(0, nul).toString('utf8'))
      buf = buf.subarray(nul + 1)
      if (msg.id && pending.has(msg.id)) {
        const entry = pending.get(msg.id)!
        pending.delete(msg.id)
        if (msg.error) entry.reject(new Error(msg.error.message || JSON.stringify(msg.error)))
        else entry.resolve(msg.result ?? {})
      }
    }
  })
  const send = (method: string, params: Record<string, unknown> = {}, sessionId?: string) =>
    new Promise<Record<string, unknown>>((resolve, reject) => {
      const id = nextId++
      pending.set(id, { resolve, reject })
      const payload = sessionId ? { id, method, params, sessionId } : { id, method, params }
      tx.write(Buffer.from(JSON.stringify(payload) + '\0'))
    })
  try {
    const listed = await send('Target.getTargets')
    const infos = (listed.targetInfos as Array<{ type: string; targetId: string }>) ?? []
    const targetId = infos.find(t => t.type === 'page')?.targetId
      ?? String((await send('Target.createTarget', { url: 'about:blank' })).targetId)
    const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true })
    const cdp: CdpCall = (m, p = {}) => send(m, p, String(sessionId))
    await cdp('Page.enable')
    await cdp('Runtime.enable')
    await cdp('Network.enable')
    await cdp('Network.setBlockedURLs', { urls: ['http://*', 'https://*', 'ws://*', 'wss://*'] })
    return await fn(cdp)
  } finally {
    try { await send('Browser.close') } catch {}
    try { child.kill('SIGKILL') } catch {}
    rmSync(dir, { recursive: true, force: true })
  }
}

async function evalJs<T>(cdp: CdpCall, expression: string): Promise<T> {
  const res = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true })
  if (res.exceptionDetails) {
    throw new Error(`Browser eval failed: ${JSON.stringify(res.exceptionDetails)}`)
  }
  return (res.result as { value: T }).value
}

describe('PR #3838 attack — forced-colors: active mid-hold disabled state (:disabled.holding)', () => {
  let command = ''
  let app: BuiltApp

  beforeAll(async () => {
    const browser = await findChromium()
    if ('error' in browser) {
      throw new Error(`Chromium unavailable for attack test: ${browser.error}`)
    }
    command = browser.command
    const { stdout } = await execFileAsync(
      process.execPath,
      ['--input-type=module', '-e', buildSource],
      { cwd: process.cwd(), maxBuffer: 64 * 1024 * 1024 },
    )
    app = JSON.parse(stdout) as BuiltApp
  }, 60_000)

  afterAll(() => {
    // Cleanup handled per-browser inside withCdpPage
  })

  it('CSS guard: @media (forced-colors: active) gates GrayText on :not(.holding) and restores ButtonText for :disabled.holding', () => {
    const clean = consoleShellCss.replace(/\/\*[\s\S]*?\*\//g, '')
    const fcMatch = clean.match(/@media\s*\(\s*forced-colors\s*:\s*active\s*\)\s*\{([\s\S]*?\}\s*)\}/)
    expect(fcMatch, 'Expected @media (forced-colors: active) block in console-shell.css').toBeTruthy()
    const fcBlock = fcMatch![1]

    // Any GrayText declaration on .signhold:disabled MUST exclude .holding
    const grayRules = [...fcBlock.matchAll(/([^{}]+)\{([^{}]*color\s*:\s*GrayText[^{}]*)\}/gi)]
    expect(grayRules.length).toBeGreaterThan(0)
    for (const [, selectorList] of grayRules) {
      for (const sel of selectorList.split(',').map(s => s.trim()).filter(Boolean)) {
        expect(
          sel,
          `forced-colors GrayText selector "${sel}" matches active :disabled.holding controls; must include :not(.holding)`,
        ).toContain(':not(.holding)')
      }
    }

    // And forced-colors: active must explicitly restore ButtonText on :disabled.holding
    expect(
      fcBlock,
      'forced-colors: active must restore ButtonText on .signhold:disabled.holding so UA button:disabled does not paint a live hold as GrayText',
    ).toMatch(/\.signhold:disabled\.holding[\s\S]*?ButtonText/i)
  })

  for (const theme of ['dark', 'light'] as const) {
    for (const frozen of [false, true] as const) {
      const controlName = frozen ? 'FreezeSwitch Lift (ordinary .signhold)' : 'FreezeSwitch Stop (.freezethrow)'
      it(`real Chromium (${theme}, forced-colors: active): ${controlName} keeps armed ButtonText ink and ring while :disabled.holding timer stays live`, async () => {
        const result = await withCdpPage(command, async (cdp) => {
          await cdp('Emulation.setDeviceMetricsOverride', {
            width: 1280, height: 1000, deviceScaleFactor: 1, mobile: false,
          })
          await cdp('Emulation.setEmulatedMedia', {
            media: 'screen',
            features: [
              { name: 'prefers-color-scheme', value: theme },
              { name: 'forced-colors', value: 'active' },
            ],
          })

          // Hold the 3,000 ms freeze deliberation timer open BY CONSTRUCTION via
          // an intercepted setTimeout queue (never dependent on machine speed).
          const html = `<!doctype html><html lang="en"><head><meta charset="utf-8"><style>${app.css}</style></head>
<body><div id="root"></div><script>
window.__FIXTURES = ${JSON.stringify(consoleFixtures(frozen))};
window.__POSTS = [];
window.__HELD_TIMERS = [];
const __origSetTimeout = window.setTimeout.bind(window);
window.setTimeout = (fn, ms, ...args) => {
  if (ms === 3000) {
    const id = 900000 + window.__HELD_TIMERS.length + 1;
    window.__HELD_TIMERS.push({ id, fn, args, cleared: false });
    return id;
  }
  return __origSetTimeout(fn, ms, ...args);
};
const __origClearTimeout = window.clearTimeout.bind(window);
window.clearTimeout = (id) => {
  const t = window.__HELD_TIMERS.find(x => x.id === id);
  if (t) { t.cleared = true; return; }
  return __origClearTimeout(id);
};
window.fetch = async (input, init) => {
  const url = typeof input === 'string' ? input : (input instanceof URL ? input.toString() : input.url);
  if (init && init.method === 'POST') {
    window.__POSTS.push({ url, body: init.body });
    return new Response(JSON.stringify({ detail: 'Simulated offline refusal' }), {
      status: 409, headers: { 'Content-Type': 'application/json' },
    });
  }
  const keys = Object.keys(window.__FIXTURES).sort((a, b) => b.length - a.length);
  const k = keys.find(key => url.startsWith(key));
  return new Response(JSON.stringify(k ? window.__FIXTURES[k] : {}), {
    status: 200, headers: { 'Content-Type': 'application/json' },
  });
};
</script><script>${app.code.replace(/<\/script>/gi, '<\\/script>')}</script></body></html>`

          const { frameTree } = await cdp('Page.getFrameTree') as { frameTree: { frame: { id: string } } }
          await cdp('Page.setDocumentContent', { frameId: frameTree.frame.id, html })

          for (let i = 0; i < 60; i++) {
            const ready = await evalJs<boolean>(cdp, `Boolean(document.querySelector('button.freezecover'))`)
            if (ready) break
            await delay(40)
          }
          await evalJs(cdp, `document.querySelector('button.freezecover').click()`)
          for (let i = 0; i < 40; i++) {
            const ready = await evalJs<boolean>(cdp, `Boolean(document.querySelector('.freezeface button.signhold'))`)
            if (ready) break
            await delay(30)
          }

          return await evalJs<{
            unavail: { fg: string; sm: string; bdr: string; ring: string }
            armed: { fg: string; sm: string; bdr: string; ring: string }
            disHold: {
              disabled: boolean; holding: boolean; timerLive: boolean
              fg: string; sm: string; bdr: string; ring: string
            }
            postsAfterCommit: Array<{ url: string; body: string }>
          }>(cdp, `(async () => {
            const btn = document.querySelector('.freezeface button.signhold');
            const sm = btn.querySelector('small');
            const ring = btn.querySelector('.holdring');
            const inp = document.querySelector('#freeze-reason');
            const setVal = (v) => {
              Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(inp, v);
              inp.dispatchEvent(new Event('input', { bubbles: true }));
            };
            const snap = () => {
              const cs = getComputedStyle(btn);
              return {
                fg: cs.color,
                sm: getComputedStyle(sm).color,
                bdr: cs.borderTopColor,
                ring: getComputedStyle(ring).borderTopColor,
              };
            };

            // 1. Unavailable (empty reason -> GrayText)
            const unavail = snap();

            // 2. Type reason and start hold (armed -> ButtonText, 3000ms timer held open)
            setVal('Fictional emergency corridor check');
            await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
            btn.dispatchEvent(new PointerEvent('pointerdown', {
              bubbles: true, cancelable: true, button: 0, isPrimary: true, pointerId: 1,
            }));
            await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
            const armed = snap();

            // 3. Clear reason mid-hold while timer stays open by construction
            setVal('');
            await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
            const liveTimer = window.__HELD_TIMERS.find(t => !t.cleared);
            const disHold = {
              disabled: btn.disabled,
              holding: btn.classList.contains('holding'),
              timerLive: Boolean(liveTimer),
              ...snap(),
            };

            // 4. Fire the still-live 3000ms commit timer to prove the hold actually commits!
            if (liveTimer) liveTimer.fn(...liveTimer.args);
            await new Promise(r => setTimeout(r, 40));

            return { unavail, armed, disHold, postsAfterCommit: window.__POSTS };
          })()`)
        })

        // Preconditions: forced-colors distinguishes GrayText from ButtonText, and the mid-hold timer is live & commits
        expect(result.unavail.fg).not.toBe(result.armed.fg)
        expect(result.disHold.disabled).toBe(true)
        expect(result.disHold.holding).toBe(true)
        expect(result.disHold.timerLive).toBe(true)
        expect(result.postsAfterCommit.length).toBe(1)

        // Core assertion: while :disabled.holding is live & committing, forced-colors MUST keep armed ButtonText, NOT GrayText!
        expect(result.disHold.fg, `${theme} ${controlName} title dropped to GrayText during live hold`).toBe(result.armed.fg)
        expect(result.disHold.sm, `${theme} ${controlName} signer <small> dropped to GrayText during live hold`).toBe(result.armed.sm)
        expect(result.disHold.ring, `${theme} ${controlName} .holdring dropped to GrayText during live hold`).toBe(result.armed.ring)
        if (!frozen) {
          expect(result.disHold.bdr, `${theme} ${controlName} border dropped to GrayText during live hold`).toBe(result.armed.bdr)
        }
      }, 30_000)
    }
  }
})
