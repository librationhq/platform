import { act, cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberRecordBody } from './MemberRecordBody'

const scope = { tenant_id: 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa',
  member_id: 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', session_id: 'cccccccc-cccc-cccc-cccc-cccccccccccc' }
const firstId = 'dddddddd-dddd-dddd-dddd-dddddddddddd'
const secondId = 'eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee'
const absent = { availability: 'unavailable', text: null }
const response = (body: unknown) => new Response(JSON.stringify(body), {
  status: 200, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
})
function reportPage(stamp: string): any {
  return { version: 'member-record/v1', scope, pagination_cutoff: stamp, read_started_at: stamp,
    coverage: 'retained_authorized_records', kind: 'reports', next_cursor: null,
    items: [{ report_id: firstId, received_at: stamp, disposition: {
      state: 'recorded', code: 'not_campus', recorded_at: stamp,
      reason: { availability: 'withheld', text: null },
    } }] }
}
afterEach(() => { cleanup(); vi.restoreAllMocks() })

it.each([
  ['0001-01-01T00:00:00Z', '1 January 1', '00:00:00'],
  ['0001-12-31T23:59:59.999999+00:00', '31 December 1', '23:59:59'],
  ['0099-01-01T00:00:00.000001Z', '1 January 99', '00:00:00'],
  ['0100-03-01T00:00:00+00:00', '1 March 100', '00:00:00'],
  ['0400-02-29T12:34:56.123456Z', '29 February 400', '12:34:56'],
  ['1582-10-05T00:00:00.1Z', '5 October 1582', '00:00:00'],
  ['1900-02-28T23:59:59.999999Z', '28 February 1900', '23:59:59'],
  ['2000-02-29T00:00:00.000000+00:00', '29 February 2000', '00:00:00'],
  ['9999-12-31T23:59:59.999999Z', '31 December 9999', '23:59:59'],
] as const)('renders adapter-valid %s in UTC without changing its exact representation', async (stamp, date, clock) => {
  render(<MemberRecordBody scope={scope} transport={vi.fn<typeof fetch>().mockResolvedValue(response(reportPage(stamp)))} />)
  const entry = (await screen.findByRole('heading', { name: `Report received ${date}` })).closest('li')!
  const times = Array.from(entry.querySelectorAll('time'))
  expect(times).toHaveLength(3)
  expect(times.map(time => time.getAttribute('datetime'))).toEqual([stamp, stamp, stamp])
  expect(times.map(time => time.textContent)).toEqual([date, `${date} at ${clock} UTC`, `${date} at ${clock} UTC`])
  const details = entry.querySelector('details')!
  expect(details.open).toBe(false)
  expect(Array.from(details.querySelectorAll('code')).map(code => code.textContent)).toEqual([firstId, stamp, stamp])
  expect(screen.getByRole('status').textContent).toBe('1 report on this page.')
})

it('accepts every permitted fractional width and both UTC suffixes through the real adapter, retaining exact strings', async () => {
  for (const fraction of ['', '.1', '.12', '.123', '.1234', '.12345', '.123456']) {
    for (const suffix of ['Z', '+00:00']) {
      const stamp = `2026-12-31T23:59:59${fraction}${suffix}`
      const ui = render(<MemberRecordBody scope={scope} transport={vi.fn<typeof fetch>().mockResolvedValue(response(reportPage(stamp)))} />)
      const entry = (await screen.findByRole('heading', { name: 'Report received 31 December 2026' })).closest('li')!
      expect(entry.textContent).toContain('31 December 2026 at 23:59:59 UTC')
      expect(entry.querySelectorAll('time[datetime]')).toHaveLength(3)
      for (const time of entry.querySelectorAll('time')) expect(time.dateTime).toBe(stamp)
      expect(Array.from(entry.querySelectorAll('code')).map(code => code.textContent)).toEqual([firstId, stamp, stamp])
      ui.unmount()
    }
  }
})

it('keeps same-date reports locally distinguishable by full reference and details toggles do not fetch or steal scripted focus', async () => {
  const body = reportPage('2026-09-15T12:00:00.123456Z')
  body.items.push({ ...body.items[0], report_id: secondId })
  const transport = vi.fn<typeof fetch>().mockResolvedValue(response(body))
  render(<MemberRecordBody scope={scope} transport={transport} />)
  await screen.findByText('2 reports on this page.')
  const entries = within(screen.getByRole('list', { name: 'Reports on this page' })).getAllByRole('listitem')
  expect(entries).toHaveLength(2)
  expect(screen.getAllByRole('heading', { name: 'Report received 15 September 2026' })).toHaveLength(2)
  for (const [index, entry] of entries.entries()) {
    const summary = within(entry).getByText('Report details')
    const details = summary.parentElement as HTMLDetailsElement
    const expectedId = index === 0 ? firstId : secondId
    expect(details.open).toBe(false)
    expect(details.textContent).toContain(expectedId)
    expect(details.textContent).not.toContain(index === 0 ? secondId : firstId)
    summary.focus()
    expect(document.activeElement).toBe(summary)
    fireEvent.click(summary)
    expect(details.open).toBe(true)
    expect(document.activeElement).toBe(summary)
    fireEvent.click(summary)
    expect(details.open).toBe(false)
    expect(document.activeElement).toBe(summary)
  }
  expect(transport).toHaveBeenCalledTimes(1)
  expect(screen.getByRole('status').textContent).toBe('2 reports on this page.')
})

it('keeps every lifecycle and guidance-availability form outside collapsed metadata, including an early-year expiry', async () => {
  const stamp = '2026-09-15T12:00:00Z'
  const words = '<img src="fictional">\nRecorded instructions, not a promise of current safety.'
  const states = ['dispatching', 'notice_active', 'withdrawn', 'rejected', 'expired', 'notice_resolved', 'unavailable']
  const labels = ['dispatching', 'active', 'withdrawn', 'rejected', 'expired', 'resolved', 'unavailable']
  const notices: any = { ...reportPage(stamp), kind: 'notices', items: states.map((lifecycle, index) => ({
    notice_id: `dddddddd-dddd-dddd-dddd-${index.toString().padStart(12, '0')}`, lifecycle,
    expires_at: '0001-01-01T00:00:00.000001+00:00',
    guidance: lifecycle === 'unavailable' ? absent : lifecycle === 'rejected'
      ? { availability: 'withheld', text: null } : { availability: 'available', text: words },
    deliveries: [{ channel: 'sms', state: 'outcome_ambiguous' }],
  })) }
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(response(reportPage(stamp))).mockResolvedValueOnce(response(notices))
  render(<MemberRecordBody scope={scope} transport={transport} />)
  await screen.findByText('1 report on this page.')
  const selector = screen.getByRole('button', { name: 'Notices' }); selector.focus(); fireEvent.click(selector)
  await screen.findByText('7 notices on this page.')
  expect(document.activeElement).toBe(selector)
  const entries = within(screen.getByRole('list', { name: 'Notices on this page' })).getAllByRole('listitem')
    .filter(entry => entry.parentElement?.getAttribute('aria-label') === 'Notices on this page')
  expect(entries).toHaveLength(7)
  for (const [index, entry] of entries.entries()) {
    expect(entry.querySelector('details')?.open).toBe(false)
    expect(within(entry).getByText(`Recorded lifecycle: ${labels[index]}.`).closest('details')).toBeNull()
    expect(within(entry).getByText('SMS: Outcome unclear').closest('details')).toBeNull()
    const guidance = within(entry).getByRole('heading', { name: `Recorded guidance — ${labels[index]}` }).nextElementSibling!
    expect(guidance.closest('details')).toBeNull()
    expect(guidance.textContent).toBe(index === 6 ? 'Guidance unavailable.' : index === 3 ? 'Guidance withheld.' : words)
    const time = entry.querySelector('time')!
    expect(time.closest('details')).toBeNull()
    expect(time.textContent).toBe('1 January 1 at 00:00:00 UTC')
    expect(time.dateTime).toBe('0001-01-01T00:00:00.000001+00:00')
  }
  expect(document.querySelector('img')).toBeNull()
  expect(screen.getByRole('status').closest('details')).toBeNull()
})

it('removes opened metadata with its page and never revives it after a superseded response', async () => {
  let resolve!: (value: Response) => void
  const waiting = new Promise<Response>(done => { resolve = done })
  const stamp = '2026-09-15T12:00:00.123456Z'
  const empty = reportPage('2026-09-16T12:00:00Z'); empty.items = []
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(response(reportPage(stamp)))
    .mockReturnValueOnce(waiting).mockResolvedValueOnce(response(empty))
  render(<MemberRecordBody scope={scope} transport={transport} />)
  await screen.findByText(firstId)
  fireEvent.click(screen.getByText('About this page'))
  fireEvent.click(screen.getByText('Report details'))
  fireEvent.click(screen.getByRole('button', { name: 'Refresh newest' }))
  expect(screen.queryByText(firstId)).toBeNull()
  expect(screen.queryByText('About this page')).toBeNull()
  expect(document.body.textContent).not.toContain(stamp)
  const reports = screen.getByRole('button', { name: 'Reports' }); reports.focus(); fireEvent.click(reports)
  await screen.findByText('No reports on this page.')
  await act(async () => { resolve(response(reportPage(stamp))) })
  expect(document.body.textContent).not.toContain(stamp)
  expect(screen.queryByText(firstId)).toBeNull()
  expect(document.activeElement).toBe(reports)
  expect(transport.mock.calls[1][1]?.signal?.aborted).toBe(true)
})
