#!/usr/bin/env node
// tools/browser_check.mjs: check a page you built in a real browser engine, on this machine, before a pull request.
//
// HOW TO RUN (Node 22 or later; nothing to install beyond `npm ci` in web/, which brings the axe-core this uses):
//
//     node tools/browser_check.mjs check  <target>... [--list FILE] [--widths 1280,640,320] [--out DIR] [--report FILE] [--root DIR]
//     node tools/browser_check.mjs shots  <target>... --out DIR [same options]
//     node tools/browser_check.mjs axe|keys|reflow|targets  <target>... [same options]
//     node tools/browser_check.mjs --self-test [--report FILE] [--only NAME,...]
//
//   A target is http://127.0.0.1:<port>/..., http://localhost:<port>/..., or a file (a path or a file:// URL) under
//   this repository or under a folder named with --root (each --root adds one). Anything else is refused before the
//   engine starts. --list FILE reads targets one per line (blank lines and lines starting with # skipped).
//   Serve a build first, for example:  python3 -m http.server 4173 --bind 127.0.0.1 --directory web/dist
//
//   The engine is Playwright's headless shell: the path in LIBRATION_BROWSER_SHELL, else the newest
//   chromium_headless_shell-*/**/chrome-headless-shell under PLAYWRIGHT_BROWSERS_PATH, else under Playwright's
//   default cache for this platform. It is started in one process (--single-process: the only form a sandboxed agent
//   session can start), in a fresh profile under the temp folder, and driven over a pipe (--remote-debugging-pipe:
//   no port is opened, and the engine ends when this tool ends, even when the tool is killed). It is ended, and its
//   profile removed, on success, failure, an interruption (SIGINT, SIGTERM or SIGHUP; a second one waits for the
//   first cleanup), and when the reader of the output goes away. Its pid is printed on stderr ("engine started (pid
//   N)"). A SIGKILL of this tool ends the engine but leaves its profile folder (libration-browser-check-*) in the temp
//   folder: nothing can run to remove it, so remove it yourself.
//
// THE NETWORK FENCE. Every request the engine makes, for the page, its frames and any window it opens, is
//   intercepted: one to a host other than 127.0.0.1 or localhost, or for a file outside the roots, is failed. What
//   that interception does not see (a WebSocket, a preconnect, any other connection) must go through a proxy this
//   tool runs on 127.0.0.1, which refuses everything; only 127.0.0.1 and localhost bypass it. Each refused request
//   or connection FAILS the run (non-local-request) and is listed, because the page was judged without it. A new
//   window the page opens is closed at once, listed, and FAILS the run (new-window): it is not checked.
//   WebRTC: the engine is started with --force-webrtc-ip-handling-policy=disable_non_proxied_udp, so STUN and TURN
//   send no UDP. Each ICE server, and each remote candidate, that a page gives an RTCPeerConnection on a host other
//   than 127.0.0.1 or localhost is listed and FAILS the run (non-local-request), as told by a wrapper of
//   RTCPeerConnection put in place before the page's scripts run (a page that gets around the wrapper is not listed;
//   the flag still holds). WebTransport: the engine sends none while its proxy is set; each one to a host that is not
//   local is seen in the Network domain (the page's and its workers'), listed, and FAILS the run.
//
// WAITING. After the load event the tool waits until: no request is in flight (the page's, and each dedicated
//   worker's: a worker is attached as it starts, before its script runs); each live connection (an open WebSocket,
//   an event stream, a response streamed as text/event-stream, application/x-ndjson or multipart/x-mixed-replace)
//   has delivered its first message; for 500 ms no request has started or ended and no live connection has
//   delivered anything; and then the DOM has been quiet for 200 ms. At most 10 s in all. A request still in flight
//   then, or requests that kept starting, FAIL the run (still-loading), naming what was in flight; any other
//   response that keeps streaming counts as a request in flight. Live connections alone do not fail it: the page is
//   checked as it stands at 10 s, with a note. The live connections open when the page is checked are listed in a
//   note. A page whose DOM keeps changing is checked as it stood after 4 s, with a note. A change a timer makes, or
//   a message a live connection delivers, after the wait is not seen; a service worker's own requests are fenced
//   but not waited for.
//
// COMMANDS (each per target, and per width unless said):
//   shots    a full-page PNG into --out (required). A width under 500 is emulated as a phone (mobile viewport, touch).
//   axe      axe-core with the WCAG 2.0, 2.1 and 2.2 A and AA tags, in the top document and in every frame (each in
//            an isolated world). Violations AND incomplete results fail, except that each element whose contrast axe
//            could not judge is brought into view inside its scroller (a cell of a scrolled table) and judged again
//            alone: then it passes, fails as a violation, or stays incomplete and fails. A frame it cannot enter, or
//            whose timers do not fire within 3 s (a sandbox without allow-scripts), fails the run as
//            frames-not-checked at once. Its rule target-size is off: the `targets` command owns 2.5.8.
//   keys     Tab from the top until focus comes back to the first stop (or leaves the page twice), at most 200 stops.
//            Per stop: the element, its role and name from the engine's Accessibility domain, its box, whether a
//            focus indicator is visible (below), whether it is hidden behind other elements, whether it is outside
//            the viewport. Fails: no visible indicator (focus-not-visible), an indicator it could not measure
//            (focus-indicator-unmeasured), entirely hidden (focus-obscured: WCAG 2.4.11 AA; partly hidden is a note),
//            outside the viewport (focus-offscreen), focus that does not move on or cycles without the first stop
//            (keyboard-trap), more than 200 stops (tab-limit), an element a pointer can click that Tab never reached
//            (pointer-only), and frames on the page (frames-not-checked: their contents are not walked).
//            Clickable: a native control; an element with onclick, an interactive role or a click listener; one
//            with cursor: pointer whose parent has none (not inside a native control, whose cursor it inherits); a
//            label whose control is not drawn (display: none, visibility: hidden, or 2 px or less).
//            A clickable counts as reached only when it is a stop; holds a stop (a click on the stop bubbles to
//            it); is the one clickable inside a stop and covers 90% of it (its activation target); is a label whose
//            control is a stop; or is a radio button whose group has a stop. Never because a stop is its ancestor
//            (a link, a button, a focusable card or scroller around it). In a composite widget (toolbar, listbox,
//            menu, menubar, tablist, grid, tree, treegrid, radiogroup) that holds a stop, the arrow keys are tried
//            from that stop: Right until focus (or aria-activedescendant) reaches nothing new, then Down, then Left
//            along that row, and so on (at most 20 widgets and 400 presses per walk); what they reach counts as
//            reached, and the items they do not reach fail. Inert elements (behind a modal dialog, or [inert]) are
//            left out and counted in a note; one that a pointer cannot reach either (hit-tested at nine points of
//            each box it draws) is left out and listed in a note.
//   reflow   once per target, at 320 CSS pixels as a desktop window (what 400% zoom of 1280 gives, WCAG 1.4.10):
//            horizontal overflow of the document (horizontal-overflow), and a region that must be scrolled
//            sideways to read its text (sideways-scroll). A region whose content beyond its edge is only tables,
//            pre, images, svg, canvas, video, maps or frames is exempted as two-dimensional and listed in a note.
//   targets  pointer targets under 24 by 24 CSS pixels that no implemented exception of WCAG 2.2 SC 2.5.8 excuses
//            (target-size). Implemented: Spacing (a 24 px circle on the target's centre meets no other target and
//            no other undersized target's circle), Inline (an inline target next to visible text that is not a
//            target, on the same line: overlapping it vertically by half and within one em of it sideways, and no
//            taller than that line; text that is clipped, transparent, under 1 px, or outside the box of the
//            target's block, as text moved off-screen is, does not count; text coloured like its background does),
//            User agent control (an <input> whose size equals an unstyled <input> of its type).
//            NOT implemented, so never used to excuse: Equivalent, Essential. A target a pointer cannot reach (every
//            one of nine points per box hits something else) is left out and listed in a note. Frames fail as
//            frames-not-checked.
//   check    all of the above. Without --out its screenshots are not kept (written into the profile, removed at exit).
//            With --report, one JSON report. Exit 1 if anything failed or could not run.
//
// EXIT: 0 everything ran and nothing failed; 1 something failed or could not run; 2 a usage error or a refused
// target (the engine is not started); 3 no engine, or no axe-core, found; 130 interrupted.
//
// HOW THE FOCUS INDICATOR IS JUDGED: as the pixels that focus changes and blur takes away. Per stop, in the
// element's box grown by 8 px on every side: a capture while it has focus from Tab, and one after blur(). Then the
// page is loaded again, nothing is focused, each stop's scroll position is restored, and the same place is captured
// twice: the look before any focus. A pixel differs when a colour channel differs by 16 or more. The indicator is
// visible when at least 4 pixels differ between focused and before-focus and are the same again after blur. Focus
// that changes nothing against before-focus is focus-not-visible. The stop is focus-indicator-unmeasured when the
// place changes on its own with nothing focused (the two before-focus captures differ, or the page's script changes
// an element there meanwhile), when focus changes pixels that blur does not take away, or when blur() does not move
// focus. Each capture is made when the finite CSS and Web animations and transitions that focus (or blur) started
// have ended, waiting at most 3 s (older ones at most 1 s): a ring that fades out is judged gone, one that fades in
// is judged there; one that appears, or keeps changing, later than 3 s after focus is judged as it stands at 3 s.
// Endless CSS and Web animations are paused at their first frame during the walk (the indicator is not such an
// animation), and smooth scrolling and text carets are turned off; animation by script, video and animated images
// cannot be paused. A control drawn 2 px or less (visually hidden) is captured and hit-tested through its labels.
// The computed outline is reported beside it, as information only.
//
// WHAT IT CANNOT TELL: printed with every result (CANNOT_TELL below) and written into every report.
//
// `--self-test --report FILE` also writes the self-test's full results. `--only NAME,...` runs only the named fixtures
// (and `children`: the runs of this tool as a child), for work on one of them; it says PARTIAL, and is not the self-test.
import { spawn } from 'node:child_process'
import { existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, realpathSync, rmSync, statSync, writeFileSync, accessSync, constants } from 'node:fs'
import { createHash } from 'node:crypto'
import { createSocket } from 'node:dgram'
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
const MAX_COMPOSITES = 20 // composite widgets in which the arrow keys are tried, per walk
const MAX_ARROWS = 400 // arrow presses per walk
const FOCUS_ANIMATION_CAP_MS = 3000 // an animation or transition that focus or blur starts is waited for this long at most
const RING_MARGIN = 8 // CSS px around the focused element that the indicator screenshots cover
const PIXEL_DELTA = 16 // a channel difference at least this large counts a pixel as changed
const MIN_CHANGED = 4 // at least this many changed pixels count as a visible indicator
const LOAD_TIMEOUT_MS = 20000 // for the load event
const SETTLE_CAP_MS = 10000 // after the load event: network idle and DOM quiet within this, or still-loading
const NET_QUIET_MS = 500 // no request started or ended, and no live connection delivered anything, for this long
const DOM_QUIET_MS = 200 // no DOM change for this long
const DOM_CAP_MS = 4000 // a DOM that keeps changing is checked as it stands after this, with a note
const FRAME_PROBE_MS = 3000 // a frame whose timers do not fire in this long is not checked
const RECHECK_MAX = 300 // incomplete contrast results brought into view and judged again, per frame
const AXE_TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22a', 'wcag22aa']
const IS_NOT = ["one process: not how a member's browser runs", 'WebKit not checked']
const CANNOT_TELL = [
  'PASS means only that these checks found nothing in the one state the page reached after the load event once no request of the page or its dedicated workers was in flight, each live connection (WebSocket, event stream) had delivered its first message, nothing had moved on the network for 500 ms and the DOM had been quiet for 200 ms (at most 10 s; live connections that stay silent or keep delivering are judged at 10 s); what a timer or a live connection changes later, and anything after a click, typing or a submission, is not seen; a service worker\'s own requests are not waited for; a disabled control is never checked.',
  'The focus indicator is the change that focus causes and blur takes away, in the element\'s box grown by 8 px, against the same place before anything was focused (the page loaded again), captured when the animations focus started have ended (at most 3 s: a ring that appears later is judged absent); its contrast (3:1) and area (WCAG 2.4.13) are not judged, a ring drawn further out than 8 px is missed, and a change made by script, video or an animated image in step with the captures can still be mistaken for one.',
  'Target size, pointer-only and obscured focus are heuristics: a click handler delegated to an ancestor, or attached by a framework at its root, is seen only through cursor: pointer; in a composite widget only Right, Left and Down are tried, row by row, so an item reached only by Up, Home, End or typing fails; obscured is a hit test at 25 points of each box the element draws, so a cover with pointer-events: none is not seen; the Inline exception cannot tell a label from a sentence: the first of a row of small links after a short visible label is excused, and small links separated by visible characters (a dot, a bar) are all excused.',
  'Reflow at 320 sees the document\'s sideways overflow and text that must be scrolled sideways inside a region; text clipped by overflow: hidden or clip is not seen; tables, pre, images, svg, canvas, video, maps and frames are exempted as two-dimensional and listed.',
  'This is one Chromium engine in one process at emulated widths: not WebKit, Firefox, Safari, a real phone, a screen reader, text-only zoom or a person; axe runs in the top document and in every frame it can enter (any other fails as frames-not-checked), and its incomplete results count as failures, except contrast it decides once the element is scrolled into view.',
  'Requests and connections to hosts other than 127.0.0.1 and localhost are refused, listed and failed, WebTransport too; WebRTC sends no UDP, and its servers and remote candidates are listed and failed as an RTCPeerConnection wrapper tells them, which a page can get around; host-name lookups the engine makes on its own, and anything outside this engine, are not watched.',
]
const ENGINE_FLAGS = ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote', '--remote-debugging-pipe',
  '--no-first-run', '--disable-background-networking', '--disable-component-update', '--disable-domain-reliability',
  '--force-webrtc-ip-handling-policy=disable_non_proxied_udp']
// Only these bypass the fence's proxy: `<-loopback>` removes the engine's own bypass for every loopback address ([::1] too).
const PROXY_BYPASS = '<-loopback>;127.0.0.1;localhost'
const LOCAL_HOSTS = new Set(['127.0.0.1', 'localhost'])

class Refused extends Error {}
class Missing extends Error {}
class StillLoading extends Error { rule = 'still-loading' }

// ---------------------------------------------------------------- the things this run started, ended on any exit

// Each entry leaves its set only once it is gone: a child that exited, a folder that no longer exists.
const live = { children: new Set(), dirs: new Set(), servers: new Set() }
let ending = null

/** Ends everything this run started. Idempotent: a call while one is running waits for that one. */
function endAll() {
  if (!ending) ending = endAllOnce().finally(() => { ending = null })
  return ending
}

