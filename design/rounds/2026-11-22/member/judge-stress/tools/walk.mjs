// Judge's own engine walk (stress lens). Extended from scratchpad/tools/browser-drive-proof.mjs.
// One chrome-headless-shell process, driven over DevTools with Node's fetch and WebSocket.
// Usage: node walk.mjs <shell> <variantDir> <axe.min.js> <outDir> [pageFilter]
// Writes <outDir>/<variant>.json and screenshots under <outDir>/../shots/<variant>/.
import { spawn } from 'node:child_process'
import { readFileSync, existsSync, mkdirSync, writeFileSync, readdirSync } from 'node:fs'
import { setTimeout as sleep } from 'node:timers/promises'
import { basename, resolve, join } from 'node:path'

const [, , shell, variantDirArg, axePath, outDirArg, filter] = process.argv
const variantDir = resolve(variantDirArg)
const outDir = resolve(outDirArg)
const vname = basename(variantDir)
const shotDir = resolve(outDir, '..', 'shots', vname)
mkdirSync(shotDir, { recursive: true })
const axeSrc = readFileSync(axePath, 'utf8')

const profile = `${process.env.TMPDIR}/judge-stress-${vname}-${process.pid}`
mkdirSync(profile, { recursive: true })
const child = spawn(shell, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote',
  '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank'],
  { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: ['ignore', 'ignore', 'pipe'] })
let err = ''; child.stderr.on('data', d => { err += d })
let port
for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (existsSync(f)) port = readFileSync(f, 'utf8').split('\n')[0] }
if (!port) { console.log('NO DEBUG PORT', err.slice(0, 600)); child.kill(); process.exit(2) }
const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
const ws = new WebSocket(targets.find(t => t.type === 'page').webSocketDebuggerUrl)
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej })
let id = 0; const waiters = new Map(); const events = []
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && waiters.has(d.id)) { waiters.get(d.id)(d); waiters.delete(d.id) } else if (d.method) { events.push(d) } }
const send = (method, params = {}) => new Promise(res => { const i = ++id; waiters.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
const evalJs = async expr => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }); if (r.result?.exceptionDetails) return { __error: r.result.exceptionDetails.exception?.description?.slice(0, 300) }; return r.result?.result?.value }
await send('Page.enable')
await send('Runtime.enable')

async function load(url) {
  events.length = 0
  await send('Page.navigate', { url })
  for (let i = 0; i < 100; i++) { if (events.some(e => e.method === 'Page.loadEventFired')) break; await sleep(20) }
  await sleep(120)
}
async function tab(shift = false) {
  const mod = shift ? 8 : 0
  await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9, modifiers: mod })
  await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9, modifiers: mod })
}

// What the focused element is, whether its ring is drawn, whether it is on screen and not covered.
const DESCRIBE_FOCUS = `(() => {
  const e = document.activeElement
  if (!e || e === document.body || e === document.documentElement) return { tag: e ? e.tagName : null, body: true }
  const r = e.getBoundingClientRect(); const cs = getComputedStyle(e)
  const cx = Math.min(Math.max(r.left + r.width / 2, 0), innerWidth - 1), cy = Math.min(Math.max(r.top + Math.min(r.height, 20) / 2, 0), innerHeight - 1)
  const hit = document.elementFromPoint(cx, cy)
  const covered = !(hit && (hit === e || e.contains(hit) || hit.contains(e)))
  const inView = r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth
  const all = [...document.querySelectorAll('a[href],button,input,textarea,select,summary,[tabindex]')]
  return { tag: e.tagName, text: (e.getAttribute('aria-label') || e.textContent || e.value || '').trim().replace(/\\s+/g, ' ').slice(0, 70),
    href: e.getAttribute('href'), type: e.type || null, disabled: !!e.disabled, ariaDisabled: e.getAttribute('aria-disabled'),
    idx: all.indexOf(e), x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height),
    outline: cs.outlineStyle + ' ' + cs.outlineWidth + ' off ' + cs.outlineOffset, outlineColor: cs.outlineColor,
    ring: cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) >= 2, shadow: cs.boxShadow !== 'none' ? cs.boxShadow.slice(0, 60) : null,
    inView, covered, hit: hit ? hit.tagName + '.' + (hit.className || '') : null }
})()`

