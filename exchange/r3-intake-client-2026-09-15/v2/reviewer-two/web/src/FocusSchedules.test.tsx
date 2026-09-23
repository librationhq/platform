import { afterEach, expect, it, vi } from 'vitest'
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { ReportPage } from './ReportPage'
import { createReportSubmission } from './reportSubmission'

afterEach(() => { cleanup(); vi.restoreAllMocks() })
const requestId = '00000000-0000-4000-8000-000000000801'
const receiptId = '00000000-0000-4000-8000-000000000802'
const receipt = (admission_state: unknown = 'pending') => ({
  request_id: requestId, receipt_id: receiptId, receipt_generation: 'r3-intake-receipt/v1',
  admission_state, disposition: 'queued', card_id: null, report_id: null,
  emergency_redirect: false,
})

it.each(['accepted', 'malformed'] as const)(
  'preserves unrelated focus while the already-arrived response body is decoded: %s', async (kind) => {
    let finishBody!: (value: unknown) => void
    const result = new Response('', { status: 200 })
    const decode = vi.spyOn(result, 'json').mockImplementation(() => new Promise((resolve) => { finishBody = resolve }))
    const transport = vi.fn<typeof fetch>().mockResolvedValue(result)
    const owner = createReportSubmission(transport, () => requestId)
    render(<><button>Fictional navigation</button><ReportPage submission={owner} /></>)
    fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: 'Fictional report.' } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
    await act(async () => { await Promise.resolve() })
    expect(decode).toHaveBeenCalledTimes(1)
    expect(owner.getSnapshot().phase).toBe('sending')
    const navigation = screen.getByRole('button', { name: 'Fictional navigation' })
    navigation.focus()
    await act(async () => { finishBody(receipt(kind === 'accepted' ? 'pending' : ['pending'])); await Promise.resolve() })
    expect(owner.getSnapshot().phase).toBe(kind === 'accepted' ? 'received' : 'uncertain')
    expect(document.activeElement).toBe(navigation)
    if (kind === 'malformed') {
      expect(owner.getSnapshot().request?.request_id).toBe(requestId)
      expect(owner.getSnapshot().text).toBe('Fictional report.')
    }
  },
)

it('does not focus an old report when it completes after unmount or when its receipt remounts beside focused navigation', async () => {
  let finish!: (result: Response) => void
  const transport = vi.fn<typeof fetch>().mockImplementation(() => new Promise((resolve) => { finish = resolve }))
  const owner = createReportSubmission(transport, () => requestId)
  const view = render(<><button>Fictional navigation</button><ReportPage submission={owner} /></>)
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: 'Fictional prior route.' } })
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  view.rerender(<><button>Fictional navigation</button></>)
  const navigation = screen.getByRole('button', { name: 'Fictional navigation' })
  navigation.focus()
  await act(async () => { finish(new Response(JSON.stringify(receipt()), { status: 200 })); await Promise.resolve() })
  expect(owner.getSnapshot().phase).toBe('received')
  expect(document.activeElement).toBe(navigation)
  view.rerender(<><button>Fictional navigation</button><ReportPage submission={owner} /></>)
  expect(document.activeElement).toBe(navigation)
  expect(screen.getByText(receiptId)).toBeTruthy()
  expect(transport).toHaveBeenCalledTimes(1)
})

it('does not autofocus the initial draft or move focus when ordinary text changes', () => {
  const owner = createReportSubmission(vi.fn<typeof fetch>(), () => requestId)
  render(<ReportPage submission={owner} />)
  expect(document.activeElement).toBe(document.body)
  const field = screen.getByLabelText('What is happening, and where?')
  field.focus()
  fireEvent.change(field, { target: { value: 'Fictional draft.' } })
  expect(document.activeElement).toBe(field)
})
