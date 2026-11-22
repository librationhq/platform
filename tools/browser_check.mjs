#!/usr/bin/env node
// tools/browser_check.mjs: check a page you built in a real browser engine, on this machine, before a pull request.
//
// HOW TO RUN (Node 22 or later; nothing to install beyond `npm ci` in web/, which brings the axe-core this uses):
//
//     node tools/browser_check.mjs check  <target>... [--list FILE] [--widths 1280,640,320] [--out DIR] [--report FILE]
//     node tools/browser_check.mjs shots|axe|keys|reflow|targets  <target>... [same options]
//     node tools/browser_check.mjs --self-test
//
//   A target is http://127.0.0.1:<port>/..., http://localhost:<port>/..., or a file (a path or a file:// URL) under
//   one of the roots given with --root (default: this repository and the temp folder). Anything else is refused
//   before the engine starts. --list FILE reads targets one per line (blank lines and lines starting with # skipped).
//   Serve a build first, for example:  python3 -m http.server 4173 --bind 127.0.0.1 --directory web/dist
//
//   The engine is Playwright's headless shell: the path in LIBRATION_BROWSER_SHELL, else the newest
//   chromium_headless_shell-*/**/chrome-headless-shell under PLAYWRIGHT_BROWSERS_PATH, else under Playwright's
//   default cache for this platform. It is started in one process (--single-process: the only form a sandboxed agent
//   session can start), in a fresh profile under the temp folder, and ended, with its profile removed, on success,
//   failure and interruption. While a page loads, every request that is not local (127.0.0.1, localhost, or a file
//   under the roots) is failed by the tool and listed in the report.
//
// COMMANDS (each per target, and per width unless said):
//   shots    a full-page PNG into --out. A width under 500 is emulated as a phone (mobile viewport, touch).
//   axe      axe-core with the WCAG 2.0, 2.1 and 2.2 A and AA tags. Violations AND incomplete results fail.
//            Its rule target-size is off: the `targets` command owns 2.5.8 and states its exceptions.
//   keys     Tab from the top until focus comes back to the first stop (or leaves the page twice), at most 200 stops.
//            Per stop: the element, its role and name from the engine's Accessibility domain, its box, whether a
//            focus indicator is visible, whether it is hidden behind another element (at the centre of the visible
//            part of each box it draws), whether it is outside the viewport. Fails: no visible indicator (focus-not-visible), obscured
//            (focus-obscured), outside the viewport (focus-offscreen), focus that does not move on or cycles without
//            the first stop (keyboard-trap), more than 200 stops (tab-limit), and an element a pointer can click
//            that Tab never reached (pointer-only).
//   reflow   once per target, at 320 CSS pixels as a desktop window (what 400% zoom of 1280 gives, WCAG 1.4.10):
//            horizontal overflow of the document, and the outermost elements that cause it (horizontal-overflow).
//   targets  pointer targets under 24 by 24 CSS pixels that no implemented exception of WCAG 2.2 SC 2.5.8 excuses
//            (target-size). Implemented: Spacing (a 24 px circle on the target's centre meets no other target and
//            no other undersized target's circle), Inline (an inline element whose block also holds text outside
//            targets), User agent control (an <input> whose size equals an unstyled <input> of its type).
//            NOT implemented, so never used to excuse: Equivalent, Essential.
//   check    all of the above. With --report, one JSON report. Exit 1 if anything failed or could not run.
//
// EXIT: 0 everything ran and nothing failed; 1 something failed or could not run; 2 a usage error or a refused
// target (the engine is not started); 3 no engine, or no axe-core, found; 130 interrupted.
//
// HOW THE FOCUS INDICATOR IS JUDGED: a pixel difference. The tool screenshots the element's box grown by 8 px on every
// side while it has focus from Tab, then calls blur() and screenshots the same box again; the indicator counts as
// visible when at least 4 pixels differ by 16 or more in a colour channel. Text carets are made transparent first.
// The computed outline is reported beside it, as information only.
//
// WHAT IT CANNOT TELL (also written into every report):
//   - It is one Chromium engine in one process: not how a member's browser runs. WebKit and Gecko are not checked.
//   - The pixel test sees that something changed on focus, not that the change meets 3:1 contrast or the area of
//     WCAG 2.4.13; an indicator drawn more than 8 px outside the box, or animated elsewhere, is missed or miscounted;
//     a page whose focus or blur handlers move focus cannot be measured (focus-indicator-unmeasured).
//   - "Obscured" is a hit test at the centre of the visible part of each box the element draws (one per line for
//     a wrapped link); it fails when every such point hits something else. A cover with pointer-events: none is
//     not seen; partial covering away from those points is not seen.
//   - "Clickable" is: native controls, an onclick attribute or property, an interactive ARIA role, cursor: pointer,
//     or a click/pointer/touch listener added with addEventListener on the element itself (the tool wraps
//     addEventListener before the page's scripts run). A handler delegated to an ancestor (React's onClick is
//     one) is seen only through cursor: pointer.
//   - Contents of cross-origin iframes are not walked; same-origin iframes are seen as one stop.
//   - Reflow content clipped by overflow: hidden is not reported; the 2-D content exception (maps, tables) is not
//     applied: such content is reported and needs a human to judge.
//   - axe-core's incomplete results are reported as failures because they are unknown, not because they are wrong.
//   - Disabled controls are left out of targets and pointer-only: a button disabled until a box is filled is
//     never checked, because nothing is typed or clicked.
//   - Screen readers, zoom of text alone, motion, timing, and anything after a click or a form submission.
//
// `--self-test --report FILE` also writes the self-test's full results.
import { spawn, spawnSync } from 'node:child_process'
import { existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, realpathSync, rmSync, statSync, writeFileSync, accessSync, constants } from 'node:fs'
import { createServer } from 'node:http'
import { homedir, tmpdir } from 'node:os'
import { dirname, join, resolve, sep } from 'node:path'
import { setTimeout as sleep } from 'node:timers/promises'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { inflateSync } from 'node:zlib'

const THIS_FILE = fileURLToPath(import.meta.url)
const REPO = dirname(dirname(THIS_FILE))
const AXE_PATH = join(REPO, 'web', 'node_modules', 'axe-core', 'axe.min.js')
const COMMANDS = ['shots', 'axe', 'keys', 'reflow', 'targets', 'check']
const PER_WIDTH = ['shots', 'axe', 'targets', 'keys']
const DEFAULT_WIDTHS = [1280, 640, 320]
const PHONE_BELOW = 500
const REFLOW_WIDTH = 320
const MAX_STOPS = 200
const RING_MARGIN = 8 // CSS px around the focused element that the indicator screenshots cover
const PIXEL_DELTA = 16 // a channel difference at least this large counts a pixel as changed
const MIN_CHANGED = 4 // at least this many changed pixels count as a visible indicator
const AXE_TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22a', 'wcag22aa']
const IS_NOT = ["one process: not how a member's browser runs", 'WebKit not checked']
const CANNOT_TELL = [
  'one Chromium engine in one process: not how a member\'s browser runs; WebKit and Gecko are not checked',
  'focus indicator: a pixel difference in the box grown by 8 px; it does not judge contrast (3:1) or area (WCAG 2.4.13)',
  'obscured focus: a hit test at the centre of the visible part of each box the element draws; a cover with pointer-events: none is not seen',
  'clickable: native controls, onclick, interactive roles, cursor: pointer, listeners added on the element; delegated handlers only through cursor: pointer',
  'target size: Equivalent and Essential exceptions are not implemented and never excuse a target',
  'reflow: the 2-D content exception is not applied; content clipped by overflow: hidden is not reported',
  'axe-core incomplete results count as failures: unknown, not proven wrong',
  'disabled controls are left out of targets and pointer-only; a control disabled until input is never checked',
  'nothing after a click, a form submission, or a timer; no screen reader; no text-only zoom',
]
const ENGINE_FLAGS = ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote', '--remote-debugging-port=0']
const LOCAL_HOSTS = new Set(['127.0.0.1', 'localhost'])

class Refused extends Error {}
class Missing extends Error {}

// ---------------------------------------------------------------- the things this run started, ended on any exit

const live = { child: null, profile: null, server: null }

async function endAll() {
  const { child, profile, server } = live
  live.child = live.profile = live.server = null
  if (server) { server.closeAllConnections?.(); await new Promise(r => server.close(r)) }
  if (child && child.exitCode === null && child.signalCode === null) {
    const exited = new Promise(r => child.once('exit', r))
    child.kill('SIGTERM')
    if (await Promise.race([exited.then(() => true), sleep(3000).then(() => false)]) === false) {
      child.kill('SIGKILL')
      await Promise.race([exited, sleep(2000)])
    }
  }
  if (profile) rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 100 })
}

function endAllNow() { // the last resort, on process exit: synchronous
  if (live.child && live.child.exitCode === null) { try { live.child.kill('SIGKILL') } catch { /* already gone */ } }
  if (live.profile) { try { rmSync(live.profile, { recursive: true, force: true, maxRetries: 5 }) } catch { /* best effort */ } }
}

process.on('exit', endAllNow)
for (const signal of ['SIGINT', 'SIGTERM', 'SIGHUP']) {
  process.on(signal, () => {
    process.stderr.write(`\ninterrupted (${signal}): ending the engine and removing its profile\n`)
    endAll().finally(() => process.exit(130))
  })
}

// ---------------------------------------------------------------- finding the engine and the axe source

function isExecutableFile(path) {
  try { return statSync(path).isFile() && (accessSync(path, constants.X_OK), true) } catch { return false }
}

function defaultPlaywrightCache() {
  if (process.platform === 'darwin') return join(homedir(), 'Library', 'Caches', 'ms-playwright')
  if (process.platform === 'win32') return join(process.env.LOCALAPPDATA || join(homedir(), 'AppData', 'Local'), 'ms-playwright')
  return join(process.env.XDG_CACHE_HOME || join(homedir(), '.cache'), 'ms-playwright')
}

