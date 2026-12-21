import { createHash } from 'node:crypto'
import { execFile, spawn } from 'node:child_process'
import { realpathSync, rmSync } from 'node:fs'
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises'
import { constants as osConstants, tmpdir } from 'node:os'
import { join } from 'node:path'
import { StringDecoder } from 'node:string_decoder'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { setTimeout as delay } from 'node:timers/promises'
import { promisify } from 'node:util'
import {
  BrowserDiagnostic,
  chromiumPlatformArguments,
  commandDeadlineVariable,
  findChromium,
  versionDeadlineVariable,
} from './a11y.chromium.mjs'

export {
  BrowserDiagnostic,
  chromiumPlatformArguments,
  commandDeadlineVariable,
  findChromium,
  versionDeadlineVariable,
}

const execute = promisify(execFile)
const SCRIPT_TAG = '<script type="module" src="/src/main.tsx"></script>'
const BROWSER_CSP = `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; frame-src 'self' about:">`
const DEFAULT_COMMAND_DEADLINE_MS = 30000
const DEFAULT_SPA_COMMAND_DEADLINE_MS = 60000
const MAX_TIMEOUT_MS = 0x7fffffff

const FICTIONAL_REPORT_TEXT = 'Fictional north ramp light out near hall@example.edu call 555-0100.'
const FICTIONAL_CONTEST_TEXT = 'Fictional urgent follow-up for east stair at example.edu 555-0199.'
const FICTIONAL_APPEAL_REASON = 'Fictional keyboard verification reason for north ramp appeal.'
const FICTIONAL_SERIOUS_EVENT_REASON = 'Fictional severe weather drill for keyboard verification.'

export class KeyboardReachFailure extends Error {
  constructor(code, message, meta = {}) {
    super(message)
    this.name = 'KeyboardReachFailure'
    this.code = code
    this.meta = meta
  }
}

