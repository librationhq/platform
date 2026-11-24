// The member's first screen, with the register notes and the prototype strips hidden (they are scaffolding):
// at 320 x 568 (a small phone) and 320 x 640, where do the h1, the first sentence of the state and the act stand,
// what is the page height, and what does the first screen show (screenshot).
// Usage: node clean-first-screen.mjs <shell> <outDir> <variantDir>...
import { spawn } from 'node:child_process'
import { readFileSync, existsSync, mkdirSync, writeFileSync, readdirSync } from 'node:fs'
import { setTimeout as sleep } from 'node:timers/promises'
import { basename, resolve, join } from 'node:path'
const [, , shell, outDirArg, ...vdirs] = process.argv
const outDir = resolve(outDirArg)
const profile = `${process.env.TMPDIR}/judge-clean-${process.pid}`
mkdirSync(profile, { recursive: true })
const child = spawn(shell, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote', '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank'],
  { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: ['ignore', 'ignore', 'pipe'] })
let port
for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (existsSync(f)) port = readFileSync(f, 'utf8').split('\n')[0] }
if (!port) { console.log('NO PORT'); child.kill(); process.exit(2) }
const version = await (await fetch(`http://127.0.0.1:${port}/json/version`)).json()
const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
const ws = new WebSocket(targets.find(t => t.type === 'page').webSocketDebuggerUrl)
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej })
let id = 0; const waiters = new Map(); const events = []
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && waiters.has(d.id)) { waiters.get(d.id)(d); waiters.delete(d.id) } else if (d.method) events.push(d) }
const send = (method, params = {}) => new Promise(res => { const i = ++id; waiters.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
const evalJs = async expr => (await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true })).result?.result?.value
await send('Page.enable')
const HIDE = `(() => { const st = document.createElement('style'); st.textContent = '[data-register], .reg, .proto, nav.proto, [aria-label^="Prototype"], .protonote { display: none !important }'; document.head.appendChild(st); scrollTo(0,0); return 1 })()`
const MEASURE = `(() => {
  const Y = el => el ? Math.round(el.getBoundingClientRect().top + scrollY) : null
  const main = document.querySelector('main')
  const h1 = document.querySelector('h1')
  // the first sentence of the state: the first element inside main after the h1 that carries a data-w id other than the page's routine ones
  const ws = main ? [...main.querySelectorAll('[data-w],[data-his]')].filter(e => e.offsetParent !== null && !['B-RC-TITLE','B-RP-TITLE','P-RP-ID','MARK-SENTENCE'].includes(e.getAttribute('data-w')) && !e.closest('h1')) : []
  const first = ws[0]
  const acts = main ? [...main.querySelectorAll('button, textarea, input:not([type=hidden]), summary')].filter(b => b.offsetParent !== null) : []
  const tels = [...document.querySelectorAll('a[href^="tel:"]')].map(t => { const r = t.getBoundingClientRect(); return t.getAttribute('href').slice(4) + ':' + Math.round(r.width) + 'x' + Math.round(r.height) + '@' + Math.round(r.top + scrollY) })
  const header = document.querySelector('header'); const hb = header ? Math.round(header.getBoundingClientRect().bottom + scrollY) : null
  return { headerBottom: hb, h1: Y(h1), first: first ? { id: first.getAttribute('data-w') || first.getAttribute('data-his'), y: Y(first), text: first.textContent.trim().slice(0, 60) } : null,
    act: acts[0] ? { y: Y(acts[0]), text: (acts[0].textContent || acts[0].getAttribute('aria-label') || acts[0].id || '').trim().slice(0, 40), tag: acts[0].tagName } : null,
    H: document.documentElement.scrollHeight, tels }
})()`
const want = process.env.STATES ? process.env.STATES.split(',') : null
const res = {}
for (const vd of vdirs) {
  const vname = basename(resolve(vd))
  const shotDir = join(outDir, '..', 'shots', 'clean', vname); mkdirSync(shotDir, { recursive: true })
  res[vname] = {}
  const pages = readdirSync(join(resolve(vd), 'pages')).filter(f => f.endsWith('.html')).sort()
  for (const p of pages) {
    const s = p.replace('.html', '')
    if (want && !want.includes(s)) continue
    res[vname][s] = {}
    for (const [w, h, scheme] of [[320, 568, 'dark'], [320, 568, 'light']]) {
      await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 2, mobile: true })
      await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: scheme }] })
      events.length = 0
      await send('Page.navigate', { url: 'file://' + join(resolve(vd), 'pages', p) })
      for (let i = 0; i < 100; i++) { if (events.some(e => e.method === 'Page.loadEventFired')) break; await sleep(20) }
      await sleep(80)
      await evalJs(HIDE); await sleep(30)
      // where focus is on load, and keep it (the script may have moved it): scroll to where the browser put it
      if (scheme === 'dark') res[vname][s] = await evalJs(MEASURE)
      const shot = await send('Page.captureScreenshot', { format: 'png' })
      writeFileSync(join(shotDir, `${s}@320x568-${scheme}.png`), Buffer.from(shot.result.data, 'base64'))
    }
  }
}
writeFileSync(join(outDir, 'clean-first-screen.json'), JSON.stringify({ browser: version.Browser, res }, null, 1))
console.log('DONE', version.Browser)
ws.close(); child.kill()
