#!/usr/bin/env node
/**
 * Self-contained, offline real-Chromium reproduction fixture for the three
 * real-browser defect families confirmed by sweeper `fe6b86b9` (`gemini-4-neon-xhigh`,
 * `attested_records=55`) on verified `main` `397eeb4a` (`web/src/console/Escalations.tsx`):
 *
 *   1. Disabled-button focus loss on primary hold 409 refusal (1a-1c + 1d Confirm control)
 *   2. Trailing touch click (`pointerout`/`pointerleave` clearing `armHeldWatcher` before
 *      compatibility `click`: 2a deterministic, 2b mouse control, 2c-2e real 900ms wall-clock)
 *   3. Second task losing its place after Task A `200 OK` unmounts `<section className="escalations">`
 *      (3a typing/focus, 3b active hold, 3c confirmstep, 3d standalone draft, 3e normal close focus & live region)
 *
 * Strictly offline (`--remote-debugging-pipe`, `--host-resolver-rules=MAP * ~NOTFOUND`,
 * `Network.setBlockedURLs`), bundles whatever `web/src/console/Escalations.tsx` is checked out
 * in memory via Vite, uses fictional campus data only, and exits 0 only when all 14 cases pass.
 *
 * Usage:
 *   node web/close-control-chrome-repro.sweep-397eeb4a.mjs [--json]
 *   CHROME_BIN=/path/to/chromium node web/close-control-chrome-repro.sweep-397eeb4a.mjs
 */

