/** THE ATTACK ON THE UNREAD-REPORT CLOCK'S CONSOLE, ROUND ONE (issue 892,
 *  slice one; pull request 938). Each test names the failure it shows and
 *  the person it fails. Both are BLOCKING: each is a line this change puts
 *  on the screen, untrue of the state it is shown in.
 *
 *  Every identity here is fictional. */
import { fireEvent, render, waitFor } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Dispatch, UnreadLine } from './Dispatch'
import type { OpenDispatch, Seat } from './Dispatch'

const PAGE = 'cccccccc-0000-4000-8000-0000000000b1'
const CARD = 'eeeeeeee-0000-4000-8000-0000000000b1'
const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const D2 = 'Nobody has opened this report for 16 minutes.'

function lane(): OpenDispatch {
  return {
    pages: [{
      page_id: PAGE, subject_kind: 'unread_reports',
      subject_id: 'ffffffff-0000-4000-8000-0000000000b1', card_id: null,
      contact_ref: 'oncall-night', channel: 'seam',
      sent_at: new Date(Date.now() - 60000).toISOString(),
      ack_deadline: new Date(Date.now() + 1800000).toISOString(),
      stale_sealed_at: null, manual_required_at: null,
    }],
    assignments: [],
    unread: [{
      page_id: PAGE, batch_id: 'ffffffff-0000-4000-8000-0000000000b1',
      queued: 0,
      cards: [{ card_id: CARD, channel: 'member_sms', waited_minutes: 16,
                opened: false, reason: D2 }],
    }],
  }
}

const json = (b: unknown, s = 200) => new Response(JSON.stringify(b), {
  status: s, headers: { 'Content-Type': 'application/json' } })

afterEach(() => { vi.restoreAllMocks() })

describe('issue 892 attack — D2 beside a report the seat has just opened', () => {
  it('after the seat’s own click opens the card, the lane no longer says nobody opened it', async () => {
    // The seat clicks "Open this report"; the server records the open and
    // serves her words. The card's row keeps the reason the lane was read
    // with, so it now reads "Nobody has opened this report for 16 minutes."
    // beside "opened" and her words. The on-call who answers the page is
    // told, on the list that says which reports wait, that nobody opened
    // the report they are reading.
    vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string,
                                                       init?: RequestInit) => {
      if (init?.method === 'POST') {
        return Promise.resolve(json({ card_id: CARD, opened_by: SEAT.handle,
                                      first: true }))
      }
      if (String(url).endsWith('/report')) {
        return Promise.resolve(json({ words: 'He is outside my door now',
                                      withheld: false, shredded: false }))
      }
      return Promise.resolve(json(lane()))
    }) as typeof fetch)
    const view = render(<main className="console"><Dispatch seat={SEAT} /></main>)
    const open = await view.findByRole('button', { name: 'Open this report' })
    fireEvent.click(open)
    await waitFor(() => expect(view.getByText('He is outside my door now')).toBeTruthy())
    const row = view.getByText('He is outside my door now').closest('li')
    expect(row?.textContent).toContain('opened')
    expect(row?.textContent).not.toContain('Nobody has opened')
  })
})

describe('issue 892 attack — the always-mounted line when its read fails', () => {
  it('a failed read is admitted, never shown as the calm of no line', async () => {
    // The line exists to tell a signed-in seat that reports wait and nobody
    // can be paged. When its read fails, it renders nothing, which is the
    // same screen as "nothing waits": the false calm the console's own law
    // refuses (the dispatch lane beside it admits its own failed read in
    // words). The seat on a campus with no on-call is told nothing.
    const spy = vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      json({ detail: 'a stand-in server failure' }, 500))
    const view = render(<UnreadLine signedIn />)
    await waitFor(() => expect(spy).toHaveBeenCalledWith('/api/console/unread'))
    await waitFor(() => expect(view.queryByRole('status')).not.toBeNull())
  })
})
