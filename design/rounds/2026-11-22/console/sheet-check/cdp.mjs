// Extended from tools/browser-drive-proof.mjs: one headless-shell process, driven over its DevTools port.
// startEngine() returns { send, evalJs, nav, key, keyDown, keyUp, type, mouse, close }. The engine is killed on close and on exit.
import { spawn } from 'node:child_process'
import { readFileSync, existsSync, mkdirSync, rmSync } from 'node:fs'
import { setTimeout as sleep } from 'node:timers/promises'

export const SHELL = '[home]'

const KEYS = {
  Tab: { key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 },
  Enter: { key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13, text: '\r' },
  Space: { key: ' ', code: 'Space', windowsVirtualKeyCode: 32, text: ' ' },
  Escape: { key: 'Escape', code: 'Escape', windowsVirtualKeyCode: 27 },
  ArrowDown: { key: 'ArrowDown', code: 'ArrowDown', windowsVirtualKeyCode: 40 },
}

export async function startEngine(tag = 'x') {
  const profile = `${process.env.TMPDIR}/sheet-${tag}-${process.pid}`
  mkdirSync(profile, { recursive: true })
  const child = spawn(SHELL, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote',
    '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank'],
  { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: ['ignore', 'ignore', 'pipe'] })
  let err = ''; child.stderr.on('data', (d) => { err += d })
  const kill = () => { try { child.kill('SIGKILL') } catch {} }
  process.on('exit', kill)
  let port
  for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (existsSync(f)) port = readFileSync(f, 'utf8').split('\n')[0] }
  if (!port) { kill(); throw new Error('NO DEBUG PORT ' + err.slice(0, 400)) }
  const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
  const ws = new WebSocket(targets.find((t) => t.type === 'page').webSocketDebuggerUrl)
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej })
  let id = 0; const waiters = new Map(); const listeners = []
  ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && waiters.has(d.id)) { waiters.get(d.id)(d); waiters.delete(d.id) } else if (d.method) listeners.forEach((l) => l(d)) }
  const send = (method, params = {}) => new Promise((res) => { const i = ++id; waiters.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
  const evalJs = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true })
    if (r.result?.exceptionDetails) return { __error: r.result.exceptionDetails.exception?.description?.slice(0, 300) || r.result.exceptionDetails.text }
    return r.result?.result?.value
  }
  await send('Page.enable'); await send('Runtime.enable')
  const nav = async (url, wait = 300) => {
    const loaded = new Promise((res) => { const l = (d) => { if (d.method === 'Page.loadEventFired') { listeners.splice(listeners.indexOf(l), 1); res() } }; listeners.push(l) })
    await send('Page.navigate', { url })
    await Promise.race([loaded, sleep(5000)])
    await sleep(wait)
  }
  const keyDown = (k, extra = {}) => send('Input.dispatchKeyEvent', { type: 'keyDown', ...KEYS[k], ...extra })
  const keyUp = (k) => { const { text, ...rest } = KEYS[k]; return send('Input.dispatchKeyEvent', { type: 'keyUp', ...rest }) }
  const key = async (k) => { await keyDown(k); await keyUp(k) }
  const type = async (s) => { for (const ch of s) { if (ch === ' ') { await key('Space') } else { await send('Input.dispatchKeyEvent', { type: 'keyDown', key: ch, text: ch }); await send('Input.dispatchKeyEvent', { type: 'keyUp', key: ch }) } } }
  const close = async () => { try { ws.close() } catch {} kill(); await sleep(200); try { rmSync(profile, { recursive: true, force: true }) } catch {} }
  return { send, evalJs, nav, key, keyDown, keyUp, type, close, listeners }
}
