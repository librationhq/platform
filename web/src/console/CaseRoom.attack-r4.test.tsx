// Independent adversarial attack witnesses for CaseRoom.tsx (PR 3823 Round 4, head d3a37764).
//
// Targets a BLOCKING life-safety / DD-033 (issue 493) x issue 961 integration defect and
// direct regression against main (3ef036bf) on BOTH SignPanel and RefusePanel:
//   FINDING 1: SignPanel and RefusePanel pass `draftKey={`${seatKey || ''}\u0000${reason}`}`
//   to ActCeremony, omitting the reviewed notice target (`rendering_hash`,
//   `words.body`, `words.source`, `words.instruction`, `recipient_count`,
//   `expiry`, `state`, `urgency`, `harm_correction`), while ActCeremony mutates
//   `onCommitRef.current = onCommit` on every render and checks neither notice
//   target nor draft inside `completeHold()` / `confirmAct()`.
//   When an in-flight `refreshInPlace()` (triggered by a 409 on this notice or
//   a sibling notice on the same card) updates `n` in place to a newer revision
//   (new words, expanded audience count, new `rendering_hash`):
//     1. An open `issue 961` `.confirmstep` stays open and armed, so pressing
//        Confirm silently posts the unreviewed `DIGEST_V2` (or permanently
//        rejects the updated draft).
//     2. An active 900ms pointer or Space hold does NOT abort and invokes the
//        updated `onCommitRef.current()` closure carrying unreviewed
//        `DIGEST_V2` — a direct regression against main (3ef036bf), where
//        `setTimeout(commit, HOLD_MS)` closed over `DIGEST_V1` so the backend
//        DD-033 check refused the stale digest with 409.
//
// Fictional data only. Deterministic fake timers and deferred promises.
// Zero colour literals, zero inline styles, zero raw setTimeout delays.
import { act, cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CaseRoom, HOLD_MS } from './CaseRoom'
import type { CardNotice, CardNotices, Seat } from './CaseRoom'

const CARD = '11111111-2222-4333-8444-5555a555b944'
const N1 = 'aaaaaaaa-0000-4000-8000-0000a000b941'
const N2 = 'aaaaaaaa-0000-4000-8000-0000a000b942'
const SEAT_A: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }

const DIGEST_V1 = 'a'.repeat(64)
const DIGEST_V2 = 'b'.repeat(64)

const WORDS_V1 = {
  source: 'notice_columns' as const,
  body: 'Advisory for Cadwell Commons: avoid the north stairwell until facilities clears the steam line. — Meridian Ridge College',
  refusal: null,
  instruction: 'Avoid the north stairwell until facilities clears the steam line.',
}

const WORDS_V2 = {
  source: 'notice_columns' as const,
  body: 'URGENT EVACUATION for all Meridian Ridge residence halls: exit immediately to the south quad. — Meridian Ridge College',
  refusal: null,
  instruction: 'Exit immediately to the south quad.',
}

function makeDraftNotice(over: Partial<CardNotice> = {}): CardNotice {
  return {
    notice_id: N1,
    state: 'draft',
    owner_ref: 'ops-lead',
    urgency: 'urgent',
    harm_correction: false,
    expiry: '2026-12-21T20:00:00.000Z',
    approval: null,
    recipient_count: 12,
    deliveries: [],
    confession: null,
    words: WORDS_V1,
    approvable: true,
    unapprovable_reason: null,
    rendering_hash: DIGEST_V1,
    approvable_detail: null,
    ...over,
  }
}

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function deferred<T>() {
  let resolve!: (value: T) => void
  let reject!: (reason?: unknown) => void
  const promise = new Promise<T>((res, rej) => { resolve = res; reject = rej })
  return { promise, resolve, reject }
}

async function flushMicrotasks() {
  for (let i = 0; i < 12; i += 1) {
    await Promise.resolve()
  }
}