function findShellUnder(dir, depth = 0) {
  let entries
  try { entries = readdirSync(dir, { withFileTypes: true }) } catch { return null }
  for (const e of entries) {
    const p = join(dir, e.name)
    if (!e.isDirectory() && /^chrome-headless-shell(\.exe)?$/.test(e.name) && isExecutableFile(p)) return p
  }
  if (depth >= 4) return null
  for (const e of entries) if (e.isDirectory()) { const found = findShellUnder(join(dir, e.name), depth + 1); if (found) return found }
  return null
}

function findEngine(env = process.env) {
  if (env.LIBRATION_BROWSER_SHELL) {
    if (isExecutableFile(env.LIBRATION_BROWSER_SHELL)) return env.LIBRATION_BROWSER_SHELL
    throw new Missing(`No browser engine: LIBRATION_BROWSER_SHELL names ${env.LIBRATION_BROWSER_SHELL}, which is not an executable file.`)
  }
  const cache = env.PLAYWRIGHT_BROWSERS_PATH || defaultPlaywrightCache()
  let dirs = []
  try { dirs = readdirSync(cache).filter(n => /^chromium_headless_shell-\d+$/.test(n)) } catch { /* no cache */ }
  dirs.sort((a, b) => Number(b.split('-')[1]) - Number(a.split('-')[1]))
  for (const d of dirs) { const found = findShellUnder(join(cache, d)); if (found) return found }
  throw new Missing(`No browser engine: LIBRATION_BROWSER_SHELL is not set and no chromium_headless_shell-*/**/chrome-headless-shell is under ${cache}${env.PLAYWRIGHT_BROWSERS_PATH ? ' (PLAYWRIGHT_BROWSERS_PATH)' : ''}.`)
}

function readAxe() {
  if (!existsSync(AXE_PATH)) throw new Missing(`No axe-core: ${AXE_PATH} is missing (run npm ci in web/).`)
  return readFileSync(AXE_PATH, 'utf8')
}

// ---------------------------------------------------------------- what may be opened

function realRoots(roots) {
  return roots.map(r => { try { return realpathSync(resolve(r)) } catch { throw new Refused(`--root ${r} does not exist`) } })
}

function underRoots(path, roots) {
  let real
  try { real = realpathSync(path) } catch { real = resolve(path) }
  return roots.some(r => real === r || real.startsWith(r.endsWith(sep) ? r : r + sep))
}

/** -> the URL to open, or throws Refused with the reason. Nothing here touches the network. */
function allowedTarget(raw, roots) {
  let u
  if (/^[a-z][a-z0-9+.-]*:/i.test(raw) && !/^[a-z]:[\\/]/i.test(raw)) {
    try { u = new URL(raw) } catch { throw new Refused(`refused ${raw}: not a URL`) }
  } else {
    u = pathToFileURL(resolve(raw))
  }
  if (u.protocol === 'http:') {
    if (!LOCAL_HOSTS.has(u.hostname)) throw new Refused(`refused ${raw}: only 127.0.0.1 and localhost are opened`)
    if (!u.port) throw new Refused(`refused ${raw}: name the port (http://127.0.0.1:<port>/)`)
    if (u.username || u.password) throw new Refused(`refused ${raw}: no credentials in a target`)
    return u.href
  }
  if (u.protocol === 'file:') {
    if (u.host && u.host !== 'localhost') throw new Refused(`refused ${raw}: a file URL names no host`)
    const path = fileURLToPath(u)
    if (!existsSync(path)) throw new Refused(`refused ${raw}: no such file`)
    if (!underRoots(path, roots)) throw new Refused(`refused ${raw}: not under a root (${roots.join(', ')})`)
    return pathToFileURL(realpathSync(path)).href + u.search + u.hash
  }
  throw new Refused(`refused ${raw}: only http://127.0.0.1:<port>/, http://localhost:<port>/ and files under the roots are opened`)
}

/** A request the page makes while it loads: local or failed. */
function requestAllowed(url, roots) {
  let u
  try { u = new URL(url) } catch { return false }
  if (['data:', 'blob:', 'about:'].includes(u.protocol)) return true
  if (['http:', 'https:', 'ws:', 'wss:'].includes(u.protocol)) return LOCAL_HOSTS.has(u.hostname)
  if (u.protocol === 'file:') { try { return underRoots(fileURLToPath(u), roots) } catch { return false } }
  return false
}

// ---------------------------------------------------------------- starting the engine and talking to it

async function startEngine(shell) {
  const profile = mkdtempSync(join(tmpdir(), 'libration-browser-check-'))
  live.profile = profile
  const child = spawn(shell, [...ENGINE_FLAGS, `--user-data-dir=${profile}`, 'about:blank'],
    { env: { ...process.env, MAC_CHROMIUM_TMPDIR: tmpdir() }, stdio: ['ignore', 'ignore', 'pipe'] })
  live.child = child
  let stderr = ''
  let spawnError = null
  child.stderr.on('data', d => { stderr = (stderr + d).slice(-2000) })
  child.on('error', e => { spawnError = e })
  const portFile = join(profile, 'DevToolsActivePort')
  for (let i = 0; i < 150; i++) {
    if (spawnError || child.exitCode !== null) break
    if (existsSync(portFile)) {
      const port = readFileSync(portFile, 'utf8').split('\n')[0].trim()
      if (/^[1-9]\d*$/.test(port)) {
        const version = await (await fetch(`http://127.0.0.1:${port}/json/version`)).json()
        return { port, version: version.Browser, userAgent: version['User-Agent'] }
      }
    }
    await sleep(100)
  }
  throw new Missing(`The engine at ${shell} did not open its DevTools port in 15 s${spawnError ? ` (${spawnError.message})` : ''}: ${stderr.trim().split('\n').slice(-3).join(' | ')}`)
}

async function connect(port) {
  const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
  const page = list.find(t => t.type === 'page')
  if (!page) throw new Error('the engine has no page to drive')
  const ws = new WebSocket(page.webSocketDebuggerUrl)
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = () => rej(new Error('could not open the DevTools socket')) })
  let next = 0
  const pending = new Map()
  const listeners = new Map()
  ws.onmessage = m => {
    const d = JSON.parse(m.data)
    if (d.id) {
      const p = pending.get(d.id)
      if (!p) return
      pending.delete(d.id); clearTimeout(p.timer)
      if (d.error) p.reject(new Error(`${p.method}: ${d.error.message}`)); else p.resolve(d.result)
    } else {
      for (const fn of listeners.get(d.method) || []) fn(d.params)
    }
  }
  ws.onclose = () => { for (const p of pending.values()) { clearTimeout(p.timer); p.reject(new Error('the engine closed its DevTools socket')) } pending.clear() }
  const send = (method, params = {}, ms = 30000) => new Promise((resolve, reject) => {
    const id = ++next
    const timer = setTimeout(() => { pending.delete(id); reject(new Error(`${method}: no answer in ${ms} ms`)) }, ms)
    pending.set(id, { resolve, reject, method, timer })
    ws.send(JSON.stringify({ id, method, params }))
  })
  const on = (method, fn) => {
    if (!listeners.has(method)) listeners.set(method, new Set())
    listeners.get(method).add(fn)
    return () => listeners.get(method).delete(fn)
  }
  const once = (method, ms) => new Promise((resolve, reject) => {
    const timer = setTimeout(() => { off(); reject(new Error(`${method} did not come in ${ms} ms`)) }, ms)
    const off = on(method, p => { clearTimeout(timer); off(); resolve(p) })
  })
  return { send, on, once, close: () => ws.close() }
}

/** Runs before any of the page's own scripts: records elements that get a click-like listener. */
const RECORD_LISTENERS = `(() => {
  const seen = new WeakSet(), kinds = new Set(['click', 'mousedown', 'mouseup', 'pointerdown', 'pointerup', 'touchstart', 'touchend'])
  const add = EventTarget.prototype.addEventListener
  Object.defineProperty(window, '__lbcClickables', { value: seen })
  EventTarget.prototype.addEventListener = function (type, ...rest) {
    if (kinds.has(type) && this instanceof Element) seen.add(this)
    return add.call(this, type, ...rest)
  }
})()`

async function openSession(engine, roots) {
  const cdp = await connect(engine.port)
  const blocked = []
  cdp.on('Fetch.requestPaused', p => {
    if (requestAllowed(p.request.url, roots)) cdp.send('Fetch.continueRequest', { requestId: p.requestId }).catch(() => {})
    else { blocked.push(p.request.url); cdp.send('Fetch.failRequest', { requestId: p.requestId, errorReason: 'BlockedByClient' }).catch(() => {}) }
  })
  cdp.on('Page.javascriptDialogOpening', () => { cdp.send('Page.handleJavaScriptDialog', { accept: false }).catch(() => {}) })
  await cdp.send('Page.enable')
  await cdp.send('Fetch.enable', { patterns: [{ urlPattern: '*' }] })
  await cdp.send('Emulation.setFocusEmulationEnabled', { enabled: true })
  await cdp.send('Page.addScriptToEvaluateOnNewDocument', { source: RECORD_LISTENERS })
  return { cdp, blocked, engine, roots }
}

async function evaluate(cdp, expression, ms = 30000) {
  const r = await cdp.send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true }, ms)
  if (r.exceptionDetails) throw new Error(`in the page: ${r.exceptionDetails.exception?.description || r.exceptionDetails.text}`.slice(0, 400))
  return r.result.value
}

/** Calls inPage(task, arg) inside the page: the in-page half of this tool. */
const page = (cdp, task, arg = null) => evaluate(cdp, `(${inPage})(${JSON.stringify(task)}, ${JSON.stringify(arg)})`)

function emulation(width, mode) {
  const phone = mode === 'phone'
  return { width, height: phone ? 640 : 800, deviceScaleFactor: 1, mobile: phone }
}

