// engine-check.mjs — the judge's own run of every frame of one variant in Chrome Headless Shell 159.
// Extends tools/browser-drive-proof.mjs. One single-process engine, driven over its DevTools port.
// For every frame (section[data-inv]) at 1280, 640 and 320 CSS px, dark scheme:
//   axe-core (wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa) scoped to the frame; page and frame
//   horizontal overflow; pointer targets under 24x24 (inline text links listed apart); a Tab walk
//   through the frame (focus ring present, in view, not covered); a JPEG of the frame.
// Plus 1280 light: axe only. Writes JSON + a log into OUT. Usage: node engine-check.mjs <variantDir> <outDir> <tag>
import { spawn } from 'node:child_process'
import fs from 'node:fs'
import path from 'node:path'
import { setTimeout as sleep } from 'node:timers/promises'

const SHELL = '[home]'
const AXE = fs.readFileSync('[home]', 'utf8')
const [, , VDIR, OUT, TAG] = process.argv
fs.mkdirSync(path.join(OUT, 'shots'), { recursive: true })
const profile = `${process.env.TMPDIR}/judge-fid-${TAG}-${process.pid}`
fs.mkdirSync(profile, { recursive: true })
const child = spawn(SHELL, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--allow-file-access-from-files', 'about:blank'],
  { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: ['ignore', 'ignore', 'pipe'] })
