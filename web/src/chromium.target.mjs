// Shared by the startup qualification and the retained-document Chromium driver.
import { spawn, spawnSync } from 'node:child_process'
import { readdirSync } from 'node:fs'
import { mkdtemp, rm } from 'node:fs/promises'
import { constants as osConstants, tmpdir } from 'node:os'
import { join } from 'node:path'
import { StringDecoder } from 'node:string_decoder'
import { fileURLToPath } from 'node:url'
import { setTimeout as delay } from 'node:timers/promises'

export class BrowserDiagnostic extends Error {}

const firstMethod = 'Target.createTarget'
const deadlineMs = 8000
const deadlineCeilingMs = 120000
const deadlineArgument = '--deadline-ms'
const versionDeadlineArgument = '--version-deadline-ms'
const versionPattern = /(?:Google Chrome(?: for Testing)?|Chrome(?: for Testing)?|Chromium)\s+\d+(?:\.\d+){0,3}/

function cacheEntries(directory) {
  try {
    return readdirSync(directory, { withFileTypes: true })
  } catch (error) {
    if (error.code === 'ENOENT' || error.code === 'ENOTDIR') return []
    throw error
  }
}

function installedShells(cache, depth = 0) {
  return cacheEntries(cache).flatMap((entry) => {
    const path = join(cache, entry.name)
    if (entry.isFile() && entry.name === 'chrome-headless-shell') return [path]
    if (entry.isDirectory() && depth < 2) return installedShells(path, depth + 1)
    return []
  })
}

// How a version check that gave no version ended, one record per candidate that is there. A candidate that is not
// there at all (ENOENT) has no record: only when every candidate is absent is the browser unavailable.
export const versionCheckOutcomes = Object.freeze([
  'version-deadline', 'version-error', 'version-signal', 'version-exit', 'version-missing',
])

function versionCheckRecord(command, versionDeadlineMs, result) {
  const errorCode = result.error ? (Object.hasOwn(osConstants.errno, result.error.code) ? result.error.code
    : 'unknown error') : null
  let outcome = 'version-missing'
  if (errorCode === 'ETIMEDOUT') outcome = 'version-deadline'
  else if (errorCode) outcome = 'version-error'
  else if (result.signal) outcome = 'version-signal'
  else if (result.status !== 0) outcome = 'version-exit'
  return { command, outcome, versionDeadlineMs, status: result.status ?? null, signal: result.signal ?? null,
    errorCode, stdout: result.stdout ?? null, stderr: result.stderr ?? null }
}

// options.versionDeadlineMs: the time limit of each candidate's `--version`, judged as the first-reply deadline is;
// the module's 8000 ms when it is not given. A refused value is refused before any candidate is asked.
export function findChromium(env = process.env, { versionDeadlineMs: passed } = {}) {
  const versionDeadlineMs = judgedDeadline(passed, 'invalid-version-deadline')
  const required = Boolean(env.CI || env.LIBRATION_REQUIRE_BROWSER === '1')
  const configured = env.LIBRATION_BROWSER_SHELL || env.CHROME_BIN
  const cache = env.PLAYWRIGHT_BROWSERS_PATH
  const cached = cache && !configured
    ? cacheEntries(cache)
      .filter(entry => entry.isDirectory() && /^chromium_headless_shell-\d+$/.test(entry.name))
      .sort((a, b) => Number(b.name.split('-')[1]) - Number(a.name.split('-')[1]))
      .flatMap(entry => installedShells(join(cache, entry.name)))
    : []
  const commands = configured ? [configured] : [...cached, 'google-chrome', 'chromium', 'chromium-browser']
  const checks = []
  for (const command of commands) {
    // At the limit Node closes the check's pipes and kills its process. SIGKILL, because a process may ignore
    // SIGTERM, and spawnSync then waits for an exit that does not come. Processes the check started are not stopped.
    const result = spawnSync(command, ['--version'], { encoding: 'utf8', timeout: versionDeadlineMs,
      killSignal: 'SIGKILL', env: { PATH: env.PATH } })
    if (result.error?.code === 'ENOENT') continue
    const version = !result.error && result.status === 0 && result.stdout.match(versionPattern)?.[0]
    if (version) return { required, command, version }
    checks.push(versionCheckRecord(command, versionDeadlineMs, result))
  }
  return checks.length ? { required, error: 'Chromium version check failed.', checks }
    : { required, error: 'Chromium unavailable.' }
}

export function chromiumPlatformArguments(platform = process.platform) {
  // The installed macOS headless shell runs inside the agent's OS sandbox.
  // Use Chrome's normal process model and browser sandbox on Linux.
  return platform === 'darwin' ? ['--single-process', '--no-zygote', '--no-sandbox'] : []
}