/** Opens url at width in a fresh document and waits until it is quiet. -> notes (blocked requests). */
async function load(session, url, width, mode) {
  const { cdp } = session
  await cdp.send('Emulation.setDeviceMetricsOverride', emulation(width, mode))
  await cdp.send('Emulation.setTouchEmulationEnabled', { enabled: mode === 'phone', maxTouchPoints: mode === 'phone' ? 5 : 1 })
  let loaded = cdp.once('Page.loadEventFired', 10000)
  await cdp.send('Page.navigate', { url: 'about:blank' })
  await loaded
  session.blocked.length = 0
  loaded = cdp.once('Page.loadEventFired', 20000)
  const nav = await cdp.send('Page.navigate', { url })
  if (nav.errorText) { loaded.catch(() => {}); throw new Error(`could not load ${url}: ${nav.errorText}`) }
  await loaded
  const status = await page(cdp, 'settle')
  if (url.startsWith('http') && status >= 400) throw new Error(`could not load ${url}: HTTP ${status}`)
  return session.blocked.length ? { blocked: [...new Set(session.blocked)] } : {}
}

// ---------------------------------------------------------------- the in-page half (serialized into the page)

function inPage(task, arg) {
  const NATIVE = 'a[href],area[href],button,input:not([type=hidden]),select,textarea,summary,audio[controls],video[controls]'
  const ROLES = new Set(['button', 'link', 'checkbox', 'radio', 'switch', 'tab', 'menuitem', 'menuitemcheckbox', 'menuitemradio', 'option', 'combobox', 'slider', 'spinbutton', 'treeitem', 'gridcell'])
  const COMPOSITE = '[role=tablist],[role=menu],[role=menubar],[role=listbox],[role=radiogroup],[role=grid],[role=tree],[role=treegrid],[role=toolbar]'
  if (!window.__lbcState) Object.defineProperty(window, '__lbcState', { value: { stops: new Map(), order: [] } })
  const state = window.__lbcState

  const frames = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(r, 30))))
  const animationsDone = () => Promise.race([
    Promise.all(document.getAnimations().map(a => a.finished.catch(() => null))),
    new Promise(r => setTimeout(r, 1000)),
  ])
  function cssPath(el) {
    const parts = []
    while (el && el.nodeType === 1 && parts.length < 6) {
      if (el.id && el.ownerDocument.querySelectorAll('#' + CSS.escape(el.id)).length === 1) { parts.unshift('#' + CSS.escape(el.id)); break }
      let part = el.localName
      const parent = el.parentElement
      if (parent) {
        const same = [...parent.children].filter(c => c.localName === el.localName)
        if (same.length > 1) part += `:nth-of-type(${same.indexOf(el) + 1})`
      }
      parts.unshift(part)
      el = parent
    }
    return parts.join(' > ')
  }
  function snippet(el) { const h = el.outerHTML || ''; return h.length > 240 ? h.slice(0, 237) + '...' : h }
  function box(r) { return { x: Math.round(r.left * 10) / 10, y: Math.round(r.top * 10) / 10, width: Math.round(r.width * 10) / 10, height: Math.round(r.height * 10) / 10 } }
  function deepActive() {
    let a = document.activeElement
    while (a && a.shadowRoot && a.shadowRoot.activeElement) a = a.shadowRoot.activeElement
    return a
  }
  function visible(el) {
    const r = el.getBoundingClientRect()
    if (r.width <= 1 || r.height <= 1) return false
    return el.checkVisibility({ visibilityProperty: true, opacityProperty: true })
  }
  /** Elements a pointer can click, outermost of each control: [{ el, why }]. */
  function clickables() {
    const out = []
    const rec = window.__lbcClickables
    for (const el of document.body ? document.body.querySelectorAll('*') : []) {
      if (out.length >= 5000) break
      if (el.closest('[inert]') || el.matches(':disabled') || !visible(el)) continue
      let why = null
      if (el.matches(NATIVE)) why = 'native control'
      else if (el.closest(NATIVE)) continue // part of a native control
      else if (el.hasAttribute('onclick') || typeof el.onclick === 'function') why = 'onclick'
      else if (ROLES.has(el.getAttribute('role'))) why = `role=${el.getAttribute('role')}`
      else if (rec && rec.has(el)) why = 'click listener'
      else if (getComputedStyle(el).cursor === 'pointer' && !(el.parentElement && getComputedStyle(el.parentElement).cursor === 'pointer')) why = 'cursor: pointer'
      if (why) out.push({ el, why })
    }
    return out.filter(({ el }) => !out.some(o => o.el !== el && o.el.contains(el) && o.why === 'native control'))
  }

  const tasks = {
    async settle() {
      await new Promise(resolve => {
        let quiet
        const done = () => { mo.disconnect(); clearTimeout(quiet); clearTimeout(cap); resolve() }
        const mo = new MutationObserver(() => { clearTimeout(quiet); quiet = setTimeout(done, 200) })
        mo.observe(document, { subtree: true, childList: true, attributes: true, characterData: true })
        quiet = setTimeout(done, 200)
        const cap = setTimeout(done, 4000)
      })
      await document.fonts.ready
      await frames()
      const nav = performance.getEntriesByType('navigation')[0]
      return nav ? nav.responseStatus : 0
    },
    startWalk() {
      const s = document.createElement('style')
      s.textContent = '*{caret-color:transparent !important}'
      document.head.append(s)
      if (deepActive() && deepActive() !== document.body) deepActive().blur()
      window.scrollTo(0, 0)
      state.stops.clear(); state.order.length = 0
      return frames()
    },
    async quiet() { await frames(); await animationsDone(); await frames() },
    stop() {
      const el = deepActive()
      if (!el || el === document.body || el === document.documentElement) return { atStart: true }
      let index = state.stops.get(el)
      const seenBefore = index !== undefined
      if (!seenBefore) { index = state.order.length; state.stops.set(el, index); state.order.push(el) }
      const r = el.getBoundingClientRect()
      const vw = document.documentElement.clientWidth, vh = document.documentElement.clientHeight
      const outside = r.right <= 0 || r.bottom <= 0 || r.left >= vw || r.top >= vh
      let obscuredBy = null, clip = null
      if (!outside) {
        // One point per box the element draws (an inline element wrapped over two lines draws two; the centre of
        // their joint bounding box can lie on text that is not the element): the centre of the box's visible part.
        // Obscured when every such point hits something that is not the element, its content, or its label.
        const root = el.getRootNode()
        const hitAt = (x, y) => (root.elementFromPoint ? root : document).elementFromPoint(x, y)
        const own = hit => hit && (hit === el || el.contains(hit) || (el.labels && [...el.labels].includes(hit)))
        const boxes = [...el.getClientRects()].filter(b => b.width > 0 && b.height > 0 && b.right > 0 && b.bottom > 0 && b.left < vw && b.top < vh)
        const hits = (boxes.length ? boxes : [r]).map(b => {
          const l = Math.max(b.left, 0), t = Math.max(b.top, 0), rr = Math.min(b.right, vw), bb = Math.min(b.bottom, vh)
          return hitAt((l + rr) / 2, (t + bb) / 2)
        })
        if (!hits.some(own)) obscuredBy = hits[0] ? `${cssPath(hits[0])}  ${snippet(hits[0]).slice(0, 120)}` : 'nothing is hit at its centre'
        const x0 = Math.max(0, r.left - 8), y0 = Math.max(0, r.top - 8)
        const x1 = Math.min(vw, r.right + 8), y1 = Math.min(vh, r.bottom + 8)
        if (x1 - x0 >= 1 && y1 - y0 >= 1) clip = { x: x0 + scrollX, y: y0 + scrollY, width: x1 - x0, height: y1 - y0, scale: 1 }
      }
      const cs = getComputedStyle(el)
      return {
        index, seenBefore, isFrame: el.localName === 'iframe' || el.localName === 'frame',
        tag: el.localName, selector: cssPath(el), html: snippet(el), box: box(r), scroll: { x: scrollX, y: scrollY },
        outsideViewport: outside, obscuredBy, clip,
        outline: `${cs.outlineStyle} ${cs.outlineWidth} ${cs.outlineColor}`, boxShadow: cs.boxShadow,
      }
    },
    async unfocus(i) { const el = state.order[i]; el.blur(); await frames(); await animationsDone(); await frames(); return deepActive() !== el },
    async refocus(i) { const el = state.order[i]; el.focus({ preventScroll: true }); await frames(); return deepActive() === el },
    unreached() {
      const reached = state.order
      const isReached = el => reached.some(s => s === el || el.contains(s) || s.contains(el))
        || (el.localName === 'input' && el.type === 'radio' && el.name && reached.some(s => s.localName === 'input' && s.type === 'radio' && s.name === el.name && s.form === el.form))
        || (el.closest(COMPOSITE) && reached.some(s => el.closest(COMPOSITE).contains(s)))
        || (el.localName === 'label' && el.control && reached.includes(el.control))
      return clickables().filter(({ el }) => !isReached(el)).map(({ el, why }) => ({ selector: cssPath(el), html: snippet(el), why, box: box(el.getBoundingClientRect()) }))
    },
    targets() {
      const all = clickables().map(c => ({ ...c, r: c.el.getBoundingClientRect() }))
      const small = t => t.r.width < 24 - 1e-3 || t.r.height < 24 - 1e-3
      const centre = t => ({ x: t.r.left + t.r.width / 2, y: t.r.top + t.r.height / 2 })
      const distToRect = (p, r) => Math.hypot(Math.max(r.left - p.x, 0, p.x - r.right), Math.max(r.top - p.y, 0, p.y - r.bottom))
      function uaDefault(el) {
        if (el.localName !== 'input') return null
        const host = document.createElement('div')
        host.style.cssText = 'all: initial; position: absolute; left: 0; top: 0; visibility: hidden'
        const probe = document.createElement('input')
        probe.type = el.type
        host.attachShadow({ mode: 'open' }).append(probe)
        document.documentElement.append(host)
        const r = probe.getBoundingClientRect()
        host.remove()
        return { width: r.width, height: r.height }
      }
      function inlineInText(el) {
        if (getComputedStyle(el).display !== 'inline') return false
        let block = el.parentElement
        while (block && getComputedStyle(block).display.startsWith('inline')) block = block.parentElement
        if (!block) return false
        const walker = document.createTreeWalker(block, NodeFilter.SHOW_TEXT)
        for (let n = walker.nextNode(); n; n = walker.nextNode()) {
          if (!n.data.trim()) continue
          const owner = n.parentElement
          if (all.some(t => t.el.contains(owner))) continue
          return true
        }
        return false
      }
      const failures = []
      for (const t of all.filter(small)) {
        if (inlineInText(t.el)) continue
        const ua = uaDefault(t.el)
        if (ua && Math.abs(ua.width - t.r.width) < 0.5 && Math.abs(ua.height - t.r.height) < 0.5) continue
        const c = centre(t)
        const near = all.filter(o => o !== t && !o.el.contains(t.el) && !t.el.contains(o.el))
          .filter(o => distToRect(c, o.r) < 12 || (small(o) && Math.hypot(centre(o).x - c.x, centre(o).y - c.y) < 24))
        if (!near.length) continue
        failures.push({
          selector: cssPath(t.el), html: snippet(t.el), why: t.why, box: box(t.r),
          detail: `${Math.round(t.r.width * 10) / 10} x ${Math.round(t.r.height * 10) / 10} CSS px; its 24 px circle meets ${near.slice(0, 3).map(o => cssPath(o.el)).join(', ')}`,
        })
      }
      return { targets: all.length, failures }
    },
    reflow() {
      const doc = document.documentElement
      const vw = doc.clientWidth
      const scrollWidth = Math.max(doc.scrollWidth, document.body ? document.body.scrollWidth : 0)
      if (scrollWidth <= vw) return { viewport: vw, scrollWidth, culprits: [] }
      const clipped = el => { for (let a = el.parentElement; a && a !== doc && a !== document.body; a = a.parentElement) { if (getComputedStyle(a).overflowX !== 'visible') return true } return false }
      // An element whose box sticks out while its parent's does not; or one whose own box fits while its content
      // sticks out. Of nested candidates the deepest is kept: an ancestor only overflows through it.
      let culprits = []
      for (const el of document.body.querySelectorAll('*')) {
        const cs = getComputedStyle(el)
        if (cs.position === 'fixed' || clipped(el)) continue
        const r = el.getBoundingClientRect()
        const parentRight = el.parentElement ? el.parentElement.getBoundingClientRect().right : 0
        const boxOver = r.right > vw + 0.5 && (el.parentElement === document.body || parentRight <= vw + 0.5)
        const contentOver = r.right <= vw + 0.5 && cs.overflowX === 'visible' && el.scrollWidth > el.clientWidth + 1 && r.left + el.scrollWidth > vw + 0.5
        if (boxOver || contentOver) culprits.push(el)
      }
      culprits = culprits.filter(c => !culprits.some(d => d !== c && c.contains(d)))
      return {
        viewport: vw, scrollWidth,
        culprits: culprits.slice(0, 20).map(el => ({ selector: cssPath(el), html: snippet(el), box: box(el.getBoundingClientRect()), reaches: Math.round(Math.max(el.getBoundingClientRect().right, el.getBoundingClientRect().left + el.scrollWidth)) })),
      }
    },
  }
  return tasks[task](arg)
}

