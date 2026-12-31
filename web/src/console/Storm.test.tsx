/** Screen 2 · STORM — the queue's witnesses (R-4, the locked build).
 *
 *  §7.3 held where it matters MOST: this screen's calm ("no cards
 *  waiting") is the best possible news, so ONLY a successful read of
 *  the FULL contract — empty rows AND empty backlog AND no banner —
 *  may say it; a failed read, a null body, and a partial 200 each earn
 *  the amber admission. Plus: the whole-page honesty (banner verbatim,
 *  backlog arithmetic, shown-vs-total), the served order kept, the
 *  three content states, loading-is-nothing, and axe.
 */
import { act, fireEvent, render, waitFor, within } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Storm } from './Storm'

afterEach(() => {
  vi.restoreAllMocks()
})

const CALM_BACKLOG = {
  waiting: 0, waiting_tripwire: 0,
  oldest_enqueued_at: null, waiting_deferred: 0,
}

function row(over: Record<string, unknown> = {}) {
  return {
    card_id: 'c-1', base: 'triage_review', resolve: 'none',
    protect: 'none', overlay: 'none', stale_pending: false,
    report_id: 'r-1', source_channel: 'member_web',
    verification_tier: 'unverified', intake_priority: 'normal',
    intake_rank: 3, received_at: new Date().toISOString(),
    occurred_at: null, content_withheld: false,
    content_text: 'the hallway light is out', assist_state: 'understood',
    floored: false, card_created_at: new Date().toISOString(),
    content_shredded: false, report_count: 1, ...over,
  }
}

function page(over: Record<string, unknown> = {}) {
  return { rows: [row()], total: 1, backlog: CALM_BACKLOG,
           assist_banner: null, ...over }
}

function serve(body: unknown, status = 200) {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(
    new Response(JSON.stringify(body), { status }) as never,
  )
}

describe('§7.3 — a FAILED read is an amber admission, NEVER the calm', () => {
  it('admits the failure and does NOT say "no cards waiting"', async () => {
    serve({ detail: 'the store is unreachable' }, 503)
    const { container, getByRole } = render(<Storm />)
    await waitFor(() => {
      expect(getByRole('status').textContent).toContain('unreachable')
    })
    // the bold LEAD names the surface (the siblings' ratified shape) —
    // three stacked amber-capable surfaces make an unattributed
    // sentence ambiguous.
    expect(getByRole('status').textContent)
      .toContain('the queue could not be read')
    expect(container.textContent).not.toContain('no cards waiting')
  })

  it('admits a FALSY 200 body rather than a blank storm', async () => {
    serve(null)
    const { getByRole } = render(<Storm />)
    await waitFor(() => {
      expect(getByRole('status').textContent).toContain('no record')
    })
  })

  it('admits a 200 missing the contract (rows without total/backlog)',
    async () => {
      serve({ rows: [] })
      const { container, getByRole } = render(<Storm />)
      await waitFor(() => {
        expect(getByRole('status').textContent).toContain('no record')
      })
      expect(container.textContent).not.toContain('no cards waiting')
    })

  it('LOADING IS NOTHING (§7.2, DON\'T 10) — never a spinner sentence',
    async () => {
      vi.spyOn(globalThis, 'fetch').mockReturnValue(
        new Promise(() => {}) as never,
      )
      const { container } = render(<Storm />)
      expect(container.textContent).toBe('')
    })
})

