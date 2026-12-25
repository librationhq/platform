import { createHash } from 'node:crypto'
import { execFile, spawn } from 'node:child_process'
import { accessSync, constants as fsConstants, readdirSync, realpathSync, rmSync, statSync } from 'node:fs'
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises'
import { constants as osConstants, tmpdir } from 'node:os'
import { delimiter, join } from 'node:path'
import { StringDecoder } from 'node:string_decoder'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { setTimeout as delay } from 'node:timers/promises'
import { promisify } from 'node:util'

const execute = promisify(execFile)
const SCRIPT_TAG = '<script type="module" src="/src/main.tsx"></script>'
const BROWSER_CSP = `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; frame-src 'self' about:">`
const OUTPUT_TAG = '<output id="browser-audit" hidden></output>'
const WCAG_TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22a', 'wcag22aa']

async function loadAxeRules(tags) {
  const { default: axe } = await import('axe-core')
  return new Set((tags ? axe.getRules(tags) : axe.getRules()).map(rule => rule.ruleId))
}

// Only messages constructed from these driver-owned categories reach the member reporter.
export class BrowserDiagnostic extends Error {}

class PageAuditError extends Error {
  constructor(name, pageIndex, width, cause) {
    super(`${name} at ${width}: ${cause.message}`, { cause })
    this.pageIndex = pageIndex
    this.width = width
  }
}

function browserDiagnostics(error) {
  if (error instanceof AggregateError) return [...new Set(error.errors.flatMap(browserDiagnostics))]
  if (error instanceof PageAuditError) {
    return browserDiagnostics(error.cause).map(message => ({ pageIndex: error.pageIndex, width: error.width, message }))
  }
  if (error instanceof BrowserDiagnostic) return [error.message]
  if (error.cause) return browserDiagnostics(error.cause)
  return ['Native Chromium audit failed.']
}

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

// The caller passes the version check's time limit in this variable, in whole milliseconds, beside the other browser
// settings it passes. When it passes none, the check has no limit of its own: the caller's limit on the driver bounds it.
export const versionDeadlineVariable = 'LIBRATION_BROWSER_VERSION_DEADLINE_MS'
export const commandDeadlineVariable = 'LIBRATION_BROWSER_COMMAND_DEADLINE_MS'
const DEFAULT_COMMAND_DEADLINE_MS = 30000
const MAX_TIMEOUT_MS = 0x7fffffff
const VERSION_OUTPUT_LIMIT_BYTES = 1024 * 1024
const VERSION_PIPE_DRAIN_GRACE_MS = 50
const CLOSE_GRACE_MS = 1000
// After SIGKILL nothing more can be sent, so this only ends a hang.
const KILLED_CLOSE_MS = 30000

// Every limit of a browser run is kept on this clock. A test passes its own and moves it when the browser has done
// what the limit is about, so that no limit is spent on starting processes.
const systemClock = {
  now: () => performance.now(),
  setTimeout: (run, ms) => setTimeout(run, ms),
  clearTimeout: timer => clearTimeout(timer),
}
const pause = (clock, ms) => new Promise(resolve => { clock.setTimeout(resolve, ms) })

function parsePositiveMs(env, variableName, defaultMs) {
  const passed = env[variableName]
  if (passed === undefined) return { limitMs: defaultMs }
  const limitMs = /^[1-9][0-9]*$/.test(passed) ? Number(passed) : NaN
  return Number.isSafeInteger(limitMs) && limitMs <= MAX_TIMEOUT_MS ? { limitMs } : { refused: true }
}

function killProcessGroup(child, signal) {
  if (!child.pid) return
  if (process.platform !== 'win32') {
    try {
      process.kill(-child.pid, signal)
      return
    } catch (error) {
      if (error.code === 'ESRCH') return
    }
  }
  try { child.kill(signal) } catch {}
}

function onDriverTermination(cleanup) {
  const handlers = ['SIGINT', 'SIGTERM'].map(sig => {
    const handler = () => {
      cleanup()
      process.off(sig, handler)
      if (process.listenerCount(sig) === 0) process.kill(process.pid, sig)
    }
    process.prependListener(sig, handler)
    return [sig, handler]
  })
  return () => {
    for (const [sig, handler] of handlers) process.off(sig, handler)
  }
}

function isExecutableFile(filePath) {
  try {
    if (!statSync(filePath).isFile()) return false
    accessSync(filePath, fsConstants.X_OK)
    return true
  } catch {
    return false
  }
}

function isPresentExecutable(command, pathEnv) {
  if (!command) return false
  if (command.includes('/') || (process.platform === 'win32' && command.includes('\\'))) {
    return isExecutableFile(command)
  }
  if (pathEnv === undefined) return false
  for (const entry of pathEnv.split(delimiter)) {
    const dir = entry || '.'
    if (isExecutableFile(join(dir, command))) return true
  }
  return false
}