async function endAllOnce() {
  for (const s of [...live.servers]) {
    try { s.closeAllConnections?.(); await Promise.race([new Promise(r => s.close(() => r())), sleep(2000)]) } catch { /* closed already */ }
    live.servers.delete(s)
  }
  for (const c of [...live.children]) if (await stopChild(c)) live.children.delete(c)
  for (const d of [...live.dirs]) {
    try { rmSync(d, { recursive: true, force: true, maxRetries: 5, retryDelay: 100 }) } catch { /* checked below */ }
    if (!existsSync(d)) live.dirs.delete(d)
  }
}

async function stopChild(c) {
  const done = () => c.exitCode !== null || c.signalCode !== null
  if (done()) return true
  const exited = new Promise(r => c.once('exit', () => r(true)))
  try { c.stdio?.[3]?.end?.() } catch { /* the engine reads its end of the pipe as "close" */ }
  try { c.kill('SIGTERM') } catch { /* gone */ }
  if (await Promise.race([exited, sleep(3000).then(() => done())])) return true
  try { c.kill('SIGKILL') } catch { /* gone */ }
  return Promise.race([exited, sleep(2000).then(() => done())])
}

function endAllNow() { // the last resort, on process exit: synchronous
  let killed = false
  for (const c of live.children) if (c.exitCode === null && c.signalCode === null) { try { c.kill('SIGKILL'); killed = true } catch { /* gone */ } }
  if (killed) Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 300) // let the kernel end them before their files go
  for (const d of live.dirs) { try { rmSync(d, { recursive: true, force: true, maxRetries: 5, retryDelay: 100 }) } catch { /* best effort */ } }
}

/** Writes and never throws: a reader that went away must not stop the cleanup. */
function say(stream, text) { try { stream.write(text) } catch { /* the reader is gone */ } }

let stopping = null
function stopWith(code, message) {
  if (!stopping) { say(process.stderr, message); stopping = endAll().finally(() => process.exit(code)) }
  return stopping
}
function installProcessHandlers() {
  process.stdout.on('error', () => {})
  process.stderr.on('error', () => {})
  process.on('exit', endAllNow)
  for (const signal of ['SIGINT', 'SIGTERM', 'SIGHUP']) process.on(signal, () => stopWith(130, `\ninterrupted (${signal}): ending the engine and removing its profile\n`))
  process.on('uncaughtException', e => stopWith(1, `browser_check stopped: ${e?.stack || e}\n`))
  process.on('unhandledRejection', e => stopWith(1, `browser_check stopped: ${e?.stack || e}\n`))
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
    if (!underRoots(path, roots)) throw new Refused(`refused ${raw}: not under a root (${roots.join(', ')}); name its folder with --root`)
    return pathToFileURL(realpathSync(path)).href + u.search + u.hash
  }
  throw new Refused(`refused ${raw}: only http://127.0.0.1:<port>/, http://localhost:<port>/ and files under the roots are opened`)
}

/** A request the engine makes: local, or failed. */
function requestAllowed(url, roots) {
  let u
  try { u = new URL(url) } catch { return false }
  if (['data:', 'blob:', 'about:'].includes(u.protocol)) return true
  if (['http:', 'https:', 'ws:', 'wss:'].includes(u.protocol)) return LOCAL_HOSTS.has(u.hostname)
  if (u.protocol === 'file:') { try { return underRoots(fileURLToPath(u), roots) } catch { return false } }
  return false
}

// ---------------------------------------------------------------- the fence: a proxy that refuses everything

async function startFence() {
  const attempts = []
  const refuse = what => attempts.push({ at: Date.now(), url: what })
  const server = createServer((req, res) => {
    refuse(req.url)
    res.writeHead(403, { 'content-type': 'text/plain', connection: 'close' }).end('refused by tools/browser_check.mjs: not a local host\n')
  })
  const refuseSocket = (req, sock, kind) => { refuse(`${kind} ${req.url}`); sock.on('error', () => {}); sock.end('HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\nConnection: close\r\n\r\n') }
  server.on('connect', (req, sock) => refuseSocket(req, sock, 'CONNECT'))
  server.on('upgrade', (req, sock) => refuseSocket(req, sock, 'UPGRADE'))
  server.on('clientError', (e, sock) => sock.destroy())
  live.servers.add(server)
  await new Promise(r => server.listen(0, '127.0.0.1', r))
  return { port: server.address().port, attempts }
}

// ---------------------------------------------------------------- starting the engine and talking to it

/** The DevTools protocol over the engine's pipe (fd 3 to it, fd 4 from it; each message ends with a NUL byte). */
function pipeConnection(child) {
  const toEngine = child.stdio[3], fromEngine = child.stdio[4]
  let next = 0, closed = null, chunks = []
  const pending = new Map(), listeners = new Map()
  const fail = why => {
    if (closed) return
    closed = why
    for (const p of pending.values()) { clearTimeout(p.timer); p.reject(new Error(`${p.method}: ${why}`)) }
    pending.clear()
  }
  toEngine.on('error', () => fail('the DevTools pipe closed'))
  fromEngine.on('error', () => fail('the DevTools pipe closed'))
  fromEngine.on('close', () => fail('the engine closed its DevTools pipe'))
  child.on('exit', () => fail('the engine exited'))
  const dispatch = m => {
    if (m.id !== undefined) {
      const p = pending.get(m.id)
      if (!p) return
      pending.delete(m.id); clearTimeout(p.timer)
      if (m.error) p.reject(new Error(`${p.method}: ${m.error.message}`)); else p.resolve(m.result)
    } else {
      for (const fn of [...(listeners.get(`${m.sessionId || ''}|${m.method}`) || [])]) fn(m.params)
    }
  }
  fromEngine.on('data', d => {
    let start = 0
    for (let i = d.indexOf(0); i >= 0; i = d.indexOf(0, start)) {
      chunks.push(d.subarray(start, i))
      const text = Buffer.concat(chunks).toString('utf8')
      chunks = []; start = i + 1
      try { dispatch(JSON.parse(text)) } catch (e) { fail(`an unreadable DevTools message (${e.message})`) }
    }
    if (start < d.length) chunks.push(d.subarray(start))
  })
  const make = sessionId => {
    const send = (method, params = {}, ms = 30000) => new Promise((resolve, reject) => {
      if (closed) { reject(new Error(`${method}: ${closed}`)); return }
      const id = ++next
      const timer = setTimeout(() => { pending.delete(id); reject(new Error(`${method}: no answer in ${ms} ms`)) }, ms)
      pending.set(id, { resolve, reject, method, timer })
      toEngine.write(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }) + '\0')
    })
    const on = (method, fn) => {
      const key = `${sessionId || ''}|${method}`
      if (!listeners.has(key)) listeners.set(key, new Set())
      listeners.get(key).add(fn)
      return () => listeners.get(key).delete(fn)
    }
    /** -> a promise of the event's params, with .cancel() that clears its timer and listener. */
    const once = (method, ms) => {
      let cancel
      const p = new Promise((resolve, reject) => {
        const timer = setTimeout(() => { off(); reject(new Error(`${method} did not come in ${ms} ms`)) }, ms)
        const off = on(method, x => { clearTimeout(timer); off(); resolve(x) })
        cancel = () => { clearTimeout(timer); off() }
      })
      p.catch(() => {})
      p.cancel = cancel
      return p
    }
    return { send, on, once, session: id => make(id) }
  }
  return make(null)
}

async function startEngine(shell) {
  const profile = mkdtempSync(join(tmpdir(), 'libration-browser-check-'))
  live.dirs.add(profile)
  const fence = await startFence()
  const child = spawn(shell, [...ENGINE_FLAGS, `--proxy-server=http://127.0.0.1:${fence.port}`, `--proxy-bypass-list=${PROXY_BYPASS}`, `--user-data-dir=${profile}`, 'about:blank'],
    { env: { ...process.env, MAC_CHROMIUM_TMPDIR: tmpdir() }, stdio: ['ignore', 'ignore', 'pipe', 'pipe', 'pipe'] })
  live.children.add(child)
  let stderr = '', spawnError = null
  child.stderr.on('data', d => { stderr = (stderr + d).slice(-2000) })
  child.on('error', e => { spawnError = e })
  const cdp = pipeConnection(child)
  let version
  try { version = await cdp.send('Browser.getVersion', {}, 15000) } catch (e) {
    throw new Missing(`The engine at ${shell} did not answer on its DevTools pipe in 15 s (${spawnError ? spawnError.message : e.message}): ${stderr.trim().split('\n').slice(-3).join(' | ')}`)
  }
  say(process.stderr, `  engine started (pid ${child.pid})\n`)
  return { cdp, child, profile, fence, version: version.product, userAgent: version.userAgent }
}

/**
 * Runs before any of the page's own scripts: records elements that get a click-like or a key listener, and tells the
 * tool (through the binding WEBRTC_BINDING) every ICE server and remote candidate a page gives an RTCPeerConnection.
 * The engine's flag already keeps WebRTC from sending UDP; this is how an attempt is listed. A page can get around it.
 */
const WEBRTC_BINDING = '__lbcWebRTC'
const RECORD_LISTENERS = `(() => {
  const clicks = new WeakSet(), keys = new WeakSet()
  const clickKinds = new Set(['click', 'mousedown', 'mouseup', 'pointerdown', 'pointerup', 'touchstart', 'touchend']), keyKinds = new Set(['keydown', 'keyup', 'keypress'])
  const add = EventTarget.prototype.addEventListener
  Object.defineProperty(window, '__lbcClickables', { value: clicks })
  Object.defineProperty(window, '__lbcKeyed', { value: keys })
  EventTarget.prototype.addEventListener = function (type, ...rest) {
    if (this instanceof Element) { if (clickKinds.has(type)) clicks.add(this); if (keyKinds.has(type)) keys.add(this) }
    return add.call(this, type, ...rest)
  }
  const RTC = window.RTCPeerConnection
  if (RTC) {
    const tell = what => { try { window.${WEBRTC_BINDING}(String(what)) } catch { /* no binding */ } }
    const servers = cfg => { for (const s of (cfg && cfg.iceServers) || []) for (const u of [].concat(s.urls || s.url || [])) tell('server ' + u) }
    const candidate = line => { const f = String(line).replace(/^a=/, '').split(' '); if (f.length > 5) tell('candidate ' + f[4] + ' ' + f[5]) }
    const Wrapped = new Proxy(RTC, { construct(t, args, nt) { servers(args[0]); return Reflect.construct(t, args, nt) } })
    window.RTCPeerConnection = Wrapped
    if (window.webkitRTCPeerConnection) window.webkitRTCPeerConnection = Wrapped
    const P = RTC.prototype, setC = P.setConfiguration, addC = P.addIceCandidate, setR = P.setRemoteDescription
    P.setConfiguration = function (c) { servers(c); return setC.apply(this, arguments) }
    P.addIceCandidate = function (c) { if (c && c.candidate) candidate(c.candidate); return addC.apply(this, arguments) }
    P.setRemoteDescription = function (d) { for (const l of String((d && d.sdp) || '').split(/\\r?\\n/)) if (/^a=candidate:/.test(l)) candidate(l); return setR.apply(this, arguments) }
  }
})()`

async function openSession(engine, roots) {
  const browser = engine.cdp
  // What each run is charged with: every entry carries the time it happened.
  const log = { requests: [], connections: engine.fence.attempts, windows: [], webrtc: [], transports: [] }
  browser.on('Fetch.requestPaused', p => {
    if (requestAllowed(p.request.url, roots)) browser.send('Fetch.continueRequest', { requestId: p.requestId }).catch(() => {})
    else { log.requests.push({ at: Date.now(), url: p.request.url }); browser.send('Fetch.failRequest', { requestId: p.requestId, errorReason: 'BlockedByClient' }).catch(() => {}) }
  })
  await browser.send('Fetch.enable', { patterns: [{ urlPattern: '*' }] }) // on the browser: every target's requests
  const { targetInfos } = await browser.send('Target.getTargets')
  const pageInfo = targetInfos.find(t => t.type === 'page')
  if (!pageInfo) throw new Error('the engine has no page to drive')
  browser.on('Target.targetCreated', ({ targetInfo: t }) => {
    if (t.type !== 'page' || t.targetId === pageInfo.targetId) return
    if (t.url && t.url !== 'about:blank') log.windows.push({ at: Date.now(), url: t.url })
    browser.send('Target.closeTarget', { targetId: t.targetId }).catch(() => {})
  })
  await browser.send('Target.setDiscoverTargets', { discover: true })
  const { sessionId } = await browser.send('Target.attachToTarget', { targetId: pageInfo.targetId, flatten: true })
  const cdp = browser.session(sessionId)
  // inflight: requests that hold the page back (requestId -> { url, kind, from }). live: long-lived connections
  // (an open WebSocket, an event stream) that do not, once open (requestId -> { url, kind, from, messages }).
  // requestAt: the last time an ordinary request started or ended; liveAt: the last message on a live connection.
  const session = { cdp, browser, engine, roots, log, inflight: new Map(), live: new Map(), recent: [], requestAt: 0, liveAt: 0 }
  cdp.on('Page.windowOpen', p => log.windows.push({ at: Date.now(), url: p.url || '(no address)' }))
  cdp.on('Page.javascriptDialogOpening', p => { cdp.send('Page.handleJavaScriptDialog', { accept: p.type === 'beforeunload' }).catch(() => {}) })
  cdp.on('Runtime.bindingCalled', p => {
    if (p.name !== WEBRTC_BINDING) return
    const m = /^(server|candidate) (.*)$/.exec(p.payload)
    if (m && !webrtcLocal(m[1], m[2])) log.webrtc.push({ at: Date.now(), url: `WebRTC ${m[1] === 'server' ? 'ICE server' : 'remote candidate'} ${m[2]}` })
  })
  watchNetwork(session, cdp, sessionId)
  await cdp.send('Page.enable')
  await cdp.send('Network.enable')
  await cdp.send('Runtime.enable') // a binding's calls are told only to a session with the Runtime domain on
  await cdp.send('Runtime.addBinding', { name: WEBRTC_BINDING })
  await cdp.send('Emulation.setFocusEmulationEnabled', { enabled: true })
  await cdp.send('Page.addScriptToEvaluateOnNewDocument', { source: RECORD_LISTENERS })
  // Workers: attached as they start (paused until their Network domain is on), so that their requests are waited for.
  await cdp.send('Target.setAutoAttach', { autoAttach: true, waitForDebuggerOnStart: true, flatten: true })
  const keys = ['requests', 'connections', 'windows', 'webrtc', 'transports']
  session.mark = () => Object.fromEntries(keys.map(k => [k, log[k].length]))
  session.since = m => Object.fromEntries(keys.map(k => [k, log[k].slice(m[k])]))
  return session
}

const LIVE_TYPES = /^(text\/event-stream|application\/x-ndjson|multipart\/x-mixed-replace)\b/i