// ---------------------------------------------------------------- pixels: a small PNG reader, for the focus test

function decodePng(buf) {
  let pos = 8, width = 0, height = 0, depth = 0, colour = 0, interlace = 0
  const idat = []
  while (pos < buf.length) {
    const len = buf.readUInt32BE(pos), type = buf.toString('latin1', pos + 4, pos + 8), data = buf.subarray(pos + 8, pos + 8 + len)
    if (type === 'IHDR') { width = data.readUInt32BE(0); height = data.readUInt32BE(4); depth = data[8]; colour = data[9]; interlace = data[12] }
    else if (type === 'IDAT') idat.push(data)
    else if (type === 'IEND') break
    pos += 12 + len
  }
  if (depth !== 8 || ![2, 6].includes(colour) || interlace) throw new Error(`a PNG this reader does not handle (depth ${depth}, colour ${colour})`)
  const bpp = colour === 6 ? 4 : 3, stride = width * bpp
  const raw = inflateSync(Buffer.concat(idat)), out = Buffer.alloc(height * stride)
  for (let y = 0; y < height; y++) {
    const filter = raw[y * (stride + 1)], line = y * (stride + 1) + 1
    for (let x = 0; x < stride; x++) {
      const a = x >= bpp ? out[y * stride + x - bpp] : 0, b = y ? out[(y - 1) * stride + x] : 0, c = x >= bpp && y ? out[(y - 1) * stride + x - bpp] : 0
      let v = raw[line + x]
      if (filter === 1) v += a
      else if (filter === 2) v += b
      else if (filter === 3) v += (a + b) >> 1
      else if (filter === 4) { const p = a + b - c, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c); v += pa <= pb && pa <= pc ? a : pb <= pc ? b : c }
      out[y * stride + x] = v & 255
    }
  }
  return { width, height, bpp, data: out }
}

function changedPixels(pngA, pngB) {
  const a = decodePng(pngA), b = decodePng(pngB)
  if (a.width !== b.width || a.height !== b.height) return a.width * a.height
  let n = 0
  for (let i = 0, j = 0; i < a.data.length; i += a.bpp, j += b.bpp) {
    if (Math.max(Math.abs(a.data[i] - b.data[j]), Math.abs(a.data[i + 1] - b.data[j + 1]), Math.abs(a.data[i + 2] - b.data[j + 2])) >= PIXEL_DELTA) n++
  }
  return n
}

// ---------------------------------------------------------------- the commands, each on one loaded page

async function shots(session, target, width, mode, out, index) {
  const { cdp } = session
  const m = await cdp.send('Page.getLayoutMetrics')
  const w = Math.ceil(Math.max(m.cssContentSize.width, width)), h = Math.min(Math.ceil(m.cssContentSize.height), 20000)
  const shot = await cdp.send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true, clip: { x: 0, y: 0, width: w, height: h, scale: 1 } }, 60000)
  const slug = target.replace(/^[a-z]+:\/+/i, '').replace(/[^A-Za-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(-60) || 'page'
  const file = join(out, `${String(index + 1).padStart(2, '0')}-${slug}-${width}${mode === 'phone' ? '-phone' : ''}.png`)
  const bytes = Buffer.from(shot.data, 'base64')
  writeFileSync(file, bytes)
  return { failures: [], data: { file, bytes: bytes.length, size: `${w} x ${h}` } }
}

async function axe(session, axeSource) {
  const { cdp } = session
  await evaluate(cdp, `${axeSource}\n;0`)
  const options = { runOnly: { type: 'tag', values: AXE_TAGS }, rules: { 'target-size': { enabled: false } }, resultTypes: ['violations', 'incomplete'] }
  const r = await evaluate(cdp, `axe.run(document, ${JSON.stringify(options)}).then(r => ({
    engine: r.testEngine.name + ' ' + r.testEngine.version,
    violations: r.violations, incomplete: r.incomplete,
  }))`, 120000)
  const failures = []
  for (const [kind, list] of [['violation', r.violations], ['incomplete', r.incomplete]]) {
    for (const rule of list) {
      for (const node of rule.nodes) {
        const why = [...(node.any || []), ...(node.all || []), ...(node.none || [])].map(c => c.message).filter(Boolean)[0] || ''
        failures.push({ rule: rule.id, kind, impact: node.impact || rule.impact, help: rule.help, selector: node.target.flat(Infinity).join(' '), html: node.html, detail: why.slice(0, 300) })
      }
    }
  }
  return { failures, data: { engine: r.engine, tags: AXE_TAGS, off: ['target-size (the targets command owns 2.5.8)'] } }
}

async function targets(session) {
  const r = await page(session.cdp, 'targets')
  return { failures: r.failures.map(f => ({ rule: 'target-size', ...f })), data: { targets: r.targets } }
}

async function reflow(session) {
  const r = await page(session.cdp, 'reflow')
  const failures = r.scrollWidth > r.viewport
    ? (r.culprits.length ? r.culprits : [{ selector: '(not found)', html: '', detail: 'the document overflows and no single element was found as its cause' }])
      .map(c => ({ rule: 'horizontal-overflow', ...c, detail: c.detail || `reaches ${c.reaches} px in a ${r.viewport} px viewport` }))
    : []
  return { failures, data: { viewport: r.viewport, scrollWidth: r.scrollWidth } }
}

async function axName(cdp, index) {
  const ref = await cdp.send('Runtime.evaluate', { expression: `window.__lbcState.order[${index}]`, objectGroup: 'lbc' })
  try {
    const ax = await cdp.send('Accessibility.getPartialAXTree', { objectId: ref.result.objectId, fetchRelatives: false })
    const node = ax.nodes.find(n => !n.ignored) || ax.nodes[0]
    return { role: node?.role?.value ?? null, name: node?.name?.value ?? '', ignored: !!node?.ignored }
  } catch (e) {
    return { role: null, name: null, error: e.message }
  }
}

async function keys(session) {
  const { cdp } = session
  await page(cdp, 'startWalk')
  const stops = [], failures = []
  let leftPage = 0, previous = -1, ended = null
  const shoot = async clip => Buffer.from((await cdp.send('Page.captureScreenshot', { format: 'png', clip })).data, 'base64')
  for (let press = 0; !ended; press++) {
    if (stops.length >= MAX_STOPS || press > MAX_STOPS + 5) { ended = 'limit'; break }
    await cdp.send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 })
    await cdp.send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 })
    await page(cdp, 'quiet')
    const s = await page(cdp, 'stop')
    if (s.atStart) { leftPage++; previous = -1; if (leftPage >= 2) ended = 'left the page twice'; continue }
    if (s.seenBefore) {
      if (s.isFrame && s.index === previous) continue // Tab moving inside a frame: the frame stays the active element
      const stuck = s.index === previous
      if (s.index === 0 && !stuck) { ended = 'back at the first stop'; break }
      const cycle = stuck ? 'focus did not move on' : `focus came back to stop ${s.index + 1} without reaching the first stop`
      failures.push({ rule: 'keyboard-trap', selector: s.selector, html: s.html, detail: `${cycle} (after ${stops.length} stops)` })
      ended = 'trap'
      break
    }
    const stop = { stop: s.index + 1, selector: s.selector, html: s.html, ...(await axName(cdp, s.index)), box: s.box, scroll: s.scroll, outsideViewport: s.outsideViewport, obscuredBy: s.obscuredBy, outline: s.outline }
    if (s.clip) {
      const focused = await shoot(s.clip)
      const left = await page(cdp, 'unfocus', s.index)
      const unfocused = await shoot(s.clip)
      await page(cdp, 'refocus', s.index)
      if (!left) stop.indicator = { visible: null, method: 'blur() did not take focus away: not measured' }
      else { const n = changedPixels(focused, unfocused); stop.indicator = { visible: n >= MIN_CHANGED, changedPixels: n, method: `pixel difference, focused vs blurred, box + ${RING_MARGIN} px` } }
    } else {
      stop.indicator = { visible: null, method: 'not measured: outside the viewport' }
    }
    const f = (rule, detail) => failures.push({ rule, selector: s.selector, html: s.html, detail: `stop ${s.index + 1}${stop.name ? ` "${stop.name}"` : ''}: ${detail}` })
    if (s.outsideViewport) f('focus-offscreen', `box ${JSON.stringify(s.box)} is outside the viewport after the engine scrolled to it`)
    else if (stop.indicator.visible === null) f('focus-indicator-unmeasured', stop.indicator.method)
    else if (!stop.indicator.visible) f('focus-not-visible', `${stop.indicator.changedPixels} pixels change on focus (outline: ${s.outline})`)
    if (s.obscuredBy) f('focus-obscured', `at the centre of every box it draws the engine hits something else, first ${s.obscuredBy}`)
    stops.push(stop)
    previous = s.index
  }
  await cdp.send('Runtime.releaseObjectGroup', { objectGroup: 'lbc' })
  if (ended === 'limit') failures.push({ rule: 'tab-limit', selector: '', html: '', detail: `${MAX_STOPS} stops without coming back to the first: a trap or a page too long for this check` })
  const complete = ended !== 'trap' && ended !== 'limit'
  if (complete) {
    for (const u of await page(cdp, 'unreached')) failures.push({ rule: 'pointer-only', selector: u.selector, html: u.html, detail: `clickable (${u.why}) and never reached by Tab` })
  }
  return { failures, data: { ended, stops, pointerOnlyChecked: complete ? true : 'no: the walk did not finish' } }
}

