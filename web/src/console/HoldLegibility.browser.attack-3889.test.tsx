// @vitest-environment node
// Adversarial review attack test for PR 3889 (`ui/hold-browser-shutdown`, head 424069d5).
// Intended repo-relative path: web/src/console/HoldLegibility.browser.attack-3889.test.tsx
//
// Proves three deterministic teardown and parser defects in HoldLegibility.browser.mjs
// using real Node child processes and OS pipes (no mocked EventEmitter streams):
//   F1: Browser closing fd 4 before replying to Browser.close (documented Chromium behavior)
//       spuriously fails passing runs and immediately SIGKILLs a cleanly shutting-down child.
//   F2: A valid-JSON non-object DevTools frame (`null\0`) escapes the JSON.parse try/catch
//       at line 92-95 as an uncaught TypeError, leaving withCdpPage hung, the child alive,
//       and the temporary profile directory leaked.
//   F3: Teardown does not isolate or reap the browser's process group, leaving non-detached
//       stdio:ignore helper subprocesses alive after both forced SIGKILL and normal exit.
import { afterEach, beforeAll, describe, expect, it, vi } from 'vitest'

import { delay, withCdpPage } from './HoldLegibility.browser.mjs'

type NodeFs = {
  chmodSync(path: string, mode: number): void
  existsSync(path: string): boolean
  mkdtempSync(prefix: string): string
  readdirSync(path: string): string[]
  readFileSync(path: string, encoding: 'utf8'): string
  rmSync(path: string, options: { recursive: boolean; force: boolean }): void
  writeFileSync(path: string, data: string, encoding: 'utf8'): void
}
type NodeOs = { tmpdir(): string }
type NodePath = { join(...parts: string[]): string }
type NodeProcess = { execPath: string; kill(pid: number, signal: 0): boolean }

let fsMod: NodeFs
let osMod: NodeOs
let pathMod: NodePath
let procMod: NodeProcess

// Only this file's imports see the substitute. The launcher still creates and
// removes a real profile, inside the current test's private scratch directory.
const ownedDirs = vi.hoisted(() => [] as string[])
vi.mock('node:os', async () => ({
  ...await vi.importActual<NodeOs>('node:os'),
  tmpdir() {
    const dir = ownedDirs.at(-1)
    if (!dir) throw new Error('no active fixture')
    return dir
  },
}))

beforeAll(async () => {
  fsMod = await vi.importActual<NodeFs>('node:fs')
  osMod = await vi.importActual<NodeOs>('node:os')
  pathMod = await vi.importActual<NodePath>('node:path')
  procMod = await vi.importActual<NodeProcess>('node:process')
})

function makeScratchDir(): string {
  const dir = fsMod.mkdtempSync(pathMod.join(osMod.tmpdir(), 'libration-attack-3889-'))
  ownedDirs.push(dir)
  return dir
}

// Each fake, including the stdio-independent helper, terminates itself on
// cleanup. The backstop must never be mistaken for successful teardown.
function lifetime(dir: string): string {
  return `
    setTimeout(() => {
      fs.writeFileSync(${JSON.stringify(pathMod.join(dir, 'expired'))}, 'expired')
      process.exit(97)
    }, 15000).unref()
    setInterval(() => {
      if (!fs.existsSync(${JSON.stringify(dir)})) process.exit(97)
    }, 50).unref()
  `
}

function makeFakeBrowser(dir: string, name: string, body: string): string {
  const scriptPath = pathMod.join(dir, name)
  fsMod.writeFileSync(scriptPath, `#!${procMod.execPath}\n${lifetime(dir)}\n${body}\n`, 'utf8')
  fsMod.chmodSync(scriptPath, 0o700)
  return scriptPath
}

function processAlive(pid: number): boolean {
  try {
    // POSIX signal zero sends nothing. Reuse can conservatively report a
    // survivor, but a recorded number never authorizes signaling or cleanup.
    procMod.kill(pid, 0)
    return true
  } catch (error) {
    if ((error as { code?: string }).code === 'ESRCH') return false
    throw error
  }
}

