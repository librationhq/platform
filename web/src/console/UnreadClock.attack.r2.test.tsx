/** THE ATTACK ON THE UNREAD-REPORT CLOCK'S CONSOLE, ROUND TWO (issue 892,
 *  slice one; pull request 938). BLOCKING.
 *
 *  Only the explicit open stops the clock, and the console offers that act in
 *  one place: the button under an unread page in the dispatch lane, which
 *  exists only once the on-call has been paged. The queue shows a signed-in
 *  seat her words from the moment she arrives, on the same console page as
 *  every act a seat works the card with, and offers no open. So no seat can
 *  open a report before it pages: a desk that reads every report as it comes
 *  and works it (assigns it, attempts contact, confirms a handoff) still has
 *  the on-call paged at 15 minutes about each one not yet closed, with
 *  "Nobody has opened this report" beside it. The founder was shown "a page
 *  for reports the desk has not opened yet"; as built the desk cannot open
 *  one before its page. The on-call learns to read past the page that
 *  matters; the desk is told nobody opened what it read.
 *
 *  Every identity here is fictional. */
import { fireEvent, render, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { router } from '../router'

const OPERATOR = {
  operator_id: '00000000-0000-4000-8000-0000000000aa',
  handle: 'dean-rivera',
  display_name: 'Dean Rivera',
  tenant_id: '00000000-0000-4000-8000-000000000001',
  seat: 'Meridian Ridge University (synthetic) · Dean Rivera',
}
const CARD = 'eeeeeeee-0000-4000-8000-0000000000c1'
const WORDS = 'He hit me last night and he is outside now'

const json = (b: unknown, s = 200) => new Response(JSON.stringify(b), {
  status: s, headers: { 'Content-Type': 'application/json' } })

/** A signed-in console, eight minutes after her report arrived: the queue
 *  lists it with her words; nothing has paged yet, so the dispatch lane is
 *  calm and the unread line silent. */
function consoleWithHerReport() {
  const posts: string[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(((input: RequestInfo | URL,
                                                     init?: RequestInit) => {
    const url = typeof input === 'string' ? input
      : input instanceof URL ? input.href : input.url
    if (init?.method === 'POST') {
      posts.push(url)
      return Promise.resolve(json({ card_id: CARD, opened_by: OPERATOR.handle,
                                    first: true }))
    }
    if (url.includes('/session/whoami')) return Promise.resolve(json(OPERATOR))
    if (url.endsWith('/report')) {
      return Promise.resolve(json({ words: WORDS, withheld: false,
                                    shredded: false }))
    }
    if (url.includes('/escalations')) return Promise.resolve(json({ escalations: [] }))
    if (url.includes('/quarantine')) return Promise.resolve(json({ quarantined: [] }))
    if (url.includes('/console/unread')) {
      return Promise.resolve(json({ unpaged: 0, line: null }))
    }
    if (url.includes('/console/dispatch')) {
      return Promise.resolve(json({ pages: [], assignments: [], unread: [] }))
    }
    if (url.includes('/console/queue')) {
      const arrived = new Date(Date.now() - 8 * 60000).toISOString()
      return Promise.resolve(json({
        rows: [{
          card_id: CARD, base: 'received', resolve: 'none', protect: 'none',
          overlay: 'none', stale_pending: false,
          report_id: 'dddddddd-0000-4000-8000-0000000000c1',
          source_channel: 'member_sms', verification_tier: 'unverified',
          intake_priority: 'normal', intake_rank: 3, received_at: arrived,
          occurred_at: null, content_withheld: false, content_text: WORDS,
          assist_state: 'raw', floored: false, card_created_at: arrived,
          content_shredded: false, report_count: 1,
        }],
        total: 1, assist_banner: null,
        backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null,
                   waiting_deferred: 0 },
      }))
    }
    return Promise.resolve(json({ sends_open: true, thrown_by: null, reason: null }))
  }) as typeof fetch)
  return posts
}

afterEach(() => { vi.restoreAllMocks() })

describe('issue 892 attack, round two — a seat shown her words can open her report', () => {
  it('the console offers the open to a seat working her card, before any page', async () => {
    const posts = consoleWithHerReport()
    // her card open in the case room too (`?card=`), so an open offered
    // there or on the queue's row would answer this alike
    router.update({ history: createMemoryHistory({
      initialEntries: [`/console?card=${CARD}`] }) })
    const view = render(<RouterProvider router={router} />)
    // the precondition: a signed-in seat has her words on the console
    await waitFor(() => expect(
      (view.container.textContent ?? '').includes(WORDS)).toBe(true))
    // the change's own act, offered anywhere on the console for her card
    const offers = view.queryAllByRole('button', { name: /open this report/i })
    expect(offers.length,
      'no seat can open a report before it pages: the open is offered only '
      + 'under an unread page').toBeGreaterThan(0)
    fireEvent.click(offers[0])
    await waitFor(() => expect(posts).toContain(`/api/console/cards/${CARD}/open`))
  })
})
