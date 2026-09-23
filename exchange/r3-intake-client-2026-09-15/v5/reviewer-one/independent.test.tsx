import { afterEach, expect, it, vi } from 'vitest'
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { ReportPage } from '../files/web/src/ReportPage'
import { createReportSubmission, reportTextTooLong } from '../files/web/src/reportSubmission'

afterEach(() => { cleanup(); vi.restoreAllMocks(); vi.useRealTimers() })
const id1 = '00000000-0000-4000-8000-000000000901'
const id2 = '00000000-0000-4000-8000-000000000902'
const reference = '00000000-0000-4000-8000-000000000903'
const valid = { receipt_generation: 'r3-intake-receipt/v1', receipt_id: reference,
  disposition: 'queued', admission_state: 'pending', card_id: null, report_id: null,
  emergency_redirect: false }
const json = (value: unknown, status = 200) => new Response(JSON.stringify(value), { status })

it('independent: counts combining and supplementary text by code point and preserves category examples', async () => {
  for (const suffix of ['e\u0301', '🙂', '\uE000', '\u{F0000}', '\u{1FAE9}', '👩‍🔬']) {
    const exact = 'x'.repeat(20000 - [...suffix].length) + suffix
    expect(reportTextTooLong(exact)).toBe(false)
    expect(reportTextTooLong(exact + 'x')).toBe(true)
    const transport = vi.fn<typeof fetch>().mockResolvedValue(json(valid))
    const s = createReportSubmission(transport, () => id1)
    s.edit(exact, true)
    await s.send()
    expect(JSON.parse(String(transport.mock.calls[0][1]?.body)).content_text).toBe(exact)
  }
})

it('independent: textarea has no native UTF16 cap and form-submit cannot bypass accessible overlength block', async () => {
  const transport = vi.fn<typeof fetch>()
  const ids = vi.fn(() => id1)
  const s = createReportSubmission(transport, ids)
  render(<ReportPage submission={s} />)
  const field = screen.getByLabelText<HTMLTextAreaElement>('What is happening, and where?')
  expect(field.hasAttribute('maxlength')).toBe(false)
  const long = '🙂'.repeat(20001)
  fireEvent.change(field, { target: { value: long } })
  fireEvent.click(screen.getByRole('checkbox'))
  await act(async () => { fireEvent.submit(field.form!) })
  expect(ids).not.toHaveBeenCalled()
  expect(transport).not.toHaveBeenCalled()
  expect(field.readOnly).toBe(false)
  expect(field.value).toBe(long)
  expect(field.getAttribute('aria-invalid')).toBe('true')
  expect(document.getElementById(field.getAttribute('aria-describedby')!)?.textContent)
    .toBe('The report is too long. Shorten it before sending.')
  fireEvent.change(field, { target: { value: 'Corrected fictional draft.' } })
  expect(field.getAttribute('aria-invalid')).toBeNull()
  expect(field.getAttribute('aria-describedby')).toBeNull()
})

it('independent: validation then timeout then validation then acceptance uses one frozen request', async () => {
  vi.useFakeTimers()
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(json({}, 422))
    .mockImplementationOnce(() => new Promise(() => {}))
    .mockResolvedValueOnce(json({}, 422)).mockResolvedValueOnce(json(valid))
  const ids = vi.fn(() => id1)
  const s = createReportSubmission(transport, ids)
  s.edit('Fictional original \uE000 draft.', true)
  await s.send()
  const frozen = s.getSnapshot().request
  expect(Object.isFrozen(frozen)).toBe(true)
  const stalled = s.send()
  s.startAnother()
  s.edit('Must not replace it.', false)
  await vi.advanceTimersByTimeAsync(30000)
  await stalled
  expect(s.getSnapshot().phase).toBe('uncertain')
  expect(s.getSnapshot().inputRejected).toBe(true)
  expect(s.getSnapshot().request).toBe(frozen)
  await s.send()
  await s.send()
  expect(s.getSnapshot().phase).toBe('received')
  expect(s.getSnapshot().inputRejected).toBe(false)
  expect(transport.mock.calls.map(([, init]) => init?.body)).toEqual(Array(4).fill(JSON.stringify(frozen)))
  expect(ids).toHaveBeenCalledTimes(1)
})