export const NEGATIVE_CONTROL_HTML = {
  keyboardTrap: `<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Negative control: keyboard trap</title>
  </head>
  <body>
    <main>
      <h1>Negative control keyboard trap</h1>
      <button id="before-trap" type="button">Before trap</button>
      <button id="trapped-button" type="button">Trapped control</button>
      <button id="after-trap" type="button">After trap</button>
    </main>
    <script>
      document.getElementById('trapped-button').addEventListener('keydown', function (ev) {
        if (ev.key === 'Tab') {
          ev.preventDefault()
          ev.currentTarget.focus()
        }
      })
    </script>
  </body>
</html>`,
  singleControlTrap: `<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Negative control: single-control keyboard trap</title>
  </head>
  <body>
    <main>
      <h1>Negative control single-control trap</h1>
      <button id="only-trapped-button" type="button">Only trapped control</button>
    </main>
    <script>
      document.getElementById('only-trapped-button').addEventListener('keydown', function (ev) {
        if (ev.key === 'Tab') {
          ev.preventDefault()
          ev.currentTarget.focus()
        }
      })
    </script>
  </body>
</html>`,
  lastElementForwardTrap: `<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Negative control: last-element forward trap</title>
  </head>
  <body>
    <main>
      <h1>Negative control last-element forward trap</h1>
      <button id="first-untouched" type="button">First control</button>
      <button id="last-trapped-forward" type="button">Last trapped forward</button>
    </main>
    <script>
      document.getElementById('last-trapped-forward').addEventListener('keydown', function (ev) {
        if (ev.key === 'Tab' && !ev.shiftKey) {
          ev.preventDefault()
          ev.currentTarget.focus()
        }
      })
    </script>
  </body>
</html>`,
  firstElementReverseTrap: `<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Negative control: first-element reverse trap</title>
  </head>
  <body>
    <main>
      <h1>Negative control first-element reverse trap</h1>
      <button id="first-trapped-reverse" type="button">First trapped reverse</button>
      <button id="second-untouched" type="button">Second control</button>
    </main>
    <script>
      document.getElementById('first-trapped-reverse').addEventListener('keydown', function (ev) {
        if (ev.key === 'Tab' && ev.shiftKey) {
          ev.preventDefault()
          ev.currentTarget.focus()
        }
      })
    </script>
  </body>
</html>`,
  readonlyTrap: `<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Negative control: read-only keyboard trap</title>
  </head>
  <body>
    <main>
      <h1>Negative control read-only trap</h1>
      <div id="ro-trap" tabindex="-1">Trapped read-only region</div>
    </main>
    <script>
      document.addEventListener('keydown', function (ev) {
        if (ev.key === 'Tab') {
          ev.preventDefault()
          document.getElementById('ro-trap').focus()
        }
      })
    </script>
  </body>
</html>`,
  twoControlWrapLoop: `<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Negative control: 2-control wrap loop</title>
  </head>
  <body>
    <main>
      <h1>Negative control 2-control wrap loop</h1>
      <button id="m0" type="button">Modal first</button>
      <button id="m1" type="button">Modal second</button>
    </main>
    <script>
      var m0 = document.getElementById('m0')
      var m1 = document.getElementById('m1')
      m1.addEventListener('keydown', function (ev) {
        if (ev.key === 'Tab' && !ev.shiftKey) {
          ev.preventDefault()
          m0.focus()
        }
      })
      m0.addEventListener('keydown', function (ev) {
        if (ev.key === 'Tab' && ev.shiftKey) {
          ev.preventDefault()
          m1.focus()
        }
      })
    </script>
  </body>
</html>`,
  transparentOutline: `<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Negative control: transparent focus outline</title>
  </head>
  <body>
    <main>
      <h1>Negative control transparent outline</h1>
      <button id="b" type="button" style="outline: 2px solid transparent">Invisible ring</button>
    </main>
  </body>
</html>`,
  scrollerBrokenTail: `<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Negative control: scroller before broken tail button</title>
  </head>
  <body>
    <main>
      <h1>Negative control scroller before broken button</h1>
      <button id="b0" type="button">First</button>
      <div id="scroller" style="height: 40px; overflow: auto"><div style="height: 200px">Scrollable prose</div></div>
      <button id="b1" type="button" style="outline: none">Broken tail</button>
    </main>
  </body>
</html>`,
  twoValidScrollers: `<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Positive control: two valid scrollers with three buttons</title>
  </head>
  <body>
    <main>
      <h1>Positive control two valid scrollers</h1>
      <button id="b0" type="button">First</button>
      <div id="sc1" style="height: 40px; overflow: auto"><div style="height: 200px">Scrollable one</div></div>
      <button id="b1" type="button">Middle</button>
      <div id="sc2" style="height: 40px; overflow: auto"><div style="height: 200px">Scrollable two</div></div>
      <button id="b2" type="button">Last</button>
    </main>
  </body>
</html>`,
  focusLossToBody: `<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Negative control: focus loss to document body</title>
  </head>
  <body>
    <main>
      <h1>Negative control focus loss</h1>
      <button id="vanish-control" type="button">Submit and drop focus</button>
      <div id="status-area" role="status"></div>
    </main>
    <script>
      document.getElementById('vanish-control').addEventListener('click', function (ev) {
        document.getElementById('status-area').textContent = 'Submitted without preserving focus.'
        ev.currentTarget.remove()
      })
    </script>
  </body>
</html>`,
  missing961Route: `<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Negative control: missing accessible confirm step</title>
  </head>
  <body>
    <main>
      <h1>Negative control missing confirm step</h1>
      <button id="hold-only-action" class="fill signhold" type="button">Hold only action</button>
    </main>
  </body>
</html>`,
}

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
  const handlers = ['SIGINT', 'SIGTERM'].map((sig) => {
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

function chromiumPipe(child, onEvent, commandTimeoutMs = DEFAULT_COMMAND_DEADLINE_MS) {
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
  const hasActivePending = () => [...pending.values()].some((call) => call.method !== 'Browser.close')

  function stop(error) {
    failure ??= error
    clearTimeout(pipeCloseTimer)
    pipeCloseTimer = undefined
    clearTimeout(exitDrainTimer)
    exitDrainTimer = undefined
    for (const { reject, timer } of pending.values()) {
      clearTimeout(timer)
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
    pipeCloseTimer = setTimeout(() => {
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
    exitDrainTimer = setTimeout(() => {
      exitDrainTimer = undefined
      if (failure) return
      killProcessGroup(child, 'SIGKILL')
      child.stderr?.destroy()
      stop(exitDiagnostic(exited.code, exited.signal))
    }, 500)
    exitDrainTimer.unref()
  }

  child.stderr.setEncoding('utf8').on('data', (chunk) => {
    stderr = (stderr + chunk).slice(-8192)
  })
  child.once('error', (error) => {
    const code = ['ENOENT', 'EACCES', 'EPERM', 'ENOEXEC'].includes(error.code) ? error.code : 'unknown error'
    stop(new BrowserDiagnostic(`Chromium could not launch (${code}).`))
  })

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
    clearTimeout(pipeCloseTimer)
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
        clearTimeout(call.timer)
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

  return (method, params, sessionId, timeoutMs = commandTimeoutMs) => new Promise((resolve, reject) => {
    if (failure) {
      reject(failure)
      return
    }
    lastMethod = method
    const id = ++sequence
    const effectiveTimeoutMs = timeoutMs ?? commandTimeoutMs
    const timer = setTimeout(() => {
      pending.delete(id)
      const category = pipeClosed
        ? ' (DevTools pipe closed before the process exited)'
        : answered
          ? ''
          : ` (${startupClass(stderr)})`
      reject(new BrowserDiagnostic(`Chromium did not answer ${method} within ${effectiveTimeoutMs} ms${category}.`))
    }, effectiveTimeoutMs)
    if (method === 'Browser.close') timer.unref()
    pending.set(id, { method, resolve, reject, timer })
    if (exited !== null && method !== 'Browser.close') scheduleExitDrainFailure()
    else if (pipeClosed && method !== 'Browser.close') schedulePipeClosureFailure()
    child.stdio[3].write(`${JSON.stringify({ id, method, params, sessionId })}\0`)
  })
}

async function closeChromium(child, closed, send) {
  const running = () => child.pid && child.exitCode === null && child.signalCode === null
  const waitForClose = () => Promise.race([closed, delay(1000, false, { ref: false })])
  if (running()) void send('Browser.close').catch(() => {})
  for (const signal of ['SIGTERM', 'SIGKILL']) {
    if (await waitForClose()) {
      killProcessGroup(child, 'SIGKILL')
      return
    }
    if (child.pid) killProcessGroup(child, signal)
  }
  if (await waitForClose()) {
    killProcessGroup(child, 'SIGKILL')
    return
  }
  killProcessGroup(child, 'SIGKILL')
  for (const stream of child.stdio) stream?.destroy()
  child.unref()
  throw new BrowserDiagnostic('Chromium did not close before the shutdown deadline. Its profile was retained.')
}

async function removeProfile(directory) {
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

async function withChromium(command, task, { commandTimeoutMs = DEFAULT_COMMAND_DEADLINE_MS } = {}) {
  const directory = await mkdtemp(join(tmpdir(), 'libration-kb590-'))
  let shutdown
  let detachSignals
  let taskError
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
    const closed = new Promise((resolve) => child.once('close', () => {
      killProcessGroup(child, 'SIGKILL')
      resolve(true)
    }))
    const send = chromiumPipe(child, undefined, commandTimeoutMs)
    shutdown = () => closeChromium(child, closed, send)
    let targetId
    const listed = await send('Target.getTargets')
    if (listed.targetInfos !== undefined && !Array.isArray(listed.targetInfos)) {
      throw new BrowserDiagnostic('Chromium returned an unreadable DevTools message.')
    }
    const existing = Array.isArray(listed.targetInfos)
      ? listed.targetInfos.find((info) => info && typeof info === 'object'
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
    await session('Network.enable')
    await session('Network.setBlockedURLs', { urls: ['http://*', 'https://*', 'ws://*', 'wss://*'] })
    await session('Page.enable')
    await session('Page.bringToFront').catch(() => {})
    await session('Emulation.setFocusEmulationEnabled', { enabled: true }).catch(() => {})
    return await task(directory, session)
  } catch (error) {
    taskError = error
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
      if (!taskError) throw cleanupError
      throw new AggregateError(
        [taskError, cleanupError],
        `${taskError.message} ${cleanupError.message}`,
        { cause: taskError },
      )
    }
  }
}

async function bundleKeyboardFixture() {
  const { build } = await import('vite')
  const entry = fileURLToPath(new URL('./keyboard_reach_590.fixture.ts', import.meta.url))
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
  if (!script) throw new Error('No browser script was bundled for keyboard_reach_590.fixture.ts.')
  return { code: script.code, css: css?.source }
}

function escapeMetaAttr(value) {
  return String(value).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;')
}

function renderKeyboardReachHtml(template, code, css, initialPath = '/') {
  if (!template.includes(SCRIPT_TAG) || !css) {
    throw new Error('The served SPA shell or its styles are missing.')
  }
  const metas = `${BROWSER_CSP}`
    + `<meta name="keyboard-reach-autorun" content="1">`
    + `<meta name="keyboard-reach-initial-path" content="${escapeMetaAttr(initialPath)}">`
  const script = `<script>${code.replace(/<\/script/gi, '<\\/script')}</script>`
  return template
    .replace('<head>', () => `<head>${metas}<style>${css}</style>`)
    .replace(SCRIPT_TAG, () => script)
}

async function compileKeyboardReachDocument(initialPath = '/') {
  const [template, { code, css }] = await Promise.all([
    readFile(new URL('../index.html', import.meta.url), 'utf8'),
    bundleKeyboardFixture(),
  ])
  return renderKeyboardReachHtml(template, code, css, initialPath)
}

export async function keyboardReachDocument(initialPath = '/') {
  const { stdout } = await execute(
    process.execPath,
    [fileURLToPath(import.meta.url), '--browser-document', initialPath],
    {
      cwd: fileURLToPath(new URL('../', import.meta.url)),
      env: { PATH: process.env.PATH },
      timeout: 30000,
      maxBuffer: 8 * 1024 * 1024,
    },
  )
  return stdout
}

async function evalValue(session, expression, timeoutMs) {
  const evaluated = await session(
    'Runtime.evaluate',
    { expression, returnByValue: true, awaitPromise: true },
    timeoutMs,
  )
  if (evaluated.exceptionDetails) {
    const desc = evaluated.exceptionDetails?.exception?.description
      || evaluated.exceptionDetails?.text
      || 'Renderer evaluation failed.'
    throw new BrowserDiagnostic(`Chromium renderer threw: ${String(desc).split('\n')[0]}`)
  }
  return evaluated.result && typeof evaluated.result === 'object' ? evaluated.result.value : undefined
}

async function pollCondition(
  session,
  expression,
  { timeoutMs = DEFAULT_COMMAND_DEADLINE_MS, timeoutMessage = 'Condition timed out.' } = {},
) {
  const deadline = performance.now() + timeoutMs
  while (true) {
    const remainingMs = Math.min(timeoutMs, Math.ceil(deadline - performance.now()))
    if (remainingMs <= 0) break
    const value = await evalValue(session, expression, Math.max(1, remainingMs))
    if (value) return value
    const waitMs = Math.ceil(deadline - performance.now())
    if (waitMs <= 0) break
    await delay(Math.min(35, waitMs))
  }
  throw new BrowserDiagnostic(timeoutMessage)
}

async function loadDocument(session, file, html, width, commandTimeoutMs) {
  await writeFile(file, html, 'utf8')
  await session('Emulation.setDeviceMetricsOverride', {
    width,
    height: 900,
    deviceScaleFactor: 1,
    mobile: false,
  })
  await session('Emulation.setEmulatedMedia', {
    features: [{ name: 'prefers-color-scheme', value: 'light' }],
  })
  const url = pathToFileURL(file).href
  const { errorText } = await session('Page.navigate', { url })
  if (errorText) throw new Error(typeof errorText === 'string' ? errorText : 'Navigation failed.')
  await pollCondition(
    session,
    `location.href === ${JSON.stringify(url)} && document.readyState === "complete"`,
    { timeoutMs: commandTimeoutMs, timeoutMessage: 'Chromium did not finish loading the page.' },
  )
  await session('Page.bringToFront').catch(() => {})
  await session('Emulation.setFocusEmulationEnabled', { enabled: true }).catch(() => {})
  return url
}

// ── Real CDP Keyboard Input Primitives (ZERO mouse/pointer events) ───────────

async function pressTab(session, { shift = false } = {}) {
  const modifiers = shift ? 8 : 0
  await session('Input.dispatchKeyEvent', {
    type: 'rawKeyDown',
    key: 'Tab',
    code: 'Tab',
    windowsVirtualKeyCode: 9,
    nativeVirtualKeyCode: 9,
    modifiers,
  })
  await session('Input.dispatchKeyEvent', {
    type: 'keyUp',
    key: 'Tab',
    code: 'Tab',
    windowsVirtualKeyCode: 9,
    nativeVirtualKeyCode: 9,
    modifiers,
  })
}

async function pressEnter(session) {
  await session('Input.dispatchKeyEvent', {
    type: 'keyDown',
    key: 'Enter',
    code: 'Enter',
    text: '\r',
    unmodifiedText: '\r',
    windowsVirtualKeyCode: 13,
    nativeVirtualKeyCode: 13,
    modifiers: 0,
  })
  await session('Input.dispatchKeyEvent', {
    type: 'keyUp',
    key: 'Enter',
    code: 'Enter',
    windowsVirtualKeyCode: 13,
    nativeVirtualKeyCode: 13,
    modifiers: 0,
  })
}

async function pressEscape(session) {
  await session('Input.dispatchKeyEvent', {
    type: 'rawKeyDown',
    key: 'Escape',
    code: 'Escape',
    windowsVirtualKeyCode: 27,
    nativeVirtualKeyCode: 27,
    modifiers: 0,
  })
  await session('Input.dispatchKeyEvent', {
    type: 'keyUp',
    key: 'Escape',
    code: 'Escape',
    windowsVirtualKeyCode: 27,
    nativeVirtualKeyCode: 27,
    modifiers: 0,
  })
}

async function pressArrowDown(session) {
  await session('Input.dispatchKeyEvent', {
    type: 'rawKeyDown',
    key: 'ArrowDown',
    code: 'ArrowDown',
    windowsVirtualKeyCode: 40,
    nativeVirtualKeyCode: 40,
    modifiers: 0,
  })
  await session('Input.dispatchKeyEvent', {
    type: 'keyUp',
    key: 'ArrowDown',
    code: 'ArrowDown',
    windowsVirtualKeyCode: 40,
    nativeVirtualKeyCode: 40,
    modifiers: 0,
  })
}

function keySpecForChar(ch) {
  const codePoint = ch.charCodeAt(0)
  if (ch >= 'a' && ch <= 'z') {
    const upper = ch.toUpperCase()
    return { key: ch, code: `Key${upper}`, vk: upper.charCodeAt(0), modifiers: 0 }
  }
  if (ch >= 'A' && ch <= 'Z') {
    return { key: ch, code: `Key${ch}`, vk: codePoint, modifiers: 8 }
  }
  if (ch >= '0' && ch <= '9') {
    return { key: ch, code: `Digit${ch}`, vk: codePoint, modifiers: 0 }
  }
  if (ch === ' ') return { key: ' ', code: 'Space', vk: 32, modifiers: 0 }
  if (ch === '-') return { key: '-', code: 'Minus', vk: 189, modifiers: 0 }
  if (ch === '.') return { key: '.', code: 'Period', vk: 190, modifiers: 0 }
  if (ch === '@') return { key: '@', code: 'Digit2', vk: 50, modifiers: 8 }
  if (ch === ':') return { key: ':', code: 'Semicolon', vk: 186, modifiers: 8 }
  if (ch === ',') return { key: ',', code: 'Comma', vk: 188, modifiers: 0 }
  return { key: ch, code: '', vk: codePoint, modifiers: 0 }
}

async function typeKeys(session, text) {
  for (const ch of text) {
    const spec = keySpecForChar(ch)
    await session('Input.dispatchKeyEvent', {
      type: 'keyDown',
      key: spec.key,
      code: spec.code,
      text: ch,
      unmodifiedText: ch,
      windowsVirtualKeyCode: spec.vk,
      nativeVirtualKeyCode: spec.vk,
      modifiers: spec.modifiers,
    })
    await session('Input.dispatchKeyEvent', {
      type: 'keyUp',
      key: spec.key,
      code: spec.code,
      windowsVirtualKeyCode: spec.vk,
      nativeVirtualKeyCode: spec.vk,
      modifiers: spec.modifiers,
    })
  }
}

async function settleFrame(session) {
  await evalValue(
    session,
    'new Promise((resolve) => { if (typeof requestAnimationFrame === "function") requestAnimationFrame(() => setTimeout(() => resolve(true), 0)); else setTimeout(() => resolve(true), 0) })',
  )
}

// ── DOM Inspection (Read-Only: NEVER calls .focus() or .click()) ─────────────

const INSPECT_ACTIVE_EXPRESSION = `(() => {
  const FOCUSABLE = 'a[href], button, input:not([type="hidden"]), select, textarea, summary, [tabindex], [contenteditable="true"]'
  function sampleAxis(start, end) {
    const span = end - start
    if (span <= 0) return []
    if (span <= 1) return [(start + end) / 2]
    const first = start + 0.5
    const last = end - 0.5
    if (first >= last) return [(start + end) / 2]
    const segments = Math.min(Math.ceil(last - first), 16)
    const points = new Set([first, (start + end) / 2, last])
    for (let i = 1; i < segments; i += 1) {
      points.add(first + ((last - first) * i) / segments)
    }
    return [...points]
  }
  function isRendered(el) {
    if (!el || el.nodeType !== 1) return false
    const style = getComputedStyle(el)
    if (style.display === 'none' || style.visibility !== 'visible' || parseFloat(style.opacity || '1') <= 0) {
      return false
    }
    const rects = Array.from(el.getClientRects())
    return rects.some((r) => r.width > 0 && r.height > 0)
  }
  function visibleAtFocus(el) {
    if (!isRendered(el)) return false
    const rects = Array.from(el.getClientRects())
    const stride = rects.length > 16 ? Math.ceil(rects.length / 16) : 1
    for (let i = 0; i < rects.length; i += stride) {
      const rect = rects[i]
      const xs = sampleAxis(Math.max(0, rect.left), Math.min(window.innerWidth, rect.right))
      const ys = sampleAxis(Math.max(0, rect.top), Math.min(window.innerHeight, rect.bottom))
      if (!xs.length || !ys.length) continue
      const keyX = xs.slice(0, 3)
      const keyY = ys.slice(0, 3)
      for (const y of keyY) {
        for (const x of keyX) {
          if (el.contains(document.elementFromPoint(x, y))) return true
        }
      }
      for (const y of ys) {
        for (const x of xs) {
          if (keyX.includes(x) && keyY.includes(y)) continue
          if (el.contains(document.elementFromPoint(x, y))) return true
        }
      }
    }
    return false
  }
  function parseColorAlpha(color) {
    const raw = String(color || '').trim().toLowerCase()
    if (!raw || raw === 'transparent') return 0
    if (/^#[0-9a-f]{4}$/.test(raw)) return parseInt(raw[4], 16) / 15
    if (/^#[0-9a-f]{8}$/.test(raw)) return parseInt(raw.slice(7, 9), 16) / 255
    const slashMatch = raw.match(/\\/\\s*([+-]?(?:\\d+\\.?\\d*|\\.\\d+)(%)?)\\s*\\)$/)
    if (slashMatch) {
      const n = parseFloat(slashMatch[1])
      if (!Number.isFinite(n)) return 0
      return slashMatch[2] ? n / 100 : n
    }
    const legacyMatch = raw.match(/^(?:rgba|hsla)\\(\\s*[^,]+,\\s*[^,]+,\\s*[^,]+,\\s*([+-]?(?:\\d+\\.?\\d*|\\.\\d+)(%)?)\\s*\\)$/)
    if (legacyMatch) {
      const n = parseFloat(legacyMatch[1])
      if (!Number.isFinite(n)) return 0
      return legacyMatch[2] ? n / 100 : n
    }
    return 1
  }
  function hasFocusIndicator(el) {
    if (!el || el.nodeType !== 1) return false
    const style = getComputedStyle(el)
    const outlineWidth = parseFloat(style.outlineWidth || '0')
    if (!style.outlineStyle || style.outlineStyle === 'none' || !(outlineWidth > 0)) {
      return false
    }
    return parseColorAlpha(style.outlineColor) > 0
  }
  const elemIds = globalThis.__kb590ElemIds || (globalThis.__kb590ElemIds = new WeakMap())
  let nextElemId = globalThis.__kb590NextElemId || 1
  function getElementId(node) {
    if (!node || node === document.body || node === document.documentElement) return 0
    let id = elemIds.get(node)
    if (!id) {
      id = nextElemId++
      elemIds.set(node, id)
      globalThis.__kb590NextElemId = nextElemId
    }
    return id
  }
  function selectorHint(el) {
    if (!el || el === document.body || el === document.documentElement) return 'document.body'
    const tag = el.tagName.toLowerCase()
    if (el.id) return tag + '#' + el.id
    const actionKey = el.getAttribute('data-action-key')
    if (actionKey) return tag + '[data-action-key="' + actionKey + '"]'
    const href = el.getAttribute('href')
    if (href) return tag + '[href="' + href + '"]'
    const cls = typeof el.className === 'string' && el.className.trim()
      ? '.' + el.className.trim().split(/\\s+/).join('.')
      : ''
    return tag + cls
  }
  const tabbables = Array.from(document.querySelectorAll(FOCUSABLE)).filter((el) => (
    el.tabIndex >= 0 && !el.matches(':disabled') && isRendered(el)
  ))
  const scrollContainerCount = Array.from(document.querySelectorAll('*')).filter((node) => {
    if (node === document.body || node === document.documentElement || !isRendered(node)) return false
    const st = getComputedStyle(node)
    return st.overflow === 'auto' || st.overflow === 'scroll'
      || st.overflowY === 'auto' || st.overflowY === 'scroll'
      || st.overflowX === 'auto' || st.overflowX === 'scroll'
  }).length
  const el = document.activeElement
  const isBody = !el || el === document.body || el === document.documentElement
  const tabbableIndex = isBody ? -1 : tabbables.indexOf(el)
  return {
    isBody,
    elementId: isBody ? 0 : getElementId(el),
    tag: isBody ? 'body' : el.tagName.toLowerCase(),
    id: isBody ? '' : (el.id || ''),
    role: isBody ? '' : (el.getAttribute('role') || ''),
    href: isBody ? '' : (el.getAttribute('href') || ''),
    actionKey: isBody ? '' : (el.getAttribute('data-action-key') || ''),
    className: isBody ? '' : (typeof el.className === 'string' ? el.className : ''),
    type: isBody ? '' : (el.getAttribute('type') || ''),
    value: !isBody && 'value' in el && typeof el.value === 'string' ? el.value : '',
    text: isBody ? '' : ((el.textContent || '').trim().replace(/\\s+/g, ' ').slice(0, 120)),
    inDeflection: !isBody && Boolean(el.closest('main.deflection')),
    inAppeals: !isBody && Boolean(el.closest('section[aria-label="Open appeals"]')),
    inRecordRequests: !isBody && Boolean(el.closest('section[aria-label="Record requests"]')),
    inSeriousEvent: !isBody && Boolean(el.closest('.sebox')),
    inConfirmStep: !isBody && Boolean(el.closest('.confirmstep')),
    isConfirmStep: !isBody && el.classList.contains('confirmstep'),
    visibleAtFocus: !isBody && visibleAtFocus(el),
    hasFocusIndicator: !isBody && hasFocusIndicator(el),
    tabbableIndex,
    totalTabbables: tabbables.length,
    scrollContainerCount,
    tabbableHints: tabbables.map(selectorHint),
    selectorHint: selectorHint(el),
  }
})()`

async function inspectActive(session) {
  const snapshot = await evalValue(session, INSPECT_ACTIVE_EXPRESSION)
  if (!snapshot || typeof snapshot !== 'object') {
    throw new BrowserDiagnostic('Chromium returned no activeElement snapshot.')
  }
  return snapshot
}

async function tabUntil(
  session,
  matcher,
  { shift = false, maxTabs = 40, label = 'target control', requireIndicator = true, allowCurrent = false } = {},
) {
  const trace = []
  let prev = await inspectActive(session)
  if (allowCurrent && !prev.isBody && matcher(prev)) {
    trace.push(prev.selectorHint)
    if (!prev.visibleAtFocus) {
      throw new KeyboardReachFailure(
        'obscured-focus',
        `Focused control ${prev.selectorHint} is obscured while seeking ${label}.`,
        { step: 0, selectorHint: prev.selectorHint, trace },
      )
    }
    if (requireIndicator && !prev.hasFocusIndicator) {
      throw new KeyboardReachFailure(
        'missing-focus-indicator',
        `Focused control ${prev.selectorHint} lacks a visible focus indicator (${label}).`,
        { step: 0, selectorHint: prev.selectorHint, trace },
      )
    }
    return { steps: 0, element: prev, trace }
  }
  for (let step = 1; step <= maxTabs; step += 1) {
    await pressTab(session, { shift })
    await settleFrame(session)
    const curr = await inspectActive(session)
    trace.push(curr.selectorHint)
    if (
      !curr.isBody
      && !prev.isBody
      && (curr.totalTabbables > 1 || curr.tabbableIndex < 0)
      && curr.elementId > 0
      && curr.elementId === prev.elementId
    ) {
      throw new KeyboardReachFailure(
        'keyboard-trap',
        `Keyboard trap detected on ${curr.selectorHint} while seeking ${label}.`,
        { step, selectorHint: curr.selectorHint, trace },
      )
    }
    if (!curr.isBody && !curr.visibleAtFocus) {
      throw new KeyboardReachFailure(
        'obscured-focus',
        `Focused control ${curr.selectorHint} is obscured while seeking ${label}.`,
        { step, selectorHint: curr.selectorHint, trace },
      )
    }
    if (requireIndicator && !curr.isBody && !curr.hasFocusIndicator) {
      throw new KeyboardReachFailure(
        'missing-focus-indicator',
        `Focused control ${curr.selectorHint} lacks a visible focus indicator while seeking ${label}.`,
        { step, selectorHint: curr.selectorHint, trace },
      )
    }
    if (matcher(curr)) {
      return { steps: step, element: curr, trace }
    }
    prev = curr
  }
  throw new KeyboardReachFailure(
    'unreachable-control',
    `Could not reach ${label} via ${shift ? 'Shift+Tab' : 'Tab'} within ${maxTabs} steps.`,
    { maxTabs, trace },
  )
}

async function selectOptionByKeyboard(session, { allowedValues, typeAheadText, label }) {
  await pressArrowDown(session)
  await settleFrame(session)
  let current = await inspectActive(session)
  if (!current.value) {
    await pressArrowDown(session)
    await pressEnter(session)
    await settleFrame(session)
    current = await inspectActive(session)
  }
  if (!current.value && typeAheadText) {
    await pressEscape(session)
    await typeKeys(session, typeAheadText)
    await settleFrame(session)
    current = await inspectActive(session)
  }
  const accepted = Boolean(current.value) && (!allowedValues || allowedValues.includes(current.value))
  if (!accepted) {
    throw new KeyboardReachFailure(
      'select-keyboard-failed',
      `Keyboard selection on ${label} produced ${JSON.stringify(current.value)} instead of one of ${JSON.stringify(allowedValues || ['non-empty'])}.`,
      { value: current.value, allowedValues, selectorHint: current.selectorHint },
    )
  }
  return current.value
}

async function countRecordedPosts(session, url) {
  return await evalValue(
    session,
    `(window.__keyboardReach590?.getRequests?.() ?? []).filter((r) => r.method === 'POST' && r.url === ${JSON.stringify(url)}).length`,
  )
}

async function verify961Route(session, {
  panelName,
  holdMatcher,
  confirmStepSelector,
  expectedPostUrl,
  waitUntilSettled,
  commandTimeoutMs,
  openTimeoutMs = commandTimeoutMs,
}) {
  const beforeHold = await inspectActive(session)
  if (!holdMatcher(beforeHold) || !beforeHold.visibleAtFocus || !beforeHold.hasFocusIndicator) {
    throw new KeyboardReachFailure(
      'hold-control-not-focused',
      `${panelName}: hold button was not cleanly focused with visible indicator before Enter.`,
      { element: beforeHold.selectorHint },
    )
  }
  const postsBefore = await countRecordedPosts(session, expectedPostUrl)

  // Step 1: Enter (NO continuous hold) must open .confirmstep and focus it without firing a POST.
  await pressEnter(session)
  const openedAt = performance.now()
  let confirmStepOpen = false
  while (performance.now() - openedAt < openTimeoutMs) {
    await settleFrame(session)
    const state = await inspectActive(session)
    const exists = await evalValue(session, `Boolean(document.querySelector(${JSON.stringify(confirmStepSelector)}))`)
    if (exists && state.isConfirmStep && state.visibleAtFocus) {
      confirmStepOpen = true
      break
    }
    await delay(25)
  }
  if (!confirmStepOpen) {
    throw new KeyboardReachFailure(
      'missing-961-confirmstep',
      `${panelName}: pressing Enter on the hold button did not open and focus ${confirmStepSelector}.`,
      { panelName, confirmStepSelector },
    )
  }
  if ((await countRecordedPosts(session, expectedPostUrl)) !== postsBefore) {
    throw new KeyboardReachFailure(
      'premature-commit',
      `${panelName}: opening the #961 confirm step prematurely sent a POST request.`,
      { panelName, expectedPostUrl },
    )
  }

  // Step 2: Escape must cancel, commit nothing, and return focus cleanly to the hold button.
  await pressEscape(session)
  await pollCondition(
    session,
    `!document.querySelector(${JSON.stringify(confirmStepSelector)})`,
    { timeoutMs: commandTimeoutMs, timeoutMessage: `${panelName}: Escape did not dismiss .confirmstep.` },
  )
  await settleFrame(session)
  const afterEscape = await inspectActive(session)
  if (afterEscape.isBody) {
    throw new KeyboardReachFailure(
      'focus-dropped-to-body',
      `${panelName}: Escape dismissed .confirmstep and dropped focus to document.body.`,
      { panelName },
    )
  }
  if (!holdMatcher(afterEscape) || !afterEscape.visibleAtFocus) {
    throw new KeyboardReachFailure(
      'escape-focus-not-returned',
      `${panelName}: Escape did not return visible focus to the hold button (landed on ${afterEscape.selectorHint}).`,
      { panelName, landed: afterEscape.selectorHint },
    )
  }
  if ((await countRecordedPosts(session, expectedPostUrl)) !== postsBefore) {
    throw new KeyboardReachFailure(
      'premature-commit',
      `${panelName}: Escape cancel triggered a POST request.`,
      { panelName, expectedPostUrl },
    )
  }

  // Step 3: Re-open with Enter, Tab to Confirm, Tab to Cancel, press Enter on Cancel.
  await pressEnter(session)
  await pollCondition(
    session,
    `Boolean(document.querySelector(${JSON.stringify(confirmStepSelector)})) && document.activeElement?.classList?.contains('confirmstep')`,
    { timeoutMs: commandTimeoutMs, timeoutMessage: `${panelName}: re-opening .confirmstep failed.` },
  )
  const confirmDuringCancel = await tabUntil(
    session,
    (el) => el.inConfirmStep && el.tag === 'button' && el.text.startsWith('Confirm:'),
    { maxTabs: 4, label: `${panelName} Confirm button` },
  )
  if (confirmDuringCancel.steps !== 1) {
    throw new KeyboardReachFailure(
      'unexpected-tab-order',
      `${panelName}: expected 1 Tab from .confirmstep to Confirm button, took ${confirmDuringCancel.steps}.`,
      { panelName, steps: confirmDuringCancel.steps },
    )
  }
  const cancelBtn = await tabUntil(
    session,
    (el) => el.inConfirmStep && el.tag === 'button' && el.text === 'Cancel',
    { maxTabs: 4, label: `${panelName} Cancel button` },
  )
  if (cancelBtn.steps !== 1) {
    throw new KeyboardReachFailure(
      'unexpected-tab-order',
      `${panelName}: expected 1 Tab from Confirm to Cancel button, took ${cancelBtn.steps}.`,
      { panelName, steps: cancelBtn.steps },
    )
  }
  await pressEnter(session)
  await pollCondition(
    session,
    `!document.querySelector(${JSON.stringify(confirmStepSelector)})`,
    { timeoutMs: commandTimeoutMs, timeoutMessage: `${panelName}: Cancel button did not dismiss .confirmstep.` },
  )
  await settleFrame(session)
  const afterCancel = await inspectActive(session)
  if (afterCancel.isBody || !holdMatcher(afterCancel) || !afterCancel.visibleAtFocus) {
    throw new KeyboardReachFailure(
      afterCancel.isBody ? 'focus-dropped-to-body' : 'cancel-focus-not-returned',
      `${panelName}: Cancel button did not return visible focus to the hold button (landed on ${afterCancel.selectorHint}).`,
      { panelName, landed: afterCancel.selectorHint },
    )
  }
  if ((await countRecordedPosts(session, expectedPostUrl)) !== postsBefore) {
    throw new KeyboardReachFailure(
      'premature-commit',
      `${panelName}: Cancel button triggered a POST request.`,
      { panelName, expectedPostUrl },
    )
  }

  // Step 4: Re-open with Enter, Tab to Confirm, press Enter -> commits real fetch and preserves focus.
  await pressEnter(session)
  await pollCondition(
    session,
    `Boolean(document.querySelector(${JSON.stringify(confirmStepSelector)})) && document.activeElement?.classList?.contains('confirmstep')`,
    { timeoutMs: commandTimeoutMs, timeoutMessage: `${panelName}: second re-open of .confirmstep failed.` },
  )
  await tabUntil(
    session,
    (el) => el.inConfirmStep && el.tag === 'button' && el.text.startsWith('Confirm:'),
    { maxTabs: 4, label: `${panelName} Confirm button (commit)` },
  )
  await pressEnter(session)
  await waitUntilSettled()
  await settleFrame(session)

  const postsAfter = await countRecordedPosts(session, expectedPostUrl)
  if (postsAfter !== postsBefore + 1) {
    throw new KeyboardReachFailure(
      'commit-request-missing',
      `${panelName}: expected 1 POST to ${expectedPostUrl} after Confirm, observed ${postsAfter - postsBefore}.`,
      { panelName, expectedPostUrl, postsBefore, postsAfter },
    )
  }
  const afterCommit = await inspectActive(session)
  if (afterCommit.isBody) {
    throw new KeyboardReachFailure(
      'focus-dropped-to-body',
      `${panelName}: focus dropped to document.body after keyboard Confirm.`,
      { panelName },
    )
  }
  if (!afterCommit.visibleAtFocus) {
    throw new KeyboardReachFailure(
      'obscured-focus',
      `${panelName}: post-Confirm focus target ${afterCommit.selectorHint} is obscured.`,
      { panelName, landed: afterCommit.selectorHint },
    )
  }
  return {
    panel: panelName,
    escapeReturnedTo: afterEscape.selectorHint,
    cancelReturnedTo: afterCancel.selectorHint,
    postCommitFocus: afterCommit.selectorHint,
    postCount: postsAfter - postsBefore,
  }
}

// ── Journey 1: Member Report -> Receipt -> Contest -> Urgent Deflection ──────

async function runJourney1Member(directory, session, html, commandTimeoutMs) {
  const file = join(directory, 'journey-1-member.html')
  await loadDocument(session, file, html, 1280, commandTimeoutMs)
  await pollCondition(
    session,
    'window.__keyboardReach590?.ready === true && document.querySelector("#content") !== null && document.querySelector("#intake-emergency-heading") === null',
    { timeoutMs: commandTimeoutMs, timeoutMessage: 'Journey 1 member report page did not mount cleanly.' },
  )

  // Keyboard-only Tab to #content and type fictional report.
  const toContent = await tabUntil(session, (el) => el.id === 'content', {
    maxTabs: 15,
    label: 'member report textarea #content',
  })
  await typeKeys(session, FICTIONAL_REPORT_TEXT)
  await settleFrame(session)
  const typedContent = await inspectActive(session)
  if (typedContent.value !== FICTIONAL_REPORT_TEXT) {
    throw new KeyboardReachFailure(
      'typing-failed',
      `#content value mismatch after CDP keystrokes: ${JSON.stringify(typedContent.value)}`,
    )
  }

  // Tab to Submit button and press Enter.
  const toSubmit = await tabUntil(
    session,
    (el) => el.actionKey === 'report-submit',
    { maxTabs: 5, label: 'report submit button' },
  )
  await pressEnter(session)
  await pollCondition(
    session,
    'document.querySelector("a[href^=\\"/r/fictional-keyboard-reach-receipt-590\\"]") !== null && document.querySelector("#contest-why") !== null && document.activeElement?.id === "report-status"',
    { timeoutMs: commandTimeoutMs, timeoutMessage: 'Journey 1 receipt, contest form, and #report-status focus did not settle.' },
  )
  await settleFrame(session)

  const afterReport = await inspectActive(session)
  if (afterReport.isBody) {
    throw new KeyboardReachFailure(
      'focus-dropped-to-body',
      'Journey 1: focus dropped to document.body after submitting the report.',
    )
  }
  if (!afterReport.visibleAtFocus) {
    throw new KeyboardReachFailure(
      'obscured-focus',
      `Journey 1: post-submit focus target ${afterReport.selectorHint} is obscured.`,
    )
  }

  // Tab to #contest-why, type fictional contest text, Tab to submit, press Enter.
  const toContest = await tabUntil(
    session,
    (el) => el.id === 'contest-why',
    { maxTabs: 10, label: 'contest textarea #contest-why' },
  )
  await typeKeys(session, FICTIONAL_CONTEST_TEXT)
  await settleFrame(session)
  const typedContest = await inspectActive(session)
  if (typedContest.value !== FICTIONAL_CONTEST_TEXT) {
    throw new KeyboardReachFailure(
      'typing-failed',
      `#contest-why value mismatch after CDP keystrokes: ${JSON.stringify(typedContest.value)}`,
    )
  }

  const toContestSubmit = await tabUntil(
    session,
    (el) => el.actionKey.startsWith('appeal-submit:'),
    { maxTabs: 5, label: 'contest submit button' },
  )
  await pressEnter(session)

  // Urgent deflection must render, focus <h1>, seal deflection-rendered, and reach <a href="tel:911"> in 1 Tab.
  await pollCondition(
    session,
    'document.querySelector("main.deflection h1") !== null && document.activeElement === document.querySelector("main.deflection h1") && (window.__keyboardReach590?.getSummary?.().deflectionSeals ?? 0) >= 1',
    { timeoutMs: commandTimeoutMs, timeoutMessage: 'Journey 1 urgent deflection did not focus <h1> or confirm seal.' },
  )
  await settleFrame(session)
  const deflectionHeading = await inspectActive(session)
  if (!deflectionHeading.inDeflection || deflectionHeading.tag !== 'h1' || !deflectionHeading.visibleAtFocus) {
    throw new KeyboardReachFailure(
      'deflection-heading-not-focused',
      `Journey 1: expected visible focus on main.deflection h1, observed ${deflectionHeading.selectorHint}.`,
    )
  }

  // EXACTLY 1 Tab from deflection <h1> MUST reach <a href="tel:911">!
  await pressTab(session, { shift: false })
  await settleFrame(session)
  const tel911 = await inspectActive(session)
  if (!tel911.inDeflection || tel911.tag !== 'a' || tel911.href !== 'tel:911') {
    throw new KeyboardReachFailure(
      'deflection-911-not-one-tab',
      `Journey 1: expected 1 Tab from deflection <h1> to reach <a href="tel:911">, reached ${tel911.selectorHint}.`,
      { reached: tel911.selectorHint, href: tel911.href },
    )
  }
  if (!tel911.visibleAtFocus || !tel911.hasFocusIndicator) {
    throw new KeyboardReachFailure(
      'obscured-focus',
      'Journey 1: deflection <a href="tel:911"> lacks visible focus.',
    )
  }

  const summary = await evalValue(session, 'window.__keyboardReach590.getSummary()')
  if (summary.readErrors.length > 0) {
    throw new KeyboardReachFailure(
      'unexpected-fetch',
      `Journey 1 recorded unexpected fetch requests: ${summary.readErrors.join(', ')}`,
    )
  }
  return {
    tabsToContent: toContent.steps,
    tabsToSubmit: toSubmit.steps,
    postReportFocus: afterReport.selectorHint,
    tabsToContest: toContest.steps,
    tabsToContestSubmit: toContestSubmit.steps,
    deflectionHeadingFocus: deflectionHeading.selectorHint,
    oneTabToTel911: tel911.href === 'tel:911' && tel911.inDeflection,
    reportSubmissions: summary.reportSubmissions,
    deflectionSeals: summary.deflectionSeals,
    readErrors: summary.readErrors,
  }
}

// ── Journey 2: Console Sign-In -> #961 Accessible Routes via Keyboard ONLY ───

async function runJourney2Console(directory, session, html, commandTimeoutMs) {
  const file = join(directory, 'journey-2-console.html')
  await loadDocument(session, file, html, 1280, commandTimeoutMs)
  await pollCondition(
    session,
    'window.__keyboardReach590?.ready === true && document.querySelector("#op-handle") !== null',
    { timeoutMs: commandTimeoutMs, timeoutMessage: 'Journey 2 signed-out console sign-in form did not mount.' },
  )
  await settleFrame(session)

  const ids = await evalValue(session, 'window.__keyboardReach590.ids')

  // Keyboard-only Sign-In (allowCurrent supports both pre-#3809 Tab reach and post-#3809 autofocus).
  await tabUntil(session, (el) => el.id === 'op-handle', {
    maxTabs: 15,
    label: 'operator handle input #op-handle',
    allowCurrent: true,
  })
  await typeKeys(session, ids.operatorHandle)
  await tabUntil(session, (el) => el.id === 'op-password', {
    maxTabs: 5,
    label: 'operator password input #op-password',
  })
  await typeKeys(session, ids.operatorPassword)
  await tabUntil(
    session,
    (el) => el.tag === 'button' && el.type === 'submit' && el.text.includes('Sign in'),
    { maxTabs: 5, label: 'Sign in submit button' },
  )
  await pressEnter(session)

  // Wait for all signed-in panels (including Dispatch and FreezeSwitch) to settle before Tab traversal.
  await pollCondition(
    session,
    'document.querySelector(".signin form") === null'
    + ' && document.querySelector("#assign-card") !== null'
    + ' && document.querySelector(".freezebox button") !== null'
    + ' && document.querySelector("section[aria-label=\\"Open appeals\\"] select") !== null'
    + ' && document.querySelector("section[aria-label=\\"Record requests\\"] select") !== null'
    + ' && Array.from(document.querySelectorAll(".sebox button")).some((b) => (b.textContent || "").includes("Activate serious-event mode"))',
    { timeoutMs: commandTimeoutMs, timeoutMessage: 'Journey 2 signed-in console panels did not render.' },
  )

  // 2A. Appeals: select outcome -> type reason -> Tab to hold -> #961 Enter -> Escape -> Cancel -> Confirm.
  const appealOutcomeId = `appeal-outcome-${ids.appealId}`
  const appealReasonId = `appeal-answer-reason-${ids.appealId}`
  const appealHoldId = `appeal-answer-act-${ids.appealId}`
  const appealPostUrl = `/api/console/appeals/${encodeURIComponent(ids.appealId)}/answer`

  await tabUntil(session, (el) => el.id === appealOutcomeId, {
    maxTabs: 30,
    label: 'Appeals outcome select',
  })
  const selectedOutcome = await selectOptionByKeyboard(session, {
    allowedValues: ['covered', 'should_have_been'],
    typeAheadText: 'co',
    label: 'Appeals outcome select',
  })
  await tabUntil(session, (el) => el.id === appealReasonId, {
    maxTabs: 5,
    label: 'Appeals reason input',
  })
  await typeKeys(session, FICTIONAL_APPEAL_REASON)
  await tabUntil(session, (el) => el.id === appealHoldId, {
    maxTabs: 5,
    label: 'Appeals hold button',
  })
  const appealsResult = await verify961Route(session, {
    panelName: 'Appeals',
    holdMatcher: (el) => el.id === appealHoldId,
    confirmStepSelector: 'section[aria-label="Open appeals"] .confirmstep',
    expectedPostUrl: appealPostUrl,
    commandTimeoutMs,
    waitUntilSettled: () => pollCondition(
      session,
      'document.querySelector("section[aria-label=\\"Open appeals\\"] .esccalm") !== null'
      + ' && document.activeElement !== document.body',
      { timeoutMs: commandTimeoutMs, timeoutMessage: 'Appeals did not settle with preserved focus after Confirm.' },
    ),
  })

  // 2B. RecordRequests: Shift+Tab back to RecordRequests -> select answer class -> Tab to hold -> #961 route.
  const recordHoldId = `answer-${ids.recordRequestId}`
  const recordPostUrl = `/api/console/record-requests/${ids.recordRequestId}/answer`

  await tabUntil(
    session,
    (el) => el.inRecordRequests && el.tag === 'select',
    { shift: true, maxTabs: 20, label: 'RecordRequests answer select (via Shift+Tab)' },
  )
  const selectedRecordClass = await selectOptionByKeyboard(session, {
    allowedValues: ['proofing_needed', 'answered_after_proof'],
    typeAheadText: 'p',
    label: 'RecordRequests answer select',
  })
  await tabUntil(session, (el) => el.id === recordHoldId, {
    maxTabs: 5,
    label: 'RecordRequests hold button',
  })
  const recordRequestsResult = await verify961Route(session, {
    panelName: 'RecordRequests',
    holdMatcher: (el) => el.id === recordHoldId,
    confirmStepSelector: 'section[aria-label="Record requests"] .confirmstep',
    expectedPostUrl: recordPostUrl,
    commandTimeoutMs,
    waitUntilSettled: () => pollCondition(
      session,
      '(document.querySelector("section[aria-label=\\"Record requests\\"]")?.textContent || "").includes("No record requests.")'
      + ' && document.activeElement !== document.body',
      { timeoutMs: commandTimeoutMs, timeoutMessage: 'RecordRequests did not settle with preserved focus after Confirm.' },
    ),
  })

  // 2C. SeriousEvent: forward Tab to Activate toggle -> Enter -> Tab to reason textarea -> type -> Tab to hold -> #961 route.
  const seriousEventPostUrl = '/api/console/send-posture/serious-event/activate'
  await tabUntil(
    session,
    (el) => el.inSeriousEvent && el.tag === 'button' && el.text.includes('Activate serious-event mode'),
    { maxTabs: 25, label: 'SeriousEvent activate toggle button' },
  )
  await pressEnter(session)
  await pollCondition(
    session,
    'document.querySelector(".sebox .seform textarea") !== null',
    { timeoutMs: commandTimeoutMs, timeoutMessage: 'SeriousEvent activate form did not open.' },
  )
  await settleFrame(session)
  await tabUntil(
    session,
    (el) => el.inSeriousEvent && el.tag === 'textarea',
    { maxTabs: 25, label: 'SeriousEvent reason textarea', allowCurrent: true },
  )
  await typeKeys(session, FICTIONAL_SERIOUS_EVENT_REASON)
  await tabUntil(
    session,
    (el) => el.inSeriousEvent && el.tag === 'button' && el.className.includes('signhold'),
    { maxTabs: 10, label: 'SeriousEvent hold button' },
  )
  const seriousEventResult = await verify961Route(session, {
    panelName: 'SeriousEvent',
    holdMatcher: (el) => el.inSeriousEvent && el.tag === 'button' && el.className.includes('signhold'),
    confirmStepSelector: '.sebox .seform .confirmstep',
    expectedPostUrl: seriousEventPostUrl,
    commandTimeoutMs,
    waitUntilSettled: () => pollCondition(
      session,
      '(document.querySelector(".sebox")?.textContent || "").includes("Serious-event mode activated campus-wide.")'
      + ' && document.querySelector(".sebox .seform") === null'
      + ' && document.activeElement !== document.body',
      { timeoutMs: commandTimeoutMs, timeoutMessage: 'SeriousEvent did not settle with preserved focus after Confirm.' },
    ),
  })

  const summary = await evalValue(session, 'window.__keyboardReach590.getSummary()')
  if (summary.readErrors.length > 0) {
    throw new KeyboardReachFailure(
      'unexpected-fetch',
      `Journey 2 recorded unexpected fetch requests: ${summary.readErrors.join(', ')}`,
    )
  }
  return {
    signedIn: summary.signedIn,
    appeals: { ...appealsResult, selectedOutcome, answered: summary.appealAnswered },
    recordRequests: { ...recordRequestsResult, selectedRecordClass, answered: summary.recordRequestAnswered },
    seriousEvent: { ...seriousEventResult, active: summary.seriousEventActive },
    readErrors: summary.readErrors,
  }
}

// ── Journey 3: Server-Rendered HTML Member Doors Tab / Shift+Tab Traversal ───

async function assertBoundaryEscapeToChrome(
  session,
  { name, width, shift, maxPresses, startElementId, allowSingleSelfWrap },
) {
  const direction = shift ? 'reverse' : 'forward'
  let prevElementId = startElementId
  let lastFocused = null
  for (let attempt = 1; attempt <= maxPresses; attempt += 1) {
    await pressTab(session, { shift })
    await settleFrame(session)
    const curr = await inspectActive(session)
    if (curr.isBody) {
      return
    }
    lastFocused = curr
    if (!curr.visibleAtFocus) {
      throw new KeyboardReachFailure(
        'obscured-focus',
        `${name} at ${width}px: focused control ${curr.selectorHint} is obscured while leaving document (${direction}).`,
        { surface: name, width, direction, selectorHint: curr.selectorHint },
      )
    }
    if (!curr.hasFocusIndicator) {
      throw new KeyboardReachFailure(
        'missing-focus-indicator',
        `${name} at ${width}px: focused control ${curr.selectorHint} lacks visible focus indicator while leaving document (${direction}).`,
        { surface: name, width, direction, selectorHint: curr.selectorHint },
      )
    }
    if (!allowSingleSelfWrap && curr.elementId > 0 && curr.elementId === prevElementId) {
      throw new KeyboardReachFailure(
        'keyboard-trap',
        `${name} at ${width}px: ${shift ? 'Shift+Tab' : 'forward Tab'} trapped on boundary control ${curr.selectorHint}.`,
        { surface: name, width, direction, selectorHint: curr.selectorHint },
      )
    }
    prevElementId = curr.elementId
  }
  const hint = lastFocused ? lastFocused.selectorHint : 'unknown'
  throw new KeyboardReachFailure(
    'keyboard-trap',
    `${name} at ${width}px: ${shift ? 'Shift+Tab' : 'forward Tab'} looped without exiting to browser chrome (stopped on ${hint}).`,
    { surface: name, width, direction, selectorHint: hint },
  )
}

async function traverseServerPageKeyboard(session, name, width) {
  const initial = await inspectActive(session)
  const expectedCount = initial.totalTabbables
  const expectedHints = initial.tabbableHints
  const scrollContainerCount = initial.scrollContainerCount || 0
  if (expectedCount === 0) {
    // Read-only notice/status page with zero focusable controls: Tab and Shift+Tab MUST stay unblocked on document.body.
    await pressTab(session, { shift: false })
    await settleFrame(session)
    const afterTab = await inspectActive(session)
    await pressTab(session, { shift: true })
    await settleFrame(session)
    const afterShiftTab = await inspectActive(session)
    if (!afterTab.isBody || !afterShiftTab.isBody) {
      const trapped = !afterTab.isBody ? afterTab : afterShiftTab
      const direction = !afterTab.isBody ? 'forward' : 'reverse'
      throw new KeyboardReachFailure(
        'keyboard-trap',
        `${name} at ${width}px: read-only page trapped ${direction} keyboard focus on ${trapped.selectorHint}.`,
        { surface: name, width, direction, selectorHint: trapped.selectorHint },
      )
    }
    return {
      surface: name,
      width,
      tabbableCount: 0,
      forwardReached: [],
      reverseReached: [],
      readonlyUnblocked: true,
    }
  }

  const pageStopUpperBound = expectedCount + scrollContainerCount
  const maxSteps = Math.max(20, pageStopUpperBound * 2 + 8)

  // Forward pass: real CDP Tab must reach every 0..expectedCount-1 tabbable control with visible focus and ZERO traps.
  // Non-tabbable focus stops (tabbableIndex === -1, e.g. Chromium KeyboardFocusableScrollers) are checked for
  // visible focus & trap loops by DOM identity without being counted toward expectedCount.
  const forwardIndices = []
  const forwardHints = []
  const forwardNonTabbableIds = new Set()
  let prevElementId = 0
  for (let step = 1; step <= maxSteps && forwardIndices.length < expectedCount; step += 1) {
    await pressTab(session, { shift: false })
    await settleFrame(session)
    const curr = await inspectActive(session)
    if (curr.isBody) {
      prevElementId = 0
      continue
    }
    if ((expectedCount > 1 || curr.tabbableIndex < 0) && curr.elementId > 0 && curr.elementId === prevElementId) {
      throw new KeyboardReachFailure(
        'keyboard-trap',
        `${name} at ${width}px: forward Tab trapped on ${curr.selectorHint}.`,
        { surface: name, width, direction: 'forward', selectorHint: curr.selectorHint },
      )
    }
    if (!curr.visibleAtFocus) {
      throw new KeyboardReachFailure(
        'obscured-focus',
        `${name} at ${width}px: focused control ${curr.selectorHint} is obscured on forward Tab.`,
        { surface: name, width, direction: 'forward', selectorHint: curr.selectorHint },
      )
    }
    if (!curr.hasFocusIndicator) {
      throw new KeyboardReachFailure(
        'missing-focus-indicator',
        `${name} at ${width}px: focused control ${curr.selectorHint} lacks visible focus indicator on forward Tab.`,
        { surface: name, width, direction: 'forward', selectorHint: curr.selectorHint },
      )
    }
    if (curr.tabbableIndex >= 0) {
      if (forwardIndices.includes(curr.tabbableIndex)) {
        throw new KeyboardReachFailure(
          'keyboard-trap',
          `${name} at ${width}px: forward Tab looped back to ${curr.selectorHint} before reaching all ${expectedCount} controls.`,
          { surface: name, width, direction: 'forward', reached: forwardHints, expected: expectedHints },
        )
      }
      forwardIndices.push(curr.tabbableIndex)
      forwardHints.push(curr.selectorHint)
    } else {
      if (forwardNonTabbableIds.has(curr.elementId)) {
        throw new KeyboardReachFailure(
          'keyboard-trap',
          `${name} at ${width}px: forward Tab looped back to non-tabbable element ${curr.selectorHint} before reaching all ${expectedCount} controls.`,
          { surface: name, width, direction: 'forward', selectorHint: curr.selectorHint, reached: forwardHints, expected: expectedHints },
        )
      }
      forwardNonTabbableIds.add(curr.elementId)
    }
    prevElementId = curr.elementId
  }

  if (forwardIndices.length !== expectedCount) {
    throw new KeyboardReachFailure(
      'unreachable-control',
      `${name} at ${width}px: forward Tab reached ${forwardIndices.length}/${expectedCount} controls.`,
      { surface: name, width, reached: forwardHints, expected: expectedHints },
    )
  }

  // Forward boundary escape: pressing Tab after the last control MUST eventually exit to browser chrome (BODY),
  // allowing at most one full Chrome (--headless=new) wrap pass while catching boundary traps and 2-control wrap loops.
  const forwardEscapeBudget = Math.max(pageStopUpperBound, forwardIndices.length + forwardNonTabbableIds.size) + 2
  await assertBoundaryEscapeToChrome(session, {
    name,
    width,
    shift: false,
    maxPresses: forwardEscapeBudget,
    startElementId: prevElementId,
    allowSingleSelfWrap: expectedCount === 1 && forwardNonTabbableIds.size === 0,
  })

  // Reverse pass starting cleanly from document.body: must reach every 0..expectedCount-1 control with visible focus.
  const reverseIndices = []
  const reverseHints = []
  const reverseNonTabbableIds = new Set()
  prevElementId = 0
  for (let step = 1; step <= maxSteps && reverseIndices.length < expectedCount; step += 1) {
    await pressTab(session, { shift: true })
    await settleFrame(session)
    const curr = await inspectActive(session)
    if (curr.isBody) {
      prevElementId = 0
      continue
    }
    if ((expectedCount > 1 || curr.tabbableIndex < 0) && curr.elementId > 0 && curr.elementId === prevElementId) {
      throw new KeyboardReachFailure(
        'keyboard-trap',
        `${name} at ${width}px: Shift+Tab trapped on ${curr.selectorHint}.`,
        { surface: name, width, direction: 'reverse', selectorHint: curr.selectorHint },
      )
    }
    if (!curr.visibleAtFocus) {
      throw new KeyboardReachFailure(
        'obscured-focus',
        `${name} at ${width}px: focused control ${curr.selectorHint} is obscured on Shift+Tab.`,
        { surface: name, width, direction: 'reverse', selectorHint: curr.selectorHint },
      )
    }
    if (!curr.hasFocusIndicator) {
      throw new KeyboardReachFailure(
        'missing-focus-indicator',
        `${name} at ${width}px: focused control ${curr.selectorHint} lacks visible focus indicator on Shift+Tab.`,
        { surface: name, width, direction: 'reverse', selectorHint: curr.selectorHint },
      )
    }
    if (curr.tabbableIndex >= 0) {
      if (reverseIndices.includes(curr.tabbableIndex)) {
        throw new KeyboardReachFailure(
          'keyboard-trap',
          `${name} at ${width}px: Shift+Tab looped back to ${curr.selectorHint} before reaching all ${expectedCount} controls.`,
          { surface: name, width, direction: 'reverse', reached: reverseHints, expected: expectedHints },
        )
      }
      reverseIndices.push(curr.tabbableIndex)
      reverseHints.push(curr.selectorHint)
    } else {
      if (reverseNonTabbableIds.has(curr.elementId)) {
        throw new KeyboardReachFailure(
          'keyboard-trap',
          `${name} at ${width}px: Shift+Tab looped back to non-tabbable element ${curr.selectorHint} before reaching all ${expectedCount} controls.`,
          { surface: name, width, direction: 'reverse', selectorHint: curr.selectorHint, reached: reverseHints, expected: expectedHints },
        )
      }
      reverseNonTabbableIds.add(curr.elementId)
    }
    prevElementId = curr.elementId
  }

  if (reverseIndices.length !== expectedCount) {
    throw new KeyboardReachFailure(
      'unreachable-control',
      `${name} at ${width}px: Shift+Tab reached ${reverseIndices.length}/${expectedCount} controls.`,
      { surface: name, width, reached: reverseHints, expected: expectedHints },
    )
  }

  // Reverse boundary escape: pressing Shift+Tab after the first control MUST exit to browser chrome (BODY).
  const reverseEscapeBudget = Math.max(pageStopUpperBound, reverseIndices.length + reverseNonTabbableIds.size) + 2
  await assertBoundaryEscapeToChrome(session, {
    name,
    width,
    shift: true,
    maxPresses: reverseEscapeBudget,
    startElementId: prevElementId,
    allowSingleSelfWrap: expectedCount === 1 && reverseNonTabbableIds.size === 0,
  })

  return {
    surface: name,
    width,
    tabbableCount: expectedCount,
    forwardReached: forwardHints,
    reverseReached: reverseHints,
  }
}

// ── Negative-Control Probes (prove the driver catches real defects RED) ──────

async function runNegativeControlProbes(directory, session, commandTimeoutMs) {
  // 1. Keyboard trap HTML (middle, 1-control, last-forward, first-reverse, read-only, 2-control wrap loop)
  // must all fail with 'keyboard-trap'.
  const trapProbes = [
    ['keyboardTrap', 'neg-trap.html', 'negative-control-keyboard-trap'],
    ['singleControlTrap', 'neg-single-trap.html', 'negative-control-single-trap'],
    ['lastElementForwardTrap', 'neg-last-forward-trap.html', 'negative-control-last-forward-trap'],
    ['firstElementReverseTrap', 'neg-first-reverse-trap.html', 'negative-control-first-reverse-trap'],
    ['readonlyTrap', 'neg-readonly-trap.html', 'negative-control-readonly-trap'],
    ['twoControlWrapLoop', 'neg-wrap-loop.html', 'negative-control-wrap-loop'],
  ]
  const trapCodes = {}
  for (const [key, filename, label] of trapProbes) {
    let code = null
    try {
      await loadDocument(session, join(directory, filename), NEGATIVE_CONTROL_HTML[key], 1280, commandTimeoutMs)
      await traverseServerPageKeyboard(session, label, 1280)
    } catch (error) {
      if (error instanceof KeyboardReachFailure) code = error.code
      else throw error
    }
    if (code !== 'keyboard-trap') {
      throw new Error(`Negative control ${key} failed: expected keyboard-trap, observed ${JSON.stringify(code)}.`)
    }
    trapCodes[key] = code
  }

  // 1b. Transparent outline (P1-2) and scroller hiding broken tail button (P1-1 Witness 1)
  // must fail with 'missing-focus-indicator', while 2 valid scrollers + 3 buttons (P1-1 Witness 2) must pass.
  const indicatorProbes = [
    ['transparentOutline', 'neg-transparent-outline.html', 'negative-control-transparent-outline'],
    ['scrollerBrokenTail', 'neg-scroller-broken-tail.html', 'negative-control-scroller-broken-tail'],
  ]
  const indicatorCodes = {}
  for (const [key, filename, label] of indicatorProbes) {
    let code = null
    try {
      await loadDocument(session, join(directory, filename), NEGATIVE_CONTROL_HTML[key], 1280, commandTimeoutMs)
      await traverseServerPageKeyboard(session, label, 1280)
    } catch (error) {
      if (error instanceof KeyboardReachFailure) code = error.code
      else throw error
    }
    if (code !== 'missing-focus-indicator') {
      throw new Error(`Negative control ${key} failed: expected missing-focus-indicator, observed ${JSON.stringify(code)}.`)
    }
    indicatorCodes[key] = code
  }

  await loadDocument(session, join(directory, 'pos-two-valid-scrollers.html'), NEGATIVE_CONTROL_HTML.twoValidScrollers, 1280, commandTimeoutMs)
  const validScrollersRow = await traverseServerPageKeyboard(session, 'positive-control-two-valid-scrollers', 1280)
  if (
    validScrollersRow.tabbableCount !== 3
    || validScrollersRow.forwardReached.join(',') !== 'button#b0,button#b1,button#b2'
    || validScrollersRow.reverseReached.join(',') !== 'button#b2,button#b1,button#b0'
  ) {
    throw new Error(`Positive control twoValidScrollers returned unexpected traversal: ${JSON.stringify(validScrollersRow)}.`)
  }

  // 2. Focus loss to document.body HTML must fail with 'focus-dropped-to-body'.
  let focusLossCode = null
  try {
    await loadDocument(session, join(directory, 'neg-focus-loss.html'), NEGATIVE_CONTROL_HTML.focusLossToBody, 1280, commandTimeoutMs)
    await tabUntil(session, (el) => el.id === 'vanish-control', {
      maxTabs: 5,
      label: 'negative control vanish button',
    })
    await pressEnter(session)
    await pollCondition(
      session,
      '(document.getElementById("status-area")?.textContent || "").includes("Submitted")',
      { timeoutMs: commandTimeoutMs, timeoutMessage: 'Negative control focus-loss button did not submit.' },
    )
    await settleFrame(session)
    const after = await inspectActive(session)
    if (after.isBody) {
      throw new KeyboardReachFailure('focus-dropped-to-body', 'Focus dropped to document.body after control vanished.')
    }
  } catch (error) {
    if (error instanceof KeyboardReachFailure) focusLossCode = error.code
    else throw error
  }
  if (focusLossCode !== 'focus-dropped-to-body') {
    throw new Error(`Negative control failed: expected focus-dropped-to-body, observed ${JSON.stringify(focusLossCode)}.`)
  }

  // 3. Missing #961 accessible confirmstep HTML must fail with 'missing-961-confirmstep'.
  let missing961Code = null
  try {
    await loadDocument(session, join(directory, 'neg-missing-961.html'), NEGATIVE_CONTROL_HTML.missing961Route, 1280, commandTimeoutMs)
    await tabUntil(session, (el) => el.id === 'hold-only-action', {
      maxTabs: 5,
      label: 'negative control hold-only button',
    })
    await verify961Route(session, {
      panelName: 'NegativeControl',
      holdMatcher: (el) => el.id === 'hold-only-action',
      confirmStepSelector: '.confirmstep',
      expectedPostUrl: '/api/console/fictional-missing-961',
      commandTimeoutMs,
      openTimeoutMs: Math.min(1000, commandTimeoutMs),
      waitUntilSettled: async () => {},
    })
  } catch (error) {
    if (error instanceof KeyboardReachFailure) missing961Code = error.code
    else throw error
  }
  if (missing961Code !== 'missing-961-confirmstep') {
    throw new Error(`Negative control failed: expected missing-961-confirmstep, observed ${JSON.stringify(missing961Code)}.`)
  }

  return {
    keyboardTrapCaught: true,
    singleControlTrapCaught: true,
    lastElementForwardTrapCaught: true,
    firstElementReverseTrapCaught: true,
    readonlyTrapCaught: true,
    twoControlWrapLoopCaught: true,
    transparentOutlineCaught: true,
    scrollerBrokenTailCaught: true,
    twoValidScrollersPassed: true,
    focusLossCaught: true,
    missing961Caught: true,
    codes: {
      keyboardTrap: trapCodes.keyboardTrap,
      singleControlTrap: trapCodes.singleControlTrap,
      lastElementForwardTrap: trapCodes.lastElementForwardTrap,
      firstElementReverseTrap: trapCodes.firstElementReverseTrap,
      readonlyTrap: trapCodes.readonlyTrap,
      twoControlWrapLoop: trapCodes.twoControlWrapLoop,
      transparentOutline: indicatorCodes.transparentOutline,
      scrollerBrokenTail: indicatorCodes.scrollerBrokenTail,
      focusLoss: focusLossCode,
      missing961: missing961Code,
    },
  }
}

// ── Top-Level Driver Entrypoints ─────────────────────────────────────────────

export async function auditSpaKeyboardReach(env = process.env) {
  const commandDeadline = parsePositiveMs(env, commandDeadlineVariable, DEFAULT_SPA_COMMAND_DEADLINE_MS)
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
  const [template, { code, css }] = await Promise.all([
    readFile(new URL('../index.html', import.meta.url), 'utf8'),
    bundleKeyboardFixture(),
  ])
  const memberHtml = renderKeyboardReachHtml(template, code, css, '/')
  const consoleHtml = renderKeyboardReachHtml(template, code, css, '/console')
  return await withChromium(browser.command, async (directory, session) => {
    const journey1 = await runJourney1Member(directory, session, memberHtml, commandDeadline.limitMs)
    const journey2 = await runJourney2Console(directory, session, consoleHtml, commandDeadline.limitMs)
    const negativeControls = await runNegativeControlProbes(directory, session, commandDeadline.limitMs)
    return {
      version: browser.version,
      journey1,
      journey2,
      negativeControls,
    }
  }, { commandTimeoutMs: commandDeadline.limitMs })
}

export async function auditServerKeyboardReach(pages, env = process.env, widths = [1280, 320]) {
  if (pages === null || typeof pages !== 'object' || Array.isArray(pages)) {
    throw new Error('Server page input must be a JSON object.')
  }
  const commandDeadline = parsePositiveMs(env, commandDeadlineVariable, DEFAULT_COMMAND_DEADLINE_MS)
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
  const names = Object.keys(pages)
  const rows = []
  const failures = []
  await withChromium(browser.command, async (directory, session) => {
    let pageCounter = 0
    for (const [name, html] of Object.entries(pages)) {
      const sha256 = createHash('sha256').update(Buffer.from(String(html), 'utf8')).digest('hex')
      for (const width of widths) {
        const file = join(directory, `server-${pageCounter++}.html`)
        await loadDocument(session, file, String(html), width, commandDeadline.limitMs)
        try {
          const row = await traverseServerPageKeyboard(session, name, width)
          rows.push({ ...row, sha256 })
        } catch (error) {
          if (error instanceof KeyboardReachFailure) {
            failures.push({
              surface: name,
              width,
              code: error.code,
              message: error.message,
              meta: error.meta,
            })
          } else {
            throw error
          }
        }
      }
    }
  }, { commandTimeoutMs: commandDeadline.limitMs })
  return { version: browser.version, pages: names, rows, failures }
}

export async function probeNegativeControls(env = process.env) {
  const commandDeadline = parsePositiveMs(env, commandDeadlineVariable, DEFAULT_COMMAND_DEADLINE_MS)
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
  const negativeControls = await withChromium(
    browser.command,
    (directory, session) => runNegativeControlProbes(directory, session, commandDeadline.limitMs),
    { commandTimeoutMs: commandDeadline.limitMs },
  )
  return { version: browser.version, negativeControls }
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
  const mode = process.argv[2]
  if (mode === '--browser-document') {
    const initialPath = process.argv[3] || '/'
    process.stdout.write(await compileKeyboardReachDocument(initialPath))
  } else if (mode === '--spa') {
    try {
      process.stdout.write(JSON.stringify(await auditSpaKeyboardReach()))
    } catch (error) {
      process.stderr.write(`${error instanceof Error ? error.message : String(error)}\n`)
      process.exitCode = 1
    }
  } else if (mode === '--server') {
    process.stdin.setEncoding('utf8')
    let input = ''
    for await (const chunk of process.stdin) input += chunk
    try {
      const report = await auditServerKeyboardReach(JSON.parse(input))
      process.stdout.write(JSON.stringify(report))
      if (Array.isArray(report.failures) && report.failures.length > 0) {
        process.exitCode = 1
      }
    } catch (error) {
      process.stderr.write(`${error instanceof Error ? error.message : String(error)}\n`)
      process.exitCode = 1
    }
  } else if (mode === '--probe-negative-controls') {
    try {
      process.stdout.write(JSON.stringify(await probeNegativeControls()))
    } catch (error) {
      process.stderr.write(`${error instanceof Error ? error.message : String(error)}\n`)
      process.exitCode = 1
    }
  } else {
    process.stderr.write('Usage: keyboard_reach_590.chromium.mjs --spa | --server | --probe-negative-controls | --browser-document [path]\n')
    process.exitCode = 2
  }
}