// ---------------------------------------------------------------- running a command over targets and widths

async function runOne(session, command, target, url, width, ctx, index) {
  const mode = command === 'reflow' ? 'desktop' : width < PHONE_BELOW ? 'phone' : 'desktop'
  const result = { target, command, width, mode, ran: false, failures: [] }
  try {
    const notes = await load(session, url, width, mode)
    Object.assign(result, notes)
    let r
    if (command === 'shots') r = await shots(session, target, width, mode, ctx.out, index)
    else if (command === 'axe') r = await axe(session, ctx.axeSource)
    else if (command === 'targets') r = await targets(session)
    else if (command === 'keys') r = await keys(session)
    else if (command === 'reflow') r = await reflow(session)
    result.ran = true
    result.failures = r.failures
    result.data = r.data
  } catch (e) {
    result.error = e.message
    result.failures = [{ rule: 'did-not-run', selector: '', html: '', detail: e.message }]
  }
  return result
}

async function runAll(session, command, targetList, widths, ctx) {
  const commands = command === 'check' ? [...PER_WIDTH, 'reflow'] : [command]
  const results = []
  for (const [i, t] of targetList.entries()) {
    for (const c of commands) {
      for (const w of c === 'reflow' ? [REFLOW_WIDTH] : widths) {
        const r = await runOne(session, c, t.raw, t.url, w, ctx, i)
        results.push(r)
        ctx.progress?.(r)
      }
    }
  }
  return results
}

function header(command, engine, widths, targetList) {
  return {
    report: `tools/browser_check.mjs ${command}`,
    engine: engine.version,
    is_not: IS_NOT,
    widths,
    targets: targetList.map(t => t.raw),
    phone_below: PHONE_BELOW,
    reflow_width: REFLOW_WIDTH,
    cannot_tell: CANNOT_TELL,
  }
}

function summarise(results) {
  const failed = results.filter(r => r.failures.length)
  const byRule = {}
  for (const r of results) for (const f of r.failures) byRule[`${r.command}:${f.rule}`] = (byRule[`${r.command}:${f.rule}`] || 0) + 1
  return { runs: results.length, ran: results.filter(r => r.ran).length, runs_failed: failed.length, failures: byRule, ok: failed.length === 0 && results.every(r => r.ran) }
}

function humanText(report) {
  const h = report
  const lines = [
    `browser_check ${h.report.split(' ').pop()}: ${h.engine}`,
    ...h.is_not.map(s => `  ${s}`),
    `  widths: ${h.widths.join(', ')} (under ${h.phone_below}: a phone; reflow at ${h.reflow_width} as a desktop window)`,
    `  targets: ${h.targets.join(', ')}`,
  ]
  for (const r of h.results) {
    const where = `${r.command} ${r.width}${r.mode === 'phone' ? ' phone' : ''} ${r.target}`
    const extra = r.command === 'shots' && r.data ? `  ${r.data.file}` : r.command === 'keys' && r.data ? `  (${r.data.stops.length} stops; ${r.data.ended})` : ''
    lines.push(`${r.failures.length ? 'FAIL' : 'pass'} ${where}${extra}`)
    for (const f of r.failures.slice(0, 25)) lines.push(`     ${f.rule}${f.kind === 'incomplete' ? ' (incomplete)' : ''}  ${f.selector}  ${f.detail || ''}\n       ${(f.html || '').replace(/\s+/g, ' ').slice(0, 160)}`)
    if (r.failures.length > 25) lines.push(`     ... ${r.failures.length - 25} more in the report`)
    if (r.blocked) lines.push(`     note: ${r.blocked.length} non-local request(s) were failed while it loaded: ${r.blocked.slice(0, 3).join(', ')}`)
  }
  const s = h.summary
  lines.push(`${s.ok ? 'PASS' : 'FAIL'}: ${s.ran} of ${s.runs} runs ran; ${s.runs_failed} failed${Object.keys(s.failures).length ? ': ' + Object.entries(s.failures).map(([k, v]) => `${k} x${v}`).join(', ') : ''}`)
  return lines.join('\n')
}

// ---------------------------------------------------------------- the self-test: fixtures each seeded with one fault

const SQUARE = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='40' height='40'%3E%3Crect width='40' height='40' fill='%23777'/%3E%3C/svg%3E"
const fixture = (title, body, style = '') => `<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>${title}</title>
<style>body{font:16px/1.5 sans-serif;margin:0;padding:16px;color:#1a1a1a;background:#fff}a{color:#0645ad}
button,input{font:inherit;padding:8px 12px}.pad{display:inline-block;padding:6px 0}${style}</style></head>
<body><main><h1>${title}</h1>${body}</main></body></html>`
const FILLER = '<p>A paragraph of filler so that the page is long enough to scroll at every width the tool checks.</p>'.repeat(30)

