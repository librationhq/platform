// Does a POST form in a prototype page reach its next state when opened from disk? One engine process.
import { spawn } from 'node:child_process'
import { readFileSync, existsSync, mkdirSync, rmSync } from 'node:fs'
import { setTimeout as sleep } from 'node:timers/promises'
const [, , shell, ...pages] = process.argv
const profile = `${process.env.TMPDIR}/jfpost${process.pid}`; mkdirSync(profile, { recursive: true })
const child = spawn(shell, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote', '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank'], { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: 'ignore' })
let port; for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (existsSync(f)) port = readFileSync(f, 'utf8').split('\n')[0] }
const t = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
const ws = new WebSocket(t.find((x) => x.type === 'page').webSocketDebuggerUrl); await new Promise((r) => { ws.onopen = r })
let id = 0; const w = new Map(); ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && w.has(d.id)) { w.get(d.id)(d); w.delete(d.id) } }
const send = (method, params = {}) => new Promise((r) => { const i = ++id; w.set(i, r); ws.send(JSON.stringify({ id: i, method, params })) })
const ev = async (e) => (await send('Runtime.evaluate', { expression: e, returnByValue: true, awaitPromise: true })).result?.result?.value
await send('Page.enable')
for (const [page, formSel] of pages.map((p) => p.split('#'))) {
  await send('Page.navigate', { url: 'file://' + page }); await sleep(500)
  const before = await ev('location.pathname.split("/").pop()')
  await ev(`(() => { const f = document.querySelectorAll('form')[${Number(formSel || 0)}]; for (const t of f.querySelectorAll('textarea,input[type=text]')) if (!t.value) t.value = 'fictional words'; const b = f.querySelector('button[type=submit],button:not([type])'); b.click(); return f.method + ' ' + f.getAttribute('action') })()`)
  await sleep(900)
  const after = await ev('location.pathname.split("/").pop() + " | h1: " + (document.querySelector("h1")||{}).textContent')
  console.log(page.split('/').slice(-3).join('/'), ':', before, '->', after)
}
ws.close(); child.kill(); try { rmSync(profile, { recursive: true, force: true }) } catch {}
