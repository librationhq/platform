// A small DevTools-protocol driver for the one headless engine this session can start.
// Extended from scratchpad/tools/browser-drive-proof.mjs: same launch line, same transport
// (Node's own fetch and WebSocket), plus key presses, waits for a load, and a clean stop.
import { spawn } from 'node:child_process'
import { readFileSync, existsSync, mkdirSync, rmSync } from 'node:fs'
import { setTimeout as sleep } from 'node:timers/promises'

export const SHELL = '[home]'

export async function launch() {
  const profile = `${process.env.TMPDIR}/v3drv${process.pid}`
  mkdirSync(profile, { recursive: true })
  const child = spawn(SHELL, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote',
    '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--allow-file-access-from-files', 'about:blank'],
  { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: ['ignore', 'ignore', 'pipe'] })
  let err = ''; child.stderr.on('data', (d) => { err += d })
  let port
  for (let i = 0; i < 150 && !port; i++) {
    await sleep(100)
    const f = `${profile}/DevToolsActivePort`
    if (existsSync(f)) port = readFileSync(f, 'utf8').split('\n')[0]
  }
  if (!port) { child.kill(); throw new Error('no debug port: ' + err.slice(0, 400)) }
  const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
  const ws = new WebSocket(targets.find((t) => t.type === 'page').webSocketDebuggerUrl)
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej })
  let id = 0; const waiters = new Map(); const events = []
  ws.onmessage = (m) => {
    const d = JSON.parse(m.data)
    if (d.id && waiters.has(d.id)) { waiters.get(d.id)(d); waiters.delete(d.id) } else if (d.method) events.push(d)
  }
  const send = (method, params = {}) => new Promise((res) => { const i = ++id; waiters.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
  const evalJs = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true })
    if (r.result?.exceptionDetails) throw new Error('eval: ' + JSON.stringify(r.result.exceptionDetails).slice(0, 300))
    return r.result?.result?.value
  }
  await send('Page.enable')
  await send('Runtime.enable')
  const api = {
    send, evalJs, events,
    async width(w, h = 800) { await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: w < 500 }) },
    async go(url, settle = 250) {
      events.length = 0
      await send('Page.navigate', { url })
      for (let i = 0; i < 60; i++) { if (events.some((e) => e.method === 'Page.loadEventFired')) break; await sleep(50) }
      await sleep(settle)
    },
    async key(key, opts = {}) {
      const codes = { Tab: 9, Enter: 13, ' ': 32, Escape: 27 }
      const base = { key, code: key === ' ' ? 'Space' : key, windowsVirtualKeyCode: codes[key] || 0, modifiers: opts.shift ? 8 : 0 }
      await send('Input.dispatchKeyEvent', { type: 'keyDown', ...base, text: key === 'Enter' ? '\r' : key === ' ' ? ' ' : undefined })
      await send('Input.dispatchKeyEvent', { type: 'keyUp', ...base })
    },
    async type(text) { await send('Input.insertText', { text }) },
    async shot(path, full = true) {
      const m = await evalJs('({w: document.documentElement.scrollWidth, h: document.documentElement.scrollHeight})')
      const p = { format: 'png' }
      if (full) p.clip = { x: 0, y: 0, width: m.w, height: Math.min(m.h, 6000), scale: 1 }
      if (full) p.captureBeyondViewport = true
      const r = await send('Page.captureScreenshot', p)
      const { writeFileSync } = await import('node:fs')
      writeFileSync(path, Buffer.from(r.result.data, 'base64'))
    },
    async close() { try { ws.close() } catch {} child.kill('SIGTERM'); await sleep(300); if (child.exitCode === null) child.kill('SIGKILL'); try { rmSync(profile, { recursive: true, force: true }) } catch {} },
  }
  return api
}