// name: { expect: ['command:rule', ...] (none: passes every command), html, commands (default: all of check), widths,
//         check(runs, env) -> [ok, text] for what the rule names alone do not show }. {{O}} is another host ([::1]).
const FIXTURES = {
  clean: { expect: [], html: fixture('A clean page', `<p>A paragraph that is easy to read.</p><p><a class="pad" href="#more">A link with room</a></p>
    <p><label for="n">Your name</label><br><input id="n" type="text"></p><p><button type="button">Send</button></p>
    <p><img src="${SQUARE}" alt="A grey square" width="40" height="40"></p>
    <p style="max-width:15em">Before you send anything, please read the <a href="#guide">guide to reporting a campus issue</a> and come back.</p>`) },
  contrast: { expect: ['axe:color-contrast'], html: fixture('Faint text', '<p style="color:#aaa">This grey text is too faint to read.</p>') },
  'image-no-name': { expect: ['axe:image-alt'], html: fixture('An image with no name', `<p><img src="${SQUARE}" width="40" height="40"></p>`) },
  'small-target': { expect: ['targets:target-size'], html: fixture('A small target', `<p><button type="button" aria-label="Close"
    style="width:12px;height:12px;padding:0;border:1px solid #333;background:#fff;vertical-align:middle"></button><button type="button">Save</button></p>`) },
  'overflow-320': { expect: ['reflow:horizontal-overflow'], html: fixture('A long line', '<p>Below is a rule drawn 470 pixels wide.</p><hr style="width:470px;margin-left:0">') },
  'focus-obscured': { expect: ['keys:focus-obscured'], html: fixture('Under a bar', `<header style="position:fixed;top:0;left:0;right:0;height:44px;background:#fff;z-index:10;padding:8px 16px">Fixed bar</header>
    <a href="#settings" aria-label="Settings" style="position:absolute;top:16px;left:200px;display:block;padding:8px">
    <svg aria-hidden="true" width="24" height="24"><circle cx="12" cy="12" r="10" fill="#333"/></svg></a>`, 'body{padding-top:60px}') },
  'outline-removed': { expect: ['keys:focus-not-visible'], html: fixture('No focus outline', '<p><a class="pad nofocus" href="#more">Read more</a></p>', '.nofocus:focus{outline:none}') },
  'pointer-only': { expect: ['keys:pointer-only'], html: fixture('A pointer-only control', `<p><a class="pad" href="#top">Back to top</a></p>
    <div onclick="this.textContent='Opened'" style="cursor:pointer;display:inline-block;padding:12px;border:1px solid #333">Open details</div>`) },
  'keyboard-trap': { expect: ['keys:keyboard-trap'], html: fixture('A keyboard trap', `<p><label for="c">Code</label><br><input id="c" type="text"></p>
    <script>document.getElementById('c').addEventListener('keydown', e => { if (e.key === 'Tab') e.preventDefault() })</script>`) },

  // F8 (M1): an incomplete axe result is a failure.
  incomplete: {
    expect: ['axe:color-contrast'], commands: ['axe'], widths: [1280],
    html: fixture('Text over a picture', `<p style="background:#555 url(&quot;${SQUARE}&quot;) repeat;color:#fff;padding:8px">White text over a grey picture.</p>`),
    check: runs => { const f = runs.flatMap(r => r.failures); return [f.length > 0 && f.every(x => x.kind === 'incomplete'), 'incomplete: color-contrast fails as incomplete (unknown is not a pass)'] },
  },
  // F1: a style the page adds on blur is not a focus indicator.
  'blur-style': {
    expect: ['keys:focus-not-visible'], commands: ['keys'],
    html: fixture('Checked on blur', `<p><label for="v">Your name</label><br><input id="v" type="text" onblur="this.classList.add('touched')"></p>`,
      'input{outline:none;border:2px solid #fff;padding:6px}input.touched{border-color:#c00}'),
  },
  // F1: a spinner next to a control is not its focus indicator.
  spinner: {
    expect: ['keys:focus-not-visible'], commands: ['keys'],
    html: fixture('Next to a spinner', `<p><button id="spin" type="button">Loading next to a spinner</button><span class="spinner" aria-hidden="true"></span></p>`,
      '#spin:focus{outline:none}#spin{border:1px solid #333;background:#fff}.spinner{display:inline-block;width:16px;height:16px;border:3px solid #333;border-top-color:transparent;border-radius:50%;animation:s .8s linear infinite;vertical-align:middle;margin-left:4px}@keyframes s{to{transform:rotate(360deg)}}'),
  },
  // F1: something a script keeps changing next to a control cannot be paused: unmeasured, not visible.
  'script-anim': {
    expect: ['keys:focus-indicator-unmeasured'], commands: ['keys'],
    html: fixture('Next to a blinking box', `<p><button id="b" type="button">Next to a blinking box</button><span id="blink" aria-hidden="true"></span></p>
      <script>let on = false; setInterval(() => { on = !on; document.getElementById('blink').style.background = on ? '#c00' : '#036' }, 40)</script>`,
      '#b:focus{outline:none}#b{border:1px solid #333;background:#fff}#blink{display:inline-block;width:16px;height:16px;margin-left:4px;vertical-align:middle;background:#036}'),
  },
  // F2: clickable divs inside a keyboard-focusable scroller are not reached by focusing the scroller.
  'chips-scroller': {
    expect: ['keys:pointer-only'], commands: ['keys'],
    html: fixture('Chips in a scroller', `<p><a href="#top">Back to top</a></p><div class="strip">${[1, 2, 3, 4, 5, 6].map(n => `<div class="chip" onclick="this.textContent='Picked'">Category ${n}</div>`).join('')}</div>`,
      '.strip{overflow-x:auto;white-space:nowrap;width:260px;border:1px solid #333;padding:4px}.chip{display:inline-block;cursor:pointer;padding:12px;margin:2px;border:1px solid #333}'),
  },
  // F3: visually hidden text does not make a row of icon links "inline in text".
  'icons-srlabel': {
    expect: ['targets:target-size'], commands: ['targets'],
    html: fixture('Share row', `<div class="ico"><span class="sr">Share on</span>${[1, 2, 3].map(n => `<a href="#n${n}" aria-label="Network ${n}"><svg width="12" height="12" aria-hidden="true"><rect width="12" height="12" fill="#333"/></svg></a>`).join('')}</div>`,
      '.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}.ico svg{vertical-align:middle}'),
  },
  // F3: a label before a row of touching links is not a sentence around each of them.
  rating: {
    expect: ['targets:target-size'], commands: ['targets'],
    html: fixture('Rating row', `<p class="stars">Rate this: <a href="#1" aria-label="1 star">&#9733;</a><a href="#2" aria-label="2 stars">&#9733;</a><a href="#3" aria-label="3 stars">&#9733;</a></p>`,
      'a{text-decoration:none}.stars a{font-size:12px}'),
  },
  // F4: content that arrives after the load event, from a slow local API, is what gets checked.
  'late-data': {
    expect: ['axe:color-contrast', 'axe:image-alt'], commands: ['axe'],
    html: fixture('Data arrives late', `<div id="slot">Loading</div><script>fetch('/slow-api?ms=1500').then(r => r.json()).then(() => {
      document.getElementById('slot').innerHTML = '<p style="color:#aaa">Your report was received.</p><img src="${SQUARE}" width="40" height="40">' })</script>`),
  },
  // F4: a request that never ends fails the run as still loading, naming it.
  'never-idle': {
    expect: ['axe:still-loading'], commands: ['axe'], widths: [1280],
    html: fixture('Never idle', `<p>Waiting for an answer that never comes.</p><script>fetch('/hang').catch(() => {})</script>`),
    check: runs => [runs.every(r => r.failures.some(f => f.rule === 'still-loading' && /\/hang/.test(f.detail) && /still loading after \d+ ms/.test(f.detail))), 'never-idle: the failure says "still loading after N ms" and names /hang'],
  },
  // F5: axe runs inside a same-origin frame.
  frame: {
    expect: ['axe:color-contrast', 'axe:image-alt', 'targets:frames-not-checked'], commands: ['axe', 'targets'], widths: [1280],
    html: fixture('A frame', '<iframe title="Inner" src="/frame-inner" width="300" height="200"></iframe>'),
  },
  // F6: a WebSocket and new windows cannot reach another host; every attempt is listed and fails the run.
  leak: {
    expect: ['shots', 'axe', 'targets', 'keys', 'reflow'].flatMap(c => [`${c}:non-local-request`, `${c}:new-window`]), widths: [1280],
    html: fixture('Other hosts', `<link rel="stylesheet" href="{{O}}/style.css"><img src="{{O}}/img.png" alt="Remote"><p><a href="#a">One</a></p><p id="r">results:</p>
      <script>
      const log = s => { document.getElementById('r').textContent += ' ' + s }
      fetch('{{O}}/fetch').then(() => log('fetch-ok'), () => log('fetch-err'))
      try { const ws = new WebSocket('{{O}}'.replace('http', 'ws') + '/ws'); ws.onopen = () => log('ws-open'); ws.onerror = () => log('ws-err') } catch (e) { log('ws-throw') }
      try { log('beacon-' + navigator.sendBeacon('{{O}}/beacon', 'x')) } catch (e) { log('beacon-throw') }
      window.open('{{O}}/popup-load')
      let n = 0; document.addEventListener('keydown', () => { if (n++ < 1) window.open('{{O}}/popup-key') })
      </script>`),
    check: (runs, env) => {
      const bad = runs.filter(r => !(r.failures.some(f => f.rule === 'non-local-request' && f.via === 'request' && /\/img\.png$/.test(f.url || ''))
        && r.failures.some(f => f.rule === 'non-local-request' && f.via === 'connection' && (f.url || '').includes(env.otherHostPort))))
      return [bad.length === 0 && env.otherHostLog.length === 0, `leak: each run lists the image as a failed request and the WebSocket as a refused connection${bad.length ? ` (missing in ${bad.map(r => r.command).join(', ')})` : ''}; the other host saw ${env.otherHostLog.length ? env.otherHostLog.slice(0, 4).join(', ') : 'nothing'}`]
    },
  },
  // F9: one line of text that must be scrolled sideways inside a region at 320.
  'scroll-text': {
    expect: ['reflow:sideways-scroll'], commands: ['reflow'],
    html: fixture('A scrolling notice', '<div class="sc" tabindex="0" role="region" aria-label="Notice"><p>This notice is one long line that a reader must scroll sideways to read at a narrow width, which reflow forbids.</p></div>',
      '.sc{overflow-x:auto}.sc p{white-space:nowrap;margin:0}'),
  },
  // F9: a wide data table in a scrolling region is two-dimensional content: exempted, and said so.
  'scroll-table': {
    expect: [], commands: ['reflow'],
    html: fixture('A wide table', `<div class="sc" tabindex="0" role="region" aria-label="Rota"><table><caption>Rota</caption><tr>${['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'].map(d => `<th scope="col">${d}</th>`).join('')}</tr><tr>${'<td>Front desk, morning</td>'.repeat(6)}</tr></table></div>`,
      '.sc{overflow-x:auto}td,th{white-space:nowrap;padding:4px 8px}'),
    check: runs => [runs.every(r => (r.notes || []).some(n => /two-dimensional/.test(n))), 'scroll-table: the exemption is printed as a note'],
  },
  // F10: a correct native modal: the inert background is not pointer-only.
  'modal-native': {
    expect: [], commands: ['keys'],
    html: fixture('Native modal', `<p><a href="#x">Background link one</a></p><p><a href="#y">Background link two</a></p>
      <dialog id="d" aria-labelledby="dt"><h2 id="dt">Confirm</h2><button type="button">Cancel</button> <button type="button">Confirm</button></dialog>
      <script>document.getElementById('d').showModal()</script>`),
  },
  // F10: a scripted modal with a full overlay: a pointer cannot reach the background either.
  'modal-covered': {
    expect: [], commands: ['keys'],
    html: fixture('Scripted modal', `<p><a href="#x">Background link one</a></p><p><a href="#y">Background link two</a></p>
      <div class="ov"></div><div class="dlg" role="dialog" aria-modal="true" aria-labelledby="dt"><h2 id="dt">Confirm</h2><button type="button" id="c1">Cancel</button> <button type="button" id="c2">Confirm</button></div>
      <script>const items = [document.getElementById('c1'), document.getElementById('c2')]
      document.addEventListener('keydown', e => { if (e.key !== 'Tab') return; e.preventDefault(); const i = items.indexOf(document.activeElement); items[i < 0 ? 0 : (i + (e.shiftKey ? -1 : 1) + items.length) % items.length].focus() })
      items[0].focus()</script>`,
      '.ov{position:fixed;inset:0;background:rgba(0,0,0,.6)}.dlg{position:fixed;top:80px;left:16px;right:16px;background:#fff;padding:16px;border:1px solid #333}'),
    check: runs => [runs.every(r => (r.notes || []).some(n => /a pointer cannot reach/.test(n))), 'modal-covered: the covered background is printed as a note, not passed in silence'],
  },
  // F18: a control partly under a fixed footer is not "entirely hidden" (WCAG 2.4.11 AA): a note, not a failure.
  'partly-covered': {
    expect: [], commands: ['keys'],
    html: fixture('Partly covered', `<p><a href="#a">Top link</a></p>${FILLER}<button id="wide" type="button">Wide button at the end</button><div class="bar">Help line</div>`,
      '.bar{position:fixed;left:0;right:0;bottom:0;height:70px;background:#222;color:#fff;padding:8px;box-sizing:border-box}#wide{display:block;width:280px;height:64px;margin:0;border:2px solid #333;background:#fff}#wide:focus{outline:3px solid #0645ad}'),
    check: runs => [runs.some(r => (r.notes || []).some(n => /partly hidden/.test(n))), 'partly-covered: the partly hidden control is printed as a note'],
  },
}
const SUBPAGES = {
  'frame-inner': `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Inner</title><style>body{font:16px/1.5 sans-serif;margin:0;padding:16px;background:#fff;color:#1a1a1a}</style></head><body><p style="color:#aaa">Faint text in a frame.</p><img src="${SQUARE}" width="40" height="40"></body></html>`,
}

