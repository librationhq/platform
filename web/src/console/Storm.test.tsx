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
import { fireEvent, render, waitFor, within } from '@testing-library/react'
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