const MEASURE = `(() => {
  const iw = innerWidth
  const sw = document.documentElement.scrollWidth
  const over = []
  for (const el of document.querySelectorAll('body *')) {
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue
    const cs = getComputedStyle(el); if (cs.visibility === 'hidden') continue
    if (r.right > iw + 1 || r.left < -1) { over.push(el.tagName + '.' + (el.className || '') + ' ' + Math.round(r.left) + '..' + Math.round(r.right)); if (over.length > 6) break }
  }
  const y = sel => { const el = document.querySelector(sel); if (!el) return null; const r = el.getBoundingClientRect(); return Math.round(r.top + scrollY) }
  const main = document.querySelector('main')
  const acts = main ? [...main.querySelectorAll('button, input[type=submit], textarea, input:not([type=hidden])')].filter(b => b.offsetParent !== null) : []
  const firstAct = acts[0] ? { tag: acts[0].tagName, text: (acts[0].textContent || acts[0].getAttribute('aria-label') || acts[0].name || '').trim().slice(0, 50), y: Math.round(acts[0].getBoundingClientRect().top + scrollY), disabled: !!acts[0].disabled } : null
  const tels = [...document.querySelectorAll('a[href^="tel:"]')]
  const telSizes = tels.map(t => { const r = t.getBoundingClientRect(); return { n: t.getAttribute('href'), w: Math.round(r.width), h: Math.round(r.height), y: Math.round(r.top + scrollY) } })
  // controls under 24x24 that are not inline links inside running text
  const small = []
  for (const c of document.querySelectorAll('a[href],button,input,textarea,select,summary')) {
    if (c.closest('.proto, nav.proto')) continue
    const r = c.getBoundingClientRect(); if (!r.width && !r.height) continue
    if (r.width >= 24 && r.height >= 24) continue
    const cs = getComputedStyle(c)
    const inlineInText = c.tagName === 'A' && cs.display === 'inline' && c.parentElement && (c.parentElement.textContent.trim().length > c.textContent.trim().length + 2)
    small.push({ tag: c.tagName, text: c.textContent.trim().slice(0, 30), w: Math.round(r.width), h: Math.round(r.height), inlineInText })
  }
  const h1 = document.querySelector('h1')
  const status = [...document.querySelectorAll('[role=status],[aria-live],[role=alert]')].map(s => ({ role: s.getAttribute('role'), live: s.getAttribute('aria-live'), text: s.textContent.trim().slice(0, 80) }))
  const regs = document.querySelectorAll('[data-register]').length
  const disabledButtons = [...document.querySelectorAll('button[disabled], input[disabled], textarea[readonly], textarea[disabled], [aria-disabled=true]')].map(b => b.tagName + ':' + (b.textContent || b.value || '').trim().slice(0, 30))
  const bg = getComputedStyle(document.body).backgroundColor, rootBg = getComputedStyle(document.documentElement).backgroundColor
  return { iw, sw, overflowX: sw > iw, over, h1: h1 ? { text: h1.textContent.trim().slice(0, 90), y: y('h1') } : null, firstTelY: telSizes[0] ? telSizes[0].y : null, telSizes,
    firstAct, docH: document.documentElement.scrollHeight, small, status, regs, disabledButtons, bg, rootBg, title: document.title,
    focusOnLoad: (() => { const e = document.activeElement; return e && e !== document.body ? e.tagName + ':' + (e.textContent || '').trim().slice(0, 60) : 'body' })() }
})()`