function startupClass(stderr) {
  if (/No usable sandbox|Failed to move to new namespace|SUID sandbox helper binary/i.test(stderr)) {
    return 'sandbox unavailable'
  }
  if (/Remote debugging pipe file descriptors are not open/i.test(stderr)) {
    return 'DevTools pipe unavailable'
  }
  if (/error while loading shared libraries|Library not loaded:/i.test(stderr)) {
    return 'browser library unavailable'
  }
  return 'unclassified startup failure'
}

// The headless shell does not apply --force-dark-mode to the media query.
// Its private CDP pipe also sets the exact CSS viewport without an iframe.
function chromiumPipe(child, first, elapsed, requestDeadlineMs) {
  const pending = new Map()
  let input = ''
  let stderr = ''
  let sequence = 0
  let lastMethod = 'launch'
  let answered = false
  let pipeClosed = false
  let failure
  function stop(error) {
    failure ??= error
    for (const { reject, timer } of pending.values()) {
      clearTimeout(timer)
      reject(failure)
    }
    pending.clear()
  }
  child.stderr.setEncoding('utf8').on('data', chunk => {
    stderr = (stderr + chunk).slice(-8192)
  })
  child.once('error', error => {
    first.launchError = true
    const code = ['ENOENT', 'EACCES', 'EPERM', 'ENOEXEC'].includes(error.code) ? error.code : 'unknown error'
    stop(new BrowserDiagnostic(`Chromium could not launch (${code}).`))
  })
  // A pipe may close before Node delivers the child's stderr and status.
  // Report the result on child close, after its stdio streams have drained.
  const notePipeClosure = () => { pipeClosed = true }
  child.stdio[3].on('error', notePipeClosure)
  child.stdio[4].on('error', notePipeClosure)
  child.stdio[4].once('close', () => {
    first.replyPipeClosedMs ??= elapsed()
    notePipeClosure()
  })
  child.once('close', (code, signal) => {
    const status = signal ? `signal ${signal}` : `exit ${code}`
    const phase = answered ? 'audit' : 'startup'
    const category = answered ? 'DevTools connection closed' : startupClass(stderr)
    stop(new BrowserDiagnostic(`Chromium ${phase} failed at ${lastMethod} (${status}): ${category}.`))
  })
  const decoder = new StringDecoder('utf8')
  child.stdio[4].on('data', (chunk) => {
    const observed = first.observing
    if (observed) observed.receivedBytes = true
    if (failure) return
    input += decoder.write(chunk)
    let end
    while ((end = input.indexOf('\0')) !== -1) {
      let message
      try {
        message = JSON.parse(input.slice(0, end))
      } catch {
        first.unreadable = true
        stop(new Error('Chromium returned an unreadable DevTools message.'))
        return
      }
      input = input.slice(end + 1)
      if (observed) observed.parsedFrames++
      const { id, error, result } = message
      if (observed === first.replyPipe.duringShutdown && first.deadlineExpired && id === 1 &&
          (Object.hasOwn(message, 'result') || Object.hasOwn(message, 'error'))) {
        first.replyPipe.lateFirstReplyMs ??= elapsed()
      }
      const call = pending.get(id)
      if (!call) continue
      if (id === 1) {
        first.firstReplyMs = elapsed()
        first.rejected = Boolean(error)
      }
      answered = true
      pending.delete(id)
      clearTimeout(call.timer)
      if (error) call.reject(new Error(error.message))
      else call.resolve(result)
    }
  })
  return (method, params, sessionId) => new Promise((resolve, reject) => {
    if (failure) {
      reject(failure)
      return
    }
    lastMethod = method
    const id = ++sequence
    if (id === 1) first.requestSentMs = elapsed()
    const timer = setTimeout(() => {
      if (id === 1) first.deadlineExpired = true
      pending.delete(id)
      const category = pipeClosed ? ' (DevTools pipe closed before the process exited)'
        : answered ? '' : ` (${startupClass(stderr)})`
      reject(new BrowserDiagnostic(`Chromium did not answer ${method}${category}.`))
    }, requestDeadlineMs)
    if (method === 'Browser.close') timer.unref()
    pending.set(id, { resolve, reject, timer })
    child.stdio[3].write(JSON.stringify({ id, method, params, sessionId }) + '\0')
  })
}

