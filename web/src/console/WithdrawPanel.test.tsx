// SEAM 2 (issue 563) — APPROVED-NOTICE RECALL IN THE CASE-ROOM.
//
// `Holds.tsx` tells operators an approved notice is recalled in the case-room,
// and `POST /api/console/notices/{notice_id}/withdraw` exists behind
// `require_operator` (safety fork 1, founder ruling 2026-08-12). These
// witnesses drive the recall through `<CaseRoom />` (the public entry point)
// and break each claim: state gating, visible-reason arming, 900ms hold
// ceremony (pointer and Space, never Enter), wire contract (reason only, no
// actor field), reload + draft clearing on success, in-flight deduplication,
// W-1 guarded refusal/error handling (409, 403, 422 list, 500, 401, network)
// without losing the typed draft, row-unique issue 1090 accessible names across
// multiple approved notices, and axe accessibility.
import { fireEvent, render, waitFor, within } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CaseRoom, HOLD_MS } from './CaseRoom'
import type { CardNotice, CardNotices, Seat } from './CaseRoom'
import { Drafts, SessionEnds, useSeatMemory } from './session'

const CARD = '11111111-2222-4333-8444-555555555555'
const N1 = 'aaaaaaaa-0000-4000-8000-000000000001'
const N2 = 'aaaaaaaa-0000-4000-8000-000000000002'
const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }

function approvedNotice(over: Partial<CardNotice> = {}): CardNotice {
  return {
    notice_id: N1,
    state: 'approved',
    owner_ref: 'ops-lead',
    urgency: 'urgent',
    harm_correction: false,
    expiry: '2026-08-14T20:00:00.000Z',
    approval: {
      approver_ref: 'dean-okonkwo',
      reason: 'the outage affects Cadwell Commons',
      approved_at: '2026-08-12T20:14:41.000Z',
    },
    recipient_count: 143,
    deliveries: [],
    confession: null,
    words: {
      source: 'signed_artifact',
      body: 'Campus notice about Cadwell Commons. Use the Hargrove Hall '
        + 'entrance until this is cleared. — Meridian Ridge College',
      refusal: null,
      instruction: 'Use the Hargrove Hall entrance until this is cleared.',
    },
    ...over,
  }
}

function notices(list: CardNotice[]): CardNotices {
  return { card_id: CARD, notices: list }
}

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function mockWithdrawWire(
  initial: CardNotice[],
  afterWithdraw: CardNotice[] = initial.map((n) => ({ ...n, state: 'withdrawn', approval: null })),
) {
  let withdrawn = false
  const calls: Array<{ url: string; init?: RequestInit }> = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string, init?: RequestInit) => {
    const u = String(url)
    calls.push({ url: u, init })
    if (u.includes('/withdraw')) {
      withdrawn = true
      return Promise.resolve(json({
        notice_id: N1,
        state: 'withdrawn',
        held_rows_withdrawn: 0,
        withdrawn_by: SEAT.handle,
      }))
    }
    return Promise.resolve(json(notices(withdrawn ? afterWithdraw : initial)))
  }) as typeof fetch)
  return calls
}

async function mountRoom(list: CardNotice[], seat: Seat | null = SEAT) {
  const calls = mockWithdrawWire(list)
  const view = render(
    <main className="console">
      <CaseRoom cardId={CARD} seat={seat} />
    </main>,
  )
  await waitFor(() =>
    expect(view.container.querySelector('.casenote')).toBeTruthy())
  return { ...view, calls }
}

afterEach(() => {
  vi.restoreAllMocks()
})

