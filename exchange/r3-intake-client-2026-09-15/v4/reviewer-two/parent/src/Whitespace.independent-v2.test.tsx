import { afterEach, expect, it, vi } from 'vitest'
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { createReportSubmission } from './reportSubmission'
import { ReportPage } from './ReportPage'

afterEach(() => { cleanup(); vi.restoreAllMocks(); vi.useRealTimers() })
const requestId = '00000000-0000-4000-8000-000000000711'
const receiptId = '00000000-0000-4000-8000-000000000712'
const receipt = () => new Response(JSON.stringify({
  receipt_id: receiptId, request_id: requestId, receipt_generation: 'r3-intake-receipt/v1',
  admission_state: 'pending', disposition: 'queued', card_id: null, report_id: null,
  emergency_redirect: false,
}), { status: 200, headers: { 'Content-Type': 'application/json' } })
// Enumerated ECMAScript trim characters, not a proposed Unicode invisibility policy.
const whitespace = [0x09, 0x0a, 0x0b, 0x0c, 0x0d, 0x20, 0xa0, 0x1680,
  0x2000, 0x2001, 0x2002, 0x2003, 0x2004, 0x2005, 0x2006, 0x2007,
  0x2008, 0x2009, 0x200a, 0x2028, 0x2029, 0x202f, 0x205f, 0x3000, 0xfeff]
const absent = () => new TypeError('Fictional response unavailable')

it('freezes exact empty narrative for each trim character and retains the same retry object and body', async () => {
  expect(whitespace).toHaveLength(25)
  for (const cp of whitespace) {
    const text = String.fromCodePoint(cp).repeat(3)
    expect(text.trim()).toBe('')
    const ids = vi.fn(() => requestId)
    const transport = vi.fn<typeof fetch>().mockRejectedValue(absent())
    const submission = createReportSubmission(transport, ids)
    submission.edit(text, true)
    await submission.send()
    const first = submission.getSnapshot().request
    expect(first).not.toBeNull()
    expect(Object.isFrozen(first)).toBe(true)
    expect(first?.content_text, `U+${cp.toString(16)}`).toBe('')
    expect(first?.affirmative_emergency_request).toBe(true)
    expect(submission.getSnapshot().text).toBe(text)
    expect(JSON.parse(String(transport.mock.calls[0][1]?.body))).toEqual(first)
    submission.edit('Different fictional content.', false)
    await submission.send()
    expect(submission.getSnapshot().request).toBe(first)
    expect(transport.mock.calls[1][1]?.body).toBe(transport.mock.calls[0][1]?.body)
    expect(ids).toHaveBeenCalledTimes(1)
  }
})

it('rejects ordinary empty and trim-only input without allocating an identity or calling transport', async () => {
  const cases = ['', ...whitespace.map((cp) => String.fromCodePoint(cp)), ' '.repeat(20000)]
  expect(cases).toHaveLength(27)
  for (const text of cases) {
    const ids = vi.fn(() => requestId)
    const transport = vi.fn<typeof fetch>()
    const submission = createReportSubmission(transport, ids)
    submission.edit(text, false)
    await submission.send()
    expect(transport).not.toHaveBeenCalled()
    expect(ids).not.toHaveBeenCalled()
    expect(submission.getSnapshot().phase).toBe('editing')
    expect(submission.getSnapshot().text).toBe(text)
    expect(submission.getSnapshot().request).toBeNull()
  }
})

it('applies the original length bound before whitespace normalization', async () => {
  for (const affirmative of [false, true]) {
    for (const text of [' '.repeat(20001), 'A'.repeat(20001), '\u3000'.repeat(20001)]) {
      const ids = vi.fn(() => requestId)
      const transport = vi.fn<typeof fetch>()
      const submission = createReportSubmission(transport, ids)
      submission.edit(text, affirmative)
      await submission.send()
      expect(transport).not.toHaveBeenCalled()
      expect(ids).not.toHaveBeenCalled()
      expect(submission.getSnapshot().phase).toBe('editing')
    }
  }
  const transport = vi.fn<typeof fetch>().mockResolvedValue(receipt())
  const submission = createReportSubmission(transport, () => requestId)
  submission.edit(' '.repeat(20000), true)
  await submission.send()
  expect(transport).toHaveBeenCalledTimes(1)
  expect(JSON.parse(String(transport.mock.calls[0][1]?.body)).content_text).toBe('')
})

