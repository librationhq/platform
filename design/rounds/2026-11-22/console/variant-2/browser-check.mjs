// browser-check.mjs — every state of variant 2 in a real engine (Chrome
// Headless Shell 159, one process), driven over its DevTools port with Node's
// own fetch and WebSocket. Extended from scratchpad/tools/browser-drive-proof.mjs.
//
// For every page, at 1280, 640 and 320 CSS pixels (dark), and at 1280 light:
//   axe-core (wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa; contrast and
//   target size measured by the engine); horizontal overflow of the page and
//   of every frame; a screenshot of every frame (JPEG) and of the live room.
// Then four keyboard walks through the live room, by Tab, Space and typed
// text only, recording each step.
//
//   node browser-check.mjs > browser.log
// WHAT THIS DOES NOT SHOW: one --single-process headless shell is not how a
// member's or an operator's browser runs; WebKit (what an iPhone runs) and
// Firefox were not checked; no screen reader was run (the walks read names,
// roles and live regions from the DOM and the accessibility tree, not speech).
import { spawn } from 'node:child_process'
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { setTimeout as sleep } from 'node:timers/promises'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const SHELL = '[home]'
const AXE = fs.readFileSync('[home]', 'utf8')
const SHOTS = path.join(HERE, 'shots')
const ONLY = process.argv[2] // optional: one page
fs.mkdirSync(SHOTS, { recursive: true })

const profile = `${process.env.TMPDIR}/v2drv${process.pid}`
fs.mkdirSync(profile, { recursive: true })
const child = spawn(SHELL, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--allow-file-access-from-files', 'about:blank'],
  { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: ['ignore', 'ignore', 'pipe'] })
let err = ''; child.stderr.on('data', (d) => { err += d })
let port
for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (fs.existsSync(f)) port = fs.readFileSync(f, 'utf8').split('\n')[0] }
if (!port) { console.log('NO DEBUG PORT', err.slice(0, 600)); child.kill(); process.exit(2) }
const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
const ws = new WebSocket(targets.find((t) => t.type === 'page').webSocketDebuggerUrl)
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej })
let id = 0; const waiters = new Map()
ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && waiters.has(d.id)) { waiters.get(d.id)(d); waiters.delete(d.id) } }
const send = (method, params = {}) => new Promise((res) => { const i = ++id; waiters.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
const ev = async (expr) => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 400)); return r.result?.result?.value }
const key = async (k, o = {}) => {
  const map = { Tab: ['Tab', 9], ' ': ['Space', 32], Enter: ['Enter', 13], Escape: ['Escape', 27], ArrowDown: ['ArrowDown', 40] }
  const [code, vk] = map[k]
  const mods = o.shift ? 8 : 0
  await send('Input.dispatchKeyEvent', { type: 'rawKeyDown', key: k, code, windowsVirtualKeyCode: vk, modifiers: mods })
  if (k === ' ' || k === 'Enter') await send('Input.dispatchKeyEvent', { type: 'char', key: k, text: k === ' ' ? ' ' : '\r', modifiers: mods })
  if (o.hold) await sleep(o.hold)
  await send('Input.dispatchKeyEvent', { type: 'keyUp', key: k, code, windowsVirtualKeyCode: vk, modifiers: mods })
}
const type = (text) => send('Input.insertText', { text })
await send('Page.enable')
await send('Runtime.enable')


