// THE BROWSER CHECK for variant 2: every state in a real engine.
// Extended from scratchpad/tools/browser-drive-proof.mjs. One process of
// Chrome Headless Shell 159, driven over its DevTools port with Node's own
// fetch and WebSocket; the pages are opened as file:// paths (no server, no
// network). For every state, dark theme, at 1280, 640 and 320 CSS pixels:
// axe-core (WCAG 2.0, 2.1, 2.2 A and AA, contrast included), horizontal
// overflow, the size of every control, a screenshot. At 320 also the light
// theme (axe and a screenshot) and the keyboard path: Tab from the top of the
// page to its end, recording what takes focus, whether the ring is drawn
// (2px ink, 2px offset) and whether the focused thing is on screen.
//
// Run: node check/browser.mjs <shell> <axe.min.js> [state ids...]
// Writes check/browser-results.json, check/browser.log, shots/*.png.
// WHAT THIS DOES NOT SHOW: one process is not how a member's browser runs;
// WebKit (what an iPhone runs) and Firefox were not checked; no screen reader
// was run; touch was not used; text zoom to 200 per cent was not measured.
import { spawn } from 'node:child_process'
import { readFileSync, existsSync, mkdirSync, writeFileSync, readdirSync } from 'node:fs'
import { setTimeout as sleep } from 'node:timers/promises'
import path from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const ROOT = path.resolve(HERE, '..')
const [, , shell, axePath, ...only] = process.argv
const axeSrc = readFileSync(axePath, 'utf8')
const SHOTS = path.join(ROOT, 'shots'); mkdirSync(SHOTS, { recursive: true })
const profile = `${process.env.TMPDIR}/v2drv${process.pid}`
mkdirSync(profile, { recursive: true })
const child = spawn(shell, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote',
  '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--allow-file-access-from-files', 'about:blank'],
{ env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: ['ignore', 'ignore', 'pipe'] })
let err = ''; child.stderr.on('data', (d) => { err += d })
const done = () => { try { ws && ws.close() } catch {} ; child.kill() }
let port
for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (existsSync(f)) port = readFileSync(f, 'utf8').split('\n')[0] }
if (!port) { console.log('NO DEBUG PORT', err.slice(0, 600)); child.kill(); process.exit(2) }
const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
var ws = new WebSocket(targets.find((t) => t.type === 'page').webSocketDebuggerUrl)
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej })
let id = 0; const waiters = new Map(); const events = []
ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && waiters.has(d.id)) { waiters.get(d.id)(d); waiters.delete(d.id) } else if (d.method) events.push(d) }
const send = (method, params = {}) => new Promise((res) => { const i = ++id; waiters.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
const evalJs = async (expr) => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 400)); return r.result?.result?.value }
await send('Page.enable'); await send('Runtime.enable')
async function navigate(url) {
  events.length = 0
  await send('Page.navigate', { url })
  for (let i = 0; i < 100; i++) { if (events.some((e) => e.method === 'Page.loadEventFired')) break; await sleep(30) }
  await sleep(320) // past the one 260ms materialise
}
const key = async (k, code, vk, shift = false) => {
  await send('Input.dispatchKeyEvent', { type: 'keyDown', key: k, code, windowsVirtualKeyCode: vk, modifiers: shift ? 8 : 0 })
  await send('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code, windowsVirtualKeyCode: vk, modifiers: shift ? 8 : 0 })
}
const setTheme = (value) => send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value }, { name: 'prefers-reduced-motion', value: 'no-preference' }] })
const setWidth = (width) => send('Emulation.setDeviceMetricsOverride', { width, height: width < 500 ? 720 : 900, deviceScaleFactor: 1, mobile: width < 500 })

const AXE_RUN = `axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa'] }, resultTypes: ['violations','incomplete'] })
 .then(r => ({ engine: r.testEngine.version, violations: r.violations.map(v => ({ id: v.id, n: v.nodes.length, t: v.nodes.slice(0,3).map(n => n.target.join(' ') + ' :: ' + (n.failureSummary||'').slice(0,160)) })),
   incomplete: r.incomplete.map(v => ({ id: v.id, n: v.nodes.length, t: v.nodes.slice(0,4).map(n => n.target.join(' ') + ' :: ' + ((n.any[0]||{}).message||'').slice(0,140)) })),
   contrastRan: r.passes === undefined ? null : true }))`