describe('the queue, drawn whole in the ceremony\'s grammar', () => {
  it('keeps the SERVED order (the ascending-rank re-sort would flip it)',
    async () => {
      serve(page({
        rows: [
          row({ card_id: 'c-9', intake_rank: 9,
                content_text: 'water main burst' }),
          row({ card_id: 'c-1', intake_rank: 1,
                content_text: 'sticker on a door' }),
        ],
        total: 2,
      }))
      const { container } = render(<Storm />)
      await waitFor(() => {
        expect(container.textContent).toContain('water main burst')
      })
      // the PROVEN GROUND is pinned: an unwrapped row silently
      // re-creates the unledgered struct-on-field pair (pass-3's B1).
      expect(container.querySelector('.card.esccard')).not.toBeNull()
      const bodies = Array.from(
        container.querySelectorAll('.escwhy'),
      ).map((n) => n.textContent)
      // the fixture serves rank 9 FIRST, so the law-mimicking
      // ascending-rank client sort — the likeliest regression — flips
      // it and fails. (A descending or received_at sort is not pinned;
      // the implementation maps the array as served.)
      expect(bodies[0]).toContain('water main burst')
      expect(bodies[1]).toContain('sticker on a door')
    })

  it('renders the three content states as DIFFERENT FACTS — and the '
     + 'member\'s own act outranks the shield', async () => {
    serve(page({
      rows: [
        row({ card_id: 'c-a', content_text: 'words to read' }),
        row({ card_id: 'c-b', content_withheld: true,
              content_text: null }),
        row({ card_id: 'c-c', content_shredded: true,
              content_withheld: true, content_text: null }),
      ],
      total: 3,
    }))
    const { container } = render(<Storm />)
    await waitFor(() => {
      expect(container.textContent).toContain('words to read')
    })
    expect(container.textContent).toContain('content withheld')
    expect(container.textContent).toContain('erased their words')
  })

  it('says WHY the floor lifted a card (the warn kicker), the holds, '
     + 'and the pattern count', async () => {
    serve(page({
      rows: [row({ floored: true, overlay: 'engaged',
                   stale_pending: true, report_count: 6 })],
      total: 1,
    }))
    const { container } = render(<Storm />)
    await waitFor(() => {
      expect(container.textContent).toContain('§5.1a lifted this card')
    })
    expect(container.querySelector('.esc.high')).not.toBeNull()
    expect(container.textContent).toContain('overlay: engaged')
    expect(container.textContent).toContain('stale escalation open')
    expect(container.textContent).toContain('6 reports')
  })

  it('the BANNER rides verbatim and the BRIEF tells the whole '
     + 'arithmetic — shown, total, and the backlog behind the page',
    async () => {
      serve(page({
        rows: [row()],
        total: 5,
        assist_banner: 'AI assist degraded — raw triage',
        backlog: { waiting: 3, waiting_tripwire: 1,
                   oldest_enqueued_at: new Date().toISOString(),
                   waiting_deferred: 2 },
      }))
      const { container } = render(<Storm />)
      await waitFor(() => {
        expect(container.textContent)
          .toContain('AI assist degraded — raw triage')
      })
      const brief = container.querySelector('.stormbrief')!
      // Voice 1: a SENTENCE, its needs clause in the drawn register.
      expect(brief.textContent).toContain('5 cards waiting for a person')
      expect(brief.textContent).toContain('1 shown on this page')
      expect(brief.textContent).toContain('3 more submissions')
      expect(brief.textContent).toContain('(1 tripwire-tier)')
      expect(brief.textContent).toContain('2 of them damper-held')
      const needs = brief.querySelector('.needs')!
      expect(needs.textContent).toContain('5 cards waiting')
    })

  it('a non-empty BACKLOG forbids the calm even with zero rows',
    async () => {
      serve(page({
        rows: [], total: 0,
        backlog: { ...CALM_BACKLOG, waiting: 4 },
      }))
      const { container } = render(<Storm />)
      await waitFor(() => {
        expect(container.textContent).toContain('4 more submissions')
      })
      expect(container.textContent).not.toContain('no cards waiting')
    })

  it('the TRUE calm: only a successful, WHOLLY empty read says it',
    async () => {
      serve(page({ rows: [], total: 0 }))
      const { container } = render(<Storm />)
      await waitFor(() => {
        expect(container.textContent).toContain('no cards waiting')
      })
    })

  it('has no serious axe violations', async () => {
    serve(page())
    const { container } = render(<Storm />)
    await waitFor(() => {
      expect(container.textContent).toContain('hallway light')
    })
    const result = await axe.run(container)
    const serious = result.violations.filter(
      (v) => v.impact === 'serious' || v.impact === 'critical',
    )
    expect(serious).toEqual([])
  })
})