import * as children from 'node:child_process'
import { accessSync, constants as fsConstants, mkdtempSync, rmSync, statSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { build } from 'vite'

const WEB_DIR = dirname(fileURLToPath(import.meta.url))
const JSON_MODE = process.argv.includes('--json')

const TASK_A = 'bbbbbbbb-0000-4000-8000-00000000aa01'
const TASK_B = 'bbbbbbbb-0000-4000-8000-00000000bb02'
const NOTICE_A = 'aaaaaaaa-0000-4000-8000-00000000aa01'
const NOTICE_B = 'aaaaaaaa-0000-4000-8000-00000000bb02'
const HOLDING_A = 'cccccccc-0000-4000-8000-00000000aa01'
const HOLDING_B = 'cccccccc-0000-4000-8000-00000000bb02'

const SEAT_DEFAULT = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const REASON_A = 'Spoke with Alvarez at desk 201-555-0101'
const REASON_B = 'Called Okafor at 201-555-0102'

function twoTasksFixture() {
  return [
    {
      task_id: TASK_A,
      member_ref: 'member-alvarez-a1',
      notice_id: NOTICE_A,
      reason: 'dispatch_expired',
      high_need: true,
      opened_at: '2026-12-29T10:00:00.000Z',
      notice_owner_ref: 'duty-alpha@example.edu',
      notice_urgency: 'urgent',
      notice_harm_correction: false,
      notice_state: 'dispatch_expired',
      holding_id: HOLDING_A,
      held_by: 'dean-rivera',
      holder_basis: 'on_call_contact',
      held_since: '2026-12-29T11:00:00.000Z',
      ack_due: '2026-12-29T12:00:00.000Z',
    },
    {
      task_id: TASK_B,
      member_ref: 'member-okafor-b2',
      notice_id: NOTICE_B,
      reason: 'channel_failed',
      high_need: false,
      opened_at: '2026-12-29T09:00:00.000Z',
      notice_owner_ref: 'duty-beta@example.edu',
      notice_urgency: 'standard',
      notice_harm_correction: false,
      notice_state: 'notice_active',
      holding_id: HOLDING_B,
      held_by: null,
      holder_basis: null,
      held_since: '2026-12-29T10:30:00.000Z',
      ack_due: '2026-12-29T11:30:00.000Z',
    },
  ]
}

function isExecutableFile(filePath) {
  try {
    if (!statSync(filePath).isFile()) return false
    accessSync(filePath, fsConstants.X_OK)
    return true
  } catch {
    return false
  }
}

async function resolveChromiumBinary() {
  const configured = process.env.LIBRATION_BROWSER_SHELL || process.env.CHROME_BIN
  if (configured) return configured

  try {
    const mod = await import('./src/a11y.chromium.mjs')
    if (typeof mod.findChromium === 'function') {
      const found = await mod.findChromium(process.env)
      if (found?.command) return found.command
    }
  } catch {
    // Fall through to standard candidate paths.
  }

  for (const candidate of [
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome',
    '/usr/bin/chromium',
    '/usr/bin/chromium-browser',
  ]) {
    if (isExecutableFile(candidate)) return candidate
  }

  throw new Error(
    'No Chromium binary found. Set LIBRATION_BROWSER_SHELL or CHROME_BIN to a Chromium/Chrome executable.',
  )
}

async function buildBundle() {
  const entryCode = `
import React, { useEffect, useState } from 'react'
import ReactDOM from 'react-dom/client'
import '/src/tokens.css'
import '/src/console/console-tokens.css'
import '/src/console/console-shell.css'
import { Escalations, HOLD_MS } from '/src/console/Escalations'
import { Drafts, SeatMemoryScope, SessionEnds, useSeatMemory } from '/src/console/session'

function SeatHost({ seat, useMemory, children }) {
  const drafts = useSeatMemory(seat ? seat.handle : null)
  if (!useMemory) {
    return React.createElement('main', { className: 'console' },
      React.createElement('div', { className: 'surface' }, children)
    )
  }
  return React.createElement(Drafts.Provider, { value: drafts },
    React.createElement('main', { className: 'console' },
      React.createElement('div', { className: 'surface' }, children)
    )
  )
}

function HarnessApp() {
  const [cfg, setCfg] = useState(() => window.__INITIAL_CFG)
  useEffect(() => {
    window.__SET_APP_CFG = setCfg
    return () => { delete window.__SET_APP_CFG }
  }, [])
  return React.createElement(
    SessionEnds.Provider,
    { value: () => { window.__SESSION_ENDS_CALLS = (window.__SESSION_ENDS_CALLS || 0) + 1 } },
    React.createElement(
      SeatMemoryScope,
      { key: cfg.scopeKey },
      React.createElement(
        SeatHost,
        { seat: cfg.seat, useMemory: cfg.useMemory },
        React.createElement(Escalations, { key: cfg.mountKey, seat: cfg.seat })
      )
    )
  )
}

window.__HOLD_MS = HOLD_MS
window.__MOUNT_HARNESS = () => {
  const rootEl = document.getElementById('root')
  if (!window.__REACT_ROOT) {
    window.__REACT_ROOT = ReactDOM.createRoot(rootEl)
  }
  window.__REACT_ROOT.render(React.createElement(HarnessApp))
}
if (window.__AUTO_MOUNT) {
  window.__MOUNT_HARNESS()
}
`

  const { output } = await build({
    root: WEB_DIR,
    configFile: resolve(WEB_DIR, 'vite.config.ts'),
    configLoader: 'runner',
    envDir: false,
    logLevel: 'error',
    plugins: [
      {
        name: 'sweep-escalations-entry',
        resolveId(id) {
          if (id === 'sweep-escalations-entry') return id
        },
        load(id) {
          if (id === 'sweep-escalations-entry') return entryCode
        },
      },
    ],
    build: {
      write: false,
      cssCodeSplit: false,
      modulePreload: false,
      rolldownOptions: {
        input: 'sweep-escalations-entry',
        output: { format: 'iife', codeSplitting: false },
      },
    },
  })

  const code = output.find((f) => f.type === 'chunk' && f.isEntry)?.code
  const css = output
    .filter((f) => f.type === 'asset' && f.fileName.endsWith('.css'))
    .map((f) => Buffer.from(f.source).toString('utf8'))
    .join('\n')

  if (!code) throw new Error('Missing JS bundle chunk from Vite build')
  return { code, css }
}

function buildPageHtml(bundle, {
  interceptHoldTimers = true,
  initialTasks = twoTasksFixture(),
  seat = SEAT_DEFAULT,
  useMemory = true,
  mobileViewport = false,
} = {}) {
  const viewportMeta = mobileViewport
    ? '<meta name="viewport" content="width=device-width, initial-scale=1">'
    : ''
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
${viewportMeta}
<title>Escalations Close Chrome Repro</title>
<style>${bundle.css}</style>
</head>
<body>
<div id="root"></div>
<script>
(() => {
  const INTERCEPT_HOLD = ${JSON.stringify(interceptHoldTimers)};
  const INITIAL_TASKS = ${JSON.stringify(initialTasks)};
  const origSetTimeout = window.setTimeout.bind(window);
  const origClearTimeout = window.clearTimeout.bind(window);

  const state = {
    seq: 0,
    tasks: structuredClone(INITIAL_TASKS),
    posts: [],
    gets: [],
    pendingPosts: [],
    pendingGets: [],
    postMode: {},
    holdNextGet: false,
    timers: [],
    nextTimerId: 900001,
    events: [],
    recordingEvents: true,
  };

  window.__INITIAL_CFG = {
    scopeKey: 1,
    mountKey: 1,
    seat: ${JSON.stringify(seat)},
    useMemory: ${JSON.stringify(useMemory)},
  };
  window.__AUTO_MOUNT = true;

  if (INTERCEPT_HOLD) {
    window.setTimeout = (fn, ms, ...args) => {
      if (ms === 900) {
        const id = state.nextTimerId++;
        state.timers.push({ id, ms, fn, args, cleared: false, fired: false });
        return id;
      }
      return origSetTimeout(fn, ms, ...args);
    };
    window.clearTimeout = (id) => {
      const entry = state.timers.find((t) => t.id === id);
      if (entry) {
        entry.cleared = true;
        return;
      }
      return origClearTimeout(id);
    };
  }

  function describeEl(el) {
    if (!el) return null;
    if (el === window) return 'window';
    if (el === document) return 'document';
    if (el instanceof Element) {
      return el.tagName.toLowerCase()
        + (el.id ? '#' + el.id : '')
        + (el.className && typeof el.className === 'string'
          ? '.' + el.className.trim().split(/\\s+/).join('.')
          : '');
    }
    return String(el);
  }

  const LOGGED_EVENTS = [
    'pointerdown', 'pointerup', 'pointerleave', 'pointercancel',
    'touchstart', 'touchend', 'touchcancel',
    'mousedown', 'mouseup', 'click',
    'keydown', 'keyup', 'focus', 'blur',
  ];
  for (const type of LOGGED_EVENTS) {
    window.addEventListener(type, (ev) => {
      if (!state.recordingEvents) return;
      state.events.push({
        t: Math.round(performance.now()),
        type,
        target: describeEl(ev.target),
        active: describeEl(document.activeElement),
      });
    }, true);
  }

  window.fetch = async (input, init) => {
    const url = typeof input === 'string'
      ? input
      : (input instanceof URL ? input.toString() : input.url);
    const method = (init && init.method ? init.method : 'GET').toUpperCase();
    const seq = ++state.seq;
    const ts = Math.round(performance.now());

    if (method === 'POST') {
      const m = url.match(/\\/api\\/console\\/escalations\\/([^/]+)\\/resolve/);
      const taskId = m ? m[1] : null;
      let parsedBody = null;
      try { parsedBody = init && init.body ? JSON.parse(String(init.body)) : null; } catch {}
      const rec = { seq, ts, url, taskId, reason: parsedBody ? parsedBody.reason : null };
      state.posts.push(rec);
      const cfg = (taskId && state.postMode[taskId]) || state.postMode['*'] || { mode: '200' };
      if (cfg.mode === 'hold') {
        return new Promise((resolve, reject) => {
          state.pendingPosts.push({ rec, resolve, reject });
        });
      }
      if (cfg.mode === '409') {
        return new Response(JSON.stringify({
          detail: cfg.detail || 'colleague already closed this task',
        }), { status: 409, headers: { 'Content-Type': 'application/json' } });
      }
      if (cfg.mode === '200') {
        state.tasks = state.tasks.filter((t) => t.task_id !== taskId);
        return new Response(JSON.stringify({ ok: true }), {
          status: 200,
          headers: { 'Content-Type': 'application/json' },
        });
      }
      return new Response(JSON.stringify(cfg.body || {}), {
        status: cfg.status || 200,
        headers: { 'Content-Type': 'application/json' },
      });
    }

    state.gets.push({ seq, ts, url });
    if (state.holdNextGet) {
      state.holdNextGet = false;
      return new Promise((resolve) => {
        state.pendingGets.push({
          resolve: (overrideTasks) => {
            const list = overrideTasks !== undefined ? overrideTasks : state.tasks;
            resolve(new Response(JSON.stringify({ escalations: structuredClone(list) }), {
              status: 200,
              headers: { 'Content-Type': 'application/json' },
            }));
          },
        });
      });
    }
    return new Response(JSON.stringify({ escalations: structuredClone(state.tasks) }), {
      status: 200,
      headers: { 'Content-Type': 'application/json' },
    });
  };

  window.__SWEEP = {
    setPostMode(taskId, cfg) { state.postMode[taskId] = cfg; },
    holdNextGet() { state.holdNextGet = true; },
    releaseGet(overrideTasks) {
      const g = state.pendingGets.shift();
      if (!g) return false;
      g.resolve(overrideTasks);
      return true;
    },
    resolvePost(index, outcome) {
      const p = state.pendingPosts[index];
      if (!p) return false;
      const status = outcome.status ?? 200;
      if (status >= 200 && status < 300) {
        state.tasks = state.tasks.filter((t) => t.task_id !== p.rec.taskId);
      }
      p.resolve(new Response(JSON.stringify(outcome.body ?? {}), {
        status,
        headers: { 'Content-Type': 'application/json' },
      }));
      return true;
    },
    fireLiveTimers() {
      const live = state.timers.filter((t) => !t.cleared && !t.fired);
      for (const t of live) {
        t.fired = true;
        t.fn(...t.args);
      }
      return live.length;
    },
    clearEvents() { state.events.length = 0; },
    snapshot() {
      const active = document.activeElement;
      const rows = [...document.querySelectorAll('.esc')].map((row) => {
        const inp = row.querySelector('.reasonin');
        const btn = row.querySelector('.signhold');
        const step = row.querySelector('.confirmstep');
        const refused = row.querySelector('.refused');
        return {
          who: row.querySelector('.escwho')?.textContent ?? null,
          inputId: inp?.id ?? null,
          inputValue: inp ? inp.value : null,
          inputDisabled: inp ? inp.disabled : null,
          btnId: btn?.id ?? null,
          btnDisabled: btn ? btn.disabled : null,
          holding: btn ? btn.classList.contains('holding') : false,
          confirmOpen: Boolean(step),
          refusedText: refused ? refused.textContent : null,
        };
      });
      return {
        activeElement: describeEl(active),
        sectionPresent: Boolean(document.querySelector('section.escalations')),
        calmText: document.querySelector('.esccalm')?.textContent ?? null,
        rows,
        posts: structuredClone(state.posts),
        liveTimers: state.timers.filter((t) => !t.cleared && !t.fired).map((t) => t.id),
        events: state.events.slice(-40),
      };
    },
  };
})();
</script>
<script>${bundle.code.replace(/<\/script>/gi, '<\\/script>')}</script>
</body>
</html>`
}

function delay(ms) {
  return new Promise((r) => setTimeout(r, ms))
}

async function withChromePage(chromeBin, fn, {
  width = 1280,
  height = 1000,
  mobile = false,
  touch = true,
  focusEmulation = true,
} = {}) {
  const dir = mkdtempSync(join(tmpdir(), 'libration-close-repro-'))
  let retain = false

  const child = children.spawn(chromeBin, [
    '--headless',
    '--no-sandbox',
    '--disable-gpu',
    '--remote-debugging-pipe',
    '--no-first-run',
    '--disable-background-networking',
    '--disable-component-update',
    '--disable-sync',
    '--disable-background-timer-throttling',
    '--disable-crash-reporter',
    '--use-mock-keychain',
    '--host-resolver-rules=MAP * ~NOTFOUND',
    `--user-data-dir=${join(dir, 'profile')}`,
    'about:blank',
  ], {
    detached: true,
    env: {
      PATH: process.env.PATH,
      HOME: dir,
      TMPDIR: dir,
    },
    stdio: ['ignore', 'ignore', 'pipe', 'pipe', 'pipe'],
  })

  let group = child.pid
  let exited = false
  let deadline

  function stopGroup() {
    const pid = group
    group = undefined
    if (!pid) return false
    try {
      process.kill(-pid, 'SIGKILL')
      return true
    } catch (err) {
      if (err.code !== 'ESRCH') retain = true
      return false
    }
  }

  child.once('exit', () => {
    exited = true
    clearTimeout(deadline)
    stopGroup()
  })

  const tx = child.stdio[3]
  const rx = child.stdio[4]
  let nextId = 1
  let buf = Buffer.alloc(0)
  const pending = new Map()
  const closed = new Promise((resolve) => child.once('close', (code, signal) => resolve({ code, signal })))
  const pipes = [child.stderr, tx, rx]
  const drained = Promise.all(pipes.map((p) => new Promise((r) => p.once('close', r))))
  let broken
  let stderrText = ''

  const fail = (err) => {
    broken ??= err
    for (const entry of pending.values()) entry.reject(broken)
    pending.clear()
  }

  child.on('error', fail)
  for (const p of pipes) p.on('error', fail)
  child.stderr.on('data', (c) => {
    stderrText = (stderrText + c.toString('utf8')).slice(-4096)
  })
  child.once('close', (code, signal) => {
    if (pending.size) {
      fail(new Error(`Chrome exited early (${signal ?? code}): ${stderrText.trim()}`))
    }
  })
  rx.once('end', () => {
    if (broken) return
    if (pending.size === 1) {
      const [last] = pending.values()
      if (last.method === 'Browser.close') {
        pending.clear()
        last.resolve({})
        return
      }
    }
    if (pending.size) {
      fail(new Error(`CDP rx ended with pending calls: ${[...pending.values()].map((p) => p.method).join(', ')}`))
    }
  })
  rx.once('close', () => {
    if (pending.size) {
      fail(new Error(`CDP rx closed with pending calls: ${[...pending.values()].map((p) => p.method).join(', ')}`))
    }
  })

  rx.on('data', (chunk) => {
    if (broken) return
    buf = Buffer.concat([buf, chunk])
    let nul
    while ((nul = buf.indexOf(0)) !== -1) {
      let msg
      try { msg = JSON.parse(buf.subarray(0, nul).toString('utf8')) }
      catch (err) { fail(err); return }
      buf = buf.subarray(nul + 1)
      if (msg.id && pending.has(msg.id)) {
        const entry = pending.get(msg.id)
        pending.delete(msg.id)
        if (Object.hasOwn(msg, 'error')) {
          entry.reject(new Error(msg.error?.message || `CDP error on ${entry.method}`))
        } else {
          entry.resolve(msg.result ?? {})
        }
      }
    }
  })

  const send = (method, params = {}, sessionId) => new Promise((resolve, reject) => {
    if (broken) return reject(broken)
    if (!tx.writable || rx.destroyed) return reject(new Error(`CDP pipe closed before ${method}`))
    const id = nextId++
    pending.set(id, { method, resolve, reject })
    const payload = sessionId ? { id, method, params, sessionId } : { id, method, params }
    tx.write(Buffer.from(JSON.stringify(payload) + '\0'))
  })

  try {
    const listed = await send('Target.getTargets')
    const infos = listed.targetInfos ?? []
    const targetId = infos.find((t) => t.type === 'page')?.targetId
      ?? String((await send('Target.createTarget', { url: 'about:blank' })).targetId)
    const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true })
    const cdp = (m, p = {}) => send(m, p, String(sessionId))

    await cdp('Page.enable')
    await cdp('Runtime.enable')
    await cdp('Network.enable')
    await cdp('Network.setBlockedURLs', { urls: ['http://*', 'https://*', 'ws://*', 'wss://*'] })
    await cdp('Emulation.setDeviceMetricsOverride', {
      width, height, deviceScaleFactor: 1, mobile,
    })
    if (touch) {
      await cdp('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 })
    }
    if (focusEmulation) {
      await cdp('Emulation.setFocusEmulationEnabled', { enabled: true })
    }
    await cdp('Accessibility.enable')

    const api = {
      cdp,
      async evalJs(expression) {
        const res = await cdp('Runtime.evaluate', {
          expression,
          returnByValue: true,
          awaitPromise: true,
        })
        if (res.exceptionDetails) {
          throw new Error(`Renderer exception: ${JSON.stringify(res.exceptionDetails)}`)
        }
        return res.result?.value
      },
      async loadHtml(html) {
        const htmlPath = join(dir, 'repro.html')
        writeFileSync(htmlPath, html, 'utf8')
        const url = pathToFileURL(htmlPath).href
        const nav = await cdp('Page.navigate', { url })
        if (nav.errorText) throw new Error(`Page.navigate failed: ${nav.errorText}`)
        for (let i = 0; i < 160; i++) {
          const ready = await api.evalJs(
            `location.href === ${JSON.stringify(url)} && document.readyState === 'complete' && Boolean(window.__SWEEP && document.querySelector('#close-${TASK_A}') && document.querySelector('#close-${TASK_B}'))`,
          )
          if (ready) break
          await delay(25)
        }
        const ok = await api.evalJs(`Boolean(window.__SWEEP && document.querySelector('#close-${TASK_A}'))`)
        if (!ok) throw new Error('Timed out waiting for Escalations harness to mount')
      },
      async raf(n = 2) {
        await api.evalJs(`new Promise((r) => {
          let i = ${n};
          const step = () => (--i <= 0 ? r(true) : requestAnimationFrame(step));
          requestAnimationFrame(step);
        })`)
      },
      async rect(selector) {
        return await api.evalJs(`(() => {
          const el = document.querySelector(${JSON.stringify(selector)});
          if (!el) return null;
          const r = el.getBoundingClientRect();
          return {
            left: r.left, top: r.top, right: r.right, bottom: r.bottom,
            width: r.width, height: r.height,
            cx: Math.round(r.left + r.width / 2),
            cy: Math.round(r.top + r.height / 2),
          };
        })()`)
      },
      async setReason(taskId, value) {
        await api.evalJs(`(() => {
          const inp = document.querySelector('#walk-' + ${JSON.stringify(taskId)});
          if (!inp) throw new Error('Missing input for ' + ${JSON.stringify(taskId)});
          inp.focus();
          const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
          setter.call(inp, ${JSON.stringify(value)});
          inp.dispatchEvent(new Event('input', { bubbles: true }));
        })()`)
        await api.raf(2)
      },
      async touchStart(points) {
        await cdp('Input.dispatchTouchEvent', {
          type: 'touchStart',
          touchPoints: points.map((p) => ({
            x: p.x, y: p.y, id: p.id ?? 0, radiusX: 10, radiusY: 10, force: 1,
          })),
        })
      },
      async touchEnd(points = []) {
        await cdp('Input.dispatchTouchEvent', {
          type: 'touchEnd',
          touchPoints: points.map((p) => ({
            x: p.x, y: p.y, id: p.id ?? 0, radiusX: 10, radiusY: 10, force: 1,
          })),
        })
      },
      async mouseDown(x, y, button = 'left', buttons = 1, modifiers = 0) {
        await cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y, modifiers })
        await cdp('Input.dispatchMouseEvent', {
          type: 'mousePressed', x, y, button, buttons, clickCount: 1, modifiers,
        })
      },
      async mouseUp(x, y, button = 'left', buttons = 0, modifiers = 0) {
        await cdp('Input.dispatchMouseEvent', {
          type: 'mouseReleased', x, y, button, buttons, clickCount: 1, modifiers,
        })
      },
      async keyDown(key, code, windowsVirtualKeyCode, modifiers = 0, text = undefined) {
        await cdp('Input.dispatchKeyEvent', {
          type: text ? 'keyDown' : 'rawKeyDown',
          key,
          code,
          windowsVirtualKeyCode,
          nativeVirtualKeyCode: windowsVirtualKeyCode,
          modifiers,
          ...(text !== undefined ? { text, unmodifiedText: text } : {}),
        })
      },
      async keyUp(key, code, windowsVirtualKeyCode, modifiers = 0) {
        await cdp('Input.dispatchKeyEvent', {
          type: 'keyUp',
          key,
          code,
          windowsVirtualKeyCode,
          nativeVirtualKeyCode: windowsVirtualKeyCode,
          modifiers,
        })
      },
      async keyPress(key, code, vk, modifiers = 0, text = undefined) {
        await api.keyDown(key, code, vk, modifiers, text)
        await api.keyUp(key, code, vk, modifiers)
      },
      async pressEnterNative() {
        await api.keyDown('Enter', 'Enter', 13, 0, '\r')
        await api.keyUp('Enter', 'Enter', 13, 0)
      },
      async getAXSnapshot() {
        const { nodes } = await cdp('Accessibility.getFullAXTree')
        return nodes
          .filter((n) => !n.ignored)
          .map((n) => {
            const props = {}
            for (const p of n.properties ?? []) {
              if (['focused', 'disabled', 'live', 'atomic', 'relevant'].includes(p.name)) {
                props[p.name] = p.value?.value ?? p.value
              }
            }
            return {
              role: n.role?.value,
              name: n.name?.value,
              ...props,
            }
          })
          .filter((n) => ['button', 'textbox', 'group', 'status', 'region', 'generic', 'StaticText'].includes(n.role)
            && (n.name || n.live || n.focused || n.role === 'status' || n.role === 'group'))
      },
      async snapshot() {
        return await api.evalJs('window.__SWEEP.snapshot()')
      },
    }

    return await fn(api)
  } finally {
    let killed = false
    const stop = () => {
      if (exited || killed) return
      killed = stopGroup()
    }
    if (!exited) {
      deadline = setTimeout(() => { stop() }, 3000)
    }
    try {
      await send('Browser.close')
      if (tx.writable) tx.end()
    } catch {
      stop()
    }
    await closed
    clearTimeout(deadline)
    await drained
    if (!retain) {
      try { rmSync(dir, { recursive: true, force: true }) } catch {}
    }
  }
}

async function main() {
  const chromeBin = await resolveChromiumBinary()
  const bundle = await buildBundle()

  async function runCase(name, kind, fn, pageOpts = {}) {
    try {
      const out = await withChromePage(chromeBin, async (page) => {
        const html = buildPageHtml(bundle, { interceptHoldTimers: true, ...pageOpts })
        await page.loadHtml(html)
        await page.setReason(TASK_A, REASON_A)
        await page.setReason(TASK_B, REASON_B)
        await page.evalJs(`document.querySelector('#walk-${TASK_A}').focus()`)
        await page.raf(2)
        await page.evalJs('window.__SWEEP.clearEvents()')
        return await fn(page)
      }, pageOpts)
      return { name, kind, status: out.passed ? 'PASS' : 'FAIL', ...out }
    } catch (err) {
      return { name, kind, status: 'ERROR', error: err.message }
    }
  }

  const results = []

  // --- Group 1: Disabled-button focus loss on primary hold refusal ---
  results.push(await runCase('1a_space_hold_409_focus_loss', 'witness', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs(`document.querySelector('#close-${TASK_A}').focus()`)
    await page.raf(2)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await delay(40)
    await page.raf(2)
    const inFlight = await page.snapshot()
    await page.keyUp(' ', 'Space', 32)
    await page.evalJs(`window.__SWEEP.resolvePost(0, { status: 409, body: { detail: 'colleague already closed this task' } })`)
    await delay(60)
    await page.raf(2)
    const after409 = await page.snapshot()
    const ax = await page.getAXSnapshot()
    const axFocusedNodes = ax.filter((n) => n.focused)
    const passed = after409.activeElement !== 'body' && axFocusedNodes.length > 0
    return {
      passed,
      activeInFlight: inFlight.activeElement,
      btnDisabledInFlight: inFlight.rows[0]?.btnDisabled,
      activeAfter409: after409.activeElement,
      axFocusedCount: axFocusedNodes.length,
      refusedText: after409.rows[0]?.refusedText,
    }
  }))

  results.push(await runCase('1b_mouse_hold_409_focus_loss', 'witness', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    const rA = await page.rect(`#close-${TASK_A}`)
    await page.mouseDown(rA.cx, rA.cy)
    await page.raf(2)
    const duringHold = await page.snapshot()
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await delay(40)
    await page.raf(2)
    const inFlight = await page.snapshot()
    await page.mouseUp(rA.cx, rA.cy)
    await page.evalJs(`window.__SWEEP.resolvePost(0, { status: 409, body: { detail: 'colleague already closed this task' } })`)
    await delay(60)
    await page.raf(2)
    const after409 = await page.snapshot()
    const passed = after409.activeElement !== 'body'
    return {
      passed,
      activeDuringHold: duringHold.activeElement,
      activeInFlight: inFlight.activeElement,
      activeAfter409: after409.activeElement,
      refusedText: after409.rows[0]?.refusedText,
    }
  }))

  results.push(await runCase('1c_touch_hold_409_input_focus_loss', 'witness', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    const rA = await page.rect(`#close-${TASK_A}`)
    await page.touchStart([{ id: 0, x: rA.cx, y: rA.cy }])
    await page.raf(2)
    const duringHold = await page.snapshot()
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await delay(40)
    await page.raf(2)
    const inFlight = await page.snapshot()
    await page.touchEnd([{ id: 0, x: rA.cx, y: rA.cy }])
    await delay(40)
    await page.evalJs(`window.__SWEEP.resolvePost(0, { status: 409, body: { detail: 'colleague already closed this task' } })`)
    await delay(60)
    await page.raf(2)
    const after409 = await page.snapshot()
    const passed = after409.activeElement !== 'body'
    return {
      passed,
      activeDuringHold: duringHold.activeElement,
      activeInFlight: inFlight.activeElement,
      inputDisabledInFlight: inFlight.rows[0]?.inputDisabled,
      activeAfter409: after409.activeElement,
      refusedText: after409.rows[0]?.refusedText,
    }
  }))

  results.push(await runCase('1d_control_confirm_step_409_keeps_focus', 'control', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs(`document.querySelector('#close-${TASK_A}').focus()`)
    await page.pressEnterNative()
    await page.raf(2)
    await page.keyPress('Tab', 'Tab', 9)
    await page.raf(2)
    await page.pressEnterNative()
    await delay(40)
    await page.raf(2)
    await page.evalJs(`window.__SWEEP.resolvePost(0, { status: 409, body: { detail: 'colleague already closed this task' } })`)
    await delay(60)
    await page.raf(2)
    const after409 = await page.snapshot()
    const passed = Boolean(after409.activeElement?.startsWith(`button#close-${TASK_A}`))
    return {
      passed,
      activeAfter409: after409.activeElement,
      refusedText: after409.rows[0]?.refusedText,
    }
  }))

  // --- Group 2: Trailing touch click (pointerout/pointerleave before compat click) ---
  results.push(await runCase('2a_deterministic_touch_hold_409_trailing_click', 'witness', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: '409' })`)
    await page.evalJs(`(() => {
      window.__BTN_LOG = [];
      const btn = document.querySelector('#close-${TASK_A}');
      for (const ev of ['pointerdown', 'pointerup', 'pointerout', 'pointerleave', 'touchend', 'click']) {
        btn.addEventListener(ev, (e) => {
          window.__BTN_LOG.push(ev + '(type=' + (e.pointerType || 'compat') + ',disabled=' + btn.disabled + ')');
        });
      }
    })()`)
    const rA = await page.rect(`#close-${TASK_A}`)
    await page.touchStart([{ id: 0, x: rA.cx, y: rA.cy }])
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await delay(60)
    await page.raf(2)
    await page.touchEnd([{ id: 0, x: rA.cx, y: rA.cy }])
    await delay(80)
    await page.raf(2)
    const afterLift = await page.snapshot()
    const directButtonEventSequence = await page.evalJs('window.__BTN_LOG')
    const passed = afterLift.rows[0]?.confirmOpen === false
    return {
      passed,
      confirmOpenAfterLift: afterLift.rows[0]?.confirmOpen,
      activeAfterLift: afterLift.activeElement,
      directButtonEventSequence,
    }
  }))

  results.push(await runCase('2b_control_mouse_hold_409_suppresses_click', 'control', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: '409' })`)
    await page.evalJs(`(() => {
      window.__BTN_LOG = [];
      const btn = document.querySelector('#close-${TASK_A}');
      for (const ev of ['pointerdown', 'pointerup', 'pointerout', 'pointerleave', 'click']) {
        btn.addEventListener(ev, (e) => {
          window.__BTN_LOG.push(ev + '(type=' + (e.pointerType || 'compat') + ',disabled=' + btn.disabled + ')');
        });
      }
    })()`)
    const rA = await page.rect(`#close-${TASK_A}`)
    await page.mouseDown(rA.cx, rA.cy)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await delay(60)
    await page.raf(2)
    await page.mouseUp(rA.cx, rA.cy)
    await delay(80)
    await page.raf(2)
    const afterLift = await page.snapshot()
    const directButtonEventSequence = await page.evalJs('window.__BTN_LOG')
    const passed = afterLift.rows[0]?.confirmOpen === false
    return {
      passed,
      confirmOpenAfterLift: afterLift.rows[0]?.confirmOpen,
      directButtonEventSequence,
    }
  }))

  results.push(await runCase('2c_realtime_900ms_touch_409_desktop', 'witness', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: '409' })`)
    const rA = await page.rect(`#close-${TASK_A}`)
    await page.touchStart([{ id: 0, x: rA.cx, y: rA.cy }])
    await delay(1050)
    const beforeLift = await page.snapshot()
    await page.touchEnd([{ id: 0, x: rA.cx, y: rA.cy }])
    await delay(150)
    await page.raf(2)
    const afterLift = await page.snapshot()
    const passed = beforeLift.posts.length === 1 && afterLift.rows[0]?.confirmOpen === false
    return {
      passed,
      postsBeforeLift: beforeLift.posts.length,
      confirmOpenAfterLift: afterLift.rows[0]?.confirmOpen,
      activeAfterLift: afterLift.activeElement,
    }
  }, { interceptHoldTimers: false }))

  results.push(await runCase('2d_realtime_900ms_touch_409_mobile_viewport', 'witness', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: '409' })`)
    const rA = await page.rect(`#close-${TASK_A}`)
    await page.touchStart([{ id: 0, x: rA.cx, y: rA.cy }])
    await delay(1050)
    const beforeLift = await page.snapshot()
    await page.touchEnd([{ id: 0, x: rA.cx, y: rA.cy }])
    await delay(400)
    await page.raf(2)
    const afterLift = await page.snapshot()
    const passed = beforeLift.posts.length === 1 && afterLift.rows[0]?.confirmOpen === false
    return {
      passed,
      postsBeforeLift: beforeLift.posts.length,
      confirmOpenAfterLift: afterLift.rows[0]?.confirmOpen,
      activeAfterLift: afterLift.activeElement,
    }
  }, { interceptHoldTimers: false, mobile: true, mobileViewport: true, width: 390, height: 844 }))

  results.push(await runCase('2e_realtime_900ms_touch_409_mobile_no_viewport', 'witness', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: '409' })`)
    const rA = await page.rect(`#close-${TASK_A}`)
    await page.touchStart([{ id: 0, x: rA.cx, y: rA.cy }])
    await delay(1050)
    const beforeLift = await page.snapshot()
    await page.touchEnd([{ id: 0, x: rA.cx, y: rA.cy }])
    await delay(450)
    await page.raf(2)
    const afterLift = await page.snapshot()
    const passed = beforeLift.posts.length === 1 && afterLift.rows[0]?.confirmOpen === false
    return {
      passed,
      postsBeforeLift: beforeLift.posts.length,
      confirmOpenAfterLift: afterLift.rows[0]?.confirmOpen,
      activeAfterLift: afterLift.activeElement,
    }
  }, { interceptHoldTimers: false, mobile: true, mobileViewport: false, width: 390, height: 844 }))

  // --- Group 3: Second task losing its place after Task A 200 OK ---
  results.push(await runCase('3a_taskA_200_unmounts_section_and_drops_taskB_typing_focus', 'witness', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs(`document.querySelector('#close-${TASK_A}').focus()`)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await page.keyUp(' ', 'Space', 32)
    await delay(40)
    await page.evalJs(`document.querySelector('#walk-${TASK_B}').focus()`)
    await page.keyPress('!', 'Digit1', 49, 8, '!')
    await page.raf(2)
    await page.evalJs('window.__SWEEP.holdNextGet()')
    await page.evalJs('window.__SWEEP.resolvePost(0, { status: 200 })')
    await delay(50)
    await page.raf(2)
    const duringReread = await page.snapshot()
    await page.evalJs('window.__SWEEP.releaseGet()')
    await delay(60)
    await page.raf(2)
    const afterReread = await page.snapshot()
    const passed = duringReread.sectionPresent === true
      && Boolean(duringReread.activeElement?.includes(`walk-${TASK_B}`))
      && Boolean(afterReread.activeElement?.includes(`walk-${TASK_B}`))
    return {
      passed,
      sectionPresentDuringReread: duringReread.sectionPresent,
      activeDuringReread: duringReread.activeElement,
      activeAfterReread: afterReread.activeElement,
    }
  }))

  results.push(await runCase('3b_taskA_200_kills_taskB_active_hold', 'witness', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_B}', { mode: '200' })`)
    await page.evalJs(`document.querySelector('#close-${TASK_A}').focus()`)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await page.keyUp(' ', 'Space', 32)
    await delay(40)
    await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.resolvePost(0, { status: 200 })')
    await delay(80)
    await page.raf(2)
    const after200 = await page.snapshot()
    await page.keyUp(' ', 'Space', 32)
    const passed = after200.rows[0]?.holding === true && after200.liveTimers.length === 1
    return {
      passed,
      taskBHoldingAfter200: after200.rows[0]?.holding ?? null,
      liveTimersAfter200: after200.liveTimers.length,
      activeAfter200: after200.activeElement,
    }
  }))

  results.push(await runCase('3c_taskA_200_wipes_taskB_confirmstep', 'witness', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs(`document.querySelector('#close-${TASK_A}').focus()`)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await page.keyUp(' ', 'Space', 32)
    await delay(40)
    await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
    await page.pressEnterNative()
    await page.raf(2)
    const before200 = await page.snapshot()
    await page.evalJs('window.__SWEEP.resolvePost(0, { status: 200 })')
    await delay(80)
    await page.raf(2)
    const after200 = await page.snapshot()
    const passed = before200.rows[1]?.confirmOpen === true && after200.rows[0]?.confirmOpen === true
    return {
      passed,
      taskBConfirmBefore200: before200.rows[1]?.confirmOpen ?? null,
      taskBConfirmAfter200: after200.rows[0]?.confirmOpen ?? null,
      activeAfter200: after200.activeElement,
    }
  }))

  results.push(await runCase('3d_taskA_200_standalone_wipes_taskB_draft', 'witness', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs(`document.querySelector('#close-${TASK_A}').focus()`)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await page.keyUp(' ', 'Space', 32)
    await delay(40)
    await page.evalJs(`document.querySelector('#walk-${TASK_B}').focus()`)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.resolvePost(0, { status: 200 })')
    await delay(80)
    await page.raf(2)
    const after = await page.snapshot()
    const passed = after.rows[0]?.inputValue === REASON_B && after.activeElement !== 'body'
    return {
      passed,
      taskBDraftAfter: after.rows[0]?.inputValue ?? null,
      activeAfter: after.activeElement,
    }
  }, { useMemory: false }))

  results.push(await runCase('3e_taskA_200_normal_close_focus_and_live_region', 'witness', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: '200' })`)
    await page.evalJs(`document.querySelector('#close-${TASK_A}').focus()`)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await page.keyUp(' ', 'Space', 32)
    await delay(80)
    await page.raf(2)
    const afterA = await page.snapshot()
    const axAfterA = await page.getAXSnapshot()
    const axLiveAfterA = axAfterA.filter((n) => n.role === 'status' || n.live)
    const passed = afterA.activeElement !== 'body' && axLiveAfterA.length > 0
    return {
      passed,
      activeAfterTaskA200: afterA.activeElement,
      rowsRemaining: afterA.rows.length,
      axLiveAfterACount: axLiveAfterA.length,
    }
  }))

  const passedCount = results.filter((r) => r.status === 'PASS').length
  const failedCount = results.filter((r) => r.status === 'FAIL').length
  const errorCount = results.filter((r) => r.status === 'ERROR').length

  if (JSON_MODE) {
    console.log(JSON.stringify({
      summary: { passed: passedCount, failed: failedCount, errors: errorCount, total: results.length },
      results,
    }, null, 2))
  } else {
    for (const r of results) {
      const { name, kind, status, passed: _p, ...detail } = r
      console.log(`[${status}] (${kind}) ${name} ${JSON.stringify(detail)}`)
    }
    console.log(`SUMMARY: ${passedCount} passed, ${failedCount} failed, ${errorCount} errors (${results.length} total)`)
  }

  process.exit(failedCount === 0 && errorCount === 0 ? 0 : 1)
}

main().catch((err) => {
  console.error(err)
  process.exit(2)
})
