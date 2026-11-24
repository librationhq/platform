// hold-check.mjs <url> <holdSelector> — Enter, a 400ms Space, then a 1050ms Space on one hold; reports what changed each time.
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import { setTimeout as sleep } from 'node:timers/promises'
const SHELL = '[home]'
const [, , url, sel] = process.argv
const profile = `${process.env.TMPDIR}/hold${process.pid}`; fs.mkdirSync(profile, { recursive: true })
const child = spawn(SHELL, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote', '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank'], { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: 'ignore' })
let port; for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (fs.existsSync(f)) port = fs.readFileSync(f, 'utf8').split('\n')[0] }
const t = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
const ws = new WebSocket(t.find(x => x.type === 'page').webSocketDebuggerUrl); await new Promise(r => ws.onopen = r)
let id = 0; const w = new Map(); ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && w.has(d.id)) { w.get(d.id)(d); w.delete(d.id) } }
const send = (method, params = {}) => new Promise(r => { const i = ++id; w.set(i, r); ws.send(JSON.stringify({ id: i, method, params })) })
const ev = async e => (await send('Runtime.evaluate', { expression: e, returnByValue: true, awaitPromise: true })).result?.result?.value
await send('Page.enable'); await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false })
await send('Page.navigate', { url }); await sleep(900)
const snap = () => ev(`(() => { const t = document.body.innerText; let h = 0; for (const c of t) h = (h * 31 + c.charCodeAt(0)) | 0; return location.href.split('/').pop() + ' #' + h })()`)
const focus = () => ev(`(() => { const b = document.querySelector(${JSON.stringify(sel)}); if (!b) return 'NO HOLD'; b.focus(); return (b.getAttribute('aria-disabled') || 'no-aria-disabled') + ' ' + (document.activeElement === b) })()`)
const key = (type, k, code, vk) => send('Input.dispatchKeyEvent', { type, key: k, code, windowsVirtualKeyCode: vk, text: type === 'keyDown' && k === ' ' ? ' ' : undefined })
const out = { url: url.split('/').pop(), hold: sel }
out.focus = await focus(); const s0 = await snap()
await key('keyDown', 'Enter', 'Enter', 13); await key('keyUp', 'Enter', 'Enter', 13); await sleep(1200)
const s1 = await snap(); out.enterChanged = s1 !== s0
await focus(); await key('keyDown', ' ', 'Space', 32); await sleep(400); await key('keyUp', ' ', 'Space', 32); await sleep(700)
const s2 = await snap(); out.earlyReleaseChanged = s2 !== s1
await focus(); await key('keyDown', ' ', 'Space', 32); await sleep(1050); await key('keyUp', ' ', 'Space', 32); await sleep(700)
const s3 = await snap(); out.fullHoldChanged = s3 !== s2; out.after = s3.split(' ')[0]
console.log(JSON.stringify(out)); ws.close(); child.kill()
