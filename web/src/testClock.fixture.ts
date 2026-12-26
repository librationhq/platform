// The clock of a web test. A test that waits on real time can go red because
// the machine stood still for two seconds, with the product right: after a
// stall every overdue timer runs in one pass, and Testing Library's limit
// rejects without looking at the screen once more. Two cures, one file.
//
//   hangLimitsOnly()  the limits of a file whose tests wait for the screen.
//                     They end a hang and prove nothing.
//   testClock()       every case of the file runs on one fake clock that the
//                     case steps. It also walks with the real clock, at most
//                     20 ms for each turn of the event loop, so `waitFor` and
//                     `findBy*` still end, on the same clock as the console:
//                     their 1000 ms keep their meaning (a console that is a
//                     second late is red) and a stall of any length costs
//                     them one step.
//
// This file is imported by tests only.
import { act, configure } from '@testing-library/react'
import { afterEach, beforeEach, expect, vi } from 'vitest'

/** The longest a case may take before it counts as hung. */
const HANG_MS = 60_000
/** The longest a wait on the real clock may take: shorter than a case, so the wait reports its own error. */
const WAIT_MS = 15_000
const STEP_MS = 20

export function hangLimitsOnly(): void {
  vi.setConfig({ testTimeout: HANG_MS, hookTimeout: HANG_MS })
  configure({ asyncUtilTimeout: WAIT_MS })
}

export function testClock(): void {
  vi.setConfig({ testTimeout: HANG_MS, hookTimeout: HANG_MS })
  beforeEach(() => { vi.useFakeTimers({ shouldAdvanceTime: true, advanceTimeDelta: STEP_MS }) })
  afterEach(() => { vi.useRealTimers() })
}

/** Let `ms` pass at once, and let the console finish what it does with it. */
export async function pass(ms: number): Promise<void> {
  await act(async () => { await vi.advanceTimersByTimeAsync(ms) })
}

/** Requests that are not reads, as the test's own `fetch` saw them. */
function actsSent(): number {
  if (!vi.isMockFunction(globalThis.fetch)) throw new Error('this case has no fetch of its own')
  return vi.mocked(globalThis.fetch).mock.calls.filter(([input, init]) => {
    const method = init?.method ?? (input instanceof Request ? input.method : 'GET')
    return method.toUpperCase() !== 'GET'
  }).length
}

/** Spend a whole hold. Call it straight after the press, with no `await` in
 *  between. The act must leave at `ms` and not one millisecond earlier: the
 *  clock stands still while that is looked at. */
export async function fullHold(ms: number): Promise<void> {
  const before = actsSent()
  vi.setTimerTickMode('manual')
  try {
    await pass(ms - 1)
    expect(actsSent() - before, `acts sent ${ms - 1} ms into a hold of ${ms} ms`).toBe(0)
    await pass(1)
    expect(actsSent() - before, `acts sent by a full hold of ${ms} ms`).toBe(1)
  } finally {
    vi.setTimerTickMode('interval', STEP_MS)
  }
}
