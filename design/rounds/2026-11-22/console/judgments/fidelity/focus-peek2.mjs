// focus-peek.mjs <url> <width> <selector of element to reach by Tab> <out.jpg> — tabs from just before the element, screenshots around it
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import { setTimeout as sleep } from 'node:timers/promises'
const SHELL = '[home]'
const [, , url, width, sel, out] = process.argv
const profile = `${process.env.TMPDIR}/fpeek${process.pid}`; fs.mkdirSync(profile, { recursive: true })
const child = spawn(SHELL, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote', '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank'], { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: 'ignore' })
let port; for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (fs.existsSync(f)) port = fs.readFileSync(f, 'utf8').split('\n')[0] }
const t = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
const ws = new WebSocket(t.find(x => x.type === 'page').webSocketDebuggerUrl); await new Promise(r => ws.onopen = r)
let id = 0; const w = new Map(); ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && w.has(d.id)) { w.get(d.id)(d); w.delete(d.id) } }
const send = (method, params = {}) => new Promise(r => { const i = ++id; w.set(i, r); ws.send(JSON.stringify({ id: i, method, params })) })
const ev = async e => (await send('Runtime.evaluate', { expression: e, returnByValue: true, awaitPromise: true })).result?.result?.value
await send('Page.enable'); await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'dark' }] })
await send('Emulation.setDeviceMetricsOverride', { width: +width, height: 700, deviceScaleFactor: 1, mobile: false })
await send('Page.navigate', { url }); await sleep(900)
await ev(`(() => { const e = document.querySelector(${JSON.stringify(sel)}); const p = document.createElement('span'); p.tabIndex = -1; e.parentElement.insertBefore(p, e); p.focus(); return 1 })()`)
await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 }); await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 })
for (let k = 1; k < (+process.env.TABS || 1); k++) { await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 }); await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 }) }; await sleep(150)
const info = await ev(`(() => { const a = document.activeElement; const cs = getComputedStyle(a); const r = a.getBoundingClientRect(); return { tag: a.tagName, type: a.type, outline: cs.outlineStyle + ' ' + cs.outlineWidth + ' ' + cs.outlineColor, matchesFV: a.matches(':focus-visible'), within: a.matches(':focus-within'), x: r.left + scrollX, y: r.top + scrollY, w: r.width, h: r.height } })()`)
const s = await send('Page.captureScreenshot', { format: 'png', clip: { x: Math.max(0, info.x - 20), y: Math.max(0, info.y - 30), width: Math.min(info.w + 40, +width), height: info.h + 60, scale: 2 } })
fs.writeFileSync(out, Buffer.from(s.result.data, 'base64')); console.log(JSON.stringify(info)); ws.close(); child.kill()
