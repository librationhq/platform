import * as children from 'node:child_process'
import { mkdtempSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { promisify } from 'node:util'

import { chromiumPlatformArguments } from '../a11y.chromium.mjs'

export { setTimeout as delay } from 'node:timers/promises'

const execFileAsync = promisify(children.execFile)

const buildSource = `
  import { build } from 'vite'
  const { output } = await build({
    configFile: 'vite.config.ts', configLoader: 'runner', envDir: false, logLevel: 'error',
    plugins: [{
      name: 'attack-3838-entry',
      resolveId(id) {
        if (id === 'attack-3838-entry' || id === 'attack-3838-history') return id
      },
      load(id) {
        if (id === 'attack-3838-entry') return "import 'attack-3838-history'; import '/src/main.tsx'"
        if (id === 'attack-3838-history') return \`
          import { createMemoryHistory } from '@tanstack/react-router'
          import { router } from '/src/router'
          router.update({ history: createMemoryHistory({ initialEntries: ['/console'] }) })
        \`
      }
    }],
    build: {
      write: false, cssCodeSplit: false, modulePreload: false,
      rolldownOptions: { input: 'attack-3838-entry', output: { format: 'iife', codeSplitting: false } }
    }
  })
  const code = output.find(file => file.type === 'chunk' && file.isEntry)?.code
  const css = output.find(file => file.type === 'asset' && file.fileName.endsWith('.css'))?.source
  if (!code || !css) throw new Error('Missing entry or styles')
  process.stdout.write(JSON.stringify({ code, css: Buffer.from(css).toString('utf8') }))
`

export async function buildApp() {
  const { stdout } = await execFileAsync(
    process.execPath,
    ['--input-type=module', '-e', buildSource],
    { cwd: process.cwd(), maxBuffer: 64 * 1024 * 1024 },
  )
  return JSON.parse(stdout)
}

// Chromium normally ends well inside a second; the shutdown limit only ends a hang.
export async function withCdpPage(command, fn, { shutdownMs = 60_000 } = {}) {
  const dir = mkdtempSync(join(tmpdir(), 'libration-attack-3838-'))
  const failures = []
  let retain = false
  const finish = () => {
    if (!retain) {
      try { rmSync(dir, { recursive: true, force: true }) } catch (error) { failures.push(error) }
    }
    const errors = [...new Set(failures)]
    if (errors.length === 1) throw errors[0]
    if (errors.length > 1) throw new AggregateError(errors, 'CDP page or cleanup failed', { cause: errors[0] })
  }
  const detached = process.platform !== 'win32'
  let child
  try {
    child = children.spawn(command, [
      '--headless', ...chromiumPlatformArguments(), '--disable-gpu',
      '--remote-debugging-pipe', '--no-first-run', '--disable-background-networking',
      '--disable-component-update', '--disable-sync', '--disable-background-timer-throttling',
      '--host-resolver-rules=MAP * ~NOTFOUND',
      `--user-data-dir=${join(dir, 'profile')}`,
      'about:blank',
    ], {
      detached,
      env: { PATH: process.env.PATH, HOME: dir, TMPDIR: dir, MAC_CHROMIUM_TMPDIR: dir },
      stdio: ['ignore', 'ignore', 'pipe', 'pipe', 'pipe'],
    })
  } catch (error) {
    failures.push(error)
    return finish()
  }

  // Only a successful native detached spawn establishes a private POSIX group.
  // Consume that ownership once, at forced shutdown or synchronously on exit,
  // before descendants can strand inherited pipes. Never signal from late close.
  let group
  child.once('spawn', () => {
    const pid = child.pid
    if (detached && child.spawnfile === command && Number.isSafeInteger(pid)
        && pid > 1 && pid <= 0x7fffffff && pid !== process.pid
        && 'ChildProcess' in children && child instanceof children.ChildProcess) {
      group = pid
    }
  })
  function stopGroup() {
    const pid = group
    group = undefined
    if (!pid) return false
    if (child.pid !== pid) {
      failures.push(new Error('Browser process identity changed'))
      retain = true
      return false
    }
    try { return process.kill(-pid, 'SIGKILL') }
    catch (error) {
      if (error.code !== 'ESRCH') {
        failures.push(error)
        retain = true
      }
      return false
    }
  }
  let exited = false
  let deadline
  child.once('exit', () => {
    exited = true
    clearTimeout(deadline)
    stopGroup()
  })
  const tx = child.stdio[3]
  const rx = child.stdio[4]
  let nextId = 1
  let buf = Buffer.alloc(0)
  const pending = new Map()
  // Track shutdown before writing. A CDP acknowledgement is not process exit.
  const closed = new Promise(resolve => child.once('close', (code, signal) => resolve({ code, signal })))
  const pipes = [child.stderr, tx, rx]
  const drained = Promise.all(pipes.map(pipe => new Promise(resolve => pipe.once('close', resolve))))
  let broken
  const fail = error => {
    failures.push(error)
    broken ??= error
    for (const entry of pending.values()) entry.reject(broken)
    pending.clear()
  }
  child.on('error', fail)
  for (const pipe of pipes) pipe.on('error', fail)
  child.stderr.resume()
  // Chromium can end fd 4 instead of acknowledging Browser.close. EOF
  // releases only that wait. Exit status and all three pipes still decide.
  rx.once('end', () => {
    if (broken) return
    if (buf.length) return fail(new Error('Truncated CDP frame'))
    if (pending.size !== 1) return
    const [last] = pending.values()
    if (last.method === 'Browser.close') {
      pending.clear()
      last.resolve({})
    }
  })
  rx.once('close', () => {
    if (!broken && buf.length) fail(new Error('Truncated CDP frame'))
    else if (pending.size) fail(new Error('CDP pipe closed before reply'))
  })
  rx.on('data', (chunk) => {
    if (broken) return
    buf = Buffer.concat([buf, chunk])
    let nul
    while ((nul = buf.indexOf(0)) !== -1) {
      let msg
      try { msg = JSON.parse(buf.subarray(0, nul).toString('utf8')) }
      catch (error) { fail(error); return }
      buf = buf.subarray(nul + 1)
      if (!msg || typeof msg !== 'object' || Array.isArray(msg)) {
        fail(new Error('Invalid CDP frame'))
        return
      }
      if (msg.id && pending.has(msg.id)) {
        const entry = pending.get(msg.id)
        pending.delete(msg.id)
        if (Object.hasOwn(msg, 'error')) {
          const message = msg.error?.message
          entry.reject(new Error(typeof message === 'string' && message ? message : 'CDP command refused'))
        } else entry.resolve(msg.result ?? {})
      }
    }
  })
  const send = (method, params = {}, sessionId) =>
    new Promise((resolve, reject) => {
      if (broken) return reject(broken)
      if (!tx.writable || rx.destroyed) return reject(new Error('CDP pipe closed'))
      const id = nextId++
      pending.set(id, { method, resolve, reject })
      const payload = sessionId ? { id, method, params, sessionId } : { id, method, params }
      tx.write(Buffer.from(JSON.stringify(payload) + '\0'))
    })
  try {
    const listed = await send('Target.getTargets')
    const infos = listed.targetInfos ?? []
    const targetId = infos.find(t => t.type === 'page')?.targetId
      ?? String((await send('Target.createTarget', { url: 'about:blank' })).targetId)
    const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true })
    const cdp = (m, p = {}) => send(m, p, String(sessionId))
    await cdp('Page.enable')
    await cdp('Runtime.enable')
    await cdp('Network.enable')
    await cdp('Network.setBlockedURLs', { urls: ['http://*', 'https://*', 'ws://*', 'wss://*'] })
    return await fn(cdp)
  } catch (error) {
    // Keep the caller's assertion first even when teardown also fails.
    failures.unshift(error)
  } finally {
    let killed = false
    const stop = () => {
      if (exited || killed || !child.pid || child.exitCode !== null || child.signalCode !== null) return
      try { killed = stopGroup() || child.kill('SIGKILL') } catch (error) { failures.push(error) }
    }
    // The deadline is a failure even if Browser.close was acknowledged. When
    // this process stood still past it, the exit may be waiting to be read:
    // the event loop hands out timers first, so look again a turn later.
    if (!exited) {
      deadline = setTimeout(() => setImmediate(() => setImmediate(() => {
        if (exited) return
        fail(new Error('Chromium shutdown timed out'))
        stop()
      })), shutdownMs)
    }
    try {
      await send('Browser.close')
      if (tx.writable) tx.end()
    } catch (error) {
      failures.push(error)
      stop()
    }
    const { code, signal } = await closed
    clearTimeout(deadline)
    await drained
    if ((code !== 0 || signal) && !(killed && signal === 'SIGKILL')) {
      failures.push(new Error(`Chromium stopped with ${signal ?? code}`))
    }
    finish()
  }
}