it('preserves visible narratives exactly for both request flags, including the upper bound', async () => {
  for (const text of ['  Fictional access concern.\n', '\u3000é⛑\u00a0', '\tFictional\u2028text\ufeff', 'A'.repeat(20000)]) {
    for (const affirmative of [false, true]) {
      const transport = vi.fn<typeof fetch>().mockRejectedValue(absent())
      const submission = createReportSubmission(transport, () => requestId)
      submission.edit(text, affirmative)
      await submission.send()
      expect(submission.getSnapshot().request?.content_text).toBe(text)
      expect(JSON.parse(String(transport.mock.calls[0][1]?.body)).content_text).toBe(text)
      expect(submission.getSnapshot().text).toBe(text)
      expect(submission.getSnapshot().request?.affirmative_emergency_request).toBe(affirmative)
    }
  }
})

it('does not freeze or transmit before successful identity preparation', async () => {
  const ids = vi.fn().mockImplementationOnce(() => { throw new Error('Fictional local ID failure') })
    .mockReturnValueOnce(requestId)
  const transport = vi.fn<typeof fetch>().mockRejectedValue(absent())
  const submission = createReportSubmission(transport, ids)
  submission.edit(' \t', true)
  await submission.send()
  expect(submission.getSnapshot().phase).toBe('preparation_failed')
  expect(submission.getSnapshot().request).toBeNull()
  expect(submission.getSnapshot().text).toBe(' \t')
  expect(transport).not.toHaveBeenCalled()
  submission.edit('\u3000', true)
  await submission.send()
  expect(Object.isFrozen(submission.getSnapshot().request)).toBe(true)
  expect(submission.getSnapshot().request?.content_text).toBe('')
  expect(transport).toHaveBeenCalledTimes(1)
})

it('carries normalized affirmative input through the real page, timeout, remount and retry', async () => {
  vi.useFakeTimers()
  const scheduled = vi.spyOn(globalThis, 'setTimeout')
  const cleared = vi.spyOn(globalThis, 'clearTimeout')
  const transport = vi.fn<typeof fetch>().mockImplementationOnce(() => new Promise<Response>(() => {}))
    .mockResolvedValueOnce(receipt())
  const ids = vi.fn(() => requestId)
  const submission = createReportSubmission(transport, ids)
  const page = render(<ReportPage submission={submission} />)
  const text = ' \t\u00a0'
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: text } })
  fireEvent.click(screen.getByRole('checkbox'))
  expect(transport).not.toHaveBeenCalled()
  expect(screen.getByRole('heading', { name: 'If someone may be in danger, call 911 now' })).toBeTruthy()
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  const firstBody = transport.mock.calls[0][1]?.body
  expect(JSON.parse(String(firstBody)).content_text).toBe('')
  expect(submission.getSnapshot().text).toBe(text)
  await act(async () => { await vi.advanceTimersByTimeAsync(30000) })
  expect(submission.getSnapshot().phase).toBe('uncertain')
  expect(transport.mock.calls[0][1]?.signal?.aborted).toBe(true)
  page.unmount()
  render(<ReportPage submission={submission} />)
  expect(screen.getByLabelText<HTMLTextAreaElement>('What is happening, and where?').value).toBe(text)
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: 'Changed.' } })
  expect(submission.getSnapshot().text).toBe(text)
  await act(async () => { fireEvent.click(screen.getByRole('button', { name: 'Try again' })); await Promise.resolve() })
  expect(screen.getByText(receiptId)).toBeTruthy()
  expect(transport.mock.calls[1][1]?.body).toBe(firstBody)
  expect(ids).toHaveBeenCalledTimes(1)
  expect(submission.getSnapshot().request).toBeNull()
  const ownTimers = scheduled.mock.calls.flatMap((call, index) => call[1] === 30000
    ? [scheduled.mock.results[index].value] : [])
  expect(ownTimers).toHaveLength(2)
  for (const timer of ownTimers) expect(cleared).toHaveBeenCalledWith(timer)
  const queuedBeforeFlush = vi.getTimerCount()
  await act(async () => { await vi.advanceTimersByTimeAsync(0) })
  console.log('reviewer timer accounting', { queuedBeforeFlush, queuedAfterFlush: vi.getTimerCount(), ownTimersCleared: ownTimers.length })
  expect(submission.getSnapshot().phase).toBe('received')
  expect(transport).toHaveBeenCalledTimes(2)
  expect(vi.getTimerCount()).toBe(0)
})