function probeVersion(command, limitMs, env) {
  return new Promise((resolve) => {
    let settled = false
    let stdout = ''
    let stderr = ''
    let totalBytes = 0
    let deadlineTimer
    let drainTimer
    let child
    let detachSignals

    const finish = (result) => {
      if (settled) return
      settled = true
      clearTimeout(deadlineTimer)
      clearTimeout(drainTimer)
      detachSignals?.()
      resolve(result)
    }

    try {
      child = spawn(command, ['--version'], {
        env: env.PATH === undefined ? {} : { PATH: env.PATH },
        stdio: ['ignore', 'pipe', 'pipe'],
        detached: process.platform !== 'win32',
      })
    } catch (error) {
      finish({ error, status: null, signal: null, stdout: '', stderr: '' })
      return
    }

    detachSignals = onDriverTermination(() => killProcessGroup(child, 'SIGKILL'))

    const stdoutDecoder = new StringDecoder('utf8')
    const stderrDecoder = new StringDecoder('utf8')
    let flushed = false
    const flushDecoders = () => {
      if (flushed) return
      flushed = true
      stdout += stdoutDecoder.end()
      stderr += stderrDecoder.end()
    }

    const onOutput = (streamName, chunk) => {
      if (settled) return
      totalBytes += chunk.length
      if (totalBytes > VERSION_OUTPUT_LIMIT_BYTES) {
        killProcessGroup(child, 'SIGKILL')
        child.stdout?.destroy()
        child.stderr?.destroy()
        child.unref()
        flushDecoders()
        finish({ error: { code: 'ENOBUFS' }, status: null, signal: null, stdout, stderr })
        return
      }
      if (streamName === 'stdout') stdout += stdoutDecoder.write(chunk)
      else stderr += stderrDecoder.write(chunk)
    }

    child.stdout.on('data', chunk => onOutput('stdout', chunk))
    child.stderr.on('data', chunk => onOutput('stderr', chunk))
    child.stdout.on('error', () => {})
    child.stderr.on('error', () => {})

    child.once('error', (error) => {
      finish({ error, status: null, signal: null, stdout: '', stderr: '' })
    })

    child.once('close', (status, signal) => {
      killProcessGroup(child, 'SIGKILL')
      flushDecoders()
      finish({ error: undefined, status, signal, stdout, stderr })
    })

    child.once('exit', (status, signal) => {
      clearTimeout(deadlineTimer)
      deadlineTimer = undefined
      if (settled) return
      // The browser process itself exited before the deadline; allow a brief grace window for pipes
      // to flush, without waiting or timing out if a detached descendant keeps stdio open.
      drainTimer = setTimeout(() => {
        if (settled) return
        killProcessGroup(child, 'SIGKILL')
        child.stdout?.destroy()
        child.stderr?.destroy()
        child.unref()
        flushDecoders()
        finish({ error: undefined, status, signal, stdout, stderr })
      }, VERSION_PIPE_DRAIN_GRACE_MS)
      drainTimer.unref()
    })

    if (limitMs !== undefined) {
      // At the limit kill the entire process group with SIGKILL: a process can ignore SIGTERM.
      deadlineTimer = setTimeout(() => {
        if (settled) return
        killProcessGroup(child, 'SIGKILL')
        child.stdout?.destroy()
        child.stderr?.destroy()
        child.unref()
        flushDecoders()
        finish({ error: { code: 'ETIMEDOUT' }, status: null, signal: 'SIGKILL', stdout, stderr })
      }, limitMs)
    }
  })
}

// What a version check printed, quoted and cut to a bounded length.
function printed(text) {
  const bound = 200
  return JSON.stringify(text.length > bound ? `${text.slice(0, bound)}...` : text)
}

// How a version check that gave no version ended: words for the driver's own reader (they name the command and quote
// what the browser printed), and a driver-owned diagnostic for the member reporter (no browser output, no path).
function versionCheckFailure(command, limitMs, result) {
  const stdout = result.stdout ?? ''
  const stderr = result.stderr ?? ''
  const code = result.error && (Object.hasOwn(osConstants.errno, result.error.code) ? result.error.code : 'unknown error')
  if (code === 'ETIMEDOUT') {
    return {
      words: `Chromium version check ran past its limit: ${command} --version did not answer within ${limitMs} ms.`,
      diagnostic: `Chromium version check ran past its limit of ${limitMs} ms.`,
    }
  }
  if (code) {
    return {
      words: `Chromium version check failed: ${command} --version could not run (${code}).`,
      diagnostic: `Chromium version check could not run (${code}).`,
    }
  }
  if (result.signal) {
    return {
      words: `Chromium version check failed: ${command} --version was killed by ${result.signal}.`,
      diagnostic: `Chromium version check was killed by ${result.signal}.`,
    }
  }
  if (result.status !== 0) {
    return {
      words: `Chromium version check failed: ${command} --version exited with status ${result.status}`
        + ` (stderr ${printed(stderr)}, stdout ${printed(stdout)}).`,
      diagnostic: `Chromium version check exited with status ${result.status}: ${startupClass(stderr)}.`,
    }
  }
  return {
    words: `Chromium version check failed: ${command} --version answered without a version: ${printed(stdout)}.`,
    diagnostic: 'Chromium version check answered without a version.',
  }
}

