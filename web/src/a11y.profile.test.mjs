import assert from 'node:assert/strict'
import { spawn, spawnSync } from 'node:child_process'
import { subscribe, unsubscribe } from 'node:diagnostics_channel'
import { readFileSync, writeFileSync } from 'node:fs'
import fs from 'node:fs/promises'
import { syncBuiltinESMExports } from 'node:module'
import { tmpdir } from 'node:os'
import { basename, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { describe, test } from 'node:test'
import axe from 'axe-core'
import { JSDOM } from 'jsdom'
import ts from 'typescript'
import { auditServer, BrowserDiagnostic, commandDeadlineVariable, findChromium, runChromium, versionDeadlineVariable } from './a11y.chromium.mjs'

// Ends a hang. No test proves anything with it.
const HANG_MS = 60000

// A clock that moves only when the test moves it, so that no limit of the driver is spent on starting processes.
function steppedClock() {
  let now = 0
  const timers = new Set()
  return {
    now: () => now,
    setTimeout(run, ms) {
      const timer = { run, ms, at: now + ms, unref() {} }
      timers.add(timer)
      return timer
    },
    clearTimeout: timer => { timers.delete(timer) },
    // The lengths of the limits now running.
    running: () => [...timers].map(timer => timer.ms),
    async advance(ms) {
      const end = now + ms
      while (true) {
        const next = [...timers].filter(timer => timer.at <= end).sort((a, b) => a.at - b.at)[0]
        if (!next) break
        timers.delete(next)
        now = next.at
        next.run()
        await turns()
      }
      now = end
      await turns()
    },
  }
}

// Let the event loop deliver what has already happened.
async function turns(count = 5) {
  for (let turn = 0; turn < count; turn++) await new Promise(resolve => setImmediate(resolve))
}

async function until(holds, what) {
  const deadline = performance.now() + HANG_MS
  while (!(await holds())) {
    if (performance.now() > deadline) throw new Error(`Still waiting for ${what}`)
    await new Promise(resolve => setTimeout(resolve, 5))
  }
}

// A run whose end the test looks at, and never an unhandled rejection.
function watch(promise) {
  const run = { settled: false }
  promise.then(
    value => { Object.assign(run, { settled: true, value }) },
    error => { Object.assign(run, { settled: true, error }) },
  )
  run.ended = () => until(() => run.settled, 'the end of the run')
  return run
}

const asked = async (command, method) => (await fs.readFile(command + '.trace', 'utf8').catch(() => ''))
  .split('\n').filter(line => line.split(' ')[0] === method).length

function spawnAsync(command, args, { env, input, timeout } = {}) {
  return new Promise((resolve) => {
    const child = spawn(command, args, { env, stdio: ['pipe', 'pipe', 'pipe'] })
    let stdout = ''
    let stderr = ''
    let error
    let timer
    child.stdout.setEncoding('utf8').on('data', chunk => { stdout += chunk })
    child.stderr.setEncoding('utf8').on('data', chunk => { stderr += chunk })
    child.on('error', err => { error ??= err })
    if (timeout) {
      timer = setTimeout(() => {
        error = Object.assign(new Error(`Timed out after ${timeout}ms`), { code: 'ETIMEDOUT' })
        child.kill('SIGKILL')
      }, timeout)
      timer.unref()
    }
    child.once('close', (status, signal) => {
      clearTimeout(timer)
      resolve({ status, signal, stdout, stderr, error })
    })
    child.stdin.on('error', () => {})
    if (input !== undefined) child.stdin.end(input)
    else child.stdin.end()
  })
}

// The browser's own process as the driver sees it, for a test that must know what node has told the driver of its end.
function browserProcess(t, command) {
  const started = []
  const note = message => { started.push(message.process) }
  subscribe('child_process', note)
  t.after(() => unsubscribe('child_process', note))
  return () => started.find(child => child.spawnfile === command)
}

// The subprocess answers only the DevTools commands used by runChromium.
// Its trace distinguishes a second audit from retrying profile removal.
const fixture = `#!/usr/bin/env node
const { appendFileSync, createReadStream, writeSync } = require('node:fs')
if (process.argv.includes('--version')) {
  console.log('Chromium 159.0.0.0')
  process.exit(0)
}
if (__filename.endsWith('stubborn')) {
  process.on('SIGTERM', () => appendFileSync(__filename + '.trace', 'SIGTERM\\n'))
}
let width
const commands = createReadStream(null, { fd: 3, encoding: 'utf8' })
let input = ''
commands.on('data', chunk => {
  input += chunk
  let end
  while ((end = input.indexOf('\\0')) !== -1) {
    const { id, method, params } = JSON.parse(input.slice(0, end))
    input = input.slice(end + 1)
    appendFileSync(__filename + '.trace', method + '\\n')
    let response = { id, result: {} }
    if (method === 'Target.getTargets') {
      response.result = { targetInfos: [{ targetId: 'fictional-target', type: 'page', url: 'about:blank' }] }
    }
    if (method === 'Target.createTarget') response.result = { targetId: 'fictional-created-target' }
    if (method === 'Target.attachToTarget') response.result = { sessionId: 'fictional-session' }
    if (method === 'Emulation.setDeviceMetricsOverride') width = params.width
    if (method === 'Page.getResourceContent') response.result = { content: '<title>Fictional page</title>' }
    if (method === 'Runtime.evaluate') {
      if (params.expression.includes('document.readyState')) response.result = { result: { value: true } }
      else if (params.expression.startsWith('window.auditServerPage')) {
        response.result = { result: { value: { surface: 'fixture', width,
          violations: ['fictional WCAG finding'], incomplete: [], focus: { failures: [] } } } }
      } else if (__filename.endsWith('failed')) response = { id, error: { message: 'fictional audit failed' } }
      else response.result = { result: { value: encodeURIComponent(JSON.stringify({ fixture: true })) } }
    }
    writeSync(4, JSON.stringify(response) + '\\0')
    if (method === 'Browser.close' && !__filename.endsWith('stubborn')) {
      if (__filename.endsWith('drain')) {
        // The browser leader exits, but Node's child close event still owes this pipe.
        require('node:child_process').spawn(process.execPath,
          ['-e', "require('node:fs').appendFileSync(process.argv[1], 'drained' + String.fromCharCode(10))",
            __filename + '.trace'], { stdio: ['ignore', 'ignore', 2] })
      }
      process.exit(0)
    }
  }
})
`

async function profileCase(t, { auditFails = false, busy = 'once', shell = 'passed', clock, meanwhile } = {}) {
  const owned = await fs.mkdtemp(join(tmpdir(), 'libration-profile-test-'))
  const command = join(owned, auditFails ? 'failed' : shell)
  const remove = fs.rm
  let profile
  let calls = 0
  const codes = []
  t.after(async () => {
    t.mock.restoreAll()
    syncBuiltinESMExports()
    if (profile) await remove(profile, { force: true, recursive: true })
    await remove(owned, { force: true, recursive: true })
  })
  await fs.writeFile(command, fixture, { mode: 0o700 })
  t.mock.method(fs, 'rm', async (path, options) => {
    if (!basename(String(path)).startsWith('libration-wcag-')) {
      return remove(path, options)
    }
    profile = path
    calls++
    if (shell === 'drain') {
      assert.match(await fs.readFile(command + '.trace', 'utf8'), /drained/)
    }
    if (busy === 'always' || (busy === 'once' && calls === 1)) {
      // The real OS rmdir of this nonempty, exclusively owned directory
      // yields exactly the observed errno without racing an actual browser.
      try {
        await fs.rmdir(path)
      } catch (error) {
        codes.push(error.code)
        throw error
      }
    }
    return remove(path, options)
  })
  syncBuiltinESMExports()
  let result, error
  try {
    const run = runChromium(command, '<title>Fictional page</title>', 320, false, { clock })
    ;[result] = await Promise.all([run, meanwhile?.(command)])
  } catch (caught) {
    error = caught
  }
  const trace = (await fs.readFile(command + '.trace', 'utf8')).trim().split('\n')
  assert.equal(trace.filter(method => method === 'Target.getTargets').length, 1)
  assert.equal(trace.filter(method => method === 'Target.createTarget').length, 0)
  assert.equal(trace.filter(method => method === 'Page.navigate').length, 1)
  assert.equal(trace.filter(method => method === 'Runtime.evaluate').length, 2)
  assert.deepEqual(codes, Array(codes.length).fill('ENOTEMPTY'))
  return { result, error, profile, calls, codes, trace }
}

function processAlive(pid) {
  try {
    process.kill(pid, 0)
    return true
  } catch (error) {
    if (error.code === 'ESRCH') return false
    throw error
  }
}

// The pid that a helper wrote, or null. The file is there before it is filled, and Number('') is 0: a signal to 0 goes to
// this whole process group, so it would kill this test, its runner and what started them, without a word.
function readPid(path) {
  let text = ''
  try {
    text = readFileSync(path, 'utf8')
  } catch (error) {
    if (error.code !== 'ENOENT') throw error
  }
  const pid = /^[1-9][0-9]*$/.test(text) ? Number(text) : null
  return pid === process.pid ? null : pid
}

async function waitForPid(path) {
  await until(() => readPid(path) !== null, `the pid in ${path}`)
  return readPid(path)
}

// Ends a process that a failed case left. 0 and the numbers below it are groups, and 1 is not ours.
function killLeftover(pid) {
  if (Number.isInteger(pid) && pid > 1 && pid !== process.pid && processAlive(pid)) process.kill(pid, 'SIGKILL')
}

// The driver's graces of one second end only when the helper's pid can be read: a loaded machine may start the helper late.
// It stands alone, because one case gives its text to a process of its own.
function patientClock(pidFile, readFileSync) {
  const written = () => {
    try { return /^[1-9][0-9]*$/.test(readFileSync(pidFile, 'utf8')) } catch { return false }
  }
  return {
    now: () => performance.now(),
    setTimeout(run, ms) {
      const over = performance.now() + ms
      const poll = setInterval(() => {
        if (performance.now() < over || (ms === 1000 && !written())) return
        clearInterval(poll)
        run()
      }, 10)
      return poll
    },
    clearTimeout: poll => clearInterval(poll),
  }
}

async function runProtocolFault(t, name, handlerBody, diagnostic) {
  const owned = await fs.mkdtemp(join(tmpdir(), 'libration-protocol-test-'))
  t.after(() => fs.rm(owned, { recursive: true, force: true }))
  const command = join(owned, name)
  const script = `#!/usr/bin/env node
const fs = require('node:fs')
if (process.argv.includes('--version')) {
  console.log('Chromium 159.0.0.0')
  process.exit(0)
}
fs.writeFileSync(__filename + '.pid', String(process.pid))
setTimeout(() => process.exit(97), 90000)
let input = ''
fs.createReadStream(null, { fd: 3, encoding: 'utf8' }).on('error', () => {}).on('data', chunk => {
  input += chunk
  let end
  while ((end = input.indexOf('\\0')) !== -1) {
    const message = JSON.parse(input.slice(0, end))
    input = input.slice(end + 1)
    ${handlerBody}
  }
})
`
  await fs.writeFile(command, script, { mode: 0o700 })
  const driver = fileURLToPath(new URL('./a11y.chromium.mjs', import.meta.url))
  const run = await spawnAsync(process.execPath, [driver, '--server', '--member-report'], {
    env: {
      PATH: process.env.PATH,
      TMPDIR: owned,
      LIBRATION_BROWSER_SHELL: command,
      LIBRATION_REQUIRE_BROWSER: '1',
    },
    input: JSON.stringify({ fixture: '<!doctype html><title>Fictional page</title>' }),
    timeout: HANG_MS,
  })
  const pid = readPid(command + '.pid')
  const alive = pid !== null && processAlive(pid)
  killLeftover(pid)
  const entries = await fs.readdir(owned)
  const profiles = entries.filter(entry => entry.startsWith('libration-wcag-'))
  assert.ifError(run.error)
  assert.ok(pid !== null, 'fictional browser should have started')
  assert.equal(run.stderr, '', 'driver must not crash with an uncaught exception')
  assert.equal(run.status, 1)
  // The exact words say that the frame itself ended the run. A driver that ignored it would end at its command limit
  // or at the browser's own exit, and each of those has other words.
  assert.deepEqual(JSON.parse(run.stdout).browserErrors, [diagnostic])
  assert.equal(alive, false, 'driver must terminate the browser process')
  assert.deepEqual(profiles, [], 'driver must remove its temporary profile')
}

let browserScanModulePromise
function loadBrowserScan() {
  browserScanModulePromise ??= (async () => {
    const sourcePath = fileURLToPath(new URL('./a11y.browser.scan.ts', import.meta.url))
    const source = await fs.readFile(sourcePath, 'utf8')
    const { outputText } = ts.transpileModule(source, {
      compilerOptions: { target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.ESNext },
    })
    const axeUrl = import.meta.resolve('axe-core')
    const rewritten = outputText.replace(/from ['"]axe-core['"]/g, `from ${JSON.stringify(axeUrl)}`)
    return import(`data:text/javascript;base64,${Buffer.from(rewritten, 'utf8').toString('base64')}`)
  })()
  return browserScanModulePromise
}

async function waitForFile(path, timeoutMs = HANG_MS) {
  const deadline = performance.now() + timeoutMs
  while (performance.now() < deadline) {
    try {
      return await fs.readFile(path, 'utf8')
    } catch (error) {
      if (error.code !== 'ENOENT') throw error
      await new Promise(resolve => setTimeout(resolve, 15))
    }
  }
  throw new Error(`Timed out waiting for ${path}`)
}

// A killed process stays visible until init has reaped it.
async function waitForExit(pid, timeoutMs = HANG_MS) {
  const deadline = performance.now() + timeoutMs
  while (processAlive(pid) && performance.now() < deadline) {
    await new Promise(resolve => setTimeout(resolve, 15))
  }
  return !processAlive(pid)
}

// It runs before the suite, because it takes process.kill away.
test('a pid file that names no other process gives no pid, and nothing is sent to a group', async t => {
  const owned = await fs.mkdtemp(join(tmpdir(), 'libration-pid-'))
  t.after(() => fs.rm(owned, { recursive: true, force: true }))
  const path = join(owned, 'helper.pid')
  assert.equal(readPid(path), null, 'no file')
  for (const text of ['', '0', '-1', '-0', ' ', '12x', '1.5', '1e3', String(process.pid)]) {
    writeFileSync(path, text)
    assert.equal(readPid(path), null, JSON.stringify(text))
  }
  writeFileSync(path, '4242')
  assert.equal(readPid(path), 4242)
  const sent = []
  t.mock.method(process, 'kill', (...signal) => { sent.push(signal); return true })
  for (const pid of [null, undefined, NaN, 0, -0, 1, -1, -4242, process.pid]) killLeftover(pid)
  assert.deepEqual(sent, [])
  killLeftover(4242)
  assert.deepEqual(sent, [[4242, 0], [4242, 'SIGKILL']])
})

describe('a11y profile and driver suite', { concurrency: 2 }, () => {
  describe('in-process driver checks', { concurrency: 1 }, () => {
    describe('profile cleanup with mocked fs.rm', { concurrency: 1 }, () => {
      test('transient ENOTEMPTY permits success only after the profile is gone', async t => {
        // The clock stands still: on a slow machine the grace would end the browser before it has noted Browser.close.
        const { result, error, profile, calls, codes, trace } = await profileCase(t, { clock: steppedClock() })
        assert.ifError(error)
        assert.deepEqual(result, { fixture: true })
        assert.deepEqual(codes, ['ENOTEMPTY'])
        assert.equal(calls, 2)
        await assert.rejects(fs.stat(profile), { code: 'ENOENT' })
        assert.equal(trace.at(-1), 'Browser.close')
      })

      test('a failed audit survives a transient cleanup error', async t => {
        const { error, profile, calls } = await profileCase(t, { auditFails: true })
        assert.match(error.message, /fictional audit failed/)
        assert.equal(calls, 2)
        await assert.rejects(fs.stat(profile), { code: 'ENOENT' })
      })

      test('persistent ENOTEMPTY fails a successful audit after bounded cleanup', async t => {
        const { error, calls, codes } = await profileCase(t, { busy: 'always' })
        assert.match(error.message, /ENOTEMPTY/)
        assert.ok(calls > 1 && calls <= 6)
        assert.equal(codes.length, calls)
      })

      test('a failed audit and permanent cleanup failure are both reported', async t => {
        const { error } = await profileCase(t, { auditFails: true, busy: 'always' })
        assert.match(error.message, /fictional audit failed/)
        assert.match(error.message, /ENOTEMPTY/)
      })

      test('profile removal waits for an inherited Chromium pipe to drain', async t => {
        // The clock stands still: only the pipe's end can finish the close.
        const { error, calls, profile } = await profileCase(t, { busy: 'never', shell: 'drain', clock: steppedClock() })
        assert.ifError(error)
        assert.equal(calls, 1)
        await assert.rejects(fs.stat(profile), { code: 'ENOENT' })
      })

      test('a browser that ignores graceful close and TERM is reaped before success', async t => {
        const clock = steppedClock()
        const { error, calls, trace, profile } = await profileCase(t, {
          busy: 'never', shell: 'stubborn', clock,
          async meanwhile(command) {
            for (const received of ['Browser.close', 'SIGTERM']) {
              await until(() => asked(command, received), received)
              await clock.advance(1000)
            }
          },
        })
        assert.ifError(error)
        assert.deepEqual(trace.slice(-2), ['Browser.close', 'SIGTERM'])
        assert.equal(calls, 1)
        await assert.rejects(fs.stat(profile), { code: 'ENOENT' })
      })
    })

    describe('closing the browser', { concurrency: 1 }, () => {
      // Its --version answers, it runs the audit, and at Browser.close it does what the case says.
      const closing = async (t, atClose) => {
        const owned = await fs.mkdtemp(join(tmpdir(), 'libration-closing-'))
        t.after(() => fs.rm(owned, { recursive: true, force: true }))
        const command = join(owned, 'browser')
        await fs.writeFile(command, fixture
          .replace("let width\n", "for (const [name, value] of [['.profile', process.env.HOME], ['.pid', process.pid]]) {\n  require('node:fs').writeFileSync(__filename + name, String(value))\n}\nlet width\n")
          .replace("      process.exit(0)\n    }\n  }\n})", `      ${atClose}\n    }\n  }\n})`), { mode: 0o700 })
        return command
      }

      test('a driver that stood still past the grace still sees that the browser has closed', async t => {
        const command = await closing(t, 'process.exit(0)')
        const signals = []
        const kill = process.kill
        t.mock.method(process, 'kill', (pid, signal) => { signals.push(signal); return kill.call(process, pid, signal) })
        const clock = {
          now: () => performance.now(),
          clearTimeout: timer => clearTimeout(timer),
          setTimeout(run, ms) {
            const timer = setTimeout(run, ms)
            // Stand still from the start of the grace until it is over and the browser is gone.
            if (ms === 1000) {
              setImmediate(() => {
                const over = performance.now() + ms + 200
                // Its parent stands still, so a browser that is gone stays a zombie; one that was reaped before has no line at all.
                const pid = String(readPid(command + '.pid'))
                const gone = () => /^(Z|$)/.test(spawnSync('ps', ['-o', 'stat=', '-p', pid], { encoding: 'utf8' }).stdout.trim())
                while (performance.now() < over || (!gone() && performance.now() < over + HANG_MS));
              })
            }
            return timer
          },
        }
        assert.deepEqual(await runChromium(command, '<title>Fictional stall</title>', 320, false, { clock }), { fixture: true })
        assert.ok(!signals.includes('SIGTERM'), `the closed browser was sent ${signals.join(', ')}`)
      })

      test('a browser that never closes ends the run after the last wait, says why, and keeps its profile', async t => {
        // The leader leaves; a descendant in a group of its own keeps stderr open.
        const command = await closing(t, `
          const holder = require('node:child_process').spawn(process.execPath,
            ['-e', 'setInterval(() => {}, 1000)'], { stdio: ['ignore', 'ignore', 2], detached: true })
          require('node:fs').writeFileSync(__filename + '.holder', String(holder.pid))
          process.exit(0)`)
        const clock = steppedClock()
        const leader = browserProcess(t, command)
        const run = watch(runChromium(command, '<title>Fictional holder</title>', 320, false, { clock }))
        let holder = null
        try {
          holder = await waitForPid(command + '.holder')
          assert.equal(await waitForExit(await waitForPid(command + '.pid')), true, 'the leader leaves by itself')
          // Node may tell the driver of the end of the leader's own pipes some time after its exit.
          await until(() => leader().exitCode !== null && leader().stdio[3].closed && leader().stdio[4].closed, "the end of the leader's own pipes")
          await turns()
          assert.deepEqual(clock.running(), [1000], 'the first grace')
          await clock.advance(1000)
          await clock.advance(1000)
          await clock.advance(29999)
          assert.equal(run.settled, false, 'nothing more can be sent, so the last wait is long')
          await clock.advance(1)
          await run.ended()
          assert.equal(run.error?.message, 'Chromium did not close before the shutdown deadline'
            + ' (exit 0, open pipes: 2). Its profile was retained.')
          const profile = await fs.readFile(command + '.profile', 'utf8')
          await fs.stat(profile)
          await fs.rm(profile, { recursive: true, force: true })
        } finally {
          killLeftover(holder)
        }
      })
    })

    describe('in-process driver behavior', { concurrency: 2 }, () => {
      test('runChromium rejects unstringifiable DevTools error with BrowserDiagnostic', async t => {
        const owned = await fs.mkdtemp(join(tmpdir(), 'libration-diag-test-'))
        t.after(() => fs.rm(owned, { recursive: true, force: true }))
        const command = join(owned, 'bad-error')
        await fs.writeFile(command, `#!/usr/bin/env node
const fs = require('node:fs')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
setTimeout(() => process.exit(97), 20000)
let input = ''
fs.createReadStream(null, { fd: 3, encoding: 'utf8' }).on('data', chunk => {
  input += chunk
  let end
  while ((end = input.indexOf('\\0')) !== -1) {
    const { id, method } = JSON.parse(input.slice(0, end))
    input = input.slice(end + 1)
    if (method === 'Target.getTargets') {
      fs.writeSync(4, JSON.stringify({ id, error: { message: { toString: null, valueOf: null } } }) + '\\0')
    }
  }
})
`, { mode: 0o700 })
        await assert.rejects(
          runChromium(command, '<title>Fictional</title>', 320),
          error => error instanceof BrowserDiagnostic && error.message === 'DevTools command failed.',
        )
      })

      test('StringDecoder reassembles multi-byte UTF-8 frames split across pipe chunks', async t => {
        const owned = await fs.mkdtemp(join(tmpdir(), 'libration-utf8-test-'))
        t.after(() => fs.rm(owned, { recursive: true, force: true }))
        const command = join(owned, 'split-utf8')
        const expectedText = 'Campus notice — verified ✓'
        await fs.writeFile(command, `#!/usr/bin/env node
const fs = require('node:fs')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
let input = ''
fs.createReadStream(null, { fd: 3, encoding: 'utf8' }).on('data', chunk => {
  input += chunk
  let end
  while ((end = input.indexOf('\\0')) !== -1) {
    const { id, method, params } = JSON.parse(input.slice(0, end))
    input = input.slice(end + 1)
    let result = {}
    if (method === 'Target.getTargets') {
      result = { targetInfos: [{ targetId: 'fictional-target', type: 'page', url: 'about:blank' }] }
    }
    if (method === 'Target.attachToTarget') result = { sessionId: 'fictional-session' }
    if (method === 'Runtime.evaluate') {
      if (params.expression.includes('document.readyState')) result = { result: { value: true } }
      else {
        const payload = JSON.stringify({ note: ${JSON.stringify(expectedText)} })
        // Split the raw 3-byte UTF-8 em-dash inside the returned value across chunks.
        const raw = Buffer.from(JSON.stringify({ id, result: { result: { value: payload } } }) + '\\0', 'utf8')
        const emDashByte = raw.indexOf(0xe2)
        fs.writeSync(4, raw.subarray(0, emDashByte + 1))
        setTimeout(() => fs.writeSync(4, raw.subarray(emDashByte + 1)), 15)
        continue
      }
    }
    fs.writeSync(4, JSON.stringify({ id, result }) + '\\0')
    if (method === 'Browser.close') process.exit(0)
  }
})
`, { mode: 0o700 })
        const result = await runChromium(command, '<title>Fictional UTF-8</title>', 320)
        assert.deepEqual(result, { note: expectedText })
      })

      test('visibleAtFocus bounds hit-tests on large obscured controls and finds exposed corners', async () => {
        const { visibleAtFocus } = await loadBrowserScan()
        const dom = new JSDOM('<button id="big">Submit</button><div id="cover"></div>')
        const { window } = dom
        Object.defineProperty(window, 'innerWidth', { value: 1280, configurable: true })
        Object.defineProperty(window, 'innerHeight', { value: 900, configurable: true })
        const button = window.document.getElementById('big')
        const cover = window.document.getElementById('cover')
        button.getClientRects = () => [{ left: 0, top: 0, right: 1200, bottom: 800 }]

        let calls = 0
        window.document.elementFromPoint = () => {
          calls += 1
          return cover
        }
        assert.equal(visibleAtFocus(button), false)
        assert.ok(calls > 0 && calls <= 400, `expected bounded sampling (<= 400 calls), got ${calls}`)

        let cornerCalls = 0
        window.document.elementFromPoint = (x, y) => {
          cornerCalls += 1
          return x > 1190 && y > 790 ? button : cover
        }
        assert.equal(visibleAtFocus(button), true)
        assert.ok(cornerCalls <= 20, `expected corner hit quickly, got ${cornerCalls}`)
      })

      test('auditDocument enforces form-level missing-focus-targets even when an outside link is visible', async () => {
        const { AuditFailure, auditDocument } = await loadBrowserScan()
        const tags = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22a', 'wcag22aa']
        const expectedRules = axe.getRules(tags)
          .filter(rule => !rule.tags.includes('experimental') && !rule.tags.includes('deprecated'))
          .map(rule => ({ id: rule.ruleId, nodes: [] }))
        const fakeAxe = {
          run: async () => ({ violations: [], incomplete: [], passes: expectedRules, inapplicable: [] }),
        }

        function makeDocument(formInnerHtml, visibleControlIds) {
          const dom = new JSDOM(
            `<!doctype html><html lang="en"><body><a id="nav" href="/help">Help</a><form id="f">${formInnerHtml}</form></body></html>`,
          )
          const { window } = dom
          Object.defineProperty(window, 'innerWidth', { value: 320, configurable: true })
          Object.defineProperty(window, 'innerHeight', { value: 900, configurable: true })
          const rect = [{ left: 10, top: 10, right: 120, bottom: 50 }]
          for (const el of window.document.querySelectorAll('a, form, button')) {
            const shown = el.tagName === 'FORM' || visibleControlIds.has(el.id)
            el.getClientRects = () => (shown ? rect : [])
          }
          window.document.elementFromPoint = () => window.document.activeElement
          return window.document
        }

        const emptyFormDoc = makeDocument('<button id="submit" style="display:none">Send</button>', new Set(['nav']))
        await assert.rejects(
          auditDocument('form-without-controls', emptyFormDoc, fakeAxe, true),
          error => error instanceof AuditFailure && error.category === 'missing-focus-targets',
        )

        const populatedFormDoc = makeDocument('<button id="submit">Send</button>', new Set(['nav', 'submit']))
        const ok = await auditDocument('form-with-controls', populatedFormDoc, fakeAxe, true)
        assert.equal(ok.focus.targets, 2)
        assert.deepEqual(ok.focus.failures, [])
      })

      test('Target.getTargets falls back to Target.createTarget when no initial page target exists', async t => {
        const owned = await fs.mkdtemp(join(tmpdir(), 'libration-target-fallback-'))
        t.after(() => fs.rm(owned, { recursive: true, force: true }))
        const command = join(owned, 'no-initial-page')
        await fs.writeFile(command, `#!/usr/bin/env node
const { appendFileSync, createReadStream, writeSync } = require('node:fs')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
let input = ''
createReadStream(null, { fd: 3, encoding: 'utf8' }).on('data', chunk => {
  input += chunk
  let end
  while ((end = input.indexOf('\\0')) !== -1) {
    const { id, method, params } = JSON.parse(input.slice(0, end))
    input = input.slice(end + 1)
    appendFileSync(__filename + '.trace', method + '\\n')
    let result = {}
    if (method === 'Target.getTargets') result = { targetInfos: [{ targetId: 'sw-1', type: 'service_worker' }] }
    if (method === 'Target.createTarget') result = { targetId: 'created-page-target' }
    if (method === 'Target.attachToTarget') {
      if (params.targetId !== 'created-page-target') process.exit(29)
      result = { sessionId: 'fictional-session' }
    }
    if (method === 'Runtime.evaluate') {
      result = params.expression.includes('document.readyState')
        ? { result: { value: true } }
        : { result: { value: encodeURIComponent(JSON.stringify({ fallback: true })) } }
    }
    writeSync(4, JSON.stringify({ id, result }) + '\\0')
    if (method === 'Browser.close') process.exit(0)
  }
})
`, { mode: 0o700 })
        const result = await runChromium(command, '<title>Fictional fallback</title>', 320)
        assert.deepEqual(result, { fallback: true })
        const trace = (await fs.readFile(command + '.trace', 'utf8')).trim().split('\n')
        assert.equal(trace[0], 'Target.getTargets')
        assert.equal(trace[1], 'Target.createTarget')
        assert.equal(trace[2], 'Target.attachToTarget')
      })

      test('command deadline accommodates slow CDP replies when budgeted and fails fast when exceeded', async t => {
        const owned = await fs.mkdtemp(join(tmpdir(), 'libration-cmd-deadline-'))
        t.after(() => fs.rm(owned, { recursive: true, force: true }))
        const command = join(owned, 'slow-cdp')
        await fs.writeFile(command, `#!/usr/bin/env node
const { appendFileSync, createReadStream, existsSync, writeSync } = require('node:fs')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
let input = ''
createReadStream(null, { fd: 3, encoding: 'utf8' }).on('data', chunk => {
  input += chunk
  let end
  while ((end = input.indexOf('\\0')) !== -1) {
    const { id, method, params } = JSON.parse(input.slice(0, end))
    input = input.slice(end + 1)
    appendFileSync(__filename + '.trace', method + '\\n')
    const reply = (result) => {
      try { writeSync(4, JSON.stringify({ id, result }) + '\\0') } catch {}
    }
    if (method === 'Target.getTargets') {
      reply({ targetInfos: [{ targetId: 'fictional-target', type: 'page' }] })
    } else if (method === 'Target.attachToTarget') {
      // The reply is as slow as the test makes it.
      const waiting = setInterval(() => {
        if (!existsSync(__filename + '.release')) return
        clearInterval(waiting)
        reply({ sessionId: 'fictional-session' })
      }, 5)
    } else if (method === 'Runtime.evaluate') {
      reply(params.expression.includes('document.readyState')
        ? { result: { value: true } }
        : { result: { value: encodeURIComponent(JSON.stringify({ slowOk: true })) } })
    } else {
      reply({})
      if (method === 'Browser.close') process.exit(0)
    }
  }
})
`, { mode: 0o700 })

        const refusedShell = join(owned, 'never-released')
        await fs.copyFile(command, refusedShell)

        const start = async (shell, commandTimeoutMs) => {
          const clock = steppedClock()
          const run = watch(runChromium(shell, '<title>Fictional slow</title>', 320, false, { commandTimeoutMs, clock }))
          await until(() => run.settled || asked(shell, 'Target.attachToTarget'), 'the slow command')
          await clock.advance(commandTimeoutMs - 1)
          assert.equal(run.settled, false, `the command must have all of its ${commandTimeoutMs} ms`)
          return { clock, run }
        }
        const [slow, refused] = await Promise.all([start(command, 2500), start(refusedShell, 600)])
        await fs.writeFile(command + '.release', '')
        await slow.run.ended()
        assert.deepEqual(slow.run.value, { slowOk: true })
        await refused.clock.advance(1)
        await refused.run.ended()
        assert.ok(refused.run.error instanceof BrowserDiagnostic)
        assert.equal(refused.run.error.message, 'Chromium did not answer Target.attachToTarget within 600 ms.')
      })

      test('pollPage fails fast on renderer exceptionDetails and honors commandTimeoutMs when load stalls', async t => {
        const owned = await fs.mkdtemp(join(tmpdir(), 'libration-poll-test-'))
        t.after(() => fs.rm(owned, { recursive: true, force: true }))
        const makeShell = async (name, evalResult) => {
          const command = join(owned, name)
          await fs.writeFile(command, `#!/usr/bin/env node
const { appendFileSync, createReadStream, writeSync } = require('node:fs')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
let input = ''
createReadStream(null, { fd: 3, encoding: 'utf8' }).on('data', chunk => {
  input += chunk
  let end
  while ((end = input.indexOf('\\0')) !== -1) {
    const { id, method } = JSON.parse(input.slice(0, end))
    input = input.slice(end + 1)
    appendFileSync(__filename + '.trace', method + '\\n')
    let result = {}
    if (method === 'Target.getTargets') result = { targetInfos: [{ targetId: 'fictional-target', type: 'page' }] }
    if (method === 'Target.attachToTarget') result = { sessionId: 'fictional-session' }
    if (method === 'Runtime.evaluate') result = ${evalResult}
    writeSync(4, JSON.stringify({ id, result }) + '\\0')
    if (method === 'Browser.close') process.exit(0)
  }
})
`, { mode: 0o700 })
          return command
        }

        const [throwsShell, stallsShell] = await Promise.all([
          makeShell(
            'throws-on-poll',
            `{ result: {}, exceptionDetails: { text: 'Uncaught', exception: { description: 'ReferenceError: boom' } } }`,
          ),
          makeShell('stalls-on-poll', `{ result: { value: false } }`),
        ])
        await assert.rejects(
          runChromium(throwsShell, '<title>Fictional throw</title>', 320),
          error => error instanceof BrowserDiagnostic
            && error.message === 'Chromium renderer threw while waiting for the audit page.',
        )
        assert.equal(await asked(throwsShell, 'Runtime.evaluate'), 1, 'a renderer exception must end the poll at once')

        const clock = steppedClock()
        const stall = watch(runChromium(stallsShell, '<title>Fictional stall</title>', 320, false, { commandTimeoutMs: 800, clock }))
        // The pause after the first unfinished reply is 50 ms; the second question then has 60 ms left.
        await until(() => stall.settled || clock.running().includes(50), 'the first pause')
        await clock.advance(740)
        await until(() => stall.settled || clock.running().includes(50), 'the second pause')
        await clock.advance(59)
        assert.equal(stall.settled, false, 'the load must have all of its 800 ms')
        await clock.advance(1)
        await stall.ended()
        assert.ok(stall.error instanceof BrowserDiagnostic)
        assert.equal(stall.error.message, 'Chromium did not finish loading the audit page.')
      })

      test('pollPage translates a final-sliver Runtime.evaluate timeout into timeoutMessage and preserves pipe-close diagnostics', async t => {
        const owned = await fs.mkdtemp(join(tmpdir(), 'libration-poll-sliver-'))
        t.after(() => fs.rm(owned, { recursive: true, force: true }))
        const slowStall = join(owned, 'slow-stall-on-poll')
        const pipeCloseOnPoll = join(owned, 'pipe-close-on-poll')
        await Promise.all([
          fs.writeFile(slowStall, `#!/usr/bin/env node
const { appendFileSync, createReadStream, writeSync } = require('node:fs')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
let evaluations = 0
let input = ''
createReadStream(null, { fd: 3, encoding: 'utf8' }).on('data', chunk => {
  input += chunk
  let end
  while ((end = input.indexOf('\\0')) !== -1) {
    const { id, method } = JSON.parse(input.slice(0, end))
    input = input.slice(end + 1)
    let result = {}
    if (method === 'Target.getTargets') result = { targetInfos: [{ targetId: 'fictional-target', type: 'page' }] }
    if (method === 'Target.attachToTarget') result = { sessionId: 'fictional-session' }
    if (method === 'Runtime.evaluate') {
      appendFileSync(__filename + '.trace', method + '\\n')
      evaluations += 1
      // The first question is answered; the last one never is.
      if (evaluations === 1) writeSync(4, JSON.stringify({ id, result: { result: { value: false } } }) + '\\0')
      continue
    }
    try { writeSync(4, JSON.stringify({ id, result }) + '\\0') } catch {}
    if (method === 'Browser.close') process.exit(0)
  }
})
`, { mode: 0o700 }),
          fs.writeFile(pipeCloseOnPoll, `#!/usr/bin/env node
const { closeSync, createReadStream, writeSync } = require('node:fs')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
setTimeout(() => process.exit(97), 90000)
let input = ''
createReadStream(null, { fd: 3, encoding: 'utf8' }).on('data', chunk => {
  input += chunk
  let end
  while ((end = input.indexOf('\\0')) !== -1) {
    const { id, method } = JSON.parse(input.slice(0, end))
    input = input.slice(end + 1)
    if (method === 'Browser.close') process.exit(0)
    let result = {}
    if (method === 'Target.getTargets') result = { targetInfos: [{ targetId: 'fictional-target', type: 'page' }] }
    if (method === 'Target.attachToTarget') result = { sessionId: 'fictional-session' }
    if (method === 'Runtime.evaluate') {
      closeSync(4)
      continue
    }
    try { writeSync(4, JSON.stringify({ id, result }) + '\\0') } catch {}
  }
})
`, { mode: 0o700 }),
        ])

        const clock = steppedClock()
        const sliver = watch(runChromium(slowStall, '<title>Fictional slow stall</title>', 320, false, { commandTimeoutMs: 600, clock }))
        await until(() => sliver.settled || clock.running().includes(50), 'the pause after the first reply')
        await clock.advance(50)
        await until(() => sliver.settled || asked(slowStall, 'Runtime.evaluate').then(count => count === 2), 'the last question')
        assert.deepEqual(clock.running(), [550], 'the last question has what is left of the 600 ms')
        await clock.advance(549)
        assert.equal(sliver.settled, false)
        await clock.advance(1)
        await sliver.ended()
        assert.ok(sliver.error instanceof BrowserDiagnostic)
        assert.equal(sliver.error.message, 'Chromium did not finish loading the audit page.')
        assert.equal(await asked(slowStall, 'Runtime.evaluate'), 2)

        const pipeClock = steppedClock()
        const pipe = watch(runChromium(pipeCloseOnPoll, '<title>Fictional pipe close</title>', 320, false, { clock: pipeClock }))
        await until(() => pipe.settled || pipeClock.running().includes(500), 'the closed pipe to be seen')
        await pipeClock.advance(500)
        await pipe.ended()
        assert.ok(pipe.error instanceof BrowserDiagnostic)
        assert.equal(pipe.error.message,
          'Chromium did not answer Runtime.evaluate (DevTools pipe closed before the process exited).')
      })

      test('child exit cancels pipeCloseTimer so delayed stderr drain preserves startup classification', async t => {
        const owned = await fs.mkdtemp(join(tmpdir(), 'libration-exit-race-'))
        t.after(() => fs.rm(owned, { recursive: true, force: true }))
        const command = join(owned, 'delayed-stderr-exit')
        await fs.writeFile(command, `#!/usr/bin/env node
const { spawn } = require('node:child_process')
const { closeSync, existsSync } = require('node:fs')
// The leader closes its pipes and exits 23 when it is told to. Its child still holds fd 2, and says why only later.
spawn(process.execPath, ['-e', \`
  const { existsSync, writeSync } = require('node:fs')
  setTimeout(() => process.exit(97), 90000)
  setInterval(() => { if (existsSync(process.argv[1])) { writeSync(2, 'No usable sandbox!'); process.exit(0) } }, 5)
\`, __filename + '.drain'], { stdio: ['ignore', 'ignore', 2] })
closeSync(3)
closeSync(4)
setTimeout(() => process.exit(97), 90000)
setInterval(() => { if (existsSync(__filename + '.exit')) process.exit(23) }, 5)
`, { mode: 0o700 })
        const clock = steppedClock()
        // All but the command's own 30 s.
        const limits = () => clock.running().filter(ms => ms < 30000)
        const leader = browserProcess(t, command)
        const run = watch(runChromium(command, '<title>Fictional exit race</title>', 320, false, { clock }))
        try {
          await until(() => run.settled || limits().length > 0, 'the closed pipe to be seen')
          assert.deepEqual(limits(), [500], 'the limit for the exit after the pipe has closed')
          await clock.advance(499)
          assert.equal(run.settled, false, 'the browser must have all of its 500 ms to exit')
          await fs.writeFile(command + '.exit', '')
          await until(() => leader().exitCode !== null, 'the exit of the browser')
          assert.deepEqual(limits(), [500], "the exit must end the pipe's limit and start the one for stderr")
          await clock.advance(499)
          assert.equal(run.settled, false, 'stderr must have all of its 500 ms')
        } finally {
          await Promise.all(['.exit', '.drain'].map(name => fs.writeFile(command + name, '')))
          await run.ended()
        }
        assert.ok(run.error instanceof BrowserDiagnostic)
        assert.equal(run.error.message, 'Chromium startup failed at Target.getTargets (exit 23): sandbox unavailable.')
      })

      test('probeVersion drainTimer reaps non-detached helper children on exit 0 and exit 3', { concurrency: true }, async t => {
        const owned = await fs.mkdtemp(join(tmpdir(), 'libration-version-drain-reap-'))
        t.after(() => fs.rm(owned, { recursive: true, force: true }))

        await Promise.all([
          ['exit-0', 0, 'console.log("Chromium 159.0.0.0")'],
          ['exit-3', 3, 'process.stderr.write("fictional version error\\n")'],
        ].map(([label, exitCode, outputLine]) => t.test(label, async () => {
          const command = join(owned, `version-helper-${label}`)
          const helperPidFile = command + '.helper.pid'
          await fs.writeFile(command, `#!/usr/bin/env node
const { spawn } = require('node:child_process')
const { writeFileSync } = require('node:fs')
const helper = spawn(process.execPath, [
  '-e', "process.on('SIGTERM', () => {}); setInterval(() => {}, 1000)",
], { stdio: ['ignore', 'inherit', 'inherit'] })
writeFileSync(${JSON.stringify(helperPidFile)}, String(helper.pid))
${outputLine}
process.exit(${exitCode})
`, { mode: 0o700 })

          let helperPid = null
          try {
            const result = await findChromium({
              PATH: process.env.PATH,
              LIBRATION_BROWSER_SHELL: command,
              [versionDeadlineVariable]: String(HANG_MS),
            })
            if (exitCode === 0) {
              assert.equal(result.command, command)
              assert.equal(result.version, 'Chromium 159.0.0.0')
            } else {
              assert.match(result.error, /exited with status 3/)
            }
            helperPid = readPid(helperPidFile)
            assert.ok(helperPid !== null, 'helper child should have started')
            assert.equal(await waitForExit(helperPid), true, `probeVersion drainTimer must reap non-detached helper on ${label}`)
          } finally {
            killLeftover(helperPid)
          }
        })))
      })

      test('probeVersion close reaps non-detached stdio:ignore helpers while leaving detached descendants alive', { concurrency: true }, async t => {
        const owned = await fs.mkdtemp(join(tmpdir(), 'libration-version-close-reap-'))
        t.after(() => fs.rm(owned, { recursive: true, force: true }))

        await Promise.all([
          t.test('non-detached stdio:ignore helper is reaped on close', async () => {
            const command = join(owned, 'version-nondetached-ignore')
            const helperPidFile = command + '.helper.pid'
            await fs.writeFile(command, `#!/usr/bin/env node
const { spawn } = require('node:child_process')
const { writeFileSync } = require('node:fs')
const helper = spawn(process.execPath, [
  '-e', "process.on('SIGTERM', () => {}); setInterval(() => {}, 1000)",
], { stdio: 'ignore' })
writeFileSync(${JSON.stringify(helperPidFile)}, String(helper.pid))
console.log('Chromium 159.0.0.0')
process.exit(0)
`, { mode: 0o700 })

            let helperPid = null
            try {
              const result = await findChromium({
                PATH: process.env.PATH,
                LIBRATION_BROWSER_SHELL: command,
                [versionDeadlineVariable]: String(HANG_MS),
              })
              assert.equal(result.command, command)
              assert.equal(result.version, 'Chromium 159.0.0.0')
              helperPid = readPid(helperPidFile)
              assert.ok(helperPid !== null, 'helper child should have started')
              assert.equal(await waitForExit(helperPid), true, 'probeVersion close must reap non-detached stdio:ignore helper')
            } finally {
              killLeftover(helperPid)
            }
          }),

          t.test('detached stdio:ignore descendant survives close', async () => {
            const command = join(owned, 'version-detached-ignore')
            const helperPidFile = command + '.detached.pid'
            await fs.writeFile(command, `#!/usr/bin/env node
const { spawn } = require('node:child_process')
const { writeFileSync } = require('node:fs')
const helper = spawn(process.execPath, [
  '-e', "setInterval(() => {}, 1000)",
], { stdio: 'ignore', detached: true })
writeFileSync(${JSON.stringify(helperPidFile)}, String(helper.pid))
helper.unref()
console.log('Chromium 159.0.0.0')
process.exit(0)
`, { mode: 0o700 })

            let helperPid = null
            try {
              const result = await findChromium({
                PATH: process.env.PATH,
                LIBRATION_BROWSER_SHELL: command,
                [versionDeadlineVariable]: String(HANG_MS),
              })
              assert.equal(result.command, command)
              assert.equal(result.version, 'Chromium 159.0.0.0')
              helperPid = readPid(helperPidFile)
              assert.ok(helperPid !== null, 'helper child should have started')
              await new Promise(resolve => setTimeout(resolve, 60))
              assert.equal(processAlive(helperPid), true, 'detached descendant must survive probeVersion close')
            } finally {
              killLeftover(helperPid)
            }
          }),
        ])
      })

      test('closeChromium reaps non-detached PGID helpers on exitDrainTimer and stdio:ignore close while leaving detached descendants alive', { concurrency: true }, async t => {
        const owned = await fs.mkdtemp(join(tmpdir(), 'libration-close-reap-'))
        t.after(() => fs.rm(owned, { recursive: true, force: true }))

        await Promise.all([
          t.test('startup crash helper holding stderr past exitDrainTimer is reaped', async () => {
            const command = join(owned, 'crash-stderr-helper')
            const helperPidFile = command + '.helper.pid'
            await fs.writeFile(command, `#!/usr/bin/env node
const { spawn } = require('node:child_process')
const { writeFileSync } = require('node:fs')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
const helper = spawn(process.execPath, [
  '-e', "process.on('SIGTERM', () => {}); setInterval(() => {}, 1000)",
], { stdio: ['ignore', 'ignore', 2] })
writeFileSync(${JSON.stringify(helperPidFile)}, String(helper.pid))
process.stderr.write('No usable sandbox!\\n', () => process.exit(23))
`, { mode: 0o700 })

            let helperPid = null
            try {
              const clock = steppedClock()
              const leader = browserProcess(t, command)
              const run = watch(runChromium(command, '<title>Fictional crash stderr</title>', 320, false, { clock }))
              await until(() => run.settled || Number.isInteger(leader()?.exitCode), 'the exit of the browser')
              await clock.advance(499)
              assert.equal(run.settled, false, 'stderr must have all of its 500 ms')
              await clock.advance(1)
              await run.ended()
              assert.ok(run.error instanceof BrowserDiagnostic)
              assert.equal(run.error.message, 'Chromium startup failed at Target.getTargets (exit 23): sandbox unavailable.')
              helperPid = readPid(helperPidFile)
              assert.ok(helperPid !== null, 'helper child should have started')
              assert.equal(await waitForExit(helperPid), true, 'exitDrainTimer/closeChromium must reap stderr-holding helper')
            } finally {
              killLeftover(helperPid ?? readPid(helperPidFile))
            }
          }),

          t.test('normal rc=0 non-detached stdio:ignore helper is reaped on close', async () => {
            const command = join(owned, 'rc0-ignore-helper')
            const helperPidFile = command + '.helper.pid'
            await fs.writeFile(command, `#!/usr/bin/env node
const { spawn } = require('node:child_process')
const { createReadStream, writeFileSync, writeSync } = require('node:fs')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
let input = ''
createReadStream(null, { fd: 3, encoding: 'utf8' }).on('data', chunk => {
  input += chunk
  let end
  while ((end = input.indexOf('\\0')) !== -1) {
    const { id, method, params } = JSON.parse(input.slice(0, end))
    input = input.slice(end + 1)
    let result = {}
    if (method === 'Target.getTargets') result = { targetInfos: [{ targetId: 'fictional-target', type: 'page' }] }
    if (method === 'Target.attachToTarget') result = { sessionId: 'fictional-session' }
    if (method === 'Runtime.evaluate') {
      result = params.expression.includes('document.readyState')
        ? { result: { value: true } }
        : { result: { value: encodeURIComponent(JSON.stringify({ ok: true })) } }
    }
    writeSync(4, JSON.stringify({ id, result }) + '\\0')
    if (method === 'Browser.close') {
      const helper = spawn(process.execPath, [
        '-e', "process.on('SIGTERM', () => {}); setInterval(() => {}, 1000)",
      ], { stdio: 'ignore' })
      writeFileSync(${JSON.stringify(helperPidFile)}, String(helper.pid))
      process.exit(0)
    }
  }
})
`, { mode: 0o700 })

            let helperPid = null
            try {
              const result = await runChromium(command, '<title>Fictional rc0</title>', 320, false,
                { clock: patientClock(helperPidFile, readFileSync) })
              assert.deepEqual(result, { ok: true })
              helperPid = readPid(helperPidFile)
              assert.ok(helperPid !== null, 'helper child should have started')
              assert.equal(await waitForExit(helperPid), true, 'closeChromium must reap non-detached stdio:ignore helper on rc=0')
            } finally {
              killLeftover(helperPid)
            }
          }),

          t.test('crash exit non-detached stdio:ignore helper is reaped on close', async () => {
            const command = join(owned, 'crash-ignore-helper')
            const helperPidFile = command + '.helper.pid'
            await fs.writeFile(command, `#!/usr/bin/env node
const { spawn } = require('node:child_process')
const { writeFileSync } = require('node:fs')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
const helper = spawn(process.execPath, [
  '-e', "process.on('SIGTERM', () => {}); setInterval(() => {}, 1000)",
], { stdio: 'ignore' })
writeFileSync(${JSON.stringify(helperPidFile)}, String(helper.pid))
process.exit(23)
`, { mode: 0o700 })

            let helperPid = null
            try {
              // The clock stands still: only the end of the browser can end the run.
              const run = watch(runChromium(command, '<title>Fictional crash ignore</title>', 320, false, { clock: steppedClock() }))
              await run.ended()
              assert.ok(run.error instanceof BrowserDiagnostic)
              assert.equal(run.error.message, 'Chromium startup failed at Target.getTargets (exit 23): unclassified startup failure.')
              helperPid = readPid(helperPidFile)
              assert.ok(helperPid !== null, 'helper child should have started')
              assert.equal(await waitForExit(helperPid), true, 'closeChromium must reap non-detached stdio:ignore helper on crash')
            } finally {
              killLeftover(helperPid)
            }
          }),

          t.test('detached stdio:ignore descendant survives closeChromium', async () => {
            const command = join(owned, 'rc0-detached-helper')
            const helperPidFile = command + '.detached.pid'
            await fs.writeFile(command, `#!/usr/bin/env node
const { spawn } = require('node:child_process')
const { createReadStream, writeFileSync, writeSync } = require('node:fs')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
let input = ''
createReadStream(null, { fd: 3, encoding: 'utf8' }).on('data', chunk => {
  input += chunk
  let end
  while ((end = input.indexOf('\\0')) !== -1) {
    const { id, method, params } = JSON.parse(input.slice(0, end))
    input = input.slice(end + 1)
    let result = {}
    if (method === 'Target.getTargets') result = { targetInfos: [{ targetId: 'fictional-target', type: 'page' }] }
    if (method === 'Target.attachToTarget') result = { sessionId: 'fictional-session' }
    if (method === 'Runtime.evaluate') {
      result = params.expression.includes('document.readyState')
        ? { result: { value: true } }
        : { result: { value: encodeURIComponent(JSON.stringify({ detachedOk: true })) } }
    }
    writeSync(4, JSON.stringify({ id, result }) + '\\0')
    if (method === 'Browser.close') {
      const helper = spawn(process.execPath, [
        '-e', "setInterval(() => {}, 1000)",
      ], { stdio: 'ignore', detached: true })
      writeFileSync(${JSON.stringify(helperPidFile)}, String(helper.pid))
      helper.unref()
      process.exit(0)
    }
  }
})
`, { mode: 0o700 })

            let helperPid = null
            try {
              const result = await runChromium(command, '<title>Fictional detached</title>', 320, false,
                { clock: patientClock(helperPidFile, readFileSync) })
              assert.deepEqual(result, { detachedOk: true })
              helperPid = readPid(helperPidFile)
              assert.ok(helperPid !== null, 'helper child should have started')
              await new Promise(resolve => setTimeout(resolve, 60))
              assert.equal(processAlive(helperPid), true, 'detached descendant must survive closeChromium')
            } finally {
              killLeftover(helperPid)
            }
          }),
        ])
      })
    })
  })

  describe('isolated driver subprocesses', { concurrency: 2 }, () => {
    test('server output preserves completed WCAG findings alongside a permanent removal failure', async t => {
      const owned = await fs.mkdtemp(join(tmpdir(), 'libration-server-profile-test-'))
      t.after(() => fs.rm(owned, { recursive: true, force: true }))
      const command = join(owned, 'fictional-browser')
      const preload = join(owned, 'nonempty.mjs')
      await fs.writeFile(command, fixture, { mode: 0o700 })
      // Redirect only removal of the worker's own fictional browser directories.
      await fs.writeFile(preload, `
        import fs from 'node:fs/promises'
        import { syncBuiltinESMExports } from 'node:module'
        import { basename, dirname, resolve } from 'node:path'
        const remove = fs.rm
        fs.rm = (path, options) =>
          dirname(resolve(path)) === process.env.TMPDIR && basename(path).startsWith('libration-wcag-')
            ? fs.rmdir(path) : remove(path, options)
        syncBuiltinESMExports()
      `)
      const driver = fileURLToPath(new URL('./a11y.chromium.mjs', import.meta.url))
      const run = await spawnAsync(process.execPath, ['--import', preload, driver, '--server'], {
        env: { PATH: process.env.PATH, TMPDIR: owned, LIBRATION_BROWSER_SHELL: command },
        input: JSON.stringify({ fixture: '<title>Fictional page</title>' }), timeout: HANG_MS,
      })
      assert.ifError(run.error)
      assert.equal(run.status, 1)
      assert.match(run.stderr, /ENOTEMPTY/)
      assert.match(run.stderr, /fixture at 1280 violation: fictional WCAG finding/)
      assert.match(run.stderr, /fixture at 320 violation: fictional WCAG finding/)
      const trace = (await fs.readFile(command + '.trace', 'utf8')).trim().split('\n')
      assert.equal(trace.filter(method => method === 'Page.navigate').length, 2)
    })

    test('unstringifiable DevTools error.message fails with BrowserDiagnostic and cleans up', async t => {
      await runProtocolFault(
        t,
        'bad-error-message',
        `if (message.method === 'Target.getTargets') {
          fs.writeSync(4, JSON.stringify({ id: message.id, error: { message: { toString: null, valueOf: null } } }) + '\\0')
        }`,
        'DevTools command failed.',
      )
    })

    test('malformed DevTools frames, missing ids, and truncated pipe close fail fast without 20s hang', { concurrency: 3 }, async t => {
      const cases = [
        ['empty-object', `if (message.method === 'Target.getTargets') fs.writeSync(4, '{}\\0')`],
        ['non-integer-id', `if (message.method === 'Target.getTargets') fs.writeSync(4, '{"id":1.5,"result":{}}\\0')`],
        ['null-result', `if (message.method === 'Target.getTargets') fs.writeSync(4, JSON.stringify({ id: message.id, result: null }) + '\\0')`],
        ['array-result', `if (message.method === 'Target.getTargets') fs.writeSync(4, JSON.stringify({ id: message.id, result: [] }) + '\\0')`],
        ['missing-result', `if (message.method === 'Target.getTargets') fs.writeSync(4, JSON.stringify({ id: message.id }) + '\\0')`],
        ['non-array-target-infos', `if (message.method === 'Target.getTargets') fs.writeSync(4, JSON.stringify({ id: message.id, result: { targetInfos: 'not-an-array' } }) + '\\0')`],
        ['missing-target-id', `if (message.method === 'Target.getTargets') {
          fs.writeSync(4, JSON.stringify({ id: message.id, result: { targetInfos: [] } }) + '\\0')
        } else if (message.method === 'Target.createTarget') {
          fs.writeSync(4, JSON.stringify({ id: message.id, result: { targetId: '' } }) + '\\0')
        }`],
        ['non-string-session-id', `if (message.method === 'Target.getTargets') {
          fs.writeSync(4, JSON.stringify({ id: message.id, result: { targetInfos: [{ targetId: 'fictional-target', type: 'page' }] } }) + '\\0')
        } else if (message.method === 'Target.attachToTarget') {
          fs.writeSync(4, JSON.stringify({ id: message.id, result: { sessionId: 42 } }) + '\\0')
        }`],
        ['truncated-pipe-close', `if (message.method === 'Target.getTargets') {
          fs.writeSync(4, '{"id":1,"result":{"targetInfos":[{"targetId":"fictional')
          fs.closeSync(4)
        }`],
      ]
      const said = {
        'missing-target-id': 'Chromium first reply did not identify a target.',
        'non-string-session-id': 'Chromium did not identify a target session.',
      }
      await Promise.all(cases.map(([name, body]) => t.test(name, async sub => {
        const diagnostic = said[name] ?? 'Chromium returned an unreadable DevTools message.'
        await runProtocolFault(sub, name, body, diagnostic)
      })))
    })

    test('invalid LIBRATION_BROWSER_COMMAND_DEADLINE_MS is refused before asking or launching any browser', async t => {
      const owned = await fs.mkdtemp(join(tmpdir(), 'libration-bad-cmd-limit-'))
      t.after(() => fs.rm(owned, { recursive: true, force: true }))
      const command = join(owned, 'fictional-chromium')
      await fs.writeFile(command, `#!/usr/bin/env node
require('node:fs').writeFileSync(__filename + '.asked', '')
console.log('Chromium 159.0.0.0')
`, { mode: 0o700 })
      const driver = fileURLToPath(new URL('./a11y.chromium.mjs', import.meta.url))
      const expectedWords = `${commandDeadlineVariable} must be a whole number of milliseconds.\n`
      const maxTimeoutMs = 0x7fffffff
      const overflowTimeoutMs = 0x80000000
      const plainBad = ['', '0', '-1', '1.5', '5s', String(overflowTimeoutMs), '9007199254740992']
      const memberBad = ['0', String(overflowTimeoutMs)]
      const [plainRuns, memberRuns] = await Promise.all([
        Promise.all(plainBad.map(bad => spawnAsync(process.execPath, [driver, '--server'], {
          env: {
            PATH: process.env.PATH,
            TMPDIR: owned,
            LIBRATION_BROWSER_SHELL: command,
            [commandDeadlineVariable]: bad,
          },
          input: JSON.stringify({ fixture: '<title>Fictional page</title>' }),
          timeout: HANG_MS,
        }))),
        Promise.all(memberBad.map(bad => spawnAsync(process.execPath, [driver, '--server', '--member-report'], {
          env: {
            PATH: process.env.PATH,
            TMPDIR: owned,
            LIBRATION_BROWSER_SHELL: command,
            [commandDeadlineVariable]: bad,
          },
          input: JSON.stringify({ fixture: '<title>Fictional page</title>' }),
          timeout: HANG_MS,
        }))),
      ])
      for (const run of plainRuns) {
        assert.ifError(run.error)
        assert.equal(run.status, 1)
        assert.equal(run.stdout, '')
        assert.equal(run.stderr, expectedWords)
      }
      for (const member of memberRuns) {
        assert.ifError(member.error)
        assert.equal(member.status, 1)
        assert.equal(member.stderr, '')
        assert.deepEqual(JSON.parse(member.stdout), {
          browserErrors: ['Chromium command limit was refused.'],
          failures: [],
        })
      }
      await assert.rejects(
        runChromium(command, '<title>Fictional page</title>', 320, false, { commandTimeoutMs: overflowTimeoutMs }),
        error => error instanceof BrowserDiagnostic && error.message === 'Chromium command limit was refused.',
      )
      const badVersion = await findChromium({
        PATH: process.env.PATH,
        LIBRATION_BROWSER_SHELL: command,
        [versionDeadlineVariable]: String(overflowTimeoutMs),
      })
      assert.equal(badVersion.error, `${versionDeadlineVariable} must be a whole number of milliseconds.`)
      assert.deepEqual(badVersion.diagnostics, ['Chromium version check limit was refused.'])
      await assert.rejects(fs.stat(command + '.asked'), { code: 'ENOENT' })

      const maxAccepted = await spawnAsync(process.execPath, [driver, '--server', '--member-report'], {
        env: {
          PATH: process.env.PATH,
          TMPDIR: owned,
          LIBRATION_BROWSER_SHELL: command,
          [versionDeadlineVariable]: String(maxTimeoutMs),
          [commandDeadlineVariable]: String(maxTimeoutMs),
        },
        input: JSON.stringify({ fixture: '<title>Fictional page</title>' }),
        timeout: HANG_MS,
      })
      assert.ifError(maxAccepted.error)
      assert.equal(maxAccepted.stderr, '', '0x7fffffff must not emit TimeoutOverflowWarning on stderr')
      await fs.stat(command + '.asked')
    })

    test('closeChromium reaps a stubborn process-group helper holding stderr after the leader exits', async t => {
      const owned = await fs.mkdtemp(join(tmpdir(), 'libration-pgid-reap-'))
      t.after(() => fs.rm(owned, { recursive: true, force: true }))
      const command = join(owned, 'orphan-helper')
      const helperPidFile = command + '.helper.pid'
      await fs.writeFile(command, `#!/usr/bin/env node
const { spawn } = require('node:child_process')
const { createReadStream, writeFileSync, writeSync } = require('node:fs')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
let input = ''
createReadStream(null, { fd: 3, encoding: 'utf8' }).on('data', chunk => {
  input += chunk
  let end
  while ((end = input.indexOf('\\0')) !== -1) {
    const { id, method, params } = JSON.parse(input.slice(0, end))
    input = input.slice(end + 1)
    let result = {}
    if (method === 'Target.getTargets') result = { targetInfos: [{ targetId: 'fictional-target', type: 'page' }] }
    if (method === 'Target.attachToTarget') result = { sessionId: 'fictional-session' }
    if (method === 'Runtime.evaluate') {
      result = params.expression.includes('document.readyState')
        ? { result: { value: true } }
        : { result: { value: encodeURIComponent(JSON.stringify({ reaped: true })) } }
    }
    writeSync(4, JSON.stringify({ id, result }) + '\\0')
    if (method === 'Browser.close') {
      // Non-detached helper stays in the browser's process group, ignores SIGTERM, and holds stderr open.
      const helper = spawn(process.execPath, [
        '-e', "process.on('SIGTERM', () => {}); setInterval(() => {}, 1000)",
      ], { stdio: ['ignore', 'ignore', 2] })
      writeFileSync(${JSON.stringify(helperPidFile)}, String(helper.pid))
      process.exit(0)
    }
  }
})
`, { mode: 0o700 })

      const driver = fileURLToPath(new URL('./a11y.chromium.mjs', import.meta.url))
      const run = await spawnAsync(process.execPath, ['--input-type=module', '-e', `
        import { readFileSync } from 'node:fs'
        import { runChromium } from ${JSON.stringify(driver)}
        const clock = (${patientClock})(${JSON.stringify(helperPidFile)}, readFileSync)
        console.log(JSON.stringify(await runChromium(${JSON.stringify(command)}, '<title>Fictional pgid</title>', 320, false, { clock })))
      `], {
        env: { PATH: process.env.PATH, TMPDIR: owned },
        timeout: HANG_MS,
      })
      const helperPid = readPid(helperPidFile)
      const helperAlive = helperPid !== null && !(await waitForExit(helperPid))
      killLeftover(helperPid)
      const profiles = (await fs.readdir(owned)).filter(entry => entry.startsWith('libration-wcag-'))
      assert.ifError(run.error)
      assert.equal(run.status, 0, run.stderr)
      assert.deepEqual(JSON.parse(run.stdout), { reaped: true })
      assert.ok(helperPid !== null, 'helper child should have started')
      assert.equal(helperAlive, false, 'closeChromium must reap stubborn process-group helpers')
      assert.deepEqual(profiles, [], 'driver must remove its temporary profile after reaping helper')
    })

    test('CLI main-module guard executes when invoked through a symlinked path', async t => {
      const owned = await fs.mkdtemp(join(tmpdir(), 'libration-driver-symlink-'))
      t.after(() => fs.rm(owned, { recursive: true, force: true }))
      const target = fileURLToPath(new URL('./a11y.chromium.mjs', import.meta.url))
      const link = join(owned, 'driver-link.mjs')
      await fs.symlink(target, link)

      const [usage, member] = await Promise.all([
        spawnAsync(process.execPath, [link], {
          env: { PATH: process.env.PATH, TMPDIR: owned },
          timeout: HANG_MS,
        }),
        spawnAsync(process.execPath, [link, '--server', '--member-report'], {
          env: { PATH: owned, TMPDIR: owned, LIBRATION_REQUIRE_BROWSER: '1' },
          input: JSON.stringify({ fixture: '<title>Fictional symlink</title>' }),
          timeout: HANG_MS,
        }),
      ])
      assert.ifError(usage.error)
      assert.equal(usage.status, 2)
      assert.equal(usage.stdout, '')
      assert.equal(usage.stderr, 'Usage: a11y.chromium.mjs --server [--member-report]\n')

      assert.ifError(member.error)
      assert.equal(member.status, 1)
      assert.equal(member.stderr, '')
      assert.deepEqual(JSON.parse(member.stdout), {
        browserErrors: ['Chromium unavailable in required mode.'],
        failures: [],
      })
    })

    test('pollPage crash on width 320 exits 1 with preserved width-1280 findings and zero leaked profiles', async t => {
      const owned = await fs.mkdtemp(join(tmpdir(), 'libration-poll-crash-'))
      t.after(() => fs.rm(owned, { recursive: true, force: true }))
      const command = join(owned, 'crash-on-poll-320')
      await fs.writeFile(command, `#!/usr/bin/env node
const { writeSync } = require('node:fs')
const { Socket } = require('node:net')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
let width = 1280
let input = ''
const commands = new Socket({ fd: 3, readable: true, writable: false })
commands.setEncoding('utf8')
commands.on('data', chunk => {
  input += chunk
  let end
  while ((end = input.indexOf('\\0')) !== -1) {
    const { id, method, params } = JSON.parse(input.slice(0, end))
    input = input.slice(end + 1)
    let result = {}
    if (method === 'Target.getTargets') result = { targetInfos: [{ targetId: 'fictional-target', type: 'page' }] }
    if (method === 'Target.attachToTarget') result = { sessionId: 'fictional-session' }
    if (method === 'Emulation.setDeviceMetricsOverride') width = params.width
    if (method === 'Page.navigate') result = { frameId: 'fictional-frame', loaderId: 'fictional-loader-' + width }
    if (method === 'Page.getResourceContent') result = { content: '<title>Fictional page</title>' }
    if (method === 'Page.createIsolatedWorld') result = { executionContextId: 1 }
    if (method === 'Runtime.evaluate') {
      if (params.expression.includes('document.readyState')) {
        if (width === 320) {
          writeSync(4, JSON.stringify({ id, result: { result: { value: false } } }) + '\\0')
          setTimeout(() => process.exit(139), 15)
          continue
        }
        result = { result: { value: true } }
      } else if (params.expression.startsWith('window.auditServerPage')) {
        result = {
          result: {
            value: {
              surface: 'fixture',
              width,
              violations: ['label: Form element has no label'],
              incomplete: [],
              focus: { targets: 1, failures: [] },
              targetSize: 1,
            },
          },
        }
      }
    }
    writeSync(4, JSON.stringify({ id, result }) + '\\0')
    if (method === 'Browser.close') process.exit(0)
  }
})
`, { mode: 0o700 })

      const driver = fileURLToPath(new URL('./a11y.chromium.mjs', import.meta.url))
      const run = await spawnAsync(process.execPath, [driver, '--server', '--member-report'], {
        env: {
          PATH: process.env.PATH,
          TMPDIR: owned,
          LIBRATION_BROWSER_SHELL: command,
          LIBRATION_REQUIRE_BROWSER: '1',
        },
        input: JSON.stringify({ fixture: '<!doctype html><title>Fictional page</title>' }),
        timeout: HANG_MS,
      })
      const profiles = (await fs.readdir(owned)).filter(entry => entry.startsWith('libration-wcag-'))
      assert.ifError(run.error)
      assert.equal(run.status, 1, `expected exit 1 (not 13), got ${run.status}; stderr=${run.stderr}`)
      assert.equal(run.stderr, '')
      const report = JSON.parse(run.stdout)
      assert.ok(Array.isArray(report.browserErrors) && report.browserErrors.length > 0, 'expected browserErrors')
      assert.deepEqual(report.failures, [
        { surface: 'fixture', width: 1280, kind: 'violation', detail: 'label' },
      ])
      assert.deepEqual(profiles, [], 'driver must not leak libration-wcag-* profiles on pollPage crash')
    })

    test('readDocumentBytes crash while awaiting Network.loadingFinished exits 1 fast with zero leaked profiles', async t => {
      const owned = await fs.mkdtemp(join(tmpdir(), 'libration-readbytes-crash-'))
      t.after(() => fs.rm(owned, { recursive: true, force: true }))
      const command = join(owned, 'crash-on-readbytes')
      const crashFile = command + '.crash'
      const profileFile = command + '.profile'
      await fs.writeFile(command, `#!/usr/bin/env node
const { existsSync, writeFileSync, writeSync } = require('node:fs')
const { Socket } = require('node:net')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
let input = ''
const commands = new Socket({ fd: 3, readable: true, writable: false })
commands.setEncoding('utf8')
commands.on('data', chunk => {
  input += chunk
  let end
  while ((end = input.indexOf('\\0')) !== -1) {
    const { id, method, params } = JSON.parse(input.slice(0, end))
    input = input.slice(end + 1)
    let result = {}
    if (method === 'Target.getTargets') result = { targetInfos: [{ targetId: 'fictional-target', type: 'page' }] }
    if (method === 'Target.attachToTarget') result = { sessionId: 'fictional-session' }
    if (method === 'Page.navigate') {
      writeSync(4, JSON.stringify({
        method: 'Network.requestWillBeSent',
        params: { requestId: 'fictional-req-1', loaderId: 'fictional-loader-1', request: { url: params.url } },
      }) + '\\0')
      result = { frameId: 'fictional-frame', loaderId: 'fictional-loader-1' }
    }
    if (method === 'Runtime.evaluate' && params.expression.includes('document.readyState')) {
      writeSync(4, JSON.stringify({ id, result: { result: { value: true } } }) + '\\0')
      writeFileSync(${JSON.stringify(profileFile)}, process.env.HOME)
      setInterval(() => { if (existsSync(${JSON.stringify(crashFile)})) process.exit(139) }, 5)
      continue
    }
    writeSync(4, JSON.stringify({ id, result }) + '\\0')
    if (method === 'Browser.close') process.exit(0)
  }
})
`, { mode: 0o700 })

      // The limit on the page's bytes is 2000 ms and this clock never moves: only the crash itself can end the wait.
      const pages = { fixture: '<!doctype html><title>Fictional page</title>' }
      const clock = steppedClock()
      const crash = watch(auditServer(pages, true, {
        PATH: process.env.PATH, LIBRATION_BROWSER_SHELL: command, LIBRATION_REQUIRE_BROWSER: '1',
      }, clock))
      await until(() => crash.settled || clock.running().includes(2000), 'the wait for the bytes')
      await fs.writeFile(crashFile, '')
      await until(() => crash.settled, 'the crash to end the audit')
      assert.match(crash.error.message, /Chromium audit failed at .* \(exit 139\): DevTools connection closed\./)
      await assert.rejects(fs.stat(await fs.readFile(profileFile, 'utf8')), { code: 'ENOENT' })

      // The command line, whose limits are on the real clock: any order of the crash and the wait must end the same way.
      await Promise.all([crashFile, profileFile].map(file => fs.rm(file)))
      const driver = fileURLToPath(new URL('./a11y.chromium.mjs', import.meta.url))
      const [run] = await Promise.all([spawnAsync(process.execPath, [driver, '--server', '--member-report'], {
        env: {
          PATH: process.env.PATH,
          TMPDIR: owned,
          LIBRATION_BROWSER_SHELL: command,
          LIBRATION_REQUIRE_BROWSER: '1',
        },
        input: JSON.stringify({ fixture: '<!doctype html><title>Fictional page</title>' }),
        timeout: HANG_MS,
      }), waitForFile(profileFile).then(() => fs.writeFile(crashFile, ''))])
      const profiles = (await fs.readdir(owned)).filter(entry => entry.startsWith('libration-wcag-'))
      assert.ifError(run.error)
      assert.equal(run.status, 1, `expected exit 1 (not 13), got ${run.status}; stderr=${run.stderr}`)
      assert.equal(run.stderr, '')
      const report = JSON.parse(run.stdout)
      assert.ok(Array.isArray(report.browserErrors) && report.browserErrors.length > 0, 'expected browserErrors')
      assert.deepEqual(profiles, [], 'driver must not leak libration-wcag-* profiles on readDocumentBytes crash')
    })

    test('SIGTERM during hanging findChromium candidate 1 reaps PGID, skips candidate 2, and exits with SIGTERM', async t => {
      const owned = await fs.mkdtemp(join(tmpdir(), 'libration-sigterm-find-'))
      const binDir = join(owned, 'bin')
      await fs.mkdir(binDir)
      t.after(() => fs.rm(owned, { recursive: true, force: true }))
      await fs.symlink(process.execPath, join(binDir, 'node'))

      const cand1 = join(binDir, 'google-chrome')
      const cand2 = join(binDir, 'chromium')
      const cand1PidFile = join(owned, 'cand1.pid')
      const cand1HelperPidFile = join(owned, 'cand1.helper.pid')
      const cand1ReadyFile = join(owned, 'cand1.ready')
      const cand2SpawnedFile = join(owned, 'cand2.spawned')

      await fs.writeFile(cand1, `#!/usr/bin/env node
const { spawn } = require('node:child_process')
const { writeFileSync } = require('node:fs')
const helper = spawn(process.execPath, [
  '-e', "process.on('SIGTERM', () => {}); setInterval(() => {}, 1000)",
], { stdio: 'ignore' })
writeFileSync(${JSON.stringify(cand1PidFile)}, String(process.pid))
writeFileSync(${JSON.stringify(cand1HelperPidFile)}, String(helper.pid))
writeFileSync(${JSON.stringify(cand1ReadyFile)}, 'ready')
setInterval(() => {}, 1000)
`, { mode: 0o700 })

      await fs.writeFile(cand2, `#!/usr/bin/env node
require('node:fs').writeFileSync(${JSON.stringify(cand2SpawnedFile)}, 'spawned')
console.log('Chromium 159.0.0.0')
`, { mode: 0o700 })

      const driver = fileURLToPath(new URL('./a11y.chromium.mjs', import.meta.url))
      const child = spawn(process.execPath, [driver, '--server'], {
        env: { PATH: binDir, TMPDIR: owned },
        stdio: ['pipe', 'pipe', 'pipe'],
      })
      let cand1Pid = null
      let cand1HelperPid = null
      try {
        child.stdin.end(JSON.stringify({ fixture: '<title>Fictional</title>' }))
        const closed = new Promise((resolve, reject) => {
          child.once('error', reject)
          child.once('close', (code, signal) => resolve({ code, signal }))
        })
        await waitForFile(cand1ReadyFile)
        cand1Pid = await waitForPid(cand1PidFile)
        cand1HelperPid = await waitForPid(cand1HelperPidFile)
        child.kill('SIGTERM')
        const result = await closed
        assert.equal(result.code, null)
        assert.equal(result.signal, 'SIGTERM')
        assert.equal(await waitForExit(cand1Pid), true, 'candidate 1 must be reaped on SIGTERM')
        assert.equal(await waitForExit(cand1HelperPid), true, 'candidate 1 PGID helper must be reaped on SIGTERM')
        await assert.rejects(fs.stat(cand2SpawnedFile), { code: 'ENOENT' }, 'candidate 2 must never be spawned')
      } finally {
        if (child.exitCode === null && child.signalCode === null) child.kill('SIGKILL')
        for (const pid of [cand1Pid, cand1HelperPid]) killLeftover(pid)
      }
    })

    test('SIGTERM during pollPage exits with SIGTERM and leaves zero leaked profiles', async t => {
      const owned = await fs.mkdtemp(join(tmpdir(), 'libration-sigterm-poll-'))
      t.after(() => fs.rm(owned, { recursive: true, force: true }))
      const command = join(owned, 'hang-on-poll')
      const browserPidFile = command + '.pid'
      const pollingReadyFile = command + '.polling'
      await fs.writeFile(command, `#!/usr/bin/env node
const { createReadStream, writeFileSync, writeSync } = require('node:fs')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
writeFileSync(${JSON.stringify(browserPidFile)}, String(process.pid))
let noted = false
let input = ''
createReadStream(null, { fd: 3, encoding: 'utf8' }).on('data', chunk => {
  input += chunk
  let end
  while ((end = input.indexOf('\\0')) !== -1) {
    const { id, method, params } = JSON.parse(input.slice(0, end))
    input = input.slice(end + 1)
    let result = {}
    if (method === 'Target.getTargets') result = { targetInfos: [{ targetId: 'fictional-target', type: 'page' }] }
    if (method === 'Target.attachToTarget') result = { sessionId: 'fictional-session' }
    if (method === 'Page.navigate') result = { frameId: 'fictional-frame', loaderId: 'fictional-loader' }
    if (method === 'Runtime.evaluate' && params.expression.includes('document.readyState')) {
      result = { result: { value: false } }
      writeSync(4, JSON.stringify({ id, result }) + '\\0')
      if (!noted) {
        noted = true
        writeFileSync(${JSON.stringify(pollingReadyFile)}, 'polling')
      }
      continue
    }
    writeSync(4, JSON.stringify({ id, result }) + '\\0')
    if (method === 'Browser.close') process.exit(0)
  }
})
`, { mode: 0o700 })

      const driver = fileURLToPath(new URL('./a11y.chromium.mjs', import.meta.url))
      const child = spawn(process.execPath, [driver, '--server', '--member-report'], {
        env: {
          PATH: process.env.PATH,
          TMPDIR: owned,
          LIBRATION_BROWSER_SHELL: command,
          LIBRATION_REQUIRE_BROWSER: '1',
        },
        stdio: ['pipe', 'pipe', 'pipe'],
      })
      let browserPid = null
      try {
        child.stdin.end(JSON.stringify({ fixture: '<!doctype html><title>Fictional poll</title>' }))
        const closed = new Promise((resolve, reject) => {
          child.once('error', reject)
          child.once('close', (code, signal) => resolve({ code, signal }))
        })
        await waitForFile(pollingReadyFile)
        browserPid = await waitForPid(browserPidFile)
        await new Promise(resolve => setTimeout(resolve, 15))
        child.kill('SIGTERM')
        const result = await closed
        assert.equal(result.code, null)
        assert.equal(result.signal, 'SIGTERM')
        assert.equal(await waitForExit(browserPid), true, 'browser process must be reaped on SIGTERM')
        const profiles = (await fs.readdir(owned)).filter(entry => entry.startsWith('libration-wcag-'))
        assert.deepEqual(profiles, [], 'driver must not leak libration-wcag-* profiles on SIGTERM during pollPage')
      } finally {
        if (child.exitCode === null && child.signalCode === null) child.kill('SIGKILL')
        killLeftover(browserPid)
      }
    })

    test('CLI --server preserves multi-byte UTF-8 codepoints straddling 64 KiB stdin boundaries', async t => {
      const owned = await fs.mkdtemp(join(tmpdir(), 'libration-stdin-utf8-'))
      t.after(() => fs.rm(owned, { recursive: true, force: true }))
      const command = join(owned, 'capture-utf8-browser')
      const capturedFile = join(owned, 'captured.html')
      await fs.writeFile(command, `#!/usr/bin/env node
const { createReadStream, readFileSync, writeFileSync, writeSync } = require('node:fs')
const { fileURLToPath } = require('node:url')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
let width = 1280
let input = ''
createReadStream(null, { fd: 3, encoding: 'utf8' }).on('data', chunk => {
  input += chunk
  let end
  while ((end = input.indexOf('\\0')) !== -1) {
    const { id, method, params } = JSON.parse(input.slice(0, end))
    input = input.slice(end + 1)
    let result = {}
    if (method === 'Target.getTargets') result = { targetInfos: [{ targetId: 'fictional-target', type: 'page' }] }
    if (method === 'Target.attachToTarget') result = { sessionId: 'fictional-session' }
    if (method === 'Emulation.setDeviceMetricsOverride') width = params.width
    if (method === 'Page.navigate') {
      if (width === 1280) writeFileSync(${JSON.stringify(capturedFile)}, readFileSync(fileURLToPath(params.url)))
      result = { frameId: 'fictional-frame', loaderId: 'fictional-loader-' + width }
    }
    if (method === 'Page.getResourceContent') result = { content: '<title>Fictional UTF-8</title>' }
    if (method === 'Page.createIsolatedWorld') result = { executionContextId: 1 }
    if (method === 'Runtime.evaluate') {
      if (params.expression.includes('document.readyState')) result = { result: { value: true } }
      else if (params.expression.startsWith('window.auditServerPage')) {
        result = {
          result: {
            value: {
              surface: 'fixture',
              width,
              violations: [],
              incomplete: [],
              focus: { targets: 1, failures: [] },
              targetSize: 1,
            },
          },
        }
      }
    }
    writeSync(4, JSON.stringify({ id, result }) + '\\0')
    if (method === 'Browser.close') process.exit(0)
  }
})
`, { mode: 0o700 })

      // Place 3-byte (em-dash) and 4-byte (compass emoji) codepoints right across 64 KiB offsets.
      const prefixLen = 65536 - '{"fixture":"<!doctype html><title>'.length - 1
      const html = `<!doctype html><title>${'a'.repeat(prefixLen)}—${'b'.repeat(65533)}🧭</title>`
      const payload = Buffer.from(JSON.stringify({ fixture: html }), 'utf8')
      const firstSplit = 65536
      const secondSplit = 131072
      assert.equal(payload[firstSplit - 1], 0xe2, 'em-dash lead byte must straddle 64 KiB boundary')
      assert.equal(payload[secondSplit - 1], 0xf0, '4-byte emoji lead byte must straddle 128 KiB boundary')

      const driver = fileURLToPath(new URL('./a11y.chromium.mjs', import.meta.url))
      const child = spawn(process.execPath, [driver, '--server'], {
        env: {
          PATH: process.env.PATH,
          TMPDIR: owned,
          LIBRATION_BROWSER_SHELL: command,
          LIBRATION_REQUIRE_BROWSER: '1',
        },
        stdio: ['pipe', 'pipe', 'pipe'],
      })
      let stdout = ''
      let stderr = ''
      child.stdout.setEncoding('utf8').on('data', chunk => { stdout += chunk })
      child.stderr.setEncoding('utf8').on('data', chunk => { stderr += chunk })
      const closed = new Promise((resolve, reject) => {
        child.once('error', reject)
        child.once('close', (code, signal) => resolve({ code, signal }))
      })
      // Write explicit slices splitting right across the 64 KiB and 128 KiB multi-byte codepoints.
      child.stdin.write(payload.subarray(0, firstSplit))
      await new Promise(resolve => setTimeout(resolve, 10))
      child.stdin.write(payload.subarray(firstSplit, secondSplit))
      await new Promise(resolve => setTimeout(resolve, 10))
      child.stdin.end(payload.subarray(secondSplit))

      const result = await closed
      assert.equal(result.code, 0, stderr)
      assert.equal(result.signal, null)
      const report = JSON.parse(stdout)
      assert.deepEqual(report.failures, [])
      const captured = await fs.readFile(capturedFile, 'utf8')
      assert.equal(captured.includes('\uFFFD'), false, 'stdin UTF-8 decoding must not produce U+FFFD')
      assert.equal(captured, html)
    })

    test('CLI --server refuses non-plain-object JSON inputs cleanly without probing any browser', async t => {
      const owned = await fs.mkdtemp(join(tmpdir(), 'libration-bad-json-root-'))
      t.after(() => fs.rm(owned, { recursive: true, force: true }))
      const command = join(owned, 'fictional-browser')
      await fs.writeFile(command, `#!/usr/bin/env node
require('node:fs').writeFileSync(__filename + '.asked', '')
console.log('Chromium 159.0.0.0')
`, { mode: 0o700 })
      const driver = fileURLToPath(new URL('./a11y.chromium.mjs', import.meta.url))
      const payloads = ['42', '[]', 'null', 'true', '"hello"']
      const runs = await Promise.all(payloads.map(async payload => ({
        payload,
        plain: await spawnAsync(process.execPath, [driver, '--server'], {
          env: { PATH: process.env.PATH, TMPDIR: owned, LIBRATION_BROWSER_SHELL: command },
          input: payload,
          timeout: HANG_MS,
        }),
        member: await spawnAsync(process.execPath, [driver, '--server', '--member-report'], {
          env: { PATH: process.env.PATH, TMPDIR: owned, LIBRATION_BROWSER_SHELL: command },
          input: payload,
          timeout: HANG_MS,
        }),
      })))
      for (const { payload, plain, member } of runs) {
        assert.ifError(plain.error)
        assert.equal(plain.status, 1, `expected non-zero exit for ${payload}`)
        assert.equal(plain.stdout, '')
        assert.match(plain.stderr, /JSON object/)

        assert.ifError(member.error)
        assert.equal(member.status, 1, `expected non-zero exit for --member-report ${payload}`)
        assert.equal(member.stderr, '')
        assert.deepEqual(JSON.parse(member.stdout), {
          browserErrors: ['Server page input must be a JSON object.'],
          failures: [],
        })
      }
      await assert.rejects(fs.stat(command + '.asked'), { code: 'ENOENT' })
    })

    test('readDocumentBytes rethrows timeout and terminal CDP errors on attempt 1 while retrying transient missing-resource errors', async t => {
      const owned = await fs.mkdtemp(join(tmpdir(), 'libration-readbytes-deadline-'))
      t.after(() => fs.rm(owned, { recursive: true, force: true }))
      const driver = fileURLToPath(new URL('./a11y.chromium.mjs', import.meta.url))
      const html = '<!doctype html><html lang="en"><title>Fictional page</title><main><h1>Fictional</h1></main></html>'

      const makeBrowser = async (name, bodyHandler) => {
        const command = join(owned, name)
        await fs.writeFile(command, `#!/usr/bin/env node
const { appendFileSync, createReadStream, readFileSync, writeFileSync, writeSync } = require('node:fs')
const { fileURLToPath } = require('node:url')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
writeFileSync(__filename + '.profile', process.env.HOME)
let width = 1280
let lastUrl = null
let bodyAttempts = 0
let input = ''
createReadStream(null, { fd: 3, encoding: 'utf8' }).on('data', chunk => {
  input += chunk
  let end
  while ((end = input.indexOf('\\0')) !== -1) {
    const { id, method, params } = JSON.parse(input.slice(0, end))
    input = input.slice(end + 1)
    appendFileSync(__filename + '.trace', method + ' ' + Date.now() + '\\n')
    let response = { id, result: {} }
    if (method === 'Target.getTargets') response.result = { targetInfos: [{ targetId: 'fictional-target', type: 'page' }] }
    if (method === 'Target.attachToTarget') response.result = { sessionId: 'fictional-session' }
    if (method === 'Emulation.setDeviceMetricsOverride') width = params.width
    if (method === 'Page.navigate') {
      lastUrl = params.url
      bodyAttempts = 0
      writeSync(4, JSON.stringify({
        method: 'Network.requestWillBeSent',
        params: { requestId: 'fictional-req-' + width, loaderId: 'fictional-loader-' + width, request: { url: params.url } },
      }) + '\\0')
      writeSync(4, JSON.stringify({
        method: 'Network.loadingFinished',
        params: { requestId: 'fictional-req-' + width },
      }) + '\\0')
      response.result = { frameId: 'fictional-frame', loaderId: 'fictional-loader-' + width }
    }
    if (method === 'Network.getResponseBody') {
      bodyAttempts += 1
      ${bodyHandler}
    }
    if (method === 'Page.getResourceContent') response.result = { content: readFileSync(fileURLToPath(lastUrl), 'utf8') }
    if (method === 'Page.createIsolatedWorld') response.result = { executionContextId: 1 }
    if (method === 'Runtime.evaluate') {
      if (params.expression.includes('document.readyState')) response.result = { result: { value: true } }
      else if (params.expression.startsWith('window.auditServerPage')) {
        response.result = {
          result: {
            value: {
              surface: 'fixture',
              width,
              violations: [],
              incomplete: [],
              focus: { targets: 1, failures: [] },
              targetSize: 'passes',
              horizontalOverflow: 0,
            },
          },
        }
      }
    }
    writeSync(4, JSON.stringify(response) + '\\0')
    if (method === 'Browser.close') process.exit(0)
  }
})
`, { mode: 0o700 })
        return command
      }

      const readTrace = async (command) => (await fs.readFile(command + '.trace', 'utf8'))
        .trim().split('\n').map(line => {
          const [method, ts] = line.split(' ')
          return { method, ts: Number(ts) }
        })

      await t.test('timeout on Network.getResponseBody rethrows on attempt 1 without 5x amplification', async () => {
        const command = await makeBrowser('hang-response-body', 'continue')
        const clock = steppedClock()
        const run = watch(auditServer({ fixture: html }, true, {
          PATH: process.env.PATH,
          LIBRATION_BROWSER_SHELL: command,
          LIBRATION_REQUIRE_BROWSER: '1',
          [commandDeadlineVariable]: '1000',
        }, clock))
        await until(() => run.settled || asked(command, 'Network.getResponseBody'), 'the question for the bytes')
        await clock.advance(999)
        assert.equal(run.settled, false, 'the question must have all of its 1000 ms')
        await clock.advance(1)
        await run.ended()
        assert.equal(run.error.pageIndex, 0)
        assert.equal(run.error.message, 'fixture at 1280: Chromium did not answer Network.getResponseBody within 1000 ms.')
        assert.equal(await asked(command, 'Network.getResponseBody'), 1, 'must not retry timed-out getResponseBody')
        assert.equal(await asked(command, 'Page.getResourceContent'), 0, 'must not fall through to Page.getResourceContent on timeout')
        assert.equal(await asked(command, 'Browser.close'), 1, 'expected Browser.close after getResponseBody timeout')
        await assert.rejects(fs.stat(await fs.readFile(command + '.profile', 'utf8')), { code: 'ENOENT' })
      })

      await t.test('terminal non-missing-resource CDP error on Network.getResponseBody rethrows on attempt 1', async () => {
        const command = await makeBrowser(
          'terminal-response-body',
          `response = { id, error: { message: 'Target closed.' } }`,
        )
        const runTmp = await fs.mkdtemp(join(owned, 'tmp-term-'))
        const run = await spawnAsync(process.execPath, [driver, '--server', '--member-report'], {
          env: {
            PATH: process.env.PATH,
            TMPDIR: runTmp,
            LIBRATION_BROWSER_SHELL: command,
            LIBRATION_REQUIRE_BROWSER: '1',
          },
          input: JSON.stringify({ fixture: html }),
          timeout: HANG_MS,
        })
        const trace = await readTrace(command)
        assert.ifError(run.error)
        assert.equal(run.status, 1)
        assert.equal(trace.filter(entry => entry.method === 'Network.getResponseBody').length, 1, 'must not retry terminal CDP error')
        assert.equal(trace.filter(entry => entry.method === 'Page.getResourceContent').length, 0, 'must not fall through on terminal CDP error')
        const profiles = (await fs.readdir(runTmp)).filter(entry => entry.startsWith('libration-wcag-'))
        assert.deepEqual(profiles, [])
      })

      await t.test('transient missing-resource error retries and succeeds on later attempt', async () => {
        const command = await makeBrowser(
          'transient-response-body',
          `if (bodyAttempts === 1) {
            response = { id, error: { message: 'No resource with given identifier found' } }
          } else {
            response.result = { body: readFileSync(fileURLToPath(lastUrl), 'utf8'), base64Encoded: false }
          }`,
        )
        const runTmp = await fs.mkdtemp(join(owned, 'tmp-transient-'))
        const run = await spawnAsync(process.execPath, [driver, '--server', '--member-report'], {
          env: {
            PATH: process.env.PATH,
            TMPDIR: runTmp,
            LIBRATION_BROWSER_SHELL: command,
            LIBRATION_REQUIRE_BROWSER: '1',
          },
          input: JSON.stringify({ fixture: html }),
          timeout: HANG_MS,
        })
        const trace = await readTrace(command)
        assert.ifError(run.error)
        assert.equal(run.status, 0, run.stderr || run.stdout)
        const report = JSON.parse(run.stdout)
        assert.deepEqual(report.failures, [])
        assert.equal(trace.filter(entry => entry.method === 'Network.getResponseBody').length, 4)
        assert.equal(trace.filter(entry => entry.method === 'Page.getResourceContent').length, 0)
      })
    })
  })
})
