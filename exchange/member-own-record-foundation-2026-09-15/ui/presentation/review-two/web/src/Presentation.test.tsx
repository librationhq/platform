import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberRecordBody } from './MemberRecordBody'

const scope = { tenant_id: 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa',
  member_id: 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', session_id: 'cccccccc-cccc-cccc-cccc-cccccccccccc' }
const reportId = 'dddddddd-dddd-dddd-dddd-dddddddddddd'
const noticeId = 'eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee'
const stamp = '2026-09-15T12:00:00.123456+00:00'
const later = '2026-09-15T12:00:01.654321+00:00'
const report = () => ({ report_id: reportId, received_at: stamp, disposition: {
  state: 'recorded', code: 'not_campus', recorded_at: later, reason: { availability: 'withheld', text: null } } })
const page = (kind = 'reports'): any => ({ version: 'member-record/v1', scope,
  pagination_cutoff: stamp, read_started_at: later, coverage: 'retained_authorized_records',
  kind, items: kind === 'reports' ? [report()] : [{ notice_id: noticeId, lifecycle: 'expired',
    expires_at: stamp, guidance: { availability: 'available', text: 'Use the fictional west entrance.\nWait for assistance.' },
    deliveries: [{ channel: 'sms', state: 'carrier_delivered' }] }], next_cursor: null })
const response = (body: unknown) => new Response(JSON.stringify(body), {
  status: 200, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
})
afterEach(() => { cleanup(); vi.restoreAllMocks() })

it('gives the report a readable date heading while retaining its exact identity and timestamps in details', async () => {
  render(<MemberRecordBody scope={scope} transport={vi.fn<typeof fetch>().mockResolvedValue(response(page()))} />)
  const heading = await screen.findByRole('heading', { name: 'Report received 15 September 2026' })
  expect(heading.textContent).not.toContain(reportId)
  const entry = heading.closest('li')!
  const summary = screen.getByText('Report details')
  expect(summary.tagName).toBe('SUMMARY')
  const details = summary.parentElement as HTMLDetailsElement
  expect(details.tagName).toBe('DETAILS')
  expect(details.open).toBe(false)
  fireEvent.click(summary)
  expect(details.open).toBe(true)
  expect(details.textContent).toContain(reportId)
  expect(details.textContent).toContain(stamp)
  expect(details.textContent).toContain(later)
  expect(entry.querySelector(`time[datetime="${stamp}"]`)).not.toBeNull()
  expect(entry.querySelector(`time[datetime="${later}"]`)).not.toBeNull()
  expect(entry.textContent).toContain('15 September 2026 at 12:00:00 UTC')
  expect(entry.textContent).toContain('Not campus-related.')
  expect(entry.textContent).toContain('Reason withheld.')
})

it('keeps exact page times and the distinction between entry cutoff and live state in optional page details', async () => {
  const body = page(); body.items = []
  render(<MemberRecordBody scope={scope} transport={vi.fn<typeof fetch>().mockResolvedValue(response(body))} />)
  await screen.findByText('No reports on this page.')
  const summary = screen.getByText('About this page')
  expect(summary.tagName).toBe('SUMMARY')
  const details = summary.parentElement as HTMLDetailsElement
  expect(details.open).toBe(false)
  fireEvent.click(summary)
  expect(details.open).toBe(true)
  expect(details.textContent).toContain('Entry cutoff:')
  expect(details.textContent).toContain('Read started:')
  expect(details.textContent).toContain(stamp)
  expect(details.textContent).toContain(later)
  expect(details.textContent).toContain('Later status can change between pages.')
  expect(details.textContent).toContain('Refresh newest starts again from the newest available page.')
  expect(details.querySelector(`time[datetime="${stamp}"]`)).not.toBeNull()
  expect(details.querySelector(`time[datetime="${later}"]`)).not.toBeNull()
})

it('puts notice identity and exact expiry in details while preserving lifecycle, guidance bytes and delivery meaning', async () => {
  const body = page('notices'); const words = body.items[0].guidance.text
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(response(page())).mockResolvedValueOnce(response(body))
  render(<MemberRecordBody scope={scope} transport={transport} />)
  await screen.findByText(reportId)
  fireEvent.click(screen.getByRole('button', { name: 'Notices' }))
  const heading = await screen.findByRole('heading', { name: 'Recorded notice — expired' })
  expect(heading.textContent).not.toContain(noticeId)
  const summary = screen.getByText('Notice details')
  const details = summary.parentElement as HTMLDetailsElement
  expect(summary.tagName).toBe('SUMMARY')
  expect(details.open).toBe(false)
  fireEvent.click(summary)
  expect(details.open).toBe(true)
  expect(details.textContent).toContain(noticeId)
  expect(details.textContent).toContain(stamp)
  const guidance = screen.getByRole('heading', { name: 'Recorded guidance — expired' })
  expect(guidance.nextElementSibling?.textContent).toBe(words)
  expect(screen.getByText('Recorded lifecycle: expired.')).toBeTruthy()
  expect(screen.getByText('SMS: Carrier delivery recorded')).toBeTruthy()
  expect(heading.closest('li')?.querySelector(`time[datetime="${stamp}"]`)).not.toBeNull()
})

it('keeps UTC dates and full provenance at a day boundary despite a non-English browser language', async () => {
  vi.spyOn(navigator, 'language', 'get').mockReturnValue('ar-EG')
  const boundary = '2026-01-01T00:00:00.999999Z'
  const body = page(); body.pagination_cutoff = boundary; body.read_started_at = boundary
  body.items[0].received_at = boundary; body.items[0].disposition.recorded_at = boundary
  render(<MemberRecordBody scope={scope} transport={vi.fn<typeof fetch>().mockResolvedValue(response(body))} />)
  const heading = await screen.findByRole('heading', { name: 'Report received 1 January 2026' })
  const entry = heading.closest('li')!
  expect(entry.textContent).toContain('1 January 2026 at 00:00:00 UTC')
  expect(entry.textContent).toContain(boundary)
  expect(entry.querySelector(`time[datetime="${boundary}"]`)).not.toBeNull()
  expect(entry.textContent).not.toContain('31 December 2025')
})