// measured contrast: every element that holds text, against the ground it is
// painted on (gradient stops each checked; translucent inks blended; an
// ancestor's opacity applied). axe leaves gradient grounds "incomplete", so
// this is the measurement for them. Inactive (aria-disabled) holds are
// reported apart: WCAG 1.4.3 exempts inactive components.
const CONTRAST = `(() => {
  const parse = (c) => { const m = /rgba?\\(([^)]+)\\)/.exec(c); if (!m) return null; const p = m[1].split(/[\\s,\\/]+/).filter(Boolean).map(Number); return [p[0], p[1], p[2], p[3] === undefined ? 1 : p[3]] }
  const over = (fg, bg) => { const a = fg[3]; return [fg[0]*a + bg[0]*(1-a), fg[1]*a + bg[1]*(1-a), fg[2]*a + bg[2]*(1-a), 1] }
  const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4) }; return 0.2126*f(c[0]) + 0.7152*f(c[1]) + 0.0722*f(c[2]) }
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05) }
  function grounds(el) {
    const layers = []
    for (let e = el; e; e = e.parentElement) {
      const cs = getComputedStyle(e)
      if (cs.backgroundImage && cs.backgroundImage !== 'none') { const st = [...cs.backgroundImage.matchAll(/rgba?\\([^)]+\\)/g)].map((m) => parse(m[0])); if (st.length) { layers.push(st); if (st.every((x) => x[3] === 1)) break } }
      const bc = parse(cs.backgroundColor); if (bc && bc[3] > 0) { layers.push([bc]); if (bc[3] === 1) break }
    }
    let base = [[255, 255, 255, 1]]
    for (let i = layers.length - 1; i >= 0; i--) { const next = []; for (const s of layers[i]) for (const b of base) next.push(over(s, b)); base = next }
    return base
  }
  const out = { n: 0, min: 99, fails: [], inactive: 0 }
  for (const el of document.querySelectorAll('body *')) {
    if (!/\\S/.test([...el.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join(''))) continue
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue
    const cs = getComputedStyle(el); if (cs.visibility === 'hidden') continue
    let fg = parse(cs.color); if (!fg) continue
    let op = 1, oe = null; for (let e = el; e; e = e.parentElement) { const o = parseFloat(getComputedStyle(e).opacity); if (o < 1) { op *= o; oe = oe || e } }
    const inactive = !!el.closest('[aria-disabled="true"],:disabled')
    let worst = 99
    for (const bg of grounds(el)) {
      let f = over(fg, bg), b = bg
      if (op < 1) { const under = grounds(oe.parentElement)[0]; f = over([...f.slice(0, 3), op], under); b = over([...b.slice(0, 3), op], under) }
      worst = Math.min(worst, ratio(f, b))
    }
    const size = parseFloat(cs.fontSize), bold = parseInt(cs.fontWeight) >= 700
    const need = size >= 24 || (bold && size >= 18.66) ? 3 : 4.5
    if (inactive) { out.inactive++; continue }
    out.n++; out.min = Math.min(out.min, worst)
    if (worst < need) { const s = el.closest('[data-inv]'); out.fails.push((s ? s.getAttribute('data-inv') : '') + ' ' + el.tagName.toLowerCase() + '.' + String(el.className).split(' ')[0] + ' ' + worst.toFixed(2) + ':1 “' + el.textContent.trim().slice(0, 40) + '”') }
  }
  out.min = +out.min.toFixed(2); out.fails = [...new Set(out.fails)]
  return out
})()`

const log = (...a) => console.log(...a)
const pages = fs.readdirSync(HERE).filter((f) => f.endsWith('.html')).filter((f) => !ONLY || f === ONLY).sort()
const widths = [1280, 640, 320]
const summary = { states: 0, axeRuns: 0, violations: [], incomplete: new Set(), overflow: [], frameOverflow: [], shots: 0, contrast: [], contrastMin: 99, contrastN: 0 }

async function load(url, width, scheme) {
  await send('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile: false })
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: scheme || 'dark' }] })
  await send('Page.navigate', { url })
  for (let i = 0; i < 50; i++) { await sleep(100); if (await ev('document.readyState') === 'complete') break }
  await sleep(250)
}
async function axe(where) {
  await ev(AXE + '; 0')
  const r = await ev(`axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa'] }, resultTypes: ['violations','incomplete'] }).then(r => ({
    passes: r.passes.length,
    violations: r.violations.map(v => ({ id: v.id, n: v.nodes.length, where: [...new Set(v.nodes.map(n => { const el = document.querySelector(n.target[0]); const s = el && el.closest('[data-inv]'); return s ? s.getAttribute('data-inv') : n.target[0] }))].slice(0, 8), sample: v.nodes[0] && v.nodes[0].failureSummary.slice(0, 220) })),
    incomplete: r.incomplete.map(v => v.id + '×' + v.nodes.length),
    measured: r.passes.concat(r.violations).filter(v => ['color-contrast','target-size'].includes(v.id)).map(v => v.id)
  }))`)
  summary.axeRuns++
  for (const v of r.violations) summary.violations.push(`${where}: ${v.id} ×${v.n} in ${v.where.join(', ')} — ${v.sample}`)
  for (const i of r.incomplete) summary.incomplete.add(i.split('×')[0])
  return r
}