/** Counts the requests and live connections of one target (the page, or a worker it started), and adopts its workers. */
function watchNetwork(session, cdp, from) {
  const { log } = session
  const request = () => { session.requestAt = Date.now() }
  const message = id => { const c = session.live.get(id); if (c) { c.messages++; session.liveAt = Date.now() } }
  const ended = id => { if (session.inflight.delete(id)) request(); if (session.live.delete(id)) session.liveAt = Date.now() }
  cdp.on('Network.requestWillBeSent', p => {
    if (/^data:/.test(p.request.url)) return
    session.inflight.set(p.requestId, { url: p.request.url, kind: p.type === 'EventSource' ? 'event stream' : 'request', from })
    session.recent = [p.request.url, ...session.recent].slice(0, 5)
    request()
  })
  cdp.on('Network.responseReceived', p => { // an event stream, or a response of a streaming type, is live once it answers
    const r = session.inflight.get(p.requestId)
    if (!r || !(r.kind === 'event stream' || LIVE_TYPES.test(p.response.mimeType || ''))) return
    session.inflight.delete(p.requestId)
    session.live.set(p.requestId, { url: r.url, kind: r.kind === 'event stream' ? 'event stream' : `streamed ${p.response.mimeType}`, from, messages: 0 })
    request()
  })
  cdp.on('Network.dataReceived', p => message(p.requestId))
  cdp.on('Network.eventSourceMessageReceived', p => message(p.requestId))
  cdp.on('Network.loadingFinished', p => ended(p.requestId))
  cdp.on('Network.loadingFailed', p => ended(p.requestId))
  cdp.on('Network.webSocketCreated', p => { session.inflight.set(p.requestId, { url: p.url, kind: 'WebSocket handshake', from }); request() })
  cdp.on('Network.webSocketHandshakeResponseReceived', p => {
    const r = session.inflight.get(p.requestId)
    if (!r) return
    session.inflight.delete(p.requestId)
    session.live.set(p.requestId, { url: r.url, kind: 'WebSocket', from, messages: 0 })
    request()
  })
  cdp.on('Network.webSocketFrameReceived', p => message(p.requestId))
  cdp.on('Network.webSocketFrameSent', p => message(p.requestId))
  cdp.on('Network.webSocketClosed', p => ended(p.requestId))
  cdp.on('Network.webTransportCreated', p => { if (!requestAllowed(p.url, [])) log.transports.push({ at: Date.now(), url: `WebTransport ${p.url}` }) })
  cdp.on('Target.attachedToTarget', async ({ sessionId, targetInfo }) => {
    const child = session.browser.session(sessionId)
    watchNetwork(session, child, sessionId)
    try {
      await child.send('Network.enable')
      await child.send('Target.setAutoAttach', { autoAttach: true, waitForDebuggerOnStart: true, flatten: true })
    } catch { /* a target that cannot be watched still runs */ }
    child.send('Runtime.runIfWaitingForDebugger').catch(() => {})
    void targetInfo
  })
  cdp.on('Target.detachedFromTarget', ({ sessionId }) => { // a worker that ended: what it had open ends with it
    for (const map of [session.inflight, session.live]) for (const [id, r] of map) if (r.from === sessionId) { map.delete(id); request() }
  })
}

/** A WebRTC server or candidate on 127.0.0.1 or localhost is local; anything else is not. */
function webrtcLocal(kind, what) {
  if (kind === 'candidate') return LOCAL_HOSTS.has(what.split(' ')[0])
  const host = /^(?:stuns?|turns?):(\[[^\]]*\]|[^:?]*)/i.exec(what)
  return !!host && LOCAL_HOSTS.has(host[1])
}

async function evaluate(cdp, expression, ms = 30000, contextId = undefined) {
  const r = await cdp.send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true, ...(contextId ? { contextId } : {}) }, ms)
  if (r.exceptionDetails) throw new Error(`in the page: ${r.exceptionDetails.exception?.description || r.exceptionDetails.text}`.slice(0, 400))
  return r.result.value
}

/** Calls inPage(task, arg) inside the page: the in-page half of this tool. */
const page = (cdp, task, arg = null) => evaluate(cdp, `(${inPage})(${JSON.stringify(task)}, ${JSON.stringify(arg)})`)

function emulation(width, mode) {
  const phone = mode === 'phone'
  return { width, height: phone ? 640 : 800, deviceScaleFactor: 1, mobile: phone }
}

async function blank(session) {
  const loaded = session.cdp.once('Page.loadEventFired', 10000)
  try { await session.cdp.send('Page.navigate', { url: 'about:blank' }); await loaded } finally { loaded.cancel() }
}

/** Opens url at width in a fresh document and waits until it is quiet. -> notes */
async function load(session, url, width, mode) {
  const { cdp } = session
  await cdp.send('Emulation.setDeviceMetricsOverride', emulation(width, mode))
  await cdp.send('Emulation.setTouchEmulationEnabled', { enabled: mode === 'phone', maxTouchPoints: mode === 'phone' ? 5 : 1 })
  await blank(session)
  session.inflight.clear()
  session.live.clear()
  session.requestAt = session.liveAt = Date.now()
  const loaded = cdp.once('Page.loadEventFired', LOAD_TIMEOUT_MS)
  try {
    const nav = await cdp.send('Page.navigate', { url })
    if (nav.errorText) throw new Error(`could not load ${url}: ${nav.errorText}`)
    await loaded
  } finally { loaded.cancel() }
  const settled = await waitForQuiet(session)
  if (url.startsWith('http') && settled.status >= 400) throw new Error(`could not load ${url}: HTTP ${settled.status}`)
  return settled.notes
}

/**
 * After the load event: quiet means no request in flight (the page's and its workers'), every live connection has
 * delivered its first message, and for NET_QUIET_MS no request started or ended and no live connection delivered
 * anything; then the DOM quiet for DOM_QUIET_MS. All within SETTLE_CAP_MS. At the cap, a request in flight (or
 * requests that kept starting) FAILS the run as still-loading; live connections alone (silent, or still delivering)
 * do not: the page is checked as it stands then, with a note.
 */
async function waitForQuiet(session) {
  const { cdp } = session
  const t0 = Date.now(), notes = []
  const over = () => Date.now() - t0 > SETTLE_CAP_MS
  const silent = () => [...session.live.values()].filter(c => !c.messages)
  const lastActivity = () => Math.max(session.requestAt, session.liveAt)
  const stillLoading = () => new StillLoading(`still loading after ${SETTLE_CAP_MS} ms: ${session.inflight.size
    ? `in flight ${[...new Set([...session.inflight.values()].map(r => r.kind === 'request' ? r.url : `${r.url} (${r.kind})`))].slice(0, 5).join(', ')}`
    : `requests kept starting, the last ${session.recent.join(', ')}`}`)
  const describe = c => `${c.url} (${c.kind}, ${c.messages} message${c.messages === 1 ? '' : 's'})`
  let capped = null
  for (;;) {
    while (!capped && (session.inflight.size || silent().length || Date.now() - lastActivity() < NET_QUIET_MS)) {
      if (!over()) { await sleep(50); continue }
      if (session.inflight.size || Date.now() - session.requestAt < NET_QUIET_MS) throw stillLoading()
      capped = silent().length
        ? `live connection(s) had delivered nothing after ${SETTLE_CAP_MS} ms: ${silent().slice(0, 3).map(describe).join(', ')}; the page was checked as it stood then`
        : `live connection(s) kept delivering for ${SETTLE_CAP_MS} ms; the page was checked as it stood then`
    }
    const mark = lastActivity()
    const r = await page(cdp, 'settle', { quietMs: DOM_QUIET_MS, capMs: Math.min(DOM_CAP_MS, Math.max(300, SETTLE_CAP_MS - (Date.now() - t0))) })
    if (session.inflight.size === 0 && (capped || lastActivity() === mark)) {
      if (r.capped) notes.push(`the DOM kept changing for ${r.ms} ms; the page was checked as it stood then`)
      if (capped) notes.push(capped)
      if (session.live.size) notes.push(`live connection(s) open when the page was checked, not waited for beyond their first message and ${NET_QUIET_MS} ms of quiet: ${[...session.live.values()].slice(0, 5).map(describe).join(', ')}`)
      return { status: r.status, notes }
    }
    if (over()) {
      if (session.inflight.size || Date.now() - session.requestAt < NET_QUIET_MS) throw stillLoading()
      capped = capped || `live connection(s) kept delivering for ${SETTLE_CAP_MS} ms; the page was checked as it stood then`
    }
  }
}

// ---------------------------------------------------------------- the in-page half (serialized into the page)