const pages = readdirSync(join(variantDir, 'pages')).filter(f => f.endsWith('.html')).filter(f => !filter || f.includes(filter)).sort()
const configs = [
  { w: 1280, h: 800, scheme: 'dark' },
  { w: 640, h: 800, scheme: 'dark' },
  { w: 320, h: 640, scheme: 'dark' },
  { w: 320, h: 640, scheme: 'light' },
]
const results = {}
const t0 = Date.now()
for (const p of pages) {
  const url = 'file://' + join(variantDir, 'pages', p)
  const state = p.replace(/\.html$/, '')
  results[state] = {}
  for (const c of configs) {
    const key = `${c.w}-${c.scheme}`
    await send('Emulation.setDeviceMetricsOverride', { width: c.w, height: c.h, deviceScaleFactor: 1, mobile: c.w <= 640 })
    await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: c.scheme }, { name: 'prefers-reduced-motion', value: 'no-preference' }] })
    await load(url)
    const m = await evalJs(MEASURE)
    // the keyboard path from the top of the page
    await evalJs(`(() => { document.activeElement && document.activeElement.blur && document.activeElement.blur(); scrollTo(0,0); document.body.setAttribute('tabindex','-1'); document.body.focus(); document.body.removeAttribute('tabindex'); return 1 })()`)
    const path = []
    for (let i = 0; i < 45; i++) {
      await tab()
      const f = await evalJs(DESCRIBE_FOCUS)
      if (!f || f.body) { path.push({ end: true }); break }
      if (path.length && path[0].idx === f.idx && path[0].text === f.text) break
      path.push(f)
    }
    // axe inside the engine
    await evalJs(axeSrc + '; 0')
    const axe = await evalJs(`axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa'] }, resultTypes: ['violations','incomplete'] }).then(r => ({ v: r.violations.map(v => ({ id: v.id, n: v.nodes.length, t: v.nodes.slice(0,3).map(n => n.target.join(' ') + ' :: ' + (n.failureSummary||'').slice(0,160)) })), inc: r.incomplete.map(v => ({ id: v.id, n: v.nodes.length, why: v.nodes.slice(0,2).map(n => (n.any[0]||{}).message || '').map(s => s.slice(0,90)) })), contrastRan: true }))`)
    // screenshots: viewport for every config, full page at 320 dark
    const shotName = `${state}@${c.w}-${c.scheme}`
    const vp = await send('Page.captureScreenshot', { format: c.w === 320 ? 'png' : 'jpeg', quality: c.w === 320 ? undefined : 70 })
    if (vp.result?.data) writeFileSync(join(shotDir, shotName + (c.w === 320 ? '.png' : '.jpg')), Buffer.from(vp.result.data, 'base64'))
    if (c.w === 320 && c.scheme === 'dark') {
      const lm = await send('Page.getLayoutMetrics')
      const H = Math.min(Math.ceil(lm.result.cssContentSize.height), 8000)
      const full = await send('Page.captureScreenshot', { format: 'jpeg', quality: 72, captureBeyondViewport: true, clip: { x: 0, y: 0, width: 320, height: H, scale: 1 } })
      if (full.result?.data) writeFileSync(join(shotDir, `${state}@320-dark-full.jpg`), Buffer.from(full.result.data, 'base64'))
    }
    results[state][key] = { m, path, axe }
  }
  // scripts off, 320 dark: the same words?
  await send('Emulation.setDeviceMetricsOverride', { width: 320, height: 640, deviceScaleFactor: 1, mobile: true })
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'dark' }] })
  await load(url)
  const withScript = await evalJs(`document.body.innerText`)
  await send('Emulation.setScriptExecutionDisabled', { value: true })
  await load(url)
  const noScript = await evalJs(`document.body.innerText`)
  const noScriptForms = await evalJs(`[...document.forms].map(f => ({ method: f.getAttribute('method'), action: f.getAttribute('action'), buttons: [...f.querySelectorAll('button')].map(b => b.type + ':' + b.textContent.trim().slice(0,30)) }))`)
  await send('Emulation.setScriptExecutionDisabled', { value: false })
  const a = (withScript || '').split('\n').map(s => s.trim()).filter(Boolean), b = (noScript || '').split('\n').map(s => s.trim()).filter(Boolean)
  results[state].scriptOff = { onlyWithScript: a.filter(x => !b.includes(x)).slice(0, 6), onlyWithout: b.filter(x => !a.includes(x)).slice(0, 6), forms: noScriptForms }
  process.stdout.write(`${vname} ${state} ${Math.round((Date.now() - t0) / 1000)}s\n`)
}
writeFileSync(join(outDir, `${vname}${filter ? '-' + filter : ''}.json`), JSON.stringify(results, null, 1))
console.log('DONE', vname, Object.keys(results).length, 'pages', Math.round((Date.now() - t0) / 1000), 's', navigator.userAgent)
ws.close(); child.kill()
