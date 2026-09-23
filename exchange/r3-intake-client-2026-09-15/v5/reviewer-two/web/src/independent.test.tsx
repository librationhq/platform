import { afterEach, expect, it, vi } from 'vitest'
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { ReportPage } from './ReportPage'
import { createReportSubmission, reportTextTooLong } from './reportSubmission'

afterEach(() => { cleanup(); vi.restoreAllMocks(); vi.useRealTimers() })
const firstId = '00000000-0000-4000-8000-000000000101'
const nextId = '00000000-0000-4000-8000-000000000102'
const receiptId = '00000000-0000-4000-8000-000000000201'
const cardId = '00000000-0000-4000-8000-000000000301'
const reportId = '00000000-0000-4000-8000-000000000401'
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), {status, headers: {'Content-Type': 'application/json'}})
const receipt = (changes: Record<string, unknown> = {}) => ({ receipt_generation: 'r3-intake-receipt/v1', receipt_id: receiptId, request_id: firstId, admission_state: 'pending', disposition: 'queued', card_id: null, report_id: null, emergency_redirect: false, ...changes })
const field = () => screen.getByLabelText<HTMLTextAreaElement>('What is happening, and where?')

it('counts points rather than UTF16 units or graphemes at the boundary', async () => {
  const texts = ['e\u0301'.repeat(10000), '🙂'.repeat(19999) + 'A', 'A'.repeat(19999) + '\ue000']
  for (const text of texts) {
    expect(reportTextTooLong(text)).toBe(false)
    expect(reportTextTooLong(text + 'Z')).toBe(true)
    const transport = vi.fn<typeof fetch>().mockResolvedValue(json(receipt()))
    const submission = createReportSubmission(transport, () => firstId)
    submission.edit(text, false); await submission.send()
    expect(JSON.parse(String(transport.mock.calls[0][1]?.body)).content_text).toBe(text)
  }
})

it('keeps Cn, Co, format characters and decomposed visible content intact', async () => {
  for (const text of ['\u0378', '\ue000', '\u200b', '  e\u0301\n']) {
    const transport = vi.fn<typeof fetch>().mockResolvedValue(json(receipt()))
    const submission = createReportSubmission(transport, () => firstId)
    submission.edit(text, true); await submission.send()
    expect(JSON.parse(String(transport.mock.calls[0][1]?.body)).content_text).toBe(text)
  }
})

it('remounts a full overlimit affirmative draft with linked feedback and no native cap', async () => {
  const transport = vi.fn<typeof fetch>()
  const ids = vi.fn(() => firstId)
  const submission = createReportSubmission(transport, ids)
  const text = '🙂'.repeat(20001)
  const mounted = render(<ReportPage submission={submission} />)
  fireEvent.change(field(), {target: {value: text}})
  fireEvent.click(screen.getByRole('checkbox'))
  mounted.unmount(); render(<ReportPage submission={submission} />)
  expect(field().hasAttribute('maxlength')).toBe(false)
  expect(field().value).toBe(text)
  expect(field().getAttribute('aria-invalid')).toBe('true')
  expect(document.getElementById(field().getAttribute('aria-describedby')!)?.textContent).toBe('The report is too long. Shorten it before sending.')
  await submission.send()
  expect(ids).not.toHaveBeenCalled(); expect(transport).not.toHaveBeenCalled()
  fireEvent.change(field(), {target: {value: '🙂'.repeat(20000)}})
  expect(field().hasAttribute('aria-invalid')).toBe(false)
  expect(field().hasAttribute('aria-describedby')).toBe(false)
  expect(screen.queryByText('The report is too long. Shorten it before sending.')).toBeNull()
})

it('recovers raw whitespace rather than normalized payload after unmounted validation', async () => {
  let resolve!: (r: Response) => void
  const transport = vi.fn<typeof fetch>().mockImplementationOnce(() => new Promise(r => {resolve = r}))
  const ids = vi.fn().mockReturnValueOnce(firstId).mockReturnValueOnce(nextId)
  const submission = createReportSubmission(transport, ids)
  const raw = ' \t\u00a0\n'
  submission.edit(raw, true)
  const mounted = render(<ReportPage submission={submission} />)
  let pending!: Promise<void>
  act(() => {pending = submission.send()})
  expect(JSON.parse(String(transport.mock.calls[0][1]?.body)).content_text).toBe('')
  mounted.unmount()
  await act(async () => {resolve(json({detail: 'FICTIONAL_DETAIL'},422)); await pending})
  render(<ReportPage submission={submission} />)
  expect(document.activeElement).toBe(screen.getByRole('status'))
  const request = submission.getSnapshot().request
  expect(Object.isFrozen(request)).toBe(true)
  expect(field().value).toBe(raw)
  expect(field().readOnly).toBe(true)
  fireEvent.click(screen.getByRole('button',{name:'Start a separate report'}))
  expect(field().value).toBe(raw)
  expect(field().readOnly).toBe(false)
  expect(screen.getByRole<HTMLInputElement>('checkbox').checked).toBe(true)
  expect(document.activeElement).toBe(field())
  expect(submission.getSnapshot().earlierUnconfirmed).toBe(true)
  expect(submission.getSnapshot().request).toBeNull()
  expect(submission.getSnapshot().inputRejected).toBe(false)
  expect(ids).toHaveBeenCalledTimes(1); expect(transport).toHaveBeenCalledTimes(1)
})