for (const file of pages) {
  const url = 'file://' + path.join(HERE, file)
  for (const [width, scheme] of [[1280, 'dark'], [640, 'dark'], [320, 'dark'], [1280, 'light']]) {
    await load(url, width, scheme)
    const where = `${file} @${width}${scheme === 'light' ? ' light' : ''}`
    const ov = await ev(`({ iw: innerWidth, sw: document.documentElement.scrollWidth })`)
    if (ov.sw > ov.iw) summary.overflow.push(`${where}: page scrollWidth ${ov.sw} > ${ov.iw}`)
    // every frame: does anything inside it reach past the viewport?
    const fo = await ev(`[...document.querySelectorAll('section[data-inv]')].map(s => { let worst = 0, what = ''; for (const el of s.querySelectorAll('*')) { const r = el.getBoundingClientRect(); if (r.width && r.right > worst) { worst = r.right; what = el.tagName.toLowerCase() + (el.className ? '.' + String(el.className).split(' ')[0] : '') } } return worst > innerWidth + 0.5 ? s.getAttribute('data-inv') + ' (' + what + ' to ' + Math.round(worst) + 'px)' : null }).filter(Boolean)`)
    for (const f of fo) summary.frameOverflow.push(`${where}: ${f}`)
    const a = await axe(where)
    const c = await ev(CONTRAST)
    summary.contrastN += c.n; summary.contrastMin = Math.min(summary.contrastMin, c.min)
    for (const f of c.fails) summary.contrast.push(`${where}: ${f}`)
    log(`CONTRAST ${where}: ${c.n} text elements measured · lowest ${c.min}:1 · under the floor ${c.fails.length} · inactive holds skipped ${c.inactive}`)
    log(`AXE ${where}: ${a.violations.length ? a.violations.map((v) => v.id + '×' + v.n).join(', ') : '0 violations'} · ${a.passes} rules passed · measured: ${[...new Set(a.measured)].join(', ') || 'none'} · incomplete: ${a.incomplete.join(', ') || 'none'} · page ${ov.sw}/${ov.iw}px`)
    if (scheme === 'light') continue
    // screenshots: every frame at this width; the live room's first screen
    const dir = path.join(SHOTS, String(width)); fs.mkdirSync(dir, { recursive: true })
    const secs = await ev(`[...document.querySelectorAll('section[data-inv]')].map(s => { const r = s.getBoundingClientRect(); return { id: s.id, inv: s.getAttribute('data-inv'), y: r.top + scrollY, h: r.height } })`)
    if (file.startsWith('frames-')) summary.states += width === 1280 ? secs.length : 0
    for (const s of secs) {
      const shot = await send('Page.captureScreenshot', { format: 'jpeg', quality: 50, captureBeyondViewport: true, clip: { x: 0, y: s.y, width, height: Math.min(Math.max(s.h, 1), 6000), scale: width === 1280 ? 0.75 : 1 } })
      if (shot.result) { fs.writeFileSync(path.join(dir, `${s.id}.jpg`), Buffer.from(shot.result.data, 'base64')); summary.shots++ }
    }
    if (!file.startsWith('frames-')) {
      const shot = await send('Page.captureScreenshot', { format: 'jpeg', quality: 60 })
      fs.writeFileSync(path.join(dir, `${file.replace('.html', '')}-top.jpg`), Buffer.from(shot.result.data, 'base64')); summary.shots++
    }
  }
}

