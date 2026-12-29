#!/usr/bin/env node
/**
 * Portable, strictly offline real-Chrome UX sweep for Libration #1182
 * (Escalations close control extension — Overlapping Closures & Real-Chrome
 * Cancellation Focus/Draft Mechanics) on verified main `7ddcee84`.
 *
 * Covers two deep tracks using real headless Chrome (DOM + Accessibility.getFullAXTree
 * + exact document.activeElement + POST/GET logs + draft values + step-by-step
 * event/mutation instrumentation):
 *
 *   TRACK A — TWO OVERLAPPING CLOSURES (A1–A12):
 *     * Probes `useInFlight` per-route `sending` lock vs overlapping Task A & Task B
 *       closures across HTTP 200 (R1 genuine restore_reach.py receipt AND R0 `{}`),
 *       HTTP 409 conflict, network failure, and out-of-order POST/GET races.
 *     * Exercises ALL four input paths: Space-hold, touch-hold, mouse-hold, and
 *       2-step Confirm (`.confirmstep`), with B1 (unchanged named own holding).
 *     * Checks lock contention/leakage, duplicate or dropped POSTs, stale callbacks,
 *       AX/focus integrity, and zero accidental re-arm, replay, or unintended sign,
 *       BOTH with `<Drafts.Provider>` and standalone without `<Drafts.Provider>`.
 *
 *   TRACK B — EXACT REAL-CHROME CANCELLATION FOCUS & DRAFT LANDING MECHANICS (B1–B10):
 *     * Reproduces and instruments real Chrome's `3c` focus fall to `document.body`
 *       step-by-step (event order, React unmount/remount, disabled transitions,
 *       `removeChild` focus-fixup rule) and proves side-by-side why jsdom (257/257)
 *       misses real-Chrome failures.
 *     * Traces exact focus landing (`document.activeElement`, AX focus/role/name)
 *       and latest-draft landing (WITH and WITHOUT `<Drafts.Provider>`) across all
 *       cancellation paths (3c unmount, Escape, Cancel keyboard/mouse/touch, Confirm
 *       mouse/touch, blur/Tab/input/whitespace, reason edit/clear, aborted holds,
 *       mid-hold Enter, 3a/3b cross-task interruption), verifying zero accidental
 *       re-arm, replay, or sign.
 *
 * Strictly offline (`--remote-debugging-pipe`, `--host-resolver-rules=MAP * ~NOTFOUND`,
 * `Network.setBlockedURLs`), resolves all paths from `import.meta.url`, uses fictional
 * campus data only, and never mutates tracked repository files.
 *
 * Usage:
 *   node web/close-control-chrome-ext-overlap.sweep-7ddcee84.mjs [--json] [--strict]
 *   CHROME_BIN=/path/to/chromium node web/close-control-chrome-ext-overlap.sweep-7ddcee84.mjs
 */

import * as children from 'node:child_process'
import { accessSync, constants as fsConstants, mkdtempSync, rmSync, statSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { build } from 'vite'

const WEB_DIR = dirname(fileURLToPath(import.meta.url))
const JSON_MODE = process.argv.includes('--json')
const STRICT_MODE = process.argv.includes('--strict')

const TASK_A = 'bbbbbbbb-0000-4000-8000-00000000aa01'
const TASK_B = 'bbbbbbbb-0000-4000-8000-00000000bb02'
const NOTICE_A = 'aaaaaaaa-0000-4000-8000-00000000aa01'
const NOTICE_B = 'aaaaaaaa-0000-4000-8000-00000000bb02'
const HOLDING_A = 'cccccccc-0000-4000-8000-00000000aa01'
const HOLDING_B = 'cccccccc-0000-4000-8000-00000000bb02'

const SEAT_DEFAULT = { handle: 'dean-rivera', display_name: 'Dean Rivera' }

const REASON_A = 'Spoke with Alvarez at North Desk 201-555-0101'
const REASON_B = 'Called Okafor at South Desk 201-555-0102'
const REASON_B_LATEST = 'Updated: reached Okafor in person at West Desk 201-555-0103'
const REASON_B_RETRY = 'Re-typed after remount: reached Okafor at 201-555-0104'

/** B1 fixture: both open tasks carry unchanged named own holding (`held_by === SEAT_DEFAULT.handle`). */
function twoTasksB1Fixture() {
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
      held_by: SEAT_DEFAULT.handle,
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
      held_by: SEAT_DEFAULT.handle,
      holder_basis: 'on_call_contact',
      held_since: '2026-12-29T10:30:00.000Z',
      ack_due: '2026-12-29T11:30:00.000Z',
    },
  ]
}