it('holds known validation through a retry timeout and isolates late completion from a separate corrected draft', async () => {
  vi.useFakeTimers()
  const timer = vi.spyOn(globalThis, 'setTimeout')
  const cleared = vi.spyOn(globalThis, 'clearTimeout')
  let late!: (r: Response) => void
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(json({},422)).mockImplementationOnce(() => new Promise(r => {late = r}))
    .mockResolvedValueOnce(json(receipt({request_id:nextId})))
  const ids = vi.fn().mockReturnValueOnce(firstId).mockReturnValueOnce(nextId)
  const submission = createReportSubmission(transport,ids)
  submission.edit('Fictional correction text.',true)
  await submission.send()
  const old = submission.getSnapshot().request
  const retry = submission.send()
  await vi.advanceTimersByTimeAsync(30000); await retry
  expect(submission.getSnapshot().inputRejected).toBe(true)
  expect(submission.getSnapshot().request).toBe(old)
  expect(transport.mock.calls[0][1]?.body).toBe(transport.mock.calls[1][1]?.body)
  expect(transport.mock.calls[1][1]?.signal?.aborted).toBe(true)
  submission.startAnother()
  expect(submission.getSnapshot().text).toBe('Fictional correction text.')
  submission.edit('Fictional corrected text.',false)
  late(json(receipt({admission_state:'admitted',disposition:'admitted',card_id:cardId,report_id:reportId})))
  await Promise.resolve(); await Promise.resolve()
  expect(submission.getSnapshot().phase).toBe('editing')
  expect(submission.getSnapshot().text).toBe('Fictional corrected text.')
  expect(submission.getSnapshot().receipt).toBeNull()
  expect(ids).toHaveBeenCalledTimes(1)
  await submission.send()
  expect(submission.getSnapshot().receipt?.receipt_id).toBe(receiptId)
  expect(submission.getSnapshot().inputRejected).toBe(false)
  expect(ids).toHaveBeenCalledTimes(2)
  const deadlineHandles = timer.mock.calls.flatMap((args,index) => args[1]===30000 ? [timer.mock.results[index].value] : [])
  expect(deadlineHandles).toHaveLength(3)
  for (const handle of deadlineHandles) expect(cleared.mock.calls.some(args => args[0] === handle)).toBe(true)
})

it('does not let a late old422 contaminate a distinct in-flight submission or receipt', async () => {
  vi.useFakeTimers()
  const resolves: ((r:Response)=>void)[]=[]
  const transport = vi.fn<typeof fetch>().mockImplementation(() => new Promise(r=>{resolves.push(r)}))
  const ids = vi.fn().mockReturnValueOnce(firstId).mockReturnValueOnce(nextId)
  const submission = createReportSubmission(transport, ids)
  submission.edit('Fictional earlier report.',false)
  const first = submission.send(); await vi.advanceTimersByTimeAsync(30000); await first
  submission.startAnother(); submission.edit('Fictional separate report.',false)
  const second = submission.send()
  resolves[0](json({},422)); await Promise.resolve(); await Promise.resolve()
  expect(submission.getSnapshot().phase).toBe('sending')
  expect(submission.getSnapshot().inputRejected).toBe(false)
  expect(submission.getSnapshot().request?.request_id).toBe(nextId)
  resolves[1](json(receipt({request_id:nextId}))); await second
  expect(submission.getSnapshot().phase).toBe('received')
  expect(submission.getSnapshot().inputRejected).toBe(false)
})

it('keeps validation history through malformed receipt retries and clears it only on a valid receipt', async () => {
  const transport=vi.fn<typeof fetch>().mockResolvedValueOnce(json({},422))
    .mockResolvedValueOnce(json(receipt({request_id:nextId})))
    .mockResolvedValueOnce(json(receipt({admission_state:'admitted',disposition:'admitted',card_id:cardId,report_id:reportId})))
  const ids=vi.fn(()=>firstId); const submission=createReportSubmission(transport,ids)
  submission.edit('Fictional receipt shape report.',false)
  await submission.send(); const frozen=submission.getSnapshot().request
  await submission.send()
  expect(submission.getSnapshot().receipt).toBeNull()
  expect(submission.getSnapshot().inputRejected).toBe(true)
  expect(submission.getSnapshot().request).toBe(frozen)
  await submission.send()
  expect(submission.getSnapshot().receipt?.admission_state).toBe('admitted')
  expect(submission.getSnapshot().inputRejected).toBe(false)
  expect(ids).toHaveBeenCalledTimes(1)
  expect(new Set(transport.mock.calls.map(args=>args[1]?.body)).size).toBe(1)
})

it('does not steal external focus when422 settles and connects the form to status', async () => {
  let resolve!:(r:Response)=>void
  const submission=createReportSubmission(vi.fn<typeof fetch>().mockImplementation(()=>new Promise(r=>{resolve=r})),()=>firstId)
  render(<><button>External control</button><ReportPage submission={submission}/></>)
  fireEvent.change(field(),{target:{value:'Fictional focus report.'}})
  fireEvent.click(screen.getByRole('button',{name:'Send report'}))
  screen.getByRole('button',{name:'External control'}).focus()
  await act(async()=>{resolve(json({},422));await Promise.resolve()})
  expect(document.activeElement).toBe(screen.getByRole('button',{name:'External control'}))
  expect(field().form?.getAttribute('aria-describedby')).toBe(screen.getByRole('status').id)
  expect(screen.getByRole('status').textContent).toContain('may already have been received')
  expect(screen.getByRole('status').textContent).toContain('server could not validate')
})