// `unavailable` only when no candidate could be started at all: each is not there or cannot be executed. Any other
// end of a candidate's version check is a failure in its own words, which no mode skips.
export async function findChromium(env = process.env) {
  const required = Boolean(env.CI || env.LIBRATION_REQUIRE_BROWSER === '1')
  const { limitMs, refused } = parsePositiveMs(env, versionDeadlineVariable, undefined)
  if (refused) {
    return {
      required,
      error: `${versionDeadlineVariable} must be a whole number of milliseconds.`,
      diagnostics: ['Chromium version check limit was refused.'],
    }
  }
  const configured = env.LIBRATION_BROWSER_SHELL || env.CHROME_BIN
  const cache = env.PLAYWRIGHT_BROWSERS_PATH
  const cached = cache && !configured
    ? cacheEntries(cache)
      .filter(entry => entry.isDirectory() && /^chromium_headless_shell-\d+$/.test(entry.name))
      .sort((a, b) => Number(b.name.split('-')[1]) - Number(a.name.split('-')[1]))
      .flatMap(entry => installedShells(join(cache, entry.name)))
    : []
  const commands = configured ? [configured] : [...cached, 'google-chrome', 'chromium', 'chromium-browser']
  const failures = []
  for (const command of commands) {
    const result = await probeVersion(command, limitMs, env)
    if ((result.error?.code === 'EACCES' || result.error?.code === 'ENOENT')
        && !isPresentExecutable(command, env.PATH)) {
      continue
    }
    if (!result.error && result.status === 0 && /(?:Chrome(?: for Testing)?|Chromium)\s+\d/.test(result.stdout)) {
      return { required, command, version: result.stdout.trim() }
    }
    failures.push(versionCheckFailure(command, limitMs, result))
  }
  if (failures.length) {
    return {
      required,
      error: failures.map(failure => failure.words).join(' '),
      diagnostics: failures.map(failure => failure.diagnostic),
    }
  }
  const search = cache && !configured ? ` under ${cache} and on PATH` : ''
  return { required, unavailable: true, error: `Chromium unavailable${search} (tried ${commands.join(', ')})` }
}