async function waitForExit(pid: number, maxMs = 250): Promise<boolean> {
  const deadline = Date.now() + maxMs
  while (Date.now() < deadline) {
    if (!processAlive(pid)) return true
    await delay(10)
  }
  return !processAlive(pid)
}

function readPidFile(path: string): number {
  const raw = fsMod.readFileSync(path, 'utf8')
  const pid = Number(raw)
  if (!Number.isInteger(pid) || String(pid) !== raw || pid <= 1 || pid > 0x7fffffff) {
    throw new Error('missing or invalid fake PID')
  }
  return pid
}

afterEach(() => {
  for (const dir of ownedDirs.splice(0)) {
    try {
      expect(fsMod.existsSync(pathMod.join(dir, 'expired')), 'fake exceeded its lifetime').toBe(false)
    } finally {
      fsMod.rmSync(dir, { recursive: true, force: true })
    }
  }
})

describe('PR 3889 attack — HoldLegibility.browser.mjs teardown and parser', { concurrent: false }, () => {
  it('F1a: Browser closing fd 4 before replying to Browser.close and exiting 0 must resolve cleanly', async () => {
    const dir = makeScratchDir()
    const bin = makeFakeBrowser(dir, 'close-pipe-exit-0.mjs', `
      import fs from 'node:fs'
      const rx = fs.createReadStream(null, { fd: 3 })
      const tx = fs.createWriteStream(null, { fd: 4 })
      let buf = Buffer.alloc(0)
      rx.on('data', chunk => {
        buf = Buffer.concat([buf, chunk])
        let nul
        while ((nul = buf.indexOf(0)) !== -1) {
          const msg = JSON.parse(buf.subarray(0, nul).toString('utf8'))
          buf = buf.subarray(nul + 1)
          if (msg.method === 'Browser.close') {
            fs.closeSync(4)
            process.exit(0)
          }
          const result = { targetInfos: [{ type: 'page', targetId: 'p1' }], sessionId: 's1' }
          tx.write(JSON.stringify({ id: msg.id, result }) + '\\0')
        }
      })
    `)

    await expect(withCdpPage(bin, async () => 17)).resolves.toBe(17)
  })

  it('F1b: Browser closing fd 4 before replying while still flushing shutdown must not be SIGKILLed mid-exit', async () => {
    const dir = makeScratchDir()
    const release = pathMod.join(dir, 'release')
    const stateFile = pathMod.join(dir, 'state.log')
    const bin = makeFakeBrowser(dir, 'close-pipe-flush.mjs', `
      import fs from 'node:fs'
      const rx = fs.createReadStream(null, { fd: 3 })
      const tx = fs.createWriteStream(null, { fd: 4 })
      let buf = Buffer.alloc(0)
      rx.on('data', chunk => {
        buf = Buffer.concat([buf, chunk])
        let nul
        while ((nul = buf.indexOf(0)) !== -1) {
          const msg = JSON.parse(buf.subarray(0, nul).toString('utf8'))
          buf = buf.subarray(nul + 1)
          if (msg.method === 'Browser.close') {
            fs.appendFileSync(${JSON.stringify(stateFile)}, 'closing\\n')
            tx.destroy()
            // Hold shutdown open until the test releases this fake only.
            setInterval(() => {
              if (!fs.existsSync(${JSON.stringify(release)})) return
              fs.appendFileSync(${JSON.stringify(stateFile)}, 'clean-exit\\n')
              process.exit(0)
            }, 5)
          } else {
            const result = { targetInfos: [{ type: 'page', targetId: 'p1' }], sessionId: 's1' }
            tx.write(JSON.stringify({ id: msg.id, result }) + '\\0')
          }
        }
      })
    `)

    type Outcome = { kind: 'resolved'; value: number } | { kind: 'rejected'; error: unknown }
    let settled: Outcome | undefined
    const outcomePromise = withCdpPage(bin, async () => 17).then(
      value => (settled = { kind: 'resolved' as const, value }),
      error => (settled = { kind: 'rejected' as const, error }),
    )

    // Wait until the browser has observed Browser.close and closed fd 4.
    const waitDeadline = Date.now() + 5000
    while (!fsMod.existsSync(stateFile) && !settled && Date.now() < waitDeadline) {
      await delay(10)
    }

    // Give parent time to process fd 4 close before releasing the child's clean exit.
    await delay(200)
    const marked = fsMod.existsSync(stateFile)
    const pending = marked && !settled
    let message = 'shutdown must still be pending'
    if (!pending) {
      message += ' | stage=before-release | marker=' + (marked ? 'present' : 'absent')
      message += ' | settlement=' + (settled?.kind ?? 'pending')
      if (settled?.kind === 'rejected') {
        // Fixed labels only. Do not invoke getters, print the reason or await more evidence.
        const field = (value: unknown, key: string): unknown =>
          value && typeof value === 'object' ? Object.getOwnPropertyDescriptor(value, key)?.value : undefined
        const label = (error: unknown) => {
          const code = field(error, 'code')
          const known = ['EPIPE', 'ECONNRESET', 'EAGAIN', 'ETXTBSY', 'ENOENT', 'EACCES', 'EPERM', 'EMFILE', 'ENFILE']
          const match = known.find(item => item === code)
          if (match) return match
          const text = field(error, 'message')
          if (text === 'CDP pipe closed before reply') return 'premature-close'
          if (text === 'CDP pipe closed') return 'closed-pipe'
          if (text === 'CDP command refused') return 'command-refused'
          if (text === 'Chromium shutdown timed out') return 'shutdown-timeout'
          if (text === 'Truncated CDP frame') return 'truncated-frame'
          if (text === 'Invalid CDP frame') return 'invalid-frame'
          if (text === 'Browser process identity changed') return 'identity-change'
          if (typeof text === 'string' && text.length <= 64) {
            if (/^Chromium stopped with SIG[A-Z0-9]+$/.test(text)) return 'signal'
            if (/^Chromium stopped with \d+$/.test(text)) return 'exit-status'
          }
          return 'other'
        }
        try {
          const error = settled.error
          const errors = field(error, 'errors')
          if (field(error, 'message') === 'CDP page or cleanup failed' && Array.isArray(errors)) {
            // The helper puts the primary error first, followed by distinct failures.
            const count = field(errors, 'length')
            message += ' | aggregate | primary=' + label(field(errors, '0'))
            for (let i = 1; i < 4 && typeof count === 'number' && i < count; i++) {
              message += ' | additional=' + label(field(errors, String(i)))
            }
            if (typeof count === 'number' && count > 4) message += ' | more'
          } else {
            message += ' | single=' + label(error)
          }
        } catch { message += ' | classification=unavailable' }
      }
    }
    expect(pending, message).toBe(true)
    fsMod.writeFileSync(release, 'release', 'utf8')

    const outcome = await outcomePromise
    expect(
      fsMod.existsSync(stateFile) ? fsMod.readFileSync(stateFile, 'utf8') : '',
      'browser was SIGKILLed mid-shutdown instead of allowed to exit cleanly',
    ).toContain('clean-exit')
    expect(outcome).toEqual({ kind: 'resolved', value: 17 })
  })

  it('F2: Non-object JSON DevTools frame (null\\0) must reject cleanly, reap the child, and remove its profile dir without uncaught TypeError', async () => {
    const dir = makeScratchDir()
    const pidFile = pathMod.join(dir, 'null-frame.pid')
    const bin = makeFakeBrowser(dir, 'null-frame.mjs', `
      import fs from 'node:fs'
      import { dirname, join } from 'node:path'
      const profileRoot = process.env.HOME
      if (dirname(profileRoot) !== ${JSON.stringify(dir)} ||
          !process.argv.includes('--user-data-dir=' + join(profileRoot, 'profile'))) process.exit(98)
      fs.writeFileSync(join(profileRoot, 'witness'), 'created', { flag: 'wx' })
      fs.writeFileSync(${JSON.stringify(pidFile)}, String(process.pid), { flag: 'wx' })
      fs.writeSync(4, 'null\\0')
      setInterval(() => {}, 1000)
    `)

    const outcome = await Promise.race([
      withCdpPage(bin, async () => 17).then(
        value => ({ kind: 'resolved' as const, value }),
        error => ({ kind: 'rejected' as const, error }),
      ),
      delay(1500).then(() => ({ kind: 'hung' as const })),
    ])
    expect(outcome.kind, 'withCdpPage hung instead of failing pending CDP requests on null\\0 frame').toBe('rejected')
    const childPid = readPidFile(pidFile)
    expect(await waitForExit(childPid, 250), 'child process survived non-object DevTools frame').toBe(true)
    expect(fsMod.readdirSync(dir).sort(), 'temporary profile directory leaked after non-object DevTools frame')
      .toEqual(['null-frame.mjs', 'null-frame.pid'])
  })

  it.each(['close refused', 'normal close'] as const)(
    'F3 (%s): Non-detached stdio:ignore helper in browser process group must be reaped before withCdpPage returns',
    async (mode) => {
      const dir = makeScratchDir()
      const helperPidFile = pathMod.join(dir, 'helper.pid')
      const helperSource = `
        const fs = require('node:fs');
        ${lifetime(dir)}
        fs.writeFileSync(${JSON.stringify(helperPidFile)}, String(process.pid), { flag: 'wx' });
        setInterval(() => {}, 1000);
      `
      const onClose = mode === 'close refused'
        ? `tx.write(JSON.stringify({ id: msg.id, error: { message: 'close refused' } }) + '\\0')`
        : `tx.write(JSON.stringify({ id: msg.id, result: {} }) + '\\0', () => process.exit(0))`

      const bin = makeFakeBrowser(dir, `helper-${mode.replace(' ', '-')}.mjs`, `
        import fs from 'node:fs'
        import { spawn } from 'node:child_process'
        const helper = spawn(process.execPath, ['-e', ${JSON.stringify(helperSource)}], { stdio: 'ignore' })
        helper.unref()
        const waitForHelper = () => new Promise(resolve => {
          const t = setInterval(() => {
            if (fs.existsSync(${JSON.stringify(helperPidFile)})) { clearInterval(t); resolve() }
          }, 5)
        })
        const rx = fs.createReadStream(null, { fd: 3 })
        const tx = fs.createWriteStream(null, { fd: 4 })
        let buf = Buffer.alloc(0)
        rx.on('data', async chunk => {
          buf = Buffer.concat([buf, chunk])
          let nul
          while ((nul = buf.indexOf(0)) !== -1) {
            const msg = JSON.parse(buf.subarray(0, nul).toString('utf8'))
            buf = buf.subarray(nul + 1)
            await waitForHelper()
            if (msg.method === 'Browser.close') {
              ${onClose}
            } else {
              const result = { targetInfos: [{ type: 'page', targetId: 'p1' }], sessionId: 's1' }
              tx.write(JSON.stringify({ id: msg.id, result }) + '\\0')
            }
          }
        })
      `)

      const run = withCdpPage(bin, async () => 17)
      if (mode === 'close refused') {
        await expect(run).rejects.toThrow('close refused')
      } else {
        await expect(run).resolves.toBe(17)
      }

      const helperPid = readPidFile(helperPidFile)
      const reaped = await waitForExit(helperPid, 250)
      expect(reaped, `non-detached browser helper process survived ${mode}`).toBe(true)
    },
  )
})
