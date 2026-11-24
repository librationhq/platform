// browser-check.mjs — every frame of variant 1 in a real engine (Chrome Headless
// Shell 159, one process), at 1280, 640 and 320 CSS pixels, dark; and at 1280 in
// light. Extended from SCRATCH/tools/browser-drive-proof.mjs.
//   node browser-check.mjs <chrome-headless-shell> <axe.min.js>   → writes browser.log + shots/
// What it does per frame and width: loads the page at #frame (only that frame
// shows), runs axe-core (wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa; contrast
// and target size included), measures horizontal overflow, lists every
// interactive element under 24×24 that is not an inline text link, and saves a
// screenshot of the frame. At 1280 dark it also walks the keyboard: Tab through
// the frame, recording each focus stop, its outline, and whether anything covers
// it. On the four reference ceremonies it presses the hold by keyboard: an early
// Space release sends nothing, Enter sends nothing, a full 900ms Space-hold moves
// on; and under reduced motion the ring keeps its 900ms.
import { spawn } from 'node:child_process'
import { readFileSync, existsSync, mkdirSync, writeFileSync, readdirSync, rmSync } from 'node:fs'
import { setTimeout as sleep } from 'node:timers/promises'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const [, , shell, axePath, only] = process.argv
const axe = readFileSync(axePath, 'utf8')
const SHOTS = path.join(HERE, 'shots')
mkdirSync(SHOTS, { recursive: true })
const log = []
const say = (s) => { log.push(s); console.log(s) }

const profile = `${process.env.TMPDIR}/v1drv${process.pid}`
mkdirSync(profile, { recursive: true })
const child = spawn(shell, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote', '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank'],
  { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: ['ignore', 'ignore', 'pipe'] })
let err = ''; child.stderr.on('data', (d) => { err += d })
const end = (code) => { try { ws?.close() } catch {} child.kill(); try { rmSync(profile, { recursive: true, force: true }) } catch {} ; process.exit(code) }
let port
for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (existsSync(f)) port = readFileSync(f, 'utf8').split('\n')[0] }
if (!port) { console.log('NO DEBUG PORT', err.slice(0, 600)); end(2) }
const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
var ws = new WebSocket(targets.find((t) => t.type === 'page').webSocketDebuggerUrl)
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej })
let id = 0; const waiters = new Map()
ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && waiters.has(d.id)) { waiters.get(d.id)(d); waiters.delete(d.id) } }
const send = (method, params = {}) => new Promise((res) => { const i = ++id; waiters.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
const ev = async (expr) => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 300)); return r.result?.result?.value }
const key = async (type, k, code, vk) => send('Input.dispatchKeyEvent', { type, key: k, code, windowsVirtualKeyCode: vk, text: type === 'keyDown' && k === ' ' ? ' ' : undefined })
await send('Page.enable')
await send('Runtime.enable')

const version = await ev('navigator.userAgent')
say(`ENGINE   ${version}`)
say(`AXE      ${/axe v([\d.]+)/.exec(axe.slice(0, 200))?.[1] || 'axe-core'} · tags wcag2a wcag2aa wcag21a wcag21aa wcag22aa`)

// every frame, by page, from the HTML itself
const pages = readdirSync(HERE).filter((f) => f.endsWith('.html') && f !== 'states.html').sort()
const frames = []
for (const p of pages) {
  const html = readFileSync(path.join(HERE, p), 'utf8')
  for (const m of html.matchAll(/<article class="framebox" id="([^"]+)"/g)) frames.push({ page: p, id: m[1] })
}
const list = only ? frames.filter((f) => f.id.startsWith(only)) : frames
say(`FRAMES   ${list.length} (of ${frames.length})`)

