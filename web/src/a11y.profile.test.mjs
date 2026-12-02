import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import fs from 'node:fs/promises'
import { syncBuiltinESMExports } from 'node:module'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'
import test from 'node:test'
import axe from 'axe-core'
import { JSDOM } from 'jsdom'
import ts from 'typescript'
import { BrowserDiagnostic, runChromium } from './a11y.chromium.mjs'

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
    if (method === 'Target.createTarget') response.result = { targetId: 'fictional-target' }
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
  assert.equal(trace.filter(method => method === 'Page.navigate').length, 1)
  assert.equal(trace.filter(method => method === 'Runtime.evaluate').length, 2)
  assert.deepEqual(codes, Array(codes.length).fill('ENOTEMPTY'))
  return { result, error, profile, calls, codes, trace }
}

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
  const run = spawnSync(process.execPath, ['--import', preload, driver, '--server'], {
    env: { PATH: process.env.PATH, TMPDIR: owned, LIBRATION_BROWSER_SHELL: command },
    input: JSON.stringify({ fixture: '<title>Fictional page</title>' }), encoding: 'utf8', timeout: 15000,
  })
  assert.ifError(run.error)
  assert.equal(run.status, 1)
  assert.match(run.stderr, /ENOTEMPTY/)
  assert.match(run.stderr, /fixture at 1280 violation: fictional WCAG finding/)
  assert.match(run.stderr, /fixture at 320 violation: fictional WCAG finding/)
  const trace = (await fs.readFile(command + '.trace', 'utf8')).trim().split('\n')
  assert.equal(trace.filter(method => method === 'Page.navigate').length, 2)
})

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
  const run = spawnSync(process.execPath, [driver, '--server', '--member-report'], {
    env: {
      PATH: process.env.PATH,
      TMPDIR: owned,
      LIBRATION_BROWSER_SHELL: command,
      LIBRATION_REQUIRE_BROWSER: '1',
    },
    input: JSON.stringify({ fixture: '<!doctype html><title>Fictional page</title>' }),
    encoding: 'utf8',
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

test('unstringifiable DevTools error.message fails with BrowserDiagnostic and cleans up', async t => {
  const report = await runProtocolFault(
    t,
    'bad-error-message',
    `if (message.method === 'Target.createTarget') {
      fs.writeSync(4, JSON.stringify({ id: message.id, error: { message: { toString: null, valueOf: null } } }) + '\\0')
    }`,
  )
  assert.deepEqual(report.browserErrors, ['DevTools command failed.'])
})

test('malformed DevTools frames, missing ids, and truncated pipe close fail fast without 20s hang', async t => {
  const cases = [
    ['empty-object', `if (message.method === 'Target.createTarget') fs.writeSync(4, '{}\\0')`],
    ['non-integer-id', `if (message.method === 'Target.createTarget') fs.writeSync(4, '{"id":1.5,"result":{}}\\0')`],
    ['null-result', `if (message.method === 'Target.createTarget') fs.writeSync(4, JSON.stringify({ id: message.id, result: null }) + '\\0')`],
    ['array-result', `if (message.method === 'Target.createTarget') fs.writeSync(4, JSON.stringify({ id: message.id, result: [] }) + '\\0')`],
    ['missing-result', `if (message.method === 'Target.createTarget') fs.writeSync(4, JSON.stringify({ id: message.id }) + '\\0')`],
    ['missing-target-id', `if (message.method === 'Target.createTarget') fs.writeSync(4, JSON.stringify({ id: message.id, result: { targetId: '' } }) + '\\0')`],
    ['non-string-session-id', `if (message.method === 'Target.createTarget') {
      fs.writeSync(4, JSON.stringify({ id: message.id, result: { targetId: 'fictional-target' } }) + '\\0')
    } else if (message.method === 'Target.attachToTarget') {
      fs.writeSync(4, JSON.stringify({ id: message.id, result: { sessionId: 42 } }) + '\\0')
    }`],
    ['truncated-pipe-close', `if (message.method === 'Target.createTarget') {
      fs.writeSync(4, '{"id":1,"result":{"targetId":"fictional')
      fs.closeSync(4)
    }`],
  ]
  for (const [name, body] of cases) {
    await t.test(name, async sub => {
      await runProtocolFault(sub, name, body)
    })
  }
})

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
    if (method === 'Target.createTarget') {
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
    if (method === 'Target.createTarget') result = { targetId: 'fictional-target' }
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

async function loadBrowserScan() {
  const sourcePath = fileURLToPath(new URL('./a11y.browser.scan.ts', import.meta.url))
  const source = await fs.readFile(sourcePath, 'utf8')
  const { outputText } = ts.transpileModule(source, {
    compilerOptions: { target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.ESNext },
  })
  const axeUrl = import.meta.resolve('axe-core')
  const rewritten = outputText.replace(/from ['"]axe-core['"]/g, `from ${JSON.stringify(axeUrl)}`)
  return import(`data:text/javascript;base64,${Buffer.from(rewritten, 'utf8').toString('base64')}`)
}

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