let err = ''; child.stderr.on('data', d => { err += d })
let port
for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (fs.existsSync(f)) port = fs.readFileSync(f, 'utf8').split('\n')[0] }
if (!port) { console.log('NO DEBUG PORT', err.slice(0, 600)); child.kill(); process.exit(2) }
const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
const ws = new WebSocket(targets.find(t => t.type === 'page').webSocketDebuggerUrl)
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej })
let id = 0; const waiters = new Map()
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && waiters.has(d.id)) { waiters.get(d.id)(d); waiters.delete(d.id) } }
const send = (method, params = {}) => new Promise(res => { const i = ++id; waiters.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
const ev = async (expr) => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 300)); return r.result?.result?.value }
const key = async (k, code, vk, type = 'both') => {
  if (type !== 'up') await send('Input.dispatchKeyEvent', { type: 'keyDown', key: k, code, windowsVirtualKeyCode: vk, text: k === ' ' ? ' ' : undefined })
  if (type !== 'down') await send('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code, windowsVirtualKeyCode: vk })
}
await send('Page.enable'); await send('Runtime.enable')

const files = fs.readdirSync(VDIR).filter(f => f.endsWith('.html')).filter(f => !process.env.ONLY || new RegExp(process.env.ONLY).test(f)).sort()
const results = []
const log = []
const say = (s) => { log.push(s); }

async function load(url) {
  await send('Page.navigate', { url })
  for (let i = 0; i < 60; i++) { await sleep(60); const rs = await ev('document.readyState').catch(() => ''); if (rs === 'complete') break }
  await sleep(120)
  const has = await ev('typeof window.axe')
  if (has !== 'object') await ev(AXE + ';0')
}

const FRAME_METRICS = (sel) => `(() => {
  const sec = document.querySelector(${JSON.stringify(sel)}); if (!sec) return null
  const vis = (e) => { const s = getComputedStyle(e); const r = e.getBoundingClientRect(); return s.visibility !== 'hidden' && s.display !== 'none' && r.width > 0 && r.height > 0 }
  const iw = innerWidth
  const pageOverflow = document.documentElement.scrollWidth > iw + 1
  const over = []
  for (const e of sec.querySelectorAll('*')) { if (!vis(e)) continue; const r = e.getBoundingClientRect(); if (r.right > iw + 1 || r.left < -1) { let p = e.parentElement, clipped = false; while (p && p !== document.body) { const cs = getComputedStyle(p); if (/(auto|scroll|hidden|clip)/.test(cs.overflowX)) { const pr = p.getBoundingClientRect(); if (pr.right <= iw + 1) { clipped = true; break } } p = p.parentElement } over.push({ tag: e.tagName.toLowerCase(), cls: (e.className && e.className.baseVal === undefined ? e.className : '').toString().slice(0, 40), right: Math.round(r.right), clippedByScroller: clipped, text: (e.textContent || '').trim().slice(0, 50) }) } }
  const small = [], inline = []
  for (const e of sec.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,summary')) {
    if (!vis(e)) continue
    const r = e.getBoundingClientRect()
    if (r.width >= 24 && r.height >= 24) continue
    const disp = getComputedStyle(e).display
    const inl = e.tagName === 'A' && disp === 'inline' && e.parentElement && /[A-Za-z]{3}/.test((e.parentElement.textContent || '').replace(e.textContent, ''))
    ;(inl ? inline : small).push({ tag: e.tagName.toLowerCase(), w: Math.round(r.width), h: Math.round(r.height), text: (e.textContent || e.value || '').trim().slice(0, 40) })
  }
  const r = sec.getBoundingClientRect()
  return { pageOverflow, docW: document.documentElement.scrollWidth, over: over.slice(0, 8), overCount: over.length, small, inline, rect: { x: r.left + scrollX, y: r.top + scrollY, w: r.width, h: r.height } }
})()`

async function tabWalk(sel, maxStops = 70) {
  // put focus just before the frame, then Tab through it
  await ev(`(() => { const sec = document.querySelector(${JSON.stringify(sel)}); window.__probe && window.__probe.remove(); const p = document.createElement('span'); p.tabIndex = -1; p.id='__probe'; sec.prepend(p); window.__probe = p; p.focus(); return 1 })()`)
  const stops = []
  for (let i = 0; i < maxStops; i++) {
    await key('Tab', 'Tab', 9)
    await sleep(15)
    const st = await ev(`(() => { const e = document.activeElement; const sec = document.querySelector(${JSON.stringify(sel)}); if (!e || e === document.body) return { out: true, body: true }; if (!sec.contains(e)) return { out: true }
      const cs = getComputedStyle(e); const r = e.getBoundingClientRect()
      const ring = cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) >= 2
      const inView = r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth
      const cx = Math.min(Math.max(r.left + Math.min(r.width, 40) / 2, 1), innerWidth - 1), cy = Math.min(Math.max(r.top + Math.min(r.height, 20) / 2, 1), innerHeight - 1)
      const hit = document.elementFromPoint(cx, cy); const covered = inView && hit && !(e === hit || e.contains(hit) || hit.contains(e) || (e.labels && [...e.labels].some(l => l.contains(hit))))
      return { tag: e.tagName.toLowerCase(), type: e.type || '', name: (e.getAttribute('aria-label') || e.textContent || e.value || e.id || '').trim().replace(/\\s+/g,' ').slice(0, 50), ring, outline: cs.outlineStyle + ' ' + cs.outlineWidth, inView, covered: !!covered }
    })()`)
    if (st.out) { stops.push(st); break }
    stops.push(st)
  }
  await ev(`window.__probe && window.__probe.remove(), 1`)
  return stops
}

const WIDTHS = [1280, 640, 320]
await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'dark' }] })
for (const width of WIDTHS) {
  await send('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile: false })
  for (const f of files) {
    const url = 'file://' + path.join(VDIR, f)
    await load(url)
    const frames = await ev(`[...document.querySelectorAll('section[data-inv]')].map(s => ({ inv: s.getAttribute('data-inv'), box: s.closest('.framebox')?.id || null, hidden: s.hidden }))`)
    for (const fr of frames) {
      if (fr.box) { await ev(`location.hash = ${JSON.stringify('#' + fr.box)}; 1`); await sleep(80) }
      const sel = `section[data-inv="${fr.inv}"]`
      const m = await ev(FRAME_METRICS(sel))
      if (!m) { results.push({ file: f, width, inv: fr.inv, error: 'no section' }); continue }
      const axe = await ev(`axe.run({ include: [[${JSON.stringify(sel)}]] }, { runOnly: { type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa'] }, resultTypes: ['violations','incomplete'] }).then(r => ({ v: r.violations.map(v => ({ id: v.id, n: v.nodes.length, t: v.nodes.slice(0,2).map(n => n.target.join(' ')) })), inc: r.incomplete.map(v => v.id + ':' + v.nodes.length) }))`)
      const tabs = await tabWalk(sel)
      const stopsIn = tabs.filter(t => !t.out)
      const tabIssues = stopsIn.filter(t => !t.ring || !t.inView || t.covered)
      const trapped = !tabs.some(t => t.out) && tabs.length >= 70
      // screenshot of the frame
      const safe = fr.inv.replace(/\//g, '--')
      let shot = null
      if (m.rect.w > 0 && m.rect.h > 0) {
        const h = Math.min(m.rect.h, 9000)
        const s = await send('Page.captureScreenshot', { format: 'jpeg', quality: 45, captureBeyondViewport: true, clip: { x: Math.max(0, m.rect.x), y: m.rect.y, width: Math.min(m.rect.w, width), height: h, scale: 1 } })
        if (s.result?.data) { shot = `shots/${TAG}--${safe}--dark-${width}.jpg`; fs.writeFileSync(path.join(OUT, shot), Buffer.from(s.result.data, 'base64')) }
      }
      results.push({ file: f, width, scheme: 'dark', inv: fr.inv, axeViolations: axe.v, axeIncomplete: axe.inc, pageOverflow: m.pageOverflow, docW: m.docW, overCount: m.overCount, over: m.over, small: m.small, inline: m.inline.length, tabStops: stopsIn.length, tabIssues, trapped, shot, h: Math.round(m.rect.h) })
    }
  }
  say(`width ${width} done`)
}
// light, 1280, axe only
await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'light' }] })
await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false })
for (const f of files) {
  await load('file://' + path.join(VDIR, f))
  const frames = await ev(`[...document.querySelectorAll('section[data-inv]')].map(s => ({ inv: s.getAttribute('data-inv'), box: s.closest('.framebox')?.id || null }))`)
  for (const fr of frames) {
    if (fr.box) { await ev(`location.hash = ${JSON.stringify('#' + fr.box)}; 1`); await sleep(60) }
    const sel = `section[data-inv="${fr.inv}"]`
    const axe = await ev(`axe.run({ include: [[${JSON.stringify(sel)}]] }, { runOnly: { type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa'] }, resultTypes: ['violations','incomplete'] }).then(r => ({ v: r.violations.map(v => ({ id: v.id, n: v.nodes.length })), inc: r.incomplete.map(v => v.id + ':' + v.nodes.length) }))`)
    results.push({ file: f, width: 1280, scheme: 'light', inv: fr.inv, axeViolations: axe.v, axeIncomplete: axe.inc })
  }
}
const ua = await ev('navigator.userAgent')
fs.writeFileSync(path.join(OUT, `engine-${TAG}.json`), JSON.stringify({ ua, when: new Date().toISOString(), results }, null, 0))
// summary
const dark = results.filter(r => r.scheme === 'dark' && !r.error)
const sum = {
  ua, frames: new Set(dark.map(r => r.inv)).size, runs: results.length,
  axeViolRuns: results.filter(r => r.axeViolations?.length).length,
  axeViolIds: [...new Set(results.flatMap(r => (r.axeViolations || []).map(v => v.id)))],
  incompleteRuns: results.filter(r => r.axeIncomplete?.length).length,
  incompleteIds: [...new Set(results.flatMap(r => (r.axeIncomplete || []).map(v => v.split(':')[0])))],
  pageOverflow: Object.fromEntries(WIDTHS.map(w => [w, dark.filter(r => r.width === w && r.pageOverflow).length])),
  frameOverflow: Object.fromEntries(WIDTHS.map(w => [w, dark.filter(r => r.width === w && r.overCount).length])),
  smallTargets: Object.fromEntries(WIDTHS.map(w => [w, dark.filter(r => r.width === w && r.small.length).length])),
  tabIssueRuns: dark.filter(r => r.tabIssues.length).length,
  trapped: dark.filter(r => r.trapped).length,
  maxH320: Math.max(...dark.filter(r => r.width === 320).map(r => r.h)),
}
fs.writeFileSync(path.join(OUT, `engine-${TAG}-summary.json`), JSON.stringify(sum, null, 1))
console.log(JSON.stringify(sum))
ws.close(); child.kill()
