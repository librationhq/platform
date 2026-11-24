// Probe: load given states with register notes and prototype strips hidden, at a width/height, and run an expression.
// Usage: node probe.mjs <shell> <w> <h> <expr-file> <variantDir>:<state>[,<state>] ...
import { spawn } from 'node:child_process'
import { readFileSync, existsSync, mkdirSync } from 'node:fs'
import { setTimeout as sleep } from 'node:timers/promises'
import { resolve, join, basename } from 'node:path'
const [, , shell, W, H, exprFile, ...specs] = process.argv
const expr = readFileSync(exprFile, 'utf8')
const profile = `${process.env.TMPDIR}/judge-probe-${process.pid}`; mkdirSync(profile, { recursive: true })
const child = spawn(shell, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote', '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank'], { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: ['ignore', 'ignore', 'pipe'] })
let port; for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (existsSync(f)) port = readFileSync(f, 'utf8').split('\n')[0] }
const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
const ws = new WebSocket(targets.find(t => t.type === 'page').webSocketDebuggerUrl); await new Promise(r => { ws.onopen = r })
let id = 0; const waiters = new Map(); const events = []
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && waiters.has(d.id)) { waiters.get(d.id)(d); waiters.delete(d.id) } else if (d.method) events.push(d) }
const send = (method, params = {}) => new Promise(res => { const i = ++id; waiters.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
await send('Page.enable')
await send('Emulation.setDeviceMetricsOverride', { width: +W, height: +H, deviceScaleFactor: 1, mobile: +W <= 640 })
await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'dark' }] })
for (const spec of specs) {
  const [vd, states] = spec.split(':')
  for (const s of states.split(',')) {
    events.length = 0
    await send('Page.navigate', { url: 'file://' + join(resolve(vd), 'pages', s + '.html') })
    for (let i = 0; i < 100; i++) { if (events.some(e => e.method === 'Page.loadEventFired')) break; await sleep(20) }
    await sleep(80)
    const r = await send('Runtime.evaluate', { expression: `(() => { const st = document.createElement('style'); st.textContent = '[data-register], .reg, .proto, nav.proto, [aria-label^="Prototype"] { display: none !important }'; document.head.appendChild(st); return 1 })()`, returnByValue: true })
    await sleep(30)
    const v = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true })
    console.log(basename(resolve(vd)), s, JSON.stringify(v.result?.result?.value ?? v.result))
  }
}
ws.close(); child.kill()