describe('PANEL-SITTING-1 — each waiting card links to its case room', () => {
  it('renders a keyboard-focusable .ghost link per card with encoded href and distinct accessible name',
    async () => {
      const idA = '11111111-2222-4333-8444-555555555501'
      const idSpecial = 'card/a&b=1#c?d'
      serve(page({
        rows: [
          row({ card_id: idA, content_text: 'north ramp light is out' }),
          row({ card_id: idSpecial, content_text: 'west door latch is jammed' }),
        ],
        total: 2,
      }))
      const { container } = render(<Storm />)
      await waitFor(() => {
        expect(container.textContent).toContain('north ramp light is out')
      })

      const cards = Array.from(container.querySelectorAll<HTMLElement>('.card.esccard'))
      expect(cards).toHaveLength(2)

      for (const [idx, expectedId] of [idA, idSpecial].entries()) {
        const link = within(cards[idx]).getByRole('link', { name: `Open card ${expectedId}` })
        expect(link.tagName).toBe('A')
        expect(link.classList.contains('ghost')).toBe(true)
        expect(link.tabIndex).toBe(0)
        const href = link.getAttribute('href')
        expect(href).toBe(`/console?card=${encodeURIComponent(expectedId)}`)
        expect(new URL(href!, 'https://example.edu').searchParams.get('card')).toBe(expectedId)
      }

      const result = await axe.run(container)
      const serious = result.violations.filter(
        (v) => v.impact === 'serious' || v.impact === 'critical',
      )
      expect(serious).toEqual([])
    })

  it('keeps the case-room link across floored, withheld, and shredded rows', async () => {
    serve(page({
      rows: [
        row({ card_id: 'c-floor', floored: true, content_text: 'floored report' }),
        row({ card_id: 'c-shield', content_withheld: true, content_text: null }),
        row({ card_id: 'c-shred', content_shredded: true, content_withheld: true, content_text: null }),
      ],
      total: 3,
    }))
    const { container } = render(<Storm />)
    await waitFor(() => {
      expect(container.textContent).toContain('floored report')
    })

    for (const id of ['c-floor', 'c-shield', 'c-shred']) {
      const link = within(container).getByRole('link', { name: `Open card ${id}` })
      expect(link.getAttribute('href')).toBe(`/console?card=${encodeURIComponent(id)}`)
    }
  })

  it('renders no card link in the calm or refused states', async () => {
    serve(page({ rows: [], total: 0 }))
    const calm = render(<Storm />)
    await waitFor(() => {
      expect(calm.container.textContent).toContain('no cards waiting')
    })
    expect(calm.queryByRole('link')).toBeNull()
    calm.unmount()

    serve({ detail: 'the store is unreachable' }, 503)
    const refused = render(<Storm />)
    await waitFor(() => {
      expect(refused.getByRole('status').textContent).toContain('unreachable')
    })
    expect(refused.queryByRole('link')).toBeNull()
  })

  it('intercepts unmodified primary clicks via onOpenCard without full reload, and lets modified/middle clicks navigate natively',
    async () => {
      const id = '11111111-2222-4333-8444-555555555509'
      const onOpenCard = vi.fn()
      serve(page({
        rows: [row({ card_id: `  ${id}  `, content_text: 'east stairwell handrail loose' })],
        total: 1,
      }))
      const { container } = render(<Storm onOpenCard={onOpenCard} />)
      await waitFor(() => {
        expect(container.textContent).toContain('east stairwell handrail loose')
      })

      const link = within(container).getByRole('link', { name: `Open card ${id}` })
      expect(link.getAttribute('href')).toBe(`/console?card=${encodeURIComponent(id)}`)

      // Modified or non-primary clicks must NOT preventDefault or invoke onOpenCard
      for (const init of [
        { button: 0, ctrlKey: true },
        { button: 0, metaKey: true },
        { button: 0, shiftKey: true },
        { button: 0, altKey: true },
        { button: 1 },
      ]) {
        const ev = new MouseEvent('click', { bubbles: true, cancelable: true, ...init })
        link.dispatchEvent(ev)
        expect(ev.defaultPrevented).toBe(false)
      }
      expect(onOpenCard).not.toHaveBeenCalled()

      // Already-prevented click is ignored
      const alreadyPrevented = new MouseEvent('click', { bubbles: true, cancelable: true, button: 0 })
      alreadyPrevented.preventDefault()
      link.dispatchEvent(alreadyPrevented)
      expect(onOpenCard).not.toHaveBeenCalled()

      // Unmodified primary click calls preventDefault and invokes onOpenCard with trimmed card_id
      const primary = new MouseEvent('click', { bubbles: true, cancelable: true, button: 0 })
      link.dispatchEvent(primary)
      expect(primary.defaultPrevented).toBe(true)
      expect(onOpenCard).toHaveBeenCalledExactlyOnceWith(id)
    })

  it('omits the .actrow card link when card_id is empty, whitespace-only, dot-segment, or non-string',
    async () => {
      serve(page({
        rows: [
          row({ card_id: '', content_text: 'empty card id row' }),
          row({ card_id: '   ', content_text: 'blank card id row' }),
          row({ card_id: '.', content_text: 'dot card id row' }),
          row({ card_id: '..', content_text: 'dotdot card id row' }),
          row({ card_id: null, content_text: 'null card id row' }),
          row({ card_id: 42, content_text: 'numeric card id row' }),
        ],
        total: 6,
      }))
      const { container } = render(<Storm onOpenCard={vi.fn()} />)
      await waitFor(() => {
        expect(container.textContent).toContain('empty card id row')
      })

      expect(container.querySelectorAll('.card.esccard')).toHaveLength(6)
      expect(container.querySelectorAll('.actrow')).toHaveLength(0)
      expect(within(container).queryAllByRole('link')).toHaveLength(0)

      // Standalone mount without onOpenCard does not suppress default link navigation
      const validId = '11111111-2222-4333-8444-555555555510'
      serve(page({ rows: [row({ card_id: validId, content_text: 'standalone valid card' })], total: 1 }))
      const standalone = render(<Storm />)
      await waitFor(() => {
        expect(standalone.container.textContent).toContain('standalone valid card')
      })
      const link = within(standalone.container).getByRole('link', { name: `Open card ${validId}` })
      const ev = new MouseEvent('click', { bubbles: true, cancelable: true, button: 0 })
      fireEvent(link, ev)
      expect(ev.defaultPrevented).toBe(false)
    })
})