async function closeChromium(child, closed, send) {
  const running = () => child.pid && child.exitCode === null && child.signalCode === null
  const waitForClose = () => Promise.race([closed, delay(1000, false, { ref: false })])
  // Chromium can close its DevTools pipe before replying to Browser.close.
  // Wait for the process and its inherited stdio, then escalate if necessary.
  if (running()) void send('Browser.close').catch(() => {})
  for (const signal of ['SIGTERM', 'SIGKILL']) {
    if (await waitForClose()) return
    if (running()) child.kill(signal)
  }
  if (await waitForClose()) return
  for (const stream of child.stdio) stream?.destroy()
  child.unref()
  throw new BrowserDiagnostic('Chromium did not close before the shutdown deadline. Its profile was retained.')
}

async function removeProfile(directory) {
  // A Chromium helper can finish writing after the browser closes its pipes.
  for (let attempt = 1; ; attempt++) {
    try {
      await rm(directory, { force: true, recursive: true })
      return
    } catch (error) {
      if (error.code !== 'ENOTEMPTY' || attempt === 4) {
        const code = Object.hasOwn(osConstants.errno, error.code) ? error.code : 'unknown error'
        throw new BrowserDiagnostic(`Chromium profile removal failed (${code}).`, { cause: error })
      }
      await delay(50 * attempt)
    }
  }
}

// What the entry refuses, each under its own condition, and the sentence its one JSON line carries.
export const probeRefusals = Object.freeze({
  'unknown-argument':
    `The startup probe takes no argument other than ${deadlineArgument}=N and ${versionDeadlineArgument}=N.`,
  'repeated-argument': `The startup probe takes ${deadlineArgument}=N and ${versionDeadlineArgument}=N once each at most.`,
  'invalid-deadline': 'A first-reply deadline is a whole number of milliseconds from 1 to 120000, in plain decimal digits.',
  'invalid-version-deadline':
    'A version-check deadline is a whole number of milliseconds from 1 to 120000, in plain decimal digits.',
})

// One judgment of a passed deadline, used by the entry for its arguments and by withChromiumTarget and findChromium
// for their options:
// plain decimal digits without a leading zero, 1 to 120000. Node turns a timer past 2^31 - 1 ms into 1 ms, so no
// value reaches setTimeout without it. Returns the deadline in ms, or null when it is refused.
function passedDeadline(text) {
  if (typeof text !== 'string' || !/^[1-9][0-9]*$/.test(text)) return null
  const value = Number(text)
  return value <= deadlineCeilingMs ? value : null
}

// A passed option judged, or the module's default when it is not given; a refused one throws its refusal's sentence.
function judgedDeadline(passed, refusal) {
  const value = passed === undefined ? deadlineMs : typeof passed === 'number' ? passedDeadline(String(passed)) : null
  if (value === null) throw new RangeError(probeRefusals[refusal])
  return value
}

// The entry's arguments, each once at most and in any order: the option it sets and the refusal its value can earn.
const probeArgumentNames = Object.freeze({
  [deadlineArgument]: ['deadlineMs', 'invalid-deadline'],
  [versionDeadlineArgument]: ['versionDeadlineMs', 'invalid-version-deadline'],
})

// Returns { options } or { refusal }.
function probeArguments(argv) {
  const named = argv.map(argument => Object.keys(probeArgumentNames)
    .find(name => argument === name || argument.startsWith(`${name}=`)))
  if (named.includes(undefined)) return { refusal: 'unknown-argument' }
  if (new Set(named).size < named.length) return { refusal: 'repeated-argument' }
  const options = {}
  for (const [index, name] of named.entries()) {
    const [option, refusal] = probeArgumentNames[name]
    const passed = passedDeadline(argv[index].slice(name.length + 1))
    if (passed === null) return { refusal }
    options[option] = passed
  }
  return { options }
}

