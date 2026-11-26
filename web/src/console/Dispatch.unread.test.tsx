/** THE UNREAD-REPORT CLOCK ON THE CONSOLE (issue 892, slice one) — the surface's
 *  witnesses. The property each rests on is named in its title:
 *   - mounting the dispatch lane, and re-reading it after an act, never
 *     sends the open (a read that opened would mark every waiting report
 *     read the moment the on-call signed in);
 *   - only the seat's click on one card sends ONE open, to that card, with
 *     an empty body, and then her words are read and shown;
 *   - the open is a native button (keyboard-reachable) and its result is
 *     announced in a status region;
 *   - no seat, no button;
 *   - the always-mounted line shows the server's D9 when it sends one, and
 *     nothing when it does not. */
import { fireEvent, render, waitFor } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Dispatch } from './Dispatch'
import type { OpenDispatch, Seat } from './Dispatch'
import { UnreadLine } from './Dispatch'

const PAGE = 'cccccccc-0000-4000-8000-0000000000a1'
const CARD = 'eeeeeeee-0000-4000-8000-0000000000a1'
const OTHER = 'eeeeeeee-0000-4000-8000-0000000000a2'
const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const D2 = 'Nobody has opened this report for 16 minutes.'

function lane(): OpenDispatch {
  return {
    pages: [{
      page_id: PAGE, subject_kind: 'unread_reports',
      subject_id: 'ffffffff-0000-4000-8000-0000000000a1', card_id: null,
      contact_ref: 'oncall-night', channel: 'seam',
      sent_at: new Date(Date.now() - 60000).toISOString(),
      ack_deadline: new Date(Date.now() + 1800000).toISOString(),
      stale_sealed_at: null, manual_required_at: null,
    }],
    assignments: [],
    unread: [{
      page_id: PAGE, batch_id: 'ffffffff-0000-4000-8000-0000000000a1',
      queued: 1,
      cards: [
        { card_id: CARD, channel: 'member_sms', waited_minutes: 16,
          opened: false, reason: D2 },
        { card_id: OTHER, channel: 'member_web', waited_minutes: 16,
          opened: false, reason: D2 },
      ],
    }],
  }
}

function wire() {
  const calls: Array<{ url: string; init?: RequestInit }> = []
  const json = (b: unknown, s = 200) => new Response(JSON.stringify(b), {
    status: s, headers: { 'Content-Type': 'application/json' } })
  vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string,
                                                     init?: RequestInit) => {
    calls.push({ url: String(url), init })
    const u = String(url)
    if (init?.method === 'POST') {
      return Promise.resolve(json({ card_id: CARD, opened_by: SEAT.handle }))
    }
    if (u.endsWith('/report')) {
      return Promise.resolve(json({ words: 'He is hitting me',
                                    withheld: false, shredded: false }))
    }
    return Promise.resolve(json(lane()))
  }) as typeof fetch)
  return calls
}

const opens = (calls: Array<{ url: string; init?: RequestInit }>) =>
  calls.filter((c) => c.init?.method === 'POST' && c.url.endsWith('/open'))

afterEach(() => { vi.restoreAllMocks() })

