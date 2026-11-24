import { spawn } from 'node:child_process'; import fs from 'node:fs'; import { setTimeout as sleep } from 'node:timers/promises'
const SHELL = '[home]'
const [, , url, width, expr] = process.argv
const profile = `${process.env.TMPDIR}/rect${process.pid}`; fs.mkdirSync(profile, { recursive: true })
const child = spawn(SHELL, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote', '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank'], { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: 'ignore' })
let port; for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (fs.existsSync(f)) port = fs.readFileSync(f, 'utf8').split('\n')[0] }
const t = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
const ws = new WebSocket(t.find(x => x.type === 'page').webSocketDebuggerUrl); await new Promise(r => ws.onopen = r)
let id = 0; const w = new Map(); ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && w.has(d.id)) { w.get(d.id)(d); w.delete(d.id) } }
const send = (method, params = {}) => new Promise(r => { const i = ++id; w.set(i, r); ws.send(JSON.stringify({ id: i, method, params })) })
await send('Page.enable'); await send('Emulation.setDeviceMetricsOverride', { width: +width, height: 900, deviceScaleFactor: 1, mobile: false })
await send('Page.navigate', { url }); await sleep(900)
const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true }); console.log(JSON.stringify(r.result?.result?.value)); ws.close(); child.kill()
