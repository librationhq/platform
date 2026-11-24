// peek.mjs <url> <width> <out.jpg> <selector or -> [y offset within element] [height]
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import { setTimeout as sleep } from 'node:timers/promises'
const SHELL = '[home]'
const [, , url, width, out, sel = '-', yoff = '0', hgt = '1400', scheme = 'dark'] = process.argv
const profile = `${process.env.TMPDIR}/peek${process.pid}`; fs.mkdirSync(profile, { recursive: true })
const child = spawn(SHELL, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote', '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank'], { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: 'ignore' })
let port; for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (fs.existsSync(f)) port = fs.readFileSync(f, 'utf8').split('\n')[0] }
const t = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
const ws = new WebSocket(t.find(x => x.type === 'page').webSocketDebuggerUrl); await new Promise(r => ws.onopen = r)
let id = 0; const w = new Map(); ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && w.has(d.id)) { w.get(d.id)(d); w.delete(d.id) } }
const send = (method, params = {}) => new Promise(r => { const i = ++id; w.set(i, r); ws.send(JSON.stringify({ id: i, method, params })) })
const ev = async e => (await send('Runtime.evaluate', { expression: e, returnByValue: true, awaitPromise: true })).result?.result?.value
await send('Page.enable')
await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: scheme }] })
await send('Emulation.setDeviceMetricsOverride', { width: +width, height: 900, deviceScaleFactor: 1, mobile: false })
await send('Page.navigate', { url }); await sleep(900)
const r = await ev(`(() => { const e = ${sel === '-' ? 'document.body' : `document.querySelector(${JSON.stringify(sel)})`}; const b = e.getBoundingClientRect(); return { x: b.left + scrollX, y: b.top + scrollY, w: b.width, h: b.height } })()`)
const y = r.y + (+yoff); const h = Math.min(+hgt, r.h - (+yoff))
const s = await send('Page.captureScreenshot', { format: 'jpeg', quality: 70, captureBeyondViewport: true, clip: { x: Math.max(0, r.x), y, width: Math.min(r.w, +width), height: Math.max(50, h), scale: 1 } })
fs.writeFileSync(out, Buffer.from(s.result.data, 'base64')); console.log(JSON.stringify({ ...r, shotH: h }))
ws.close(); child.kill()