const PROBE = `(() => {
  const box = document.querySelector('.framebox:target'); if (!box) return { error: 'no target' };
  const vis = (e) => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' };
  const ctl = [...box.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,summary')].filter(vis);
  const small = [];
  for (const e of ctl) {
    const r = e.getBoundingClientRect();
    if (r.width >= 24 && r.height >= 24) continue;
    const inline = e.tagName === 'A' && getComputedStyle(e).display === 'inline' && e.parentElement && /\\S/.test((e.parentElement.textContent || '').replace(e.textContent, ''));
    const radio = e.type === 'radio';
    small.push((inline ? 'inline-link ' : radio ? 'radio ' : '') + e.tagName.toLowerCase() + ' ' + Math.round(r.width) + 'x' + Math.round(r.height) + ' "' + (e.textContent || e.value || e.id).trim().slice(0, 30) + '"');
  }
  const r = box.getBoundingClientRect();
  return { overflowX: document.documentElement.scrollWidth > innerWidth, scrollWidth: document.documentElement.scrollWidth, innerWidth, height: Math.round(r.height + window.scrollY), top: Math.round(r.top + window.scrollY), small };
})()`
const AXE = `axe.run(document.querySelector('.framebox:target'), { runOnly: { type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa'] }, resultTypes: ['violations','incomplete'] }).then(r => ({ v: r.violations.map(v => v.id + '×' + v.nodes.length + ' ' + v.nodes.slice(0,2).map(n => n.target.join(' ')).join(' | ')), i: r.incomplete.map(v => v.id + '×' + v.nodes.length) }))`
const TAB = `(() => { const e = document.activeElement; const box = document.querySelector('.framebox:target'); if (!e || e === document.body) return { tag: 'BODY' };
  const r = e.getBoundingClientRect(); const cs = getComputedStyle(e);
  const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
  const top = (cy >= 0 && cy < innerHeight) ? document.elementFromPoint(cx, cy) : null;
  return { tag: e.tagName.toLowerCase() + (e.type ? ':' + e.type : ''), text: (e.getAttribute('aria-label') || e.textContent || e.value || e.id || '').trim().replace(/\\s+/g, ' ').slice(0, 48), inFrame: !!(box && box.contains(e)), outline: cs.outlineStyle + ' ' + cs.outlineWidth, covered: top ? !(e === top || e.contains(top) || top.contains(e)) : 'offscreen' } })()`


// Contrast, computed here because axe leaves text on the cards' gradient as
// "incomplete": for every element that holds text, its colour (alpha-composited)
// against EVERY stop of the background it sits on, walking up to the first
// opaque colour or gradient. Disabled and aria-disabled controls are exempt (1.4.3).
const CONTRAST = `(() => {
  const box = document.querySelector('.framebox:target'); if (!box) return null;
  const parse = (c) => { const m = c.match(/rgba?\\(([^)]+)\\)/); if (!m) return null; const p = m[1].split(/[ ,\\/]+/).filter(Boolean).map(Number); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 } };
  const lin = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4) };
  const L = (c) => 0.2126 * lin(c.r) + 0.7152 * lin(c.g) + 0.0722 * lin(c.b);
  const over = (f, b) => ({ r: f.r * f.a + b.r * (1 - f.a), g: f.g * f.a + b.g * (1 - f.a), b: f.b * f.a + b.b * (1 - f.a), a: 1 });
  const ratio = (a, b) => { const x = L(a), y = L(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05) };
  function grounds(el) {
    for (let e = el; e; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.backgroundImage && cs.backgroundImage.includes('gradient')) return [...cs.backgroundImage.matchAll(/rgba?\\([^)]+\\)/g)].map(m => parse(m[0]));
      const bg = parse(cs.backgroundColor); if (bg && bg.a >= 0.99) return [bg];
    }
    return [parse(getComputedStyle(document.body).backgroundColor) || { r: 0, g: 0, b: 0, a: 1 }];
  }
  let min = 99, minAt = '', fails = [];
  for (const el of box.querySelectorAll('*')) {
    if (![...el.childNodes].some(n => n.nodeType === 3 && /\\S/.test(n.textContent))) continue;
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
    if (el.closest('[aria-disabled="true"],:disabled,[hidden]')) continue;
    const cs = getComputedStyle(el); if (cs.visibility === 'hidden') continue;
    const fg = parse(cs.color); if (!fg) continue;
    const size = parseFloat(cs.fontSize), bold = +cs.fontWeight >= 600;
    const need = (size >= 24 || (bold && size >= 18.66)) ? 3 : 4.5;
    for (const g of grounds(el)) {
      const k = ratio(over(fg, g), g);
      if (k < min) { min = k; minAt = el.tagName.toLowerCase() + '.' + el.className + ' "' + el.textContent.trim().slice(0, 24) + '"' }
      if (k < need) fails.push(el.tagName.toLowerCase() + '.' + el.className + ' ' + k.toFixed(2) + ' "' + el.textContent.trim().slice(0, 30) + '"')
    }
  }
  return { min: +min.toFixed(2), minAt, fails: [...new Set(fails)].slice(0, 6) };
})()`

