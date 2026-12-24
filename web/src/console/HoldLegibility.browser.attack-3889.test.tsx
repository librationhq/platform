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
type NodeProcess = { execPath: string; kill(pid: number, signal?: string | number): boolean }

let fsMod: NodeFs
let osMod: NodeOs
let pathMod: NodePath
let procMod: NodeProcess

const ownedDirs: string[] = []
const trackedPids: number[] = []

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

function makeFakeBrowser(dir: string, name: string, body: string): string {
  const scriptPath = pathMod.join(dir, name)
  fsMod.writeFileSync(scriptPath, `#!${procMod.execPath}\n${body}\n`, 'utf8')
  fsMod.chmodSync(scriptPath, 0o755)
  return scriptPath
}

function processAlive(pid: number): boolean {
  try {
    procMod.kill(pid, 0)
    return true
  } catch {
    return false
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

function listProfileDirs(): string[] {
  return fsMod.readdirSync(osMod.tmpdir()).filter(name => name.startsWith('libration-attack-3838-'))
}

function readPidFile(path: string): number | null {
  if (!fsMod.existsSync(path)) return null
  const raw = fsMod.readFileSync(path, 'utf8').trim()
  const pid = Number(raw)
  return Number.isInteger(pid) && pid > 0 ? pid : null
}

afterEach(() => {
  for (const pid of trackedPids.splice(0)) {
    try { procMod.kill(pid, 'SIGKILL') } catch {}
  }
  for (const dir of ownedDirs.splice(0)) {
    try { fsMod.rmSync(dir, { recursive: true, force: true }) } catch {}
  }
})

describe('PR 3889 attack — HoldLegibility.browser.mjs teardown and parser', () => {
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
    const pidFile = pathMod.join(dir, 'browser.pid')
    const stateFile = pathMod.join(dir, 'state.log')
    const bin = makeFakeBrowser(dir, 'close-pipe-flush.mjs', `
      import fs from 'node:fs'
      fs.writeFileSync(${JSON.stringify(pidFile)}, String(process.pid))
      process.on('SIGUSR1', () => {
        fs.appendFileSync(${JSON.stringify(stateFile)}, 'clean-exit\\n')
        process.exit(0)
      })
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
            // Hold shutdown open until the test releases clean exit via SIGUSR1.
            setInterval(() => {}, 1000)
          } else {
            const result = { targetInfos: [{ type: 'page', targetId: 'p1' }], sessionId: 's1' }
            tx.write(JSON.stringify({ id: msg.id, result }) + '\\0')
          }
        }
      })
    `)

    let settled = false
    const outcomePromise = withCdpPage(bin, async () => 17).then(
      value => { settled = true; return { kind: 'resolved' as const, value } },
      error => { settled = true; return { kind: 'rejected' as const, error } },
    )

    // Wait until the browser has observed Browser.close and closed fd 4.
    const waitDeadline = Date.now() + 5000
    while (!fsMod.existsSync(stateFile) && !settled && Date.now() < waitDeadline) {
      await delay(10)
    }
    const childPid = readPidFile(pidFile)
    if (childPid) trackedPids.push(childPid)

    // Give parent time to process fd 4 close before releasing the child's clean exit.
    await delay(200)
    if (!settled && childPid && processAlive(childPid)) {
      procMod.kill(childPid, 'SIGUSR1')
    }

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
      fs.writeFileSync(${JSON.stringify(pidFile)}, String(process.pid))
      fs.writeSync(4, 'null\\0')
      setInterval(() => {}, 1000)
    `)

    const beforeDirs = new Set(listProfileDirs())
    try {
      const outcome = await Promise.race([
        withCdpPage(bin, async () => 17).then(
          value => ({ kind: 'resolved' as const, value }),
          error => ({ kind: 'rejected' as const, error }),
        ),
        delay(1500).then(() => ({ kind: 'hung' as const })),
      ])
      expect(outcome.kind, 'withCdpPage hung instead of failing pending CDP requests on null\\0 frame').toBe('rejected')
      const childPid = readPidFile(pidFile)
      if (childPid) {
        trackedPids.push(childPid)
        expect(await waitForExit(childPid, 250), 'child process survived non-object DevTools frame').toBe(true)
      }
      const leaked = listProfileDirs().filter(name => !beforeDirs.has(name))
      expect(leaked, 'temporary profile directory leaked after non-object DevTools frame').toEqual([])
    } finally {
      const childPid = readPidFile(pidFile)
      if (childPid) {
        try { procMod.kill(childPid, 'SIGKILL') } catch {}
      }
      for (const name of listProfileDirs()) {
        if (!beforeDirs.has(name)) {
          try { fsMod.rmSync(pathMod.join(osMod.tmpdir(), name), { recursive: true, force: true }) } catch {}
        }
      }
    }
  })

  it.each(['close refused', 'normal close'] as const)(
    'F3 (%s): Non-detached stdio:ignore helper in browser process group must be reaped before withCdpPage returns',
    async (mode) => {
      const dir = makeScratchDir()
      const helperPidFile = pathMod.join(dir, 'helper.pid')
      const onClose = mode === 'close refused'
        ? `tx.write(JSON.stringify({ id: msg.id, error: { message: 'close refused' } }) + '\\0')`
        : `tx.write(JSON.stringify({ id: msg.id, result: {} }) + '\\0', () => process.exit(0))`

      const bin = makeFakeBrowser(dir, `helper-${mode.replace(' ', '-')}.mjs`, `
        import fs from 'node:fs'
        import { spawn } from 'node:child_process'
        const helper = spawn(process.execPath, ['-e', \`
          const fs = require('node:fs');
          fs.writeFileSync(${JSON.stringify(helperPidFile)}, String(process.pid));
          setInterval(() => {}, 1000);
        \`], { stdio: 'ignore' })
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
      expect(helperPid).not.toBeNull()
      if (helperPid) {
        trackedPids.push(helperPid)
        const reaped = await waitForExit(helperPid, 250)
        expect(reaped, `non-detached browser helper process survived ${mode}`).toBe(true)
      }
    },
  )
})