// ── W-1 · a LIST-shaped `detail` is no sentence (doors 4466 A5, 4472 A1) ────
//
// A validation 422's `detail` is a LIST (`[{type, loc, msg}]`, U2f/U2g), and a
// reader written `body?.detail || …` put it on screen as "[object Object]".
// Only a STRING detail is the server's own words; a list earns the reader's
// EXISTING fallback, unchanged. Each leg: `[leg, body, status, shown]`.
const SERVER_SAID = 'this was refused for a reason the server names'
const refusalLegs = (fallback: string): Array<[string, unknown, number, string]> => [
  ['a LIST detail earns the existing fallback',
   { detail: [{ type: 'missing', loc: ['body'], msg: 'Invalid input.' }] },
   422, fallback],
  ['a STRING detail is still the server\'s own words',
   { detail: SERVER_SAID }, 409, SERVER_SAID],
]

describe('W-1 — a LIST detail is no sentence, never "[object Object]"', () => {
  it.each(refusalLegs('the read failed (422)'))(
    'the queue read: %s', async (_leg, body, status, shown) => {
      serve(body, status)
      const { getByRole } = render(<Storm />)
      await waitFor(() =>
        expect(getByRole('status').textContent).toContain(shown))
      expect(getByRole('status').textContent).not.toContain('[object Object]')
    })
})