// options.deadlineMs: the deadline of every request of this session, the first included; the module's 8000 ms
// when it is not given. A value the judgment above refuses is refused before anything is made or started.
export async function withChromiumTarget(command, useTarget, { deadlineMs: passed } = {}) {
  const requestDeadlineMs = judgedDeadline(passed, 'invalid-deadline')
  const directory = await mkdtemp(join(tmpdir(), 'libration-wcag-'))
  let child
  let shutdown
  let auditError
  let startup
  const start = performance.now()
  const elapsed = () => Math.round(performance.now() - start)
  const replyPipe = {
    beforeOutcome: { receivedBytes: false, parsedFrames: 0 },
    duringShutdown: { receivedBytes: false, parsedFrames: 0 },
    lateFirstReplyMs: null,
  }
  const first = { spawnMs: null, requestSentMs: null, firstReplyMs: null, replyPipeClosedMs: null,
    observing: replyPipe.beforeOutcome, replyPipe }
  const snapshot = outcome => ({
    method: firstMethod, deadlineMs: requestDeadlineMs, outcome, elapsedMs: elapsed(),
    spawnMs: first.spawnMs, requestSentMs: first.requestSentMs, firstReplyMs: first.firstReplyMs,
    replyPipeClosedMs: first.replyPipeClosedMs, deadlineExpired: Boolean(first.deadlineExpired),
    exitCode: child?.exitCode ?? null, signal: child?.signalCode ?? null, replyPipe,
  })
  try {
    child = spawn(command, [
      '--headless', ...chromiumPlatformArguments(), '--disable-gpu',
      '--remote-debugging-pipe', '--no-first-run', '--disable-background-networking',
      '--disable-component-update', '--disable-sync', '--disable-background-timer-throttling',
      '--host-resolver-rules=MAP * ~NOTFOUND',
      `--user-data-dir=${join(directory, 'profile')}`, 'about:blank',
    ], {
      env: { PATH: process.env.PATH, HOME: directory, TMPDIR: directory, MAC_CHROMIUM_TMPDIR: directory },
      stdio: ['ignore', 'ignore', 'pipe', 'pipe', 'pipe'],
    })
    const closed = new Promise(resolve => child.once('close', () => resolve(true)))
    child.once('spawn', () => { first.spawnMs = elapsed() })
    const send = chromiumPipe(child, first, elapsed, requestDeadlineMs)
    shutdown = () => closeChromium(child, closed, send)
    const response = await send(firstMethod, { url: 'about:blank' })
    if (typeof response?.targetId !== 'string' || !response.targetId) {
      throw new BrowserDiagnostic('Chromium first reply did not identify a target.')
    }
    startup = snapshot('reply')
    first.observing = null // Later audit traffic belongs to neither startup nor shutdown.
    return await useTarget(directory, send, response.targetId, startup)
  } catch (error) {
    if (!startup) {
      let outcome = 'startup-error'
      if (first.launchError || !child?.pid) outcome = 'launch-failed'
      else if (first.unreadable) outcome = 'unreadable-reply'
      else if (first.rejected) outcome = 'command-rejected'
      else if (first.firstReplyMs !== null) outcome = 'invalid-reply'
      else if (child.exitCode !== null || child.signalCode !== null) outcome = 'process-exited'
      else if (first.replyPipeClosedMs !== null) outcome = 'reply-pipe-closed'
      else if (first.deadlineExpired) outcome = 'deadline'
      startup = snapshot(outcome)
    }
    error.startup = startup
    auditError = error
    throw error
  } finally {
    first.observing = replyPipe.duringShutdown
    try {
      await shutdown?.()
      await removeProfile(directory)
    } catch (cleanupError) {
      const failure = auditError ? new AggregateError([auditError, cleanupError],
        `${auditError.message} ${cleanupError.message}`, { cause: auditError }) : cleanupError
      failure.startup = startup
      failure.cleanupFailed = true
      throw failure
    } finally {
      first.observing = null
    }
  }
}


if (process.argv[1] === fileURLToPath(import.meta.url)) {
  // The arguments are judged before anything else: a refusal starts no browser, not even its version probe.
  const asked = probeArguments(process.argv.slice(2))
  const browser = asked.refusal ? null
    : findChromium(process.env, { versionDeadlineMs: asked.options.versionDeadlineMs })
  if (asked.refusal) {
    process.stdout.write(JSON.stringify({ outcome: 'arguments-refused', refusal: asked.refusal,
      reason: probeRefusals[asked.refusal] }) + '\n')
    process.exitCode = 2
  } else if (browser.checks) {
    // A browser is there but its version check gave no version: each such candidate's whole record, never
    // "unavailable".
    process.stdout.write(JSON.stringify({ outcome: 'version-check-failed', checks: browser.checks }) + '\n')
    process.exitCode = 4
  } else if (!browser.command) {
    process.stdout.write(JSON.stringify({ outcome: 'browser-unavailable' }) + '\n')
    process.exitCode = 3
  } else {
    try {
      const startup = await withChromiumTarget(browser.command, (_directory, _send, _target, record) => record,
        { deadlineMs: asked.options.deadlineMs })
      process.stdout.write(JSON.stringify({ browser: browser.version, startup, cleanup: 'complete' }) + '\n')
    } catch (error) {
      process.stdout.write(JSON.stringify({ browser: browser.version, startup: error.startup ?? null,
        cleanup: error.cleanupFailed ? 'failed' : error.startup ? 'complete' : 'not-started' }) + '\n')
      process.exitCode = 1
    }
  }
}