let current = ''
async function go(f, width) {
  const url = `file://${path.join(HERE, f.page)}#${f.id}`
  if (current !== f.page + width) {
    await send('Page.navigate', { url }); await sleep(450); current = f.page + width
    await ev(axe + '; 0')
  } else {
    await ev(`location.hash = ${JSON.stringify('#' + f.id)}; 0`); await sleep(80)
  }
  await ev(`window.scrollTo(0, 0); 0`)
}

const totals = { minContrast: [99, ''], contrastFails: 0, states: 0, runs: 0, violations: 0, incomplete: new Map(), overflow: 0, small: 0, tabIssues: 0 }
for (const [scheme, widths] of [['dark', [1280, 640, 320]], ['light', [1280]]]) {
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: scheme }] })
  for (const width of widths) {
    await send('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile: width < 500 })
    current = ''
    say(`\n── ${scheme} · ${width} CSS px ──`)
    for (const f of list) {
      await go(f, width)
      const p = await ev(PROBE)
      const a = await ev(AXE)
      const c = await ev(CONTRAST)
      if (c && c.min < totals.minContrast[0]) totals.minContrast = [c.min, `${f.id} ${scheme} ${width}: ${c.minAt}`]
      if (c && c.fails.length) totals.contrastFails += c.fails.length
      totals.runs++
      if (scheme === 'dark' && width === 1280) totals.states++
      totals.violations += a.v.length
      for (const i of a.i) { const k = i.split('×')[0]; totals.incomplete.set(k, (totals.incomplete.get(k) || 0) + 1) }
      if (p.overflowX) totals.overflow++
      const realSmall = (p.small || []).filter((s) => !s.startsWith('inline-link'))
      totals.small += realSmall.length
      const flag = [a.v.length ? `AXE ${a.v.join(' ; ')}` : '', c && c.fails.length ? `CONTRAST ${c.fails.join(' ; ')}` : '', p.overflowX ? `OVERFLOW ${p.scrollWidth}>${p.innerWidth}` : '', realSmall.length ? `SMALL ${realSmall.join(' ; ')}` : ''].filter(Boolean).join(' · ')
      say(`${f.id.padEnd(34)} ${flag || 'ok'}${a.i.length ? `   (incomplete: ${a.i.join(', ')})` : ''}`)
      if (scheme === 'dark' || width === 1280) {
        const h = Math.min(p.height - p.top + 8, 6000)
        const shot = await send('Page.captureScreenshot', { format: 'jpeg', quality: 72, captureBeyondViewport: true, clip: { x: 0, y: Math.max(0, p.top - 8), width, height: Math.max(h, 200), scale: 1 } })
        if (shot.result?.data) writeFileSync(path.join(SHOTS, `${f.id}--${scheme}-${width}.jpg`), Buffer.from(shot.result.data, 'base64'))
      }
    }
  }
}