// ── the keyboard walks, in the live room, at 1280 and again at 320 ──
const desc = `(() => { const e = document.activeElement; if (!e || e === document.body) return 'BODY'; const cs = getComputedStyle(e); const r = e.getBoundingClientRect(); const name = (e.getAttribute('aria-label') || (e.labels && e.labels[0] && e.labels[0].textContent) || e.textContent || e.value || '').replace(/\\s+/g, ' ').trim().slice(0, 70); return e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (e.getAttribute('data-hold') ? '[hold ' + e.getAttribute('data-hold') + ']' : '') + ' “' + name + '” ring:' + cs.outlineStyle + ' ' + cs.outlineWidth + ' ' + Math.round(r.width) + '×' + Math.round(r.height) + (r.bottom < 0 || r.top > innerHeight ? ' OFFSCREEN' : '') })()`
const live = (q) => ev(`[...document.querySelectorAll('[role=status],[role=alert]')].map(e => e.id + ': ' + e.textContent.replace(/\\s+/g,' ').trim().slice(0, 160)).filter(t => ${JSON.stringify(q || '')} ? t.includes(${JSON.stringify(q || '')}) : true)`)
async function tabTo(pred, max = 400) {
  for (let i = 1; i <= max; i++) { await key('Tab'); const ok = await ev(`(() => { const e = document.activeElement; return !!e && (${pred}) })()`); if (ok) return i }
  return -1
}
async function setReply(v) { await ev(`document.getElementById('reply').value = ${JSON.stringify(v)}`) }

for (const width of [1280, 320]) {
  log(`\nWALKS @${width}`)
  const url = 'file://' + path.join(HERE, 'index.html')
  // walk 1 · she contested: answer ap-0102 "should have been", by keyboard
  await load(url, width)
  let n = await tabTo(`e.id === 'L-ap-0102-act-outcome-covered'`)
  log(`walk 1 · ${n} Tab presses from the top to the first answer of ap-0102 → ${await ev(desc)}`)
  await key('ArrowDown') // radios move by arrow
  log(`  ArrowDown selects → ${await ev(desc)} · checked: ${await ev(`document.querySelector('[name="L-ap-0102-act-outcome"]:checked')?.value`)}`)
  n = await tabTo(`e.id === 'L-ap-0102-act-reason'`, 20)
  log(`  ${n} Tab to the reason → ${await ev(desc)}`)
  await type('The Friday lift notice left her endpoint out of its audience')
  n = await tabTo(`e.matches('[data-hold="L-ap-0102-act"]')`, 20)
  log(`  ${n} Tab to the hold → ${await ev(desc)} · aria-disabled=${await ev(`document.activeElement.getAttribute('aria-disabled')`)}`)
  await key('Enter'); await sleep(1100)
  log(`  Enter is swallowed: still listed? ${await ev(`!!document.getElementById('L-ap-0102')`)} · status: ${JSON.stringify(await live('ap-0102'))}`)
  await key(' ', { hold: 400 }); await sleep(900)
  log(`  Space released at 400ms (early): still listed? ${await ev(`!!document.getElementById('L-ap-0102')`)}`)
  await key(' ', { hold: 1000 }); await sleep(1200)
  log(`  Space held 1000ms → listed? ${await ev(`!!document.getElementById('L-ap-0102')`)} · focus → ${await ev(desc)}`)
  log(`  announced: ${JSON.stringify(await live('Answer'))}`)

  // walk 2 · someone may be in danger: claim he-0204, the reply is lost, recover
  await load(url, width)
  await setReply('lost')
  n = await tabTo(`e.id === 'L-he-0204-act-reason'`)
  log(`walk 2 · ${n} Tab presses from the top to the reason of the unclaimed handoff he-0204 → ${await ev(desc)}`)
  await type('I am on the night desk and will follow this through to Campus Safety')
  n = await tabTo(`e.matches('[data-hold="L-he-0204-act"]')`, 10)
  await key(' ', { hold: 1000 }); await sleep(1400)
  log(`  held; the reply was lost → focus ${await ev(desc)} · announced: ${JSON.stringify(await live('not confirmed'))}`)
  await setReply('ok')
  n = await tabTo(`e.matches('[data-replay]')`, 10)
  log(`  ${n} Tab to “Send the same request again” → ${await ev(desc)}`)
  await key('Enter'); await sleep(1400)
  log(`  replayed → owner: ${await ev(`[...document.querySelectorAll('#L-he-0204 .escmeta')].map(e=>e.textContent).join(' ').match(/owner \\S+/)?.[0]`)} · focus ${await ev(desc)} · announced: ${JSON.stringify(await live('Claimed'))}`)

  // walk 3 · twelve people were not reached: find who has which, take one, close it
  await load(url, width)
  const who = await ev(`[...document.querySelectorAll('#L-li .esc')].map(r => r.querySelector('.escwho').textContent + ' ← ' + ((r.querySelector('[data-register="R-18"]')||{}).textContent||'').replace(/FOR THE FOUNDER'S REGISTER R-18 · /,'').replace(/\\s+/g,' ').slice(0,90))`)
  log(`walk 3 · the last inch reads, row by row:\n    ${who.join('\n    ')}`)
  n = await tabTo(`e.matches('[data-hold="L-t-4112-take"]')`)
  log(`  ${n} Tab presses from the top to the take of the twelfth person (loop-res-12) → ${await ev(desc)}`)
  await key(' ', { hold: 1000 }); await sleep(1400)
  log(`  taken → focus ${await ev(desc)} · announced: ${JSON.stringify(await live('follow-up'))}`)
  await type('Called her at the Hargrove Hall desk phone; she has the update')
  n = await tabTo(`e.matches('[data-hold="L-t-4112-close"]')`, 10)
  await key(' ', { hold: 1000 }); await sleep(1400)
  log(`  closed → still listed? ${await ev(`!!document.getElementById('L-t-4112')`)} · focus ${await ev(desc)} · count line: ${await ev(`document.getElementById('L-li-count').textContent`)}`)

  // walk 4 · signing out with words not sent, then back in
  await load(url, width)
  n = await tabTo(`e.id === 'L-ap-0105-act-reason'`)
  await type('Gas reported on level 2; the hold is with Campus Safety')
  await ev(`document.querySelector('[data-signout]').focus()`)
  log(`walk 4 · focus moved to the sign-out (Shift+Tab path not walked) → ${await ev(desc)}`)
  await key('Enter'); await sleep(300)
  log(`  Enter → focus ${await ev(desc)} · alert: ${JSON.stringify(await ev(`document.querySelector('[role=alert]')?.textContent.replace(/\\s+/g,' ').trim()`))}`)
  n = await tabTo(`e.matches('[data-so-drop]')`, 5)
  await key('Enter'); await sleep(1100)
  log(`  signed out → masthead “${await ev(`document.querySelector('.mast .meta').textContent`)}” · focus ${await ev(desc)} · announced: ${JSON.stringify(await live('signed out'))}`)
  n = await tabTo(`e.id === 'L-si-handle'`, 30)
  await type('dean-rivera'); await key('Tab'); await type('sandbox-pass'); await key('Enter'); await sleep(900)
  log(`  signed in again → masthead “${await ev(`document.querySelector('.mast .meta').textContent`)}” · the typed reason kept: ${JSON.stringify(await ev(`document.getElementById('L-ap-0105-act-reason')?.value`))}`)

  // the first twenty Tab stops of the live room, for the order
  await load(url, width)
  const order = []
  for (let i = 0; i < 20; i++) { await key('Tab'); order.push(await ev(desc)) }
  log(`  the first 20 Tab stops:\n    ${order.join('\n    ')}`)
}

