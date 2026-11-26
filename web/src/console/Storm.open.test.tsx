/** THE OPEN ON THE QUEUE'S ROW (issue 892, round three of the attack) — the
 *  surface's witnesses. The desk reads a report on the queue; the same act
 *  that opens it under a page is offered there, beside her words, before
 *  any page. Each title names the property:
 *   - the click sends ONE open, to that row's own card, with an empty body;
 *   - once the server accepts it the row says it is opened, offers no
 *     second open, and her words stay shown once;
 *   - a refused open says the server's own words and keeps the button;
 *   - a report no ordinary member door can have made offers no open.
 *
 *  Every identity here is fictional. */
import { fireEvent, render, waitFor } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Storm } from './Storm'

const CARD = 'eeeeeeee-0000-4000-8000-0000000000d1'
const OTHER = 'eeeeeeee-0000-4000-8000-0000000000d2'
const WORDS = 'The stairwell light is out again tonight'

function row(card: string, channel: string, text: string) {
  const arrived = new Date(Date.now() - 8 * 60000).toISOString()
  return {
    card_id: card, base: 'received', resolve: 'none', protect: 'none',
    overlay: 'none', stale_pending: false,
    report_id: 'dddddddd-0000-4000-8000-0000000000d1',
    source_channel: channel, verification_tier: 'unverified',
    intake_priority: 'normal', intake_rank: 3, received_at: arrived,
    occurred_at: null, content_withheld: false, content_text: text,
    assist_state: 'raw', floored: false, card_created_at: arrived,
    content_shredded: false, report_count: 1,
  }
}

const json = (b: unknown, s = 200) => new Response(JSON.stringify(b), {
  status: s, headers: { 'Content-Type': 'application/json' } })

function wire(openAnswer: () => Response) {
  const posts: Array<{ url: string; body: unknown }> = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(((input: RequestInfo | URL,
                                                     init?: RequestInit) => {
    const url = typeof input === 'string' ? input
      : input instanceof URL ? input.href : input.url
    if (init?.method === 'POST') {
      posts.push({ url, body: init.body })
      return Promise.resolve(openAnswer())
    }
    return Promise.resolve(json({
      rows: [row(CARD, 'member_web', WORDS),
             row(OTHER, 'operator_console', 'A fictional desk note')],
      total: 2, assist_banner: null,
      backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null,
                 waiting_deferred: 0 },
    }))
  }) as typeof fetch)
  return posts
}

afterEach(() => { vi.restoreAllMocks() })

describe('issue 892 — the desk opens a report on the queue’s row', () => {
  it('one click opens that row’s card, once, with an empty body; the row then says it is opened', async () => {
    const posts = wire(() => json({ card_id: CARD, opened_by: 'dean-rivera',
                                    first: true, words: WORDS,
                                    withheld: false, shredded: false }))
    const view = render(<main className="console"><Storm /></main>)
    const buttons = await view.findAllByRole('button', { name: 'Open this report' })
    expect(buttons.length).toBe(1)
    fireEvent.click(buttons[0])
    await waitFor(() => expect(posts.length).toBe(1))
    expect(posts[0]).toEqual({ url: `/api/console/cards/${CARD}/open`, body: '{}' })
    await waitFor(() => expect(
      view.queryByRole('button', { name: 'Open this report' })).toBeNull())
    const card = view.getByText(WORDS).closest('.esccard')
    expect(card?.textContent).toContain('opened')
    expect(view.getAllByText(WORDS).length).toBe(1)
  })

  it('a refused open says the server’s own words and keeps the button', async () => {
    const posts = wire(() => json({ detail: 'a stand-in refusal' }, 404))
    const view = render(<main className="console"><Storm /></main>)
    fireEvent.click(await view.findByRole('button', { name: 'Open this report' }))
    await waitFor(() => expect(posts.length).toBe(1))
    await waitFor(() => expect(view.container.textContent).toContain('a stand-in refusal'))
    expect(view.getByRole('button', { name: 'Open this report' })).toBeTruthy()
    const card = view.getByText(WORDS).closest('.esccard')
    expect(card?.textContent).not.toContain('· opened')
  })

  it('a report no ordinary member door can have made offers no open', async () => {
    wire(() => json({}))
    const view = render(<main className="console"><Storm /></main>)
    await view.findAllByRole('button', { name: 'Open this report' })
    const desk = view.getByText('A fictional desk note').closest('.esccard')
    expect(desk?.querySelector('button')).toBeNull()
  })

  it('the open is offered only where the queue’s read says it can succeed', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({
      rows: [{ ...row(CARD, 'member_web', WORDS), openable: true, opened: false },
             { ...row(OTHER, 'member_web', 'A report from before the door mark'),
               openable: false, opened: false }],
      total: 2, assist_banner: null,
      backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null,
                 waiting_deferred: 0 },
    }))
    const view = render(<main className="console"><Storm /></main>)
    expect((await view.findAllByRole('button', { name: 'Open this report' })).length).toBe(1)
    const unmarked = view.getByText('A report from before the door mark').closest('.esccard')
    expect(unmarked?.querySelector('button')).toBeNull()
  })

  it('a report the queue’s read says was opened offers no open and says it is opened', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({
      rows: [{ ...row(CARD, 'member_sms', WORDS), openable: true, opened: true }],
      total: 1, assist_banner: null,
      backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null,
                 waiting_deferred: 0 },
    }))
    const view = render(<main className="console"><Storm /></main>)
    await view.findByText(WORDS)
    expect(view.queryByRole('button', { name: 'Open this report' })).toBeNull()
    expect(view.getByText(WORDS).closest('.esccard')?.textContent).toContain('opened')
  })

  it('a second seat’s open is told the report had already been opened', async () => {
    wire(() => json({ card_id: CARD, opened_by: 'dean-rivera', first: false,
                      words: WORDS, withheld: false, shredded: false }))
    const view = render(<main className="console"><Storm /></main>)
    fireEvent.click(await view.findByRole('button', { name: 'Open this report' }))
    await waitFor(() => expect(
      view.getByText(WORDS).closest('.esccard')?.textContent).toContain('already opened'))
    expect(view.container.textContent).not.toContain('dean-rivera')
  })
})
