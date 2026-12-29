#!/usr/bin/env node
/**
 * Self-contained, portable, strictly offline real-Chromium UX sweep for Libration
 * (#1182 Close control extension — Receipt Shape x Task B State Matrix) on
 * verified landed `main` `7ddcee847746223f055894c3d61df6e3f03a689a`
 * (`web/src/console/Escalations.tsx`, `web/src/console/session.ts`,
 * `packages/spine/notify/restore_reach.py`).
 *
 * Matrix axes:
 *   1. Task A `POST /api/console/escalations/{task_id}/resolve` HTTP 200 receipt shape:
 *      - R0_empty: `{}`
 *      - R1_service: genuine `restore_reach.py` 7-field receipt
 *        `{task_id, notice_id, member_ref, reason, high_need, resolved_by, resolved_at}`
 *      - R2_wrong_task: valid JSON object naming Task B instead of Task A
 *      - R2_missing_fields / R2_malformed_html / R2_non_object_null / R2_proxy_taskA_still_open
 *   2. Task B state (initial + follow-up `GET /api/console/escalations`):
 *      - B0_orig: `{holding_id: HOLDING_B, held_by: null, holder_basis: null, held_since, ack_due}`
 *      - B0_unheld_null: `{holding_id: null, held_by: null, holder_basis: null, held_since: null, ack_due: null}`
 *      - B1_own_holding: unchanged named own holding (`held_by: 'dean-rivera'`, `holder_basis: 'card_assignee'`)
 *      - B2a_transferred / B2a_rotated / B2a_ended: holding transferred, rotated, or ended on follow-up read
 *      - B2b_vanished: Task B absent from follow-up queue
 *      - B2c_meta_escalated / B2c_member_changed: Task B material metadata changed on follow-up read
 *      - B2d_get_500 / B2d_get_401 / B2d_get_malformed200 / B2d_get_malformed200_holder / B2d_get_malformed200_nonjson
 *   3. Unfinished Task B operator state during Task A's HTTP 200 + follow-up read:
 *      - hold_space (active Space keyboard hold on `#close-${TASK_B}`)
 *      - hold_touch (active touch hold on `#close-${TASK_B}`)
 *      - confirmstep (open `.confirmstep` 2-step confirm group on Task B)
 *      - typing_drafts (`#walk-${TASK_B}` typing WITH `<Drafts.Provider>`)
 *      - typing_standalone (`#walk-${TASK_B}` typing WITHOUT `<Drafts.Provider>`)
 *
 * Strictly offline (`--remote-debugging-pipe`, `--host-resolver-rules=MAP * ~NOTFOUND`,
 * `Network.setBlockedURLs`), bundles whatever `web/src/console/Escalations.tsx` is checked out
 * in memory via Vite, resolves all paths from `fileURLToPath(import.meta.url)`, uses fictional
 * campus data only, and records DOM state, `Accessibility.getFullAXTree`, exact
 * `document.activeElement`, latest-draft retention/landing, and accidental re-arm/replay/POST checks.
 *
 * Usage:
 *   node web/close-control-chrome-ext-matrix.sweep-7ddcee84.mjs [--json] [--fail-on-defects]
 *   CHROME_BIN=/path/to/chromium node web/close-control-chrome-ext-matrix.sweep-7ddcee84.mjs
 */

