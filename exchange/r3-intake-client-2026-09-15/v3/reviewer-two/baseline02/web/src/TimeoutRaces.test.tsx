import { afterEach, expect, it, vi } from 'vitest'
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { ReportPage } from './ReportPage'
import { createReportSubmission } from './reportSubmission'

afterEach(() => { cleanup(); vi.restoreAllMocks(); vi.useRealTimers() })
const firstId = '00000000-0000-4000-8000-000000000801'
const nextId = '00000000-0000-4000-8000-000000000802'
const receiptId = '00000000-0000-4000-8000-000000000803'
const valid = (requestId = firstId) => ({
  request_id: requestId, receipt_id: receiptId, receipt_generation: 'r3-intake-receipt/v1',
  disposition: 'queued', admission_state: 'pending', card_id: null, report_id: null,
  emergency_redirect: false,
})
const json = (data: unknown, status = 200) => new Response(JSON.stringify(data), {
  status, headers: { 'Content-Type': 'application/json' },
})
function enter() {
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), {
    target: { value: 'Fictional ramp obstruction.' },
  })
}

it('timeout-induced abort rejection leaves affirmative-only input retryable with status focus and no automatic call', async () => {
  vi.useFakeTimers()
  const timers = vi.spyOn(globalThis, 'setTimeout')
  const clears = vi.spyOn(globalThis, 'clearTimeout')
  const transport = vi.fn<typeof fetch>().mockImplementationOnce((_url, init) => new Promise((_resolve, reject) => {
    init?.signal?.addEventListener('abort', () => reject(new DOMException('Fictional abort', 'AbortError')), { once: true })
  })).mockResolvedValueOnce(json(valid()))
  const owner = createReportSubmission(transport, () => firstId)
  render(<ReportPage submission={owner} />)
  fireEvent.click(screen.getByRole('checkbox'))
  const send = screen.getByRole('button', { name: 'Send report' })
  send.focus()
  fireEvent.click(send)
  const frozen = owner.getSnapshot().request
  await act(async () => { await vi.advanceTimersByTimeAsync(29999) })
  expect(owner.getSnapshot().phase).toBe('sending')
  expect(transport).toHaveBeenCalledTimes(1)
  await act(async () => { await vi.advanceTimersByTimeAsync(1) })
  expect(owner.getSnapshot().phase).toBe('uncertain')
  expect(owner.getSnapshot().request).toBe(frozen)
  expect(frozen?.content_text).toBe('')
  expect(frozen?.affirmative_emergency_request).toBe(true)
  expect(document.activeElement).toBe(screen.getByRole('status'))
  expect(screen.getByRole('status').textContent).toContain('may already have been received')
  expect(screen.queryByText('Received.')).toBeNull()
  expect(screen.getByRole('heading', { name: 'If someone may be in danger, call 911 now' })).toBeTruthy()
  await act(async () => { await vi.advanceTimersByTimeAsync(90000) })
  expect(transport).toHaveBeenCalledTimes(1)
  const retry = screen.getByRole('button', { name: 'Try again' })
  retry.focus()
  await act(async () => { fireEvent.click(retry); await Promise.resolve() })
  expect(owner.getSnapshot().phase).toBe('received')
  expect(document.activeElement).toBe(screen.getByRole('status'))
  expect(transport.mock.calls[1][1]?.body).toBe(transport.mock.calls[0][1]?.body)
  expect(transport.mock.calls[1][1]?.signal).not.toBe(transport.mock.calls[0][1]?.signal)
  expect(transport.mock.calls[1][1]?.signal?.aborted).toBe(false)
  expect(transport.mock.calls.map(([url]) => url)).toEqual(['/api/reports', '/api/reports'])
  const confirmationTimers = timers.mock.calls.flatMap((args, index) =>
    args[1] === 30000 ? [timers.mock.results[index].value] : [])
  expect(confirmationTimers).toHaveLength(2)
  expect(confirmationTimers.every((handle) => clears.mock.calls.some(([cleared]) => cleared === handle))).toBe(true)
  // React/jsdom also scheduled zero-delay work: verify the owner's timers above,
  // then drain that event-loop turn before counting all framework timer jobs.
  await act(async () => { await vi.advanceTimersByTimeAsync(0) })
  expect(vi.getTimerCount()).toBe(0)
})

it('a timeout does not move focus from navigation and still exposes an explicit usable retry', async () => {
  vi.useFakeTimers()
  let finish!: (value: Response) => void
  const transport = vi.fn<typeof fetch>().mockImplementationOnce(() => new Promise((resolve) => { finish = resolve }))
  const owner = createReportSubmission(transport, () => firstId)
  render(<><button>Unrelated navigation</button><ReportPage submission={owner} /></>)
  enter()
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  const navigation = screen.getByRole('button', { name: 'Unrelated navigation' })
  navigation.focus()
  await act(async () => { await vi.advanceTimersByTimeAsync(30000) })
  expect(document.activeElement).toBe(navigation)
  expect(screen.getByRole<HTMLButtonElement>('button', { name: 'Try again' }).disabled).toBe(false)
  await act(async () => { finish(json(valid())); await Promise.resolve() })
  expect(owner.getSnapshot().phase).toBe('uncertain')
  expect(document.activeElement).toBe(navigation)
  expect(vi.getTimerCount()).toBe(0)
})