const MEASURE = `(() => {
  const vw = innerWidth, sw = document.documentElement.scrollWidth
  const small = []
  for (const el of document.querySelectorAll('a[href],button,input,textarea,select,summary')) {
    if (el.closest('[hidden]')) continue
    const r = el.getBoundingClientRect(); if (!r.width && !r.height) continue
    const inSentence = el.tagName === 'A' && el.parentElement && el.parentElement.textContent.replace(/\\s+/g,'').length > el.textContent.replace(/\\s+/g,'').length + 2 && getComputedStyle(el).display === 'inline'
    if ((r.width < 24 || r.height < 24) && !inSentence) small.push(el.tagName.toLowerCase() + ' "' + (el.textContent||el.id).trim().slice(0,30) + '" ' + Math.round(r.width) + 'x' + Math.round(r.height))
  }
  const wide = []
  for (const el of document.body.querySelectorAll('*')) { const r = el.getBoundingClientRect(); if (r.right > vw + 1 && r.width > 0 && getComputedStyle(el).position !== 'fixed') wide.push(el.tagName.toLowerCase() + '.' + el.className + ' ' + Math.round(r.right)) }
  const tels = [...document.querySelectorAll('a[href^="tel:"]')].map(a => { const r = a.getBoundingClientRect(); return Math.round(r.width) + 'x' + Math.round(r.height) })
  return { vw, sw, overflowX: sw > vw, small, wide: wide.slice(0, 5), tels, h: document.documentElement.scrollHeight }
})()`
const CONTRAST = `(() => {
  const parse = (s) => (s.match(/rgba?\\([^)]*\\)/g) || []).map((c) => { const v = c.match(/[\\d.]+/g).map(Number); if (v.length === 3) v.push(1); return v })
  const lin = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4 }
  const lum = (c) => 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2])
  const over = (f, b) => [0, 1, 2].map((i) => f[i] * f[3] + b[i] * (1 - f[3])).concat(1)
  const bgOf = (el) => { let stack = []; for (let e = el; e; e = e.parentElement) { const s = getComputedStyle(e); if (s.backgroundImage && s.backgroundImage !== 'none') { const g = parse(s.backgroundImage); if (g.length) return { stops: g, under: stack } } const c = parse(s.backgroundColor)[0]; if (c && c[3] > 0) { if (c[3] >= 1) return { stops: [c], under: stack }; stack.push(c) } } return { stops: [[255, 255, 255, 1]], under: stack } }
  let checked = 0; const fails = []; let min = 99
  for (const el of document.body.querySelectorAll('*')) {
    if (![...el.childNodes].some((n) => n.nodeType === 3 && n.nodeValue.trim())) continue
    if (el.closest('[aria-disabled="true"],[hidden]')) continue
    const cs = getComputedStyle(el); const r = el.getBoundingClientRect(); if (!r.width || cs.visibility === 'hidden') continue
    const fg = parse(cs.color)[0]; const bg = bgOf(el)
    const size = parseFloat(cs.fontSize); const large = size >= 24 || (size >= 18.66 && parseInt(cs.fontWeight) >= 700)
    const need = large ? 3 : 4.5
    for (const stop of bg.stops) {
      let b = stop[3] < 1 ? over(stop, [0, 0, 0, 1]) : stop
      for (const u of bg.under.slice().reverse()) b = over(u, b)
      const f = fg[3] < 1 ? over(fg, b) : fg
      const a = lum(f), c = lum(b); const ratio = (Math.max(a, c) + 0.05) / (Math.min(a, c) + 0.05)
      min = Math.min(min, ratio)
      if (ratio < need) fails.push(el.tagName.toLowerCase() + '.' + el.className + ' "' + el.textContent.trim().slice(0, 30) + '" ' + ratio.toFixed(2))
    }
    checked++
  }
  return { checked, min: +min.toFixed(2), fails: fails.slice(0, 8) }
})()`
const FOCUS = `(() => { const e = document.activeElement; if (!e || e === document.body) return null; const r = e.getBoundingClientRect(); const cs = getComputedStyle(e);
  const seen = e.dataset.tabSeen === '1'; e.dataset.tabSeen = '1'
  return { seen, tag: e.tagName.toLowerCase(), text: (e.getAttribute('aria-label') || e.textContent || e.id || '').replace(/\\s+/g,' ').trim().slice(0, 48), w: Math.round(r.width), h: Math.round(r.height),
    ring: cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) >= 2, offset: cs.outlineOffset, onScreen: r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth } })()`