function panelParts(container: HTMLElement, selector: string) {
  const panel = container.querySelector<HTMLElement>(selector)
  expect(panel, `missing panel ${selector}`).toBeTruthy()
  const input = panel!.querySelector<HTMLInputElement>('input.reasonin')
  const trigger = panel!.querySelector<HTMLButtonElement>('button.signhold')
  expect(input).toBeTruthy()
  expect(trigger).toBeTruthy()
  return { panel: panel!, input: input!, trigger: trigger! }
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('FINDING 1 [BLOCKING · Life-safety / DD-033 (issue 493) x issue 961 regression] — in-place notice update must disarm open .confirmstep and abort active 900ms hold on SignPanel and RefusePanel', () => {
  it('SignPanel (.confirmstep): slow 409 refreshInPlace landing updated words/audience/rendering_hash closes .confirmstep and never posts unreviewed DIGEST_V2 until a fresh two-press ceremony', async () => {
    const slowRefresh = deferred<Response>()
    let reads = 0
    const posts: Array<{ url: string; body: Record<string, unknown> }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        const body = JSON.parse(String(init.body)) as Record<string, unknown>
        posts.push({ url, body })
        if (body.rendering_hash !== DIGEST_V2) {
          return jsonResponse(
            { detail: 'This notice changed or was not reviewed at its current version. Refresh and read the current draft before approving. Nothing was written.' },
            409,
          )
        }
        return jsonResponse({ approval_id: 'ap-944', state: 'approved', approved_by: SEAT_A.handle }, 200)
      }
      reads += 1
      if (reads === 1) {
        return jsonResponse({ card_id: CARD, notices: [makeDraftNotice()] } satisfies CardNotices)
      }
      if (reads === 2) return slowRefresh.promise
      return jsonResponse({
        card_id: CARD,
        notices: [makeDraftNotice({ state: 'approved', approvable: false, words: WORDS_V2, recipient_count: 1400, rendering_hash: DIGEST_V2 })],
      } satisfies CardNotices)
    })

    const { container } = render(
      <main className="console">
        <CaseRoom cardId={CARD} seat={SEAT_A} />
      </main>,
    )
    await waitFor(() => expect(container.querySelector('.casenote')).toBeTruthy())
    const { panel, input, trigger } = panelParts(container, '.theact:not(.refuseact)')
    const reason = 'Facilities confirmed Cadwell Commons steam line isolation'
    fireEvent.change(input, { target: { value: reason } })

    // 1st attempt posts DIGEST_V1 -> 409 -> starts slow refreshInPlace (reads === 2)
    fireEvent.keyDown(trigger, { key: 'Enter' })
    fireEvent.click(within(panel.querySelector('.confirmstep')!).getByRole('button', { name: /Confirm: sign/ }))
    await waitFor(() => expect(reads).toBe(2))
    await waitFor(() => expect(trigger.disabled).toBe(false))
    expect(panel.querySelector('.draftwell')!.textContent).toContain('north stairwell')
    expect(panel.querySelector('.wnote')!.textContent).toContain('12 phones will ring')

    // Operator opens .confirmstep while the screen still shows v1 (12 phones, north stairwell)
    fireEvent.keyDown(trigger, { key: 'Enter' })
    const step = panel.querySelector<HTMLElement>('.confirmstep')!
    expect(step).toBeTruthy()
    const staleConfirm = within(step).getByRole('button', { name: /Confirm: sign/ })

    // Now slow refreshInPlace lands v2 (1400 phones, URGENT EVACUATION, DIGEST_V2)
    await act(async () => {
      slowRefresh.resolve(jsonResponse({
        card_id: CARD,
        notices: [makeDraftNotice({
          words: WORDS_V2,
          recipient_count: 1400,
          rendering_hash: DIGEST_V2,
        })],
      } satisfies CardNotices))
      await flushMicrotasks()
    })
    expect(panel.querySelector('.draftwell')!.textContent).toContain('URGENT EVACUATION')
    expect(panel.querySelector('.wnote')!.textContent).toContain('1400 phones will ring')

    // Stale .confirmstep armed on v1 MUST close immediately and NEVER post unreviewed DIGEST_V2
    expect(panel.querySelector('.confirmstep')).toBeNull()
    if (document.contains(staleConfirm)) {
      fireEvent.click(staleConfirm)
      await act(async () => { await flushMicrotasks() })
    }
    expect(posts.filter((p) => p.body.rendering_hash === DIGEST_V2)).toEqual([])

    // After reading v2, a fresh deliberate Press 1 -> Press 2 DOES post DIGEST_V2
    fireEvent.keyDown(trigger, { key: 'Enter' })
    const freshStep = panel.querySelector<HTMLElement>('.confirmstep')!
    expect(freshStep).toBeTruthy()
    fireEvent.click(within(freshStep).getByRole('button', { name: /Confirm: sign/ }))
    await waitFor(() => expect(posts.filter((p) => p.body.rendering_hash === DIGEST_V2)).toHaveLength(1))
  })

  it.each(['pointer', 'space'] as const)(
    'SignPanel (900ms %s hold — direct regression vs main@3ef036bf): mid-hold refreshInPlace landing v2 aborts hold and NEVER posts unreviewed DIGEST_V2',
    async (mode) => {
      const slowRefresh = deferred<Response>()
      let reads = 0
      const posts: Array<{ url: string; body: Record<string, unknown> }> = []
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
        const url = String(input)
        if (init?.method === 'POST') {
          const body = JSON.parse(String(init.body)) as Record<string, unknown>
          posts.push({ url, body })
          if (body.rendering_hash !== DIGEST_V2) {
            return jsonResponse({ detail: 'This notice changed since review.' }, 409)
          }
          return jsonResponse({ approval_id: 'ap-945', state: 'approved', approved_by: SEAT_A.handle }, 200)
        }
        reads += 1
        if (reads === 1) {
          return jsonResponse({ card_id: CARD, notices: [makeDraftNotice()] } satisfies CardNotices)
        }
        return slowRefresh.promise
      })

      const { container } = render(
        <main className="console">
          <CaseRoom cardId={CARD} seat={SEAT_A} />
        </main>,
      )
      await waitFor(() => expect(container.querySelector('.casenote')).toBeTruthy())
      const { panel, input, trigger } = panelParts(container, '.theact:not(.refuseact)')
      fireEvent.change(input, { target: { value: 'Reviewed north stairwell advisory' } })

      // 1st attempt -> 409 -> starts slow refreshInPlace (reads === 2)
      fireEvent.keyDown(trigger, { key: 'Enter' })
      fireEvent.click(within(panel.querySelector('.confirmstep')!).getByRole('button', { name: /Confirm: sign/ }))
      await waitFor(() => expect(reads).toBe(2))
      await waitFor(() => expect(trigger.disabled).toBe(false))

      vi.useFakeTimers()
      if (mode === 'pointer') {
        fireEvent.pointerDown(trigger, { button: 0, pointerId: 701, clientX: 60, clientY: 60 })
      } else {
        trigger.focus()
        fireEvent.keyDown(trigger, { key: ' ' })
      }
      expect(trigger.className).toContain('holding')

      // Halfway through the 900ms hold, slow refreshInPlace updates the notice to v2 (1400 phones, DIGEST_V2)
      act(() => { vi.advanceTimersByTime(450) })
      await act(async () => {
        slowRefresh.resolve(jsonResponse({
          card_id: CARD,
          notices: [makeDraftNotice({
            words: WORDS_V2,
            recipient_count: 1400,
            rendering_hash: DIGEST_V2,
          })],
        } satisfies CardNotices))
        await flushMicrotasks()
      })

      // Hold MUST abort immediately and NEVER commit DIGEST_V2 when the 900ms window elapses
      expect(trigger.className).not.toContain('holding')
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS + 100)
        await flushMicrotasks()
      })
      expect(posts.filter((p) => p.body.rendering_hash === DIGEST_V2)).toEqual([])

      // For pointer hold, releasing the aborted finger + trailing synthetic click must not pop .confirmstep on unreviewed v2
      if (mode === 'pointer') {
        fireEvent.pointerUp(trigger, { button: 0, pointerId: 701 })
        fireEvent.click(trigger)
        expect(panel.querySelector('.confirmstep')).toBeNull()
      }
    },
  )

  it('SignPanel (sibling notice on same card): N1 409 refreshInPlace updating N2 closes N2 .confirmstep and aborts N2 900ms hold', async () => {
    const slowRefresh = deferred<Response>()
    let reads = 0
    const posts: Array<{ url: string; body: Record<string, unknown> }> = []
    const n1 = makeDraftNotice({ notice_id: N1, rendering_hash: DIGEST_V1 })
    const n2v1 = makeDraftNotice({ notice_id: N2, rendering_hash: DIGEST_V1, recipient_count: 8, words: WORDS_V1 })
    const n2v2 = makeDraftNotice({ notice_id: N2, rendering_hash: DIGEST_V2, recipient_count: 950, words: WORDS_V2 })

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        const body = JSON.parse(String(init.body)) as Record<string, unknown>
        posts.push({ url, body })
        if (url.includes(N1)) return jsonResponse({ detail: 'N1 changed since review' }, 409)
        return jsonResponse({ approval_id: 'ap-n2', state: 'approved', approved_by: SEAT_A.handle }, 200)
      }
      reads += 1
      if (reads === 1) return jsonResponse({ card_id: CARD, notices: [n1, n2v1] } satisfies CardNotices)
      return slowRefresh.promise
    })

    const { container } = render(
      <main className="console">
        <CaseRoom cardId={CARD} seat={SEAT_A} />
      </main>,
    )
    await waitFor(() => expect(container.querySelectorAll('.casenote')).toHaveLength(2))
    const articles = [...container.querySelectorAll<HTMLElement>('article.casenote')]
    const n1Sign = panelParts(articles[0], '.theact:not(.refuseact)')
    const n2Sign = panelParts(articles[1], '.theact:not(.refuseact)')
    fireEvent.change(n1Sign.input, { target: { value: 'Checking N1 status' } })
    fireEvent.change(n2Sign.input, { target: { value: 'Reviewed N2 for 8 residents' } })

    // N1 409 triggers card-wide refreshInPlace (reads === 2)
    fireEvent.keyDown(n1Sign.trigger, { key: 'Enter' })
    fireEvent.click(within(n1Sign.panel.querySelector('.confirmstep')!).getByRole('button', { name: /Confirm: sign/ }))
    await waitFor(() => expect(reads).toBe(2))

    // Operator arms .confirmstep on sibling N2 while N2 still shows 8 phones / v1 words
    fireEvent.keyDown(n2Sign.trigger, { key: 'Enter' })
    expect(n2Sign.panel.querySelector('.confirmstep')).toBeTruthy()

    // Card refresh resolves updating N2 to 950 phones / EVACUATION / DIGEST_V2
    await act(async () => {
      slowRefresh.resolve(jsonResponse({ card_id: CARD, notices: [n1, n2v2] } satisfies CardNotices))
      await flushMicrotasks()
    })
    expect(n2Sign.panel.querySelector('.confirmstep')).toBeNull()
    expect(posts.filter((p) => p.url.includes(N2))).toEqual([])
  })

  it('RefusePanel (.confirmstep and 900ms hold): slow refreshInPlace updating draft words/audience closes .confirmstep and aborts active hold so updated draft is not silently killed', async () => {
    for (const mode of ['confirmstep', 'hold'] as const) {
      const slowRefresh = deferred<Response>()
      let reads = 0
      const posts: Array<{ url: string; body: Record<string, unknown> }> = []
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
        const url = String(input)
        if (init?.method === 'POST') {
          const body = JSON.parse(String(init.body)) as Record<string, unknown>
          posts.push({ url, body })
          if (url.includes('/approve')) return jsonResponse({ detail: 'changed since review' }, 409)
          return jsonResponse({ notice_id: N1, state: 'rejected', held_rows_withdrawn: 0, rejected_by: SEAT_A.handle }, 200)
        }
        reads += 1
        if (reads === 1) return jsonResponse({ card_id: CARD, notices: [makeDraftNotice()] } satisfies CardNotices)
        return slowRefresh.promise
      })

      const { container, unmount } = render(
        <main className="console">
          <CaseRoom cardId={CARD} seat={SEAT_A} />
        </main>,
      )
      await waitFor(() => expect(container.querySelector('.casenote')).toBeTruthy())
      const signP = panelParts(container, '.theact:not(.refuseact)')
      const refuseP = panelParts(container, '.theact.refuseact')
      fireEvent.change(signP.input, { target: { value: 'Checking sign before refuse' } })
      fireEvent.change(refuseP.input, { target: { value: 'Draft v1 named the wrong stairwell' } })

      // SignPanel 409 starts slow refreshInPlace
      fireEvent.keyDown(signP.trigger, { key: 'Enter' })
      fireEvent.click(within(signP.panel.querySelector('.confirmstep')!).getByRole('button', { name: /Confirm: sign/ }))
      await waitFor(() => expect(reads).toBe(2))

      if (mode === 'confirmstep') {
        fireEvent.keyDown(refuseP.trigger, { key: 'Enter' })
        expect(refuseP.panel.querySelector('.confirmstep')).toBeTruthy()
        await act(async () => {
          slowRefresh.resolve(jsonResponse({
            card_id: CARD,
            notices: [makeDraftNotice({ words: WORDS_V2, recipient_count: 1400, rendering_hash: DIGEST_V2 })],
          } satisfies CardNotices))
          await flushMicrotasks()
        })
        expect(refuseP.panel.querySelector('.confirmstep')).toBeNull()
        expect(posts.filter((p) => p.url.includes('/reject'))).toEqual([])
      } else {
        vi.useFakeTimers()
        fireEvent.pointerDown(refuseP.trigger, { button: 0, pointerId: 702 })
        expect(refuseP.trigger.className).toContain('holding')
        act(() => { vi.advanceTimersByTime(450) })
        await act(async () => {
          slowRefresh.resolve(jsonResponse({
            card_id: CARD,
            notices: [makeDraftNotice({ words: WORDS_V2, recipient_count: 1400, rendering_hash: DIGEST_V2 })],
          } satisfies CardNotices))
          await flushMicrotasks()
        })
        expect(refuseP.trigger.className).not.toContain('holding')
        await act(async () => {
          vi.advanceTimersByTime(HOLD_MS + 100)
          await flushMicrotasks()
        })
        expect(posts.filter((p) => p.url.includes('/reject'))).toEqual([])
      }

      unmount()
      vi.useRealTimers()
      vi.restoreAllMocks()
    }
  })

  it('SignPanel & RefusePanel (null rendering_hash): in-place update changing words/recipient_count/expiry still closes .confirmstep and aborts 900ms hold', async () => {
    const slowRefresh = deferred<Response>()
    let reads = 0
    const posts: Array<{ url: string; body: Record<string, unknown> }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) as Record<string, unknown> })
        return jsonResponse({ detail: 'changed since review' }, 409)
      }
      reads += 1
      if (reads === 1) {
        return jsonResponse({
          card_id: CARD,
          notices: [makeDraftNotice({ rendering_hash: null, recipient_count: 12 })],
        } satisfies CardNotices)
      }
      return slowRefresh.promise
    })

    const { container } = render(
      <main className="console">
        <CaseRoom cardId={CARD} seat={SEAT_A} />
      </main>,
    )
    await waitFor(() => expect(container.querySelector('.casenote')).toBeTruthy())
    const { panel, input, trigger } = panelParts(container, '.theact:not(.refuseact)')
    fireEvent.change(input, { target: { value: 'Reviewed 12-person notice' } })

    fireEvent.keyDown(trigger, { key: 'Enter' })
    fireEvent.click(within(panel.querySelector('.confirmstep')!).getByRole('button', { name: /Confirm: sign/ }))
    await waitFor(() => expect(reads).toBe(2))
    await waitFor(() => expect(trigger.disabled).toBe(false))

    fireEvent.keyDown(trigger, { key: 'Enter' })
    expect(panel.querySelector('.confirmstep')).toBeTruthy()

    await act(async () => {
      slowRefresh.resolve(jsonResponse({
        card_id: CARD,
        notices: [makeDraftNotice({
          rendering_hash: null,
          recipient_count: 1400,
          words: WORDS_V2,
          expiry: '2026-12-22T06:00:00.000Z',
        })],
      } satisfies CardNotices))
      await flushMicrotasks()
    })
    expect(panel.querySelector('.confirmstep')).toBeNull()
    expect(posts).toHaveLength(1)
  })
})
