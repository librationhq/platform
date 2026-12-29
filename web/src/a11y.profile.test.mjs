import assert from 'node:assert/strict'
import { spawn } from 'node:child_process'
import fs from 'node:fs/promises'
import { syncBuiltinESMExports } from 'node:module'
import { tmpdir } from 'node:os'
import { basename, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { describe, test } from 'node:test'
import axe from 'axe-core'
import { JSDOM } from 'jsdom'
import ts from 'typescript'
import { BrowserDiagnostic, commandDeadlineVariable, findChromium, runChromium, versionDeadlineVariable } from './a11y.chromium.mjs'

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

async function profileCase(t, { auditFails = false, busy = 'once', shell = 'passed' } = {}) {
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
    result = await runChromium(command, '<title>Fictional page</title>', 320)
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

async function runProtocolFault(t, name, handlerBody) {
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
setTimeout(() => process.exit(97), 20000)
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
  const started = performance.now()
  const run = await spawnAsync(process.execPath, [driver, '--server', '--member-report'], {
    env: {
      PATH: process.env.PATH,
      TMPDIR: owned,
      LIBRATION_BROWSER_SHELL: command,
      LIBRATION_REQUIRE_BROWSER: '1',
    },
    input: JSON.stringify({ fixture: '<!doctype html><title>Fictional page</title>' }),
    timeout: 8000,
  })
  const elapsedMs = performance.now() - started
  const pidText = await fs.readFile(command + '.pid', 'utf8').catch(() => '')
  const pid = pidText ? Number(pidText) : null
  const alive = pid !== null && processAlive(pid)
  if (alive) process.kill(pid, 'SIGKILL')
  const entries = await fs.readdir(owned)
  const profiles = entries.filter(entry => entry.startsWith('libration-wcag-'))
  assert.ifError(run.error)
  assert.ok(pid !== null, 'fictional browser should have started')
  assert.equal(run.stderr, '', 'driver must not crash with an uncaught exception')
  assert.equal(run.status, 1)
  const report = JSON.parse(run.stdout)
  assert.ok(Array.isArray(report.browserErrors) && report.browserErrors.length > 0, 'expected browserErrors')
  assert.equal(alive, false, 'driver must terminate the browser process')
  assert.deepEqual(profiles, [], 'driver must remove its temporary profile')
  assert.ok(elapsedMs < 5000, `expected fast fail without 20s timeout, took ${Math.round(elapsedMs)}ms`)
  return report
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

async function waitForFile(path, timeoutMs = 10000) {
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

async function waitForExit(pid, timeoutMs = 2000) {
  const deadline = performance.now() + timeoutMs
  while (processAlive(pid) && performance.now() < deadline) {
    await new Promise(resolve => setTimeout(resolve, 15))
  }
  return !processAlive(pid)
}

describe('a11y profile and driver suite', { concurrency: 2 }, () => {
  describe('in-process driver checks', { concurrency: 1 }, () => {
    describe('profile cleanup with mocked fs.rm', { concurrency: 1 }, () => {
      test('transient ENOTEMPTY permits success only after the profile is gone', async t => {
        const { result, error, profile, calls, codes, trace } = await profileCase(t)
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
        const { error, calls, profile } = await profileCase(t, { busy: 'never', shell: 'drain' })
        assert.ifError(error)
        assert.equal(calls, 1)
        await assert.rejects(fs.stat(profile), { code: 'ENOENT' })
      })

      test('a browser that ignores graceful close and TERM is reaped before success', async t => {
        const { error, calls, trace, profile } = await profileCase(t, { busy: 'never', shell: 'stubborn' })
        assert.ifError(error)
        assert.deepEqual(trace.slice(-2), ['Browser.close', 'SIGTERM'])
        assert.equal(calls, 1)
        await assert.rejects(fs.stat(profile), { code: 'ENOENT' })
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
const { createReadStream, writeSync } = require('node:fs')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
let input = ''
createReadStream(null, { fd: 3, encoding: 'utf8' }).on('data', chunk => {
  input += chunk
  let end
  while ((end = input.indexOf('\\0')) !== -1) {
    const { id, method, params } = JSON.parse(input.slice(0, end))
    input = input.slice(end + 1)
    const reply = (result) => {
      try { writeSync(4, JSON.stringify({ id, result }) + '\\0') } catch {}
    }
    if (method === 'Target.getTargets') {
      reply({ targetInfos: [{ targetId: 'fictional-target', type: 'page' }] })
    } else if (method === 'Target.attachToTarget') {
      setTimeout(() => reply({ sessionId: 'fictional-session' }), 900)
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

        const started = performance.now()
        const [ok] = await Promise.all([
          runChromium(command, '<title>Fictional slow</title>', 320, false, { commandTimeoutMs: 2500 }),
          assert.rejects(
            runChromium(command, '<title>Fictional slow</title>', 320, false, { commandTimeoutMs: 600 }),
            error => error instanceof BrowserDiagnostic
              && error.message === 'Chromium did not answer Target.attachToTarget within 600 ms.',
          ),
        ])
        assert.deepEqual(ok, { slowOk: true })
        assert.ok(performance.now() - started < 5000, 'expected fast fail under 600 ms command deadline')
      })

      test('pollPage fails fast on renderer exceptionDetails and honors commandTimeoutMs when load stalls', async t => {
        const owned = await fs.mkdtemp(join(tmpdir(), 'libration-poll-test-'))
        t.after(() => fs.rm(owned, { recursive: true, force: true }))
        const makeShell = async (name, evalResult) => {
          const command = join(owned, name)
          await fs.writeFile(command, `#!/usr/bin/env node
const { createReadStream, writeSync } = require('node:fs')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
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
        const startedThrow = performance.now()
        const startedStall = performance.now()
        await Promise.all([
          assert.rejects(
            runChromium(throwsShell, '<title>Fictional throw</title>', 320, false, { commandTimeoutMs: 5000 }),
            error => error instanceof BrowserDiagnostic
              && error.message === 'Chromium renderer threw while waiting for the audit page.',
          ).then(() => {
            assert.ok(performance.now() - startedThrow < 2000, 'renderer exception during poll must fail immediately')
          }),
          assert.rejects(
            runChromium(stallsShell, '<title>Fictional stall</title>', 320, false, { commandTimeoutMs: 800 }),
            error => error instanceof BrowserDiagnostic
              && error.message === 'Chromium did not finish loading the audit page.',
          ).then(() => {
            assert.ok(performance.now() - startedStall < 5000, 'stalled load must respect commandTimeoutMs')
          }),
        ])
      })

      test('pollPage translates a final-sliver Runtime.evaluate timeout into timeoutMessage and preserves pipe-close diagnostics', async t => {
        const owned = await fs.mkdtemp(join(tmpdir(), 'libration-poll-sliver-'))
        t.after(() => fs.rm(owned, { recursive: true, force: true }))
        const slowStall = join(owned, 'slow-stall-on-poll')
        const pipeCloseOnPoll = join(owned, 'pipe-close-on-poll')
        await Promise.all([
          fs.writeFile(slowStall, `#!/usr/bin/env node
const { createReadStream, writeSync } = require('node:fs')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
let firstEvalAt = null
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
      const now = performance.now()
      firstEvalAt ??= now
      const elapsed = now - firstEvalAt
      // Land the penultimate reply ~56 ms before the 600 ms deadline so pollPage's
      // 50 ms wait leaves a ~6 ms sliver shorter than the ~12 ms reply delay.
      const gap = 544 - elapsed
      const replyDelayMs = gap >= 12 && gap <= 74 ? Math.ceil(gap) : 12
      setTimeout(() => {
        try { writeSync(4, JSON.stringify({ id, result: { result: { value: false } } }) + '\\0') } catch {}
      }, replyDelayMs)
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
setTimeout(() => process.exit(97), 20000)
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

        await Promise.all([
          assert.rejects(
            runChromium(slowStall, '<title>Fictional slow stall</title>', 320, false, { commandTimeoutMs: 600 }),
            error => error instanceof BrowserDiagnostic
              && error.message === 'Chromium did not finish loading the audit page.',
          ),
          assert.rejects(
            runChromium(pipeCloseOnPoll, '<title>Fictional pipe close</title>', 320, false, { commandTimeoutMs: 2000 }),
            error => error instanceof BrowserDiagnostic
              && error.message === 'Chromium did not answer Runtime.evaluate (DevTools pipe closed before the process exited).',
          ),
        ])
      })

      test('child exit cancels pipeCloseTimer so delayed stderr drain preserves startup classification', async t => {
        const owned = await fs.mkdtemp(join(tmpdir(), 'libration-exit-race-'))
        t.after(() => fs.rm(owned, { recursive: true, force: true }))
        const command = join(owned, 'delayed-stderr-exit')
        await fs.writeFile(command, `#!/usr/bin/env node
const { spawn } = require('node:child_process')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
// Hold fd 2 open for 300 ms in a child while the browser leader writes its startup error and exits 23 immediately.
spawn(process.execPath, ['-e', 'setTimeout(() => {}, 300)'], { stdio: ['ignore', 'ignore', 2] })
process.stderr.write('No usable sandbox!\\n', () => process.exit(23))
`, { mode: 0o700 })
        await assert.rejects(
          runChromium(command, '<title>Fictional exit race</title>', 320, false, { commandTimeoutMs: 5000 }),
          error => error instanceof BrowserDiagnostic
            && error.message === 'Chromium startup failed at Target.getTargets (exit 23): sandbox unavailable.',
        )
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
              [versionDeadlineVariable]: '5000',
            })
            if (exitCode === 0) {
              assert.equal(result.command, command)
              assert.equal(result.version, 'Chromium 159.0.0.0')
            } else {
              assert.match(result.error, /exited with status 3/)
            }
            const pidText = await fs.readFile(helperPidFile, 'utf8')
            helperPid = Number(pidText)
            assert.ok(Number.isInteger(helperPid) && helperPid > 0, 'helper child should have started')
            // Allow the OS briefly to finish reaping the SIGKILLed non-detached child.
            const deadline = performance.now() + 1000
            while (processAlive(helperPid) && performance.now() < deadline) {
              await new Promise(resolve => setTimeout(resolve, 15))
            }
            assert.equal(processAlive(helperPid), false, `probeVersion drainTimer must reap non-detached helper on ${label}`)
          } finally {
            if (helperPid !== null && processAlive(helperPid)) {
              process.kill(helperPid, 'SIGKILL')
            }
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
                [versionDeadlineVariable]: '5000',
              })
              assert.equal(result.command, command)
              assert.equal(result.version, 'Chromium 159.0.0.0')
              helperPid = Number(await fs.readFile(helperPidFile, 'utf8'))
              assert.ok(Number.isInteger(helperPid) && helperPid > 0)
              assert.equal(await waitForExit(helperPid), true, 'probeVersion close must reap non-detached stdio:ignore helper')
            } finally {
              if (helperPid !== null && processAlive(helperPid)) process.kill(helperPid, 'SIGKILL')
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
                [versionDeadlineVariable]: '5000',
              })
              assert.equal(result.command, command)
              assert.equal(result.version, 'Chromium 159.0.0.0')
              helperPid = Number(await fs.readFile(helperPidFile, 'utf8'))
              assert.ok(Number.isInteger(helperPid) && helperPid > 0)
              await new Promise(resolve => setTimeout(resolve, 60))
              assert.equal(processAlive(helperPid), true, 'detached descendant must survive probeVersion close')
            } finally {
              if (helperPid !== null && processAlive(helperPid)) process.kill(helperPid, 'SIGKILL')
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
              await assert.rejects(
                runChromium(command, '<title>Fictional crash stderr</title>', 320, false, { commandTimeoutMs: 5000 }),
                error => error instanceof BrowserDiagnostic
                  && error.message === 'Chromium startup failed at Target.getTargets (exit 23): sandbox unavailable.',
              )
              helperPid = Number(await fs.readFile(helperPidFile, 'utf8'))
              assert.ok(Number.isInteger(helperPid) && helperPid > 0)
              assert.equal(await waitForExit(helperPid), true, 'exitDrainTimer/closeChromium must reap stderr-holding helper')
            } finally {
              if (helperPid !== null && processAlive(helperPid)) process.kill(helperPid, 'SIGKILL')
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
              const result = await runChromium(command, '<title>Fictional rc0</title>', 320)
              assert.deepEqual(result, { ok: true })
              helperPid = Number(await fs.readFile(helperPidFile, 'utf8'))
              assert.ok(Number.isInteger(helperPid) && helperPid > 0)
              assert.equal(await waitForExit(helperPid), true, 'closeChromium must reap non-detached stdio:ignore helper on rc=0')
            } finally {
              if (helperPid !== null && processAlive(helperPid)) process.kill(helperPid, 'SIGKILL')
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
              await assert.rejects(
                runChromium(command, '<title>Fictional crash ignore</title>', 320, false, { commandTimeoutMs: 5000 }),
                error => error instanceof BrowserDiagnostic,
              )
              helperPid = Number(await fs.readFile(helperPidFile, 'utf8'))
              assert.ok(Number.isInteger(helperPid) && helperPid > 0)
              assert.equal(await waitForExit(helperPid), true, 'closeChromium must reap non-detached stdio:ignore helper on crash')
            } finally {
              if (helperPid !== null && processAlive(helperPid)) process.kill(helperPid, 'SIGKILL')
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
              const result = await runChromium(command, '<title>Fictional detached</title>', 320)
              assert.deepEqual(result, { detachedOk: true })
              helperPid = Number(await fs.readFile(helperPidFile, 'utf8'))
              assert.ok(Number.isInteger(helperPid) && helperPid > 0)
              await new Promise(resolve => setTimeout(resolve, 60))
              assert.equal(processAlive(helperPid), true, 'detached descendant must survive closeChromium')
            } finally {
              if (helperPid !== null && processAlive(helperPid)) process.kill(helperPid, 'SIGKILL')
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
        input: JSON.stringify({ fixture: '<title>Fictional page</title>' }), timeout: 15000,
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
      const report = await runProtocolFault(
        t,
        'bad-error-message',
        `if (message.method === 'Target.getTargets') {
          fs.writeSync(4, JSON.stringify({ id: message.id, error: { message: { toString: null, valueOf: null } } }) + '\\0')
        }`,
      )
      assert.deepEqual(report.browserErrors, ['DevTools command failed.'])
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
      await Promise.all(cases.map(([name, body]) => t.test(name, async sub => {
        await runProtocolFault(sub, name, body)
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
          timeout: 15000,
        }))),
        Promise.all(memberBad.map(bad => spawnAsync(process.execPath, [driver, '--server', '--member-report'], {
          env: {
            PATH: process.env.PATH,
            TMPDIR: owned,
            LIBRATION_BROWSER_SHELL: command,
            [commandDeadlineVariable]: bad,
          },
          input: JSON.stringify({ fixture: '<title>Fictional page</title>' }),
          timeout: 15000,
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
        timeout: 15000,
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
        import { runChromium } from ${JSON.stringify(driver)}
        console.log(JSON.stringify(await runChromium(${JSON.stringify(command)}, '<title>Fictional pgid</title>', 320)))
      `], {
        env: { PATH: process.env.PATH, TMPDIR: owned },
        timeout: 15000,
      })
      const helperPidText = await fs.readFile(helperPidFile, 'utf8').catch(() => '')
      const helperPid = helperPidText ? Number(helperPidText) : null
      const helperAlive = helperPid !== null && processAlive(helperPid)
      if (helperAlive) process.kill(helperPid, 'SIGKILL')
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
          timeout: 15000,
        }),
        spawnAsync(process.execPath, [link, '--server', '--member-report'], {
          env: { PATH: owned, TMPDIR: owned, LIBRATION_REQUIRE_BROWSER: '1' },
          input: JSON.stringify({ fixture: '<title>Fictional symlink</title>' }),
          timeout: 15000,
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
        timeout: 15000,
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
      const crashTimeFile = command + '.crashed'
      await fs.writeFile(command, `#!/usr/bin/env node
const { writeFileSync, writeSync } = require('node:fs')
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
      setTimeout(() => {
        writeFileSync(${JSON.stringify(crashTimeFile)}, String(Date.now()))
        process.exit(139)
      }, 20)
      continue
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
        timeout: 15000,
      })
      const finishedAt = Date.now()
      const crashedAt = Number(await fs.readFile(crashTimeFile, 'utf8'))
      const profiles = (await fs.readdir(owned)).filter(entry => entry.startsWith('libration-wcag-'))
      assert.ifError(run.error)
      assert.equal(run.status, 1, `expected exit 1 (not 13), got ${run.status}; stderr=${run.stderr}`)
      assert.equal(run.stderr, '')
      const report = JSON.parse(run.stdout)
      assert.ok(Array.isArray(report.browserErrors) && report.browserErrors.length > 0, 'expected browserErrors')
      assert.deepEqual(profiles, [], 'driver must not leak libration-wcag-* profiles on readDocumentBytes crash')
      assert.ok(
        finishedAt - crashedAt < 1800,
        `expected fast wake after crash without 2s timeout, took ${finishedAt - crashedAt}ms`,
      )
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
        cand1Pid = Number(await fs.readFile(cand1PidFile, 'utf8'))
        cand1HelperPid = Number(await fs.readFile(cand1HelperPidFile, 'utf8'))
        child.kill('SIGTERM')
        const result = await closed
        assert.equal(result.code, null)
        assert.equal(result.signal, 'SIGTERM')
        assert.equal(await waitForExit(cand1Pid), true, 'candidate 1 must be reaped on SIGTERM')
        assert.equal(await waitForExit(cand1HelperPid), true, 'candidate 1 PGID helper must be reaped on SIGTERM')
        await assert.rejects(fs.stat(cand2SpawnedFile), { code: 'ENOENT' }, 'candidate 2 must never be spawned')
      } finally {
        if (child.exitCode === null && child.signalCode === null) child.kill('SIGKILL')
        for (const pid of [cand1Pid, cand1HelperPid]) {
          if (pid !== null && processAlive(pid)) process.kill(pid, 'SIGKILL')
        }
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
        browserPid = Number(await fs.readFile(browserPidFile, 'utf8'))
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
        if (browserPid !== null && processAlive(browserPid)) process.kill(browserPid, 'SIGKILL')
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
          timeout: 15000,
        }),
        member: await spawnAsync(process.execPath, [driver, '--server', '--member-report'], {
          env: { PATH: process.env.PATH, TMPDIR: owned, LIBRATION_BROWSER_SHELL: command },
          input: payload,
          timeout: 15000,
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
const { appendFileSync, createReadStream, readFileSync, writeSync } = require('node:fs')
const { fileURLToPath } = require('node:url')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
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
        const runTmp = await fs.mkdtemp(join(owned, 'tmp-hang-'))
        const run = await spawnAsync(process.execPath, [driver, '--server', '--member-report'], {
          env: {
            PATH: process.env.PATH,
            TMPDIR: runTmp,
            LIBRATION_BROWSER_SHELL: command,
            LIBRATION_REQUIRE_BROWSER: '1',
            [commandDeadlineVariable]: '1000',
          },
          input: JSON.stringify({ fixture: html }),
          timeout: 15000,
        })
        const trace = await readTrace(command)
        assert.ifError(run.error)
        assert.equal(run.status, 1)
        assert.equal(run.stderr, '')
        const report = JSON.parse(run.stdout)
        assert.equal(report.browserErrors.length, 1)
        assert.match(report.browserErrors[0].message, /Chromium did not answer Network\.getResponseBody within/)
        const bodyCalls = trace.filter(entry => entry.method === 'Network.getResponseBody')
        const closeCall = trace.find(entry => entry.method === 'Browser.close')
        assert.equal(bodyCalls.length, 1, 'must not retry timed-out getResponseBody')
        assert.equal(trace.filter(entry => entry.method === 'Page.getResourceContent').length, 0, 'must not fall through to Page.getResourceContent on timeout')
        assert.ok(closeCall, 'expected Browser.close after getResponseBody timeout')
        const waitMs = closeCall.ts - bodyCalls[0].ts
        assert.ok(waitMs < 2500, `must fail in ~1x 1000ms deadline without 5x amplification, waited ${waitMs}ms`)
        const profiles = (await fs.readdir(runTmp)).filter(entry => entry.startsWith('libration-wcag-'))
        assert.deepEqual(profiles, [])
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
            [commandDeadlineVariable]: '5000',
          },
          input: JSON.stringify({ fixture: html }),
          timeout: 15000,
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
            [commandDeadlineVariable]: '5000',
          },
          input: JSON.stringify({ fixture: html }),
          timeout: 15000,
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

// A killed browser whose pipe outlasts it. The holder of the pipe is there before the browser answers anything, outside its
// process group, so that the driver cannot kill it, and counts from the browser's end: no slow start and no slow end of
// either decides. The driver's short waits are over three seconds after its Browser.close.
async function latePipeCase(t, holdMs) {
  const owned = await fs.mkdtemp(join(tmpdir(), 'libration-late-pipe-test-'))
  const command = join(owned, 'late')
  await fs.writeFile(command, fixture.replace('let width\n', `let width
appendFileSync(__filename + '.profile', require('node:path').dirname(
  process.argv.find(arg => arg.startsWith('--user-data-dir=')).slice(16)))
const held = 'const look = setInterval(() => { if (process.ppid === ' + process.pid +
  ') return; clearInterval(look); setTimeout(() => {}, ${holdMs}) }, 20)'
const holder = require('node:child_process').spawn(process.execPath, ['-e', held], { detached: true, stdio: ['ignore', 'ignore', 2] })
appendFileSync(__filename + '.holder', String(holder.pid))
holder.unref()
`), { mode: 0o700 })
  const error = await runChromium(command, '<title>Fictional page</title>', 320).then(() => undefined, caught => caught)
  const profile = await fs.readFile(command + '.profile', 'utf8')
  const holder = Number(await fs.readFile(command + '.holder', 'utf8'))
  t.after(() => {
    try { process.kill(holder, 'SIGKILL') } catch (caught) { if (caught.code !== 'ESRCH') throw caught }
    return Promise.all([profile, owned].map(path => fs.rm(path, { force: true, recursive: true })))
  })
  return { error, profile }
}

test('a killed browser whose pipe closes two seconds late has closed', async t => {
  const { error, profile } = await latePipeCase(t, 4000)
  assert.ifError(error)
  await assert.rejects(fs.stat(profile), { code: 'ENOENT' })
})

test('a killed browser whose pipe does not close is an error, keeps its profile and ends the long wait for later ones', async t => {
  const timers = (await import('node:timers/promises')).default
  const delay = timers.setTimeout
  let long = 0
  t.mock.method(timers, 'setTimeout', (ms, ...rest) => delay(ms === 25000 ? ++long : ms, ...rest))
  syncBuiltinESMExports()
  t.after(() => { t.mock.restoreAll(); syncBuiltinESMExports() })
  const { error, profile } = await latePipeCase(t, 30000) // far longer than this process may be held up before it looks
  assert.equal(error?.message, 'Chromium did not close before the shutdown deadline. Its profile was retained.')
  await fs.stat(profile)
  await latePipeCase(t, 30000)
  assert.equal(long, 1)
})
