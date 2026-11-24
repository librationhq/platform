// The fidelity judge's engine walk, extended from scratchpad/tools/browser-drive-proof.mjs.
// One Chrome Headless Shell process (single-process mode), driven over its DevTools port.
// For every page of one variant: dark at 1280, 640 and 320 CSS px, and light at 320:
// axe-core (wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa; contrast included), sideways
// overflow, rendered target sizes, the Tab path (order, ring, on screen, not covered),
// and a screenshot. Writes JSON lines; changes nothing it reads.
// usage: node engine-walk.mjs <shell> <variant dir> <axe.min.js> <out dir> <label>
import { spawn } from 'node:child_process'
import { readFileSync, existsSync, mkdirSync, writeFileSync, appendFileSync, readdirSync, rmSync } from 'node:fs'
import { setTimeout as sleep } from 'node:timers/promises'
import path from 'node:path'
const [, , shell, variantDir, axePath, outDir, label] = process.argv
const profile = `${process.env.TMPDIR}/jf-${label}-${process.pid}`
mkdirSync(profile, { recursive: true })
mkdirSync(path.join(outDir, 'shots', label), { recursive: true })
const log = path.join(outDir, `engine-${label}.jsonl`)
writeFileSync(log, '')
const child = spawn(shell, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote',
  '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank'],
{ env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: ['ignore', 'ignore', 'pipe'] })
let err = ''; child.stderr.on('data', (d) => { err += d })
let port
for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (existsSync(f)) port = readFileSync(f, 'utf8').split('\n')[0] }
if (!port) { console.log('NO DEBUG PORT', err.slice(0, 600)); child.kill(); process.exit(2) }
const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
const ws = new WebSocket(targets.find((t) => t.type === 'page').webSocketDebuggerUrl)
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej })
let id = 0; const waiters = new Map(); const events = []
ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && waiters.has(d.id)) { waiters.get(d.id)(d); waiters.delete(d.id) } else if (d.method) events.push(d.method) }
const send = (method, params = {}) => new Promise((res) => { const i = ++id; waiters.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
const evalJs = async (expr) => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }); return r.result?.result?.value ?? { evalError: r.result?.exceptionDetails?.text || r.error } }
const axeSrc = readFileSync(axePath, 'utf8')
await send('Page.enable')
const ua = await evalJs('navigator.userAgent')

