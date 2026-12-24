// @vitest-environment node
import { expect, it, vi } from 'vitest'
import { withCdpPage } from './HoldLegibility.browser.mjs'

const { spawn, remove } = vi.hoisted(() => ({ spawn: vi.fn(), remove: vi.fn() }))
vi.mock('node:child_process', () => ({ spawn, execFile: vi.fn() }))
vi.mock('node:fs', () => ({ mkdtempSync: () => 'fixture', rmSync: remove }))
vi.mock('../a11y.chromium.mjs', () => ({ chromiumPlatformArguments: () => [] }))

it.each(['normal', 'both errors', 'close refused'])('removes only after shutdown · %s', async mode => {
  const { EventEmitter } = await vi.importActual<{
    EventEmitter: new () => { emit(event: string, ...args: unknown[]): boolean }
  }>('node:events')
  const events: string[] = []
  const primary = new Error('page assertion')
  const cleanup = new Error('directory removal')
  const child = new EventEmitter()
  const stderr = Object.assign(new EventEmitter(), { resume: vi.fn() })
  const rx = new EventEmitter()
  const kill = vi.fn(() => true)
  const tx = Object.assign(new EventEmitter(), {
    writable: true,
    end: vi.fn(),
    write(bytes: Uint8Array) {
      const { id, method } = JSON.parse(new TextDecoder().decode(bytes).slice(0, -1))
      const closing = method === 'Browser.close'
      const result = { targetInfos: [{ type: 'page', targetId: 'page' }], sessionId: 'session' }
      const reply = closing && mode === 'close refused'
        ? { id, error: { message: mode } }
        : { id, result }
      // Resolve the pending command before exit. Acknowledgement alone cannot authorize removal.
      queueMicrotask(() => {
        rx.emit('data', new TextEncoder().encode(JSON.stringify(reply) + '\0'))
        if (!closing) return
        queueMicrotask(() => {
          const killed = kill.mock.calls.length > 0
          events.push('exit')
          child.emit('exit', killed ? null : 0, killed ? 'SIGKILL' : null)
          stderr.emit('close')
          rx.emit('close')
          events.push('child close')
          child.emit('close', killed ? null : 0, killed ? 'SIGKILL' : null)
          // A separate turn for the last pipe observer makes waiting only on child.close fail.
          queueMicrotask(() => { events.push('last pipe'); tx.emit('close') })
        })
      })
      return true
    },
  })
  spawn.mockReturnValueOnce(Object.assign(child, {
    pid: 1, exitCode: null, signalCode: null, kill, stderr, stdio: [null, null, stderr, tx, rx],
  }))
  remove.mockReset().mockImplementation(() => {
    events.push('remove')
    if (mode === 'both errors') throw cleanup
  })

  const run = withCdpPage('fixture-only', async () => {
    if (mode === 'both errors') throw primary
    return 17
  })
  if (mode === 'normal') await expect(run).resolves.toBe(17)
  if (mode === 'close refused') await expect(run).rejects.toThrow('close refused')
  if (mode === 'both errors') {
    const failure = await run.catch((error: unknown) => error)
    expect(failure).toBeInstanceOf(AggregateError)
    expect((failure as AggregateError).errors[0]).toBe(primary)
    expect((failure as AggregateError).errors[1]).toBe(cleanup)
  }
  expect(events).toEqual(['exit', 'child close', 'last pipe', 'remove'])
  expect(remove).toHaveBeenCalledWith('fixture', { recursive: true, force: true })
  if (mode !== 'close refused') expect(kill).not.toHaveBeenCalled()
})
