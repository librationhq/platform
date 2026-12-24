import { execFile, spawn } from 'node:child_process'
import { mkdtempSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { promisify } from 'node:util'

import { chromiumPlatformArguments } from '../a11y.chromium.mjs'

export { setTimeout as delay } from 'node:timers/promises'

const execFileAsync = promisify(execFile)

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

export async function withCdpPage(command, fn) {
  const dir = mkdtempSync(join(tmpdir(), 'libration-attack-3838-'))
  const child = spawn(command, [
    '--headless', ...chromiumPlatformArguments(), '--disable-gpu',
    '--remote-debugging-pipe', '--no-first-run', '--disable-background-networking',
    '--disable-component-update', '--disable-sync', '--disable-background-timer-throttling',
    '--host-resolver-rules=MAP * ~NOTFOUND',
    `--user-data-dir=${join(dir, 'profile')}`,
    'about:blank',
  ], {
    env: { PATH: process.env.PATH, HOME: dir, TMPDIR: dir, MAC_CHROMIUM_TMPDIR: dir },
    stdio: ['ignore', 'ignore', 'pipe', 'pipe', 'pipe'],
  })
  const tx = child.stdio[3]
  const rx = child.stdio[4]
  let nextId = 1
  let buf = Buffer.alloc(0)
  const pending = new Map()
  rx.on('data', (chunk) => {
    buf = Buffer.concat([buf, chunk])
    let nul
    while ((nul = buf.indexOf(0)) !== -1) {
      const msg = JSON.parse(buf.subarray(0, nul).toString('utf8'))
      buf = buf.subarray(nul + 1)
      if (msg.id && pending.has(msg.id)) {
        const entry = pending.get(msg.id)
        pending.delete(msg.id)
        if (msg.error) entry.reject(new Error(msg.error.message || JSON.stringify(msg.error)))
        else entry.resolve(msg.result ?? {})
      }
    }
  })
  const send = (method, params = {}, sessionId) =>
    new Promise((resolve, reject) => {
      const id = nextId++
      pending.set(id, { resolve, reject })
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
  } finally {
    try { await send('Browser.close') } catch {}
    try { child.kill('SIGKILL') } catch {}
    rmSync(dir, { recursive: true, force: true })
  }
}