function inPage(task, arg) {
  const NATIVE = 'a[href],area[href],button,input:not([type=hidden]),select,textarea,summary,audio[controls],video[controls]'
  const ROLES = new Set(['button', 'link', 'checkbox', 'radio', 'switch', 'tab', 'menuitem', 'menuitemcheckbox', 'menuitemradio', 'option', 'combobox', 'slider', 'spinbutton', 'treeitem', 'gridcell'])
  const COMPOSITE = '[role=tablist],[role=menu],[role=menubar],[role=listbox],[role=radiogroup],[role=grid],[role=tree],[role=treegrid],[role=toolbar]'
  const TWO_D = 'table,pre,img,picture,svg,canvas,video,map,iframe,frame,object,embed,math,[role=table],[role=grid],[role=treegrid],[role=img],[role=application]'
  if (!window.__lbcState) Object.defineProperty(window, '__lbcState', { value: { stops: new Map(), order: [] } })
  const state = window.__lbcState

  const frames = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(r, 30))))
  const endless = a => { try { return a.effect && a.effect.getComputedTiming().endTime === Infinity } catch { return false } }
  /** Endless CSS and Web animations (spinners, pulses) stop at their first frame: they are not focus indicators. */
  function freeze() { for (const a of document.getAnimations()) if (endless(a)) { a.pause(); a.currentTime = 0 } }
  /**
   * Finite animations and transitions that started since markAnimations() (the ones focus or blur started) are waited
   * for to their end, at most capMs; older finite ones at most 1 s.
   */
  const animationsDone = capMs => {
    const all = document.getAnimations().filter(a => !endless(a))
    const before = state.animBefore || new Set()
    const until = (list, ms) => Promise.race([Promise.all(list.map(a => a.finished.catch(() => null))), new Promise(r => setTimeout(r, ms))])
    return Promise.all([until(all.filter(a => !before.has(a)), capMs), until(all.filter(a => before.has(a)), 1000)])
  }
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
  /** Child indices from <html>, or null inside a shadow tree: finds the same element after a reload. */
  function nodePath(el) {
    const path = []
    for (let n = el; n !== document.documentElement; n = n.parentElement) {
      if (!n || !n.parentElement) return null
      path.unshift([...n.parentElement.children].indexOf(n))
    }
    return path
  }
  function nodeAt(path) { let n = document.documentElement; for (const i of path) { n = n && n.children[i] } return n || null }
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
  /** Points spread over each box el draws, inside the viewport: n by n per box. */
  function points(el, n) {
    const vw = document.documentElement.clientWidth, vh = document.documentElement.clientHeight
    const out = []
    for (const b of el.getClientRects()) {
      const l = Math.max(b.left, 0), t = Math.max(b.top, 0), r = Math.min(b.right, vw), bt = Math.min(b.bottom, vh)
      if (r - l < 1 || bt - t < 1) continue
      for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) out.push({ x: l + (r - l) * (i + 0.5) / n, y: t + (bt - t) * (j + 0.5) / n })
    }
    return out
  }
  /** Hit-tests (x, y) in el's root (piercing its shadow tree) and checks whether the hit belongs to el or its labels. */
  function hitAt(el, x, y) {
    const root = el.getRootNode ? el.getRootNode() : document
    return (root && typeof root.elementFromPoint === 'function' ? root : document).elementFromPoint(x, y)
  }
  function elementLabels(el) {
    const labels = el.labels
    if (!labels || typeof labels !== 'object' || typeof labels[Symbol.iterator] !== 'function') return []
    const out = []
    for (const l of labels) if (l && l.localName === 'label') out.push(l)
    return out
  }
  function hitOwns(el, hit) {
    if (!hit) return false
    if (hit === el || el.contains(hit)) return true
    for (const l of elementLabels(el)) {
      if (l === hit || (typeof l.contains === 'function' && l.contains(hit))) return true
    }
    return false
  }
  const modal = () => document.querySelector(':modal')
  const inertHere = el => !!el.closest('[inert]') || (modal() && !modal().contains(el))
  /**
   * Elements a pointer can click: [{ el, why }]; inert ones are counted, not listed. Inside a native control only an
   * element with its own handler or interactive role counts (its cursor is the control's). A label counts when its
   * control is not drawn (display: none, visibility: hidden, or visually hidden): the label is then what is clicked.
   */
  function clickables() {
    const out = []
    const rec = window.__lbcClickables
    let inert = 0
    for (const el of document.body ? document.body.querySelectorAll('*') : []) {
      if (out.length >= 5000) break
      if (el.matches(':disabled') || !visible(el)) continue
      const inNative = !el.matches(NATIVE) && !!el.parentElement && !!el.parentElement.closest(NATIVE)
      let why = null
      if (el.matches(NATIVE)) why = 'native control'
      else if (el.hasAttribute('onclick') || typeof el.onclick === 'function') why = 'onclick'
      else if (ROLES.has(el.getAttribute('role'))) why = `role=${el.getAttribute('role')}`
      else if (rec && rec.has(el)) why = 'click listener'
      else if (el.localName === 'label' && el.control && !el.control.disabled && !visible(el.control)) why = 'label of a control that is not drawn'
      else if (!inNative && getComputedStyle(el).cursor === 'pointer' && !(el.parentElement && getComputedStyle(el.parentElement).cursor === 'pointer')) why = 'cursor: pointer'
      if (!why) continue
      if (inertHere(el)) { inert++; continue }
      out.push({ el, why })
    }
    out.inert = inert
    return out
  }
  const area = r => Math.max(0, r.width) * Math.max(0, r.height)
  const overlap = (a, b) => area({ width: Math.min(a.right, b.right) - Math.max(a.left, b.left), height: Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) })
  /**
   * Whether clickable el counts as reached by the keyboard, given the elements focus reached (stops, and positions the
   * arrow keys reached in a composite): el is one of them; or holds one (a click on it bubbles to el's handler); or is
   * the one clickable inside one and fills it (90% of its box: its activation target); or is a label whose control
   * was reached; or is a radio button whose group was reached (arrow keys move within a group of radio buttons).
   * Never merely because a reached element is its ancestor.
   */
  function reachedBy(el, reached, all) {
    if (reached.some(s => s === el || el.contains(s))) return true
    for (const s of reached) {
      if (!s.contains(el)) continue
      const inside = all.filter(o => o.el !== s && s.contains(o.el))
      if (inside.length === 1 && inside[0].el === el && overlap(el.getBoundingClientRect(), s.getBoundingClientRect()) >= 0.9 * area(s.getBoundingClientRect())) return true
    }
    if (el.localName === 'label' && el.control && reached.includes(el.control)) return true
    return el.localName === 'input' && el.type === 'radio' && !!el.name && reached.some(s => s.localName === 'input' && s.type === 'radio' && s.name === el.name && s.form === el.form)
  }
  /** What a person sees of a focused control: its labels, when the control itself is visually hidden (2 px or less). */
  function face(el) {
    const r = el.getBoundingClientRect()
    if (r.width > 2 && r.height > 2) return [el]
    const labels = elementLabels(el).filter(l => visible(l))
    return labels.length ? labels : [el]
  }
  const union = els => { const rs = els.map(e => e.getBoundingClientRect()); const left = Math.min(...rs.map(r => r.left)), top = Math.min(...rs.map(r => r.top)), right = Math.max(...rs.map(r => r.right)), bottom = Math.max(...rs.map(r => r.bottom)); return { left, top, right, bottom, width: right - left, height: bottom - top } }
  /** The element the arrow keys have moved to: the focused element, or the one its aria-activedescendant names. */
  function position() {
    const a = deepActive()
    if (!a || a === document.body) return null
    const id = a.getAttribute('aria-activedescendant')
    const d = id ? a.getRootNode().getElementById(id) : null
    return d || a
  }
  const visibleFrames = () => [...document.querySelectorAll('iframe,frame')].filter(f => visible(f))

  const tasks = {
    async settle({ quietMs, capMs }) {
      const t0 = performance.now()
      const capped = await new Promise(resolve => {
        let quiet
        const done = v => { mo.disconnect(); clearTimeout(quiet); clearTimeout(cap); resolve(v) }
        const mo = new MutationObserver(() => { clearTimeout(quiet); quiet = setTimeout(() => done(false), quietMs) })
        mo.observe(document, { subtree: true, childList: true, attributes: true, characterData: true })
        quiet = setTimeout(() => done(false), quietMs)
        const cap = setTimeout(() => done(true), capMs)
      })
      await document.fonts.ready
      await frames()
      const nav = performance.getEntriesByType('navigation')[0]
      return { status: nav ? nav.responseStatus : 0, capped, ms: Math.round(performance.now() - t0) }
    },
    startWalk() {
      const s = document.createElement('style')
      s.textContent = '*{caret-color:transparent !important;scroll-behavior:auto !important}'
      document.head.append(s)
      freeze()
      if (deepActive() && deepActive() !== document.body) deepActive().blur()
      window.scrollTo(0, 0)
      state.stops.clear(); state.order.length = 0
      return frames()
    },
    markAnimations() { state.animBefore = new Set(document.getAnimations()) },
    async quiet(capMs = 1000) { freeze(); await frames(); await animationsDone(capMs); freeze(); await frames(); state.animBefore = null },
    stop() {
      const el = deepActive()
      if (!el || el === document.body || el === document.documentElement) return { atStart: true }
      let index = state.stops.get(el)
      const seenBefore = index !== undefined
      if (!seenBefore) { index = state.order.length; state.stops.set(el, index); state.order.push(el) }
      // A visually hidden control (a checkbox under a styled label) is seen, focused and hit through its labels.
      const shown = face(el)
      const r = shown.length === 1 && shown[0] === el ? el.getBoundingClientRect() : union(shown)
      const vw = document.documentElement.clientWidth, vh = document.documentElement.clientHeight
      const outside = r.right <= 0 || r.bottom <= 0 || r.left >= vw || r.top >= vh
      let obscuredBy = null, partly = null, clip = null
      if (!outside) {
        // 25 points over the visible part of each box the element draws (a wrapped link draws one per line).
        // Entirely hidden (WCAG 2.4.11 AA) when every point hits something that is not the element, its content or
        // its label; partly hidden when some do.
        const pts = shown.flatMap(e => points(e, 5))
        const hits = (pts.length ? pts : [{ x: Math.min(Math.max((r.left + r.right) / 2, 0), vw - 1), y: Math.min(Math.max((r.top + r.bottom) / 2, 0), vh - 1) }]).map(p => hitAt(el, p.x, p.y))
        const mine = hits.filter(h => hitOwns(el, h)).length
        const other = hits.find(h => !hitOwns(el, h))
        const describe = h => h ? `${cssPath(h)}  ${snippet(h).slice(0, 120)}` : 'nothing is hit there'
        if (mine === 0) obscuredBy = describe(other)
        else if (mine < hits.length) partly = { hidden: hits.length - mine, of: hits.length, by: describe(other) }
        const x0 = Math.max(0, r.left - 8), y0 = Math.max(0, r.top - 8)
        const x1 = Math.min(vw, r.right + 8), y1 = Math.min(vh, r.bottom + 8)
        if (x1 - x0 >= 1 && y1 - y0 >= 1) clip = { x: x0 + scrollX, y: y0 + scrollY, width: x1 - x0, height: y1 - y0, scale: 1 }
      }
      const scrolled = []
      let restorable = true
      for (let a = el.parentElement; a && a !== document.documentElement && a !== document.body; a = a.parentElement) {
        if (a.scrollLeft || a.scrollTop) { const path = nodePath(a); if (!path) restorable = false; else scrolled.push({ path, left: a.scrollLeft, top: a.scrollTop }) }
      }
      const cs = getComputedStyle(el)
      return {
        index, seenBefore, isFrame: el.localName === 'iframe' || el.localName === 'frame',
        tag: el.localName, selector: cssPath(el), html: snippet(el), box: box(r), scroll: { x: scrollX, y: scrollY },
        place: { scroll: { x: scrollX, y: scrollY }, scrolled, restorable },
        outsideViewport: outside, obscuredBy, partly, clip,
        outline: `${cs.outlineStyle} ${cs.outlineWidth} ${cs.outlineColor}`, boxShadow: cs.boxShadow,
      }
    },
    async unfocus({ i, capMs }) { const el = state.order[i]; tasks.markAnimations(); el.blur(); await tasks.quiet(capMs); return deepActive() !== el },
    async refocus(i) { const el = state.order[i]; el.focus({ preventScroll: true }); await frames(); return deepActive() === el },
    /** In the reloaded page: back to a stop's scroll position, then watch for script changes at its place. */
    async restore({ place, clip, capMs }) {
      window.scrollTo(place.scroll.x, place.scroll.y)
      let ok = place.restorable
      for (const s of place.scrolled) { const a = nodeAt(s.path); if (!a) { ok = false; continue } a.scrollLeft = s.left; a.scrollTop = s.top }
      await tasks.quiet(capMs)
      ok = ok && Math.abs(scrollX - place.scroll.x) < 1 && Math.abs(scrollY - place.scroll.y) < 1
        && place.scrolled.every(s => { const a = nodeAt(s.path); return a && Math.abs(a.scrollLeft - s.left) < 1 && Math.abs(a.scrollTop - s.top) < 1 })
      if (state.mo) state.mo.disconnect()
      state.moved = []
      state.mo = new MutationObserver(records => {
        for (const rec of records) {
          const t = rec.target.nodeType === 1 ? rec.target : rec.target.parentElement
          if (!t || !t.getBoundingClientRect) continue
          const b = t.getBoundingClientRect(), x = b.left + scrollX, y = b.top + scrollY
          if (x < clip.x + clip.width && x + b.width > clip.x && y < clip.y + clip.height && y + b.height > clip.y) state.moved.push(cssPath(t))
        }
      })
      state.mo.observe(document, { subtree: true, childList: true, attributes: true, characterData: true })
      return { ok }
    },
    async watched() { await frames(); if (state.mo) state.mo.disconnect(); state.mo = null; return [...new Set(state.moved || [])] },
    /**
     * After the Tab walk: the clickables Tab did not reach. One inside a composite widget (COMPOSITE) that holds a
     * stop is held back until the arrow keys have been tried there (composites: where to start); the rest are judged.
     */
    unreached() {
      const all = clickables()
      state.all = all
      state.arrowReached = []
      state.pending = []
      const comps = new Map()
      const out = { pointerOnly: [], covered: [], inert: all.inert, composites: [] }
      for (const c of all) {
        if (reachedBy(c.el, state.order, all)) continue
        const comp = c.el.closest(COMPOSITE)
        const from = comp ? state.order.findIndex(s => comp.contains(s)) : -1
        if (from >= 0) { state.pending.push(c); if (!comps.has(comp)) comps.set(comp, from); continue }
        tasks.judgeUnreached(c, out)
      }
      out.composites = [...comps].map(([comp, from]) => ({ from, selector: cssPath(comp) }))
      window.scrollTo(0, 0)
      return out
    },
    judgeUnreached({ el, why }, out) {
      // A pointer cannot reach it either when every one of nine points per box hits something else.
      el.scrollIntoView({ block: 'center', inline: 'center' })
      const pts = points(el, 3)
      const reachable = !pts.length || pts.some(p => hitOwns(el, hitAt(el, p.x, p.y)))
      const item = { selector: cssPath(el), html: snippet(el), why, box: box(el.getBoundingClientRect()) }
      if (reachable) out.pointerOnly.push(item); else out.covered.push(item)
    },
    /** Arrow keys in a composite: focus its first stop again; then each call says where the keys have moved. */
    arrowStart(i) {
      const s = state.order[i]
      state.arrowComp = s.closest(COMPOSITE)
      state.arrowSeen = []
      s.focus()
      return tasks.arrowAt()
    },
    arrowAt() {
      const p = position()
      const inside = !!p && !!state.arrowComp && state.arrowComp.contains(p)
      const isNew = inside && !state.arrowSeen.includes(p)
      if (isNew) { state.arrowSeen.push(p); state.arrowReached.push(p) }
      return { inside, isNew }
    },
    /** After the arrow walks: the held-back clickables, reached now only through what the arrow keys reached. */
    unreachedComposite() {
      const out = { pointerOnly: [], covered: [] }
      const reached = [...state.order, ...state.arrowReached]
      for (const c of state.pending) if (!reachedBy(c.el, reached, state.all)) tasks.judgeUnreached(c, out)
      window.scrollTo(0, 0)
      return { ...out, arrowReached: state.arrowReached.length }
    },
    targets() {
      const all = clickables().map(c => ({ ...c, r: c.el.getBoundingClientRect() }))
      const targetSet = new Set(all.map(t => t.el))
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
      /**
       * The boxes of a text node a person can see: not clipped away, not transparent, not visually hidden, and inside
       * the box of the block the target sits in (text moved off-screen, or out of its block, is not seen there).
       */
      function seenTextRects(node, block) {
        const owner = node.parentElement
        if (!owner || !owner.checkVisibility({ visibilityProperty: true, opacityProperty: true })) return []
        const cs = getComputedStyle(owner)
        if (parseFloat(cs.fontSize) < 1 || cs.color === 'transparent' || /^rgba\(.*,\s*0\)$/.test(cs.color)) return []
        const range = document.createRange()
        range.selectNodeContents(node)
        let rects = [...range.getClientRects()].map(r => ({ left: r.left, top: r.top, right: r.right, bottom: r.bottom })).filter(r => r.right - r.left >= 1 && r.bottom - r.top >= 1)
        for (let a = owner; a && a !== document.documentElement; a = a.parentElement) {
          const s = getComputedStyle(a)
          if ((s.clip && s.clip !== 'auto') || (s.clipPath && s.clipPath !== 'none')) return [] // the sr-only patterns
          if (s.overflowX !== 'visible' || s.overflowY !== 'visible') {
            const b = a.getBoundingClientRect()
            rects = rects.map(r => ({ left: Math.max(r.left, b.left), top: Math.max(r.top, b.top), right: Math.min(r.right, b.right), bottom: Math.min(r.bottom, b.bottom) }))
              .filter(r => r.right - r.left >= 2 && r.bottom - r.top >= 2)
          }
        }
        const k = block.getBoundingClientRect()
        return rects.filter(r => Math.min(r.right, k.right) - Math.max(r.left, k.left) >= 1 && Math.min(r.bottom, k.bottom) - Math.max(r.top, k.top) >= 1
          && r.right + scrollX > 0 && r.bottom + scrollY > 0)
      }
      const lineHeight = el => { const s = getComputedStyle(el); const lh = parseFloat(s.lineHeight); return Number.isFinite(lh) ? lh : 1.2 * parseFloat(s.fontSize) }
      /** Inline exception: an inline target whose neighbour in its block is visible non-target text on its line, and no taller than that line. */
      function inlineExcused(t) {
        if (getComputedStyle(t.el).display !== 'inline') return false
        let block = t.el.parentElement
        while (block && getComputedStyle(block).display.startsWith('inline')) block = block.parentElement
        if (!block) return false
        const items = []
        ;(function walk(n) {
          for (const c of n.childNodes) {
            if (c.nodeType === 1) { if (targetSet.has(c)) items.push({ target: c }); else walk(c) }
            else if (c.nodeType === 3 && c.data.trim()) items.push({ text: c })
          }
        })(block)
        const i = items.findIndex(x => x.target === t.el)
        if (i < 0) return false
        const mine = [...t.el.getClientRects()].filter(r => r.width > 0 && r.height > 0)
        // On the same line: the boxes overlap vertically by half, and the text ends or begins within one em of the target.
        const sameLine = (a, b, em) => Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 0.5 * Math.min(a.bottom - a.top, b.bottom - b.top)
          && Math.max(b.left - a.right, a.left - b.right, 0) <= em
        const neighbours = []
        if (i > 0) neighbours.push(items[i - 1])
        if (i + 1 < items.length) neighbours.push(items[i + 1])
        for (const n of neighbours) {
          if (!n || !n.text) continue
          const seen = seenTextRects(n.text, block)
          const line = Math.max(lineHeight(n.text.parentElement), ...seen.map(r => r.bottom - r.top))
          const em = parseFloat(getComputedStyle(n.text.parentElement).fontSize) || 16
          if (seen.some(tr => mine.some(m => sameLine(m, tr, em))) && t.r.height <= line + 0.5) return true
        }
        return false
      }
      // A target a pointer cannot reach (every one of nine points per box hits something else) is no target: it is
      // left out, as a target and as a neighbour, and listed in a note.
      const reach = new Map()
      const reachable = t => {
        if (!reach.has(t)) {
          t.el.scrollIntoView({ block: 'center', inline: 'center' })
          const pts = points(t.el, 3)
          reach.set(t, !pts.length || pts.some(p => hitOwns(t.el, hitAt(t.el, p.x, p.y))))
        }
        return reach.get(t)
      }
      const failures = [], covered = []
      for (const t of all.filter(small)) {
        if (inlineExcused(t)) continue
        const ua = uaDefault(t.el)
        if (ua && Math.abs(ua.width - t.r.width) < 0.5 && Math.abs(ua.height - t.r.height) < 0.5) continue
        if (!reachable(t)) { covered.push(cssPath(t.el)); continue }
        const c = centre(t)
        const near = all.filter(o => o !== t && !o.el.contains(t.el) && !t.el.contains(o.el))
          .filter(o => distToRect(c, o.r) < 12 || (small(o) && Math.hypot(centre(o).x - c.x, centre(o).y - c.y) < 24))
          .filter(o => reachable(o))
        if (!near.length) continue
        failures.push({
          selector: cssPath(t.el), html: snippet(t.el), why: t.why, box: box(t.r),
          detail: `${Math.round(t.r.width * 10) / 10} x ${Math.round(t.r.height * 10) / 10} CSS px; its 24 px circle meets ${near.slice(0, 3).map(o => cssPath(o.el)).join(', ')}`,
        })
      }
      window.scrollTo(0, 0)
      return { targets: all.length, failures, covered, inert: all.inert, frames: visibleFrames().map(f => ({ selector: cssPath(f), html: snippet(f) })) }
    },
    frameCount() { return visibleFrames().map(f => ({ selector: cssPath(f), html: snippet(f) })) },
    reflow() {
      const doc = document.documentElement
      const vw = doc.clientWidth
      const scrollWidth = Math.max(doc.scrollWidth, document.body ? document.body.scrollWidth : 0)
      // Regions that scroll sideways: what lies beyond their edge. Text (or a control) there must be scrolled to be
      // read: sideways-scroll. Only two-dimensional content there (TWO_D): exempted, and said so.
      const regions = [], exempted = []
      for (const el of document.body ? document.body.querySelectorAll('*') : []) {
        if (el.matches('textarea,select,input') || !['auto', 'scroll'].includes(getComputedStyle(el).overflowX)) continue
        if (el.scrollWidth <= el.clientWidth + 1 || !visible(el)) continue
        const b = el.getBoundingClientRect()
        const left = b.left + el.clientLeft, right = left + el.clientWidth
        const beyond = rs => [...rs].some(r => r.width > 0 && (r.right > right + 1 || r.left < left - 1))
        let text = null, twoD = null, other = null
        const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT)
        for (let n = walker.nextNode(); n && !text; n = walker.nextNode()) {
          if (n.nodeType === 3) {
            if (!n.data.trim() || !n.parentElement.checkVisibility({ visibilityProperty: true })) continue
            const range = document.createRange(); range.selectNodeContents(n)
            if (!beyond(range.getClientRects())) continue
            const in2d = n.parentElement.closest(TWO_D)
            if (in2d && el.contains(in2d)) twoD = twoD || in2d
            else text = n
          } else if (n.matches('img,svg,canvas,video,iframe,object,embed,button,input,select,textarea') && n.checkVisibility() && beyond([n.getBoundingClientRect()])) {
            const in2d = n.closest(TWO_D)
            if (in2d && el.contains(in2d)) twoD = twoD || in2d
            else other = other || n
          }
        }
        if (text || other) {
          const what = text ? `text "${text.data.trim().slice(0, 80)}"` : `${(other).localName} ${cssPath(other)}`
          regions.push({ selector: cssPath(el), html: snippet(el), box: box(b), detail: `scrolls sideways at ${vw} px (${el.scrollWidth} px of content in ${el.clientWidth} px); ${what} lies beyond its edge and must be scrolled to be read` })
        } else if (twoD) {
          exempted.push(`${cssPath(el)} scrolls sideways (${el.scrollWidth} px in ${el.clientWidth} px) with only two-dimensional content beyond its edge (${twoD.localName}${twoD.getAttribute('role') ? ` role=${twoD.getAttribute('role')}` : ''}): exempted under 1.4.10, judge it yourself`)
        } else {
          regions.push({ selector: cssPath(el), html: snippet(el), box: box(b), detail: `scrolls sideways at ${vw} px (${el.scrollWidth} px of content in ${el.clientWidth} px) and the tool found no text or two-dimensional content beyond its edge: not judged, so failed` })
        }
      }
      if (scrollWidth <= vw) return { viewport: vw, scrollWidth, culprits: [], regions, exempted }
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
        viewport: vw, scrollWidth, regions, exempted,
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

/** -> per pixel, whether it differs between a and b (decoded PNGs of one size). */
function differs(a, b) {
  const n = a.width * a.height, out = new Uint8Array(n)
  for (let p = 0, i = 0, j = 0; p < n; p++, i += a.bpp, j += b.bpp) {
    out[p] = Math.max(Math.abs(a.data[i] - b.data[j]), Math.abs(a.data[i + 1] - b.data[j + 1]), Math.abs(a.data[i + 2] - b.data[j + 2])) >= PIXEL_DELTA ? 1 : 0
  }
  return out
}
const count = mask => mask.reduce((s, v) => s + v, 0)

/**
 * The indicator: pixels that differ between focused and before-focus and are the same again after blur.
 * before1, before2: the place with nothing ever focused (reloaded page), twice; moved: script changes seen there meanwhile.
 */
function judgeIndicator({ before1, before2, focused, blurred, moved }) {
  const [b1, b2, f, u] = [before1, before2, focused, blurred].map(decodePng)
  if (![b2, f, u].every(x => x.width === b1.width && x.height === b1.height)) return { visible: null, method: 'not measured: the captures differ in size' }
  const self = count(differs(b1, b2))
  if (self >= MIN_CHANGED || moved.length) {
    return { visible: null, selfChange: self, method: `not measured: with nothing focused this place changes on its own (${self} px between two captures${moved.length ? `; the page's script changed ${moved.slice(0, 2).join(', ')}` : ''}), and the tool cannot pause it` }
  }
  const caused = differs(b1, f), stays = differs(b1, u)
  const causedN = count(caused)
  const blurChange = count(stays)
  if (causedN < MIN_CHANGED) {
    return { visible: false, changedPixels: causedN, blurChange, method: `focused vs before any focus, box + ${RING_MARGIN} px: focus changes ${causedN} px${blurChange >= MIN_CHANGED ? `; blur changes ${blurChange} px (a style added on blur is not a focus indicator)` : ''}` }
  }
  let indicator = 0
  for (let p = 0; p < caused.length; p++) if (caused[p] && !stays[p]) indicator++
  if (indicator >= MIN_CHANGED) return { visible: true, changedPixels: indicator, blurChange, method: `focused vs before any focus, gone again after blur, box + ${RING_MARGIN} px` }
  return { visible: null, changedPixels: causedN, blurChange, method: `not measured: focus changes ${causedN} px, but blur does not take them away (a blur handler, or a change that stays)` }
}

// ---------------------------------------------------------------- the commands, each on one loaded page

async function shots(session, target, width, mode, out, index, kept) {
  const { cdp } = session
  const m = await cdp.send('Page.getLayoutMetrics')
  const w = Math.ceil(Math.max(m.cssContentSize.width, width)), h = Math.min(Math.ceil(m.cssContentSize.height), 20000)
  const shot = await cdp.send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true, clip: { x: 0, y: 0, width: w, height: h, scale: 1 } }, 60000)
  const slug = target.replace(/^[a-z]+:\/+/i, '').replace(/[^A-Za-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(-60) || 'page'
  const file = join(out, `${String(index + 1).padStart(2, '0')}-${slug}-${width}${mode === 'phone' ? '-phone' : ''}.png`)
  const bytes = Buffer.from(shot.data, 'base64')
  writeFileSync(file, bytes)
  const notes = Math.ceil(m.cssContentSize.height) > 20000 ? [`the page is ${Math.ceil(m.cssContentSize.height)} px tall; the screenshot stops at 20000 px`] : []
  return { failures: [], notes, data: { file: kept ? file : null, kept, bytes: bytes.length, size: `${w} x ${h}` } }
}

async function axe(session, axeSource) {
  const { cdp } = session
  const options = { runOnly: { type: 'tag', values: AXE_TAGS }, rules: { 'target-size': { enabled: false } }, resultTypes: ['violations', 'incomplete'], iframes: false }
  const { frameTree } = await cdp.send('Page.getFrameTree')
  const frameList = []
  ;(function walk(node, depth) { frameList.push({ id: node.frame.id, url: node.frame.url, depth }); for (const c of node.childFrames || []) walk(c, depth + 1) })(frameTree, 0)
  const failures = [], unchecked = []
  let engine = null
  for (const fr of frameList) {
    let contextId
    try { ({ executionContextId: contextId } = await cdp.send('Page.createIsolatedWorld', { frameId: fr.id, worldName: 'browser-check-axe' })) } catch (e) { unchecked.push(`${fr.url} (${e.message})`); continue }
    let r
    try {
      // axe needs timers: a frame where they never fire (a sandbox without allow-scripts) is not checked, at once.
      try { await evaluate(cdp, 'new Promise(r => setTimeout(() => r(1), 0))', FRAME_PROBE_MS, contextId) } catch { throw new Error(`its scripts do not run (a timer did not fire in ${FRAME_PROBE_MS} ms: a sandbox without allow-scripts?)`) }
      await evaluate(cdp, `${axeSource}\n;0`, 30000, contextId)
      r = await evaluate(cdp, `axe.run(document, ${JSON.stringify(options)}).then(r => ({
        engine: r.testEngine.name + ' ' + r.testEngine.version, violations: r.violations, incomplete: r.incomplete,
      }))`, 120000, contextId)
      // Contrast axe could not judge (a cell scrolled out of its region is "partially obscured"): each such element is
      // brought into view inside its scroller and the rule run again on it. What is still incomplete stays a failure.
      const cc = r.incomplete.find(x => x.id === 'color-contrast')
      if (cc) {
        const again = await evaluate(cdp, `(async (nodes, opts) => {
          const out = []
          for (const [i, t] of nodes) {
            const el = typeof t === 'string' ? document.querySelector(t) : null
            if (!el) continue
            el.scrollIntoView({ block: 'nearest', inline: 'nearest' })
            await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))
            const x = await axe.run(el, opts)
            const own = list => (list.find(rule => rule.id === 'color-contrast') || { nodes: [] }).nodes.filter(n => n.target.length === 1 && n.target[0] === t)
            out.push({ i, violation: own(x.violations)[0] || null, incomplete: own(x.incomplete).length > 0 })
          }
          window.scrollTo(0, 0)
          return out
        })(${JSON.stringify(cc.nodes.map((n, i) => [i, n.target.length === 1 ? n.target[0] : null]).filter(([, t]) => typeof t === 'string').slice(0, RECHECK_MAX))}, ${JSON.stringify({ runOnly: { type: 'rule', values: ['color-contrast'] }, resultTypes: ['violations', 'incomplete'], iframes: false })})`, 120000, contextId)
        const settled = new Set()
        const vio = r.violations.find(x => x.id === 'color-contrast') || (() => { const x = { ...cc, nodes: [] }; r.violations.push(x); return x })()
        for (const a of again) {
          if (a.incomplete) continue
          settled.add(a.i)
          if (a.violation) vio.nodes.push(a.violation)
        }
        cc.nodes = cc.nodes.filter((_, i) => !settled.has(i))
        if (!vio.nodes.length) r.violations = r.violations.filter(x => x !== vio)
        if (!cc.nodes.length) r.incomplete = r.incomplete.filter(x => x !== cc)
      }
    } catch (e) { unchecked.push(`${fr.url} (${e.message.slice(0, 120)})`); continue }
    engine = r.engine
    const where = fr.depth ? `frame ${fr.url} >>> ` : ''
    for (const [kind, list] of [['violation', r.violations], ['incomplete', r.incomplete]]) {
      for (const rule of list) {
        for (const node of rule.nodes) {
          const why = [...(node.any || []), ...(node.all || []), ...(node.none || [])].map(c => c.message).filter(Boolean)[0] || ''
          failures.push({ rule: rule.id, kind, impact: node.impact || rule.impact, help: rule.help, selector: where + node.target.flat(Infinity).join(' '), html: node.html, detail: why.slice(0, 300) })
        }
      }
    }
  }
  if (unchecked.length) failures.push({ rule: 'frames-not-checked', selector: '', html: '', detail: `frames not checked: ${unchecked.length}: axe could not run in ${unchecked.slice(0, 3).join('; ')}` })
  return { failures, data: { engine, tags: AXE_TAGS, frames: frameList.length, off: ['target-size (the targets command owns 2.5.8)'] } }
}

function framesFailure(frames, what) {
  return frames.length ? [{ rule: 'frames-not-checked', selector: frames.map(f => f.selector).join(', '), html: frames[0].html, detail: `frames not checked: ${frames.length}: ${what} does not look inside frames` }] : []
}

async function targets(session) {
  const r = await page(session.cdp, 'targets')
  const notes = r.inert ? [`${r.inert} clickable element(s) are inert (behind a modal dialog, or [inert]) and were left out`] : []
  if (r.covered.length) notes.push(`${r.covered.length} small target(s) that a pointer cannot reach (covered at every point tried) were left out: ${r.covered.slice(0, 3).join(', ')}`)
  return { failures: [...r.failures.map(f => ({ rule: 'target-size', ...f })), ...framesFailure(r.frames, 'the target-size check')], notes, data: { targets: r.targets } }
}

async function reflow(session) {
  const r = await page(session.cdp, 'reflow')
  const failures = r.scrollWidth > r.viewport
    ? (r.culprits.length ? r.culprits : [{ selector: '(not found)', html: '', detail: 'the document overflows and no single element was found as its cause' }])
      .map(c => ({ rule: 'horizontal-overflow', ...c, detail: c.detail || `reaches ${c.reaches} px in a ${r.viewport} px viewport` }))
    : []
  for (const g of r.regions) failures.push({ rule: 'sideways-scroll', ...g })
  return { failures, notes: r.exempted, data: { viewport: r.viewport, scrollWidth: r.scrollWidth } }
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

async function keys(session, url, width, mode) {
  const { cdp } = session
  await page(cdp, 'startWalk')
  const stops = [], failures = [], notes = [], places = []
  let leftPage = 0, previous = -1, ended = null, arrowKeys = null
  const shoot = async clip => Buffer.from((await cdp.send('Page.captureScreenshot', { format: 'png', clip })).data, 'base64')
  const press = async key => {
    const code = { Tab: 9, ArrowLeft: 37, ArrowUp: 38, ArrowRight: 39, ArrowDown: 40 }[key]
    await cdp.send('Input.dispatchKeyEvent', { type: 'keyDown', key, code: key, windowsVirtualKeyCode: code })
    await cdp.send('Input.dispatchKeyEvent', { type: 'keyUp', key, code: key, windowsVirtualKeyCode: code })
  }
  for (let presses = 0; !ended; presses++) {
    if (stops.length >= MAX_STOPS || presses > MAX_STOPS + 5) { ended = 'limit'; break }
    await page(cdp, 'markAnimations')
    await press('Tab')
    await page(cdp, 'quiet', FOCUS_ANIMATION_CAP_MS)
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
    const stop = { stop: s.index + 1, selector: s.selector, html: s.html, ...(await axName(cdp, s.index)), box: s.box, scroll: s.scroll, outsideViewport: s.outsideViewport, obscuredBy: s.obscuredBy, partlyHidden: s.partly, outline: s.outline }
    if (s.clip) {
      const focused = await shoot(s.clip)
      const left = await page(cdp, 'unfocus', { i: s.index, capMs: FOCUS_ANIMATION_CAP_MS })
      const blurred = left ? await shoot(s.clip) : null
      await page(cdp, 'refocus', s.index)
      places[s.index] = { clip: s.clip, place: s.place, focused, blurred }
      if (!left) stop.indicator = { visible: null, method: 'not measured: blur() did not take focus away' }
    } else {
      stop.indicator = { visible: null, method: 'not measured: outside the viewport' }
    }
    stops.push(stop)
    previous = s.index
  }
  await cdp.send('Runtime.releaseObjectGroup', { objectGroup: 'lbc' })
  if (ended === 'limit') failures.push({ rule: 'tab-limit', selector: '', html: '', detail: `${MAX_STOPS} stops without coming back to the first: a trap or a page too long for this check` })
  const complete = ended !== 'trap' && ended !== 'limit'
  if (complete) {
    const u = await page(cdp, 'unreached')
    // In a composite widget that holds a stop, the arrow keys are tried: Right (or Left) along a row until focus no
    // longer moves to an element not seen before, then Down to the next row, the other way along it, and so on.
    let arrowPresses = 0
    for (const comp of u.composites.slice(0, MAX_COMPOSITES)) {
      let at = await page(cdp, 'arrowStart', comp.from), along = 'ArrowRight'
      walk: for (;;) {
        do {
          if (arrowPresses++ >= MAX_ARROWS) break walk
          await press(along)
          await page(cdp, 'quiet', 0)
          at = await page(cdp, 'arrowAt')
          if (!at.inside) break walk
        } while (at.isNew)
        if (arrowPresses++ >= MAX_ARROWS) break
        await press('ArrowDown')
        await page(cdp, 'quiet', 0)
        at = await page(cdp, 'arrowAt')
        if (!at.inside || !at.isNew) break
        along = along === 'ArrowRight' ? 'ArrowLeft' : 'ArrowRight'
      }
    }
    if (u.composites.length > MAX_COMPOSITES || arrowPresses > MAX_ARROWS) notes.push(`the arrow keys were tried in ${Math.min(u.composites.length, MAX_COMPOSITES)} of ${u.composites.length} composite widget(s), ${Math.min(arrowPresses, MAX_ARROWS)} presses in all; what they did not reach is judged as never reached`)
    const v = await page(cdp, 'unreachedComposite')
    arrowKeys = { composites: u.composites.map(c => c.selector), presses: arrowPresses, reached: v.arrowReached }
    for (const p of [...u.pointerOnly, ...v.pointerOnly]) failures.push({ rule: 'pointer-only', selector: p.selector, html: p.html, detail: `clickable (${p.why}) and never reached by Tab${p.selector && v.pointerOnly.includes(p) ? ', nor by the arrow keys in its composite widget' : ''}` })
    u.covered.push(...v.covered)
    if (u.covered.length) notes.push(`${u.covered.length} clickable element(s) were never reached by Tab, and a pointer cannot reach them either (covered at every point tried), so they were not judged: ${u.covered.slice(0, 3).map(c => c.selector).join(', ')}`)
    if (u.inert) notes.push(`${u.inert} clickable element(s) are inert (behind a modal dialog, or [inert]) and were left out`)
  }
  failures.push(...framesFailure(await page(cdp, 'frameCount'), 'the keyboard walk'))

  // The look of each stop's place before anything was focused: the page loaded again, scrolled to each place.
  const toMeasure = stops.filter(st => places[st.stop - 1] && !st.indicator)
  if (toMeasure.length) {
    notes.push(...await load(session, url, width, mode))
    await page(cdp, 'startWalk')
    for (const st of toMeasure) {
      const p = places[st.stop - 1]
      const back = await page(cdp, 'restore', { place: p.place, clip: p.clip, capMs: FOCUS_ANIMATION_CAP_MS })
      if (!back.ok) { st.indicator = { visible: null, method: 'not measured: the reloaded page could not be scrolled back to where this stop was focused' }; continue }
      const before1 = await shoot(p.clip)
      await sleep(120)
      await page(cdp, 'quiet', FOCUS_ANIMATION_CAP_MS)
      const before2 = await shoot(p.clip)
      const moved = await page(cdp, 'watched')
      st.indicator = judgeIndicator({ before1, before2, focused: p.focused, blurred: p.blurred, moved })
    }
  }
  for (const st of stops) {
    const f = (rule, detail) => failures.push({ rule, selector: st.selector, html: st.html, detail: `stop ${st.stop}${st.name ? ` "${st.name}"` : ''}: ${detail}` })
    if (st.outsideViewport) f('focus-offscreen', `box ${JSON.stringify(st.box)} is outside the viewport after the engine scrolled to it`)
    else if (st.indicator.visible === null) f('focus-indicator-unmeasured', st.indicator.method)
    else if (!st.indicator.visible) f('focus-not-visible', `${st.indicator.method} (outline: ${st.outline})`)
    if (st.obscuredBy) f('focus-obscured', `entirely hidden: at all 25 points of every box it draws the engine hits something else, first ${st.obscuredBy}`)
    else if (st.partlyHidden) notes.push(`stop ${st.stop} ${st.selector}: partly hidden (${st.partlyHidden.hidden} of ${st.partlyHidden.of} points hit ${st.partlyHidden.by.slice(0, 80)}); WCAG 2.4.11 AA fails only an entirely hidden one, 2.4.12 AAA fails this`)
  }
  return { failures, notes, data: { ended, stops, pointerOnlyChecked: complete ? true : 'no: the walk did not finish', arrowKeys } }
}

// ---------------------------------------------------------------- running a command over targets and widths

async function runOne(session, command, target, url, width, ctx, index) {
  const mode = command === 'reflow' ? 'desktop' : width < PHONE_BELOW ? 'phone' : 'desktop'
  const result = { target, command, width, mode, ran: false, failures: [], notes: [] }
  const mark = session.mark(), t0 = Date.now()
  try {
    result.notes.push(...await load(session, url, width, mode))
    let r
    if (command === 'shots') r = await shots(session, target, width, mode, ctx.out, index, ctx.kept !== false)
    else if (command === 'axe') r = await axe(session, ctx.axeSource)
    else if (command === 'targets') r = await targets(session)
    else if (command === 'keys') r = await keys(session, url, width, mode)
    else if (command === 'reflow') r = await reflow(session)
    result.ran = true
    result.failures = r.failures
    result.notes.push(...(r.notes || []))
    result.data = r.data
  } catch (e) {
    result.error = e.message
    result.failures = [{ rule: e.rule || 'did-not-run', selector: '', html: '', detail: e.message }]
  }
  // Leave the page, so that what it sends as it unloads is charged to this run, then list what the fence refused.
  try { await blank(session); await sleep(100) } catch { /* the next load says so */ }
  const seen = session.since(mark)
  const uniq = list => [...new Set(list.map(a => a.url))]
  for (const u of uniq(seen.requests)) result.failures.push({ rule: 'non-local-request', via: 'request', url: u, selector: '', html: '', detail: `${u}: failed by the tool (not 127.0.0.1 or localhost, or a file outside the roots); the page was judged without it` })
  for (const u of uniq(seen.connections)) result.failures.push({ rule: 'non-local-request', via: 'connection', url: u, selector: '', html: '', detail: `${u}: refused by the tool's proxy (a WebSocket, a new window or another connection to a host that is not local); the page was judged without it` })
  for (const u of uniq(seen.webrtc)) result.failures.push({ rule: 'non-local-request', via: 'webrtc', url: u, selector: '', html: '', detail: `${u}: given to an RTCPeerConnection; the engine sends no UDP (its WebRTC flag) and the page was judged without it` })
  for (const u of uniq(seen.transports)) result.failures.push({ rule: 'non-local-request', via: 'webtransport', url: u, selector: '', html: '', detail: `${u}: opened by the page, kept from the network by the tool's proxy; the page was judged without it` })
  for (const u of uniq(seen.windows)) result.failures.push({ rule: 'new-window', url: u, selector: '', html: '', detail: `the page opened a new window (${u}); the tool closed it and did not check it` })
  result.ms = Date.now() - t0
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

function header(command, engine, widths, targetList, out) {
  return {
    report: `tools/browser_check.mjs ${command}`,
    engine: engine.version,
    is_not: IS_NOT,
    widths,
    targets: targetList.map(t => t.raw),
    phone_below: PHONE_BELOW,
    reflow_width: REFLOW_WIDTH,
    screenshots: out,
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
  if (h.screenshots) lines.push(`  screenshots: ${h.screenshots}`)
  for (const r of h.results) {
    const where = `${r.command} ${r.width}${r.mode === 'phone' ? ' phone' : ''} ${r.target}`
    const extra = r.command === 'shots' && r.data ? `  ${r.data.file || '(not kept: give --out DIR to keep screenshots)'}` : r.command === 'keys' && r.data ? `  (${r.data.stops.length} stops; ${r.data.ended})` : ''
    lines.push(`${r.failures.length ? 'FAIL' : 'pass'} ${where}${extra}`)
    for (const f of r.failures.slice(0, 25)) {
      lines.push(`     ${f.rule}${f.kind === 'incomplete' ? ' (incomplete)' : ''}  ${f.selector ? `${f.selector}  ` : ''}${f.detail || ''}`)
      if (f.html) lines.push(`       ${f.html.replace(/\s+/g, ' ').slice(0, 160)}`)
    }
    if (r.failures.length > 25) lines.push(`     ... ${r.failures.length - 25} more in the report`)
    for (const n of r.notes || []) lines.push(`     note: ${n}`)
  }
  lines.push('what this result cannot tell you:')
  for (const c of h.cannot_tell) lines.push(`  - ${c}`)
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
const ROTA_STYLE = '.tw{overflow-x:auto;border:1px solid #333}.tw:focus-visible{outline:3px solid #0645ad;outline-offset:2px}table{border-collapse:collapse}th,td{white-space:nowrap;padding:6px 10px;border:1px solid #999;text-align:left}caption{text-align:left;font-weight:bold;padding:6px 10px}'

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
    check: runs => [runs.every(r => r.failures.filter(f => f.rule === 'target-size').length === 3), `icons-srlabel: all three links fail, the first too, though hidden text precedes it (found ${runs.map(r => r.failures.filter(f => f.rule === 'target-size').length).join(', ')})`],
  },
  // F3: a label before a row of touching links is not a sentence around each of them.
  rating: {
    expect: ['targets:target-size'], commands: ['targets'],
    html: fixture('Rating row', `<p class="stars">Rate this: <a href="#1" aria-label="1 star">&#9733;</a><a href="#2" aria-label="2 stars">&#9733;</a><a href="#3" aria-label="3 stars">&#9733;</a></p>`,
      'a{text-decoration:none}.stars a{font-size:12px}'),
    check: runs => [runs.every(r => r.failures.filter(f => f.rule === 'target-size').map(f => f.selector).join() === 'html > body > main > p > a:nth-of-type(2),html > body > main > p > a:nth-of-type(3)'), 'rating: the second and third stars fail; the first, next to the visible label on its line, is excused (the stated limit)'],
  },
  // F4: content that arrives after the load event, from a slow local API, is what gets checked.
  'late-data': {
    expect: ['axe:color-contrast', 'axe:image-alt'], commands: ['axe'],
    html: fixture('Data arrives late', `<div id="slot">Loading</div><script>fetch('/slow-api?ms=1500').then(r => r.json()).then(() => {
      document.getElementById('slot').innerHTML = '<p style="color:#aaa">Your report was received.</p><img src="${SQUARE.replaceAll("'", '%27')}" width="40" height="40">' })</script>`),
  },
  // F4: a request that never ends fails the run as still loading, naming it.
  'never-idle': {
    expect: ['axe:still-loading'], commands: ['axe'], widths: [1280],
    html: fixture('Never idle', `<p>Waiting for an answer that never comes.</p><script>fetch('/hang').catch(() => {})</script>`),
    check: runs => [runs.every(r => r.failures.some(f => f.rule === 'still-loading' && /\/hang/.test(f.detail) && /still loading after \d+ ms/.test(f.detail))), 'never-idle: the failure says "still loading after N ms" and names /hang'],
  },
  // F5: axe runs inside a same-origin frame.
  frame: {
    // keys: Tab focuses the frame, and nothing shows it (focus-not-visible); its inside is not walked (frames-not-checked).
    expect: ['axe:color-contrast', 'axe:image-alt', 'targets:frames-not-checked', 'keys:frames-not-checked', 'keys:focus-not-visible'], commands: ['axe', 'targets', 'keys'], widths: [1280],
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
    expect: [], commands: ['keys', 'targets'],
    html: fixture('Scripted modal', `<p><a href="#x">Background link one</a></p><p><a href="#y">Background link two</a></p>
      <div class="ov"></div><div class="dlg" role="dialog" aria-modal="true" aria-labelledby="dt"><h2 id="dt">Confirm</h2><button type="button" id="c1">Cancel</button> <button type="button" id="c2">Confirm</button></div>
      <script>const items = [document.getElementById('c1'), document.getElementById('c2')]
      document.addEventListener('keydown', e => { if (e.key !== 'Tab') return; e.preventDefault(); const i = items.indexOf(document.activeElement); items[i < 0 ? 0 : (i + (e.shiftKey ? -1 : 1) + items.length) % items.length].focus() })
      items[0].focus()</script>`,
      '.ov{position:fixed;inset:0;background:rgba(0,0,0,.6)}.dlg{position:fixed;top:80px;left:16px;right:16px;background:#fff;padding:16px;border:1px solid #333}'),
    check: runs => [runs.every(r => (r.notes || []).some(n => /a pointer cannot reach/.test(n))), 'modal-covered: the covered background is left out of pointer-only and target-size and printed as a note, not passed in silence'],
  },
  // F18: a control partly under a fixed footer is not "entirely hidden" (WCAG 2.4.11 AA): a note, not a failure.
  'partly-covered': {
    expect: [], commands: ['keys'],
    html: fixture('Partly covered', `<p><a href="#a">Top link</a></p>${FILLER}<button id="wide" type="button">Wide button at the end</button><div class="bar">Help line</div>`,
      '.bar{position:fixed;left:0;right:0;bottom:0;height:70px;background:#222;color:#fff;padding:8px;box-sizing:border-box}#wide{display:block;width:280px;height:64px;margin:0;border:2px solid #333;background:#fff}#wide:focus{outline:3px solid #0645ad}'),
    check: runs => [runs.some(r => (r.notes || []).some(n => /partly hidden/.test(n))), 'partly-covered: the partly hidden control is printed as a note'],
  },

  // Round two's check, G1: a clickable inside a stop is reached only when it is the stop's own activation target.
  'inner-dismiss': {
    expect: ['keys:pointer-only'], commands: ['keys'], widths: [1280],
    html: fixture('Link with a dismiss control', `<p><a href="#top">Back to top</a></p><a class="card" href="#item">Broken light in Hall B <span class="x" onclick="event.preventDefault();this.parentElement.remove()">Dismiss</span></a>`,
      '.card{display:block;border:1px solid #333;padding:12px;max-width:320px}.x{display:inline-block;padding:12px;margin-left:8px;border:1px solid #333;cursor:pointer}'),
    check: runs => [runs.every(r => r.failures.filter(f => f.rule === 'pointer-only').map(f => f.html).join().includes('Dismiss')), 'inner-dismiss: the Dismiss span inside a link is pointer-only (the link does not operate it)'],
  },
  'inner-save': {
    expect: ['keys:pointer-only'], commands: ['keys'], widths: [1280],
    html: fixture('Card with a save control', `<p><a href="#top">Back to top</a></p><div class="card" role="button" tabindex="0" onclick="location.hash='open'" onkeydown="if(event.key==='Enter'||event.key===' '){event.preventDefault();location.hash='open'}">
      <h2>Broken light in Hall B</h2><p>Reported this morning.</p><span class="fav" onclick="event.stopPropagation();this.textContent='Saved'">Save for later</span></div>`,
      '.card{border:1px solid #333;padding:12px;max-width:320px;cursor:pointer}.card:focus{outline:3px solid #0645ad}.fav{display:inline-block;padding:12px;border:1px solid #333}'),
    check: runs => [runs.every(r => r.failures.filter(f => f.rule === 'pointer-only').map(f => f.html).join().includes('Save for later')), 'inner-save: the save control inside a role=button card with a key handler is pointer-only'],
  },
  'toolbar-dead': {
    expect: ['keys:pointer-only'], commands: ['keys'], widths: [1280],
    html: fixture('Toolbar with dead items', `<p><a href="#top">Back to top</a></p><div role="toolbar" aria-label="Format" class="tb"><button type="button">Bold</button>${['Italic', 'Underline', 'Strike'].map(w => `<div class="chip" onclick="this.textContent='On'">${w}</div>`).join('')}</div>`,
      '.tb{border:1px solid #333;padding:4px}.chip{display:inline-block;cursor:pointer;padding:12px;margin:2px;border:1px solid #333}'),
    check: runs => [runs.every(r => r.failures.filter(f => f.rule === 'pointer-only').length === 3), `toolbar-dead: the three items no arrow key reaches are pointer-only (found ${runs.map(r => r.failures.filter(f => f.rule === 'pointer-only').length).join(', ')})`],
  },
  'group-chips': {
    expect: ['keys:pointer-only'], commands: ['keys'], widths: [1280],
    html: fixture('Filters in a focusable group', `<p><a href="#top">Back to top</a></p><div role="group" tabindex="0" aria-label="Filters" class="grp">${[1, 2, 3].map(n => `<div class="chip" onclick="this.textContent='Picked'">Filter ${n}</div>`).join('')}</div>`,
      '.grp{border:1px solid #333;padding:4px}.grp:focus{outline:3px solid #0645ad}.chip{display:inline-block;cursor:pointer;padding:12px;margin:2px;border:1px solid #333}'),
    check: runs => [runs.every(r => r.failures.filter(f => f.rule === 'pointer-only').length === 3), 'group-chips: three chips inside a focusable group are pointer-only'],
  },
  'toolbar-roving': {
    expect: [], commands: ['keys'], widths: [1280],
    html: fixture('A toolbar with roving focus', `<p><a href="#top">Back to top</a></p><div role="toolbar" aria-label="Format" id="tb"><button type="button" tabindex="0">Bold</button><button type="button" tabindex="-1">Italic</button><button type="button" tabindex="-1">Underline</button></div>
      <script>const tb = document.getElementById('tb'), items = [...tb.querySelectorAll('button')]
      tb.addEventListener('keydown', e => { const i = items.indexOf(document.activeElement); if (i < 0) return; let j = null
        if (e.key === 'ArrowRight') j = (i + 1) % items.length; else if (e.key === 'ArrowLeft') j = (i - 1 + items.length) % items.length; else if (e.key === 'Home') j = 0; else if (e.key === 'End') j = items.length - 1
        if (j === null) return; e.preventDefault(); items[i].tabIndex = -1; items[j].tabIndex = 0; items[j].focus() })
      items.forEach(b => b.addEventListener('click', () => b.setAttribute('aria-pressed', String(b.getAttribute('aria-pressed') !== 'true'))))</script>`,
      '#tb{border:1px solid #333;padding:4px}#tb button{margin:2px;border:1px solid #333;background:#fff;color:#1a1a1a}#tb button:focus{outline:3px solid #0645ad}'),
  },
  listbox: {
    expect: [], commands: ['keys'], widths: [1280],
    html: fixture('A listbox', `<p id="lbl">Pick a building</p><ul role="listbox" tabindex="0" aria-labelledby="lbl" aria-activedescendant="o1" id="lb">${['Hall A', 'Hall B', 'Library'].map((w, i) => `<li role="option" id="o${i + 1}" aria-selected="${i === 0}"${i === 0 ? ' class="on"' : ''}>${w}</li>`).join('')}</ul>
      <script>const lb = document.getElementById('lb'), opts = [...lb.querySelectorAll('[role=option]')]
      const pick = o => { opts.forEach(x => { x.classList.toggle('on', x === o); x.setAttribute('aria-selected', String(x === o)) }); lb.setAttribute('aria-activedescendant', o.id) }
      lb.addEventListener('keydown', e => { const i = opts.findIndex(o => o.id === lb.getAttribute('aria-activedescendant'))
        if (e.key === 'ArrowDown' && i < opts.length - 1) { e.preventDefault(); pick(opts[i + 1]) } else if (e.key === 'ArrowUp' && i > 0) { e.preventDefault(); pick(opts[i - 1]) } })
      opts.forEach(o => o.addEventListener('click', () => pick(o)))</script>`,
      '#lb{list-style:none;margin:0;padding:4px;border:1px solid #333;max-width:240px}#lb:focus{outline:3px solid #0645ad}#lb li{padding:6px 8px;cursor:pointer}#lb li.on{background:#0645ad;color:#fff}'),
  },
  // G2: a label whose control the keyboard cannot reach is a pointer-only target, whatever its cursor.
  'switch-hidden': {
    expect: ['keys:pointer-only'], commands: ['keys'], widths: [1280],
    html: fixture('A switch with a hidden checkbox', '<p><a href="#top">Back to top</a></p><p><input type="checkbox" id="c" class="hid"><label for="c" class="toggle">Text me updates on this report</label></p>',
      '.hid{display:none}.toggle{display:inline-block;padding:12px 16px 12px 56px;position:relative}.toggle::before{content:"";position:absolute;left:8px;top:12px;width:36px;height:20px;border-radius:10px;background:#767676}#c:checked+.toggle::before{background:#0645ad}'),
    check: runs => [runs.every(r => r.failures.some(f => f.rule === 'pointer-only' && /<label/.test(f.html))), 'switch-hidden: the label of a display:none checkbox is pointer-only'],
  },
  'switch-unfocusable': {
    expect: ['keys:pointer-only'], commands: ['keys'], widths: [1280],
    html: fixture('A switch out of the tab order', '<p><a href="#top">Back to top</a></p><p><input type="checkbox" id="c" class="sr" tabindex="-1"><label for="c" class="toggle">Text me updates on this report</label></p>',
      '.sr{position:absolute;width:1px;height:1px;margin:-1px;padding:0;border:0;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}.toggle{display:inline-block;padding:12px 16px 12px 56px;position:relative;cursor:pointer}'),
    check: runs => [runs.every(r => r.failures.some(f => f.rule === 'pointer-only' && /<label/.test(f.html))), 'switch-unfocusable: the label of a checkbox outside the tab order is pointer-only, cursor: pointer or not'],
  },
  'switch-ok': {
    expect: [], commands: ['keys', 'targets'],
    html: fixture('A switch with a visually hidden checkbox', '<p><a href="#top">Back to top</a></p><p><input type="checkbox" role="switch" id="c" class="sr"><label for="c" class="toggle">Text me updates on this report</label></p>',
      '.sr{position:absolute;width:1px;height:1px;margin:-1px;padding:0;border:0;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}.toggle{display:inline-block;padding:12px 16px 12px 56px;position:relative;cursor:pointer}.toggle::before{content:"";position:absolute;left:8px;top:12px;width:36px;height:20px;border-radius:10px;background:#767676}#c:checked+.toggle::before{background:#0645ad}#c:focus-visible+.toggle{outline:3px solid #0645ad;outline-offset:2px}'),
  },
  // G3: WebRTC and WebTransport toward another host: nothing arrives, and the attempt is listed and fails the run.
  'udp-leak': {
    expect: ['axe:non-local-request'], commands: ['axe'], widths: [1280],
    html: fixture('Reaching out by UDP', `<p id="r">results:</p><script>const log = s => { document.getElementById('r').textContent += ' ' + s }
      try { const pc = new RTCPeerConnection({ iceServers: [{ urls: 'stun:[::1]:{{UDP}}' }, { urls: 'turn:[::1]:{{UDP}}?transport=udp', username: 'u', credential: 'p' }] })
        pc.createDataChannel('x'); pc.onicecandidate = e => log(e.candidate ? 'cand:' + e.candidate.type : 'done'); pc.createOffer().then(o => pc.setLocalDescription(o)).catch(e => log('err ' + e.message)) } catch (e) { log('rtc-throw') }
      try { const wt = new WebTransport('https://[::1]:{{UDP}}/wt'); wt.ready.then(() => log('wt-ready'), () => log('wt-err')) } catch (e) { log('wt-throw') }</script>`),
    check: (runs, env) => {
      const via = v => runs.every(r => r.failures.some(f => f.rule === 'non-local-request' && f.via === v && (f.url || '').includes(`[::1]:${env.udpPort}`)))
      return [via('webrtc') && via('webtransport') && env.udpLog.length === 0, `udp-leak: the WebRTC servers (${via('webrtc') ? 'listed' : 'NOT listed'}) and the WebTransport (${via('webtransport') ? 'listed' : 'NOT listed'}) fail the run; the UDP listener on [::1] saw ${env.udpLog.length ? env.udpLog.slice(0, 3).join(', ') : 'nothing'}`]
    },
  },
  // G4: data pushed late on a local WebSocket, or fetched late by a worker, is waited for.
  'ws-late': {
    expect: ['axe:color-contrast', 'axe:image-alt'], commands: ['axe'], widths: [1280],
    html: fixture('Data pushed on a socket', `<div id="slot">Loading</div><script>const ws = new WebSocket(location.origin.replace('http', 'ws') + '/push?ms=1500'); ws.onmessage = () => { document.getElementById('slot').innerHTML = '<p style="color:#aaa">Your report was received.</p><img src="${SQUARE.replaceAll("'", '%27')}" width="40" height="40">' }</script>`),
  },
  'worker-late': {
    expect: ['axe:color-contrast', 'axe:image-alt'], commands: ['axe'], widths: [1280],
    html: fixture('Data from a data worker', `<div id="slot">Loading</div><script>const src = "fetch('{{L}}/slow-api?ms=1500').then(r => r.json()).then(j => postMessage(j))"
      new Worker('data:text/javascript,' + encodeURIComponent(src)).onmessage = () => { document.getElementById('slot').innerHTML = '<p style="color:#aaa">Your report was received.</p><img src="${SQUARE.replaceAll("'", '%27')}" width="40" height="40">' }</script>`),
  },
  // G5: a correct page with a worker, a blob worker or an event stream can be judged.
  'ok-worker': {
    expect: [], commands: ['axe', 'keys'], widths: [1280],
    html: fixture('Sort reports', '<p>Reports, sorted on this device: <span id="out">sorting</span></p><script>const w = new Worker(\'/ok-worker.js\'); w.onmessage = e => { document.getElementById(\'out\').textContent = e.data.join(\', \') }; w.postMessage([3, 1, 2])</script>'),
  },
  'worker-blob': {
    expect: ['axe:color-contrast', 'axe:image-alt'], commands: ['axe'], widths: [1280],
    html: fixture('Data from a blob worker', `<div id="slot">Loading</div><script>const src = "fetch(location.origin + '/slow-api?ms=1500').then(r => r.json()).then(j => postMessage(j))"
      new Worker(URL.createObjectURL(new Blob([src], { type: 'text/javascript' }))).onmessage = () => { document.getElementById('slot').innerHTML = '<p style="color:#aaa">Your report was received.</p><img src="${SQUARE.replaceAll("'", '%27')}" width="40" height="40">' }</script>`),
  },
  'event-stream': {
    expect: [], commands: ['axe'], widths: [1280],
    html: fixture('Live status', '<p>Status: <span id="s" aria-live="polite">waiting</span></p><script>const es = new EventSource(\'/sse\'); es.onmessage = () => { document.getElementById(\'s\').textContent = \'connected\' }</script>'),
    check: runs => [runs.every(r => (r.notes || []).some(n => /live connection/.test(n) && /\/sse/.test(n))), 'event-stream: the open event stream is printed as a live connection'],
  },
  // G6: a correct wide table in a labelled scroll region passes; low contrast in its scrolled-out cells fails.
  'table-ok': {
    expect: [], commands: ['axe', 'reflow'],
    html: fixture('Facilities rota', `<p>Who answers reports each day this week.</p>${ROTA('')}<p>Call the desk on 555-0100 at any time.</p>`, ROTA_STYLE),
  },
  'table-faint': {
    expect: ['axe:color-contrast'], commands: ['axe'],
    html: fixture('Faint rota', `<p>Who answers reports each day this week.</p>${ROTA(' class="faint"')}`, ROTA_STYLE + '.faint{color:#aaa}'),
    check: runs => [runs.every(r => { const f = r.failures.filter(x => x.rule === 'color-contrast'); return f.length >= 3 && f.every(x => x.kind === 'violation') }), `table-faint: the faint cells fail as violations at every width, those scrolled out of view too (found ${runs.map(r => r.failures.filter(x => x.rule === 'color-contrast').map(x => x.kind[0]).join('')).join(', ')})`],
  },
  // G7: text moved off-screen is not visible text for the Inline exception.
  'offleft-each': {
    expect: ['targets:target-size'], commands: ['targets'],
    html: fixture('Icons with off-screen words', `<p class="ico">${[1, 2, 3].map(n => `<a href="#n${n}" aria-label="Network ${n}"><svg width="12" height="12" aria-hidden="true"><rect width="12" height="12" fill="#333"/></svg></a><span class="offleft"> or </span>`).join('')}</p>`,
      '.offleft{position:absolute;left:-10000px}.ico svg{vertical-align:middle}'),
    check: runs => [runs.every(r => r.failures.filter(f => f.rule === 'target-size').length === 3), `offleft-each: all three icon links fail (found ${runs.map(r => r.failures.filter(f => f.rule === 'target-size').length).join(', ')})`],
  },
  'offleft-label': {
    expect: ['targets:target-size'], commands: ['targets'],
    html: fixture('Rating with an off-screen label', '<p class="stars"><span class="offleft">Rate this:</span><a href="#1" aria-label="1 star">&#9733;</a><a href="#2" aria-label="2 stars">&#9733;</a><a href="#3" aria-label="3 stars">&#9733;</a></p>',
      'a{text-decoration:none}.stars a{font-size:12px}.offleft{position:absolute;left:-10000px}'),
    check: runs => [runs.every(r => r.failures.filter(f => f.rule === 'target-size').length === 3), `offleft-label: all three stars fail, the first too (found ${runs.map(r => r.failures.filter(f => f.rule === 'target-size').length).join(', ')})`],
  },
  // G8: the indicator is judged when the animation or transition focus starts has ended.
  'ring-fades': {
    expect: ['keys:focus-not-visible'], commands: ['keys'], widths: [1280],
    html: fixture('A ring that fades away', '<p><button id="fade" type="button">Ring fades out after focus</button></p>',
      '#fade{border:1px solid #333;background:#fff;color:#1a1a1a}#fade:focus{outline:none;animation:ringfade 2.5s linear forwards}@keyframes ringfade{from{box-shadow:0 0 0 4px #0645ad}to{box-shadow:0 0 0 4px rgba(6,69,173,0)}}'),
  },
  'ring-transitions': {
    expect: [], commands: ['keys'], widths: [1280],
    html: fixture('Rings with transitions', ['quick', 'mid', 'slow'].map(id => `<p><button id="${id}" type="button">Ring with a ${id} transition</button></p>`).join(''),
      'button{border:1px solid #333;background:#fff;color:#1a1a1a}#quick{transition:box-shadow .15s}#mid{transition:box-shadow .6s}#slow{transition:box-shadow 1.6s ease-in-out}button:focus{outline:none;box-shadow:0 0 0 4px #0645ad}'),
  },
  // G9: claims the round-two cures added.
  'focus-offscreen': {
    expect: ['keys:focus-offscreen'], commands: ['keys'], widths: [1280],
    html: fixture('A skip link that stays off-screen', '<p><a class="skip" href="#end">Skip to the end</a></p><p><a href="#top">Back to top</a></p>', '.skip{position:absolute;left:-10000px}'),
  },
  'ua-checkboxes': {
    expect: [], commands: ['targets'],
    html: fixture('Unstyled checkboxes', '<p><input type="checkbox" class="ua" aria-label="Morning"><input type="checkbox" class="ua" aria-label="Evening"></p>', '.ua{all:revert}'),
  },
  // The 205 stops are kept off-screen (focus-offscreen each), so that the walk need not capture an indicator 200 times.
  'tab-limit': {
    expect: ['keys:tab-limit', 'keys:focus-offscreen'], commands: ['keys'], widths: [1280],
    html: fixture('Too many stops', `<p class="far">${Array.from({ length: 205 }, (_, n) => `<a href="#s${n}">${n + 1}</a>`).join(' ')}</p>`, '.far{position:fixed;left:-10000px;top:0;width:400px}'),
  },
  // G11: a sandboxed frame without scripts fails at once, not after the axe timeout.
  'frame-sandboxed': {
    expect: ['axe:frames-not-checked'], commands: ['axe'], widths: [1280],
    html: fixture('A sandboxed frame', '<iframe title="Inner" sandbox src="/frame-inner" width="300" height="200"></iframe>'),
    check: runs => [runs.every(r => r.ms < 20000), `frame-sandboxed: fails within 20 s (took ${runs.map(r => r.ms).join(', ')} ms)`],
  },
}
function ROTA(lastCell) {
  const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
  const names = ['Avery Example', 'Blake Sample', 'Casey Demo', 'Drew Placeholder', 'Emery Test']
  const rows = ['Morning', 'Afternoon', 'Night'].map((shift, r) => `<tr><th scope="row">${shift}</th>${names.map((n, d) => `<td${d === 4 ? lastCell : ''}>${n}<br>555-01${10 + r * 5 + d}</td>`).join('')}</tr>`).join('')
  return `<div class="tw" tabindex="0" role="region" aria-labelledby="cap"><table><caption id="cap">Facilities rota, week of 23 November</caption><thead><tr><th scope="col">Shift</th>${days.map(d => `<th scope="col">${d}</th>`).join('')}</tr></thead><tbody>${rows}</tbody></table></div>`
}
const SUBPAGES = {
  'frame-inner': `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Inner</title><style>body{font:16px/1.5 sans-serif;margin:0;padding:16px;background:#fff;color:#1a1a1a}</style></head><body><p style="color:#aaa">Faint text in a frame.</p><img src="${SQUARE}" width="40" height="40"></body></html>`,
}
const SCRIPTS = { 'ok-worker.js': 'onmessage = e => postMessage(e.data.slice().sort((a, b) => a - b))' }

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

  // G9 (M17): SIGTERM and SIGHUP end the engine and remove its profile, as SIGINT does.
  for (const sig of ['SIGTERM', 'SIGHUP']) {
    const t = fresh(`child-${sig}`)
    let sentSig = false
    const c = await runChild(['check', `${base}/clean`, '--widths', '1280'], {
      env: { TMPDIR: t + sep },
      onStderr: (err, child) => { if (!sentSig && /^ {2}(pass|FAIL) /m.test(err)) { sentSig = true; child.kill(sig) } },
    })
    await sleep(300)
    lines.push([sentSig && c.code === 130 && leftIn(t).length === 0 && c.enginePid !== null && gone(c.enginePid), `${sig} during a check: exit 130, engine gone, nothing left (exit ${c.code ?? c.signal}; engine ${c.enginePid ?? 'not printed'}; left ${leftIn(t).join(', ') || 'nothing'})`])
  }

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

async function selfTest(engineShell, axeSource, only = null) {
  const checks = selfTestGuards()
  const selfTmp = mkdtempSync(join(tmpdir(), 'libration-browser-selftest-'))
  if (live.dirs) live.dirs.add(selfTmp)
  const otherHostLog = [], udpLog = []
  const other = createServer((req, res) => { otherHostLog.push(`${req.method} ${req.url}`); res.writeHead(200, { 'content-type': 'text/html' }).end('<h1>OTHER HOST REACHED</h1>') })
  other.on('connection', () => otherHostLog.push('TCP connection'))
  other.on('upgrade', (req, sock) => { otherHostLog.push(`UPGRADE ${req.url}`); sock.destroy() })
  const hanging = new Set()
  const server = createServer((req, res) => {
    const u = new URL(req.url, 'http://127.0.0.1')
    const name = decodeURIComponent(u.pathname.slice(1))
    if (name === 'slow-api') { setTimeout(() => res.writeHead(200, { 'content-type': 'application/json', 'access-control-allow-origin': '*' }).end('{"ok":true}'), Number(u.searchParams.get('ms') || 1500)); return }
    if (name === 'hang') { hanging.add(res); return }
    if (name === 'sse') { // an event stream: one message at once, then one every 2 s
      res.writeHead(200, { 'content-type': 'text/event-stream', 'cache-control': 'no-store' }).write('data: hello\n\n')
      hanging.add(res)
      const tick = setInterval(() => { try { res.write(`data: ${Date.now()}\n\n`) } catch { /* closed */ } }, 2000)
      res.on('close', () => clearInterval(tick))
      return
    }
    if (SCRIPTS[name]) { res.writeHead(200, { 'content-type': 'text/javascript' }).end(SCRIPTS[name]); return }
    const html = FIXTURES[name]?.html ?? SUBPAGES[name]
    if (!html) { res.writeHead(404).end('no such fixture'); return }
    res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }).end(html.replaceAll('{{O}}', `http://[::1]:${other.address().port}`).replaceAll('{{L}}', base).replaceAll('{{UDP}}', String(udp.address().port)))
  })
  // A local WebSocket: answers the handshake, then pushes one message after ?ms= (default 1500).
  const sockets = new Set()
  server.on('upgrade', (req, sock) => {
    sockets.add(sock); sock.on('close', () => sockets.delete(sock)); sock.on('error', () => {})
    const accept = createHash('sha1').update(req.headers['sec-websocket-key'] + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').digest('base64')
    sock.write(`HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ${accept}\r\n\r\n`)
    const payload = Buffer.from('{"late":true}')
    setTimeout(() => { try { sock.write(Buffer.concat([Buffer.from([0x81, payload.length]), payload])) } catch { /* closed */ } }, Number(new URL(req.url, 'http://127.0.0.1').searchParams.get('ms') || 1500))
  })
  // Another host for UDP (WebRTC, WebTransport): nothing may arrive.
  const udp = createSocket({ type: 'udp6', ipv6Only: true })
  udp.on('message', (m, from) => udpLog.push(`${m.length} bytes from [${from.address}]:${from.port}`))
  if (live.servers) { live.servers.add(server); live.servers.add(other) }
  await new Promise(r => server.listen(0, '127.0.0.1', r))
  await new Promise(r => other.listen(0, '::1', r))
  await new Promise(r => udp.bind(0, '::1', r))
  const port = server.address().port
  const base = `http://127.0.0.1:${port}`
  const env = { otherHostLog, otherHostPort: `[::1]:${other.address().port}`, udpLog, udpPort: udp.address().port }

  if (!only || only.includes('children')) checks.push(...await selfTestChildren(base, selfTmp))

  const engine = await startEngine(engineShell)
  const roots = realRoots([REPO, selfTmp])
  const session = await openSession(engine, roots)
  const out = mkdtempSync(join(selfTmp, 'shots-'))
  const results = []
  const all = ['shots', 'axe', 'targets', 'keys', 'reflow']
  for (const [name, fx] of Object.entries(FIXTURES)) {
    if (only && !only.includes(name)) continue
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
  const fileRuns = only && !only.includes('file-leak') ? null : await runAll(session, 'axe', [fileTarget], [1280], { out, axeSource })
  if (fileRuns) results.push(...fileRuns)
  if (fileRuns) checks.push(judgeFixture('file-leak', {
    expect: ['axe:non-local-request'],
    check: runs => [runs.every(r => r.failures.some(f => f.rule === 'non-local-request' && f.via === 'request' && f.url === 'file:///etc/hosts')), 'file-leak: file:///etc/hosts, outside the roots, is a failed request'],
  }, fileRuns, env))
  for (const res of hanging) res.destroy()
  for (const sock of sockets) sock.destroy()
  for (const s of [server, other]) { s.closeAllConnections(); await new Promise(r => s.close(r)); if (live.servers) live.servers.delete(s) }
  await new Promise(r => udp.close(r))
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
  const opts = { command: null, targets: [], widths: DEFAULT_WIDTHS, out: null, report: null, roots: [], list: null, selfTest: false, only: null, help: false }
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
    else if (a === '--only') opts.only = value().split(',').map(s => s.trim()).filter(Boolean)
    else if (a.startsWith('--')) throw new Refused(`unknown option ${a}`)
    else if (!opts.command) opts.command = a
    else opts.targets.push(a)
  }
  return opts
}

async function main() {
  let opts
  try { opts = parseArgs(process.argv.slice(2)) } catch (e) { say(process.stderr, `${e.message}\n`); return 2 }
  if (opts.help || (!opts.selfTest && !opts.command)) {
    const lines = readFileSync(THIS_FILE, 'utf8').split('\n').slice(1)
    say(process.stdout, lines.slice(0, lines.findIndex(l => !l.startsWith('//'))).map(l => l.slice(3)).join('\n') + '\n')
    return opts.help ? 0 : 2
  }

  if (opts.selfTest) {
    let shell, axeSource
    try { shell = findEngine(); axeSource = readAxe() } catch (e) { say(process.stderr, `${e.message}\n`); return 3 }
    const { checks, engineText, results } = await selfTest(shell, axeSource, opts.only)
    await endAll()
    if (opts.report) writeFileSync(opts.report, JSON.stringify({ report: 'tools/browser_check.mjs --self-test', engine: engineText, checks, results }, null, 1) + '\n')
    say(process.stdout, `self-test: ${engineText}\n`)
    for (const [ok, text] of checks) say(process.stdout, `${ok ? 'PASS' : 'FAIL'} ${text}\n`)
    const bad = checks.filter(([ok]) => !ok).length
    const part = opts.only ? `PARTIAL self-test (only ${opts.only.join(', ')}; not the self-test)` : 'self-test'
    say(process.stdout, bad ? `${part} FAILED: ${bad} of ${checks.length} checks\n` : `${part} passed: ${checks.length} checks\n`)
    return bad ? 1 : 0
  }

  if (!COMMANDS.includes(opts.command)) { say(process.stderr, `unknown command ${opts.command}: one of ${COMMANDS.join(', ')}, or --self-test\n`); return 2 }
  if (opts.command === 'shots' && !opts.out) { say(process.stderr, 'shots writes PNG files: name their folder with --out DIR\n'); return 2 }
  let targetList
  try {
    const roots = realRoots([REPO, ...opts.roots])
    const raws = [...opts.targets]
    if (opts.list) raws.push(...readFileSync(opts.list, 'utf8').split('\n').map(s => s.trim()).filter(s => s && !s.startsWith('#')))
    if (!raws.length) throw new Refused('no targets: name one or more, or --list FILE')
    targetList = raws.map(raw => ({ raw, url: allowedTarget(raw, roots) }))
    opts.roots = roots
  } catch (e) {
    say(process.stderr, `${e.message}\n`)
    return 2
  }
  let shell, axeSource = null
  try {
    shell = findEngine()
    if (opts.command === 'axe' || opts.command === 'check') axeSource = readAxe()
  } catch (e) { say(process.stderr, `${e.message}\n`); return 3 }
  const out = opts.out ? resolve(opts.out) : null
  if (out) mkdirSync(out, { recursive: true })

  let engine
  try { engine = await startEngine(shell) } catch (e) { say(process.stderr, `${e.message}\n`); await endAll(); return 3 }
  let results
  try {
    const session = await openSession(engine, opts.roots)
    const shotsDir = out || join(engine.profile, 'shots') // without --out: removed with the profile
    mkdirSync(shotsDir, { recursive: true })
    results = await runAll(session, opts.command, targetList, opts.widths, {
      out: shotsDir, kept: !!out, axeSource, progress: r => say(process.stderr, `  ${r.failures.length ? 'FAIL' : 'pass'} ${r.command} ${r.width} ${r.target}\n`),
    })
  } finally {
    await endAll()
  }
  const shotsLine = ['shots', 'check'].includes(opts.command) ? (out || 'not kept (they were written into the engine profile, removed at exit); give --out DIR to keep them') : null
  const report = { ...header(opts.command, engine, opts.widths, targetList, shotsLine), results, summary: summarise(results) }
  if (opts.report) { mkdirSync(dirname(resolve(opts.report)), { recursive: true }); writeFileSync(opts.report, JSON.stringify(report, null, 1) + '\n') }
  say(process.stdout, humanText(report) + '\n')
  if (opts.report) say(process.stdout, `report: ${resolve(opts.report)}\n`)
  return report.summary.ok ? 0 : 1
}

export { inPage }

const isDirectRun = (() => {
  if (!process.argv[1]) return false
  try { return realpathSync(resolve(process.argv[1])) === realpathSync(THIS_FILE) } catch { return false }
})()

if (isDirectRun) {
  installProcessHandlers()
  main().then(code => { if (!stopping) process.exitCode = code }, e => stopWith(1, `browser_check stopped: ${e?.stack || e?.message || e}\n`))
}
