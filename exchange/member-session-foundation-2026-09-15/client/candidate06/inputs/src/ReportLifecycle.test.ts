import { afterEach, expect, it, vi } from 'vitest'
import { createReportSubmission } from './reportSubmission'

type Lifecycle = ReturnType<typeof createReportSubmission> & {
  suspend(): void
  resume(): void
  dispose(): void
}
const id = '10000000-0000-4000-8000-000000000001'
const accepted = {
  request_id: id, receipt_id: '20000000-0000-4000-8000-000000000001',
  receipt_generation: 'r3-intake-receipt/v1', disposition: 'admitted',
  admission_state: 'admitted', card_id: '30000000-0000-4000-8000-000000000001',
  report_id: '40000000-0000-4000-8000-000000000001', emergency_redirect: false,
}
const response = () => new Response(JSON.stringify(accepted), { status: 200 })
afterEach(() => vi.useRealTimers())

it('suspends edit and send until the same scope is allowed to resume', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValue(response())
  const owner = createReportSubmission(transport, () => id) as Lifecycle
  owner.edit('Fictional draft', true)
  expect(typeof owner.suspend).toBe('function')
  owner.suspend()
  owner.edit('A different scope must not edit this', false)
  await owner.send()
  expect(transport).not.toHaveBeenCalled()
  expect(owner.getSnapshot().text).toBe('Fictional draft')
  owner.resume()
  await owner.send()
  expect(transport).toHaveBeenCalledTimes(1)
  expect(owner.getSnapshot().phase).toBe('received')
})

it('disposes a waiting report promptly even when transport ignores abort', async () => {
  vi.useFakeTimers()
  let settle!: (response: Response) => void
  const transport = vi.fn<typeof fetch>().mockImplementation(() => new Promise((resolve) => { settle = resolve }))
  const owner = createReportSubmission(transport, () => id) as Lifecycle
  owner.edit('Fictional private draft', true)
  const pending = owner.send()
  const signal = transport.mock.calls[0][1]?.signal
  expect(typeof owner.dispose).toBe('function')
  owner.dispose()
  await pending
  expect(signal?.aborted).toBe(true)
  expect(owner.getSnapshot()).toMatchObject({ text: '', affirmative: false, request: null, receipt: null })
  settle(response())
  await Promise.resolve()
  await vi.runAllTimersAsync()
  expect(owner.getSnapshot().receipt).toBeNull()
  owner.resume()
  owner.edit('A disposed scope stays closed', false)
  await owner.send()
  expect(transport).toHaveBeenCalledTimes(1)
  expect(owner.getSnapshot().text).toBe('')
})

it('disposes a received receipt and detaches subscribers without reviving it', async () => {
  const owner = createReportSubmission(vi.fn<typeof fetch>().mockResolvedValue(response()), () => id) as Lifecycle
  owner.edit('Fictional received report', false)
  await owner.send()
  const listener = vi.fn()
  owner.subscribe(listener)
  expect(typeof owner.dispose).toBe('function')
  owner.dispose()
  expect(listener).toHaveBeenCalledTimes(1)
  expect(owner.getSnapshot()).toMatchObject({ text: '', request: null, receipt: null, affirmative: false })
  owner.dispose()
  owner.startAnother()
  expect(listener).toHaveBeenCalledTimes(1)
})

it('retains exact retry input through suspension and a late uncertain result', async () => {
  let reject!: (error: Error) => void
  const transport = vi.fn<typeof fetch>()
    .mockImplementationOnce(() => new Promise((_, fail) => { reject = fail }))
    .mockResolvedValue(response())
  const owner = createReportSubmission(transport, () => id) as Lifecycle
  owner.edit('Fictional original text', true)
  const pending = owner.send()
  expect(typeof owner.suspend).toBe('function')
  owner.suspend()
  reject(new Error('Fictional lost response'))
  await pending
  owner.startAnother()
  await owner.send()
  expect(transport).toHaveBeenCalledTimes(1)
  owner.resume()
  await owner.send()
  expect(transport.mock.calls[1][1]?.body).toBe(transport.mock.calls[0][1]?.body)
  expect(owner.getSnapshot().phase).toBe('received')
})
