// browser.mjs — drives the one real engine available (Chrome Headless Shell 159, single process)
// over its DevTools port, with Node's own fetch and WebSocket. Extended from
// SCRATCH/tools/browser-drive-proof.mjs.
//
// For every page of the variant, at 1280, 640 and 320 CSS pixels:
//   axe-core inside the engine (wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa — contrast included),
//   horizontal overflow, the keyboard path (Tab through every stop: is focus visible, in the viewport,
//   not covered by anything else), target sizes of every control, and a full-page screenshot.
// Then the ceremony itself, by keyboard: Space-hold commits after 900ms, an early release commits
// nothing, Enter commits nothing, an unarmed hold commits nothing.
//
// usage: node tools/browser.mjs [glob-substring ...]   → writes shots/ and browser-results.json
import { spawn } from 'node:child_process'
import fs from 'node:fs'
import path from 'node:path'
import { setTimeout as sleep } from 'node:timers/promises'
import { fileURLToPath, pathToFileURL } from 'node:url'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const DIR = path.resolve(HERE, '..')
const SHELL = '[home]'
const AXE = fs.readFileSync('[home]', 'utf8')
const only = process.argv.slice(2)
const WIDTHS = [1280, 640, 320]
const SHOTS = path.join(DIR, 'shots'); fs.mkdirSync(SHOTS, { recursive: true })

const pages = fs.readdirSync(DIR).filter((f) => f.endsWith('.html')).sort()
  .filter((f) => !only.length || only.some((o) => f.includes(o)))

const profile = `${process.env.TMPDIR}/v3drv${process.pid}`
fs.mkdirSync(profile, { recursive: true })
const child = spawn(SHELL, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--allow-file-access-from-files', 'about:blank'],
  { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: ['ignore', 'ignore', 'pipe'] })
let err = ''; child.stderr.on('data', (d) => { err += d })
let port
for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (fs.existsSync(f)) port = fs.readFileSync(f, 'utf8').split('\n')[0] }
if (!port) { console.log('NO DEBUG PORT', err.slice(0, 600)); child.kill(); process.exit(2) }
const version = await (await fetch(`http://127.0.0.1:${port}/json/version`)).json()
const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
const ws = new WebSocket(targets.find((t) => t.type === 'page').webSocketDebuggerUrl)
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej })
let id = 0; const waiters = new Map(); let loadWaiter = null
ws.onmessage = (m) => {
  const d = JSON.parse(m.data)
  if (d.id && waiters.has(d.id)) { waiters.get(d.id)(d); waiters.delete(d.id) }
  if (d.method === 'Page.loadEventFired' && loadWaiter) { loadWaiter(); loadWaiter = null }
}
const send = (method, params = {}) => new Promise((res) => { const i = ++id; waiters.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
const ev = async (expr) => {
  const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true })
  if (r.result?.exceptionDetails) throw new Error(r.result.exceptionDetails.exception?.description || 'eval failed')
  return r.result?.result?.value
}
const key = async (type, k, code, vk) => send('Input.dispatchKeyEvent', { type, key: k, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: vk, text: type === 'keyDown' ? (k === ' ' ? ' ' : k === 'Enter' ? '\r' : undefined) : undefined })
async function nav(url) {
  const p = new Promise((res) => { loadWaiter = res })
  await send('Page.navigate', { url }); await Promise.race([p, sleep(4000)]); await sleep(60)
}
await send('Page.enable'); await send('Runtime.enable')
await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'dark' }] })