function selfTestGuards() {
  const lines = []
  const roots = realRoots([REPO])
  const expectRefused = ['https://example.com/', 'http://10.0.0.1:8080/', 'http://127.0.0.1.example.com:80/', 'http://127.0.0.1/', 'ftp://127.0.0.1:21/', '/etc/hosts']
  for (const t of expectRefused) {
    let refused = false
    try { allowedTarget(t, roots) } catch (e) { refused = e instanceof Refused }
    lines.push([refused, `target ${t}: refused before the engine starts`])
  }
  for (const t of ['http://127.0.0.1:4173/', 'http://localhost:5173/a?b#c', THIS_FILE]) {
    let ok = true
    try { allowedTarget(t, roots) } catch { ok = false }
    lines.push([ok, `target ${t}: accepted`])
  }
  return lines
}

/** Runs this tool as a child, as an agent would. -> { code, signal, out, err, ms, enginePid } */
function runChild(args, { env = {}, onStderr = null, closeOutput = false, timeoutMs = 120000 } = {}) {
  return new Promise(resolve => {
    const t0 = Date.now()
    const child = spawn(process.execPath, [THIS_FILE, ...args], { env: { ...process.env, ...env }, stdio: ['ignore', 'pipe', 'pipe'] })
    if (live.children) live.children.add(child)
    let out = '', err = '', closed = false
    const close = () => { if (closeOutput && !closed) { closed = true; child.stdout.destroy(); child.stderr.destroy() } }
    child.stdout.on('data', d => { out += d; close() })
    child.stderr.on('data', d => { err += d; close(); onStderr?.(err, child) })
    child.stdout.on('error', () => {}); child.stderr.on('error', () => {})
    const timer = setTimeout(() => child.kill('SIGKILL'), timeoutMs)
    child.on('exit', (code, signal) => {
      clearTimeout(timer)
      if (live.children) live.children.delete(child)
      const m = /engine started \(pid (\d+)\)/.exec(err)
      resolve({ code, signal, out, err, ms: Date.now() - t0, enginePid: m ? Number(m[1]) : null })
    })
  })
}

function gone(pid) { try { process.kill(pid, 0); return false } catch (e) { return e.code === 'ESRCH' } }

async function selfTestChildren(base, selfTmp) {
  const lines = []
  const missing = join(selfTmp, 'no-such-engine', 'chrome-headless-shell')
  const fresh = name => { const d = join(selfTmp, name); mkdirSync(d, { recursive: true }); return d }
  const leftIn = d => { try { return readdirSync(d) } catch { return [] } }

  const r2 = await runChild(['axe', 'https://example.com/'], { env: { LIBRATION_BROWSER_SHELL: missing } })
  lines.push([r2.code === 2, `a remote target exits 2 before any engine is looked for (exit ${r2.code})`])
  const r3 = await runChild(['axe', THIS_FILE], { env: { LIBRATION_BROWSER_SHELL: missing } })
  lines.push([r3.code === 3 && /No browser engine/.test(r3.err), `no engine exits 3 with one sentence (exit ${r3.code}: ${r3.err.trim().split('\n')[0]})`])
  const r4 = await runChild(['axe', THIS_FILE], { env: { LIBRATION_BROWSER_SHELL: '', PLAYWRIGHT_BROWSERS_PATH: join(selfTmp, 'no-such-cache') } })
  lines.push([r4.code === 3 && r4.err.includes('no-such-cache'), `an empty cache exits 3 naming where it looked (exit ${r4.code})`])
  // F19: the temp folder is not a default root.
  const inTmp = join(selfTmp, 'page.html')
  writeFileSync(inTmp, fixture('In the temp folder', '<p>A page in the temp folder.</p>'))
  const r5 = await runChild(['axe', inTmp], { env: { LIBRATION_BROWSER_SHELL: missing } })
  lines.push([r5.code === 2 && /not under a root/.test(r5.err), `a file in the temp folder is refused without --root (exit ${r5.code}: ${r5.err.trim().split('\n')[0] || ''})`])

  // F11, F12, M3: a whole check with no --out leaves nothing in the temp folder and prints its limits before the verdict.
  const t1 = fresh('child-plain')
  const c1 = await runChild(['check', `${base}/clean`, '--widths', '320'], { env: { TMPDIR: t1 + sep } })
  const lines1 = c1.out.split('\n')
  const blockAt = lines1.findIndex(l => /^what this result cannot tell you/i.test(l)), verdictAt = lines1.findIndex(l => /^(PASS|FAIL): /.test(l))
  lines.push([c1.code === 0 && leftIn(t1).length === 0, `a check with no --out exits 0 and leaves nothing in the temp folder (exit ${c1.code}; left ${leftIn(t1).join(', ') || 'nothing'})`])
  lines.push([blockAt >= 0 && verdictAt > blockAt && lines1.slice(blockAt + 1, verdictAt).filter(l => /^ {2}- /.test(l)).length >= 5, `the printed output carries "what this result cannot tell you" before the verdict line (block at line ${blockAt + 1}, verdict at ${verdictAt + 1})`])
  lines.push([c1.enginePid !== null && gone(c1.enginePid), `the engine of a finished check is gone (pid ${c1.enginePid ?? 'not printed'})`])

  // F7: a second interrupt during cleanup still leaves nothing.
  const t2 = fresh('child-int2')
  let sent = false
  const c2 = await runChild(['check', `${base}/clean`], {
    env: { TMPDIR: t2 + sep },
    onStderr: (err, child) => { if (!sent && /^ {2}(pass|FAIL) /m.test(err)) { sent = true; child.kill('SIGINT'); setTimeout(() => { try { child.kill('SIGINT') } catch { /* gone */ } }, 2) } },
  })
  await sleep(300)
  lines.push([sent && c2.code === 130 && leftIn(t2).length === 0 && c2.enginePid !== null && gone(c2.enginePid), `two interrupts 2 ms apart: exit 130, engine gone, nothing left (exit ${c2.code ?? c2.signal}; engine ${c2.enginePid ?? 'not printed'}; left ${leftIn(t2).join(', ') || 'nothing'})`])

  // F7: a reader that goes away (| head) cannot skip cleanup. F16: a refused connection ends at once.
  const closedPort = await new Promise(r => { const s = createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => r(p)) }) })
  const t3 = fresh('child-epipe')
  const c3 = await runChild(['check', `http://127.0.0.1:${closedPort}/`, '--widths', '320'], { env: { TMPDIR: t3 + sep }, closeOutput: true })
  await sleep(300)
  lines.push([leftIn(t3).length === 0 && c3.enginePid !== null && gone(c3.enginePid), `output closed by its reader: engine gone, nothing left (exit ${c3.code ?? c3.signal}; engine ${c3.enginePid ?? 'not printed'}; left ${leftIn(t3).join(', ') || 'nothing'})`])
  const t4 = fresh('child-refused')
  const c4 = await runChild(['axe', `http://127.0.0.1:${closedPort}/`, '--widths', '1280'], { env: { TMPDIR: t4 + sep } })
  lines.push([c4.code === 1 && c4.ms < 8000 && leftIn(t4).length === 0, `a refused connection fails and exits at once (exit ${c4.code} after ${c4.ms} ms)`])
  return lines
}

