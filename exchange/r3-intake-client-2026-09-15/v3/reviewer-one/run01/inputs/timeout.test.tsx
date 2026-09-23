import { afterEach, expect, it, vi } from 'vitest'
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { ReportPage } from './src/ReportPage'
import { createReportSubmission } from './src/reportSubmission'

afterEach(() => { cleanup(); vi.restoreAllMocks(); vi.useRealTimers() })
const requestId = '00000000-0000-4000-8000-000000004321'
const nextId = '00000000-0000-4000-8000-000000004322'
const receiptId = '00000000-0000-4000-8000-000000004323'
const receipt = (changes: Record<string, unknown> = {}) => ({
  receipt_id: receiptId, receipt_generation: 'r3-intake-receipt/v1', request_id: requestId,
  disposition: 'queued', admission_state: 'pending', card_id: null, report_id: null,
  emergency_redirect: false, ...changes,
})
const json = (body: unknown) => new Response(JSON.stringify(body), { headers: { 'Content-Type': 'application/json' } })

it('isolates two timed-out bodies from a third live retry and its timer', async () => {
  vi.useFakeTimers()
  const bodies: { resolve: (value: unknown) => void; reject: (reason: Error) => void }[] = []
  const transport = vi.fn<typeof fetch>().mockImplementation(async () => ({
    ok: true, json: () => new Promise((resolve, reject) => { bodies.push({ resolve, reject }) }),
  } as Response))
  const ids = vi.fn(() => requestId)
  const submission = createReportSubmission(transport, ids)
  submission.edit('Fictional repeated body stalls at example.edu.', false)
  for (let attempt = 0; attempt < 2; attempt++) {
    const sending = submission.send()
    await vi.advanceTimersByTimeAsync(30000)
    await sending
    expect(submission.getSnapshot().phase).toBe('uncertain')
    expect(submission.getSnapshot().request?.request_id).toBe(requestId)
    expect(transport.mock.calls[attempt][1]?.signal?.aborted).toBe(true)
    expect(vi.getTimerCount()).toBe(0)
    expect(transport).toHaveBeenCalledTimes(attempt + 1)
  }
  const current = submission.send()
  await vi.advanceTimersByTimeAsync(0)
  await submission.send()
  expect(transport).toHaveBeenCalledTimes(3)
  bodies[0].resolve(receipt({ admission_state: 'unavailable' }))
  bodies[1].reject(new Error('Fictional late body rejection'))
  await vi.advanceTimersByTimeAsync(0)
  expect(submission.getSnapshot().phase).toBe('sending')
  expect(submission.getSnapshot().receipt).toBeNull()
  expect(vi.getTimerCount()).toBe(1)
  expect(transport.mock.calls[2][1]?.signal?.aborted).toBe(false)
  bodies[2].resolve(receipt({ admission_state: 'overflowed' }))
  await current
  expect(submission.getSnapshot().receipt?.admission_state).toBe('overflowed')
  expect(vi.getTimerCount()).toBe(0)
  expect(ids).toHaveBeenCalledTimes(1)
  expect(new Set(transport.mock.calls.map(([, options]) => options?.body)).size).toBe(1)
  expect(new Set(transport.mock.calls.map(([, options]) => options?.signal)).size).toBe(3)
})

it('clears timers after every settled transport and validation path', async () => {
  vi.useFakeTimers()
  const cases: { transport: typeof fetch; phase: string }[] = [
    { transport: vi.fn<typeof fetch>().mockResolvedValue(json(receipt())), phase: 'received' },
    { transport: vi.fn<typeof fetch>().mockResolvedValue(new Response('{}', { status: 503 })), phase: 'uncertain' },
    { transport: vi.fn<typeof fetch>().mockRejectedValue(new Error('Fictional network failure')), phase: 'uncertain' },
    { transport: vi.fn<typeof fetch>().mockResolvedValue({ ok: true, json: async () => { throw new Error('Fictional malformed JSON') } } as Response), phase: 'uncertain' },
    { transport: vi.fn<typeof fetch>().mockResolvedValue(json(receipt({ admission_state: ['pending'] }))), phase: 'uncertain' },
    { transport: vi.fn<typeof fetch>().mockImplementation(() => { throw new Error('Fictional synchronous transport failure') }), phase: 'uncertain' },
  ]
  for (const { transport, phase } of cases) {
    const submission = createReportSubmission(transport, () => requestId)
    submission.edit('Fictional timer cleanup case.', false)
    await submission.send()
    expect(submission.getSnapshot().phase).toBe(phase)
    expect(vi.getTimerCount()).toBe(0)
    await vi.advanceTimersByTimeAsync(60000)
    expect(submission.getSnapshot().phase).toBe(phase)
    expect(transport).toHaveBeenCalledTimes(1)
  }
  const transport = vi.fn<typeof fetch>()
  const unprepared = createReportSubmission(transport, () => { throw new Error('Fictional unavailable identity generator') })
  unprepared.edit('Fictional unsent preparation.', false)
  await unprepared.send()
  expect(unprepared.getSnapshot().phase).toBe('preparation_failed')
  expect(transport).not.toHaveBeenCalled()
  expect(vi.getTimerCount()).toBe(0)
})

