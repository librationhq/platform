import { StrictMode } from 'react'
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberRecordBody } from './MemberRecordBody'

const scope = { tenant_id: 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa',
  member_id: 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', session_id: 'cccccccc-cccc-cccc-cccc-cccccccccccc' }
const otherId = 'eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee'
const reportId = 'dddddddd-dddd-dddd-dddd-dddddddddddd'
const stamp = '2026-09-15T12:00:00.123456+00:00'
const later = '2026-09-15T12:00:01.654321+00:00'
const absent = { availability: 'unavailable', text: null }
const report = () => ({ report_id: reportId, received_at: stamp,
  disposition: { state: 'not_recorded', code: null, recorded_at: null, reason: { ...absent } } })
const notice = () => ({ notice_id: otherId, lifecycle: 'expired', expires_at: stamp,
  guidance: { availability: 'available', text: 'Use the fictional west entrance.\nKeep this exact second line.' },
  deliveries: [{ channel: 'sms', state: 'carrier_delivered' }] })
const page = (kind = 'reports', owner = scope): any => ({ version: 'member-record/v1', scope: { ...owner },
  pagination_cutoff: stamp, read_started_at: later, coverage: 'retained_authorized_records', kind,
  items: kind === 'reports' ? [report()] : [notice()], next_cursor: null })
const response = (body: unknown, status = 200) => new Response(JSON.stringify(body), {
  status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
})
function deferred<T>() {
  let resolve!: (value: T) => void
  const promise = new Promise<T>(done => { resolve = done })
  return { promise, resolve }
}
afterEach(() => { cleanup(); vi.useRealTimers(); vi.restoreAllMocks(); vi.unstubAllGlobals() })

it('announces loading and an empty bounded page without moving initial focus', async () => {
  const pending = deferred<Response>(); const empty = page(); empty.items = []
  const transport = vi.fn<typeof fetch>().mockReturnValue(pending.promise)
  render(<><button autoFocus>Other control</button><MemberRecordBody scope={scope} transport={transport} /></>)
  const outside = screen.getByRole('button', { name: 'Other control' })
  expect(document.activeElement).toBe(outside)
  expect(screen.getByRole('status').textContent).toBe('Loading reports…')
  await act(async () => { pending.resolve(response(empty)) })
  expect(screen.getByRole('status').textContent).toBe('No reports on this page.')
  expect(document.activeElement).toBe(outside)
  expect(screen.queryByRole('button', { name: 'Next page' })).toBeNull()
  expect(transport.mock.calls[0][0]).toBe('/api/member/record?kind=reports')
  expect(document.body.textContent).not.toMatch(/complete history|person has read|responsibility accepted/i)
})

it('keeps report dispositions, withheld reasons and live timestamps distinct', async () => {
  const body = page(); body.items = [report(), { ...report(), report_id: otherId,
    disposition: { state: 'recorded', code: 'not_campus', recorded_at: later,
      reason: { availability: 'withheld', text: null } } }, { ...report(),
    report_id: 'ffffffff-ffff-ffff-ffff-ffffffffffff',
    disposition: { state: 'unavailable', code: null, recorded_at: null, reason: absent } }]
  render(<MemberRecordBody scope={scope} transport={vi.fn<typeof fetch>().mockResolvedValue(response(body))} />)
  await screen.findByText('No disposition recorded.')
  expect(screen.getByText('Not campus-related.')).toBeTruthy()
  expect(screen.getByText('Disposition unavailable.')).toBeTruthy()
  expect(screen.getByText('Reason withheld.')).toBeTruthy()
  expect(screen.getAllByText('Reason unavailable.')).toHaveLength(2)
  expect(document.querySelector(`time[datetime="${later}"]`)).not.toBeNull()
})

it.each(['expired', 'withdrawn'])('labels %s notice words as recorded guidance and renders them as plain text', async lifecycle => {
  const body = page('notices'); body.items[0].lifecycle = lifecycle
  const words = '<img src=x onerror="fictional">\nUse the fictional west entrance.'
  body.items[0].guidance.text = words
  const empty = page(); empty.items = []
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(response(empty)).mockResolvedValueOnce(response(body))
  render(<MemberRecordBody scope={scope} transport={transport} />)
  await screen.findByText('No reports on this page.')
  fireEvent.click(screen.getByRole('button', { name: 'Notices' }))
  const heading = await screen.findByRole('heading', { name: `Recorded guidance — ${lifecycle}` })
  expect(heading.nextElementSibling?.textContent).toBe(words)
  expect(document.querySelector('img')).toBeNull()
  expect(screen.getByText('SMS: Carrier delivery recorded')).toBeTruthy()
  expect(screen.queryByText(/current guidance/i)).toBeNull()
})

it('preserves withheld and unavailable notice guidance and delivery uncertainty', async () => {
  const body = page('notices'); body.items = [{ ...notice(), guidance: { availability: 'withheld', text: null },
    deliveries: [{ channel: 'unavailable', state: 'unavailable' }] },
  { ...notice(), notice_id: reportId, lifecycle: 'unavailable', guidance: absent, deliveries: [] }]
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(response(page())).mockResolvedValueOnce(response(body))
  render(<MemberRecordBody scope={scope} transport={transport} />)
  await screen.findByText(reportId)
  fireEvent.click(screen.getByRole('button', { name: 'Notices' }))
  await screen.findByText('Guidance withheld.')
  expect(screen.getByText('Guidance unavailable.')).toBeTruthy()
  expect(screen.getByText('Channel unavailable: Unavailable')).toBeTruthy()
  expect(screen.getByText('No delivery state is available on this page.')).toBeTruthy()
})

it('shows one page, sends only its next cursor, and refreshes the selected kind to newest', async () => {
  const first = page(); first.next_cursor = 'opaque_next-1'
  first.items = Array.from({ length: 20 }, (_, n) => ({ ...report(), report_id: `dddddddd-dddd-dddd-dddd-${n.toString().padStart(12, '0')}` }))
  const second = page(); second.items[0].report_id = otherId
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(response(first))
    .mockResolvedValueOnce(response(second)).mockResolvedValueOnce(response(first))
  render(<MemberRecordBody scope={scope} transport={transport} />)
  await screen.findByText('20 reports on this page.')
  fireEvent.click(screen.getByRole('button', { name: 'Next page' }))
  await screen.findByText(otherId)
  expect(screen.queryByText(first.items[0].report_id)).toBeNull()
  expect(transport.mock.calls[1][0]).toBe('/api/member/record?kind=reports&cursor=opaque_next-1')
  fireEvent.click(screen.getByRole('button', { name: 'Refresh newest' }))
  await screen.findByText('20 reports on this page.')
  expect(transport.mock.calls[2][0]).toBe('/api/member/record?kind=reports')
  expect(screen.queryByText(otherId)).toBeNull()
})

it('supersedes an ignored notices response when the person returns to Reports', async () => {
  const waiting = deferred<Response>()
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(response(page()))
    .mockReturnValueOnce(waiting.promise).mockResolvedValueOnce(response(page()))
  render(<MemberRecordBody scope={scope} transport={transport} />)
  await screen.findByText(reportId)
  fireEvent.click(screen.getByRole('button', { name: 'Notices' }))
  expect(screen.queryByText(reportId)).toBeNull()
  fireEvent.click(screen.getByRole('button', { name: 'Reports' }))
  await screen.findByText(reportId)
  await act(async () => { waiting.resolve(response(page('notices'))) })
  expect(screen.queryByText(otherId)).toBeNull()
  expect(screen.getByRole('button', { name: 'Reports' }).getAttribute('aria-pressed')).toBe('true')
  expect(transport.mock.calls[1][1]?.signal?.aborted).toBe(true)
})

it.each(['tenant_id', 'member_id', 'session_id'] as const)('removes an old page synchronously when %s changes', async field => {
  const next = { ...scope, [field]: otherId }; const waiting = deferred<Response>()
  const body = page('reports', next); body.items = []
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(response(page())).mockReturnValueOnce(waiting.promise)
  const ui = render(<MemberRecordBody scope={scope} transport={transport} />)
  await screen.findByText(reportId)
  ui.rerender(<MemberRecordBody scope={next} transport={transport} />)
  expect(screen.queryByText(reportId)).toBeNull()
  expect(screen.getByRole('status').textContent).toBe('Loading reports…')
  await act(async () => { waiting.resolve(response(body)) })
  expect(screen.queryByText(reportId)).toBeNull()
  expect(screen.getByRole('status').textContent).toBe('No reports on this page.')
})

it('disposes an unmounted reader and ignores its late body', async () => {
  const waiting = deferred<Response>(); const transport = vi.fn<typeof fetch>().mockReturnValue(waiting.promise)
  const ui = render(<MemberRecordBody scope={scope} transport={transport} />)
  ui.unmount()
  expect(transport.mock.calls[0][1]?.signal?.aborted).toBe(true)
  await act(async () => { waiting.resolve(response(page())) })
  expect(screen.queryByText(reportId)).toBeNull()
})

it('remains usable after StrictMode setup and cleanup without reviving the first read', async () => {
  const waiting = deferred<Response>()
  const transport = vi.fn<typeof fetch>().mockReturnValueOnce(waiting.promise).mockResolvedValueOnce(response(page()))
  render(<StrictMode><MemberRecordBody scope={scope} transport={transport} /></StrictMode>)
  await screen.findByText(reportId)
  expect(transport).toHaveBeenCalledTimes(2)
  expect(transport.mock.calls[0][1]?.signal?.aborted).toBe(true)
  await act(async () => { waiting.resolve(response(page('notices'))) })
  expect(screen.queryByText(otherId)).toBeNull()
})

it('clears records for a sanitized failure and retries without showing server details', async () => {
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(response(page()))
    .mockResolvedValueOnce(response({ detail: 'Fictional private server trace' }, 503))
    .mockResolvedValueOnce(response(page()))
  render(<MemberRecordBody scope={scope} transport={transport} />)
  await screen.findByText(reportId)
  fireEvent.click(screen.getByRole('button', { name: 'Refresh newest' }))
  expect(screen.queryByText(reportId)).toBeNull()
  await screen.findByText('Records are unavailable. Try again.')
  expect(document.body.textContent).not.toContain('Fictional private')
  fireEvent.click(screen.getByRole('button', { name: 'Try again' }))
  await screen.findByText(reportId)
})

it.each([[401, 'Records require a current member session.'], [409, 'This record page is unavailable. Refresh to load the newest page.']] as const)
('shows honest %s recovery without inventing a sign-in or appeal link', async (status, message) => {
  render(<MemberRecordBody scope={scope} transport={vi.fn<typeof fetch>().mockResolvedValue(response({}, status))} />)
  await screen.findByText(message)
  expect(screen.queryByRole('link')).toBeNull()
  expect(screen.queryByText(reportId)).toBeNull()
  expect(screen.getByRole('button', { name: 'Refresh newest' })).toBeTruthy()
})

it('rejects a mismatched response scope without rendering its record', async () => {
  render(<MemberRecordBody scope={scope} transport={vi.fn<typeof fetch>().mockResolvedValue(response(page('reports', { ...scope, member_id: otherId })))} />)
  await screen.findByText('This record view could not be verified.')
  expect(screen.queryByText(reportId)).toBeNull()
})

it('recovers focus from Next page before it disappears and never steals later chosen focus', async () => {
  const first = page(); first.next_cursor = 'opaque_next-1'; const waiting = deferred<Response>()
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(response(first)).mockReturnValueOnce(waiting.promise)
  render(<><button>Other control</button><MemberRecordBody scope={scope} transport={transport} /></>)
  await screen.findByText(reportId)
  const next = screen.getByRole('button', { name: 'Next page' }); next.focus(); fireEvent.click(next)
  expect(document.activeElement).toBe(screen.getByRole('status'))
  const outside = screen.getByRole('button', { name: 'Other control' }); outside.focus()
  const empty = page(); empty.items = []
  await act(async () => { waiting.resolve(response(empty)) })
  expect(document.activeElement).toBe(outside)
  expect(screen.getByRole('status').textContent).toBe('No reports on this page.')
})

it('retains focus on native record-type and refresh controls while announcing results', async () => {
  const transport = vi.fn<typeof fetch>().mockImplementation(async url => response(page(String(url).includes('notices') ? 'notices' : 'reports')))
  render(<MemberRecordBody scope={scope} transport={transport} />)
  await screen.findByText(reportId)
  const notices = screen.getByRole('button', { name: 'Notices' }); notices.focus(); fireEvent.click(notices)
  await screen.findByText(otherId)
  expect(document.activeElement).toBe(notices)
  const refresh = screen.getByRole('button', { name: 'Refresh newest' }); refresh.focus(); fireEvent.click(refresh)
  await screen.findByText(otherId)
  expect(document.activeElement).toBe(refresh)
  expect(transport.mock.calls[2][0]).toBe('/api/member/record?kind=notices')
})
