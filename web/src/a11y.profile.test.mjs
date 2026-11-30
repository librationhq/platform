import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import fs from 'node:fs/promises'
import { syncBuiltinESMExports } from 'node:module'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'
import test from 'node:test'
import { runChromium } from './a11y.chromium.mjs'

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
