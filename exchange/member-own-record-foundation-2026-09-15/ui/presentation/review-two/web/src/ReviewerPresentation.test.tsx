import { cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberRecordBody } from './MemberRecordBody'
const scope = { tenant_id: '10000000-0000-4000-8000-000000000097', member_id: '20000000-0000-4000-8000-000000000097', session_id: '30000000-0000-4000-8000-000000000097' }
const firstId = '40000000-0000-4000-8000-000000000097', secondId = '40000000-0000-4000-8000-000000000098'
const cutoff = '9999-12-31T23:59:59.999999Z'
const response = (value: unknown) => new Response(JSON.stringify(value), { status: 200,
  headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } })
function report(received_at: string, report_id = firstId) {
  return { report_id, received_at, disposition: { state: 'not_recorded', code: null,
    recorded_at: null, reason: { availability: 'unavailable', text: null } } }
}
function page(kind: 'reports' | 'notices', items: unknown[]) {
  return { version: 'member-record/v1', scope, pagination_cutoff: cutoff, read_started_at: cutoff,
    coverage: 'retained_authorized_records', kind, items, next_cursor: null }
}
afterEach(() => { cleanup(); vi.restoreAllMocks() })

it.each([
  ['0001-01-01T00:00:00.000001Z', '1 January 1', '00:00:00'],
  ['0099-12-31T23:59:59.999999+00:00', '31 December 99', '23:59:59'],
  ['0100-03-01T00:00:00.123456Z', '1 March 100', '00:00:00'],
  ['9999-12-31T23:59:59.999999Z', '31 December 9999', '23:59:59'],
])('renders supported UTC year without 1900 coercion or fractional rollover: %s', async (value, date, clock) => {
  const transport = vi.fn<typeof fetch>().mockResolvedValue(response(page('reports', [report(value)])))
  render(<MemberRecordBody scope={scope} transport={transport} />)
  const heading = await screen.findByRole('heading', { name: 'Report received ' + date })
  const entry = heading.closest('li')!
  expect(heading.nextElementSibling?.textContent).toBe(`Received: ${date} at ${clock} UTC.`)
  const exact = entry.querySelector('details')!
  expect(exact.textContent).toContain(value)
  expect([...entry.querySelectorAll('time')].every(node => node.dateTime === value)).toBe(true)
  expect(entry.textContent).not.toMatch(/Invalid Date|NaN/)
  expect(transport).toHaveBeenCalledTimes(1)
})

it('keeps repeated report headings separately identified with their original microseconds and independent disclosures', async () => {
  const one = '2026-09-15T12:00:00.000001Z', two = '2026-09-15T12:00:00.999999+00:00'
  const transport = vi.fn<typeof fetch>().mockResolvedValue(response(page('reports', [report(one), report(two, secondId)])))
  render(<MemberRecordBody scope={scope} transport={transport} />)
  await screen.findByText('2 reports on this page.')
  expect(screen.getAllByRole('heading', { name: 'Report received 15 September 2026' })).toHaveLength(2)
  const entries = [...screen.getByRole('list', { name: 'Reports on this page' }).children] as HTMLElement[]
  const a = entries[0].querySelector('details')!, b = entries[1].querySelector('details')!
  expect(a.textContent).toContain(firstId); expect(a.textContent).toContain(one)
  expect(a.textContent).not.toContain(secondId); expect(a.textContent).not.toContain(two)
  expect(b.textContent).toContain(secondId); expect(b.textContent).toContain(two)
  expect(b.textContent).not.toContain(firstId); expect(b.textContent).not.toContain(one)
  expect(a.open).toBe(false); expect(b.open).toBe(false)
  const summary = a.querySelector('summary')!; summary.focus(); fireEvent.click(summary)
  expect(a.open).toBe(true); expect(b.open).toBe(false)
  expect(document.activeElement).toBe(summary)
  expect(screen.getByRole('status').textContent).toBe('2 reports on this page.')
  expect(entries[0].querySelector('time')!.dateTime).toBe(one)
  expect(entries[1].querySelector('time')!.dateTime).toBe(two)
  expect(transport).toHaveBeenCalledTimes(1)
})

it('keeps repeated lifecycle notices attached to distinct references with exact guidance outside every closed metadata disclosure', async () => {
  const words = ['Fictional first guidance.\nKeep the second line.', 'Fictional different guidance.\nKeep this other line.']
  const notices = [firstId, secondId].map((notice_id, n) => ({ notice_id, lifecycle: 'expired',
    expires_at: n ? null : '0001-01-01T00:00:00.000001Z', guidance: { availability: 'available', text: words[n] },
    deliveries: [{ channel: 'email', state: 'gateway_accepted' }] }))
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(response(page('reports', [])))
    .mockResolvedValueOnce(response(page('notices', notices)))
  render(<MemberRecordBody scope={scope} transport={transport} />)
  await screen.findByText('No reports on this page.')
  fireEvent.click(screen.getByRole('button', { name: 'Notices' }))
  await screen.findByText('2 notices on this page.')
  expect(screen.getAllByRole('heading', { name: 'Recorded notice — expired' })).toHaveLength(2)
  const entries = [...screen.getByRole('list', { name: 'Notices on this page' }).children] as HTMLElement[]
  entries.forEach((entry, n) => {
    const metadata = entry.querySelector('details')!
    expect(metadata.open).toBe(false)
    expect(metadata.textContent).toContain(n ? secondId : firstId)
    expect(metadata.textContent).not.toContain(n ? firstId : secondId)
    const guidance = within(entry).getByRole('heading', { name: 'Recorded guidance — expired' }).nextElementSibling!
    expect(guidance.textContent).toBe(words[n])
    expect(guidance.closest('details')).toBeNull()
    expect((guidance as HTMLElement).style.whiteSpace).toBe('pre-wrap')
    expect(within(entry).getByText('Email: Accepted by gateway')).toBeTruthy()
  })
  expect(entries[0].textContent).toContain('1 January 1 at 00:00:00 UTC')
  expect(entries[1].textContent).toContain('No expiry recorded.')
  expect(entries[1].querySelector('details')!.textContent).not.toContain('Exact recorded expiry:')
  const about = screen.getByText('About this page').closest('details')!
  expect(about.open).toBe(false)
  expect(about.textContent).toContain('Later status can change between pages.')
  expect(about.textContent).toContain('received reports or created notices')
  expect(transport).toHaveBeenCalledTimes(2)
})