const FOCUS_WALK = `(() => {
  const out = []; const el = document.activeElement
  if (!el || el === document.body) return null
  const r = el.getBoundingClientRect(); const cs = getComputedStyle(el)
  const cx = Math.min(innerWidth - 1, Math.max(0, r.left + r.width / 2)), cy = Math.min(innerHeight - 1, Math.max(0, r.top + Math.min(r.height / 2, 10)))
  const hit = document.elementFromPoint(cx, cy)
  return { tag: el.tagName.toLowerCase(), id: el.id, text: (el.getAttribute('aria-label') || el.textContent || el.value || '').trim().replace(/\\s+/g, ' ').slice(0, 50),
    w: Math.round(r.width), h: Math.round(r.height), outline: cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) >= 2,
    inView: r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth,
    covered: hit ? !(hit === el || el.contains(hit) || hit.contains(el) || (el.labels && [...el.labels].some(l => l.contains(hit)))) : true }
})()`
const TARGETS = `(() => {
  const small = []
  for (const el of document.querySelectorAll('a[href], button, input, select, textarea, summary')) {
    if (el.closest('[hidden]') || el.type === 'hidden') continue
    const r = el.getBoundingClientRect(); if (!r.width && !r.height) continue
    if (r.width >= 24 && r.height >= 24) continue
    // 2.5.8's inline exception: a link inside a sentence
    const p = el.parentElement; const inline = el.tagName === 'A' && getComputedStyle(el).display === 'inline' && p && p.textContent.trim().length > el.textContent.trim().length + 3
    if (inline) continue
    // the spacing exception: a 24px circle centred on the target meets no other target
    const cx = r.left + r.width / 2, cy = r.top + r.height / 2
    let clash = false
    for (const o of document.querySelectorAll('a[href], button, input, select, textarea, summary')) {
      if (o === el || o.closest('[hidden]')) continue
      const q = o.getBoundingClientRect(); if (!q.width) continue
      const nx = Math.max(q.left, Math.min(cx, q.right)), ny = Math.max(q.top, Math.min(cy, q.bottom))
      if (Math.hypot(nx - cx, ny - cy) < 12) { clash = true; break }
    }
    if (clash) small.push(el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + ' ' + Math.round(r.width) + 'x' + Math.round(r.height) + ' "' + (el.textContent || '').trim().slice(0, 30) + '"')
  }
  return small
})()`

const CONTRAST = `(() => {
  const parse = (c) => { const m = c.match(/rgba?\\(([^)]+)\\)/); if (!m) return null; const p = m[1].split(/[ ,\\/]+/).filter(Boolean).map(Number); return { r: p[0], g: p[1], b: p[2], a: p[3] === undefined ? 1 : p[3] } }
  const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4) }; return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b) }
  const over = (fg, bg) => ({ r: fg.r * fg.a + bg.r * (1 - fg.a), g: fg.g * fg.a + bg.g * (1 - fg.a), b: fg.b * fg.a + bg.b * (1 - fg.a), a: 1 })
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05) }
  function grounds(el) {
    const layers = []
    for (let e = el; e; e = e.parentElement) {
      const cs = getComputedStyle(e)
      const img = cs.backgroundImage
      if (img && img.includes('gradient')) { const cols = (img.match(/rgba?\\([^)]+\\)/g) || []).map(parse); if (cols.length) { layers.push(cols); if (cols.every(c => c.a === 1)) break } }
      const bc = parse(cs.backgroundColor); if (bc && bc.a > 0) { layers.push([bc]); if (bc.a === 1) break }
    }
    let results = [{ r: 255, g: 255, b: 255, a: 1 }]
    for (let i = layers.length - 1; i >= 0; i--) results = layers[i].flatMap(c => results.map(r => c.a === 1 ? c : over(c, r)))
    return results
  }
  const bad = []; let checked = 0
  const seen = new Set()
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT)
  for (let n = w.nextNode(); n; n = w.nextNode()) {
    if (!n.textContent.trim()) continue
    const el = n.parentElement; if (!el || seen.has(el)) continue; seen.add(el)
    if (el.closest('[hidden],script,style,[aria-disabled="true"],:disabled,option')) continue
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue
    const cs = getComputedStyle(el); if (cs.visibility === 'hidden') continue
    const fg = parse(cs.color); const size = parseFloat(cs.fontSize), wt = parseInt(cs.fontWeight)
    const need = (size >= 24 || (size >= 18.66 && wt >= 700)) ? 3 : 4.5
    const gs = grounds(el); checked++
    const min = Math.min(...gs.map(g => ratio(fg.a < 1 ? over(fg, g) : fg, g)))
    if (min < need) bad.push(el.tagName.toLowerCase() + '.' + [...el.classList].join('.') + ' ' + min.toFixed(2) + ' "' + n.textContent.trim().slice(0, 40) + '"')
  }
  return { checked, bad: bad.slice(0, 20), badCount: bad.length }
})()`