async function bundleFixture(entryName) {
  const { build } = await import('vite')
  const entry = fileURLToPath(new URL(entryName, import.meta.url))
  const { output: files } = await build({
    configFile: fileURLToPath(new URL('../vite.config.ts', import.meta.url)),
    logLevel: 'error',
    build: {
      write: false,
      cssCodeSplit: false,
      modulePreload: false,
      rolldownOptions: { input: entry, output: { format: 'iife', codeSplitting: false } },
    },
  })
  const script = files.find((file) => file.type === 'chunk' && file.isEntry)
  const css = files.find((file) => file.type === 'asset' && file.fileName.endsWith('.css'))
  if (!script) throw new Error(`No browser script was bundled for ${entryName}.`)
  return { code: script.code, css: css?.source }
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
function chromiumPipe(child, onEvent, commandTimeoutMs = DEFAULT_COMMAND_DEADLINE_MS, clock = systemClock) {
  const pending = new Map()
  const decoder = new StringDecoder('utf8')
  let input = ''
  let stderr = ''
  let sequence = 0
  let lastMethod = 'launch'
  let answered = false
  let pipeClosed = false
  let decoderFlushed = false
  let exited = null
  let exitDrainTimer
  let pipeCloseTimer
  let failure
  const hasActivePending = () => [...pending.values()].some(call => call.method !== 'Browser.close')
  function stop(error) {
    failure ??= error
    clock.clearTimeout(pipeCloseTimer)
    pipeCloseTimer = undefined
    clock.clearTimeout(exitDrainTimer)
    exitDrainTimer = undefined
    for (const { reject, timer } of pending.values()) {
      clock.clearTimeout(timer)
      reject(failure)
    }
    pending.clear()
  }
  function exitDiagnostic(code, signal) {
    const status = signal ? `signal ${signal}` : `exit ${code}`
    const phase = answered ? 'audit' : 'startup'
    const category = answered ? 'DevTools connection closed' : startupClass(stderr)
    return new BrowserDiagnostic(`Chromium ${phase} failed at ${lastMethod} (${status}): ${category}.`)
  }
  function schedulePipeClosureFailure() {
    if (failure || pipeCloseTimer || exited !== null) return
    if (!input.length && !hasActivePending()) return
    // Give Node a window to deliver child stderr and exit status first,
    // without waiting the full command deadline if the browser closed fd 4 while staying alive.
    pipeCloseTimer = clock.setTimeout(() => {
      pipeCloseTimer = undefined
      if (failure || exited !== null) return
      if (input.length) {
        stop(new BrowserDiagnostic('Chromium returned an unreadable DevTools message.'))
      } else if (hasActivePending()) {
        stop(new BrowserDiagnostic(`Chromium did not answer ${lastMethod} (DevTools pipe closed before the process exited).`))
      }
    }, 500)
    pipeCloseTimer.unref()
  }
  function scheduleExitDrainFailure() {
    if (failure || exitDrainTimer || exited === null) return
    if (!input.length && !hasActivePending()) return
    exitDrainTimer = clock.setTimeout(() => {
      exitDrainTimer = undefined
      if (failure) return
      killProcessGroup(child, 'SIGKILL')
      child.stderr?.destroy()
      stop(exitDiagnostic(exited.code, exited.signal))
    }, 500)
    exitDrainTimer.unref()
  }
  child.stderr.setEncoding('utf8').on('data', chunk => {
    stderr = (stderr + chunk).slice(-8192)
  })
  child.once('error', error => {
    const code = ['ENOENT', 'EACCES', 'EPERM', 'ENOEXEC'].includes(error.code) ? error.code : 'unknown error'
    stop(new BrowserDiagnostic(`Chromium could not launch (${code}).`))
  })
  // A pipe may close before Node delivers the child's stderr and status.
  // Report the result on child close when the process exits, or fail fast if it stays up.
  const notePipeClosure = () => {
    pipeClosed = true
    schedulePipeClosureFailure()
  }
  const noteReplyPipeEnd = () => {
    pipeClosed = true
    if (!decoderFlushed) {
      decoderFlushed = true
      input += decoder.end()
    }
    schedulePipeClosureFailure()
  }
  child.stdio[3].on('error', notePipeClosure)
  child.stdio[4].on('error', notePipeClosure)
  child.stdio[4].once('end', noteReplyPipeEnd)
  child.stdio[4].once('close', noteReplyPipeEnd)
  child.once('exit', (code, signal) => {
    exited = { code, signal }
    clock.clearTimeout(pipeCloseTimer)
    pipeCloseTimer = undefined
    scheduleExitDrainFailure()
  })
  child.once('close', (code, signal) => {
    stop(exitDiagnostic(code, signal))
  })
  child.stdio[4].on('data', (chunk) => {
    if (failure) return
    try {
      input += decoder.write(chunk)
      let end
      while ((end = input.indexOf('\0')) !== -1) {
        const message = JSON.parse(input.slice(0, end))
        input = input.slice(end + 1)
        if (typeof message !== 'object' || message === null || Array.isArray(message)) {
          stop(new BrowserDiagnostic('Chromium returned an unreadable DevTools message.'))
          return
        }
        const { id, method, error, result } = message
        if (id === undefined) {
          if (typeof method !== 'string' || !method) {
            stop(new BrowserDiagnostic('Chromium returned an unreadable DevTools message.'))
            return
          }
          onEvent?.(message)
          continue
        }
        if (!Number.isInteger(id)) {
          stop(new BrowserDiagnostic('Chromium returned an unreadable DevTools message.'))
          return
        }
        const call = pending.get(id)
        if (!call) continue
        if (error === undefined && (typeof result !== 'object' || result === null || Array.isArray(result))) {
          stop(new BrowserDiagnostic('Chromium returned an unreadable DevTools message.'))
          return
        }
        answered = true
        pending.delete(id)
        clock.clearTimeout(call.timer)
        if (error !== undefined) {
          if (typeof error === 'object' && error !== null && !Array.isArray(error)
              && typeof error.message === 'string') {
            call.reject(new Error(error.message || 'DevTools command failed.'))
          } else {
            call.reject(new BrowserDiagnostic('DevTools command failed.'))
          }
        } else {
          call.resolve(result)
        }
      }
    } catch {
      stop(new BrowserDiagnostic('Chromium returned an unreadable DevTools message.'))
    }
  })
  const send = (method, params, sessionId, timeoutMs = commandTimeoutMs) => new Promise((resolve, reject) => {
    if (failure) {
      reject(failure)
      return
    }
    lastMethod = method
    const id = ++sequence
    const effectiveTimeoutMs = timeoutMs ?? commandTimeoutMs
    const timer = clock.setTimeout(() => {
      pending.delete(id)
      const category = pipeClosed ? ' (DevTools pipe closed before the process exited)'
        : answered ? '' : ` (${startupClass(stderr)})`
      reject(new BrowserDiagnostic(`Chromium did not answer ${method} within ${effectiveTimeoutMs} ms${category}.`))
    }, effectiveTimeoutMs)
    if (method === 'Browser.close') timer.unref()
    pending.set(id, { method, resolve, reject, timer })
    if (exited !== null && method !== 'Browser.close') scheduleExitDrainFailure()
    else if (pipeClosed && method !== 'Browser.close') schedulePipeClosureFailure()
    child.stdio[3].write(JSON.stringify({ id, method, params, sessionId }) + '\0')
  })
  send.hasFailed = () => failure !== undefined
  return send
}

// Whether `closed` came within `ms`. When this process stood still, the limit and the child's close are due together
// and the event loop hands out the limit first. The close needs two more turns to arrive (the exit and the pipes' ends,
// then the pipes' own close), so the limit counts only when they have passed without it.
function closedWithin(closed, ms, clock) {
  return new Promise((resolve) => {
    const timer = clock.setTimeout(async () => {
      for (let turn = 0; turn < 3; turn++) await new Promise(next => setImmediate(next))
      resolve(false)
    }, ms)
    timer.unref?.()
    void closed.then(() => {
      clock.clearTimeout(timer)
      resolve(true)
    })
  })
}

export async function closeChromium(child, closed, send, clock = systemClock) {
  const running = child.pid && child.exitCode === null && child.signalCode === null
  // Chromium can close its DevTools pipe before replying to Browser.close.
  // Wait for the process and its inherited stdio, then escalate across its process group if necessary.
  // A pipe that has already failed carries no request to close, so there is no answer to give time for.
  const unasked = running && send.hasFailed?.()
  if (running && !unasked) void send('Browser.close').catch(() => {})
  for (const [signal, graceMs] of [['SIGTERM', CLOSE_GRACE_MS], ['SIGKILL', CLOSE_GRACE_MS], [undefined, KILLED_CLOSE_MS]]) {
    if (!(unasked && signal === 'SIGTERM') && await closedWithin(closed, graceMs, clock)) {
      killProcessGroup(child, 'SIGKILL')
      return
    }
    if (signal && child.pid) killProcessGroup(child, signal)
  }
  killProcessGroup(child, 'SIGKILL')
  const state = child.signalCode ?? (child.exitCode === null ? 'still running' : `exit ${child.exitCode}`)
  const open = child.stdio.flatMap((stream, fd) => stream && !stream.closed ? [fd] : [])
  for (const stream of child.stdio) stream?.destroy()
  child.unref()
  throw new BrowserDiagnostic('Chromium did not close before the shutdown deadline'
    + ` (${state}, open pipes: ${open.join(' ') || 'none'}). Its profile was retained.`)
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

async function withChromium(command, audit, { commandTimeoutMs = DEFAULT_COMMAND_DEADLINE_MS, clock = systemClock } = {}) {
  const directory = await mkdtemp(join(tmpdir(), 'libration-wcag-'))
  let shutdown
  let detachSignals
  let auditError
  try {
    const child = spawn(command, [
      '--headless', ...chromiumPlatformArguments(), '--disable-gpu',
      '--remote-debugging-pipe', '--no-first-run', '--disable-background-networking',
      '--disable-component-update', '--disable-sync', '--disable-background-timer-throttling',
      '--host-resolver-rules=MAP * ~NOTFOUND',
      `--user-data-dir=${join(directory, 'profile')}`, 'about:blank',
    ], {
      env: { PATH: process.env.PATH, HOME: directory, TMPDIR: directory, MAC_CHROMIUM_TMPDIR: directory },
      stdio: ['ignore', 'ignore', 'pipe', 'pipe', 'pipe'],
      detached: process.platform !== 'win32',
    })
    detachSignals = onDriverTermination(() => {
      killProcessGroup(child, 'SIGKILL')
      try { rmSync(directory, { force: true, recursive: true, maxRetries: 5, retryDelay: 20 }) } catch {}
    })
    const network = { requests: new Map() }
    const closed = new Promise(resolve => child.once('close', () => {
      killProcessGroup(child, 'SIGKILL')
      for (const entry of network.requests.values()) {
        entry.finished = true
        for (const wake of entry.waiters.splice(0)) wake()
      }
      resolve(true)
    }))
    const onEvent = (message) => {
      if (message.method === 'Network.requestWillBeSent') {
        const { requestId, loaderId, request } = message.params ?? {}
        if (requestId) {
          const entry = network.requests.get(requestId) ?? { finished: false, waiters: [] }
          entry.url = request?.url
          entry.loaderId = loaderId
          network.requests.set(requestId, entry)
        }
      } else if (message.method === 'Network.loadingFinished' || message.method === 'Network.loadingFailed') {
        const { requestId } = message.params ?? {}
        const entry = requestId && network.requests.get(requestId)
        if (entry) {
          entry.finished = true
          for (const resolve of entry.waiters.splice(0)) resolve()
        }
      }
    }
    const send = chromiumPipe(child, onEvent, commandTimeoutMs, clock)
    shutdown = () => closeChromium(child, closed, send, clock)
    let targetId
    const listed = await send('Target.getTargets')
    if (listed.targetInfos !== undefined && !Array.isArray(listed.targetInfos)) {
      throw new BrowserDiagnostic('Chromium returned an unreadable DevTools message.')
    }
    const existing = Array.isArray(listed.targetInfos)
      ? listed.targetInfos.find(info => info && typeof info === 'object'
        && info.type === 'page' && typeof info.targetId === 'string' && info.targetId)
      : undefined
    if (existing) {
      targetId = existing.targetId
    } else {
      const created = await send('Target.createTarget', { url: 'about:blank' })
      if (typeof created.targetId !== 'string' || !created.targetId) {
        throw new BrowserDiagnostic('Chromium first reply did not identify a target.')
      }
      targetId = created.targetId
    }
    const attached = await send('Target.attachToTarget', { targetId, flatten: true })
    if (typeof attached.sessionId !== 'string' || !attached.sessionId) {
      throw new BrowserDiagnostic('Chromium did not identify a target session.')
    }
    const sessionId = attached.sessionId
    const session = (method, params, timeoutMs) => send(method, params, sessionId, timeoutMs)
    session.clock = clock
    await session('Network.enable')
    await session('Network.setBlockedURLs', { urls: ['http://*', 'https://*', 'ws://*', 'wss://*'] })
    return await audit(directory, session, network)
  } catch (error) {
    auditError = error
    throw error
  } finally {
    try {
      try {
        await shutdown?.()
      } finally {
        detachSignals?.()
      }
      await removeProfile(directory)
    } catch (cleanupError) {
      if (!auditError) throw cleanupError
      throw new AggregateError([auditError, cleanupError],
        `${auditError.message} ${cleanupError.message}`, { cause: auditError })
    }
  }
}

function isTransientResponseBodyError(error) {
  if (!(error instanceof Error) || error instanceof BrowserDiagnostic) return false
  return /no (?:resource|data) (?:with|found for resource with) given identifier|can only get response body|body.*not.*(?:ready|available)/i.test(error.message)
}

async function readDocumentBytes(session, network, { frameId, loaderId, url }, commandTimeoutMs = DEFAULT_COMMAND_DEADLINE_MS) {
  const { clock } = session
  const deadline = clock.now() + commandTimeoutMs
  const remainingBudget = () => Math.ceil(deadline - clock.now())
  let requestId = loaderId
  let entry = requestId ? network.requests.get(requestId) : undefined
  if (!entry) {
    for (const [id, candidate] of network.requests) {
      if (candidate.url === url || (loaderId && candidate.loaderId === loaderId)) {
        requestId = id
        entry = candidate
      }
    }
  }
  // On multi-process Linux Chromium, document.readyState can reach "complete"
  // before the browser process finishes flushing Network.loadingFinished.
  if (entry && !entry.finished) {
    const waitMs = Math.min(2000, remainingBudget())
    if (waitMs > 0) {
      let timer
      await new Promise((resolve) => {
        entry.waiters.push(resolve)
        timer = clock.setTimeout(resolve, waitMs)
      })
      clock.clearTimeout(timer)
    }
  }
  if (requestId) {
    for (const wait of [0, 25, 50, 100]) {
      if (wait) {
        const beforeWait = remainingBudget()
        if (beforeWait <= 0) break
        await pause(clock, Math.min(wait, beforeWait))
      }
      const callTimeoutMs = remainingBudget()
      if (callTimeoutMs <= 0) break
      try {
        const response = await session('Network.getResponseBody', { requestId }, callTimeoutMs)
        if (typeof response?.body === 'string') {
          return Buffer.from(response.body, response.base64Encoded ? 'base64' : 'utf8')
        }
        break
      } catch (error) {
        if (!isTransientResponseBodyError(error)) throw error
        // Retry briefly while the Network buffer flushes, then fall back below.
      }
    }
  }
  const fallbackTimeoutMs = remainingBudget()
  if (fallbackTimeoutMs <= 0) {
    throw new BrowserDiagnostic(`Chromium did not return document content within ${commandTimeoutMs} ms.`)
  }
  const resource = await session('Page.getResourceContent', { frameId, url }, fallbackTimeoutMs)
  if (typeof resource.content !== 'string') {
    throw new BrowserDiagnostic('Chromium did not return document content.')
  }
  return Buffer.from(resource.content, resource.base64Encoded ? 'base64' : 'utf8')
}

async function loadAuditPage(session, file, html, width, dark, commandTimeoutMs = DEFAULT_COMMAND_DEADLINE_MS) {
  await writeFile(file, html)
  await session('Emulation.setDeviceMetricsOverride', {
    width, height: 900, deviceScaleFactor: 1, mobile: false,
  })
  await session('Emulation.setEmulatedMedia', {
    features: [{ name: 'prefers-color-scheme', value: dark ? 'dark' : 'light' }],
  })
  const url = pathToFileURL(file).href
  const { errorText, frameId, loaderId } = await session('Page.navigate', { url })
  if (errorText) throw new Error(typeof errorText === 'string' ? errorText : 'Navigation failed.')
  await pollPage(
    session,
    `location.href === ${JSON.stringify(url)} && document.readyState === "complete"`,
    { timeoutMs: commandTimeoutMs, timeoutMessage: 'Chromium did not finish loading the audit page.' },
  )
  return { frameId, loaderId, url }
}

async function pollPage(
  session,
  expression,
  { timeoutMs = DEFAULT_COMMAND_DEADLINE_MS, timeoutMessage = 'Chromium did not return a completed accessibility audit.' } = {},
) {
  const { clock } = session
  const deadline = clock.now() + timeoutMs
  while (true) {
    const remainingMs = Math.min(timeoutMs, Math.ceil(deadline - clock.now()))
    if (remainingMs <= 0) break
    const effectiveMs = Math.max(1, remainingMs)
    let evaluated
    try {
      evaluated = await session('Runtime.evaluate', { expression, returnByValue: true }, effectiveMs)
    } catch (error) {
      if (error instanceof BrowserDiagnostic
          && error.message === `Chromium did not answer Runtime.evaluate within ${effectiveMs} ms.`) {
        break
      }
      throw error
    }
    if (evaluated.exceptionDetails) {
      throw new BrowserDiagnostic('Chromium renderer threw while waiting for the audit page.')
    }
    const value = evaluated.result && typeof evaluated.result === 'object' ? evaluated.result.value : undefined
    if (value) return value
    const waitMs = Math.ceil(deadline - clock.now())
    if (waitMs <= 0) break
    await pause(clock, Math.min(50, waitMs))
  }
  throw new BrowserDiagnostic(timeoutMessage)
}

export async function runChromium(command, html, width, dark = false, { commandTimeoutMs, clock } = {}) {
  const effectiveTimeoutMs = commandTimeoutMs === undefined
    ? parsePositiveMs(process.env, commandDeadlineVariable, DEFAULT_COMMAND_DEADLINE_MS)
    : (Number.isSafeInteger(commandTimeoutMs) && commandTimeoutMs > 0 && commandTimeoutMs <= MAX_TIMEOUT_MS
      ? { limitMs: commandTimeoutMs }
      : { refused: true })
  if (effectiveTimeoutMs.refused) {
    throw new BrowserDiagnostic('Chromium command limit was refused.')
  }
  return withChromium(command, async (directory, session) => {
    await loadAuditPage(session, join(directory, 'spa.html'), html, width, dark, effectiveTimeoutMs.limitMs)
    const output = await pollPage(
      session,
      'document.querySelector("#browser-audit")?.textContent',
      { timeoutMs: effectiveTimeoutMs.limitMs },
    )
    if (typeof output !== 'string') {
      throw new BrowserDiagnostic('Chromium returned an unreadable audit result.')
    }
    return JSON.parse(decodeURIComponent(output))
  }, { commandTimeoutMs: effectiveTimeoutMs.limitMs, clock })
}

function serverFindings(rows, reportRules) {
  const rule = value => {
    if (!reportRules) return value
    const id = value.split(':', 1)[0]
    return reportRules.has(id) ? id : 'unclassified rule'
  }
  return rows.flatMap(row => {
    const finding = (kind, detail) => reportRules
      ? { surface: row.surface, width: row.width, kind, detail }
      : `${row.surface} at ${row.width} ${kind}: ${detail}`
    return [
      ...row.violations.map(issue => finding('violation', rule(issue))),
      ...row.incomplete.map(issue => finding('incomplete', rule(issue))),
      ...row.focus.failures.map(target => finding('obscured focus', reportRules ? 'focus target' : target)),
      ...(row.horizontalOverflow ? [finding('horizontal overflow',
        reportRules ? 'viewport' : `${row.horizontalOverflow}px`)] : []),
    ]
  })
}

// The isolated renderer returns typed failures from auditDocument. An unrelated
// page or DevTools exception never supplies text to the member reporter.
async function rendererFailure(result, reportRules) {
  switch (result.auditFailure) {
    case 'page-not-rendered': return new BrowserDiagnostic('The server page did not render at the requested width.')
    case 'missing-focus-targets': return new BrowserDiagnostic('No rendered focus targets were found.')
    case 'missing-target-size': return new BrowserDiagnostic('Axe did not run target-size.')
    case 'missing-rules': {
      const allowed = reportRules ?? await loadAxeRules()
      const missing = Array.isArray(result.rules) ? [...allowed].filter(id => result.rules.includes(id)) : []
      return new BrowserDiagnostic(missing.length ? `Missing axe rules: ${missing.join(', ')}.` : 'Expected axe rules were missing.')
    }
    default: return new Error('Unclassified renderer failure.')
  }
}

export async function auditServer(pages, memberReport, env = process.env, clock = undefined) {
  if (pages === null || typeof pages !== 'object' || Array.isArray(pages)) {
    throw memberReport
      ? new BrowserDiagnostic('Server page input must be a JSON object.')
      : new Error('Server page input must be a JSON object.')
  }
  const commandDeadline = parsePositiveMs(env, commandDeadlineVariable, DEFAULT_COMMAND_DEADLINE_MS)
  if (commandDeadline.refused) {
    if (!memberReport) throw new Error(`${commandDeadlineVariable} must be a whole number of milliseconds.`)
    throw new BrowserDiagnostic('Chromium command limit was refused.')
  }
  const browser = await findChromium(env)
  if (browser.error) {
    // Only a browser that is not there at all may skip, and only where none is required.
    if (browser.unavailable && !browser.required) {
      return { unavailable: memberReport ? 'Chromium unavailable.' : browser.error }
    }
    if (!memberReport) throw new Error(browser.error)
    if (browser.unavailable) throw new BrowserDiagnostic('Chromium unavailable in required mode.')
    throw new AggregateError(browser.diagnostics.map(text => new BrowserDiagnostic(text)), browser.error)
  }
  const rows = []
  const names = Object.keys(pages)
  let reportRules
  await withChromium(browser.command, async (directory, session, network) => {
    // Bundle and install the isolated tester only after Chromium attaches a
    // target session so startup/pipe failures fail fast without Vite work.
    const [{ code }, loadedRules] = await Promise.all([
      bundleFixture('./a11y.server.fixture.ts'),
      memberReport ? loadAxeRules(WCAG_TAGS) : undefined,
    ])
    reportRules = loadedRules
    const worldName = 'libration-fixture-audit'
    await session('Page.enable')
    await session('Page.addScriptToEvaluateOnNewDocument', { source: code, worldName })
    for (const [name, html] of Object.entries(pages)) {
      for (const width of [1280, 320]) {
        try {
          const file = join(directory, `page-${rows.length}.html`)
          network.requests.clear()
          const navigated = await loadAuditPage(session, file, html, width, false, commandDeadline.limitMs)
          const bytes = await readDocumentBytes(session, network, navigated, commandDeadline.limitMs)
          const sha256 = createHash('sha256').update(bytes).digest('hex')
          const { executionContextId } = await session('Page.createIsolatedWorld', { frameId: navigated.frameId, worldName })
          const evaluated = await session('Runtime.evaluate', {
            expression: `window.auditServerPage(${JSON.stringify(name)}, ${width})`,
            contextId: executionContextId, returnByValue: true, awaitPromise: true,
          })
          const { result, exceptionDetails } = evaluated
          if (exceptionDetails) {
            const description = exceptionDetails?.exception?.description
            const detail = typeof description === 'string' && description
              ? description.split('\n')[0]
              : 'Unknown renderer error.'
            throw new Error(detail)
          }
          if (!result || typeof result !== 'object' || !result.value || typeof result.value !== 'object') {
            throw new BrowserDiagnostic('Chromium returned no audit result.')
          }
          if (result.value.auditFailure) throw await rendererFailure(result.value, reportRules)
          if (result.value.surface !== name || result.value.width !== width) {
            throw new BrowserDiagnostic('The server page census returned an unexpected page or width.')
          }
          rows.push({ ...result.value, sha256 })
        } catch (error) {
          throw new PageAuditError(name, names.indexOf(name), width, error)
        }
      }
    }
  }, { commandTimeoutMs: commandDeadline.limitMs, clock }).catch(error => {
    const findings = serverFindings(rows, reportRules)
    if (memberReport) {
      error.findings = findings
      throw error
    }
    if (!findings.length) throw error
    throw new Error([error.message, ...findings].join(' | '), { cause: error })
  })
  const expected = names.flatMap((name) => [1280, 320].map((width) => `${name} at ${width}`))
  const actual = rows.map((row) => `${row.surface} at ${row.width}`)
  if (JSON.stringify(actual) !== JSON.stringify(expected)) throw new Error('The server page census is incomplete.')
  const failures = serverFindings(rows, reportRules)
  const version = memberReport
    ? browser.version.match(/(?:Google Chrome(?: for Testing)?|Chrome(?: for Testing)?|Chromium)\s+\d+(?:\.\d+){0,3}/)?.[0] ?? 'Chromium'
    : browser.version
  const diagnostics = [version, ...rows.map((row, i) =>
    `${actual[i]}: target-size ${row.targetSize}, ${row.focus.targets} focus targets, SHA-256 ${row.sha256}`)].join('\n')
  const observations = rows.map(({ surface, width, sha256 }) => ({ surface, width, sha256 }))
  return { pages: names, observations, failures, diagnostics }
}

async function compileBrowserDocument() {
  const template = await readFile(new URL('../index.html', import.meta.url), 'utf8')
  const { code, css } = await bundleFixture('./a11y.browser.fixture.ts')
  if (!template.includes(SCRIPT_TAG) || !css) throw new Error('The served SPA shell or its styles are missing.')
  const script = `<script>${code.replace(/<\/script/gi, '<\\/script')}</script>`
  // All resources are in this one document. It needs no server or listener.
  return template
    .replace('<head>', () => `<head>${BROWSER_CSP}<style>${css}</style>`)
    .replace(SCRIPT_TAG, () => OUTPUT_TAG + script)
}

export async function browserDocument() {
  // A fresh process lets Vite select its regular application build defaults.
  const { stdout } = await execute(process.execPath, [fileURLToPath(import.meta.url), '--browser-document'], {
    cwd: fileURLToPath(new URL('../', import.meta.url)),
    env: { PATH: process.env.PATH },
    timeout: 25000,
    maxBuffer: 8 * 1024 * 1024,
  })
  return stdout
}

async function auditSpa(env = process.env) {
  const commandDeadline = parsePositiveMs(env, commandDeadlineVariable, 60000)
  if (commandDeadline.refused) {
    throw new Error(`${commandDeadlineVariable} must be a whole number of milliseconds.`)
  }
  const browser = await findChromium(env)
  if (browser.error) {
    if (browser.unavailable && !browser.required) {
      return { unavailable: browser.error }
    }
    throw new Error(browser.error)
  }
  const runs = []
  await withChromium(browser.command, async (directory, session) => {
    const html = await compileBrowserDocument()
    for (const [width, theme] of [[1280, 'light'], [640, 'light'], [320, 'light'], [1280, 'dark']]) {
      const file = join(directory, `spa-${runs.length}.html`)
      await loadAuditPage(session, file, html, width, theme === 'dark', commandDeadline.limitMs)
      const output = await pollPage(
        session,
        'document.querySelector("#browser-audit")?.textContent',
        { timeoutMs: commandDeadline.limitMs },
      )
      if (typeof output !== 'string') {
        throw new BrowserDiagnostic('Chromium returned an unreadable audit result.')
      }
      const report = JSON.parse(decodeURIComponent(output))
      if (!report || typeof report !== 'object' || Array.isArray(report)) {
        throw new BrowserDiagnostic('Chromium returned an unreadable audit result.')
      }
      if ('error' in report) {
        throw new Error(`${width} CSS px (${theme}): ${report.error}`)
      }
      runs.push({ width, theme, report })
    }
  }, { commandTimeoutMs: commandDeadline.limitMs })
  return { version: browser.version, runs }
}

function isMainModule() {
  if (!process.argv[1]) return false
  try {
    return realpathSync(process.argv[1]) === realpathSync(fileURLToPath(import.meta.url))
  } catch {
    return process.argv[1] === fileURLToPath(import.meta.url)
  }
}

if (isMainModule()) {
  if (process.argv[2] === '--server') {
    process.stdin.setEncoding('utf8')
    let input = ''
    for await (const chunk of process.stdin) input += chunk
    const memberReport = process.argv[3] === '--member-report'
    try {
      process.stdout.write(JSON.stringify(await auditServer(JSON.parse(input), memberReport)))
    } catch (error) {
      if (memberReport) {
        process.stdout.write(JSON.stringify({ browserErrors: browserDiagnostics(error), failures: error.findings ?? [] }))
      } else {
        process.stderr.write(`${error.message}\n`)
      }
      process.exitCode = 1
    }
  } else if (process.argv[2] === '--browser-document') {
    process.stdout.write(await compileBrowserDocument())
  } else if (process.argv[2] === '--spa') {
    try {
      process.stdout.write(JSON.stringify(await auditSpa()))
    } catch (error) {
      process.stderr.write(`${error instanceof Error ? error.message : String(error)}\n`)
      process.exitCode = 1
    }
  } else {
    process.stderr.write('Usage: a11y.chromium.mjs --server [--member-report]\n')
    process.exitCode = 2
  }
}