describe('Seam #2 — approved-notice recall in CaseRoom', () => {
  it('renders the withdraw panel ONLY for state === "approved"', async () => {
    const { container, unmount } = await mountRoom([approvedNotice()])
    expect(container.querySelector('.withdrawact')).toBeTruthy()
    expect(container.querySelector('.withdrawact .signhold')).toBeTruthy()
    expect(container.textContent).toContain('Hold to withdraw')
    // Neither SignPanel nor RefusePanel appears on an approved notice.
    expect(container.querySelector('.theact:not(.withdrawact)')).toBeNull()
    expect(container.querySelector('.refuseact')).toBeNull()
    unmount()

    for (const state of [
      'draft', 'pending_approval', 'dispatching', 'notice_active',
      'notice_resolved', 'expired', 'withdrawn', 'rejected', 'dispatch_expired',
    ]) {
      const view = await mountRoom([approvedNotice({ state })])
      expect(view.container.querySelector('.withdrawact'), state).toBeNull()
      expect(view.container.textContent, state).not.toContain('Hold to withdraw')
      view.unmount()
    }
  })

  it('offers NO withdraw control when signed out (DON\'T 11 / §5.9)', async () => {
    const { container } = await mountRoom([approvedNotice()], null)
    const panel = container.querySelector('.withdrawact')!
    expect(panel).toBeTruthy()
    expect(panel.querySelector('.signhold')).toBeNull()
    expect(panel.querySelector('.reasonin')).toBeNull()
    expect(panel.textContent).toContain('Asking is free')
    expect(panel.textContent).toContain('Sign in to withdraw this notice')
  })

  it('requires a visible character to arm — refuses empty and invisible reasons', async () => {
    const { container } = await mountRoom([approvedNotice()])
    const input = container.querySelector('.withdrawact .reasonin') as HTMLInputElement
    const btn = container.querySelector('.withdrawact .signhold') as HTMLButtonElement
    expect(btn.disabled).toBe(true)

    for (const invisible of ['', '   ', '\u200b', '\u200d', '\ufeff', '\u3000', '\u200b \ufeff']) {
      fireEvent.change(input, { target: { value: invisible } })
      expect(btn.disabled, JSON.stringify(invisible)).toBe(true)
    }

    fireEvent.change(input, { target: { value: 'wrong entrance named in the draft' } })
    expect(btn.disabled).toBe(false)
  })

  it('enforces the 900ms hold ceremony: pointer-hold or Space-hold, never Enter or early release', async () => {
    expect(HOLD_MS).toBe(900)
    const { container, calls } = await mountRoom([approvedNotice()])
    const input = container.querySelector('.withdrawact .reasonin')!
    const btn = container.querySelector('.withdrawact .signhold')!
    const ring = container.querySelector('.withdrawact .holdring')!
    expect(ring.hasAttribute('data-safety-motion')).toBe(true)
    expect(btn.querySelector('small')!.textContent).toContain('withdrawn by Dean Rivera')
    expect(btn.querySelector('small')!.textContent).toContain('reason required')
    expect(btn.querySelector('small')!.textContent).toContain('sealed')

    fireEvent.change(input, { target: { value: 'facilities confirmed the door is open' } })

    // Enter must never trigger holding or POST.
    fireEvent.keyDown(btn, { key: 'Enter' })
    await new Promise((r) => setTimeout(r, HOLD_MS + 120))
    expect(calls.filter((c) => c.url.includes('/withdraw'))).toHaveLength(0)
    expect(btn.className).not.toContain('holding')

    // Early pointer release commits nothing.
    fireEvent.pointerDown(btn)
    expect(btn.className).toContain('holding')
    fireEvent.pointerUp(btn)
    expect(btn.className).not.toContain('holding')
    await new Promise((r) => setTimeout(r, HOLD_MS + 120))
    expect(calls.filter((c) => c.url.includes('/withdraw'))).toHaveLength(0)

    // Early Space release commits nothing.
    fireEvent.keyDown(btn, { key: ' ' })
    expect(btn.className).toContain('holding')
    fireEvent.keyUp(btn, { key: ' ' })
    await new Promise((r) => setTimeout(r, HOLD_MS + 120))
    expect(calls.filter((c) => c.url.includes('/withdraw'))).toHaveLength(0)
  })

  it('POSTs { reason } (and no actor field) on full hold, then reloads the case to withdrawn', async () => {
    const { container, calls } = await mountRoom([approvedNotice()])
    fireEvent.change(container.querySelector('.withdrawact .reasonin')!, {
      target: { value: 'wrong entrance named — recalling before dispatch' },
    })
    fireEvent.pointerDown(container.querySelector('.withdrawact .signhold')!)

    const post = await waitFor(() => {
      const hit = calls.find((c) => c.url.includes('/withdraw'))
      expect(hit).toBeTruthy()
      return hit!
    }, { timeout: HOLD_MS * 3 })

    expect(post.url).toBe(`/api/console/notices/${N1}/withdraw`)
    expect(post.init?.method).toBe('POST')
    const body = JSON.parse(String(post.init?.body))
    expect(body).toEqual({ reason: 'wrong entrance named — recalling before dispatch' })
    expect(JSON.stringify(body)).not.toContain(SEAT.handle)
    expect(Object.keys(body)).toEqual(['reason'])

    // Reload happened and the surface now reflects the server's withdrawn state.
    await waitFor(() => {
      expect(container.querySelector('.casenote > .notekick')?.textContent)
        .toBe('withdrawn before it flew · urgent')
    })
    expect(container.querySelector('.withdrawact')).toBeNull()
    expect(calls.filter((c) => c.url.endsWith(`/cards/${CARD}/notices`))).toHaveLength(2)
  })

  it('commits via Space-hold as well as pointer-hold', async () => {
    const { container, calls } = await mountRoom([approvedNotice()])
    fireEvent.change(container.querySelector('.withdrawact .reasonin')!, {
      target: { value: 'keyboard recall confirmation' },
    })
    fireEvent.keyDown(container.querySelector('.withdrawact .signhold')!, { key: ' ' })
    await waitFor(() => {
      expect(calls.some((c) => c.url.includes('/withdraw'))).toBe(true)
    }, { timeout: HOLD_MS * 3 })
  })

  it('disarms while in flight and prevents duplicate POSTs', async () => {
    let settle!: (r: Response) => void
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string, init?: RequestInit) => {
      const u = String(url)
      if (init?.method === 'POST') {
        posts.push(u)
        return new Promise<Response>((resolve) => { settle = resolve })
      }
      return Promise.resolve(json(notices([approvedNotice()])))
    }) as typeof fetch)

    const { container } = render(
      <main className="console"><CaseRoom cardId={CARD} seat={SEAT} /></main>,
    )
    await waitFor(() => expect(container.querySelector('.withdrawact .signhold')).toBeTruthy())
    const input = container.querySelector('.withdrawact .reasonin') as HTMLInputElement
    const btn = container.querySelector('.withdrawact .signhold') as HTMLButtonElement
    fireEvent.change(input, { target: { value: 'hold pending test' } })
    fireEvent.pointerDown(btn)

    await waitFor(() => expect(posts).toHaveLength(1), { timeout: HOLD_MS * 3 })
    expect(btn.disabled).toBe(true)
    expect(input.disabled).toBe(true)

    // Attempt a second hold while the first POST is still in flight.
    fireEvent.pointerDown(btn)
    await new Promise((r) => setTimeout(r, HOLD_MS + 120))
    expect(posts).toHaveLength(1)

    // Settle with a 409 refusal: controls re-enable and draft survives.
    settle(json({ detail: 'notice is already dispatching' }, 409))
    await waitFor(() => expect(container.querySelector('.withdrawact .refused')).toBeTruthy())
    expect(btn.disabled).toBe(false)
    expect(input.disabled).toBe(false)
    expect(input.value).toBe('hold pending test')
  })

  it.each([
    ['409 conflict with string detail', { detail: "notice is 'dispatching', not 'approved'" }, 409,
     "notice is 'dispatching', not 'approved'"],
    ['403 forbidden with string detail', { detail: 'this seat may not withdraw notices' }, 403,
     'this seat may not withdraw notices'],
    ['422 validation LIST detail earns fallback, never [object Object]',
     { detail: [{ type: 'missing', loc: ['body'], msg: 'Invalid input.' }] }, 422,
     'the withdrawal was refused (422)'],
    ['500 server error with no detail earns fallback', {}, 500,
     'the withdrawal was refused (500)'],
  ])('handles %s without losing the typed draft', async (_label, body, status, shown) => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string) => {
      const acting = String(url).includes('/withdraw')
      return Promise.resolve(json(acting ? body : notices([approvedNotice()]), acting ? status : 200))
    }) as typeof fetch)

    const { container } = render(
      <main className="console"><CaseRoom cardId={CARD} seat={SEAT} /></main>,
    )
    await waitFor(() => expect(container.querySelector('.withdrawact .signhold')).toBeTruthy())
    const input = container.querySelector('.withdrawact .reasonin') as HTMLInputElement
    fireEvent.change(input, { target: { value: 'my explanation survives refusal' } })
    fireEvent.pointerDown(container.querySelector('.withdrawact .signhold')!)

    const statusEl = await waitFor(() => {
      const el = container.querySelector('.withdrawact .refused[role="status"]')
      expect(el).toBeTruthy()
      return el!
    }, { timeout: HOLD_MS * 3 })

    expect(statusEl.textContent).toContain(shown)
    expect(statusEl.textContent).not.toContain('[object Object]')
    expect(container.querySelector('.breakage')).toBeNull()
    expect(input.value).toBe('my explanation survives refusal')
  })

  it('handles network error without losing the draft or leaving the control dead', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string) => {
      if (String(url).includes('/withdraw')) {
        return Promise.reject(new TypeError('network unreachable'))
      }
      return Promise.resolve(json(notices([approvedNotice()])))
    }) as typeof fetch)

    const { container } = render(
      <main className="console"><CaseRoom cardId={CARD} seat={SEAT} /></main>,
    )
    await waitFor(() => expect(container.querySelector('.withdrawact .signhold')).toBeTruthy())
    const input = container.querySelector('.withdrawact .reasonin') as HTMLInputElement
    const btn = container.querySelector('.withdrawact .signhold') as HTMLButtonElement
    fireEvent.change(input, { target: { value: 'network dropped before answer' } })
    fireEvent.pointerDown(btn)

    const statusEl = await waitFor(() => {
      const el = container.querySelector('.withdrawact .refused[role="status"]')
      expect(el).toBeTruthy()
      return el!
    }, { timeout: HOLD_MS * 3 })

    expect(statusEl.textContent).toContain('network unreachable')
    expect(input.value).toBe('network dropped before answer')
    expect(btn.disabled).toBe(false)
  })

  it('asks the session seam once on 401 and keeps the draft', async () => {
    const asked = vi.fn()
    vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string) => {
      const acting = String(url).includes('/withdraw')
      return Promise.resolve(json(
        acting ? { detail: 'this seat has no witnessed session — an operator must sign in.' }
          : notices([approvedNotice()]),
        acting ? 401 : 200,
      ))
    }) as typeof fetch)

    const { container } = render(
      <SessionEnds.Provider value={asked}>
        <main className="console"><CaseRoom cardId={CARD} seat={SEAT} /></main>
      </SessionEnds.Provider>,
    )
    await waitFor(() => expect(container.querySelector('.withdrawact .signhold')).toBeTruthy())
    const input = container.querySelector('.withdrawact .reasonin') as HTMLInputElement
    fireEvent.change(input, { target: { value: 'session ended while typing' } })
    fireEvent.pointerDown(container.querySelector('.withdrawact .signhold')!)

    await waitFor(() => expect(asked).toHaveBeenCalledTimes(1), { timeout: HOLD_MS * 3 })
    expect(container.querySelector('.withdrawact .refused')).toBeTruthy()
    expect(input.value).toBe('session ended while typing')
  })

  it('preserves draft across remount in seat memory and empties it on acceptance', async () => {
    let accept = false
    vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string) => {
      if (String(url).includes('/withdraw')) {
        return Promise.resolve(accept
          ? json({ notice_id: N1, state: 'withdrawn', held_rows_withdrawn: 0, withdrawn_by: SEAT.handle })
          : json({ detail: 'temporary conflict' }, 409))
      }
      return Promise.resolve(json(notices([approvedNotice()])))
    }) as typeof fetch)

    function Harness({ mounted }: { mounted: boolean }) {
      const store = useSeatMemory(SEAT.handle)
      return (
        <Drafts.Provider value={store}>
          <main className="console">
            {mounted && <CaseRoom cardId={CARD} seat={SEAT} />}
          </main>
        </Drafts.Provider>
      )
    }

    const { container, rerender } = render(<Harness mounted={true} />)
    await waitFor(() => expect(container.querySelector('.withdrawact .reasonin')).toBeTruthy())
    fireEvent.change(container.querySelector('.withdrawact .reasonin')!, {
      target: { value: 'survives unmount and refusal' },
    })

    // Unmount and remount — seat memory hands the draft back.
    rerender(<Harness mounted={false} />)
    rerender(<Harness mounted={true} />)
    await waitFor(() => expect(container.querySelector('.withdrawact .reasonin')).toBeTruthy())
    expect((container.querySelector('.withdrawact .reasonin') as HTMLInputElement).value)
      .toBe('survives unmount and refusal')

    // Accepted act empties the draft in seat memory.
    accept = true
    fireEvent.pointerDown(container.querySelector('.withdrawact .signhold')!)
    await waitFor(() => {
      expect((container.querySelector('.withdrawact .reasonin') as HTMLInputElement).value).toBe('')
    }, { timeout: HOLD_MS * 3 })
  })

  it('gives two approved notices row-unique issue 1090 accessible names, distinct ids, and zero axe violations', async () => {
    const { container } = await mountRoom([
      approvedNotice({ notice_id: N1 }),
      approvedNotice({ notice_id: N2 }),
    ])

    const inputs = within(container).getAllByRole('textbox')
    const buttons = within(container).getAllByRole('button')
    expect(inputs).toHaveLength(2)
    expect(buttons).toHaveLength(2)

    // Unique ids across the whole document.
    const allIds = [...container.querySelectorAll('[id]')].map((el) => el.id)
    expect(new Set(allIds).size).toBe(allIds.length)

    // Each input and button carries its own notice_id in its accessible name.
    const inputNames = inputs.map((el) => el.getAttribute('aria-labelledby'))
    expect(new Set(inputNames).size).toBe(2)
    expect(within(container).getByRole('textbox', { name: new RegExp(N1) })).toBe(inputs[0])
    expect(within(container).getByRole('textbox', { name: new RegExp(N2) })).toBe(inputs[1])
    expect(within(container).getByRole('button', { name: new RegExp(N1) })).toBe(buttons[0])
    expect(within(container).getByRole('button', { name: new RegExp(N2) })).toBe(buttons[1])

    // Typing into input 1 does NOT change its accessible name.
    fireEvent.change(inputs[0], { target: { value: 'typed words must not rename the box' } })
    expect(within(container).getByRole('textbox', { name: new RegExp(N1) })).toBe(inputs[0])

    // Every referenced aria-labelledby / aria-describedby id resolves inside the same article.
    for (const el of [...inputs, ...buttons]) {
      const article = el.closest('article.casenote')!
      const refIds = ['aria-labelledby', 'aria-describedby']
        .flatMap((attr) => (el.getAttribute(attr) || '').split(/\s+/))
        .filter(Boolean)
      expect(refIds.length).toBeGreaterThan(0)
      for (const id of refIds) {
        const target = container.querySelector(`[id="${id}"]`)
        expect(target, id).toBeTruthy()
        expect(article.contains(target!), id).toBe(true)
      }
    }

    const result = await axe.run(container, { resultTypes: ['violations', 'incomplete'] })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })
})
