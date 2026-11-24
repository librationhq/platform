// Press the act on a page (scripts on, then off) and report where the walk lands: does the prototype's form work from disk?
import { spawn } from 'node:child_process'
import { readFileSync, existsSync, mkdirSync } from 'node:fs'
import { setTimeout as sleep } from 'node:timers/promises'
import { resolve, join, basename } from 'node:path'
const [, , shell, ...specs] = process.argv
const profile = `${process.env.TMPDIR}/judge-submit-${process.pid}`; mkdirSync(profile, { recursive: true })
const child = spawn(shell, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote', '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank'], { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: ['ignore', 'ignore', 'pipe'] })
let port; for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (existsSync(f)) port = readFileSync(f, 'utf8').split('\n')[0] }
const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
const ws = new WebSocket(targets.find(t => t.type === 'page').webSocketDebuggerUrl); await new Promise(r => { ws.onopen = r })
let id = 0; const waiters = new Map(); const events = []
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && waiters.has(d.id)) { waiters.get(d.id)(d); waiters.delete(d.id) } else if (d.method) events.push(d) }
const send = (method, params = {}) => new Promise(res => { const i = ++id; waiters.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
const ev = async e => (await send('Runtime.evaluate', { expression: e, returnByValue: true })).result?.result?.value
await send('Page.enable')
await send('Emulation.setDeviceMetricsOverride', { width: 320, height: 640, deviceScaleFactor: 1, mobile: true })
for (const spec of specs) {
  const [vd, state, btnText] = spec.split('|')
  for (const scriptsOff of [false, true]) {
    await send('Emulation.setScriptExecutionDisabled', { value: scriptsOff })
    events.length = 0
    await send('Page.navigate', { url: 'file://' + join(resolve(vd), 'pages', state + '.html') })
    for (let i = 0; i < 100; i++) { if (events.some(e => e.method === 'Page.loadEventFired')) break; await sleep(20) }
    await sleep(100)
    // fill any empty textarea so required passes, then press the named button with a real click
    await send('Runtime.evaluate', { expression: `document.querySelectorAll('textarea').forEach(t => { if (!t.value.trim() && !t.readOnly) t.value = 'The lift on Aspen Hall level 2 is stuck between floors.' }); document.querySelectorAll('input[required]').forEach(i => { if (!i.value) i.value = '123456' }); 1` })
    const box = await ev(`(() => { const b = [...document.querySelectorAll('button')].find(b => b.textContent.trim().startsWith(${JSON.stringify(btnText)})); if (!b) return null; b.scrollIntoView({block:'center'}); const r = b.getBoundingClientRect(); return { x: r.left + r.width/2, y: r.top + r.height/2 } })()`)
    if (!box) { console.log(basename(resolve(vd)), state, 'no button', btnText); continue }
    events.length = 0
    for (const type of ['mousePressed', 'mouseReleased']) await send('Input.dispatchMouseEvent', { type, x: box.x, y: box.y, button: 'left', clickCount: 1 })
    await sleep(600)
    const loc = await ev(`location.href.split('/').pop() + ' | ' + document.title.slice(0, 60)`)
    console.log(basename(resolve(vd)), state, `[${btnText}]`, scriptsOff ? 'scripts OFF' : 'scripts on ', '->', loc)
  }
}
await send('Emulation.setScriptExecutionDisabled', { value: false })
ws.close(); child.kill()