it('permits separate intent after timeout while late old acceptance cannot replace its result', async () => {
  vi.useFakeTimers()
  const finishes: ((value: Response) => void)[] = []
  const transport = vi.fn<typeof fetch>().mockImplementation(() => new Promise((resolve) => { finishes.push(resolve) }))
  const ids = vi.fn().mockReturnValueOnce(requestId).mockReturnValueOnce(nextId)
  const submission = createReportSubmission(transport, ids)
  render(<ReportPage submission={submission} />)
  fireEvent.click(screen.getByRole('checkbox'))
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await act(async () => { await vi.advanceTimersByTimeAsync(29999) })
  expect(submission.getSnapshot().phase).toBe('sending')
  expect(transport.mock.calls[0][1]?.signal?.aborted).toBe(false)
  await act(async () => { await vi.advanceTimersByTimeAsync(1) })
  expect(submission.getSnapshot().phase).toBe('uncertain')
  expect(document.activeElement).toBe(screen.getByRole('status'))
  expect(screen.getByRole('heading', { name: 'If someone may be in danger, call 911 now' })).toBeTruthy()
  const separate = screen.getByRole('button', { name: 'Start a separate report' })
  separate.focus()
  fireEvent.click(separate)
  expect(screen.getByText(/An earlier submission remains unconfirmed/)).toBeTruthy()
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: 'A separate fictional request.' } })
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await act(async () => { finishes[0](json(receipt())); await vi.advanceTimersByTimeAsync(0) })
  expect(submission.getSnapshot().phase).toBe('sending')
  expect(submission.getSnapshot().request?.request_id).toBe(nextId)
  await act(async () => { finishes[1](json(receipt({ request_id: nextId, admission_state: 'unavailable' }))); await vi.advanceTimersByTimeAsync(0) })
  expect(submission.getSnapshot().receipt?.admission_state).toBe('unavailable')
  expect(ids).toHaveBeenCalledTimes(2)
  expect(vi.getTimerCount()).toBe(0)
})

it('recovers a timeout across route absence with the same body on deliberate retry', async () => {
  vi.useFakeTimers()
  let late!: (value: Response) => void
  const transport = vi.fn<typeof fetch>()
    .mockImplementationOnce(() => new Promise((resolve) => { late = resolve }))
    .mockResolvedValueOnce(json(receipt()))
  const submission = createReportSubmission(transport, () => requestId)
  const first = render(<ReportPage submission={submission} />)
  await act(async () => { submission.edit('Fictional timeout while away.', false); void submission.send(); await Promise.resolve() })
  first.unmount()
  await vi.advanceTimersByTimeAsync(30000)
  expect(submission.getSnapshot().phase).toBe('uncertain')
  expect(transport).toHaveBeenCalledTimes(1)
  render(<ReportPage submission={submission} />)
  const retry = screen.getByRole('button', { name: 'Try again' })
  retry.focus()
  await act(async () => { fireEvent.click(retry); await vi.advanceTimersByTimeAsync(0) })
  expect(screen.getByText(receiptId)).toBeTruthy()
  expect(transport.mock.calls[1][1]?.body).toBe(transport.mock.calls[0][1]?.body)
  await act(async () => { late(json(receipt({ admission_state: 'unavailable' }))); await vi.advanceTimersByTimeAsync(60000) })
  expect(submission.getSnapshot().receipt?.admission_state).toBe('pending')
  expect(vi.getTimerCount()).toBe(0)
})