async function shot(file, full) {
  let clip
  if (full) { const m = await send('Page.getLayoutMetrics'); const cs = m.result.cssContentSize || m.result.contentSize; clip = { x: 0, y: 0, width: cs.width, height: Math.min(cs.height, 6000), scale: 1 } }
  const s = await send('Page.captureScreenshot', { format: 'png', ...(clip ? { clip, captureBeyondViewport: true } : {}) })
  writeFileSync(path.join(SHOTS, file), Buffer.from(s.result.data, 'base64'))
}

const pagesDir = path.join(ROOT, 'pages')
let ids = readdirSync(pagesDir).filter((f) => f.endsWith('.html')).map((f) => f.slice(0, -5)).sort()
if (only.length) ids = ids.filter((i) => only.includes(i))
const extra = only.length ? [] : ['index', 'states']
const MERGE = process.env.MERGE === '1' && only.length
const results = MERGE ? JSON.parse(readFileSync(path.join(HERE, 'browser-results.json'), 'utf8')) : {}
const lines = MERGE ? Object.fromEntries(readFileSync(path.join(HERE, 'browser.log'), 'utf8').split('\n').filter((l) => /^(M-\d\d\.[a-z]|index|states)\s/.test(l)).map((l) => [l.split(/\s+/)[0], l])) : {}
const log = []
const ua = await evalJs('navigator.userAgent')
log.push(`engine: ${ua}`)
for (const pid of [...ids, ...extra]) {
  const file = pid === 'index' || pid === 'states' ? path.join(ROOT, pid + '.html') : path.join(pagesDir, pid + '.html')
  const url = pathToFileURL(file).href
  const res = { widths: {} }
  try {
    await setTheme('dark')
    for (const width of [1280, 640, 320]) {
      await setWidth(width); await navigate(url)
      const m = await evalJs(MEASURE)
      await evalJs(axeSrc + '; 0')
      const a = await evalJs(AXE_RUN)
      res.widths[width] = { ...m, axe: a, contrast: await evalJs(CONTRAST) }
      await shot(`${pid}-${width}.png`, width === 320)
    }
    // the keyboard path, at 320, from the top of the page
    await setWidth(320); await navigate(url)
    res.initialFocus = await evalJs(FOCUS)
    await evalJs("document.querySelectorAll('[data-tab-seen]').forEach(e => delete e.dataset.tabSeen); 0")
    await evalJs('document.activeElement && document.activeElement.blur && document.activeElement.blur(); window.scrollTo(0,0); 0')
    const path_ = []
    for (let i = 0; i < 60; i++) {
      await key('Tab', 'Tab', 9)
      const f = await evalJs(FOCUS)
      if (!f) break
      if (f.seen) break
      path_.push(f)
    }
    res.tabPath = path_
    // the light theme at 320
    await setTheme('light'); await setWidth(320); await navigate(url)
    await evalJs(axeSrc + '; 0')
    res.light = await evalJs(AXE_RUN)
    res.lightContrast = await evalJs(CONTRAST)
    await shot(`${pid}-320-light.png`, false)
    await setTheme('dark')
  } catch (e) { res.error = String(e).slice(0, 300) }
  results[pid] = res
  const v = new Set(); const inc = new Set(); let over = []; const small = new Set()
  for (const [w, r] of Object.entries(res.widths)) { r.axe.violations.forEach((x) => v.add(x.id + '@' + w)); r.axe.incomplete.forEach((x) => inc.add(x.id)); if (r.overflowX) over.push(w); r.small.forEach((s) => small.add(s + '@' + w)) }
  if (res.light) { res.light.violations.forEach((x) => v.add(x.id + '@320-light')); res.light.incomplete.forEach((x) => inc.add(x.id)) }
  const cf = []; let cmin = 99
  for (const [w, r] of Object.entries(res.widths)) { if (r.contrast) { cmin = Math.min(cmin, r.contrast.min); r.contrast.fails.forEach((x) => cf.push(x + '@' + w)) } }
  if (res.lightContrast) { cmin = Math.min(cmin, res.lightContrast.min); res.lightContrast.fails.forEach((x) => cf.push(x + '@320-light')) }
  res.contrastMin = cmin; res.contrastFails = cf
  const noRing = (res.tabPath || []).filter((f) => !f.ring || !f.onScreen).map((f) => f.tag + ' "' + f.text + '"' + (f.ring ? '' : ' no-ring') + (f.onScreen ? '' : ' off-screen'))
  const line = `${pid.padEnd(7)} violations: ${v.size ? [...v].join(' ') : 'none'} | incomplete: ${inc.size ? [...inc].join(' ') : 'none'} | overflow: ${over.length ? over.join(',') : 'none'} | small targets: ${small.size ? [...small].join('; ') : 'none'} | measured contrast: lowest ${cmin}${cf.length ? ' FAILS ' + cf.join('; ') : ''} | tab stops: ${(res.tabPath || []).length}${noRing.length ? ' | focus problems: ' + noRing.join('; ') : ''}${res.error ? ' | ERROR ' + res.error : ''}`
  lines[pid] = line; console.log(line)
}
for (const k of Object.keys(lines).sort((a, b) => (/^M/.test(a) ? a : 'Z' + a).localeCompare(/^M/.test(b) ? b : 'Z' + b))) log.push(lines[k])
if (MERGE) log.push(`re-checked in this run (after a rebuild): ${only.join(' ')}`)
const tot = { pages: 0, viol: 0, over: 0, small: 0, focus: 0, err: 0 }
for (const r of Object.values(results)) {
  tot.pages++
  if (r.error) tot.err++
  const vs = Object.values(r.widths).reduce((k, w) => k + w.axe.violations.length, 0) + (r.light ? r.light.violations.length : 0)
  if (vs) tot.viol++
  if (Object.values(r.widths).some((w) => w.overflowX)) tot.over++
  if (Object.values(r.widths).some((w) => w.small.length)) tot.small++
  if ((r.tabPath || []).some((f) => !f.ring || !f.onScreen)) tot.focus++
  if ((r.contrastFails || []).length) tot.cfail = (tot.cfail || 0) + 1
  tot.cmin = Math.min(tot.cmin ?? 99, r.contrastMin ?? 99)
}
log.push('')
log.push(`pages checked: ${tot.pages} (each at 1280, 640 and 320 in the dark theme, and at 320 in the light theme).`)
log.push(`pages with an axe violation: ${tot.viol} · with horizontal overflow: ${tot.over} · with a control under 24x24 (not inline in a sentence): ${tot.small} · with a focus stop that has no ring or is off screen: ${tot.focus} · with a text pair under its contrast floor, measured in the engine against every stop of its background: ${tot.cfail || 0} (lowest ratio found anywhere: ${tot.cmin}) · errors: ${tot.err}`)
log.push('WHAT THIS DOES NOT SHOW: one process of one engine (Chrome Headless Shell 159) is not how a member\'s browser runs; WebKit (what an iPhone runs) and Firefox were not checked; no screen reader was run; touch, 200 per cent text and user text spacing were not measured.')
writeFileSync(path.join(HERE, only.length && !MERGE ? 'browser-partial.json' : 'browser-results.json'), JSON.stringify(results, null, 1))
writeFileSync(path.join(HERE, only.length && !MERGE ? 'browser-partial.log' : 'browser.log'), log.join('\n') + '\n')
console.log(log.slice(-3).join('\n'))
done()