async function selfTest(engineShell, axeSource) {
  const checks = selfTestGuards()
  const selfTmp = mkdtempSync(join(tmpdir(), 'libration-browser-selftest-'))
  if (live.dirs) live.dirs.add(selfTmp)
  const otherHostLog = []
  const other = createServer((req, res) => { otherHostLog.push(`${req.method} ${req.url}`); res.writeHead(200, { 'content-type': 'text/html' }).end('<h1>OTHER HOST REACHED</h1>') })
  other.on('connection', () => otherHostLog.push('TCP connection'))
  other.on('upgrade', (req, sock) => { otherHostLog.push(`UPGRADE ${req.url}`); sock.destroy() })
  const hanging = new Set()
  const server = createServer((req, res) => {
    const u = new URL(req.url, 'http://127.0.0.1')
    const name = decodeURIComponent(u.pathname.slice(1))
    if (name === 'slow-api') { setTimeout(() => res.writeHead(200, { 'content-type': 'application/json' }).end('{"ok":true}'), Number(u.searchParams.get('ms') || 1500)); return }
    if (name === 'hang') { hanging.add(res); return }
    const html = FIXTURES[name]?.html ?? SUBPAGES[name]
    if (!html) { res.writeHead(404).end('no such fixture'); return }
    res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }).end(html.replaceAll('{{O}}', `http://[::1]:${other.address().port}`))
  })
  if (live.servers) { live.servers.add(server); live.servers.add(other) }
  await new Promise(r => server.listen(0, '127.0.0.1', r))
  await new Promise(r => other.listen(0, '::1', r))
  const port = server.address().port
  const base = `http://127.0.0.1:${port}`
  const env = { otherHostLog, otherHostPort: `[::1]:${other.address().port}` }

  checks.push(...await selfTestChildren(base, selfTmp))

  const engine = await startEngine(engineShell)
  const roots = realRoots([REPO, selfTmp])
  const session = await openSession(engine, roots)
  const out = mkdtempSync(join(selfTmp, 'shots-'))
  const results = []
  const all = ['shots', 'axe', 'targets', 'keys', 'reflow']
  for (const [name, fx] of Object.entries(FIXTURES)) {
    const target = { raw: `${base}/${name}`, url: `${base}/${name}` }
    const runs = []
    for (const c of fx.commands || all) runs.push(...await runAll(session, c, [target], fx.widths || DEFAULT_WIDTHS, { out, axeSource }))
    results.push(...runs)
    checks.push(judgeFixture(name, fx, runs, env))
  }
  // M2: a file page's request for a file outside the roots is failed and listed.
  const filePage = join(selfTmp, 'file-leak.html')
  writeFileSync(filePage, fixture('A file page', '<p><img src="file:///etc/hosts" alt="Hosts"></p>'))
  const fileTarget = { raw: filePage, url: pathToFileURL(realpathSync(filePage)).href }
  const fileRuns = await runAll(session, 'axe', [fileTarget], [1280], { out, axeSource })
  results.push(...fileRuns)
  checks.push(judgeFixture('file-leak', {
    expect: ['axe:non-local-request'],
    check: runs => [runs.every(r => r.failures.some(f => f.rule === 'non-local-request' && f.via === 'request' && f.url === 'file:///etc/hosts')), 'file-leak: file:///etc/hosts, outside the roots, is a failed request'],
  }, fileRuns, env))
  for (const res of hanging) res.destroy()
  for (const s of [server, other]) { s.closeAllConnections(); await new Promise(r => s.close(r)); if (live.servers) live.servers.delete(s) }
  rmSync(selfTmp, { recursive: true, force: true, maxRetries: 5, retryDelay: 100 })
  if (live.dirs && !existsSync(selfTmp)) live.dirs.delete(selfTmp)
  const engineText = `${engine.version}; widths ${DEFAULT_WIDTHS.join(', ')}; ${IS_NOT.join('; ')}`
  return { checks, engineText, results }
}

/** -> [ok, text]: the fixture's runs found exactly the expected command:rule pairs, each at every width of its command. */
function judgeFixture(name, fx, runs, env) {
  const found = [...new Set(runs.flatMap(r => r.failures.map(f => `${r.command}:${f.rule}`)))].sort()
  const want = [...fx.expect].sort()
  const notRunning = ['still-loading', 'did-not-run']
  const allRan = runs.every(r => r.ran || r.failures.some(f => want.includes(`${r.command}:${f.rule}`) && notRunning.includes(f.rule)))
  const everyWidth = want.every(w => runs.filter(r => r.command === w.split(':')[0]).every(r => r.failures.some(f => f.rule === w.split(':')[1])))
  let ok = allRan && found.join() === want.join() && everyWidth
  let text = want.length
    ? `${name}: fails ${want.join(', ')} only${everyWidth ? '' : ' (not at every width)'}; found ${found.join(', ') || 'nothing'}`
    : `${name}: passes ${[...new Set(runs.map(r => r.command))].join(', ')} at every width${found.length ? `; found ${found.join(', ')}` : ''}`
  if (!allRan) text += '; a run did not run: ' + runs.filter(r => !r.ran).map(r => `${r.command} ${r.width}: ${r.error}`).join('; ').slice(0, 200)
  if (fx.check) { const [ok2, text2] = fx.check(runs, env); ok = ok && ok2; text += ` | ${ok2 ? '' : 'NOT: '}${text2}` }
  return [ok, text]
}

// ---------------------------------------------------------------- the command line

function parseArgs(argv) {
  const opts = { command: null, targets: [], widths: DEFAULT_WIDTHS, out: null, report: null, roots: [], list: null, selfTest: false, help: false }
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i]
    const value = () => { if (i + 1 >= argv.length) throw new Refused(`${a} needs a value`); return argv[++i] }
    if (a === '--self-test') opts.selfTest = true
    else if (a === '-h' || a === '--help') opts.help = true
    else if (a === '--widths') {
      opts.widths = value().split(',').map(s => Number(s.trim()))
      if (!opts.widths.length || opts.widths.some(w => !Number.isInteger(w) || w < 200 || w > 4000)) throw new Refused('--widths takes integers from 200 to 4000, comma-separated')
    } else if (a === '--out') opts.out = value()
    else if (a === '--report') opts.report = value()
    else if (a === '--root') opts.roots.push(value())
    else if (a === '--list') opts.list = value()
    else if (a.startsWith('--')) throw new Refused(`unknown option ${a}`)
    else if (!opts.command) opts.command = a
    else opts.targets.push(a)
  }
  return opts
}

async function main() {
  let opts
  try { opts = parseArgs(process.argv.slice(2)) } catch (e) { process.stderr.write(`${e.message}\n`); return 2 }
  if (opts.help || (!opts.selfTest && !opts.command)) {
    const lines = readFileSync(THIS_FILE, 'utf8').split('\n').slice(1)
    process.stdout.write(lines.slice(0, lines.findIndex(l => !l.startsWith('//'))).map(l => l.slice(3)).join('\n') + '\n')
    return opts.help ? 0 : 2
  }
  if (typeof WebSocket !== 'function') { process.stderr.write(`Node ${process.version} has no WebSocket: use Node 22 or later.\n`); return 2 }

  if (opts.selfTest) {
    let shell, axeSource
    try { shell = findEngine(); axeSource = readAxe() } catch (e) { process.stderr.write(`${e.message}\n`); return 3 }
    const { checks, engineText, results } = await selfTest(shell, axeSource)
    await endAll()
    if (opts.report) writeFileSync(opts.report, JSON.stringify({ report: 'tools/browser_check.mjs --self-test', engine: engineText, checks, results }, null, 1) + '\n')
    process.stdout.write(`self-test: ${engineText}\n`)
    for (const [ok, text] of checks) process.stdout.write(`${ok ? 'PASS' : 'FAIL'} ${text}\n`)
    const bad = checks.filter(([ok]) => !ok).length
    process.stdout.write(bad ? `self-test FAILED: ${bad} of ${checks.length} checks\n` : `self-test passed: ${checks.length} checks\n`)
    return bad ? 1 : 0
  }

  if (!COMMANDS.includes(opts.command)) { process.stderr.write(`unknown command ${opts.command}: one of ${COMMANDS.join(', ')}, or --self-test\n`); return 2 }
  let targetList
  try {
    const roots = realRoots(opts.roots.length ? opts.roots : [REPO, tmpdir()])
    const raws = [...opts.targets]
    if (opts.list) raws.push(...readFileSync(opts.list, 'utf8').split('\n').map(s => s.trim()).filter(s => s && !s.startsWith('#')))
    if (!raws.length) throw new Refused('no targets: name one or more, or --list FILE')
    targetList = raws.map(raw => ({ raw, url: allowedTarget(raw, roots) }))
    opts.roots = roots
  } catch (e) {
    process.stderr.write(`${e.message}\n`)
    return 2
  }
  let shell, axeSource = null
  try {
    shell = findEngine()
    if (opts.command === 'axe' || opts.command === 'check') axeSource = readAxe()
  } catch (e) { process.stderr.write(`${e.message}\n`); return 3 }
  const out = resolve(opts.out || join(tmpdir(), `browser-check-shots-${process.pid}`))
  if (opts.command === 'shots' || opts.command === 'check') mkdirSync(out, { recursive: true })

  let engine
  try { engine = await startEngine(shell) } catch (e) { process.stderr.write(`${e.message}\n`); await endAll(); return 3 }
  let results
  try {
    const session = await openSession(engine, opts.roots)
    results = await runAll(session, opts.command, targetList, opts.widths, {
      out, axeSource, progress: r => process.stderr.write(`  ${r.failures.length ? 'FAIL' : 'pass'} ${r.command} ${r.width} ${r.target}\n`),
    })
  } finally {
    await endAll()
  }
  const report = { ...header(opts.command, engine, opts.widths, targetList), results, summary: summarise(results) }
  if (opts.report) { mkdirSync(dirname(resolve(opts.report)), { recursive: true }); writeFileSync(opts.report, JSON.stringify(report, null, 1) + '\n') }
  process.stdout.write(humanText(report) + '\n')
  if (opts.report) process.stdout.write(`report: ${resolve(opts.report)}\n`)
  return report.summary.ok ? 0 : 1
}

main().then(code => { process.exitCode = code }, async e => {
  process.stderr.write(`browser_check stopped: ${e.stack || e.message}\n`)
  await endAll()
  process.exitCode = 1
})
