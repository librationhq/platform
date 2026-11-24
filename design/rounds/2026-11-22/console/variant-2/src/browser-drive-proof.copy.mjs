// A dependency-free driver: starts the headless shell in single-process mode, talks DevTools protocol over a local port.
import { spawn } from 'node:child_process'
import { readFileSync, existsSync, mkdirSync, writeFileSync } from 'node:fs'
import { setTimeout as sleep } from 'node:timers/promises'
const [, , shell, url, axePath, outPng] = process.argv
const profile = `${process.env.TMPDIR}/drv${process.pid}`
mkdirSync(profile, { recursive: true })
const child = spawn(shell, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote', '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank'],
  { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: ['ignore', 'ignore', 'pipe'] })
let err = ''; child.stderr.on('data', d => { err += d })
let port
for (let i = 0; i < 100 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (existsSync(f)) port = readFileSync(f, 'utf8').split('\n')[0] }
if (!port) { console.log('NO DEBUG PORT', err.slice(0, 600)); child.kill(); process.exit(2) }
const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
const ws = new WebSocket(targets.find(t => t.type === 'page').webSocketDebuggerUrl)
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej })
let id = 0; const waiters = new Map()
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && waiters.has(d.id)) { waiters.get(d.id)(d); waiters.delete(d.id) } }
const send = (method, params = {}) => new Promise(res => { const i = ++id; waiters.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
const evalJs = async expr => (await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true })).result?.result?.value
await send('Page.enable')
const out = {}
for (const width of [1280, 320]) {
  await send('Emulation.setDeviceMetricsOverride', { width, height: 800, deviceScaleFactor: 1, mobile: width < 500 })
  await send('Page.navigate', { url }); await sleep(700)
  out[`w${width}`] = await evalJs(`({ title: document.title, innerWidth, scrollWidth: document.documentElement.scrollWidth, overflowX: document.documentElement.scrollWidth > innerWidth })`)
}
await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 })
await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 })
out.focusAfterTab = await evalJs(`(() => { const e = document.activeElement; const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return { tag: e.tagName, text: e.textContent.trim(), width: Math.round(r.width), height: Math.round(r.height), outline: cs.outlineStyle + ' ' + cs.outlineWidth } })()`)
await evalJs(readFileSync(axePath, 'utf8') + '; 0')
out.axe = await evalJs(`axe.run(document, { runOnly: ['wcag2a','wcag2aa','wcag21aa','wcag22aa'] }).then(r => ({ engine: r.testEngine.name + ' ' + r.testEngine.version, userAgent: navigator.userAgent.slice(0, 90), passes: r.passes.length, violations: r.violations.map(v => v.id), incomplete: r.incomplete.map(v => v.id), contrastChecked: r.passes.concat(r.violations).some(v => v.id === 'color-contrast') }))`)
const shot = await send('Page.captureScreenshot', { format: 'png' })
writeFileSync(outPng, Buffer.from(shot.result.data, 'base64'))
out.screenshotBytes = Buffer.from(shot.result.data, 'base64').length
console.log(JSON.stringify(out, null, 1))
ws.close(); child.kill()