const results = { engine: version.Browser, userAgent: version['User-Agent'], when: new Date().toISOString(), pages: {}, ceremony: [] }
let n = 0
for (const f of pages) {
  const url = pathToFileURL(path.join(DIR, f)).href
  const rec = results.pages[f] = {}
  for (const width of WIDTHS) {
    await send('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile: false })
    await nav(url)
    const base = await ev(`({ title: document.title, overflowX: document.documentElement.scrollWidth > innerWidth, scrollWidth: document.documentElement.scrollWidth, height: document.documentElement.scrollHeight })`)
    await ev(AXE + '; 0')
    const axe = await ev(`axe.run(document, { runOnly: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa'] }).then(r => ({ passes: r.passes.length, violations: r.violations.map(v => ({ id: v.id, n: v.nodes.length, t: v.nodes.slice(0,3).map(x => x.target.join(' ')) })), incomplete: r.incomplete.map(v => ({ id: v.id, n: v.nodes.length })), contrast: r.passes.concat(r.violations).some(v => v.id === 'color-contrast') }))`)
    const small = await ev(TARGETS)
    // the keyboard path: Tab from the top until focus returns to the start or 120 stops
    await ev(`document.activeElement && document.activeElement.blur(); window.scrollTo(0,0); 0`)
    const walk = []
    for (let i = 0; i < 120; i++) {
      await key('keyDown', 'Tab', 'Tab', 9); await key('keyUp', 'Tab', 'Tab', 9)
      const s = await ev(FOCUS_WALK); if (!s) break
      if (walk.length && walk[0].tag === s.tag && walk[0].id === s.id && walk[0].text === s.text && i > 2) break
      walk.push(s)
    }
    const focusProblems = walk.filter((s) => !s.outline || !s.inView || s.covered).map((s) => `${s.tag}#${s.id} "${s.text}" outline=${s.outline} inView=${s.inView} covered=${s.covered}`)
    // screenshot, full page (clipped at 9000px)
    const h = Math.min(base.height, 9000)
    await ev(`window.scrollTo(0,0); document.activeElement && document.activeElement.blur(); 0`)
    const shot = await send('Page.captureScreenshot', { format: 'jpeg', quality: 72, captureBeyondViewport: true, clip: { x: 0, y: 0, width, height: h, scale: 1 } })
    const name = `${f.replace('.html', '')}@${width}.jpg`
    fs.writeFileSync(path.join(SHOTS, name), Buffer.from(shot.result.data, 'base64'))
    const contrast = await ev(CONTRAST)
    let light = null
    if (width === 1280) {
      await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'light' }] })
      await sleep(80)
      const lc = await ev(CONTRAST)
      const la = await ev(`axe.run(document, { runOnly: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa'] }).then(r => ({ violations: r.violations.map(v => v.id + ':' + v.nodes.length) }))`)
      const ls = await send('Page.captureScreenshot', { format: 'jpeg', quality: 72, captureBeyondViewport: true, clip: { x: 0, y: 0, width, height: Math.min(base.height, 9000), scale: 1 } })
      fs.writeFileSync(path.join(SHOTS, `${f.replace('.html', '')}@1280-light.jpg`), Buffer.from(ls.result.data, 'base64'))
      light = { contrast: lc, axe: la }
      await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'dark' }] })
    }
    rec[width] = { ...base, axe, contrast, light, smallTargets: small, tabStops: walk.length, firstStops: walk.slice(0, 6).map((s) => `${s.tag}${s.id ? '#' + s.id : ''} "${s.text}"`), focusProblems, shot: name }
  }
  n++
  if (n % 10 === 0) console.log(`${n}/${pages.length} ${f}`)
}