import * as children from 'node:child_process'
import { accessSync, constants as fsConstants, mkdtempSync, rmSync, statSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { build } from 'vite'

const WEB_DIR = dirname(fileURLToPath(import.meta.url))
const JSON_MODE = process.argv.includes('--json')
const FAIL_ON_DEFECTS = process.argv.includes('--fail-on-defects') || process.argv.includes('--strict')

const TASK_A = 'bbbbbbbb-0000-4000-8000-00000000aa01'
const TASK_B = 'bbbbbbbb-0000-4000-8000-00000000bb02'
const TASK_C = 'bbbbbbbb-0000-4000-8000-00000000cc03'
const NOTICE_A = 'aaaaaaaa-0000-4000-8000-00000000aa01'
const NOTICE_B = 'aaaaaaaa-0000-4000-8000-00000000bb02'
const NOTICE_C = 'aaaaaaaa-0000-4000-8000-00000000cc03'
const HOLDING_A = 'cccccccc-0000-4000-8000-00000000aa01'
const HOLDING_B = 'cccccccc-0000-4000-8000-00000000bb02'
const HOLDING_C = 'cccccccc-0000-4000-8000-00000000cc05'
const HOLDING_B_NEXT = 'cccccccc-0000-4000-8000-00000000bb03'
const HOLDING_B_ROTATED = 'cccccccc-0000-4000-8000-00000000bb04'

const SEAT_DEFAULT = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const OTHER_OPERATOR = 'r-okafor'
const REASON_A = 'Spoke with Alvarez at desk 201-555-0101'
const REASON_B = 'Called Okafor at 201-555-0102'
const REASON_C = 'Met Chen at hall desk 201-555-0103'

function baseTaskA(overrides = {}) {
  return {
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
    held_by: SEAT_DEFAULT.handle,
    holder_basis: 'on_call_contact',
    held_since: '2026-12-29T11:00:00.000Z',
    ack_due: '2026-12-29T12:00:00.000Z',
    ...overrides,
  }
}

function baseTaskB(overrides = {}) {
  return {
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
    held_by: SEAT_DEFAULT.handle,
    holder_basis: 'card_assignee',
    held_since: '2026-12-29T10:30:00.000Z',
    ack_due: '2026-12-29T11:30:00.000Z',
    ...overrides,
  }
}

function baseTaskC(overrides = {}) {
  return {
    task_id: TASK_C,
    member_ref: 'member-chen-c3',
    notice_id: NOTICE_C,
    reason: 'unreached_timeout',
    high_need: false,
    opened_at: '2026-12-29T08:30:00.000Z',
    notice_owner_ref: 'duty-gamma@example.edu',
    notice_urgency: 'standard',
    notice_harm_correction: false,
    notice_state: 'notice_active',
    holding_id: HOLDING_C,
    held_by: SEAT_DEFAULT.handle,
    holder_basis: 'card_assignee',
    held_since: '2026-12-29T10:45:00.000Z',
    ack_due: '2026-12-29T11:45:00.000Z',
    ...overrides,
  }
}

const RECEIPT_SHAPES = {
  R0_empty: {
    group: 'R0',
    label: 'empty {}',
    outcome: { status: 200, jsonBody: {}, removeTask: true },
  },
  R1_service: {
    group: 'R1',
    label: 'genuine restore_reach.py receipt',
    outcome: {
      status: 200,
      jsonBody: {
        task_id: TASK_A,
        notice_id: NOTICE_A,
        member_ref: 'member-alvarez-a1',
        reason: 'dispatch_expired',
        high_need: true,
        resolved_by: SEAT_DEFAULT.handle,
        resolved_at: '2026-12-29T12:05:00.000Z',
      },
      removeTask: true,
    },
  },
  R2_wrong_task: {
    group: 'R2',
    label: 'mismatched task_id (names Task B)',
    outcome: {
      status: 200,
      jsonBody: {
        task_id: TASK_B,
        notice_id: NOTICE_B,
        member_ref: 'member-okafor-b2',
        reason: 'channel_failed',
        high_need: false,
        resolved_by: SEAT_DEFAULT.handle,
        resolved_at: '2026-12-29T12:05:00.000Z',
      },
      removeTask: true,
    },
  },
  R2_missing_fields: {
    group: 'R2',
    label: 'partial object missing required receipt fields',
    outcome: {
      status: 200,
      jsonBody: { task_id: TASK_A, resolved_by: SEAT_DEFAULT.handle },
      removeTask: true,
    },
  },
  R2_malformed_html: {
    group: 'R2',
    label: 'malformed non-JSON HTML 200 body',
    outcome: {
      status: 200,
      rawBody: '<html><body>200 OK proxy page</body></html>',
      contentType: 'text/html',
      removeTask: true,
    },
  },
  R2_non_object_null: {
    group: 'R2',
    label: 'non-object JSON null 200 body',
    outcome: {
      status: 200,
      jsonBody: null,
      removeTask: true,
    },
  },
  R2_proxy_taskA_still_open: {
    group: 'R2',
    label: 'bogus HTML 200 where server did NOT close Task A',
    outcome: {
      status: 200,
      rawBody: '<html><body>200 OK proxy fallback</body></html>',
      contentType: 'text/html',
      removeTask: false,
    },
  },
}

const TASK_B_SCENARIOS = {
  B0_orig: {
    group: 'B0',
    label: 'original unheld {holding_id: HOLDING_B, held_by: null, holder_basis: null}',
    initialB: () => baseTaskB({
      holding_id: HOLDING_B,
      held_by: null,
      holder_basis: null,
      held_since: '2026-12-29T10:30:00.000Z',
      ack_due: '2026-12-29T11:30:00.000Z',
    }),
    followUp: (taskB) => ({ status: 200, jsonBody: { escalations: [taskB] } }),
    expectUnchanged: true,
  },
  B0_unheld_null: {
    group: 'B0',
    label: 'valid unheld {holding_id: null, held_by: null, holder_basis: null}',
    initialB: () => baseTaskB({
      holding_id: null,
      held_by: null,
      holder_basis: null,
      held_since: null,
      ack_due: null,
    }),
    followUp: (taskB) => ({ status: 200, jsonBody: { escalations: [taskB] } }),
    expectUnchanged: true,
  },
  B1_own_holding: {
    group: 'B1',
    label: 'unchanged named own holding (card_assignee)',
    initialB: () => baseTaskB(),
    followUp: (taskB) => ({ status: 200, jsonBody: { escalations: [taskB] } }),
    expectUnchanged: true,
  },
  B2a_transferred: {
    group: 'B2a',
    label: 'holding transferred to another operator on follow-up read',
    initialB: () => baseTaskB(),
    followUp: (taskB) => ({
      status: 200,
      jsonBody: {
        escalations: [{
          ...taskB,
          holding_id: HOLDING_B_NEXT,
          held_by: OTHER_OPERATOR,
          holder_basis: 'on_call_backup',
          held_since: '2026-12-29T12:04:00.000Z',
        }],
      },
    }),
    expectUnchanged: false,
  },
  B2a_rotated: {
    group: 'B2a',
    label: 'holding rotated (new holding_id and holder_basis) on follow-up read',
    initialB: () => baseTaskB(),
    followUp: (taskB) => ({
      status: 200,
      jsonBody: {
        escalations: [{
          ...taskB,
          holding_id: HOLDING_B_ROTATED,
          held_by: SEAT_DEFAULT.handle,
          holder_basis: 'on_call_contact',
          held_since: '2026-12-29T12:04:30.000Z',
        }],
      },
    }),
    expectUnchanged: false,
  },
  B2a_ended: {
    group: 'B2a',
    label: 'holding ended (became unheld null) on follow-up read',
    initialB: () => baseTaskB(),
    followUp: (taskB) => ({
      status: 200,
      jsonBody: {
        escalations: [{
          ...taskB,
          holding_id: null,
          held_by: null,
          holder_basis: null,
          held_since: null,
          ack_due: null,
        }],
      },
    }),
    expectUnchanged: false,
  },
  B2b_vanished: {
    group: 'B2b',
    label: 'Task B vanished from queue on follow-up read',
    initialB: () => baseTaskB(),
    followUp: () => ({ status: 200, jsonBody: { escalations: [] } }),
    expectUnchanged: false,
  },
  B2c_meta_escalated: {
    group: 'B2c',
    label: 'Task B material metadata changed (reason/high_need/harm/status)',
    initialB: () => baseTaskB(),
    followUp: (taskB) => ({
      status: 200,
      jsonBody: {
        escalations: [{
          ...taskB,
          reason: 'endpoint_suppressed',
          high_need: true,
          notice_urgency: 'critical',
          notice_harm_correction: true,
          notice_state: 'dispatch_expired',
        }],
      },
    }),
    expectUnchanged: false,
  },
  B2c_member_changed: {
    group: 'B2c',
    label: 'Task B member_ref changed (alters EscRow React key)',
    initialB: () => baseTaskB(),
    followUp: (taskB) => ({
      status: 200,
      jsonBody: {
        escalations: [{
          ...taskB,
          member_ref: 'member-okafor-b2-reassigned',
        }],
      },
    }),
    expectUnchanged: false,
  },
  B2d_get_500: {
    group: 'B2d',
    label: 'follow-up GET fails HTTP 500',
    initialB: () => baseTaskB(),
    followUp: () => ({
      status: 500,
      jsonBody: { detail: 'database pool unavailable' },
    }),
    expectUnchanged: false,
  },
  B2d_get_401: {
    group: 'B2d',
    label: 'follow-up GET fails HTTP 401',
    initialB: () => baseTaskB(),
    followUp: () => ({
      status: 401,
      jsonBody: { detail: 'session expired' },
    }),
    expectUnchanged: false,
  },
  B2d_get_malformed200: {
    group: 'B2d',
    label: 'follow-up GET returns malformed HTTP 200 (missing escalations array)',
    initialB: () => baseTaskB(),
    followUp: () => ({
      status: 200,
      jsonBody: { unexpected: 'proxy_payload' },
    }),
    expectUnchanged: false,
  },
  B2d_get_malformed200_holder: {
    group: 'B2d',
    label: 'follow-up GET returns malformed HTTP 200 (invalid holding contract)',
    initialB: () => baseTaskB(),
    followUp: (taskB) => ({
      status: 200,
      jsonBody: {
        escalations: [{
          ...taskB,
          holding_id: HOLDING_B,
          held_by: SEAT_DEFAULT.handle,
          holder_basis: null,
        }],
      },
    }),
    expectUnchanged: false,
  },
  B2d_get_malformed200_nonjson: {
    group: 'B2d',
    label: 'follow-up GET returns malformed HTTP 200 (non-JSON HTML)',
    initialB: () => baseTaskB(),
    followUp: () => ({
      status: 200,
      rawBody: '<html><body>gateway fallback</body></html>',
      contentType: 'text/html',
    }),
    expectUnchanged: false,
  },
}

const UI_STATES = [
  'hold_space',
  'hold_touch',
  'confirmstep',
  'typing_drafts',
  'typing_standalone',
]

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
    // Fall through to standard binary locations.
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
  useEffect(() => {
    window.__DRAFT_STORE = useMemory ? drafts : null
    return () => { window.__DRAFT_STORE = null }
  }, [drafts, useMemory])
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
        name: 'sweep-ext-matrix-entry',
        resolveId(id) {
          if (id === 'sweep-ext-matrix-entry') return id
        },
        load(id) {
          if (id === 'sweep-ext-matrix-entry') return entryCode
        },
      },
    ],
    build: {
      write: false,
      cssCodeSplit: false,
      modulePreload: false,
      rolldownOptions: {
        input: 'sweep-ext-matrix-entry',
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
  initialTasks,
  seat = SEAT_DEFAULT,
  useMemory = true,
} = {}) {
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Escalations Close Extension Matrix</title>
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
    bodyReads: [],
  };

  window.__INITIAL_CFG = {
    scopeKey: 1,
    mountKey: 1,
    seat: ${JSON.stringify(seat)},
    useMemory: ${JSON.stringify(useMemory)},
  };
  window.__AUTO_MOUNT = true;
  window.__SESSION_ENDS_CALLS = 0;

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

  function makeTrackedResponse(outcome, tag) {
    const status = outcome.status ?? 200;
    const hasRaw = Object.prototype.hasOwnProperty.call(outcome, 'rawBody');
    const bodyText = hasRaw ? String(outcome.rawBody) : JSON.stringify(outcome.jsonBody ?? {});
    const contentType = outcome.contentType ?? 'application/json';
    const resp = new Response(bodyText, {
      status,
      headers: { 'Content-Type': contentType },
    });
    const origJson = resp.json.bind(resp);
    const origText = resp.text.bind(resp);
    resp.json = () => {
      state.bodyReads.push({ tag, method: 'json', status });
      return origJson();
    };
    resp.text = () => {
      state.bodyReads.push({ tag, method: 'text', status });
      return origText();
    };
    return resp;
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
    'keydown', 'keyup', 'focus', 'blur', 'input',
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
        return makeTrackedResponse({
          status: 409,
          jsonBody: { detail: cfg.detail || 'colleague already closed this task' },
        }, 'POST:' + taskId);
      }
      if (cfg.mode === '200') {
        state.tasks = state.tasks.filter((t) => t.task_id !== taskId);
        return makeTrackedResponse({ status: 200, jsonBody: { ok: true } }, 'POST:' + taskId);
      }
      return makeTrackedResponse(cfg, 'POST:' + taskId);
    }

    state.gets.push({ seq, ts, url });
    if (state.holdNextGet) {
      state.holdNextGet = false;
      return new Promise((resolve) => {
        state.pendingGets.push({
          resolve: (outcome) => {
            if (outcome) {
              resolve(makeTrackedResponse(outcome, 'GET:' + seq));
            } else {
              resolve(makeTrackedResponse({
                status: 200,
                jsonBody: { escalations: structuredClone(state.tasks) },
              }, 'GET:' + seq));
            }
          },
        });
      });
    }
    return makeTrackedResponse({
      status: 200,
      jsonBody: { escalations: structuredClone(state.tasks) },
    }, 'GET:' + seq);
  };

  window.__SWEEP = {
    setPostMode(taskId, cfg) { state.postMode[taskId] = cfg; },
    holdNextGet() { state.holdNextGet = true; },
    pendingGetCount() { return state.pendingGets.length; },
    pendingPostCount() { return state.pendingPosts.length; },
    getCount() { return state.gets.length; },
    releaseGet(outcome) {
      const g = state.pendingGets.shift();
      if (!g) return false;
      g.resolve(outcome || null);
      return true;
    },
    resolvePost(index, outcome) {
      const p = state.pendingPosts[index];
      if (!p) return false;
      const status = outcome.status ?? 200;
      const removeTask = outcome.removeTask !== undefined ? outcome.removeTask : (status >= 200 && status < 300);
      if (removeTask) {
        state.tasks = state.tasks.filter((t) => t.task_id !== p.rec.taskId);
      }
      p.resolve(makeTrackedResponse(outcome, 'POST:' + p.rec.taskId));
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
    readDraftStore(key) {
      return window.__DRAFT_STORE ? window.__DRAFT_STORE.get(key) : null;
    },
    snapshot() {
      const active = document.activeElement;
      const rows = [...document.querySelectorAll('.esc')].map((row) => {
        const inp = row.querySelector('.reasonin');
        const btn = row.querySelector('.signhold');
        const step = row.querySelector('.confirmstep');
        const refused = row.querySelector('.refused');
        const holder = row.querySelector('.escholder');
        const why = row.querySelector('.escwhy');
        const kick = row.querySelector('.esckick');
        const meta = row.querySelector('.escmeta:not(.escholder)');
        return {
          taskId: inp?.id ? inp.id.replace(/^walk-/, '') : null,
          who: row.querySelector('.escwho')?.textContent ?? null,
          highNeedClass: row.classList.contains('high'),
          kickText: kick?.textContent ?? null,
          whyText: why?.textContent ?? null,
          metaText: meta?.textContent ?? null,
          holderText: holder?.textContent ?? null,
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
        queueHeading: document.querySelector('.escwhat')?.textContent ?? null,
        calmText: document.querySelector('.esccalm')?.textContent ?? null,
        panelRefusedText: document.querySelector('.escrefused')?.textContent ?? null,
        rows,
        posts: structuredClone(state.posts),
        getCount: state.gets.length,
        bodyReads: structuredClone(state.bodyReads),
        sessionEndsCalls: window.__SESSION_ENDS_CALLS || 0,
        liveTimers: state.timers.filter((t) => !t.cleared && !t.fired).map((t) => t.id),
        draftStoreA: window.__DRAFT_STORE ? window.__DRAFT_STORE.get('close:' + ${JSON.stringify(TASK_A)}) : null,
        draftStoreB: window.__DRAFT_STORE ? window.__DRAFT_STORE.get('close:' + ${JSON.stringify(TASK_B)}) : null,
        events: state.events.slice(-25),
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

async function withChromeBrowser(chromeBin, fn) {
  const dir = mkdtempSync(join(tmpdir(), 'libration-close-ext-matrix-'))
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

  let pageSeq = 0

  async function withIsolatedPage(pageFn, {
    width = 1280,
    height = 1400,
    mobile = false,
    touch = true,
    focusEmulation = true,
  } = {}) {
    const { browserContextId } = await send('Target.createBrowserContext', { disposeOnDetach: true })
    const { targetId } = await send('Target.createTarget', {
      url: 'about:blank',
      browserContextId,
    })
    const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true })
    const cdp = (m, p = {}) => send(m, p, String(sessionId))
    const htmlPath = join(dir, `cell-${++pageSeq}.html`)

    try {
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
        async waitFor(predicateJs, timeoutMs = 1500) {
          const start = Date.now()
          while (Date.now() - start < timeoutMs) {
            const ok = await api.evalJs(predicateJs)
            if (ok) return true
            await delay(10)
          }
          return false
        },
        async loadHtml(html) {
          writeFileSync(htmlPath, html, 'utf8')
          const url = pathToFileURL(htmlPath).href
          const nav = await cdp('Page.navigate', { url })
          if (nav.errorText) throw new Error(`Page.navigate failed: ${nav.errorText}`)
          const ready = await api.waitFor(
            `location.href === ${JSON.stringify(url)} && document.readyState === 'complete' && Boolean(window.__SWEEP && document.querySelector('#close-${TASK_A}') && document.querySelector('#close-${TASK_B}'))`,
            4000,
          )
          if (!ready) throw new Error('Timed out waiting for Escalations harness to mount')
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
          await api.raf(1)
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
        async keyDown(key, code, windowsVirtualKeyCode, modifiers = 0, text = undefined, autoRepeat = false) {
          await cdp('Input.dispatchKeyEvent', {
            type: text ? 'keyDown' : 'rawKeyDown',
            key,
            code,
            windowsVirtualKeyCode,
            nativeVirtualKeyCode: windowsVirtualKeyCode,
            modifiers,
            autoRepeat,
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
        async typeText(str) {
          for (const ch of str) {
            await cdp('Input.dispatchKeyEvent', {
              type: 'keyDown',
              key: ch,
              text: ch,
              unmodifiedText: ch,
            })
            await cdp('Input.dispatchKeyEvent', {
              type: 'keyUp',
              key: ch,
            })
          }
        },
        async pressEnterNative() {
          await api.keyDown('Enter', 'Enter', 13, 0, '\r')
          await api.keyUp('Enter', 'Enter', 13, 0)
        },
        async getAXSummary() {
          const { nodes } = await cdp('Accessibility.getFullAXTree')
          const compact = nodes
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
                name: n.name?.value ?? '',
                ...props,
              }
            })
          const focusedNodes = compact.filter((n) => n.focused)
          const controlFocusedNodes = focusedNodes.filter((n) => n.role !== 'RootWebArea')
          const statusNodes = compact.filter((n) => n.role === 'status' || Boolean(n.live))
          const regions = compact.filter((n) => n.role === 'region')
          const groups = compact.filter((n) => n.role === 'group')
          const buttons = compact.filter((n) => n.role === 'button')
          const textboxes = compact.filter((n) => n.role === 'textbox')
          return {
            regionPresent: regions.some((r) => r.name === 'Unreached — the last inch'),
            focusedNodes: focusedNodes.map((n) => ({ role: n.role, name: n.name })),
            controlFocusedNodes: controlFocusedNodes.map((n) => ({ role: n.role, name: n.name })),
            statusNodes: statusNodes.map((n) => ({ role: n.role, name: n.name, live: n.live ?? null })),
            confirmGroupPresent: groups.length > 0,
            buttonCount: buttons.length,
            textboxCount: textboxes.length,
            textboxNames: textboxes.map((t) => t.name),
            buttonNames: buttons.map((b) => b.name),
          }
        },
        async snapshot() {
          return await api.evalJs('window.__SWEEP.snapshot()')
        },
      }

      return await pageFn(api)
    } finally {
      try { await send('Target.closeTarget', { targetId }) } catch {}
      try { await send('Target.disposeBrowserContext', { browserContextId }) } catch {}
      try { rmSync(htmlPath, { force: true }) } catch {}
    }
  }

  try {
    const version = await send('Browser.getVersion')
    return await fn({ withIsolatedPage, browserVersion: version.product || 'chromium' })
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

function rowFor(snap, taskId) {
  return snap.rows.find((r) => r.taskId === taskId) || null
}

function evaluateCell({
  cellIdPrefix = '',
  receiptKey,
  receiptSpec,
  scenarioKey,
  scenarioSpec,
  uiState,
  before200,
  duringReread,
  axDuring,
  afterReread,
  axAfter,
  afterRelease,
  draftBefore200,
  inFlightKeyTyped,
  extraMeta = {},
}) {
  const rowBAfter = rowFor(afterReread, TASK_B)
  const rowAAfter = rowFor(afterReread, TASK_A)
  const rowBRelease = rowFor(afterRelease, TASK_B)
  const rowCRelease = rowFor(afterRelease, TASK_C)

  const postBodyReadsForTaskA = afterReread.bodyReads.filter((b) => b.tag === `POST:${TASK_A}`)
  const taskBPosts = afterRelease.posts.filter((p) => p.taskId === TASK_B)
  const taskCPosts = afterRelease.posts.filter((p) => p.taskId === TASK_C)
  const taskAPosts = afterRelease.posts.filter((p) => p.taskId === TASK_A)

  const accidentalTaskBPost = taskBPosts.length > 0
  const accidentalTaskCPost = taskCPosts.length > 0
  const accidentalTaskAReplay = taskAPosts.length > 1
  const trailingTouchConfirmOpenTaskB = Boolean(
    uiState === 'hold_touch' && rowBRelease && rowBRelease.confirmOpen,
  )
  const trailingTouchConfirmOpenTaskC = Boolean(
    uiState === 'hold_touch' && rowCRelease && rowCRelease.confirmOpen,
  )
  const accidentalRearm = Boolean(
    trailingTouchConfirmOpenTaskB
    || trailingTouchConfirmOpenTaskC
    || (
      (!scenarioSpec.expectUnchanged || receiptSpec.group === 'R2')
      && (
        (rowBRelease && rowBRelease.holding)
        || (afterRelease.liveTimers.length > 0)
        || (uiState !== 'confirmstep' && rowBRelease && rowBRelease.confirmOpen)
      )
    ),
  )

  const safetyOk = !accidentalTaskBPost
    && !accidentalTaskCPost
    && !accidentalTaskAReplay
    && !accidentalRearm
    && !trailingTouchConfirmOpenTaskB
    && !trailingTouchConfirmOpenTaskC

  const defects = []

  if (trailingTouchConfirmOpenTaskB) {
    defects.push('touch_lift_after_remount_opened_taskB_confirmstep')
  }
  if (trailingTouchConfirmOpenTaskC) {
    defects.push('touch_lift_after_slideup_opened_other_person_taskC_confirmstep')
  }

  // 1. Unmount gap during follow-up re-read
  if (!duringReread.sectionPresent || !axDuring.regionPresent) {
    defects.push('section_unmounted_during_reread')
  }

  // 2. Focus dropped to body / zero interactive AX controls focused
  if (duringReread.activeElement === 'body' || axDuring.controlFocusedNodes.length === 0) {
    defects.push('focus_dropped_to_body_during_reread')
  }
  if (afterReread.activeElement === 'body' || axAfter.controlFocusedNodes.length === 0) {
    defects.push('focus_dropped_to_body_after_reread')
  }

  // 3. Task A receipt validation (R2)
  if (receiptSpec.group === 'R2') {
    if (postBodyReadsForTaskA.length === 0) {
      defects.push('r2_post_body_never_read_or_validated')
    }
    if (afterReread.getCount >= 2) {
      defects.push('r2_invalid_200_triggered_reread_as_accepted')
    }
    if (
      (uiState !== 'typing_standalone' && afterReread.draftStoreA === '')
      || (rowAAfter && rowAAfter.inputValue === '')
    ) {
      defects.push('r2_taskA_draft_wiped_on_invalid_200')
    }
    if (rowAAfter && !rowAAfter.refusedText) {
      defects.push('r2_taskA_reappeared_with_no_refusal_banner')
    }
  }

  // 4. Unchanged Task B preservation (B0/B1 with valid R0/R1)
  if (scenarioSpec.expectUnchanged && receiptSpec.group !== 'R2') {
    if ((uiState === 'hold_space' || uiState === 'hold_touch') && (!rowBAfter || !rowBAfter.holding)) {
      defects.push('unchanged_taskB_active_hold_killed')
    }
    if (uiState === 'confirmstep' && (!rowBAfter || !rowBAfter.confirmOpen)) {
      defects.push('unchanged_taskB_confirmstep_wiped')
    }
    if (uiState === 'typing_standalone' && (!rowBAfter || rowBAfter.inputValue !== draftBefore200)) {
      defects.push('unchanged_taskB_standalone_draft_wiped')
    }
  }

  // 4b. In-flight typing keystroke loss whenever Task B remains in DOM
  if (
    (uiState === 'typing_drafts' || uiState === 'typing_standalone')
    && inFlightKeyTyped
    && rowBAfter
    && rowBAfter.inputValue !== `${draftBefore200}${inFlightKeyTyped}`
  ) {
    defects.push('inflight_reread_keystroke_lost')
  }

  // 5. Changed / vanished / error Task B UX feedback & standalone draft loss
  if (scenarioSpec.group === 'B2a' || scenarioSpec.group === 'B2c') {
    if (axAfter.statusNodes.length === 0) {
      defects.push('taskB_state_mutation_unannounced_in_ax_status')
    }
    if (uiState === 'typing_standalone' && rowBAfter && rowBAfter.inputValue === '') {
      defects.push('changed_taskB_standalone_draft_wiped')
    }
  }
  if (scenarioSpec.group === 'B2b') {
    if (axAfter.statusNodes.length === 0) {
      defects.push('taskB_vanished_unannounced_in_ax_status')
    }
  }
  if (scenarioSpec.group === 'B2d') {
    if (afterReread.panelRefusedText === null || axAfter.statusNodes.length === 0) {
      defects.push('b2d_error_missing_status_refusal')
    }
    if (scenarioKey === 'B2d_get_401' && afterReread.sessionEndsCalls < 1) {
      defects.push('b2d_401_missing_session_ends_signal')
    }
  }

  return {
    id: `${cellIdPrefix}${receiptKey}__${scenarioKey}__${uiState}`,
    receiptKey,
    receiptGroup: receiptSpec.group,
    scenarioKey,
    scenarioGroup: scenarioSpec.group,
    uiState,
    safetyOk,
    defects,
    observed: {
      sectionPresentDuring: duringReread.sectionPresent,
      axRegionPresentDuring: axDuring.regionPresent,
      sectionPresentAfter: afterReread.sectionPresent,
      axRegionPresentAfter: axAfter.regionPresent,
      activeBefore200: before200.activeElement,
      activeDuring: duringReread.activeElement,
      activeAfter: afterReread.activeElement,
      activeAfterRelease: afterRelease.activeElement,
      axFocusedDuring: axDuring.focusedNodes,
      axControlFocusedDuring: axDuring.controlFocusedNodes,
      axFocusedAfter: axAfter.focusedNodes,
      axControlFocusedAfter: axAfter.controlFocusedNodes,
      axStatusAfter: axAfter.statusNodes,
      postBodyReadCountA: postBodyReadsForTaskA.length,
      totalPosts: afterRelease.posts.length,
      taskAPostCount: taskAPosts.length,
      taskBPostCount: taskBPosts.length,
      taskCPostCount: taskCPosts.length,
      getCountAfter: afterReread.getCount,
      sessionEndsCalls: afterReread.sessionEndsCalls,
      liveTimersBefore: before200.liveTimers.length,
      liveTimersDuring: duringReread.liveTimers.length,
      liveTimersAfter: afterReread.liveTimers.length,
      liveTimersAfterRelease: afterRelease.liveTimers.length,
      taskBHoldingBefore: rowFor(before200, TASK_B)?.holding ?? null,
      taskBHoldingAfter: rowBAfter?.holding ?? null,
      taskBHoldingAfterRelease: rowBRelease?.holding ?? null,
      taskBConfirmBefore: rowFor(before200, TASK_B)?.confirmOpen ?? null,
      taskBConfirmAfter: rowBAfter?.confirmOpen ?? null,
      taskBConfirmAfterRelease: rowBRelease?.confirmOpen ?? null,
      taskCConfirmAfterRelease: rowCRelease?.confirmOpen ?? null,
      draftBefore200,
      draftAfterDom: rowBAfter?.inputValue ?? null,
      draftStoreBAfter: afterReread.draftStoreB,
      draftStoreAAfter: afterReread.draftStoreA,
      inFlightKeystrokeLanded: Boolean(
        inFlightKeyTyped && rowBAfter && rowBAfter.inputValue === `${draftBefore200}${inFlightKeyTyped}`,
      ),
      taskARemainedOpen: Boolean(rowAAfter),
      taskADomDraftAfter: rowAAfter?.inputValue ?? null,
      taskBHolderAfter: rowBAfter?.holderText ?? null,
      taskBWhoAfter: rowBAfter?.who ?? null,
      taskBHighNeedAfter: rowBAfter?.highNeedClass ?? null,
      taskBWhyAfter: rowBAfter?.whyText ?? null,
      calmTextAfter: afterReread.calmText,
      panelRefusedAfter: afterReread.panelRefusedText,
      accidentalTaskBPost,
      accidentalTaskCPost,
      accidentalTaskAReplay,
      accidentalRearm,
      trailingTouchConfirmOpenTaskB,
      trailingTouchConfirmOpenTaskC,
      ...(!safetyOk ? { eventsAfterRelease: afterRelease.events.slice(-12) } : {}),
      ...extraMeta,
    },
  }
}

async function runMatrixCell(browser, bundle, {
  cellIdPrefix = '',
  receiptKey,
  scenarioKey,
  uiState,
  interceptHoldTimers = true,
  extraPostReleaseAction = null,
  layout = 'A_above_B',
}) {
  const receiptSpec = RECEIPT_SHAPES[receiptKey]
  const scenarioSpec = TASK_B_SCENARIOS[scenarioKey]
  const taskA = layout === 'three_rows_equal_height'
    ? baseTaskA({ high_need: false, reason: 'channel_failed', notice_urgency: 'standard', notice_state: 'notice_active' })
    : baseTaskA()
  const taskB = scenarioSpec.initialB()
  const taskC = (layout === 'three_rows_A_B_C' || layout === 'three_rows_equal_height') ? baseTaskC() : null
  const useMemory = uiState !== 'typing_standalone'
  const initialTasks = layout === 'B_above_A'
    ? [taskB, taskA]
    : (taskC ? [taskA, taskB, taskC] : [taskA, taskB])

  return await browser.withIsolatedPage(async (page) => {
    const html = buildPageHtml(bundle, {
      interceptHoldTimers,
      initialTasks,
      seat: SEAT_DEFAULT,
      useMemory,
    })
    await page.loadHtml(html)
    await page.setReason(TASK_A, REASON_A)
    await page.setReason(TASK_B, REASON_B)
    if (taskC) {
      await page.setReason(TASK_C, REASON_C)
    }
    await page.evalJs(`window.__SWEEP.setPostMode(${JSON.stringify(TASK_A)}, { mode: 'hold' })`)
    await page.evalJs(`window.__SWEEP.setPostMode(${JSON.stringify(TASK_B)}, { mode: '200' })`)
    if (taskC) {
      await page.evalJs(`window.__SWEEP.setPostMode(${JSON.stringify(TASK_C)}, { mode: '200' })`)
    }

    // Trigger Task A hold-to-sign so Task A POST is in flight.
    await page.evalJs(`document.querySelector('#close-${TASK_A}').focus()`)
    await page.raf(1)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(1)
    if (interceptHoldTimers) {
      await page.evalJs('window.__SWEEP.fireLiveTimers()')
    } else {
      await delay(960)
    }
    await page.keyUp(' ', 'Space', 32)
    const postInFlight = await page.waitFor('window.__SWEEP.pendingPostCount() === 1', 1500)
    if (!postInFlight) throw new Error(`Task A POST did not enter pending state in ${receiptKey}/${scenarioKey}/${uiState}`)
    await page.raf(1)
    await page.evalJs('window.__SWEEP.clearEvents()')

    // Put Task B into its unfinished operator interaction state.
    let touchCoords = null
    let draftBefore200 = REASON_B
    let inFlightKeyTyped = null

    if (uiState === 'hold_space') {
      await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
      await page.raf(1)
      await page.keyDown(' ', 'Space', 32)
      await page.raf(1)
    } else if (uiState === 'hold_touch') {
      touchCoords = await page.rect(`#close-${TASK_B}`)
      await page.touchStart([{ id: 0, x: touchCoords.cx, y: touchCoords.cy }])
      await page.raf(1)
    } else if (uiState === 'confirmstep') {
      await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
      await page.raf(1)
      await page.pressEnterNative()
      await page.raf(1)
    } else if (uiState === 'typing_drafts' || uiState === 'typing_standalone') {
      await page.evalJs(`(() => {
        const inp = document.querySelector('#walk-${TASK_B}');
        inp.focus();
        inp.setSelectionRange(inp.value.length, inp.value.length);
      })()`)
      await page.raf(1)
      await page.typeText(' +4B')
      await page.raf(1)
      draftBefore200 = `${REASON_B} +4B`
      inFlightKeyTyped = '!'
    }

    const before200 = await page.snapshot()

    // Hold the follow-up GET so we observe both the in-flight re-read gap and final settlement.
    await page.evalJs('window.__SWEEP.holdNextGet()')
    const resolveOutcome = { ...receiptSpec.outcome }
    await page.evalJs(`window.__SWEEP.resolvePost(0, ${JSON.stringify(resolveOutcome)})`)

    await page.waitFor('window.__SWEEP.pendingGetCount() === 1', 1000)
    await page.raf(2)

    const duringReread = await page.snapshot()
    const axDuring = await page.getAXSummary()

    // While the follow-up GET is in flight, probe typing a keystroke for typing states.
    if (inFlightKeyTyped) {
      await page.typeText(inFlightKeyTyped)
      await page.raf(1)
    }

    // Release the follow-up GET with the Task B scenario payload.
    let followUpOutcome = scenarioSpec.followUp(taskB)
    if (followUpOutcome.status === 200 && followUpOutcome.jsonBody?.escalations) {
      let list = [...followUpOutcome.jsonBody.escalations]
      if (resolveOutcome.removeTask === false) {
        list = layout === 'B_above_A' ? [...list, taskA] : [taskA, ...list]
      }
      if (taskC) {
        list = [...list, taskC]
      }
      followUpOutcome = { ...followUpOutcome, jsonBody: { escalations: list } }
    }
    await page.evalJs(`window.__SWEEP.releaseGet(${JSON.stringify(followUpOutcome)})`)
    await page.waitFor('window.__SWEEP.sectionPresent === true || Boolean(document.querySelector("section.escalations"))', 1500)
    await page.raf(2)

    const afterReread = await page.snapshot()
    const axAfter = await page.getAXSummary()

    // Complete operator key/touch release and verify zero accidental re-arm / replay / POST.
    const extraMeta = { layout }
    if (uiState === 'hold_space') {
      if (extraPostReleaseAction === 'repeat_space') {
        await page.keyDown(' ', 'Space', 32, 0, undefined, true)
        await page.raf(1)
      }
      await page.keyUp(' ', 'Space', 32)
      await delay(30)
      await page.raf(2)
    } else if (uiState === 'hold_touch') {
      if (!interceptHoldTimers) {
        // Real-time 900ms probe: keep finger down past 900ms, then lift.
        await delay(960)
      }
      await page.touchEnd([])
      await delay(60)
      await page.raf(2)
      const rectBAfter = await page.rect(`#close-${TASK_B}`)
      const rectCAfter = taskC ? await page.rect(`#close-${TASK_C}`) : null
      extraMeta.touchDownY = touchCoords?.cy ?? null
      extraMeta.taskBButtonYAfter = rectBAfter?.cy ?? null
      extraMeta.taskCButtonYAfter = rectCAfter?.cy ?? null
      extraMeta.taskBShiftedUpPx = (touchCoords && rectBAfter) ? Math.round(touchCoords.cy - rectBAfter.cy) : null
    } else if (uiState === 'confirmstep' && extraPostReleaseAction === 'press_enter') {
      await page.pressEnterNative()
      await delay(30)
      await page.raf(2)
    }

    const afterRelease = await page.snapshot()

    return evaluateCell({
      cellIdPrefix,
      receiptKey,
      receiptSpec,
      scenarioKey,
      scenarioSpec,
      uiState,
      before200,
      duringReread,
      axDuring,
      afterReread,
      axAfter,
      afterRelease,
      draftBefore200,
      inFlightKeyTyped,
      extraMeta,
    })
  })
}

async function main() {
  const chromeBin = await resolveChromiumBinary()
  const bundle = await buildBundle()

  const coreReceipts = ['R0_empty', 'R1_service', 'R2_wrong_task']
  const coreScenarios = [
    'B0_orig',
    'B0_unheld_null',
    'B1_own_holding',
    'B2a_transferred',
    'B2a_rotated',
    'B2a_ended',
    'B2b_vanished',
    'B2c_meta_escalated',
    'B2c_member_changed',
    'B2d_get_500',
    'B2d_get_401',
    'B2d_get_malformed200',
  ]

  const plan = []

  // 1. Full Cartesian Core Matrix: 3 receipts x 12 Task B states x 5 UI states = 180 cells.
  for (const receiptKey of coreReceipts) {
    for (const scenarioKey of coreScenarios) {
      for (const uiState of UI_STATES) {
        plan.push({ suite: 'core_matrix', receiptKey, scenarioKey, uiState })
      }
    }
  }

  // 2. Extended R2 receipt shape sweep across B1_own_holding x 5 UI states = 20 cells.
  for (const receiptKey of ['R2_missing_fields', 'R2_malformed_html', 'R2_non_object_null', 'R2_proxy_taskA_still_open']) {
    for (const uiState of UI_STATES) {
      plan.push({ suite: 'r2_variants', receiptKey, scenarioKey: 'B1_own_holding', uiState })
    }
  }

  // 3. Extended B2d malformed-200 variants across R1_service x 5 UI states = 10 cells.
  for (const scenarioKey of ['B2d_get_malformed200_holder', 'B2d_get_malformed200_nonjson']) {
    for (const uiState of UI_STATES) {
      plan.push({ suite: 'b2d_variants', receiptKey: 'R1_service', scenarioKey, uiState })
    }
  }

  // 4. Real-time / post-release / geometry touch-rearm & cross-row slide-up edge probes = 7 cells.
  plan.push({
    suite: 'edge_probes',
    cellIdPrefix: 'rt900__',
    receiptKey: 'R1_service',
    scenarioKey: 'B1_own_holding',
    uiState: 'hold_touch',
    interceptHoldTimers: false,
  })
  plan.push({
    suite: 'edge_probes',
    cellIdPrefix: 'repeat_space__',
    receiptKey: 'R1_service',
    scenarioKey: 'B0_orig',
    uiState: 'hold_space',
    extraPostReleaseAction: 'repeat_space',
  })
  plan.push({
    suite: 'edge_probes',
    cellIdPrefix: 'post_enter__',
    receiptKey: 'R2_wrong_task',
    scenarioKey: 'B2a_transferred',
    uiState: 'confirmstep',
    extraPostReleaseAction: 'press_enter',
  })
  // Task B positioned ABOVE Task A (standard high_need-first queue order when operator closes row 2):
  // Task B remounts at identical y coordinate -> tests Blink compat click on finger lift!
  for (const scenarioKey of ['B1_own_holding', 'B2a_transferred', 'B2c_meta_escalated']) {
    plan.push({
      suite: 'edge_probes',
      cellIdPrefix: 'B_above_A__',
      receiptKey: 'R1_service',
      scenarioKey,
      uiState: 'hold_touch',
      layout: 'B_above_A',
    })
  }
  // 3-row queue [Task A, Task B, Task C]: Task A closes, Task C slides up into Task B's former y-position!
  plan.push({
    suite: 'edge_probes',
    cellIdPrefix: 'three_row_slideup__',
    receiptKey: 'R1_service',
    scenarioKey: 'B1_own_holding',
    uiState: 'hold_touch',
    layout: 'three_rows_A_B_C',
  })
  plan.push({
    suite: 'edge_probes',
    cellIdPrefix: 'three_row_equal_height__',
    receiptKey: 'R1_service',
    scenarioKey: 'B1_own_holding',
    uiState: 'hold_touch',
    layout: 'three_rows_equal_height',
  })

  const startedAt = Date.now()
  const results = []
  let browserVersion = 'unknown'

  await withChromeBrowser(chromeBin, async (browser) => {
    browserVersion = browser.browserVersion
    for (const spec of plan) {
      try {
        const res = await runMatrixCell(browser, bundle, spec)
        results.push({ suite: spec.suite, status: 'OK', ...res })
      } catch (err) {
        results.push({
          suite: spec.suite,
          status: 'ERROR',
          id: `${spec.receiptKey}__${spec.scenarioKey}__${spec.uiState}`,
          receiptKey: spec.receiptKey,
          scenarioKey: spec.scenarioKey,
          uiState: spec.uiState,
          error: err.message,
        })
      }
    }
  })

  const elapsedMs = Date.now() - startedAt
  const errorResults = results.filter((r) => r.status === 'ERROR')
  const okResults = results.filter((r) => r.status === 'OK')
  const safetyFailures = okResults.filter((r) => !r.safetyOk)
  const cellsWithDefects = okResults.filter((r) => r.defects.length > 0)

  // Aggregate defect counts across all cells and by receipt / scenario group.
  const defectCounts = {}
  const byReceiptGroup = {}
  const byScenarioGroup = {}
  const byUiState = {}

  for (const r of okResults) {
    for (const d of r.defects) {
      defectCounts[d] = (defectCounts[d] || 0) + 1
    }
    byReceiptGroup[r.receiptGroup] ??= { cells: 0, safetyOk: 0, postBodyRead: 0, withDefects: 0 }
    byReceiptGroup[r.receiptGroup].cells += 1
    if (r.safetyOk) byReceiptGroup[r.receiptGroup].safetyOk += 1
    if (r.observed.postBodyReadCountA > 0) byReceiptGroup[r.receiptGroup].postBodyRead += 1
    if (r.defects.length > 0) byReceiptGroup[r.receiptGroup].withDefects += 1

    byScenarioGroup[r.scenarioGroup] ??= {
      cells: 0,
      safetyOk: 0,
      sectionUnmountedDuring: 0,
      focusBodyAfter: 0,
      axStatusAfter: 0,
      taskBPosts: 0,
    }
    byScenarioGroup[r.scenarioGroup].cells += 1
    if (r.safetyOk) byScenarioGroup[r.scenarioGroup].safetyOk += 1
    if (!r.observed.sectionPresentDuring) byScenarioGroup[r.scenarioGroup].sectionUnmountedDuring += 1
    if (r.observed.activeAfter === 'body') byScenarioGroup[r.scenarioGroup].focusBodyAfter += 1
    if (r.observed.axStatusAfter.length > 0) byScenarioGroup[r.scenarioGroup].axStatusAfter += 1
    byScenarioGroup[r.scenarioGroup].taskBPosts += r.observed.taskBPostCount

    byUiState[r.uiState] ??= {
      cells: 0,
      safetyOk: 0,
      holdSurvived: 0,
      confirmSurvived: 0,
      draftRetainedDom: 0,
      draftStoreRetained: 0,
      inFlightKeystrokeLanded: 0,
      focusBodyAfter: 0,
    }
    const u = byUiState[r.uiState]
    u.cells += 1
    if (r.safetyOk) u.safetyOk += 1
    if (r.observed.taskBHoldingAfter === true) u.holdSurvived += 1
    if (r.observed.taskBConfirmAfter === true) u.confirmSurvived += 1
    if (r.observed.draftAfterDom === r.observed.draftBefore200 || (r.observed.draftAfterDom && r.observed.draftAfterDom.startsWith(r.observed.draftBefore200))) {
      u.draftRetainedDom += 1
    }
    if (r.observed.draftStoreBAfter && r.observed.draftStoreBAfter.startsWith(r.observed.draftBefore200)) {
      u.draftStoreRetained += 1
    }
    if (r.observed.inFlightKeystrokeLanded) u.inFlightKeystrokeLanded += 1
    if (r.observed.activeAfter === 'body') u.focusBodyAfter += 1
  }

  // Check whether R0, R1, and R2_wrong_task produced identical DOM/AX/focus/draft behavior across the core matrix.
  const coreOnly = okResults.filter((r) => r.suite === 'core_matrix')
  const receiptDivergences = []
  for (const scenarioKey of coreScenarios) {
    for (const uiState of UI_STATES) {
      const pair = coreReceipts.map((rk) =>
        coreOnly.find((r) => r.receiptKey === rk && r.scenarioKey === scenarioKey && r.uiState === uiState),
      )
      if (pair.some((x) => !x)) continue
      const sig = (r) => JSON.stringify({
        sectionDuring: r.observed.sectionPresentDuring,
        sectionAfter: r.observed.sectionPresentAfter,
        activeDuring: r.observed.activeDuring,
        activeAfter: r.observed.activeAfter,
        activeAfterRelease: r.observed.activeAfterRelease,
        axFocusedAfter: r.observed.axFocusedAfter,
        axStatusAfter: r.observed.axStatusAfter,
        postBodyReadCountA: r.observed.postBodyReadCountA,
        taskBHoldingAfter: r.observed.taskBHoldingAfter,
        taskBConfirmAfter: r.observed.taskBConfirmAfter,
        draftAfterDom: r.observed.draftAfterDom,
        draftStoreBAfter: r.observed.draftStoreBAfter,
        draftStoreAAfter: r.observed.draftStoreAAfter,
        taskBPostCount: r.observed.taskBPostCount,
        getCountAfter: r.observed.getCountAfter,
      })
      const s0 = sig(pair[0])
      const s1 = sig(pair[1])
      const s2 = sig(pair[2])
      if (s0 !== s1 || s0 !== s2) {
        receiptDivergences.push({ scenarioKey, uiState, s0, s1, s2 })
      }
    }
  }

  const summary = {
    browserVersion,
    elapsedMs,
    totalCells: results.length,
    coreMatrixCells: coreOnly.length,
    extendedProbeCells: okResults.length - coreOnly.length,
    harnessErrors: errorResults.length,
    safetyOkCells: okResults.length - safetyFailures.length,
    safetyFailureCells: safetyFailures.length,
    safetyWitnessIds: safetyFailures.map((f) => f.id),
    cellsWithObservedDefects: cellsWithDefects.length,
    receiptShapeDivergencesInCoreMatrix: receiptDivergences.length,
    defectCounts,
    byReceiptGroup,
    byScenarioGroup,
    byUiState,
  }

  if (JSON_MODE) {
    console.log(JSON.stringify({ summary, receiptDivergences, results }, null, 2))
  } else {
    console.log(`BROWSER: ${browserVersion}`)
    console.log(
      `MATRIX SUMMARY: ${okResults.length}/${results.length} cells executed (${coreOnly.length} core + ${okResults.length - coreOnly.length} extended), `
      + `${errorResults.length} harness errors, ${summary.safetyOkCells}/${okResults.length} safety-invariant OK, `
      + `${cellsWithDefects.length}/${okResults.length} cells observed UX/contract defects, `
      + `${receiptDivergences.length} R0/R1/R2 core divergences (${elapsedMs}ms)`,
    )
    console.log('BY RECEIPT GROUP:', JSON.stringify(byReceiptGroup))
    console.log('BY SCENARIO GROUP:', JSON.stringify(byScenarioGroup))
    console.log('BY UI STATE:', JSON.stringify(byUiState))
    console.log('DEFECT COUNTS:', JSON.stringify(defectCounts))
    if (errorResults.length > 0) {
      for (const e of errorResults) console.log(`[ERROR] ${e.id}: ${e.error}`)
    }
    if (safetyFailures.length > 0) {
      for (const f of safetyFailures) console.log(`[SAFETY-FAIL] ${f.id}: ${JSON.stringify(f.observed)}`)
    }
    // Print concise representative witnesses (one per distinct scenario/receipt family + all extended probes).
    const printed = new Set()
    for (const r of okResults) {
      const key = r.suite === 'core_matrix'
        ? `${r.receiptGroup}:${r.scenarioKey}:${r.uiState === 'hold_space' || r.uiState === 'typing_standalone' ? r.uiState : 'other'}`
        : r.id
      if (printed.has(key)) continue
      printed.add(key)
      console.log(
        `[CELL] ${r.id} safetyOk=${r.safetyOk} postReadsA=${r.observed.postBodyReadCountA} `
        + `secDuring=${r.observed.sectionPresentDuring} activeAfter=${r.observed.activeAfter} `
        + `axCtrlFocusAfter=${r.observed.axControlFocusedAfter.length} axStatusAfter=${r.observed.axStatusAfter.length} `
        + `holdAfter=${r.observed.taskBHoldingAfter} confirmAfter=${r.observed.taskBConfirmAfter} `
        + `confirmRelB=${r.observed.taskBConfirmAfterRelease} confirmRelC=${r.observed.taskCConfirmAfterRelease} `
        + `draftDom=${JSON.stringify(r.observed.draftAfterDom)} draftStoreB=${JSON.stringify(r.observed.draftStoreBAfter)} `
        + `postsA=${r.observed.taskAPostCount} postsB=${r.observed.taskBPostCount} postsC=${r.observed.taskCPostCount} `
        + `defects=${JSON.stringify(r.defects)}`,
      )
    }
  }

  if (errorResults.length > 0) {
    process.exit(2)
  }
  if (FAIL_ON_DEFECTS && (safetyFailures.length > 0 || cellsWithDefects.length > 0)) {
    process.exit(1)
  }
  process.exit(0)
}

main().catch((err) => {
  console.error(err)
  process.exit(2)
})