it('two timed-out attempts cannot overwrite an explicit later report through an old body or rejected transport', async () => {
  vi.useFakeTimers()
  let finishOldBody!: (value: unknown) => void
  let rejectOldRetry!: (reason: Error) => void
  const ids = vi.fn().mockReturnValueOnce(firstId).mockReturnValueOnce(nextId)
  const oldBody = { ok: true, json: () => new Promise((resolve) => { finishOldBody = resolve }) } as Response
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(oldBody)
    .mockImplementationOnce(() => new Promise((_resolve, reject) => { rejectOldRetry = reject }))
    .mockResolvedValueOnce(json(valid(nextId)))
  const owner = createReportSubmission(transport, ids)
  owner.edit('Fictional original report.', false)
  const first = owner.send()
  await vi.advanceTimersByTimeAsync(30000)
  await first
  const retry = owner.send()
  await vi.advanceTimersByTimeAsync(30000)
  await retry
  expect(owner.getSnapshot().phase).toBe('uncertain')
  expect(ids).toHaveBeenCalledTimes(1)
  expect(transport.mock.calls[0][1]?.body).toBe(transport.mock.calls[1][1]?.body)
  owner.startAnother()
  owner.edit('Fictional separate report.', false)
  await owner.send()
  const accepted = owner.getSnapshot()
  expect(accepted.phase).toBe('received')
  expect(accepted.earlierUnconfirmed).toBe(true)
  expect(ids).toHaveBeenCalledTimes(2)
  finishOldBody(valid())
  rejectOldRetry(new Error('Fictional delayed rejection'))
  await Promise.resolve()
  await Promise.resolve()
  await vi.advanceTimersByTimeAsync(60000)
  expect(owner.getSnapshot()).toBe(accepted)
  expect(transport).toHaveBeenCalledTimes(3)
  expect(vi.getTimerCount()).toBe(0)
})

it('a completely validated receipt before expiry clears the timer and never aborts later', async () => {
  vi.useFakeTimers()
  let finish!: (value: Response) => void
  const transport = vi.fn<typeof fetch>().mockImplementation(() => new Promise((resolve) => { finish = resolve }))
  const owner = createReportSubmission(transport, () => firstId)
  owner.edit('Fictional deadline control.', false)
  const pending = owner.send()
  await vi.advanceTimersByTimeAsync(29999)
  finish(json(valid()))
  await pending
  const accepted = owner.getSnapshot()
  expect(accepted.phase).toBe('received')
  expect(vi.getTimerCount()).toBe(0)
  await vi.advanceTimersByTimeAsync(60000)
  expect(owner.getSnapshot()).toBe(accepted)
  expect(transport.mock.calls[0][1]?.signal?.aborted).toBe(false)
})

it('timeout wins when a valid response is scheduled behind it at the same fake-clock instant', async () => {
  vi.useFakeTimers()
  let finish!: (value: Response) => void
  const transport = vi.fn<typeof fetch>().mockImplementation(() => new Promise((resolve) => { finish = resolve }))
  const owner = createReportSubmission(transport, () => firstId)
  owner.edit('Fictional same-instant response.', false)
  const pending = owner.send()
  setTimeout(() => finish(json(valid())), 30000)
  await vi.advanceTimersByTimeAsync(30000)
  await pending
  expect(owner.getSnapshot().phase).toBe('uncertain')
  expect(owner.getSnapshot().receipt).toBeNull()
  expect(owner.getSnapshot().request?.request_id).toBe(firstId)
  expect(transport.mock.calls[0][1]?.signal?.aborted).toBe(true)
  expect(vi.getTimerCount()).toBe(0)
})

it.each(['http-failure', 'invalid-receipt', 'body-rejection'])('early %s clears its timer without a false saved claim or later automatic retry', async (kind) => {
  vi.useFakeTimers()
  const response = kind === 'http-failure' ? json({ detail: 'FICTIONAL_PRIVATE_FAILURE' }, 500)
    : kind === 'invalid-receipt' ? json({ ...valid(), admission_state: ['pending'] })
      : { ok: true, json: () => Promise.reject(new Error('Fictional invalid body')) } as Response
  const transport = vi.fn<typeof fetch>().mockResolvedValue(response)
  const owner = createReportSubmission(transport, () => firstId)
  owner.edit('Fictional early failure.', false)
  await owner.send()
  const uncertain = owner.getSnapshot()
  expect(uncertain.phase).toBe('uncertain')
  expect(uncertain.request?.request_id).toBe(firstId)
  expect(uncertain.text).toBe('Fictional early failure.')
  expect(uncertain.receipt).toBeNull()
  expect(vi.getTimerCount()).toBe(0)
  await vi.advanceTimersByTimeAsync(60000)
  expect(owner.getSnapshot()).toBe(uncertain)
  expect(transport).toHaveBeenCalledTimes(1)
  expect(transport.mock.calls[0][1]?.signal?.aborted).toBe(false)
})

it('unmounted expiry retains uncertainty for remount without stealing focused navigation', async () => {
  vi.useFakeTimers()
  let finish!: (value: Response) => void
  const transport = vi.fn<typeof fetch>().mockImplementation(() => new Promise((resolve) => { finish = resolve }))
  const owner = createReportSubmission(transport, () => firstId)
  const view = render(<ReportPage submission={owner} />)
  enter()
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  view.unmount()
  render(<button>Unrelated navigation</button>)
  const navigation = screen.getByRole('button', { name: 'Unrelated navigation' })
  navigation.focus()
  await act(async () => { await vi.advanceTimersByTimeAsync(30000) })
  render(<ReportPage submission={owner} />)
  expect(owner.getSnapshot().phase).toBe('uncertain')
  expect(owner.getSnapshot().request?.request_id).toBe(firstId)
  expect(screen.getByRole('button', { name: 'Try again' })).toBeTruthy()
  expect(document.activeElement).toBe(navigation)
  await act(async () => { finish(json(valid())); await Promise.resolve() })
  expect(owner.getSnapshot().phase).toBe('uncertain')
  expect(document.activeElement).toBe(navigation)
  expect(vi.getTimerCount()).toBe(0)
})