log('\nSUMMARY')
log(`pages ${pages.length} · frames drawn ${summary.states} · axe runs ${summary.axeRuns} · screenshots ${summary.shots}`)
log(`axe violations (${summary.violations.length})${summary.violations.length ? '\n  ' + summary.violations.join('\n  ') : ''}`)
log(`measured contrast: ${summary.contrastN} text elements · lowest ${summary.contrastMin}:1 · under 4.5:1 (3:1 large) ${summary.contrast.length}${summary.contrast.length ? '\n  ' + summary.contrast.slice(0, 60).join('\n  ') : ''}`)
log(`axe incomplete, NOT passes: ${[...summary.incomplete].sort().join(', ') || 'none'}`)
log(`page overflow (${summary.overflow.length})${summary.overflow.length ? '\n  ' + summary.overflow.join('\n  ') : ''}`)
log(`frame overflow (${summary.frameOverflow.length})${summary.frameOverflow.length ? '\n  ' + summary.frameOverflow.slice(0, 60).join('\n  ') : ''}`)
log('NOT SHOWN: one --single-process headless shell is not how an operator’s browser runs; WebKit (what an iPhone runs) and Firefox were not checked; no screen reader was run.')
ws.close(); child.kill()
try { fs.rmSync(profile, { recursive: true, force: true }) } catch { /* the engine may still hold it */ }