/** Genuine service receipt shape R1 from `packages/spine/notify/restore_reach.py:2027-2033`. */
function makeR1Receipt(task, resolverHandle = SEAT_DEFAULT.handle) {
  return {
    task_id: task.task_id,
    notice_id: task.notice_id,
    member_ref: task.member_ref,
    reason: task.reason,
    high_need: task.high_need,
    resolved_by: resolverHandle,
    resolved_at: '2026-12-29T12:34:56.000Z',
  }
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
    const a11yUrl = pathToFileURL(resolve(WEB_DIR, 'src/a11y.chromium.mjs')).href
    const mod = await import(a11yUrl)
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
        name: 'sweep-escalations-ext-overlap-entry',
        resolveId(id) {
          if (id === 'sweep-escalations-ext-overlap-entry') return id
        },
        load(id) {
          if (id === 'sweep-escalations-ext-overlap-entry') return entryCode
        },
      },
    ],
    build: {
      write: false,
      cssCodeSplit: false,
      modulePreload: false,
      rolldownOptions: {
        input: 'sweep-escalations-ext-overlap-entry',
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
  initialTasks = twoTasksB1Fixture(),
  seat = SEAT_DEFAULT,
  useMemory = true,
  mobileViewport = false,
  traceDomMutations = false,
} = {}) {
  const viewportMeta = mobileViewport
    ? '<meta name="viewport" content="width=device-width, initial-scale=1">'
    : ''
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
${viewportMeta}
<title>Escalations Close Control Overlap & Cancellation Sweep</title>
<style>${bundle.css}</style>
</head>
<body>
<div id="root"></div>
<script>
(() => {
  const INTERCEPT_HOLD = ${JSON.stringify(interceptHoldTimers)};
  const INITIAL_TASKS = ${JSON.stringify(initialTasks)};
  const SEAT = ${JSON.stringify(seat)};
  const origSetTimeout = window.setTimeout.bind(window);
  const origClearTimeout = window.clearTimeout.bind(window);

  const taskCatalog = new Map(INITIAL_TASKS.map((t) => [t.task_id, structuredClone(t)]));

  function r1ReceiptFor(taskId) {
    const t = taskCatalog.get(taskId);
    if (!t) return {};
    return {
      task_id: t.task_id,
      notice_id: t.notice_id,
      member_ref: t.member_ref,
      reason: t.reason,
      high_need: t.high_need,
      resolved_by: SEAT ? SEAT.handle : 'dean-rivera',
      resolved_at: '2026-12-29T12:34:56.000Z',
    };
  }

  const state = {
    seq: 0,
    traceSeq: 0,
    tasks: structuredClone(INITIAL_TASKS),
    posts: [],
    gets: [],
    pendingPosts: [],
    pendingGets: [],
    postMode: {},
    holdNextGets: 0,
    timers: [],
    nextTimerId: 900001,
    trace: [],
    traceDomMutations: ${JSON.stringify(traceDomMutations)},
    recordingTrace: true,
  };

  window.__INITIAL_CFG = {
    scopeKey: 1,
    mountKey: 1,
    seat: SEAT,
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
        + (el.className && typeof el.className === 'string' && el.className.trim()
          ? '.' + el.className.trim().split(/\\s+/).join('.')
          : '');
    }
    return String(el);
  }

  function pushTrace(kind, payload) {
    if (!state.recordingTrace) return;
    state.trace.push({
      seq: ++state.traceSeq,
      t: Number(performance.now().toFixed(2)),
      kind,
      ...payload,
    });
  }

  // Passive read-only instrumentation of removeChild & disabled transitions when enabled
  // so we can record exact synchronous activeElement transitions without altering DOM semantics.
  const origRemoveChild = Node.prototype.removeChild;
  Node.prototype.removeChild = function patchedRemoveChild(child) {
    if (state.traceDomMutations && child instanceof Element) {
      const activeBefore = document.activeElement;
      const containedActive = Boolean(activeBefore && child.contains(activeBefore));
      const interesting = containedActive || child.matches?.('section.escalations, .confirmstep, .esc');
      if (interesting) {
        pushTrace('dom:removeChild_enter', {
          removed: describeEl(child),
          containedActive,
          activeBefore: describeEl(activeBefore),
        });
      }
      const res = origRemoveChild.call(this, child);
      const activeAfter = document.activeElement;
      if (interesting) {
        pushTrace('dom:removeChild_exit', {
          removed: describeEl(child),
          containedActive,
          activeBefore: describeEl(activeBefore),
          activeAfter: describeEl(activeAfter),
        });
      }
      return res;
    }
    return origRemoveChild.call(this, child);
  };

  const origSetAttribute = Element.prototype.setAttribute;
  Element.prototype.setAttribute = function patchedSetAttribute(name, value) {
    if (state.traceDomMutations && (name === 'disabled' || name === 'hidden')) {
      const activeBefore = document.activeElement;
      const res = origSetAttribute.call(this, name, value);
      const activeAfter = document.activeElement;
      pushTrace('dom:setAttribute', {
        el: describeEl(this),
        attr: name,
        wasFocused: activeBefore === this,
        activeBefore: describeEl(activeBefore),
        activeAfter: describeEl(activeAfter),
      });
      return res;
    }
    return origSetAttribute.call(this, name, value);
  };

  const origRemoveAttribute = Element.prototype.removeAttribute;
  Element.prototype.removeAttribute = function patchedRemoveAttribute(name) {
    if (state.traceDomMutations && (name === 'disabled' || name === 'hidden')) {
      const activeBefore = document.activeElement;
      const res = origRemoveAttribute.call(this, name);
      const activeAfter = document.activeElement;
      pushTrace('dom:removeAttribute', {
        el: describeEl(this),
        attr: name,
        wasFocused: activeBefore === this,
        activeBefore: describeEl(activeBefore),
        activeAfter: describeEl(activeAfter),
      });
      return res;
    }
    return origRemoveAttribute.call(this, name);
  };

  for (const [proto, label] of [
    [HTMLButtonElement.prototype, 'button'],
    [HTMLInputElement.prototype, 'input'],
  ]) {
    const desc = Object.getOwnPropertyDescriptor(proto, 'disabled');
    if (desc && desc.set && desc.get) {
      Object.defineProperty(proto, 'disabled', {
        configurable: true,
        enumerable: desc.enumerable,
        get() { return desc.get.call(this); },
        set(v) {
          if (state.traceDomMutations) {
            const was = desc.get.call(this);
            const activeBefore = document.activeElement;
            desc.set.call(this, v);
            const now = desc.get.call(this);
            const activeAfter = document.activeElement;
            if (was !== now) {
              pushTrace('dom:disabled', {
                el: describeEl(this),
                controlKind: label,
                from: was,
                to: now,
                wasFocused: activeBefore === this,
                activeBefore: describeEl(activeBefore),
                activeAfter: describeEl(activeAfter),
              });
            }
            return;
          }
          desc.set.call(this, v);
        },
      });
    }
  }

  const LOGGED_EVENTS = [
    'pointerdown', 'pointerup', 'pointerout', 'pointerleave', 'pointercancel',
    'touchstart', 'touchend', 'touchcancel',
    'mousedown', 'mouseup', 'click',
    'keydown', 'keyup', 'focus', 'blur', 'focusin', 'focusout',
  ];
  for (const type of LOGGED_EVENTS) {
    window.addEventListener(type, (ev) => {
      pushTrace('event:' + type, {
        target: describeEl(ev.target),
        relatedTarget: 'relatedTarget' in ev ? describeEl(ev.relatedTarget) : undefined,
        key: 'key' in ev ? ev.key : undefined,
        pointerType: 'pointerType' in ev ? ev.pointerType : undefined,
        active: describeEl(document.activeElement),
      });
    }, true);
  }

  const observer = new MutationObserver((records) => {
    if (!state.traceDomMutations) return;
    for (const r of records) {
      if (r.type === 'childList') {
        for (const n of r.removedNodes) {
          if (n instanceof Element && n.matches('section.escalations, .confirmstep, .esc')) {
            pushTrace('mo:removed', {
              node: describeEl(n),
              active: describeEl(document.activeElement),
            });
          }
        }
        for (const n of r.addedNodes) {
          if (n instanceof Element && n.matches('section.escalations, .confirmstep, .esc')) {
            pushTrace('mo:added', {
              node: describeEl(n),
              active: describeEl(document.activeElement),
            });
          }
        }
      } else if (r.type === 'attributes' && r.target instanceof Element) {
        if (r.attributeName === 'disabled' || r.attributeName === 'hidden') {
          pushTrace('mo:attr', {
            node: describeEl(r.target),
            attr: r.attributeName,
            hasAttr: r.target.hasAttribute(r.attributeName),
            active: describeEl(document.activeElement),
          });
        }
      }
    }
  });
  observer.observe(document.getElementById('root'), {
    childList: true,
    subtree: true,
    attributes: true,
    attributeFilter: ['disabled', 'hidden'],
  });

  window.fetch = async (input, init) => {
    const url = typeof input === 'string'
      ? input
      : (input instanceof URL ? input.toString() : input.url);
    const method = (init && init.method ? init.method : 'GET').toUpperCase();
    const seq = ++state.seq;
    const ts = Number(performance.now().toFixed(2));

    if (method === 'POST') {
      const m = url.match(/\\/api\\/console\\/escalations\\/([^/]+)\\/resolve/);
      const taskId = m ? m[1] : null;
      let parsedBody = null;
      try { parsedBody = init && init.body ? JSON.parse(String(init.body)) : null; } catch {}
      const rec = {
        seq,
        ts,
        url,
        taskId,
        reason: parsedBody ? parsedBody.reason : null,
        bodyKeys: parsedBody ? Object.keys(parsedBody) : [],
        settled: null,
      };
      state.posts.push(rec);
      pushTrace('net:post_start', { netSeq: seq, taskId, active: describeEl(document.activeElement) });

      const cfg = (taskId && state.postMode[taskId]) || state.postMode['*'] || { mode: '200', receipt: 'R1' };
      if (cfg.mode === 'hold') {
        return new Promise((resolve, reject) => {
          state.pendingPosts.push({ rec, resolve, reject });
        });
      }
      if (cfg.mode === 'network_error') {
        rec.settled = 'network_error';
        pushTrace('net:post_reject', { netSeq: seq, taskId, error: cfg.error || 'Failed to fetch' });
        throw new TypeError(cfg.error || 'Failed to fetch');
      }
      if (cfg.mode === '409') {
        rec.settled = '409';
        const detail = cfg.detail || 'restore-reach task was already closed by colleague';
        pushTrace('net:post_409', { netSeq: seq, taskId, detail });
        return new Response(JSON.stringify({ detail }), {
          status: 409,
          headers: { 'Content-Type': 'application/json' },
        });
      }
      if (cfg.mode === '200') {
        const receiptShape = cfg.receipt || 'R1';
        const body = receiptShape === 'R0' ? {} : r1ReceiptFor(taskId);
        rec.settled = '200:' + receiptShape;
        state.tasks = state.tasks.filter((t) => t.task_id !== taskId);
        pushTrace('net:post_200', { netSeq: seq, taskId, receiptShape });
        return new Response(JSON.stringify(body), {
          status: 200,
          headers: { 'Content-Type': 'application/json' },
        });
      }
      rec.settled = String(cfg.status || 200);
      return new Response(JSON.stringify(cfg.body || {}), {
        status: cfg.status || 200,
        headers: { 'Content-Type': 'application/json' },
      });
    }

    const getRec = { seq, ts, url, snapshotCount: state.tasks.length };
    state.gets.push(getRec);
    pushTrace('net:get_start', { netSeq: seq, snapshotCount: state.tasks.length, active: describeEl(document.activeElement) });
    if (state.holdNextGets > 0) {
      state.holdNextGets -= 1;
      const capturedTasks = structuredClone(state.tasks);
      return new Promise((resolve) => {
        state.pendingGets.push({
          seq,
          capturedTasks,
          resolve: (overrideTasks) => {
            const list = overrideTasks !== undefined ? overrideTasks : capturedTasks;
            getRec.returnedTaskIds = list.map((t) => t.task_id);
            pushTrace('net:get_resolve', {
              netSeq: seq,
              returnedCount: list.length,
              active: describeEl(document.activeElement),
            });
            resolve(new Response(JSON.stringify({ escalations: structuredClone(list) }), {
              status: 200,
              headers: { 'Content-Type': 'application/json' },
            }));
          },
        });
      });
    }
    const list = structuredClone(state.tasks);
    getRec.returnedTaskIds = list.map((t) => t.task_id);
    pushTrace('net:get_resolve', { netSeq: seq, returnedCount: list.length, active: describeEl(document.activeElement) });
    return new Response(JSON.stringify({ escalations: list }), {
      status: 200,
      headers: { 'Content-Type': 'application/json' },
    });
  };

  window.__SWEEP = {
    setTraceDomMutations(on) { state.traceDomMutations = Boolean(on); },
    setPostMode(taskId, cfg) { state.postMode[taskId] = cfg; },
    holdNextGets(count = 1) { state.holdNextGets += count; },
    pendingGetCount() { return state.pendingGets.length; },
    pendingPostCount() { return state.pendingPosts.length; },
    releaseGet(index = 0, overrideTasks = undefined) {
      const g = state.pendingGets[index];
      if (!g) return false;
      state.pendingGets[index] = null;
      g.resolve(overrideTasks);
      return true;
    },
    resolvePost(index, outcome) {
      const p = state.pendingPosts[index];
      if (!p) return false;
      state.pendingPosts[index] = null;
      if (outcome.networkError) {
        const msg = outcome.error || 'Failed to fetch';
        p.rec.settled = 'network_error';
        pushTrace('net:post_reject', { netSeq: p.rec.seq, taskId: p.rec.taskId, error: msg });
        p.reject(new TypeError(msg));
        return true;
      }
      const status = outcome.status ?? 200;
      let body = outcome.body;
      if (status >= 200 && status < 300) {
        const shape = outcome.receipt || 'R1';
        if (body === undefined) {
          body = shape === 'R0' ? {} : r1ReceiptFor(p.rec.taskId);
        }
        p.rec.settled = status + ':' + shape;
        state.tasks = state.tasks.filter((t) => t.task_id !== p.rec.taskId);
        pushTrace('net:post_200', { netSeq: p.rec.seq, taskId: p.rec.taskId, receiptShape: shape });
      } else {
        p.rec.settled = String(status);
        pushTrace('net:post_' + status, { netSeq: p.rec.seq, taskId: p.rec.taskId });
      }
      p.resolve(new Response(JSON.stringify(body ?? {}), {
        status,
        headers: { 'Content-Type': 'application/json' },
      }));
      return true;
    },
    fireLiveTimers() {
      const live = state.timers.filter((t) => !t.cleared && !t.fired);
      for (const t of live) {
        t.fired = true;
        pushTrace('timer:fire', { id: t.id, ms: t.ms, active: describeEl(document.activeElement) });
        t.fn(...t.args);
      }
      return live.length;
    },
    clearTrace() { state.trace.length = 0; },
    getTrace() { return structuredClone(state.trace); },
    storeStatus(taskId) {
      const store = window.__DRAFT_STORE;
      if (!store) return null;
      const route = '/api/console/escalations/' + taskId + '/resolve';
      return {
        draft: store.get('close:' + taskId),
        sending: store.sending(route),
        refusal: store.refusal(route),
        acted: store.acted('escalations'),
      };
    },
    snapshot() {
      const active = document.activeElement;
      const rows = [...document.querySelectorAll('.esc')].map((row) => {
        const inp = row.querySelector('.reasonin');
        const btn = row.querySelector('.signhold');
        const step = row.querySelector('.confirmstep');
        const confirmBtn = step?.querySelector('button.fill') ?? null;
        const cancelBtn = step?.querySelector('button.quiet') ?? null;
        const refused = row.querySelector('.refused');
        const holder = row.querySelector('.escholder');
        return {
          who: row.querySelector('.escwho')?.textContent ?? null,
          holderText: holder ? holder.textContent : null,
          inputId: inp?.id ?? null,
          inputValue: inp ? inp.value : null,
          inputDisabled: inp ? inp.disabled : null,
          btnId: btn?.id ?? null,
          btnDisabled: btn ? btn.disabled : null,
          holding: btn ? btn.classList.contains('holding') : false,
          confirmOpen: Boolean(step),
          confirmBtnDisabled: confirmBtn ? confirmBtn.disabled : null,
          cancelBtnDisabled: cancelBtn ? cancelBtn.disabled : null,
          refusedText: refused ? refused.textContent : null,
        };
      });
      return {
        activeElement: describeEl(active),
        sectionPresent: Boolean(document.querySelector('section.escalations')),
        calmText: document.querySelector('.esccalm')?.textContent ?? null,
        panelRefusedText: document.querySelector('.escrefused')?.textContent ?? null,
        rows,
        posts: structuredClone(state.posts),
        gets: structuredClone(state.gets),
        liveTimers: state.timers.filter((t) => !t.cleared && !t.fired).map((t) => t.id),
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
  const dir = mkdtempSync(join(tmpdir(), 'libration-close-ext-overlap-'))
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
        const htmlPath = join(dir, 'sweep.html')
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
      async mouseMove(x, y, modifiers = 0) {
        await cdp('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y, modifiers })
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
      async mouseClick(x, y) {
        await api.mouseDown(x, y)
        await api.mouseUp(x, y)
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
      async pressEscapeNative() {
        await api.keyPress('Escape', 'Escape', 27)
      },
      async getAXSummary() {
        const { nodes } = await cdp('Accessibility.getFullAXTree')
        const visible = nodes
          .filter((n) => !n.ignored)
          .map((n) => {
            const props = {}
            for (const p of n.properties ?? []) {
              if (['focused', 'disabled', 'live', 'atomic', 'relevant'].includes(p.name)) {
                props[p.name] = p.value?.value ?? p.value
              }
            }
            return {
              role: n.role?.value ?? null,
              name: n.name?.value ?? '',
              ...props,
            }
          })
        const focusedInteractive = visible.filter((n) =>
          n.focused && ['button', 'textbox', 'group', 'link'].includes(n.role))
        const allFocused = visible.filter((n) => n.focused)
        const liveRegions = visible.filter((n) => n.role === 'status' || Boolean(n.live))
        const buttons = visible.filter((n) => n.role === 'button').map((b) => ({
          name: b.name,
          disabled: Boolean(b.disabled),
          focused: Boolean(b.focused),
        }))
        return {
          allFocused,
          focusedInteractive,
          liveRegions,
          buttons,
        }
      },
      async snapshot() {
        return await api.evalJs('window.__SWEEP.snapshot()')
      },
      async storeStatus(taskId) {
        return await api.evalJs(`window.__SWEEP.storeStatus(${JSON.stringify(taskId)})`)
      },
      async getTrace() {
        return await api.evalJs('window.__SWEEP.getTrace()')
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

function isB1OwnHolding(holderText) {
  return typeof holderText === 'string'
    && holderText.includes('follow-up held by you')
    && holderText.includes(SEAT_DEFAULT.handle)
    && holderText.includes('on_call_contact')
}

function findRow(snap, taskId) {
  return snap.rows.find((r) => r.btnId === `close-${taskId}`) ?? null
}

/** Optional in-process jsdom contrast check for Track B (B10). */
async function runJsdomContrastCheck() {
  try {
    const { JSDOM } = await import('jsdom')
    const dom = new JSDOM(
      `<!doctype html><html><body><section class="escalations"><div class="esc"><button id="close-a">Hold</button><div id="step-b" class="confirmstep" tabindex="-1"><button id="cancel-b">Cancel</button></div></div></section></body></html>`,
    )
    const { document } = dom.window
    const blurLog = []
    document.addEventListener('blur', (ev) => {
      blurLog.push({ type: 'blur', target: ev.target?.id || ev.target?.tagName })
    }, true)
    document.addEventListener('focusout', (ev) => {
      blurLog.push({ type: 'focusout', target: ev.target?.id || ev.target?.tagName })
    }, true)

    // Probe 1: disabling focused button in jsdom
    const btnA = document.getElementById('close-a')
    btnA.focus()
    const activeBeforeDisable = document.activeElement?.id
    btnA.disabled = true
    const activeAfterDisable = document.activeElement?.id || document.activeElement?.tagName

    // Probe 2: removing ancestor section while descendant confirmstep is focused in jsdom
    const stepB = document.getElementById('step-b')
    stepB.focus()
    const activeBeforeRemove = document.activeElement?.id
    const section = document.querySelector('section.escalations')
    section.parentNode.removeChild(section)
    const activeAfterRemove = document.activeElement?.id || document.activeElement?.tagName?.toLowerCase()

    return {
      available: true,
      activeBeforeDisable,
      activeAfterDisable,
      disabledDropsFocusToBody: activeAfterDisable === 'BODY' || activeAfterDisable === 'body',
      activeBeforeRemove,
      activeAfterRemove,
      removeAncestorDropsFocusToBody: activeAfterRemove === 'body',
      blurEventsRecorded: blurLog,
    }
  } catch (err) {
    return { available: false, error: err.message }
  }
}

async function main() {
  const chromeBin = await resolveChromiumBinary()
  const bundle = await buildBundle()

  async function runCase(track, name, kind, fn, pageOpts = {}) {
    try {
      const out = await withChromePage(chromeBin, async (page) => {
        const html = buildPageHtml(bundle, { interceptHoldTimers: true, ...pageOpts })
        await page.loadHtml(html)
        await page.setReason(TASK_A, REASON_A)
        await page.setReason(TASK_B, REASON_B)
        await page.evalJs(`document.querySelector('#walk-${TASK_A}').focus()`)
        await page.raf(2)
        await page.evalJs('window.__SWEEP.clearTrace()')
        return await fn(page)
      }, pageOpts)
      const status = out.passed ? 'PASS' : 'DEFECT'
      return { track, name, kind, status, ...out }
    } catch (err) {
      return { track, name, kind, status: 'ERROR', error: err.message }
    }
  }

  const results = []

  // =========================================================================
  // TRACK A — TWO OVERLAPPING CLOSURES
  // =========================================================================

  // A1: Space-hold A (200 R1) vs Space-hold B (200 R1) with Drafts.Provider
  results.push(await runCase('A', 'A1_space_A_vs_space_B_200_R1_with_drafts', 'overlap', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_B}', { mode: 'hold' })`)

    // Start Task A via Space-hold
    await page.evalJs(`document.querySelector('#close-${TASK_A}').focus()`)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await page.keyUp(' ', 'Space', 32)
    await delay(40)
    await page.raf(2)
    const afterStartA = await page.snapshot()

    // Start Task B via Space-hold while Task A POST is still in flight
    await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await page.keyUp(' ', 'Space', 32)
    await delay(40)
    await page.raf(2)
    const bothInFlight = await page.snapshot()

    // Hold GET #2 and resolve Task A with 200 OK (R1 genuine receipt)
    await page.evalJs('window.__SWEEP.holdNextGets(1)')
    await page.evalJs(`window.__SWEEP.resolvePost(0, { status: 200, receipt: 'R1' })`)
    await delay(50)
    await page.raf(2)
    const duringGet2 = await page.snapshot()

    // Release GET #2 ([TASK_B]) -> Task B remounts while POST B is still in flight
    await page.evalJs('window.__SWEEP.releaseGet(0)')
    await delay(60)
    await page.raf(2)
    const afterGet2 = await page.snapshot()
    const axAfterGet2 = await page.getAXSummary()

    // Attempt duplicate activation of Task B (Space-hold, Enter, click) while POST B is in flight
    await page.evalJs(`(() => {
      const b = document.querySelector('#close-${TASK_B}');
      if (b) { b.focus(); b.click(); }
    })()`)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await page.keyUp(' ', 'Space', 32)
    await page.pressEnterNative()
    await delay(40)
    const afterDupAttempt = await page.snapshot()

    // Resolve Task B with 200 OK (R1)
    await page.evalJs(`window.__SWEEP.resolvePost(1, { status: 200, receipt: 'R1' })`)
    await delay(80)
    await page.raf(2)
    const afterB200 = await page.snapshot()
    const axAfterB200 = await page.getAXSummary()
    const storeA = await page.storeStatus(TASK_A)
    const storeB = await page.storeStatus(TASK_B)

    const rowBRemounted = findRow(afterGet2, TASK_B)
    const noDupPosts = afterDupAttempt.posts.length === 2 && afterB200.posts.length === 2
    const lockHeldOnRemount = Boolean(rowBRemounted?.btnDisabled && rowBRemounted?.inputDisabled)
    const lockClearedAfter = storeA?.sending === false && storeB?.sending === false
    const draftsClearedAfter = storeA?.draft === '' && storeB?.draft === ''
    const b1Intact = isB1OwnHolding(rowBRemounted?.holderText)
    const sectionNeverUnmounted = duringGet2.sectionPresent === true
    const passed = noDupPosts && lockHeldOnRemount && lockClearedAfter && draftsClearedAfter
      && b1Intact && sectionNeverUnmounted && afterB200.calmText !== null

    return {
      passed,
      taskBArmedWhileAInFlight: findRow(afterStartA, TASK_B)?.btnDisabled === false,
      bothPostsInFlight: bothInFlight.posts.length === 2,
      sectionPresentDuringGet2: duringGet2.sectionPresent,
      remountedTaskBDisabled: lockHeldOnRemount,
      remountedTaskBDraft: rowBRemounted?.inputValue ?? null,
      remountedTaskBB1Holding: b1Intact,
      postsAfterDupAttempt: afterDupAttempt.posts.length,
      finalPosts: afterB200.posts.map((p) => ({ taskId: p.taskId, settled: p.settled })),
      finalCalm: Boolean(afterB200.calmText),
      activeAfterGet2: afterGet2.activeElement,
      activeAfterB200: afterB200.activeElement,
      axFocusedInteractiveAfterGet2: axAfterGet2.focusedInteractive.length,
      axFocusedInteractiveAfterB200: axAfterB200.focusedInteractive.length,
      axLiveRegionsAfterB200: axAfterB200.liveRegions.length,
      storeA,
      storeB,
    }
  }))

  // A2: Space-hold A (200 R0 `{}`) vs Space-hold B (200 R0 `{}`) — R0 vs R1 parity check
  results.push(await runCase('A', 'A2_space_A_vs_space_B_200_R0_parity_with_drafts', 'overlap', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_B}', { mode: 'hold' })`)

    await page.evalJs(`document.querySelector('#close-${TASK_A}').focus()`)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await page.keyUp(' ', 'Space', 32)
    await delay(40)

    await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await page.keyUp(' ', 'Space', 32)
    await delay(40)

    await page.evalJs('window.__SWEEP.holdNextGets(1)')
    await page.evalJs(`window.__SWEEP.resolvePost(0, { status: 200, receipt: 'R0' })`)
    await delay(50)
    await page.raf(2)
    const duringGet2 = await page.snapshot()

    await page.evalJs('window.__SWEEP.releaseGet(0)')
    await delay(60)
    await page.raf(2)
    const afterGet2 = await page.snapshot()

    await page.evalJs(`window.__SWEEP.resolvePost(1, { status: 200, receipt: 'R0' })`)
    await delay(80)
    await page.raf(2)
    const afterB200 = await page.snapshot()
    const storeA = await page.storeStatus(TASK_A)
    const storeB = await page.storeStatus(TASK_B)

    const rowBRemounted = findRow(afterGet2, TASK_B)
    const passed = duringGet2.sectionPresent === true
      && Boolean(rowBRemounted?.btnDisabled)
      && afterB200.posts.length === 2
      && storeA?.sending === false && storeB?.sending === false
      && storeA?.draft === '' && storeB?.draft === ''
      && Boolean(afterB200.calmText)

    return {
      passed,
      receiptShape: 'R0',
      sectionPresentDuringGet2: duringGet2.sectionPresent,
      remountedTaskBDisabled: Boolean(rowBRemounted?.btnDisabled),
      remountedTaskBB1Holding: isB1OwnHolding(rowBRemounted?.holderText),
      finalPosts: afterB200.posts.map((p) => ({ taskId: p.taskId, settled: p.settled })),
      finalCalm: Boolean(afterB200.calmText),
      activeAfterB200: afterB200.activeElement,
      storeA,
      storeB,
    }
  }))

  // A3: Mouse-hold A (200 R1) overlapping Touch-hold B (409) with Drafts.Provider
  results.push(await runCase('A', 'A3_mouse_A_200_R1_vs_touch_B_409_with_drafts', 'overlap', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_B}', { mode: 'hold' })`)

    // Mouse-hold on Task A
    const rA = await page.rect(`#close-${TASK_A}`)
    await page.mouseDown(rA.cx, rA.cy)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await delay(40)
    await page.mouseUp(rA.cx, rA.cy)
    await page.raf(2)

    // Touch-hold on Task B (keep finger down across Task A 200 unmount/remount, lift after 409)
    const rB = await page.rect(`#close-${TASK_B}`)
    await page.touchStart([{ id: 1, x: rB.cx, y: rB.cy }])
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await delay(40)
    await page.raf(2)

    // Task A settles 200 R1 -> unmounts/remounts Task B while finger is still down & POST B in flight
    await page.evalJs(`window.__SWEEP.resolvePost(0, { status: 200, receipt: 'R1' })`)
    await delay(80)
    await page.raf(2)
    const afterA200 = await page.snapshot()

    // Task B settles 409 Conflict -> then lift finger on Task B
    await page.evalJs(`window.__SWEEP.resolvePost(1, { status: 409, body: { detail: 'colleague already closed task B' } })`)
    await delay(60)
    await page.raf(2)
    await page.touchEnd([{ id: 1, x: rB.cx, y: rB.cy }])
    await delay(120)
    await page.raf(2)
    const afterB409AndLift = await page.snapshot()
    const axAfter = await page.getAXSummary()
    const storeB = await page.storeStatus(TASK_B)

    const rowB = findRow(afterB409AndLift, TASK_B)
    const passed = afterB409AndLift.posts.length === 2
      && rowB?.btnDisabled === false
      && rowB?.inputValue === REASON_B
      && rowB?.refusedText === 'colleague already closed task B'
      && rowB?.confirmOpen === false
      && isB1OwnHolding(rowB?.holderText)
      && storeB?.sending === false
      && afterB409AndLift.activeElement !== 'body'
      && axAfter.focusedInteractive.length > 0

    return {
      passed,
      remountedTaskBDisabledBefore409: findRow(afterA200, TASK_B)?.btnDisabled ?? null,
      taskBBtnDisabledAfter409: rowB?.btnDisabled ?? null,
      taskBDraftAfter409: rowB?.inputValue ?? null,
      taskBRefusedText: rowB?.refusedText ?? null,
      taskBConfirmOpenAfterTouchLift: rowB?.confirmOpen ?? null,
      taskBB1HoldingIntact: isB1OwnHolding(rowB?.holderText),
      activeAfter409AndLift: afterB409AndLift.activeElement,
      axFocusedInteractive: axAfter.focusedInteractive,
      axLiveRegions: axAfter.liveRegions,
      totalPosts: afterB409AndLift.posts.length,
      storeB,
    }
  }))

  // A4: Touch-hold A (409) overlapping Mouse-hold B (network failure) with Drafts.Provider
  results.push(await runCase('A', 'A4_touch_A_409_vs_mouse_B_network_error_with_drafts', 'overlap', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_B}', { mode: 'hold' })`)

    // Touch-hold Task A -> POST A in flight -> lift touch while disabled
    const rA = await page.rect(`#close-${TASK_A}`)
    await page.touchStart([{ id: 2, x: rA.cx, y: rA.cy }])
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await delay(40)
    await page.touchEnd([{ id: 2, x: rA.cx, y: rA.cy }])
    await delay(40)

    // Mouse-hold Task B -> POST B in flight -> release mouse while disabled
    const rB = await page.rect(`#close-${TASK_B}`)
    await page.mouseDown(rB.cx, rB.cy)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await delay(40)
    await page.mouseUp(rB.cx, rB.cy)
    await delay(40)

    // Settle Task A = 409 while Task B still in flight
    await page.evalJs(`window.__SWEEP.resolvePost(0, { status: 409, body: { detail: 'task A already closed' } })`)
    await delay(60)
    await page.raf(2)
    const afterA409 = await page.snapshot()

    // Settle Task B = network error (TypeError: Failed to fetch)
    await page.evalJs(`window.__SWEEP.resolvePost(1, { networkError: true, error: 'Failed to fetch' })`)
    await delay(60)
    await page.raf(2)
    const afterBNetErr = await page.snapshot()
    const axAfter = await page.getAXSummary()
    const storeA = await page.storeStatus(TASK_A)
    const storeB = await page.storeStatus(TASK_B)

    const rowA = findRow(afterBNetErr, TASK_A)
    const rowB = findRow(afterBNetErr, TASK_B)
    const taskBStayedLockedWhenA409 = findRow(afterA409, TASK_B)?.btnDisabled === true
    const passed = taskBStayedLockedWhenA409
      && afterBNetErr.posts.length === 2
      && rowA?.btnDisabled === false && rowA?.refusedText === 'task A already closed'
      && rowB?.btnDisabled === false && rowB?.refusedText === 'Failed to fetch'
      && rowA?.inputValue === REASON_A && rowB?.inputValue === REASON_B
      && rowA?.confirmOpen === false && rowB?.confirmOpen === false
      && isB1OwnHolding(rowA?.holderText) && isB1OwnHolding(rowB?.holderText)
      && storeA?.sending === false && storeB?.sending === false
      && afterBNetErr.activeElement !== 'body'

    return {
      passed,
      taskBStayedLockedWhenA409,
      rowAAfter: { btnDisabled: rowA?.btnDisabled, draft: rowA?.inputValue, refused: rowA?.refusedText, confirmOpen: rowA?.confirmOpen, b1: isB1OwnHolding(rowA?.holderText) },
      rowBAfter: { btnDisabled: rowB?.btnDisabled, draft: rowB?.inputValue, refused: rowB?.refusedText, confirmOpen: rowB?.confirmOpen, b1: isB1OwnHolding(rowB?.holderText) },
      activeAfterA409: afterA409.activeElement,
      activeAfterBNetErr: afterBNetErr.activeElement,
      axFocusedInteractiveCount: axAfter.focusedInteractive.length,
      axLiveRegions: axAfter.liveRegions.map((n) => n.name),
      totalPosts: afterBNetErr.posts.length,
      storeA,
      storeB,
    }
  }))

  // A5: 2-step Confirm A (409) overlapping 2-step Confirm B (in flight -> 409) — cross-task focus hijack!
  results.push(await runCase('A', 'A5_confirm_A_409_hijacks_focus_while_confirm_B_in_flight', 'overlap', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_B}', { mode: 'hold' })`)

    // Open & submit Task A via 2-step Confirm
    await page.evalJs(`document.querySelector('#close-${TASK_A}').focus()`)
    await page.pressEnterNative()
    await page.raf(2)
    await page.keyPress('Tab', 'Tab', 9)
    await page.raf(2)
    await page.pressEnterNative()
    await delay(40)
    await page.raf(2)

    // Move to Task B, open & submit Task B via 2-step Confirm
    await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
    await page.pressEnterNative()
    await page.raf(2)
    await page.keyPress('Tab', 'Tab', 9)
    await page.raf(2)
    await page.pressEnterNative()
    await delay(40)
    await page.raf(2)
    const bothConfirmInFlight = await page.snapshot()

    // Settle Task A = 409 while operator is waiting on Task B
    await page.evalJs(`window.__SWEEP.resolvePost(0, { status: 409, body: { detail: 'task A conflict' } })`)
    await delay(60)
    await page.raf(2)
    const afterA409 = await page.snapshot()
    const axAfterA409 = await page.getAXSummary()

    // Now settle Task B = 409
    await page.evalJs(`window.__SWEEP.resolvePost(1, { status: 409, body: { detail: 'task B conflict' } })`)
    await delay(60)
    await page.raf(2)
    const afterB409 = await page.snapshot()
    const axAfterB409 = await page.getAXSummary()

    const stolenToTaskA = Boolean(afterA409.activeElement?.includes(`close-${TASK_A}`))
    const taskBRecoveredOwnFocus = Boolean(afterB409.activeElement?.includes(`close-${TASK_B}`))
    const passed = !stolenToTaskA && taskBRecoveredOwnFocus && afterB409.posts.length === 2

    return {
      passed,
      bothConfirmStepsOpenInFlight: Boolean(findRow(bothConfirmInFlight, TASK_A)?.confirmOpen && findRow(bothConfirmInFlight, TASK_B)?.confirmOpen),
      activeWhileBothInFlight: bothConfirmInFlight.activeElement,
      activeAfterA409: afterA409.activeElement,
      taskAHijackedFocusWhileBInFlight: stolenToTaskA,
      activeAfterB409: afterB409.activeElement,
      taskBRecoveredOwnFocusAfterB409: taskBRecoveredOwnFocus,
      axFocusedAfterA409: axAfterA409.focusedInteractive,
      axFocusedAfterB409: axAfterB409.focusedInteractive,
      posts: afterB409.posts.map((p) => ({ taskId: p.taskId, settled: p.settled })),
    }
  }))

  // A6: 2-step Confirm A (200 R1) wipes in-flight 2-step Confirm B & breaks Task B's 409 focus restoration
  results.push(await runCase('A', 'A6_confirm_A_200_R1_wipes_in_flight_confirm_B_and_loses_409_focus', 'overlap', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_B}', { mode: 'hold' })`)

    // Confirm Task A
    await page.evalJs(`document.querySelector('#close-${TASK_A}').focus()`)
    await page.pressEnterNative()
    await page.raf(2)
    await page.keyPress('Tab', 'Tab', 9)
    await page.raf(2)
    await page.pressEnterNative()
    await delay(40)

    // Confirm Task B
    await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
    await page.pressEnterNative()
    await page.raf(2)
    await page.keyPress('Tab', 'Tab', 9)
    await page.raf(2)
    await page.pressEnterNative()
    await delay(40)
    await page.raf(2)
    const beforeA200 = await page.snapshot()

    // Task A settles 200 R1 -> unmounts/remounts Task B
    await page.evalJs(`window.__SWEEP.resolvePost(0, { status: 200, receipt: 'R1' })`)
    await delay(80)
    await page.raf(2)
    const afterA200 = await page.snapshot()

    // Task B settles 409 -> refusal shows, lock releases, check focus!
    await page.evalJs(`window.__SWEEP.resolvePost(1, { status: 409, body: { detail: 'task B already closed by colleague' } })`)
    await delay(80)
    await page.raf(2)
    const afterB409 = await page.snapshot()
    const axAfterB409 = await page.getAXSummary()

    const rowBAfterA200 = findRow(afterA200, TASK_B)
    const rowBAfterB409 = findRow(afterB409, TASK_B)
    const passed = rowBAfterA200?.confirmOpen === true
      && Boolean(afterB409.activeElement?.includes(`close-${TASK_B}`))
      && axAfterB409.focusedInteractive.length > 0

    return {
      passed,
      taskBConfirmBeforeA200: findRow(beforeA200, TASK_B)?.confirmOpen ?? null,
      taskBConfirmAfterA200: rowBAfterA200?.confirmOpen ?? null,
      taskBDisabledAfterA200: rowBAfterA200?.btnDisabled ?? null,
      taskBRefusedAfter409: rowBAfterB409?.refusedText ?? null,
      taskBDraftAfter409: rowBAfterB409?.inputValue ?? null,
      taskBBtnDisabledAfter409: rowBAfterB409?.btnDisabled ?? null,
      taskBB1HoldingIntact: isB1OwnHolding(rowBAfterB409?.holderText),
      activeAfterB409: afterB409.activeElement,
      axFocusedInteractiveAfterB409: axAfterB409.focusedInteractive,
      totalPosts: afterB409.posts.length,
    }
  }))

  // A7: Out-of-order POST race — Task A started first (Space-hold, network error), Task B started second (Confirm, 200 R1 FIRST)
  results.push(await runCase('A', 'A7_out_of_order_B_200_R1_before_A_network_error_with_drafts', 'overlap', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_B}', { mode: 'hold' })`)

    // Task A starts FIRST (Space-hold)
    await page.evalJs(`document.querySelector('#close-${TASK_A}').focus()`)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await page.keyUp(' ', 'Space', 32)
    await delay(40)

    // Task B starts SECOND (2-step Confirm)
    await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
    await page.pressEnterNative()
    await page.raf(2)
    await page.keyPress('Tab', 'Tab', 9)
    await page.raf(2)
    await page.pressEnterNative()
    await delay(40)

    // Task B settles 200 R1 FIRST -> unmounts/remounts Task A while Task A POST is still in flight
    await page.evalJs(`window.__SWEEP.resolvePost(1, { status: 200, receipt: 'R1' })`)
    await delay(80)
    await page.raf(2)
    const afterB200 = await page.snapshot()

    // Try re-triggering remounted Task A across inputs while POST A is still in flight
    const rA = await page.rect(`#close-${TASK_A}`)
    if (rA) {
      await page.mouseDown(rA.cx, rA.cy)
      await page.evalJs('window.__SWEEP.fireLiveTimers()')
      await page.mouseUp(rA.cx, rA.cy)
      await page.touchStart([{ id: 3, x: rA.cx, y: rA.cy }])
      await page.evalJs('window.__SWEEP.fireLiveTimers()')
      await page.touchEnd([{ id: 3, x: rA.cx, y: rA.cy }])
    }
    await delay(40)
    const afterDupTry = await page.snapshot()

    // Now Task A's delayed POST rejects with network error
    await page.evalJs(`window.__SWEEP.resolvePost(0, { networkError: true, error: 'Network unreachable' })`)
    await delay(80)
    await page.raf(2)
    const afterANetErr = await page.snapshot()
    const axAfter = await page.getAXSummary()
    const storeA = await page.storeStatus(TASK_A)
    const storeB = await page.storeStatus(TASK_B)

    const rowARemounted = findRow(afterB200, TASK_A)
    const rowAFinal = findRow(afterANetErr, TASK_A)
    const invariantsHold = Boolean(rowARemounted?.btnDisabled && rowARemounted?.inputDisabled)
      && afterDupTry.posts.length === 2
      && rowAFinal?.btnDisabled === false
      && rowAFinal?.inputValue === REASON_A
      && rowAFinal?.refusedText === 'Network unreachable'
      && isB1OwnHolding(rowAFinal?.holderText)
      && storeA?.sending === false
      && storeB?.sending === false && storeB?.draft === ''
    const passed = invariantsHold && afterANetErr.activeElement !== 'body'

    return {
      passed,
      invariantsHold,
      remountedTaskADisabled: Boolean(rowARemounted?.btnDisabled && rowARemounted?.inputDisabled),
      postsAfterDupTry: afterDupTry.posts.length,
      taskAFinal: {
        btnDisabled: rowAFinal?.btnDisabled,
        draft: rowAFinal?.inputValue,
        refused: rowAFinal?.refusedText,
        b1: isB1OwnHolding(rowAFinal?.holderText),
      },
      activeAfterANetErr: afterANetErr.activeElement,
      axFocusedInteractiveCount: axAfter.focusedInteractive.length,
      storeA,
      storeB,
    }
  }))

  // A8: Out-of-order delayed GET race — stale GET #2 ([TASK_B]) resolves AFTER newer GET #3 ([])
  results.push(await runCase('A', 'A8_out_of_order_stale_GET_dropped_after_A_200_R1_and_B_200_R0', 'invariant', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_B}', { mode: 'hold' })`)

    // Mouse-hold Task A
    const rA = await page.rect(`#close-${TASK_A}`)
    await page.mouseDown(rA.cx, rA.cy)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await page.mouseUp(rA.cx, rA.cy)
    await delay(40)

    // Touch-hold Task B
    const rB = await page.rect(`#close-${TASK_B}`)
    await page.touchStart([{ id: 4, x: rB.cx, y: rB.cy }])
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await page.touchEnd([{ id: 4, x: rB.cx, y: rB.cy }])
    await delay(40)

    // Hold ONLY GET #2 (which captures [TASK_B]), let GET #3 resolve immediately ([])
    await page.evalJs('window.__SWEEP.holdNextGets(1)')
    await page.evalJs(`window.__SWEEP.resolvePost(0, { status: 200, receipt: 'R1' })`)
    await delay(50)
    await page.raf(2)
    const pendingAfterA = await page.evalJs('window.__SWEEP.pendingGetCount()')

    // Before GET #2 resolves, Task B settles 200 R0 -> fires GET #3 which resolves immediately with []
    await page.evalJs(`window.__SWEEP.resolvePost(1, { status: 200, receipt: 'R0' })`)
    await delay(60)
    await page.raf(2)
    const afterGet3 = await page.snapshot()

    // Now release STALE delayed GET #2 (which still contains [TASK_B])
    await page.evalJs('window.__SWEEP.releaseGet(0)')
    await delay(60)
    await page.raf(2)
    const afterStaleGet2 = await page.snapshot()
    const storeA = await page.storeStatus(TASK_A)
    const storeB = await page.storeStatus(TASK_B)

    const passed = pendingAfterA === 1
      && afterGet3.rows.length === 0 && Boolean(afterGet3.calmText)
      && afterStaleGet2.rows.length === 0 && Boolean(afterStaleGet2.calmText)
      && afterStaleGet2.posts.length === 2
      && storeA?.sending === false && storeB?.sending === false

    return {
      passed,
      pendingGetCountAfterA: pendingAfterA,
      rowsAfterGet3: afterGet3.rows.length,
      calmAfterGet3: Boolean(afterGet3.calmText),
      rowsAfterStaleGet2: afterStaleGet2.rows.length,
      calmAfterStaleGet2: Boolean(afterStaleGet2.calmText),
      gets: afterStaleGet2.gets,
      posts: afterStaleGet2.posts.map((p) => ({ taskId: p.taskId, settled: p.settled })),
    }
  }))

  // A9: Standalone (NO Drafts.Provider) overlap — Task A 200 R1 drops Task B's lock + draft -> DUPLICATE POST + dropped 409 refusal!
  results.push(await runCase('A', 'A9_standalone_no_drafts_A_200_R1_breaks_B_lock_duplicate_POST_and_drops_refusal', 'overlap', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_B}', { mode: 'hold' })`)

    // Start Task A & Task B via Space-hold
    await page.evalJs(`document.querySelector('#close-${TASK_A}').focus()`)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await page.keyUp(' ', 'Space', 32)
    await delay(40)

    await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await page.keyUp(' ', 'Space', 32)
    await delay(40)

    // Task A resolves 200 R1 -> unmounts/remounts Task B while POST B #1 is STILL in flight
    await page.evalJs(`window.__SWEEP.resolvePost(0, { status: 200, receipt: 'R1' })`)
    await delay(80)
    await page.raf(2)
    const afterA200 = await page.snapshot()
    const rowBRemounted = findRow(afterA200, TASK_B)

    // Operator sees empty unlocked input on Task B, re-types reason, and holds -> sends DUPLICATE POST B #2!
    await page.setReason(TASK_B, REASON_B_RETRY)
    const afterRetype = await page.snapshot()
    await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await page.keyUp(' ', 'Space', 32)
    await delay(50)
    const afterDupPost = await page.snapshot()

    // Settle original POST B #1 with 409 Conflict -> check if refusal is silently dropped!
    await page.evalJs(`window.__SWEEP.resolvePost(1, { status: 409, body: { detail: 'original POST B #1 refused' } })`)
    await delay(60)
    await page.raf(2)
    const afterPost1Refused = await page.snapshot()

    // Settle duplicate POST B #2 with 200 R1
    await page.evalJs(`window.__SWEEP.resolvePost(2, { status: 200, receipt: 'R1' })`)
    await delay(80)
    await page.raf(2)
    const finalSnap = await page.snapshot()

    const postsForB = afterDupPost.posts.filter((p) => p.taskId === TASK_B)
    const passed = rowBRemounted?.inputDisabled === true
      && rowBRemounted?.inputValue === REASON_B
      && postsForB.length === 1

    return {
      passed,
      remountedTaskBInputDisabled: rowBRemounted?.inputDisabled ?? null,
      remountedTaskBDraft: rowBRemounted?.inputValue ?? null,
      remountedTaskBBtnDisabledAfterRetype: findRow(afterRetype, TASK_B)?.btnDisabled ?? null,
      concurrentPostsForTaskB: postsForB.length,
      post1RefusalVisibleInDom: findRow(afterPost1Refused, TASK_B)?.refusedText ?? null,
      allPosts: finalSnap.posts.map((p) => ({ seq: p.seq, taskId: p.taskId, reason: p.reason, settled: p.settled })),
    }
  }, { useMemory: false }))

  // A10: Same-task contention across Confirm + Space + Mouse + Touch & pre-commit touch-hold on B during A 200
  results.push(await runCase('A', 'A10_same_task_contention_and_precommit_touch_B_during_A_200', 'overlap', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_B}', { mode: '200', receipt: 'R1' })`)

    // Open Confirm on Task A and trigger synchronous double-click on Confirm
    await page.evalJs(`document.querySelector('#close-${TASK_A}').focus()`)
    await page.pressEnterNative()
    await page.raf(2)
    await page.evalJs(`(() => {
      const c = document.querySelector('#close-${TASK_A}-confirm');
      c.click();
      c.click();
    })()`)
    await delay(40)
    await page.raf(2)

    // While Task A is in flight, start pre-commit touch-hold on Task B (do NOT fire timer)
    const rB = await page.rect(`#close-${TASK_B}`)
    await page.touchStart([{ id: 5, x: rB.cx, y: rB.cy }])
    await page.raf(2)
    const duringTouchHoldB = await page.snapshot()

    // Task A settles 200 R1 while finger is mid-hold on Task B -> kills Task B hold timer
    await page.evalJs(`window.__SWEEP.resolvePost(0, { status: 200, receipt: 'R1' })`)
    await delay(80)
    await page.raf(2)
    const afterA200 = await page.snapshot()

    // Now lift finger on Task B -> verify ZERO accidental POST or confirmstep popup!
    await page.touchEnd([{ id: 5, x: rB.cx, y: rB.cy }])
    await delay(120)
    await page.raf(2)
    const afterTouchLift = await page.snapshot()

    const rowB = findRow(afterTouchLift, TASK_B)
    const noAccidentalSign = afterTouchLift.posts.length === 1
      && afterTouchLift.liveTimers.length === 0
      && rowB?.confirmOpen === false
    const holdSurvived = findRow(afterA200, TASK_B)?.holding === true
    const passed = noAccidentalSign && holdSurvived

    return {
      passed,
      taskAPostsFromDoubleConfirm: duringTouchHoldB.posts.filter((p) => p.taskId === TASK_A).length,
      taskBHoldingBeforeA200: findRow(duringTouchHoldB, TASK_B)?.holding ?? null,
      taskBHoldingAfterA200: findRow(afterA200, TASK_B)?.holding ?? null,
      liveTimersAfterA200: afterA200.liveTimers.length,
      taskBConfirmOpenAfterTouchLift: rowB?.confirmOpen ?? null,
      taskBPostsTotal: afterTouchLift.posts.filter((p) => p.taskId === TASK_B).length,
      noAccidentalSignOrReplay: noAccidentalSign,
      activeAfterTouchLift: afterTouchLift.activeElement,
    }
  }))

  // A11: Cross-input focus hijack — Confirm A (409) steals focus while Space-hold B is in flight
  results.push(await runCase('A', 'A11_confirm_A_409_hijacks_focus_while_space_hold_B_in_flight', 'overlap', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_B}', { mode: 'hold' })`)

    // Confirm Task A
    await page.evalJs(`document.querySelector('#close-${TASK_A}').focus()`)
    await page.pressEnterNative()
    await page.raf(2)
    await page.keyPress('Tab', 'Tab', 9)
    await page.raf(2)
    await page.pressEnterNative()
    await delay(40)

    // Space-hold Task B -> POST B in flight -> #close-TASK_B disabled drops Chrome activeElement to body
    await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await page.keyUp(' ', 'Space', 32)
    await delay(40)
    await page.raf(2)
    const whileBInFlight = await page.snapshot()

    // Task A settles 409 -> steals focus to #close-TASK_A!
    await page.evalJs(`window.__SWEEP.resolvePost(0, { status: 409, body: { detail: 'task A conflict' } })`)
    await delay(60)
    await page.raf(2)
    const afterA409 = await page.snapshot()

    // Cleanly settle Task B with 200 R1
    await page.evalJs(`window.__SWEEP.resolvePost(1, { status: 200, receipt: 'R1' })`)
    await delay(60)
    await page.raf(2)
    const afterB200 = await page.snapshot()

    const hijackedToA = Boolean(afterA409.activeElement?.includes(`close-${TASK_A}`))
    const passed = !hijackedToA && afterB200.posts.length === 2

    return {
      passed,
      activeWhileSpaceBInFlight: whileBInFlight.activeElement,
      activeAfterConfirmA409: afterA409.activeElement,
      hijackedFocusToTaskA: hijackedToA,
      totalPosts: afterB200.posts.length,
    }
  }))

  // A12: Real 900ms wall-clock overlap — Touch-hold A (200 R1) overlapping Mouse-hold B (409)
  results.push(await runCase('A', 'A12_realtime_900ms_touch_A_200_R1_vs_mouse_B_409', 'overlap', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_B}', { mode: '409', detail: 'realtime conflict on B' })`)

    const rA = await page.rect(`#close-${TASK_A}`)
    await page.touchStart([{ id: 6, x: rA.cx, y: rA.cy }])
    await delay(1000)
    await page.touchEnd([{ id: 6, x: rA.cx, y: rA.cy }])
    await delay(80)

    const rB = await page.rect(`#close-${TASK_B}`)
    await page.mouseDown(rB.cx, rB.cy)
    await delay(1000)
    await page.mouseUp(rB.cx, rB.cy)
    await delay(80)

    const beforeA200 = await page.snapshot()
    await page.evalJs(`window.__SWEEP.resolvePost(0, { status: 200, receipt: 'R1' })`)
    await delay(100)
    await page.raf(2)
    const afterAll = await page.snapshot()
    const rowB = findRow(afterAll, TASK_B)

    const passed = beforeA200.posts.length === 2
      && afterAll.posts.length === 2
      && rowB?.refusedText === 'realtime conflict on B'
      && rowB?.inputValue === REASON_B
      && rowB?.confirmOpen === false
      && isB1OwnHolding(rowB?.holderText)
      && afterAll.activeElement !== 'body'

    return {
      passed,
      postsBeforeA200: beforeA200.posts.length,
      totalPosts: afterAll.posts.length,
      taskBRefused: rowB?.refusedText ?? null,
      taskBDraft: rowB?.inputValue ?? null,
      taskBConfirmOpen: rowB?.confirmOpen ?? null,
      taskBB1Holding: isB1OwnHolding(rowB?.holderText),
      activeAfterAll: afterAll.activeElement,
    }
  }, { interceptHoldTimers: false }))

  // =========================================================================
  // TRACK B — EXACT REAL-CHROME CANCELLATION FOCUS & DRAFT LANDING MECHANICS
  // =========================================================================

  // B1: Deep step-by-step instrumentation of `3c` focus fall to `document.body` WITH Drafts.Provider (R1)
  results.push(await runCase('B', 'B1_3c_step_by_step_instrumented_with_drafts_R1', 'cancellation', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs('window.__SWEEP.setTraceDomMutations(true)')
    await page.evalJs('window.__SWEEP.clearTrace()')

    // 1. Space-hold Task A -> POST A in flight (also instruments disabled focus-fixup!)
    await page.evalJs(`document.querySelector('#close-${TASK_A}').focus()`)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await page.keyUp(' ', 'Space', 32)
    await delay(40)
    await page.raf(2)
    const afterStartA = await page.snapshot()
    const traceAfterStartA = await page.getTrace()

    // 2. Edit Task B to a latest draft, then open Task B's .confirmstep via Enter
    await page.setReason(TASK_B, REASON_B_LATEST)
    await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
    await page.pressEnterNative()
    await page.raf(2)
    const before200 = await page.snapshot()
    const axBefore200 = await page.getAXSummary()

    // 3. Clear trace right before resolving Task A 200 OK (R1) and hold GET #2
    await page.evalJs('window.__SWEEP.clearTrace()')
    await page.evalJs('window.__SWEEP.holdNextGets(1)')
    await page.evalJs(`window.__SWEEP.resolvePost(0, { status: 200, receipt: 'R1' })`)
    await delay(60)
    await page.raf(2)
    const duringGet2 = await page.snapshot()
    const axDuringGet2 = await page.getAXSummary()

    // 4. Release GET #2 ([TASK_B]) -> remount
    await page.evalJs('window.__SWEEP.releaseGet(0)')
    await delay(60)
    await page.raf(2)
    const afterRemount = await page.snapshot()
    const axAfterRemount = await page.getAXSummary()
    const trace3c = await page.getTrace()

    // 5. Verify pressing Enter/Space while stranded on body triggers ZERO accidental sign/replay
    await page.pressEnterNative()
    await page.keyDown(' ', 'Space', 32)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await page.keyUp(' ', 'Space', 32)
    await delay(40)
    const afterStrandedKeys = await page.snapshot()

    const rowB = findRow(afterRemount, TASK_B)
    const removeChildEnter = trace3c.find((e) => e.kind === 'dom:removeChild_enter') ?? null
    const removeChildExit = trace3c.find((e) => e.kind === 'dom:removeChild_exit') ?? null
    const blurDuringUnmount = trace3c.filter((e) => e.kind === 'event:blur' || e.kind === 'event:focusout')
    const disabledStepsOnA = traceAfterStartA.filter((e) =>
      e.kind === 'dom:disabled' || e.kind === 'dom:setAttribute' || e.kind === 'mo:attr'
      || (e.kind === 'event:blur' && String(e.target).includes(TASK_A)))

    const passed = duringGet2.sectionPresent === true
      && rowB?.confirmOpen === true
      && afterRemount.activeElement !== 'body'
      && axAfterRemount.focusedInteractive.length > 0

    return {
      passed,
      disabledFocusFixupOnTaskA: {
        activeAfterStartA: afterStartA.activeElement,
        disabledSteps: disabledStepsOnA,
      },
      before200: {
        active: before200.activeElement,
        confirmOpen: findRow(before200, TASK_B)?.confirmOpen ?? null,
        draft: findRow(before200, TASK_B)?.inputValue ?? null,
        axFocused: axBefore200.focusedInteractive,
      },
      duringGet2: {
        sectionPresent: duringGet2.sectionPresent,
        active: duringGet2.activeElement,
        axFocusedInteractiveCount: axDuringGet2.focusedInteractive.length,
      },
      afterRemount: {
        sectionPresent: afterRemount.sectionPresent,
        confirmOpen: rowB?.confirmOpen ?? null,
        active: afterRemount.activeElement,
        axFocusedInteractive: axAfterRemount.focusedInteractive,
        axLiveRegions: axAfterRemount.liveRegions,
        latestDraftPreserved: rowB?.inputValue === REASON_B_LATEST,
        draftValue: rowB?.inputValue ?? null,
        b1HoldingIntact: isB1OwnHolding(rowB?.holderText),
      },
      removeChildFocusResetProof: { enter: removeChildEnter, exit: removeChildExit },
      blurOrFocusoutEventsDuring3c: blurDuringUnmount,
      trace3c,
      zeroAccidentalReplayOnStrandedKeys: afterStrandedKeys.posts.length === 1 && afterStrandedKeys.liveTimers.length === 0,
    }
  }))

  // B2: `3c` WITHOUT Drafts.Provider — BOTH focus AND latest draft wiped!
  results.push(await runCase('B', 'B2_3c_without_drafts_R1_wipes_confirm_focus_and_latest_draft', 'cancellation', async (page) => {
    await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
    await page.evalJs('window.__SWEEP.setTraceDomMutations(true)')

    await page.evalJs(`document.querySelector('#close-${TASK_A}').focus()`)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(2)
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await page.keyUp(' ', 'Space', 32)
    await delay(40)

    await page.setReason(TASK_B, REASON_B_LATEST)
    await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
    await page.pressEnterNative()
    await page.raf(2)
    const before200 = await page.snapshot()

    await page.evalJs('window.__SWEEP.clearTrace()')
    await page.evalJs(`window.__SWEEP.resolvePost(0, { status: 200, receipt: 'R1' })`)
    await delay(80)
    await page.raf(2)
    const afterRemount = await page.snapshot()
    const axAfter = await page.getAXSummary()
    const trace = await page.getTrace()
    const rowB = findRow(afterRemount, TASK_B)

    const passed = rowB?.confirmOpen === true
      && rowB?.inputValue === REASON_B_LATEST
      && afterRemount.activeElement !== 'body'

    return {
      passed,
      draftBefore200: findRow(before200, TASK_B)?.inputValue ?? null,
      activeBefore200: before200.activeElement,
      draftAfterRemount: rowB?.inputValue ?? null,
      btnDisabledAfterRemount: rowB?.btnDisabled ?? null,
      confirmOpenAfterRemount: rowB?.confirmOpen ?? null,
      activeAfterRemount: afterRemount.activeElement,
      axFocusedInteractiveCount: axAfter.focusedInteractive.length,
      removeChildEvent: trace.find((e) => e.kind === 'dom:removeChild_exit') ?? null,
      totalPosts: afterRemount.posts.length,
    }
  }, { useMemory: false }))

  // B3: Keyboard cancellation paths (Escape from group/Confirm/Cancel + Enter/Space on Cancel) WITH & WITHOUT Drafts
  for (const useMemory of [true, false]) {
    results.push(await runCase(
      'B',
      `B3_keyboard_cancel_escape_and_cancel_btn_${useMemory ? 'with' : 'without'}_drafts`,
      'invariant',
      async (page) => {
        await page.setReason(TASK_B, REASON_B_LATEST)
        const legs = []

        // Leg 1: Escape from div.confirmstep
        await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
        await page.pressEnterNative()
        await page.raf(2)
        await page.pressEscapeNative()
        await page.raf(2)
        let s = await page.snapshot()
        let ax = await page.getAXSummary()
        legs.push({
          leg: 'escape_from_group',
          confirmOpen: findRow(s, TASK_B)?.confirmOpen,
          active: s.activeElement,
          axFocused: ax.focusedInteractive,
          draft: findRow(s, TASK_B)?.inputValue,
          posts: s.posts.length,
        })

        // Leg 2: Escape from Confirm button
        await page.pressEnterNative()
        await page.raf(2)
        await page.keyPress('Tab', 'Tab', 9)
        await page.raf(2)
        await page.pressEscapeNative()
        await page.raf(2)
        s = await page.snapshot()
        ax = await page.getAXSummary()
        legs.push({
          leg: 'escape_from_confirm_btn',
          confirmOpen: findRow(s, TASK_B)?.confirmOpen,
          active: s.activeElement,
          axFocused: ax.focusedInteractive,
          draft: findRow(s, TASK_B)?.inputValue,
          posts: s.posts.length,
        })

        // Leg 3: Tab to Cancel button + Enter
        await page.pressEnterNative()
        await page.raf(2)
        await page.keyPress('Tab', 'Tab', 9)
        await page.keyPress('Tab', 'Tab', 9)
        await page.raf(2)
        const onCancel = (await page.snapshot()).activeElement
        await page.pressEnterNative()
        await page.raf(2)
        s = await page.snapshot()
        ax = await page.getAXSummary()
        legs.push({
          leg: 'enter_on_cancel_btn',
          activeBeforeCancel: onCancel,
          confirmOpen: findRow(s, TASK_B)?.confirmOpen,
          active: s.activeElement,
          axFocused: ax.focusedInteractive,
          draft: findRow(s, TASK_B)?.inputValue,
          posts: s.posts.length,
        })

        // Leg 4: Tab to Cancel button + Space (ensure keyUp does not re-open or start hold on #close-TASK_B!)
        await page.pressEnterNative()
        await page.raf(2)
        await page.keyPress('Tab', 'Tab', 9)
        await page.keyPress('Tab', 'Tab', 9)
        await page.raf(2)
        await page.keyDown(' ', 'Space', 32)
        await page.raf(1)
        await page.keyUp(' ', 'Space', 32)
        await delay(40)
        await page.raf(2)
        s = await page.snapshot()
        ax = await page.getAXSummary()
        legs.push({
          leg: 'space_on_cancel_btn',
          confirmOpen: findRow(s, TASK_B)?.confirmOpen,
          holding: findRow(s, TASK_B)?.holding,
          liveTimers: s.liveTimers.length,
          active: s.activeElement,
          axFocused: ax.focusedInteractive,
          draft: findRow(s, TASK_B)?.inputValue,
          posts: s.posts.length,
        })

        const passed = legs.every((l) =>
          l.confirmOpen === false
          && l.active?.includes(`close-${TASK_B}`)
          && l.draft === REASON_B_LATEST
          && l.posts === 0
          && l.axFocused.length === 1
          && l.axFocused[0].role === 'button')

        return { passed, useMemory, legs }
      },
      { useMemory },
    ))
  }

  // B4: Real Chrome MOUSE click & TOUCH tap on Cancel & Confirm buttons inside .confirmstep (macOS/touch onBlur race probe!)
  for (const useMemory of [true, false]) {
    results.push(await runCase(
      'B',
      `B4_real_mouse_and_touch_click_on_cancel_and_confirm_${useMemory ? 'with' : 'without'}_drafts`,
      'cancellation',
      async (page) => {
        await page.setReason(TASK_B, REASON_B_LATEST)
        await page.evalJs('window.__SWEEP.setTraceDomMutations(true)')

        // Leg 1: Real MOUSE click on Cancel button inside Task B's .confirmstep
        await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
        await page.pressEnterNative()
        await page.raf(2)
        await page.evalJs('window.__SWEEP.clearTrace()')
        const rCancel1 = await page.rect(`.confirmstep button.quiet`)
        await page.mouseClick(rCancel1.cx, rCancel1.cy)
        await delay(50)
        await page.raf(2)
        const afterMouseCancel = await page.snapshot()
        const axMouseCancel = await page.getAXSummary()
        const traceMouseCancel = await page.getTrace()

        // Leg 2: Real TOUCH tap on Cancel button inside Task B's .confirmstep
        await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
        await page.pressEnterNative()
        await page.raf(2)
        await page.evalJs('window.__SWEEP.clearTrace()')
        const rCancel2 = await page.rect(`.confirmstep button.quiet`)
        await page.touchStart([{ id: 7, x: rCancel2.cx, y: rCancel2.cy }])
        await delay(30)
        await page.touchEnd([{ id: 7, x: rCancel2.cx, y: rCancel2.cy }])
        await delay(100)
        await page.raf(2)
        const afterTouchCancel = await page.snapshot()
        const axTouchCancel = await page.getAXSummary()
        const traceTouchCancel = await page.getTrace()

        // Leg 3: Real MOUSE click on Confirm button (verify whether onBlur drops Confirm before click!)
        await page.evalJs(`window.__SWEEP.setPostMode('${TASK_B}', { mode: '409', detail: 'mouse confirm reached wire' })`)
        await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
        await page.pressEnterNative()
        await page.raf(2)
        await page.evalJs('window.__SWEEP.clearTrace()')
        const rConfirm1 = await page.rect(`#close-${TASK_B}-confirm`)
        await page.mouseClick(rConfirm1.cx, rConfirm1.cy)
        await delay(80)
        await page.raf(2)
        const afterMouseConfirm = await page.snapshot()
        const traceMouseConfirm = await page.getTrace()

        // Leg 4: Real TOUCH tap on Confirm button (verify whether touch onBlur drops Confirm before click!)
        await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
        await page.pressEnterNative()
        await page.raf(2)
        await page.evalJs('window.__SWEEP.clearTrace()')
        const rConfirm2 = await page.rect(`#close-${TASK_B}-confirm`)
        await page.touchStart([{ id: 8, x: rConfirm2.cx, y: rConfirm2.cy }])
        await delay(30)
        await page.touchEnd([{ id: 8, x: rConfirm2.cx, y: rConfirm2.cy }])
        await delay(100)
        await page.raf(2)
        const afterTouchConfirm = await page.snapshot()
        const traceTouchConfirm = await page.getTrace()

        const mouseCancelRestoredFocus = Boolean(afterMouseCancel.activeElement?.includes(`close-${TASK_B}`))
        const touchCancelRestoredFocus = Boolean(afterTouchCancel.activeElement?.includes(`close-${TASK_B}`))
        const mouseConfirmPosted = afterMouseConfirm.posts.length === 1
        const touchConfirmPosted = afterTouchConfirm.posts.length === 2

        const passed = mouseCancelRestoredFocus
          && touchCancelRestoredFocus
          && mouseConfirmPosted
          && touchConfirmPosted

        return {
          passed,
          useMemory,
          mouseCancel: {
            active: afterMouseCancel.activeElement,
            restoredFocus: mouseCancelRestoredFocus,
            confirmOpen: findRow(afterMouseCancel, TASK_B)?.confirmOpen,
            draft: findRow(afterMouseCancel, TASK_B)?.inputValue,
            axFocused: axMouseCancel.focusedInteractive,
            events: traceMouseCancel.map((e) => `${e.kind}(target=${e.target ?? e.removed ?? e.node},rel=${e.relatedTarget},active=${e.active ?? e.activeAfter})`),
          },
          touchCancel: {
            active: afterTouchCancel.activeElement,
            restoredFocus: touchCancelRestoredFocus,
            confirmOpen: findRow(afterTouchCancel, TASK_B)?.confirmOpen,
            draft: findRow(afterTouchCancel, TASK_B)?.inputValue,
            axFocused: axTouchCancel.focusedInteractive,
            events: traceTouchCancel.map((e) => `${e.kind}(target=${e.target ?? e.removed ?? e.node},rel=${e.relatedTarget},active=${e.active ?? e.activeAfter})`),
          },
          mouseConfirm: {
            posts: afterMouseConfirm.posts.length,
            confirmPosted: mouseConfirmPosted,
            active: afterMouseConfirm.activeElement,
            draft: findRow(afterMouseConfirm, TASK_B)?.inputValue,
            events: traceMouseConfirm.map((e) => `${e.kind}(target=${e.target ?? e.removed ?? e.node},rel=${e.relatedTarget},active=${e.active ?? e.activeAfter})`),
          },
          touchConfirm: {
            posts: afterTouchConfirm.posts.length,
            confirmPosted: touchConfirmPosted,
            active: afterTouchConfirm.activeElement,
            draft: findRow(afterTouchConfirm, TASK_B)?.inputValue,
            events: traceTouchConfirm.map((e) => `${e.kind}(target=${e.target ?? e.removed ?? e.node},rel=${e.relatedTarget},active=${e.active ?? e.activeAfter})`),
          },
        }
      },
      { useMemory },
    ))
  }

  // B5: Blur cancellation paths (Shift+Tab back, click reason input, click non-focusable whitespace)
  for (const useMemory of [true, false]) {
    results.push(await runCase(
      'B',
      `B5_blur_cancel_tab_input_whitespace_${useMemory ? 'with' : 'without'}_drafts`,
      'invariant',
      async (page) => {
        await page.setReason(TASK_B, REASON_B_LATEST)

        // Leg 1: Shift+Tab from div.confirmstep -> lands on #close-TASK_B, step closes
        await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
        await page.pressEnterNative()
        await page.raf(2)
        await page.keyPress('Tab', 'Tab', 9, 8) // Shift=8
        await page.raf(2)
        const afterShiftTab = await page.snapshot()
        const axShiftTab = await page.getAXSummary()

        // Leg 2: Click #walk-TASK_B while .confirmstep is open -> closes step, focuses input, preserves latest draft
        await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
        await page.pressEnterNative()
        await page.raf(2)
        const rInp = await page.rect(`#walk-${TASK_B}`)
        await page.mouseClick(rInp.cx, rInp.cy)
        await page.raf(2)
        const afterInputClick = await page.snapshot()
        const axInputClick = await page.getAXSummary()

        // Leg 3: Click non-focusable .escwho on Task B -> closes step via !relatedTarget, active falls to body, draft preserved
        await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
        await page.pressEnterNative()
        await page.raf(2)
        const rWho = await page.rect(`#esc-who-${TASK_B}`)
        await page.mouseClick(rWho.cx, rWho.cy)
        await page.raf(2)
        const afterWhitespaceClick = await page.snapshot()
        const axWhitespaceClick = await page.getAXSummary()

        const passed = findRow(afterShiftTab, TASK_B)?.confirmOpen === false
          && Boolean(afterShiftTab.activeElement?.includes(`close-${TASK_B}`))
          && findRow(afterInputClick, TASK_B)?.confirmOpen === false
          && Boolean(afterInputClick.activeElement?.includes(`walk-${TASK_B}`))
          && findRow(afterInputClick, TASK_B)?.inputValue === REASON_B_LATEST
          && findRow(afterWhitespaceClick, TASK_B)?.confirmOpen === false
          && findRow(afterWhitespaceClick, TASK_B)?.inputValue === REASON_B_LATEST
          && afterWhitespaceClick.posts.length === 0

        return {
          passed,
          useMemory,
          shiftTab: {
            active: afterShiftTab.activeElement,
            confirmOpen: findRow(afterShiftTab, TASK_B)?.confirmOpen,
            axFocused: axShiftTab.focusedInteractive,
          },
          inputClick: {
            active: afterInputClick.activeElement,
            confirmOpen: findRow(afterInputClick, TASK_B)?.confirmOpen,
            draft: findRow(afterInputClick, TASK_B)?.inputValue,
            axFocused: axInputClick.focusedInteractive,
          },
          whitespaceClick: {
            active: afterWhitespaceClick.activeElement,
            confirmOpen: findRow(afterWhitespaceClick, TASK_B)?.confirmOpen,
            draft: findRow(afterWhitespaceClick, TASK_B)?.inputValue,
            axFocusedCount: axWhitespaceClick.focusedInteractive.length,
          },
          totalPosts: afterWhitespaceClick.posts.length,
        }
      },
      { useMemory },
    ))
  }

  // B6: Reason edit & reason clear cancellation paths (with and without Drafts.Provider)
  results.push(await runCase('B', 'B6_reason_edit_and_clear_cancellation_mechanics', 'invariant', async (page) => {
    await page.setReason(TASK_B, REASON_B_LATEST)
    await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
    await page.pressEnterNative()
    await page.raf(2)

    // Edit reason programmatically / via input event while confirmstep open
    const edited = `${REASON_B_LATEST} — verified`
    await page.setReason(TASK_B, edited)
    const afterEdit = await page.snapshot()

    // Re-open confirmstep, then clear reason to whitespace
    await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
    await page.pressEnterNative()
    await page.raf(2)
    await page.setReason(TASK_B, '   ')
    const afterClear = await page.snapshot()
    const axClear = await page.getAXSummary()

    const rowEdit = findRow(afterEdit, TASK_B)
    const rowClear = findRow(afterClear, TASK_B)
    const passed = rowEdit?.confirmOpen === false
      && rowEdit?.inputValue === edited
      && Boolean(afterEdit.activeElement?.includes(`walk-${TASK_B}`))
      && rowClear?.confirmOpen === false
      && rowClear?.btnDisabled === true
      && Boolean(afterClear.activeElement?.includes(`walk-${TASK_B}`))
      && afterClear.posts.length === 0

    return {
      passed,
      afterEdit: {
        confirmOpen: rowEdit?.confirmOpen,
        draft: rowEdit?.inputValue,
        active: afterEdit.activeElement,
      },
      afterClear: {
        confirmOpen: rowClear?.confirmOpen,
        btnDisabled: rowClear?.btnDisabled,
        draft: rowClear?.inputValue,
        active: afterClear.activeElement,
        axFocused: axClear.focusedInteractive,
      },
      totalPosts: afterClear.posts.length,
    }
  }))

  // B7: Aborted holds (early Space release, mouse pointerleave, early touch lift, mid-hold Enter)
  results.push(await runCase('B', 'B7_aborted_holds_space_mouse_touch_and_midhold_enter', 'cancellation', async (page) => {
    await page.setReason(TASK_B, REASON_B_LATEST)

    // Leg 1: Early Space release (before HOLD_MS)
    await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(2)
    const spaceHolding = findRow(await page.snapshot(), TASK_B)?.holding
    await page.keyUp(' ', 'Space', 32)
    await page.raf(2)
    const afterEarlySpace = await page.snapshot()

    // Leg 2: Mouse-hold cancelled by pointerleave (move cursor off button before release)
    const rB = await page.rect(`#close-${TASK_B}`)
    await page.mouseDown(rB.cx, rB.cy)
    await page.raf(2)
    const mouseHolding = findRow(await page.snapshot(), TASK_B)?.holding
    await page.mouseMove(5, 5)
    await page.mouseUp(5, 5)
    await page.raf(2)
    const afterMouseLeave = await page.snapshot()

    // Leg 2b: Aborted mouse-hold ON button (hold 300ms < 900ms, then release on button -> does click pop confirmstep?)
    await page.evalJs('window.__SWEEP.clearTrace()')
    await page.mouseDown(rB.cx, rB.cy)
    await delay(300)
    const mouseHold300 = findRow(await page.snapshot(), TASK_B)?.holding
    await page.mouseUp(rB.cx, rB.cy)
    await delay(60)
    await page.raf(2)
    const afterAbortedMouse300 = await page.snapshot()
    if (findRow(afterAbortedMouse300, TASK_B)?.confirmOpen) {
      await page.pressEscapeNative()
      await page.raf(2)
    }

    // Leg 3: Early touch lift (aborted touch hold < 900ms — check if compat click pops confirmstep!)
    await page.evalJs('window.__SWEEP.clearTrace()')
    await page.touchStart([{ id: 9, x: rB.cx, y: rB.cy }])
    await delay(300)
    const touchHolding = findRow(await page.snapshot(), TASK_B)?.holding
    await page.touchEnd([{ id: 9, x: rB.cx, y: rB.cy }])
    await delay(100)
    await page.raf(2)
    const afterEarlyTouch = await page.snapshot()
    const traceEarlyTouch = await page.getTrace()
    if (findRow(afterEarlyTouch, TASK_B)?.confirmOpen) {
      await page.pressEscapeNative()
      await page.raf(2)
    }

    // Leg 4: Mid-hold Enter interrupting active Space-hold before HOLD_MS
    await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
    await page.keyDown(' ', 'Space', 32)
    await page.raf(2)
    await page.pressEnterNative()
    await page.keyUp(' ', 'Space', 32)
    await page.raf(2)
    const liveTimersAfterEnter = (await page.snapshot()).liveTimers.length
    await page.evalJs('window.__SWEEP.fireLiveTimers()')
    await delay(40)
    const afterMidHoldEnter = await page.snapshot()

    const earlySpaceOk = spaceHolding === true && findRow(afterEarlySpace, TASK_B)?.holding === false
      && afterEarlySpace.liveTimers.length === 0 && Boolean(afterEarlySpace.activeElement?.includes(`close-${TASK_B}`))
    const mouseLeaveOk = mouseHolding === true && findRow(afterMouseLeave, TASK_B)?.holding === false
      && afterMouseLeave.liveTimers.length === 0
    const midHoldEnterOk = liveTimersAfterEnter === 0
      && findRow(afterMidHoldEnter, TASK_B)?.confirmOpen === true
      && afterMidHoldEnter.activeElement === 'div.confirmstep'
      && afterMidHoldEnter.posts.length === 0
    const earlyTouchDidNotPopConfirm = findRow(afterEarlyTouch, TASK_B)?.confirmOpen === false
    const abortedMouse300DidNotPopConfirm = findRow(afterAbortedMouse300, TASK_B)?.confirmOpen === false

    const passed = earlySpaceOk && mouseLeaveOk && midHoldEnterOk
      && earlyTouchDidNotPopConfirm && abortedMouse300DidNotPopConfirm
      && afterMidHoldEnter.posts.length === 0

    return {
      passed,
      earlySpace: {
        holdingDuring: spaceHolding,
        holdingAfter: findRow(afterEarlySpace, TASK_B)?.holding,
        liveTimers: afterEarlySpace.liveTimers.length,
        active: afterEarlySpace.activeElement,
        draft: findRow(afterEarlySpace, TASK_B)?.inputValue,
      },
      mouseLeave: {
        holdingDuring: mouseHolding,
        holdingAfter: findRow(afterMouseLeave, TASK_B)?.holding,
        liveTimers: afterMouseLeave.liveTimers.length,
        confirmOpen: findRow(afterMouseLeave, TASK_B)?.confirmOpen,
      },
      abortedMouse300ms: {
        holdingDuring: mouseHold300,
        confirmOpenAfterUp: findRow(afterAbortedMouse300, TASK_B)?.confirmOpen,
        activeAfterUp: afterAbortedMouse300.activeElement,
      },
      earlyTouch300ms: {
        holdingDuring: touchHolding,
        confirmOpenAfterLift: findRow(afterEarlyTouch, TASK_B)?.confirmOpen,
        activeAfterLift: afterEarlyTouch.activeElement,
        events: traceEarlyTouch.map((e) => `${e.kind}(target=${e.target})`),
      },
      midHoldEnter: {
        liveTimersAfterEnter,
        confirmOpen: findRow(afterMidHoldEnter, TASK_B)?.confirmOpen,
        active: afterMidHoldEnter.activeElement,
        draft: findRow(afterMidHoldEnter, TASK_B)?.inputValue,
        posts: afterMidHoldEnter.posts.length,
      },
    }
  }))

  // B8: Cross-task 3a (active typing latest draft) & 3b (active Space-hold) WITH vs WITHOUT Drafts.Provider
  for (const useMemory of [true, false]) {
    results.push(await runCase(
      'B',
      `B8_cross_task_3a_typing_latest_draft_${useMemory ? 'with' : 'without'}_drafts`,
      'cancellation',
      async (page) => {
        await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
        await page.evalJs(`document.querySelector('#close-${TASK_A}').focus()`)
        await page.keyDown(' ', 'Space', 32)
        await page.raf(2)
        await page.evalJs('window.__SWEEP.fireLiveTimers()')
        await page.keyUp(' ', 'Space', 32)
        await delay(40)

        // Focus Task B input and edit to latest draft while Task A POST is in flight
        await page.setReason(TASK_B, REASON_B_LATEST)
        await page.evalJs(`document.querySelector('#walk-${TASK_B}').focus()`)
        await page.raf(2)
        const before200 = await page.snapshot()

        // Task A settles 200 R1
        await page.evalJs(`window.__SWEEP.resolvePost(0, { status: 200, receipt: 'R1' })`)
        await delay(80)
        await page.raf(2)
        const after200 = await page.snapshot()
        const axAfter = await page.getAXSummary()
        const rowB = findRow(after200, TASK_B)

        const focusKept = Boolean(after200.activeElement?.includes(`walk-${TASK_B}`))
        const draftKept = rowB?.inputValue === REASON_B_LATEST
        const passed = focusKept && draftKept && after200.posts.length === 1

        return {
          passed,
          useMemory,
          activeBefore200: before200.activeElement,
          activeAfter200: after200.activeElement,
          focusKept,
          draftBefore200: findRow(before200, TASK_B)?.inputValue ?? null,
          draftAfter200: rowB?.inputValue ?? null,
          draftKept,
          btnDisabledAfter200: rowB?.btnDisabled ?? null,
          axFocusedInteractiveCount: axAfter.focusedInteractive.length,
          totalPosts: after200.posts.length,
        }
      },
      { useMemory },
    ))

    results.push(await runCase(
      'B',
      `B8b_cross_task_3b_active_space_hold_latest_draft_${useMemory ? 'with' : 'without'}_drafts`,
      'cancellation',
      async (page) => {
        await page.evalJs(`window.__SWEEP.setPostMode('${TASK_A}', { mode: 'hold' })`)
        await page.evalJs(`window.__SWEEP.setPostMode('${TASK_B}', { mode: '200', receipt: 'R1' })`)
        await page.evalJs(`document.querySelector('#close-${TASK_A}').focus()`)
        await page.keyDown(' ', 'Space', 32)
        await page.raf(2)
        await page.evalJs('window.__SWEEP.fireLiveTimers()')
        await page.keyUp(' ', 'Space', 32)
        await delay(40)

        await page.setReason(TASK_B, REASON_B_LATEST)
        await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
        await page.keyDown(' ', 'Space', 32)
        await page.raf(2)
        const before200 = await page.snapshot()

        // Task A settles 200 R1 while operator is mid-hold on Task B
        await page.evalJs(`window.__SWEEP.resolvePost(0, { status: 200, receipt: 'R1' })`)
        await delay(80)
        await page.raf(2)
        const after200 = await page.snapshot()
        await page.keyUp(' ', 'Space', 32)
        await delay(40)
        const afterKeyUp = await page.snapshot()
        const axAfter = await page.getAXSummary()
        const rowB = findRow(afterKeyUp, TASK_B)

        const holdSurvived = findRow(after200, TASK_B)?.holding === true && after200.liveTimers.length === 1
        const draftKept = rowB?.inputValue === REASON_B_LATEST
        const zeroReplay = afterKeyUp.posts.length === 1 && rowB?.confirmOpen === false
        const passed = holdSurvived && draftKept && zeroReplay && afterKeyUp.activeElement !== 'body'

        return {
          passed,
          useMemory,
          holdingBefore200: findRow(before200, TASK_B)?.holding ?? null,
          holdingAfter200: findRow(after200, TASK_B)?.holding ?? null,
          liveTimersAfter200: after200.liveTimers.length,
          activeAfter200: after200.activeElement,
          activeAfterKeyUp: afterKeyUp.activeElement,
          draftAfter200: rowB?.inputValue ?? null,
          draftKept,
          btnDisabledAfter200: rowB?.btnDisabled ?? null,
          zeroReplay,
          axFocusedInteractiveCount: axAfter.focusedInteractive.length,
          totalPosts: afterKeyUp.posts.length,
        }
      },
      { useMemory },
    ))
  }

  // B9: Real Chrome vs jsdom side-by-side proof of Focus Fixup Rule divergence
  const jsdomCheck = await runJsdomContrastCheck()
  results.push(await runCase('B', 'B9_chrome_vs_jsdom_focus_fixup_rule_comparison', 'diagnostic', async (page) => {
    await page.evalJs('window.__SWEEP.setTraceDomMutations(true)')
    await page.evalJs('window.__SWEEP.clearTrace()')

    // Probe 1 in real Chrome: disabling a focused button
    const chromeDisable = await page.evalJs(`(async () => {
      const btn = document.querySelector('#close-${TASK_A}');
      btn.focus();
      const activeBefore = document.activeElement?.id || document.activeElement?.tagName;
      btn.disabled = true;
      const activeSyncAfter = document.activeElement?.id || document.activeElement?.tagName?.toLowerCase();
      await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
      const activeRafAfter = document.activeElement?.id || document.activeElement?.tagName?.toLowerCase();
      btn.disabled = false;
      return { activeBefore, activeSyncAfter, activeRafAfter };
    })()`)
    const disableTrace = await page.getTrace()

    // Probe 2 in real Chrome: removing ancestor <section.escalations> while descendant .confirmstep is focused
    await page.evalJs(`document.querySelector('#close-${TASK_B}').focus()`)
    await page.pressEnterNative()
    await page.raf(2)
    await page.evalJs('window.__SWEEP.clearTrace()')
    const chromeRemove = await page.evalJs(`(() => {
      const sec = document.querySelector('section.escalations');
      const activeBefore = document.activeElement?.className || document.activeElement?.tagName;
      sec.parentNode.removeChild(sec);
      const activeSyncAfter = document.activeElement?.tagName?.toLowerCase();
      return { activeBefore, activeSyncAfter };
    })()`)
    const removeTrace = await page.getTrace()

    const chromeDisablesDropsFocus = chromeDisable.activeRafAfter === 'body'
    const jsdomDisablesKeepsFocus = jsdomCheck.available && jsdomCheck.disabledDropsFocusToBody === false
    const chromeRemoveBlurEvents = removeTrace.filter((e) => e.kind === 'event:blur' || e.kind === 'event:focusout')
    const chromeRemoveDropsFocusWithBlur = chromeRemove.activeSyncAfter === 'body'
      && chromeRemoveBlurEvents.length === 2
    const jsdomRemoveDropsFocusWithoutBlur = jsdomCheck.available
      && jsdomCheck.removeAncestorDropsFocusToBody === true
      && !jsdomCheck.blurEventsRecorded.some((e) => e.target === 'step-b')

    // This diagnostic succeeds when it proves BOTH exact real-Chrome vs jsdom divergences cleanly
    const passed = chromeDisablesDropsFocus && jsdomDisablesKeepsFocus
      && chromeRemoveDropsFocusWithBlur && jsdomRemoveDropsFocusWithoutBlur

    return {
      passed,
      chrome: {
        disableProbe: chromeDisable,
        disableBlurEvents: disableTrace.filter((e) => e.kind === 'event:blur' || e.kind === 'event:focusout'),
        removeSectionProbe: chromeRemove,
        removeSectionBlurEvents: chromeRemoveBlurEvents,
      },
      jsdom: jsdomCheck,
      divergenceConfirmed: {
        disabledFocusFixupDiffers: chromeDisablesDropsFocus && jsdomDisablesKeepsFocus,
        removeAncestorDispatchesBlurInChromeButNotJsdom: chromeRemoveDropsFocusWithBlur && jsdomRemoveDropsFocusWithoutBlur,
      },
    }
  }))

  const passedCount = results.filter((r) => r.status === 'PASS').length
  const defectCount = results.filter((r) => r.status === 'DEFECT').length
  const errorCount = results.filter((r) => r.status === 'ERROR').length

  const summary = {
    total: results.length,
    passed: passedCount,
    defects: defectCount,
    errors: errorCount,
    trackA: {
      total: results.filter((r) => r.track === 'A').length,
      passed: results.filter((r) => r.track === 'A' && r.status === 'PASS').length,
      defects: results.filter((r) => r.track === 'A' && r.status === 'DEFECT').length,
      errors: results.filter((r) => r.track === 'A' && r.status === 'ERROR').length,
    },
    trackB: {
      total: results.filter((r) => r.track === 'B').length,
      passed: results.filter((r) => r.track === 'B' && r.status === 'PASS').length,
      defects: results.filter((r) => r.track === 'B' && r.status === 'DEFECT').length,
      errors: results.filter((r) => r.track === 'B' && r.status === 'ERROR').length,
    },
  }

  if (JSON_MODE) {
    console.log(JSON.stringify({ summary, results }, null, 2))
  } else {
    for (const r of results) {
      const { track, name, kind, status, passed: _p, ...detail } = r
      console.log(`[${status}] (Track ${track} · ${kind}) ${name} ${JSON.stringify(detail)}`)
    }
    console.log(
      `SUMMARY: ${passedCount} passed, ${defectCount} defects witnessed, ${errorCount} errors (${results.length} total; Track A: ${summary.trackA.passed}P/${summary.trackA.defects}D/${summary.trackA.errors}E, Track B: ${summary.trackB.passed}P/${summary.trackB.defects}D/${summary.trackB.errors}E)`,
    )
  }

  if (errorCount > 0) process.exit(2)
  if (STRICT_MODE && defectCount > 0) process.exit(1)
  process.exit(0)
}

main().catch((err) => {
  console.error(err)
  process.exit(2)
})