// the keyboard path, at 1280 dark: Tab from the frame's heading through the frame
await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'dark' }] })
await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false })
say('\n── keyboard path, 1280 dark: Tab from the frame heading (first 40 stops) ──')
current = ''
const tabLog = []
for (const f of list) {
  await go(f, 'kb')
  await ev(`(document.getElementById(${JSON.stringify(f.id + '-h')}) || document.body).focus(); 0`)
  const stops = []
  for (let i = 0; i < 40; i++) {
    await key('keyDown', 'Tab', 'Tab', 9); await key('keyUp', 'Tab', 'Tab', 9)
    const s = await ev(TAB)
    if (!s.inFrame) break
    stops.push(s)
    if (s.outline.startsWith('none') || s.covered === true) totals.tabIssues++
  }
  tabLog.push(`${f.id}: ${stops.length} stops · ${stops.map((s) => `${s.tag}${s.outline.startsWith('none') ? '[NO RING]' : ''}${s.covered === true ? '[COVERED]' : ''} "${s.text}"`).join(' → ')}`)
}
for (const t of tabLog) say(t)

// the hold, by keyboard, on the four reference ceremonies (and under reduced motion)
say('\n── the hold by keyboard ──')
const HOLDS = [['appeal-room.html', 'AP-3--ready', 'ap3ready-hold'], ['handoffs.html', 'OA-12--ready', 'o12y2-hold'], ['lastinch.html', 'FU-2--rest', 'fu2b-r0-t-hold'], ['correction-room.html', 'OA-10--ready', 'oa10y-hold']]
for (const reduce of [false, true]) {
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'dark' }, { name: 'prefers-reduced-motion', value: reduce ? 'reduce' : 'no-preference' }] })
  for (const [pg, fid, hid] of HOLDS) {
    current = ''
    await go({ page: pg, id: fid }, 'hold' + reduce)
    const focus = await ev(`(() => { const b = document.getElementById(${JSON.stringify(hid)}); if (!b) return 'missing'; b.focus(); return document.activeElement === b ? 'focused' : 'not focused' })()`)
    const h0 = await ev('location.hash')
    await key('keyDown', 'Enter', 'Enter', 13); await key('keyUp', 'Enter', 'Enter', 13); await sleep(1100)
    const afterEnter = await ev('location.hash')
    await key('keyDown', ' ', 'Space', 32); await sleep(400)
    const ring = await ev(`(() => { const r = document.querySelector('#${hid} .holdring'); const cs = getComputedStyle(r); return cs.animationName + ' ' + cs.animationDuration })()`)
    await key('keyUp', ' ', 'Space', 32); await sleep(900)
    const afterEarly = await ev('location.hash')
    await key('keyDown', ' ', 'Space', 32); await sleep(1050); await key('keyUp', ' ', 'Space', 32); await sleep(150)
    const afterHold = await ev('location.hash')
    const ok = afterEnter === h0 && afterEarly === h0 && afterHold !== h0
    say(`${reduce ? 'reduced-motion ' : ''}${fid}: ${focus}; Enter → ${afterEnter === h0 ? 'nothing' : 'MOVED ' + afterEnter}; ring while held ${ring}; released at 400ms → ${afterEarly === h0 ? 'nothing sent' : 'MOVED ' + afterEarly}; held 1050ms → ${afterHold}  ${ok ? 'PASS' : 'FAIL'}`)
    if (!ok) totals.tabIssues++
  }
}

say('\n── summary ──')
say(`states checked: ${totals.states} · axe runs: ${totals.runs} (197 frames × 1280/640/320 dark + 1280 light) · violations: ${totals.violations}`)
say(`incomplete (not passes): ${[...totals.incomplete].map(([k, v]) => `${k} in ${v} runs`).join(', ') || 'none'}`)
say(`own contrast check (every text element against every stop of its ground, both schemes): failures ${totals.contrastFails} · lowest ratio ${totals.minContrast[0]} at ${totals.minContrast[1]}`)
say(`horizontal overflow: ${totals.overflow} runs · controls under 24×24 that are not inline links: ${totals.small} · keyboard or hold issues: ${totals.tabIssues}`)
say('WHAT THIS DOES NOT SHOW: one headless Chromium process is not how a member’s or an operator’s browser runs; WebKit (what an iPhone runs) and Firefox were not checked; no screen reader was run (names, roles and live regions are checked by axe, not heard); contrast is axe’s computation on the rendered page, in two emulated colour schemes.')
writeFileSync(path.join(HERE, 'browser.log'), log.join('\n') + '\n')
end(0)
