// @vitest-environment node
import { afterEach, expect, it, vi } from 'vitest'
import { withCdpPage } from './HoldLegibility.browser.mjs'

const { spawn, remove } = vi.hoisted(() => ({ spawn: vi.fn(), remove: vi.fn() }))
vi.mock('node:child_process', () => ({ spawn, execFile: vi.fn() }))
vi.mock('node:fs', () => ({ mkdtempSync: () => 'owned', rmSync: remove }))
vi.mock('../a11y.chromium.mjs', () => ({ chromiumPlatformArguments: () => [] }))

afterEach(() => {
  vi.restoreAllMocks()
  vi.clearAllMocks()
})

// No OS children, profile enumeration or real signals. An empty close reply is
// different from an invalid packet, even if the child also exits successfully.
it.each([
  ['number', '42\0', 0, 'Invalid CDP frame'],
  ['boolean', 'false\0', 0, 'Invalid CDP frame'],
  ['array', '[]\0', 0, 'Invalid CDP frame'],
  ['string', '"ok"\0', 0, 'Invalid CDP frame'],
  ['null', 'null\0', 0, 'Invalid CDP frame'],
  ['partial', '{"id":', 0, 'Truncated CDP frame'],
  ['refused', 'refused', 0, 'close refused'],
  ['bad exit', '', 9, 'Chromium stopped with 9'],
  ['no reply', '', 0, ''],
  ['other command', '', 0, 'CDP pipe closed before reply'],
] as const)('%s at EOF', async (mode, frame, code, error) => {
  const { EventEmitter } = await vi.importActual<{
    EventEmitter: new () => { emit(event: string, ...args: unknown[]): boolean }
  }>('node:events')
  const host = (globalThis as unknown as { process: { kill(pid: number): boolean } }).process
  const signal = vi.spyOn(host, 'kill').mockImplementation(() => { throw new Error('unexpected signal') })
  const child = new EventEmitter()
  const rx = new EventEmitter()
  const stderr = Object.assign(new EventEmitter(), { resume: vi.fn() })
  const tx = Object.assign(new EventEmitter(), {
    writable: true, end: vi.fn(),
    write(data: Uint8Array) {
      const { id, method } = JSON.parse(new TextDecoder().decode(data).slice(0, -1))
      const last = method === (mode === 'other command' ? 'Network.enable' : 'Browser.close')
      const result = { targetInfos: [{ type: 'page', targetId: 'p' }], sessionId: 'session' }
      const response = !last ? JSON.stringify({ id, result }) + '\0'
        : frame === 'refused' ? JSON.stringify({ id, error: { message: 'close refused' } }) + '\0' : frame
      queueMicrotask(() => {
        if (response) rx.emit('data', new TextEncoder().encode(response))
        if (!last) return
        rx.emit('end')
        rx.emit('close')
        Object.assign(child, { exitCode: code })
        child.emit('exit', code, null)
        stderr.emit('close')
        tx.emit('close')
        child.emit('close', code, null)
      })
      return true
    },
  })
  spawn.mockReturnValueOnce(Object.assign(child, {
    spawnfile: 'fictional', pid: 12345, exitCode: null, signalCode: null, stderr, kill: vi.fn(), stdio: [null, null, stderr, tx, rx],
  }))
  queueMicrotask(() => child.emit('spawn'))
  const body = vi.fn(async () => 17)
  const outcome = withCdpPage('fictional', body)
  if (error) await expect(outcome).rejects.toThrow(error)
  else await expect(outcome).resolves.toBe(17)
  expect(body).toHaveBeenCalledTimes(mode === 'other command' ? 0 : 1)
  expect(signal).not.toHaveBeenCalled()
  expect(remove).toHaveBeenCalledExactlyOnceWith('owned', { recursive: true, force: true })
})

it('keeps a synchronous spawn error ahead of a cleanup failure', async () => {
  const primary = new Error('spawn failed')
  const cleanup = new Error('remove failed')
  spawn.mockImplementationOnce(() => { throw primary })
  remove.mockImplementationOnce(() => { throw cleanup })
  await expect(withCdpPage('fictional', async () => 17)).rejects.toMatchObject({
    cause: primary, errors: [primary, cleanup],
  })
  expect(remove).toHaveBeenCalledExactlyOnceWith('owned', { recursive: true, force: true })
})

/** A browser that answers every command, the close too, and ends only when the test calls `ends`. */
async function openBrowser() {
  const { EventEmitter } = await vi.importActual<{
    EventEmitter: new () => { emit(event: string, ...args: unknown[]): boolean }
  }>('node:events')
  const child = new EventEmitter()
  const rx = new EventEmitter()
  const stderr = Object.assign(new EventEmitter(), { resume: vi.fn() })
  const seen = { closeAsked: false }
  const tx = Object.assign(new EventEmitter(), {
    writable: true, end: vi.fn(),
    write(data: Uint8Array) {
      const { id, method } = JSON.parse(new TextDecoder().decode(data).slice(0, -1))
      seen.closeAsked ||= method === 'Browser.close'
      const result = { targetInfos: [{ type: 'page', targetId: 'p' }], sessionId: 'session' }
      queueMicrotask(() => rx.emit('data', new TextEncoder().encode(JSON.stringify({ id, result }) + '\0')))
      return true
    },
  })
  const ends = (exitCode: number | null, signalCode: string | null) => {
    Object.assign(child, { exitCode, signalCode })
    child.emit('exit', exitCode, signalCode)
    for (const pipe of [stderr, tx, rx]) pipe.emit('close')
    child.emit('close', exitCode, signalCode)
    return true
  }
  const kill = vi.fn(() => ends(null, 'SIGKILL'))
  spawn.mockReturnValueOnce(Object.assign(child, {
    spawnfile: 'fictional', pid: 12345, exitCode: null, signalCode: null, stderr, kill, stdio: [null, null, stderr, tx, rx],
  }))
  return { seen, ends, kill }
}

it('kills a browser that acknowledges the close and never exits, at the limit and not before', async () => {
  vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] })
  try {
    const { seen, kill } = await openBrowser()
    const outcome = expect(withCdpPage('fictional', async () => 17, { shutdownMs: 5000 }))
      .rejects.toThrow('Chromium shutdown timed out')
    while (!seen.closeAsked) await vi.advanceTimersByTimeAsync(0)
    await vi.advanceTimersByTimeAsync(4999)
    expect(kill).not.toHaveBeenCalled()
    await vi.advanceTimersByTimeAsync(1)
    await outcome
    expect(kill).toHaveBeenCalledExactlyOnceWith('SIGKILL')
  } finally {
    vi.useRealTimers()
  }
})

it('takes an exit that is due together with the limit: this process stood still, the browser had ended', async () => {
  vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] })
  try {
    const { seen, ends, kill } = await openBrowser()
    const outcome = withCdpPage('fictional', async () => 17, { shutdownMs: 5000 })
    const settled = expect(outcome).resolves.toBe(17)
    while (!seen.closeAsked) await vi.advanceTimersByTimeAsync(0)
    // After a stall the event loop hands out the limit first and the exit in the same turn, after it.
    const { setImmediate } = globalThis as unknown as { setImmediate(run: () => void): void }
    vi.advanceTimersByTime(5000)
    setImmediate(() => ends(0, null))
    await settled
    expect(kill).not.toHaveBeenCalled()
  } finally {
    vi.useRealTimers()
  }
})