describe('issue 892 — the dispatch lane lists unread reports and opens only on a click', () => {
  it('mounting and re-reading never sends the open; no words are shown', async () => {
    const calls = wire()
    const view = render(<main className="console"><Dispatch seat={SEAT} /></main>)
    await waitFor(() => expect(view.getAllByText(D2).length).toBe(2))
    expect(view.container.textContent).toContain(CARD)
    expect(view.container.textContent).not.toContain('hitting')
    // a reload or a restored tab: the lane mounts again and reads again
    view.unmount()
    const again = render(<main className="console"><Dispatch seat={SEAT} /></main>)
    await waitFor(() => expect(again.getAllByText(D2).length).toBe(2))
    expect(calls.filter((c) => c.url === '/api/console/dispatch').length).toBe(2)
    expect(opens(calls)).toEqual([])
    expect(calls.some((c) => c.url.endsWith('/report'))).toBe(false)
  })

  it('a click opens ONE card, with an empty body, then shows its words', async () => {
    const calls = wire()
    const view = render(<main className="console"><Dispatch seat={SEAT} /></main>)
    const buttons = await view.findAllByRole('button', { name: 'Open this report' })
    expect(buttons[0].tagName).toBe('BUTTON')
    fireEvent.click(buttons[0])
    await waitFor(() => expect(view.getByText('He is hitting me')).toBeTruthy())
    const sent = opens(calls)
    expect(sent.map((c) => c.url)).toEqual([`/api/console/cards/${CARD}/open`])
    expect(sent[0].init?.body).toBe('{}')
    const status = view.getAllByRole('status')
      .find((s) => s.textContent === 'Opened. The report is shown below.')
    expect(status).toBeTruthy()
    expect(view.container.textContent).toContain('1 more wait')
  })

  it('a report the page named that has since closed is listed by its state, with no open and no D2', async () => {
    const closed = lane()
    closed.unread![0].cards[1] = { ...closed.unread![0].cards[1], reason: '',
                                   closed: 'closed_not_campus' }
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response(
      JSON.stringify(closed),
      { status: 200, headers: { 'Content-Type': 'application/json' } }))
    const view = render(<main className="console"><Dispatch seat={SEAT} /></main>)
    await waitFor(() => expect(view.getByText('closed_not_campus')).toBeTruthy())
    const row = view.getByText('closed_not_campus').closest('li')
    expect(row?.textContent).toContain(OTHER)
    expect(row?.textContent).not.toContain('Nobody has opened')
    expect(row?.querySelector('button')).toBeNull()
  })

  it('no seat, no open button', async () => {
    wire()
    const view = render(<main className="console"><Dispatch seat={null} /></main>)
    await waitFor(() => expect(view.getAllByText(D2).length).toBe(2))
    expect(view.queryByRole('button', { name: 'Open this report' })).toBeNull()
  })
})

describe('issue 892 — the always-mounted line', () => {
  it('shows the server’s D9 when it sends one', async () => {
    const line = 'No on-call is set: 1 report(s) wait with nobody opening them, and nobody can be paged.'
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response(
      JSON.stringify({ unpaged: 1, line }),
      { status: 200, headers: { 'Content-Type': 'application/json' } }))
    const view = render(<UnreadLine signedIn />)
    await waitFor(() => expect(view.getByRole('status').textContent).toBe(line))
  })

  it('shows nothing when the server sends no line', async () => {
    const spy = vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response(
      JSON.stringify({ unpaged: 0, line: null }),
      { status: 200, headers: { 'Content-Type': 'application/json' } }))
    const view = render(<UnreadLine signedIn />)
    await waitFor(() => expect(spy).toHaveBeenCalledWith('/api/console/unread'))
    expect(view.container.textContent).toBe('')
  })

  it('a failed read is admitted in the lane’s own form, with the server’s detail', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response(
      JSON.stringify({ detail: 'a stand-in refusal' }),
      { status: 401, headers: { 'Content-Type': 'application/json' } }))
    const view = render(<UnreadLine signedIn />)
    await waitFor(() => expect(view.queryByRole('status')).not.toBeNull())
    const said = view.getByRole('status').textContent ?? ''
    expect(said).toContain('could not be read')
    expect(said).toContain('a stand-in refusal')
  })

  it('a failed read with no detail names its status', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response(
      'not json', { status: 500 }))
    const view = render(<UnreadLine signedIn />)
    await waitFor(() => expect(view.queryByRole('status')).not.toBeNull())
    expect(view.getByRole('status').textContent).toContain('the read failed (500)')
  })

  it('reads nothing and shows nothing for a browser with no seat', async () => {
    const spy = vi.spyOn(globalThis, 'fetch')
    const view = render(<UnreadLine signedIn={false} />)
    expect(spy).not.toHaveBeenCalled()
    expect(view.container.textContent).toBe('')
  })
})
