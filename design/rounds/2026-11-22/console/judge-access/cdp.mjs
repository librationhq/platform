// cdp.mjs — start Chrome Headless Shell as one process and talk DevTools over its local port.
// Extended from scratchpad/tools/browser-drive-proof.mjs.
import { spawn } from 'node:child_process'
import { readFileSync, existsSync, mkdirSync } from 'node:fs'
import { setTimeout as sleep } from 'node:timers/promises'
export const SHELL = '[home]'
export async function startEngine(tag) {
  const profile = `${process.env.TMPDIR}/judge-access-${tag}-${process.pid}`
  mkdirSync(profile, { recursive: true })
  const child = spawn(SHELL, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote', '--remote-debugging-port=0', '--allow-file-access-from-files', `--user-data-dir=${profile}`, 'about:blank'],
    { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: ['ignore', 'ignore', 'pipe'] })
  let err = ''; child.stderr.on('data', (d) => { err += d })
  let port
  for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (existsSync(f)) port = readFileSync(f, 'utf8').split('\n')[0] }
  if (!port) { child.kill(); throw new Error('NO DEBUG PORT ' + err.slice(0, 400)) }
  const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
  const ws = new WebSocket(targets.find((t) => t.type === 'page').webSocketDebuggerUrl)
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej })
  let id = 0; const waiters = new Map(); const listeners = []
  ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && waiters.has(d.id)) { waiters.get(d.id)(d); waiters.delete(d.id) } else if (d.method) listeners.forEach((l) => l(d)) }
  const send = (method, params = {}) => new Promise((res) => { const i = ++id; waiters.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
  const evalJs = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true })
    if (r.result?.exceptionDetails) throw new Error('eval: ' + JSON.stringify(r.result.exceptionDetails).slice(0, 400))
    return r.result?.result?.value
  }
  const key = async (k, opts = {}) => {
    const map = { Tab: [9, 'Tab'], Enter: [13, 'Enter'], ' ': [32, 'Space'], Escape: [27, 'Escape'], ArrowDown: [40, 'ArrowDown'], ArrowUp: [38, 'ArrowUp'] }
    const [code, c] = map[k]
    const base = { key: k, code: c, windowsVirtualKeyCode: code, nativeVirtualKeyCode: code, modifiers: opts.shift ? 8 : 0 }
    if (!opts.upOnly) await send('Input.dispatchKeyEvent', { type: 'rawKeyDown', ...base, ...(k === ' ' ? { text: ' ', unmodifiedText: ' ' } : {}), ...(k === 'Enter' ? { text: '\r', unmodifiedText: '\r' } : {}) })
    if (k === ' ' && !opts.upOnly) await send('Input.dispatchKeyEvent', { type: 'char', ...base, text: ' ', unmodifiedText: ' ' })
    if (k === 'Enter' && !opts.upOnly) await send('Input.dispatchKeyEvent', { type: 'char', ...base, text: '\r', unmodifiedText: '\r' })
    if (opts.downOnly) return
    await send('Input.dispatchKeyEvent', { type: 'keyUp', ...base })
  }
  const nav = async (url, wait = 350) => {
    const loaded = new Promise((res) => { const l = (d) => { if (d.method === 'Page.loadEventFired') { listeners.splice(listeners.indexOf(l), 1); res() } }; listeners.push(l) })
    await send('Page.navigate', { url })
    await Promise.race([loaded, sleep(8000)])
    await sleep(wait)
  }
  await send('Page.enable'); await send('Runtime.enable')
  return { send, evalJs, key, nav, close: () => { try { ws.close() } catch {} child.kill() }, sleep }
}