it('independent: an HTTP422 with receipt-shaped body requires explicit fresh intent and delayed ID allocation', async () => {
  for (const affirmative of [false, true]) {
    const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(json(valid, 422)).mockResolvedValueOnce(json(valid))
    const ids = vi.fn().mockReturnValueOnce(id1).mockReturnValueOnce(id2)
    const s = createReportSubmission(transport, ids)
    s.edit('Fictional retained draft.', affirmative)
    await s.send()
    expect(s.getSnapshot().phase).toBe('uncertain')
    expect(s.getSnapshot().receipt).toBeNull()
    expect(s.getSnapshot().request?.request_id).toBe(id1)
    s.startAnother()
    expect(s.getSnapshot()).toMatchObject({ phase: 'editing', text: 'Fictional retained draft.',
      affirmative, request: null, receipt: null, earlierUnconfirmed: true, inputRejected: false })
    expect(ids).toHaveBeenCalledTimes(1)
    s.edit('Fictional correction.', !affirmative)
    await s.send()
    expect(ids).toHaveBeenCalledTimes(2)
    expect(JSON.parse(String(transport.mock.calls[1][1]?.body))).toMatchObject({
      request_id: id2, content_text: 'Fictional correction.', affirmative_emergency_request: !affirmative })
    expect(s.getSnapshot().earlierUnconfirmed).toBe(true)
  }
})

it('independent: malformed successful receipt after422 preserves validation recovery and old identity', async () => {
  for (const malformed of [
    { ...valid, emergency_redirect: null },
    { ...valid, receipt_generation: undefined },
    { ...valid, report_id: '' },
    { ...valid, disposition: 'admitted', admission_state: 'admitted', card_id: id2, report_id: undefined },
  ]) {
    const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(json({}, 422)).mockResolvedValueOnce(json(malformed))
    const s = createReportSubmission(transport, () => id1)
    s.edit('Fictional recoverable text.', true)
    await s.send()
    const request = s.getSnapshot().request
    await s.send()
    expect(s.getSnapshot()).toMatchObject({ phase: 'uncertain', receipt: null, inputRejected: true })
    expect(s.getSnapshot().request).toBe(request)
    s.startAnother()
    expect(s.getSnapshot().text).toBe('Fictional recoverable text.')
  }
})

it('independent: a late old422 cannot taint a deliberately created new draft', async () => {
  vi.useFakeTimers()
  let finish!: (value: Response) => void
  const transport = vi.fn<typeof fetch>().mockImplementationOnce(() => new Promise(resolve => { finish = resolve }))
    .mockResolvedValueOnce(json(valid))
  const ids = vi.fn().mockReturnValueOnce(id1).mockReturnValueOnce(id2)
  const s = createReportSubmission(transport, ids)
  s.edit('Fictional old text.', true)
  const send = s.send()
  await vi.advanceTimersByTimeAsync(30000)
  await send
  s.startAnother()
  s.edit('Fictional new text.', false)
  finish(json({}, 422))
  await Promise.resolve(); await Promise.resolve()
  expect(s.getSnapshot()).toMatchObject({ phase: 'editing', text: 'Fictional new text.', affirmative: false, inputRejected: false })
  await s.send()
  expect(s.getSnapshot().phase).toBe('received')
  expect(JSON.parse(String(transport.mock.calls[1][1]?.body)).request_id).toBe(id2)
})

it('independent: exact submission deadline handle is cleared for settled outcomes and timeout aborts', async () => {
  vi.useFakeTimers()
  const set = vi.spyOn(globalThis, 'setTimeout')
  const clear = vi.spyOn(globalThis, 'clearTimeout')
  for (const kind of ['receipt', '422', 'malformed', 'throw', 'body-reject', 'timeout']) {
    const before = set.mock.calls.length
    const transport = vi.fn<typeof fetch>().mockImplementation(() => {
      if (kind === 'throw') throw new Error('Fictional synchronous failure')
      if (kind === 'timeout') return new Promise(() => {})
      if (kind === 'body-reject') return Promise.resolve({ ok: true, json: () => Promise.reject(new Error('Fictional body failure')) } as Response)
      return Promise.resolve(json(kind === 'malformed' ? {} : valid, kind === '422' ? 422 : 200))
    })
    const s = createReportSubmission(transport, () => id1)
    s.edit('Fictional timer attribution.', false)
    const pending = s.send()
    const index = set.mock.calls.findIndex((args, i) => i >= before && args[1] === 30000)
    expect(index).toBeGreaterThanOrEqual(before)
    const handle = set.mock.results[index].value
    if (kind === 'timeout') await vi.advanceTimersByTimeAsync(30000)
    await pending
    expect(clear).toHaveBeenCalledWith(handle)
    expect(transport.mock.calls[0][1]?.signal?.aborted).toBe(kind === 'timeout')
  }
})