async function load(url) {
  events.length = 0
  await send('Page.navigate', { url })
  for (let i = 0; i < 60; i++) { if (events.includes('Page.loadEventFired')) break; await sleep(25) }
  await sleep(Number(process.env.SETTLE_MS || 60))
}
const TAB = async (shift = false) => {
  const mods = shift ? 8 : 0
  await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9, modifiers: mods })
  await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9, modifiers: mods })
}
const FOCUS_INFO = `(() => {
  const e = document.activeElement
  if (!e || e === document.body || e === document.documentElement) return { body: true }
  const all = [...document.querySelectorAll('*')]
  const r = e.getBoundingClientRect(); const cs = getComputedStyle(e)
  const cx = Math.min(innerWidth - 1, Math.max(0, r.left + r.width / 2)), cy = Math.min(innerHeight - 1, Math.max(0, r.top + Math.min(r.height / 2, 10)))
  const hit = document.elementFromPoint(cx, cy)
  return { idx: all.indexOf(e), tag: e.tagName.toLowerCase(), text: (e.textContent || e.getAttribute('aria-label') || e.id || '').trim().replace(/\\s+/g, ' ').slice(0, 40),
    href: e.getAttribute('href'), w: Math.round(r.width), h: Math.round(r.height), top: Math.round(r.top), bottom: Math.round(r.bottom),
    onScreen: r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth,
    covered: !(hit && (hit === e || e.contains(hit) || hit.contains(e))),
    outline: cs.outlineStyle + ' ' + cs.outlineWidth, offset: cs.outlineOffset, inProto: !!e.closest('.proto, nav.proto') }
})()`
const MEASURE = `(() => {
  const vw = innerWidth
  const out = { scrollWidth: document.documentElement.scrollWidth, innerWidth: vw, height: document.documentElement.scrollHeight }
  out.overflowX = out.scrollWidth > vw
  const wide = []
  for (const el of document.body.querySelectorAll('*')) { const r = el.getBoundingClientRect(); if (r.width && r.right > vw + 1 && getComputedStyle(el).position !== 'fixed') wide.push(el.tagName.toLowerCase() + '.' + (el.className || '') + ' →' + Math.round(r.right)) }
  out.wide = wide.slice(0, 6)
  const small = []
  for (const el of document.querySelectorAll('a[href],button,input:not([type=hidden]),textarea,select,summary')) {
    if (el.closest('.proto, nav.proto, [data-register]')) continue
    const r = el.getBoundingClientRect(); if (!r.width && !r.height) continue
    const parentText = (el.parentElement.textContent || '').replace(/\\s+/g, '').length, ownText = (el.textContent || '').replace(/\\s+/g, '').length
    const inSentence = el.tagName === 'A' && parentText > ownText + 2 && getComputedStyle(el).display.startsWith('inline')
    if ((r.width < 24 || r.height < 24) && !inSentence) small.push(el.tagName.toLowerCase() + ' "' + (el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 30) + '" ' + Math.round(r.width) + 'x' + Math.round(r.height))
  }
  out.small = small
  const first = [...document.body.querySelectorAll('h1')].map((h) => Math.round(h.getBoundingClientRect().top))
  out.h1Top = first[0]
  const safe = document.querySelector('header')
  out.headerBottom = safe ? Math.round(safe.getBoundingClientRect().bottom) : null
  out.initialFocus = document.activeElement && document.activeElement !== document.body ? (document.activeElement.tagName.toLowerCase() + ' ' + (document.activeElement.textContent || '').trim().slice(0, 40)) : null
  return out
})()`
const only = process.argv[7] ? new RegExp(process.argv[7]) : null
const files = readdirSync(path.join(variantDir, 'pages')).filter((f) => f.endsWith('.html') && (!only || only.test(f))).sort()
const configs = [{ w: 1280, scheme: 'dark' }, { w: 640, scheme: 'dark' }, { w: 320, scheme: 'dark' }, { w: 320, scheme: 'light' }]
let n = 0
for (const f of files) {
  const url = 'file://' + path.resolve(variantDir, 'pages', f)
  const state = f.replace(/\.html$/, '')
  for (const c of configs) {
    await send('Emulation.setDeviceMetricsOverride', { width: c.w, height: c.w === 320 ? 640 : 800, deviceScaleFactor: 1, mobile: c.w < 500 })
    await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: c.scheme }] })
    await load(url)
    const rec = { state, w: c.w, scheme: c.scheme }
    rec.m = await evalJs(MEASURE)
    await evalJs(axeSrc + '; 0')
    rec.axe = await evalJs(`axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa'] }, resultTypes: ['violations','incomplete'] }).then(r => ({ v: r.violations.map(x => ({ id: x.id, n: x.nodes.length, t: x.nodes.slice(0,2).map(k => k.target.join(' ')), why: (x.nodes[0]||{}).failureSummary })), inc: r.incomplete.map(x => x.id + ':' + x.nodes.length) }))`)
    if (c.scheme === 'dark') {
      const stops = []
      // walk from the top of the page, whatever the page focused on load
      await evalJs(`(() => { const s = document.createElement('span'); s.tabIndex = -1; s.id = '__jfstart'; document.body.prepend(s); s.focus(); window.scrollTo(0, 0); return 1 })()`)
      for (let k = 0; k < 45; k++) {
        await TAB()
        const fi = await evalJs(FOCUS_INFO)
        if (fi.body) break
        if (stops.length && fi.idx <= stops[stops.length - 1].idx) { stops.push({ ...fi, wrapped: true }); break }
        stops.push(fi)
        if (fi.inProto) break
      }
      rec.tab = stops
    }
    const full = c.w === 320 && c.scheme === 'dark'
    let shot
    if (full) {
      const h = Math.min(rec.m.height || 640, 6000)
      shot = await send('Page.captureScreenshot', { format: 'jpeg', quality: 55, captureBeyondViewport: true, clip: { x: 0, y: 0, width: 320, height: h, scale: 1 } })
    } else shot = await send('Page.captureScreenshot', { format: 'jpeg', quality: 55 })
    if (shot.result) writeFileSync(path.join(outDir, 'shots', label, `${state}@${c.w}-${c.scheme}.jpg`), Buffer.from(shot.result.data, 'base64'))
    appendFileSync(log, JSON.stringify(rec) + '\n')
    n++
  }
}
appendFileSync(log, JSON.stringify({ done: true, runs: n, ua }) + '\n')
console.log(label, 'runs', n, ua)
ws.close(); child.kill()
try { rmSync(profile, { recursive: true, force: true }) } catch {}