// ── the ceremony, by keyboard, in the real engine ──────────────────────────
async function ceremony(page, holdId, expectNext, typeInto) {
  await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false })
  const url = pathToFileURL(path.join(DIR, page)).href
  const out = { page, hold: holdId }
  // 1 · Enter does nothing
  await nav(url)
  if (typeInto) await ev(`(() => { const f = document.getElementById(${JSON.stringify(typeInto)}); f.value = ''; f.focus(); return 0 })()`)
  if (typeInto) { await send('Input.insertText', { text: 'typed by keyboard in the engine' }) }
  await ev(`document.getElementById(${JSON.stringify(holdId)}).focus(); 0`)
  out.armedBeforePress = await ev(`document.getElementById(${JSON.stringify(holdId)}).getAttribute('aria-disabled')`)
  await key('keyDown', 'Enter', 'Enter', 13); await key('keyUp', 'Enter', 'Enter', 13); await sleep(1200)
  out.enterNavigated = !(await ev('location.href')).endsWith(page)
  // 2 · an early release commits nothing
  await nav(url)
  if (typeInto) { await ev(`document.getElementById(${JSON.stringify(typeInto)}).focus(); 0`); await send('Input.insertText', { text: 'typed by keyboard in the engine' }) }
  await ev(`document.getElementById(${JSON.stringify(holdId)}).focus(); 0`)
  await key('keyDown', ' ', 'Space', 32); await sleep(400)
  out.ringDuringPress = await ev(`document.getElementById(${JSON.stringify(holdId)}).classList.contains('holding')`)
  await key('keyUp', ' ', 'Space', 32); await sleep(900)
  out.earlyReleaseNavigated = !(await ev('location.href')).endsWith(page)
  out.ringAfterRelease = await ev(`document.getElementById(${JSON.stringify(holdId)}).classList.contains('holding')`)
  // 3 · a full Space-hold commits
  await ev(`document.getElementById(${JSON.stringify(holdId)}).focus(); 0`)
  await key('keyDown', ' ', 'Space', 32); await sleep(1300)
  const href = await ev('location.href')
  out.fullHoldLandedOn = href.split('/').pop()
  out.fullHoldOk = expectNext ? href.includes(expectNext) : null
  await key('keyUp', ' ', 'Space', 32)
  if (out.fullHoldOk) {
    await sleep(300)
    out.focusAfterLanding = await ev(`(() => { const e = document.activeElement; return e ? e.tagName.toLowerCase() + '#' + e.id + ' ' + (e.textContent || '').trim().slice(0, 60) : null })()`)
  }
  return out
}
if (!only.length || only.includes('ceremony')) {
  results.ceremony.push(await ceremony('AP-3--ready.html', 'ans-ap-0c74', 'AP-3--sending.html'))
  results.ceremony.push(await ceremony('AP-3--rest.html', 'ans-ap-0c74', null))
  results.ceremony.push(await ceremony('OA-12--rest.html', 'cl', 'OA-12--sending.html', 'cl-r'))
  results.ceremony.push(await ceremony('FU-2--rest.html', 'take-t-905', 'FU-2--sending.html'))
  results.ceremony.push(await ceremony('OA-1--ready.html', 'rat', 'OA-1--done.html'))
  results.ceremony.push(await ceremony('AP-4--ready.html', 'ans-ap-0c71', 'AP-4--done-wrong.html'))
  // R-29: the latched route, by keyboard alone: Enter on the latch, wait, Enter on the confirm
  await nav(pathToFileURL(path.join(DIR, 'AP-3--ready.html')).href)
  await ev(`document.querySelector('[data-latch]').focus(); 0`)
  await key('keyDown', 'Enter', 'Enter', 13); await key('keyUp', 'Enter', 'Enter', 13); await sleep(1100)
  const conf = await ev(`(() => { const c = document.getElementById('ans-ap-0c74-c'); return { shown: !c.hidden, focused: document.activeElement === c } })()`)
  await key('keyDown', 'Enter', 'Enter', 13); await key('keyUp', 'Enter', 'Enter', 13); await sleep(600)
  results.ceremony.push({ page: 'AP-3--ready.html', hold: 'R-29 latch', confirmShownAfter900ms: conf.shown, confirmFocused: conf.focused, landedOn: (await ev('location.href')).split('/').pop() })
}
fs.writeFileSync(path.join(DIR, only.length ? 'browser-results.partial.json' : 'browser-results.json'), JSON.stringify(results, null, 1))
console.log(JSON.stringify(results.ceremony, null, 1))
ws.close(); child.kill()
await sleep(300)
try { fs.rmSync(profile, { recursive: true, force: true }) } catch {}
console.log('done', pages.length, 'pages')