// ── Issue 1484 · a way to the cards after the first page ─────────────────────────
describe('Show more cards', () => {
  type Answer = (body: unknown, status?: number) => Promise<void>
  /** The first read answers with `first`; each later one waits in `asked`. */
  async function open(first: unknown) {
    const asked: Array<{ url: URL; answer: Answer }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = new URL(String(input), 'https://example.edu')
      if (!url.search) return Promise.resolve(new Response(JSON.stringify(first)))
      return new Promise((resolve) => {
        asked.push({
          url,
          answer: async (body, status = 200) => {
            await act(async () => resolve(new Response(JSON.stringify(body), { status })))
            await waitFor(() => expect(view.container.querySelector('[aria-disabled]')).toBeNull())
          },
        })
      })
    })
    const view = render(<Storm />)
    await waitFor(() => expect(view.container.querySelector('.stormbrief')).not.toBeNull())
    return {
      ...view,
      asked,
      cards: () => [...view.container.querySelectorAll('.escwhy')].map((n) => n.textContent),
      /** The cards and what is said among and below them, in the order of the page. */
      order: () => [...view.container.querySelectorAll('.escwhy, [role=status]')]
        .map((n) => n.textContent).filter(Boolean),
      brief: () => view.container.querySelector('.stormbrief')!.textContent,
      more: () => view.queryByRole('button', { name: 'Show more cards' }),
    }
  }
  const cards = (...names: string[]) =>
    names.map((n) => row({ card_id: n, content_text: n, intake_rank: 5 }))
  const FAILED = 'More cards could not be read, and new cards may stand ahead of these.'
    + ' Press again, or open the page again.'
  const ONE = '1 card now stands ahead of these and is not on this page.'
    + ' Open the page again to look for it; it can also stand behind the button there.'
  const many = (n: number) => `${n} cards now stand ahead of these and are not on this page.`
    + ' Open the page again to look for them; they can also stand behind the button there.'

  it('asks once per press, after the last card, and adds what comes below', async () => {
    const at = '2026-12-29T10:00:00.123456+05:30'
    const first = cards('a', 'b')
    first[1].card_created_at = at
    const page1 = page({ rows: first, total: 5 })
    const s = await open(page1)
    expect(s.brief()).toBe('5 cards waiting for a person, 2 shown on this page.')
    expect(s.asked).toHaveLength(0)
    const old = s.container.querySelectorAll('.esccard')[1]
    const region = s.container.querySelector('.stormbrief')!

    s.more()!.focus()
    fireEvent.click(s.more()!)
    fireEvent.click(s.more()!)
    expect(s.asked).toHaveLength(1)
    expect(Object.fromEntries(s.asked[0].url.searchParams)).toEqual({
      after_rank: '5', after_created_at: at, after_card_id: 'b',
    })
    expect(s.more()!.getAttribute('aria-disabled')).toBe('true')
    expect(s.cards()).toEqual(['a', 'b'])

    await s.asked[0].answer(page({ rows: cards('c', 'd'), total: 3, ahead: ['a', 'b'] }))
    expect(s.cards()).toEqual(['a', 'b', 'c', 'd'])
    expect(s.container.querySelectorAll('.esccard')[1]).toBe(old)
    expect(s.brief()).toBe('4 cards shown on this page, 1 more behind the button below.')
    expect(document.activeElement).toBe(s.more())

    fireEvent.click(s.more()!)
    expect(s.asked[1].url.searchParams.get('after_card_id')).toBe('d')
    await s.asked[1].answer(page({ rows: cards('e'), total: 1, ahead: ['a', 'b', 'c', 'd'] }))
    expect(s.more()).toBeNull()
    expect(document.activeElement).toBe(s.container.querySelectorAll('.esccard')[4])
    // The region that was there before the presses says it: a screen reader is told of the last cards too.
    expect(s.container.querySelector('.stormbrief')).toBe(region)
    expect(region.getAttribute('aria-live')).toBe('polite')
    expect(s.brief()).toBe('5 cards waiting for a person.')
  })

  it.each([['engaged', '0'], ['contact_attempted', '0'], ['handoff_confirmed', '1'], ['none', '1']])(
    'goes on after a last card with the hold %s from rank %s', async (overlay, rank) => {
      const last = row({ card_id: 'a', overlay, intake_rank: 1 })
      const s = await open(page({ rows: [last], total: 2 }))
      fireEvent.click(s.more()!)
      expect(s.asked[0].url.searchParams.get('after_rank')).toBe(rank)
    })

  // The page has `a` and `b`; the place is `b`; `c` is the next card and `d` waits behind it.
  it.each<[string, string[], string[], number, string]>([
    ['nothing happened', ['c'], ['a', 'b'], 3, ''],
    ['one came in ahead', ['c'], ['a', 'b', 'new'], 4, ONE],
    ['one rose past her place', ['c'], ['a', 'b', 'd'], 4, ONE],
    ['one of hers was closed', ['c'], ['b'], 2, ''],
    ['one of hers fell and comes again', ['c', 'a'], ['b'], 3, ''],
    ['all four at once', ['c', 'a'], ['new', 'd', 'e'], 5, many(3)],
  ])('%s: draws each card once and says how many stand ahead', async (_n, rows, ahead, waiting, said) => {
    const s = await open(page({ rows: cards('a', 'b'), total: 4 }))
    const told = s.getAllByRole('status')[0]
    expect(told.textContent).toBe('')
    s.more()!.focus()
    fireEvent.click(s.more()!)
    await s.asked[0].answer(page({ rows: cards(...rows), total: rows.length, ahead }))
    expect(s.cards()).toEqual(['a', 'b', 'c'])
    expect(s.brief()).toBe(`${waiting} cards waiting for a person${waiting > 3 ? ', 3 shown on this page' : ''}.`)
    expect(s.more()).toBeNull()
    expect(s.queryAllByRole('status').map((n) => n.textContent)).toEqual(said ? [said] : [])
    // The region that was there before the press speaks, and has the focus the button lost.
    if (said) expect(document.activeElement).toBe(told)
  })

  it('says how many wait behind the button when cards on the page were closed, also after a failure', async () => {
    const s = await open(page({ rows: cards('a', 'b', 'c'), total: 9 }))
    fireEvent.click(s.more()!)
    // `a` and `b` were closed; four wait behind `d`.
    await s.asked[0].answer(page({ rows: cards('d'), total: 5, ahead: ['c'] }))
    const said = '4 cards shown on this page, 4 more behind the button below.'
    expect(s.brief()).toBe(said)
    fireEvent.click(s.more()!)
    await s.asked[1].answer(null, 503)
    expect(s.brief()).toBe(said)
  })

  it.each([
    [3, 2, 'more submissions wait to become cards, 2 of them damper-held', 'more submissions wait behind it, 2 of them damper-held'],
    [3, 0, 'more submissions wait to become cards', 'more submissions wait behind it'],
    [1, 1, 'more submission waits to become a card, 1 of them damper-held', 'more submission waits behind it, 1 of them damper-held'],
    [1, 0, 'more submission waits to become a card', 'more submission waits behind it'],
  ])('says of %i submissions, %i held, that they wait to become cards only while cards are behind the button', async (
    waiting, held, between, today,
  ) => {
    const backlog = { ...CALM_BACKLOG, waiting, waiting_deferred: held }
    const s = await open(page({ rows: cards('a'), total: 3, backlog }))
    expect(s.brief()).toBe(`3 cards waiting for a person, 1 shown on this page — and ${waiting} ${today}.`)
    fireEvent.click(s.more()!)
    await s.asked[0].answer(page({ rows: cards('b'), total: 2, ahead: ['a'], backlog }))
    expect(s.brief()).toBe(`2 cards shown on this page, 1 more behind the button below — and ${waiting} ${between}.`)
    fireEvent.click(s.more()!)
    await s.asked[1].answer(page({ rows: cards('c'), total: 1, ahead: ['a', 'b'], backlog }))
    expect(s.brief()).toBe(`3 cards waiting for a person — and ${waiting} ${today}.`)
  })

  it('keeps saying that cards stand ahead when a later press fails, and says a new number once', async () => {
    const s = await open(page({ rows: cards('a'), total: 9 }))
    const told = s.getAllByRole('status')[0]
    const statuses = () => s.queryAllByRole('status').map((n) => n.textContent).filter(Boolean)
    fireEvent.click(s.more()!)
    await s.asked[0].answer(page({ rows: cards('b'), total: 8, ahead: ['a', 'x'] }))
    const one = told.textContent
    expect(one).toBe(ONE)
    fireEvent.click(s.more()!)
    await s.asked[1].answer({ detail: 'the queue took too long to read' }, 503)
    expect(statuses()).toEqual([one, FAILED])
    fireEvent.click(s.more()!)
    await s.asked[2].answer(page({ rows: cards('c'), total: 7, ahead: ['a', 'b', 'x', 'y'] }))
    expect(told.isConnected).toBe(true)
    expect(statuses()).toEqual([told.textContent])
    expect(told.textContent).toContain('2 cards now stand ahead')
    expect(s.brief()).not.toContain('ahead')
  })

  it('says it between the last card she had and the first new one, after each press at the newest', async () => {
    const s = await open(page({ rows: cards('a', 'b'), total: 9 }))
    const had = [...s.container.querySelectorAll('.esccard')]
    expect(s.order()).toEqual(['a', 'b'])
    fireEvent.click(s.more()!)
    await s.asked[0].answer(page({ rows: cards('c', 'd'), total: 7, ahead: ['a', 'b', 'x'] }))
    expect(s.order()).toEqual(['a', 'b', ONE, 'c', 'd'])
    had.push(...[...s.container.querySelectorAll('.esccard')].slice(2))
    fireEvent.click(s.more()!)
    await s.asked[1].answer(page({ rows: cards('e'), total: 5, ahead: ['a', 'b', 'c', 'd', 'x', 'y'] }))
    expect(s.order()).toEqual(['a', 'b', 'c', 'd', many(2), 'e'])
    const now = s.container.querySelectorAll('.esccard')
    had.forEach((card, i) => expect(now[i] === card).toBe(true))
    fireEvent.click(s.more()!)
    await s.asked[2].answer(null, 503)
    expect(s.order()).toEqual(['a', 'b', 'c', 'd', many(2), 'e', FAILED])
  })

  it('does not promise that the page opened again shows what stands ahead: in a flood it cannot', async () => {
    const had = Array.from({ length: 200 }, (_, i) => `had-${i}`)
    const flood = Array.from({ length: 201 }, (_, i) => `new-${i}`)
    const s = await open(page({ rows: cards(...had), total: 201 }))
    fireEvent.click(s.more()!)
    await s.asked[0].answer(page({ rows: cards('last'), total: 1, ahead: [...flood, ...had] }))
    expect(s.order()).toEqual([...had, many(201), 'last'])
  })

  it.each([
    ['a refusal', { detail: 'the queue took too long to read' }, 503],
    ['an answer that does not say what stands ahead', page({ rows: cards('c'), total: 1 }), 200],
    ['an empty answer', null, 200],
  ])('says beside the button that %s brought no cards, and can be pressed again', async (_n, body, status) => {
    const s = await open(page({ rows: cards('a', 'b'), total: 3 }))
    const region = within(s.more()!.parentElement!).getByRole('status')
    expect(region.textContent).toBe('')
    fireEvent.click(s.more()!)
    await s.asked[0].answer(body, status)
    expect(region.textContent).toBe(FAILED)
    expect(s.cards()).toEqual(['a', 'b'])
    expect(s.brief()).toBe('3 cards waiting for a person, 2 shown on this page.')
    expect(s.more()!.parentElement!.textContent).toBe(`Show more cards${FAILED}`)

    fireEvent.click(s.more()!)
    expect(s.container.textContent).not.toContain(FAILED)
    await s.asked[1].answer(page({ rows: cards('c'), total: 1, ahead: ['a', 'b'] }))
    expect(s.cards()).toEqual(['a', 'b', 'c'])
  })

  it.each([['the panel below', 200], ['the button', 0]])(
    'when new cards come, %s keeps its place under her', async (aim, scrolled) => {
      const s = await open(page({ rows: cards('a', 'b'), total: 4 }))
      const below = document.body.appendChild(document.createElement('button'))
      vi.spyOn(below, 'getBoundingClientRect')
        .mockImplementation(() => new DOMRect(0, s.cards().length * 100))
      const scrollBy = vi.spyOn(window, 'scrollBy').mockImplementation(() => {})
      fireEvent.click(s.more()!)
      fireEvent.mouseOver(aim === 'the button' ? s.more()! : below)
      await s.asked[0].answer(page({ rows: cards('c', 'd'), total: 2, ahead: ['a', 'b'] }))
      below.remove()
      expect(s.cards()).toHaveLength(4)
      expect(scrollBy.mock.calls).toEqual(scrolled ? [[{ top: scrolled, behavior: 'instant' }]] : [])
    })

  it.each([['the words that the answer takes away', 0], ['the sentence about cards ahead', 1]])(
    'when %s cannot keep its place, the last card shown does', async (_n, pressed) => {
      const s = await open(page({ rows: cards('a'), total: 9 }))
      if (pressed) {
        fireEvent.click(s.more()!)
        await s.asked[0].answer(page({ rows: cards('b'), total: 8, ahead: ['a', 'x'] }))
      }
      const under = pressed ? s.getAllByRole('status')[0] : s.container.querySelector('.needs')!
      const last = [...s.container.querySelectorAll('.esccard')].at(-1)!
      vi.spyOn(under, 'getBoundingClientRect')
        .mockImplementation(() => new DOMRect(0, under.isConnected ? s.cards().length * 300 : 0))
      vi.spyOn(last, 'getBoundingClientRect').mockImplementation(() => new DOMRect(0, s.cards().length * 10))
      const scrollBy = vi.spyOn(window, 'scrollBy').mockImplementation(() => {})
      fireEvent.click(s.more()!)
      fireEvent.mouseOver(under)
      await s.asked[pressed].answer(page({ rows: cards('c'), total: 7, ahead: ['a', 'b', 'x'] }))
      expect(scrollBy.mock.calls).toEqual([[{ top: 10, behavior: 'instant' }]])
    })

  it('names the raw triage that began after the page was read', async () => {
    const s = await open(page({ rows: cards('a'), total: 2 }))
    fireEvent.click(s.more()!)
    const assist_banner = 'AI assist degraded — raw triage'
    await s.asked[0].answer(page({ rows: cards('b'), total: 1, ahead: ['a'], assist_banner }))
    expect(s.getByRole('status').textContent).toBe(assist_banner)
  })

  it('has no button when every card is on the page', async () => {
    const s = await open(page())
    expect(s.more()).toBeNull()
    expect(s.brief()).toBe('1 card waiting for a person.')
  })

  it('has no serious axe violations with the failure on screen', async () => {
    const s = await open(page({ rows: cards('a'), total: 2 }))
    fireEvent.click(s.more()!)
    await s.asked[0].answer(null, 500)
    const { violations } = await axe.run(s.container)
    expect(violations.filter((v) => v.impact === 'serious' || v.impact === 'critical')).toEqual([])
  })
})
