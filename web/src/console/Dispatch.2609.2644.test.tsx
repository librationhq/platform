/** Wave G-7 witnesses for issue 2609 and issue 2644 on the dispatcher lane.
 *
 *  Fictional data only (`example.edu`, `555-01xx`, `+120155501xx`).
 *  Clocks are fixed via fake timers — never wall clock.
 *
 *  Failure modes driven through `<Dispatch />`:
 *    (2609-K1) ManualFallbackAct arms Hold-to-Sign on email addresses,
 *              phone numbers, dialling/network URIs, >4 ASCII digits,
 *              whitespace, non-ASCII, or >64-char reached_ref values;
 *    (2609-K2) ManualFallbackAct refuses valid seat handles (`seat-ops-2`,
 *              4-digit boundary `seat-1234`, 64-char boundary) or fails to
 *              POST them after a full HOLD_MS hold;
 *    (2609-K3) ManualFallbackAct omits the seat-handle format hint or fails
 *              axe accessibility checks in valid or invalid states;
 *    (2609-K4) A 422 list-shaped `detail` from the server renders
 *              `[object Object]` instead of the W-1 refusal fallback;
 *    (2644-K5) An empty `attempts: []` list is indistinguishable from an
 *              attempted page;
 *    (2644-K6) Non-empty `attempts` drop slot, try_no, state (`submitting`,
 *              `accepted`, `refused`, `unknown`), historical `seat_ref`
 *              (distinct from `contact_ref`), or served order;
 *    (2644-K7) Malformed `attempts` (non-array, unknown slot/state, bad
 *              try_no, or missing/typed-wrong fields) are rendered or
 *              guessed at instead of refusing the read whole;
 *    (2644-K8) Rendered delivery attempts introduce axe violations or
 *              spurious tab stops.
 */
import { act, cleanup, fireEvent, render, waitFor } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { Dispatch, HOLD_MS } from './Dispatch'
import type { Seat } from './Dispatch'

const NOW = new Date('2026-11-30T10:00:00.000Z')
const ago = (minutes: number) =>
  new Date(NOW.getTime() - minutes * 60000).toISOString()
const ahead = (minutes: number) =>
  new Date(NOW.getTime() + minutes * 60000).toISOString()

const PAGE = 'cccccccc-0000-4000-8000-000000002609'
const CARD = 'eeeeeeee-0000-4000-8000-000000002609'
const SUBJECT = 'ffffffff-0000-4000-8000-000000002609'
const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }

type WireAttempt = {
  slot: string
  try_no: number
  state: string
  seat_ref: string
  created_at: string
  observed_at: string | null
}

function wirePage(over: Record<string, unknown> = {}) {
  return {
    page_id: PAGE,
    subject_kind: 'escalation_task',
    subject_id: SUBJECT,
    card_id: CARD,
    contact_ref: 'oncall-current',
    channel: 'seam',
    sent_at: ago(45),
    ack_deadline: ahead(15),
    stale_sealed_at: null,
    manual_required_at: ago(10),
    attempts: [] as WireAttempt[],
    ...over,
  }
}

function wireLane(pages: unknown[] = [wirePage()]) {
  return { pages, assignments: [], follow_ups: [] }
}

function mockWire(body: unknown,
                  actWith: [unknown, number] = [{}, 200]) {
  const calls: Array<{ url: string; init?: RequestInit }> = []
  const json = (b: unknown, s: number) =>
    new Response(JSON.stringify(b), {
      status: s,
      headers: { 'Content-Type': 'application/json' },
    })
  vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string,
                                                     init?: RequestInit) => {
    calls.push({ url: String(url), init })
    return Promise.resolve(
      init && init.method === 'POST'
        ? json(actWith[0], actWith[1])
        : json(body, 200))
  }) as typeof fetch)
  return calls
}

async function mountLane(body: unknown,
                         actWith: [unknown, number] = [{}, 200],
                         seat: Seat | null = SEAT) {
  const calls = mockWire(body, actWith)
  const view = render(
    <main className="console"><Dispatch seat={seat} /></main>,
  )
  await waitFor(() =>
    expect(view.container.querySelector('section.dispatch')).toBeTruthy())
  return { ...view, calls }
}

const posts = (calls: Array<{ url: string; init?: RequestInit }>) =>
  calls.filter((c) => c.init && c.init.method === 'POST')

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'] })
  vi.setSystemTime(NOW)
})

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('issue 2609 — reached_ref mirrors oncall_roster seat-ref screen', () => {
  it.each([
    ['email address', 'dean@example.edu'],
    ['fictional 7-digit phone', '555-0199'],
    ['tel URI with dialable fictional number', 'tel:+12015550199'],
    ['tel URI without digits', 'tel:oncall'],
    ['mailto URI', 'mailto:desk'],
    ['sms URI', 'sms:desk'],
    ['callto URI', 'callto:desk'],
    ['sip URI', 'sip:desk'],
    ['http URI', 'http://desk'],
    ['https URI', 'https://desk'],
    ['more than 4 ASCII digits', 'seat-12345'],
    ['embedded whitespace', 'seat ops'],
    ['non-ASCII character', 'seat-\u00e9'],
    ['longer than 64 characters', 's'.repeat(65)],
  ])('(K1) keeps Hold-to-Sign disarmed and shows inline guidance for %s',
     async (_kind, badRef) => {
    const { container, calls, getByLabelText } = await mountLane(wireLane())
    fireEvent.change(getByLabelText('Outcome of manual path'),
                     { target: { value: 'reached' } })
    const input = getByLabelText('Reached reference') as HTMLInputElement
    fireEvent.change(input, { target: { value: badRef } })

    const hold = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('record manual path')) as HTMLButtonElement
    expect(hold.disabled).toBe(true)
    expect(input.getAttribute('aria-invalid')).toBe('true')
    const err = container.querySelector(`#manual-reached-err-${PAGE}`)
    expect(err?.textContent).toMatch(/seat handle/i)
    expect(posts(calls)).toHaveLength(0)
  })

  it.each([
    ['routine seat handle', 'seat-ops-2'],
    ['4-digit boundary', 'seat-1234'],
    ['64-character boundary', 'a'.repeat(64)],
  ])('(K2) arms cleanly and POSTs %s after a full HOLD_MS hold',
     async (_kind, goodRef) => {
    const { container, calls, getByLabelText } = await mountLane(wireLane())
    fireEvent.change(getByLabelText('Outcome of manual path'),
                     { target: { value: 'reached' } })
    const input = getByLabelText('Reached reference') as HTMLInputElement
    fireEvent.change(input, { target: { value: goodRef } })

    const hold = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('record manual path')) as HTMLButtonElement
    expect(hold.disabled).toBe(false)
    expect(input.getAttribute('aria-invalid')).toBeNull()
    expect(container.querySelector(`#manual-reached-err-${PAGE}`)).toBeNull()

    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)
    fireEvent.pointerDown(hold)
    await act(async () => {
      await vi.advanceTimersByTimeAsync(HOLD_MS)
    })
    expect(posts(calls)).toHaveLength(1)
    expect(posts(calls)[0].url).toBe(`/api/console/pages/${PAGE}/manual-fallback`)
    expect(JSON.parse(String(posts(calls)[0].init!.body))).toEqual({
      outcome: 'reached',
      reached_ref: goodRef,
    })
  })

  it('(K3) renders the format hint, keeps row aria-describedby intact, and passes axe in both states',
     async () => {
    const { container, getByLabelText } = await mountLane(wireLane())
    fireEvent.change(getByLabelText('Outcome of manual path'),
                     { target: { value: 'reached' } })
    const input = getByLabelText('Reached reference') as HTMLInputElement
    const hint = container.querySelector(`#manual-reached-hint-${PAGE}`)
    expect(hint?.textContent).toMatch(/seat handle/i)
    expect(hint?.textContent).toMatch(/4 digits/i)
    expect(input.getAttribute('aria-describedby')).toBe(`page-meta-${PAGE}`)

    fireEvent.change(input, { target: { value: 'dean@example.edu' } })
    const err = container.querySelector(`#manual-reached-err-${PAGE}`)
    expect(err?.getAttribute('role')).toBe('status')
    const badAxe = await axe.run(container, { resultTypes: ['violations'] })
    expect(badAxe.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])

    fireEvent.change(input, { target: { value: 'seat-ops-2' } })
    const goodAxe = await axe.run(container, { resultTypes: ['violations'] })
    expect(goodAxe.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })

  it('(K4) keeps W-1 safe fallback when server returns a 422 list detail',
     async () => {
    const body422 = {
      detail: [{
        type: 'value_error',
        loc: ['body'],
        msg: 'Value error, a seat ref must name a seat',
      }],
    }
    const { container, getByLabelText } = await mountLane(
      wireLane(), [body422, 422], SEAT)
    fireEvent.change(getByLabelText('Outcome of manual path'),
                     { target: { value: 'reached' } })
    fireEvent.change(getByLabelText('Reached reference'),
                     { target: { value: 'seat-ops-2' } })
    const hold = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('record manual path')) as HTMLButtonElement
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)
    fireEvent.pointerDown(hold)
    await act(async () => {
      await vi.advanceTimersByTimeAsync(HOLD_MS)
    })
    const refused = container.querySelector('.escact .refused')
    expect(refused?.textContent).toContain('the manual-path record was refused (422)')
    expect(refused?.textContent).not.toContain('[object Object]')
  })
})

describe('issue 2644 — DispatchPage.attempts wire contract and PageRow rendering', () => {
  it('(K5) renders unattempted state distinctly when attempts is empty', async () => {
    const { container } = await mountLane(wireLane([wirePage({ attempts: [] })]))
    const row = container.querySelector('.esc')!
    expect(row.textContent).toContain('delivery attempts: none recorded')
  })

  it('(K6) renders every attempt state, slot, try_no, and historical seat_ref in served order',
     async () => {
    const attempts: WireAttempt[] = [
      {
        slot: 'primary',
        try_no: 1,
        state: 'unknown',
        seat_ref: 'oncall-rev1-primary',
        created_at: ago(40),
        observed_at: ago(35),
      },
      {
        slot: 'primary',
        try_no: 2,
        state: 'refused',
        seat_ref: 'oncall-rev1-primary',
        created_at: ago(30),
        observed_at: ago(29),
      },
      {
        slot: 'backup',
        try_no: 1,
        state: 'accepted',
        seat_ref: 'oncall-rev1-backup',
        created_at: ago(20),
        observed_at: ago(19),
      },
      {
        slot: 'backup',
        try_no: 2,
        state: 'submitting',
        seat_ref: 'oncall-rev2-backup',
        created_at: ago(2),
        observed_at: null,
      },
    ]
    const { container } = await mountLane(wireLane([wirePage({
      contact_ref: 'oncall-current',
      attempts,
    })]))
    const row = container.querySelector('.esc')!
    const text = row.textContent || ''
    expect(text).not.toContain('delivery attempts: none recorded')

    // All four states rendered truthfully (accepted never claims reach)
    const idx1 = text.indexOf('primary try 1 → oncall-rev1-primary · wire unknown · 35m')
    const idx2 = text.indexOf('primary try 2 → oncall-rev1-primary · wire refused · 29m')
    const idx3 = text.indexOf(
      'backup try 1 → oncall-rev1-backup · wire accepted (dispatched, not proof of reach) · 19m')
    const idx4 = text.indexOf('backup try 2 → oncall-rev2-backup · submitting · 2m')
    expect(idx1).toBeGreaterThan(-1)
    expect(idx2).toBeGreaterThan(idx1)
    expect(idx3).toBeGreaterThan(idx2)
    expect(idx4).toBeGreaterThan(idx3)
  })

  it.each([
    ['null attempts', null],
    ['string attempts', 'primary'],
    ['object attempts', {}],
    ['null element', [null]],
    ['unknown slot', [{
      slot: 'tertiary', try_no: 1, state: 'accepted',
      seat_ref: 'oncall-a', created_at: ago(5), observed_at: ago(4),
    }]],
    ['unknown state', [{
      slot: 'primary', try_no: 1, state: 'delivered',
      seat_ref: 'oncall-a', created_at: ago(5), observed_at: ago(4),
    }]],
    ['try_no 0', [{
      slot: 'primary', try_no: 0, state: 'accepted',
      seat_ref: 'oncall-a', created_at: ago(5), observed_at: ago(4),
    }]],
    ['try_no 3', [{
      slot: 'primary', try_no: 3, state: 'accepted',
      seat_ref: 'oncall-a', created_at: ago(5), observed_at: ago(4),
    }]],
    ['missing seat_ref', [{
      slot: 'primary', try_no: 1, state: 'accepted',
      created_at: ago(5), observed_at: ago(4),
    }]],
    ['non-string created_at', [{
      slot: 'primary', try_no: 1, state: 'accepted',
      seat_ref: 'oncall-a', created_at: 12345, observed_at: null,
    }]],
    ['bad observed_at', [{
      slot: 'primary', try_no: 1, state: 'accepted',
      seat_ref: 'oncall-a', created_at: ago(5), observed_at: 99,
    }]],
  ])('(K7) refuses the read whole on malformed attempts: %s',
     async (_kind, badAttempts) => {
    const { container } = await mountLane(wireLane([wirePage({ attempts: badAttempts })]))
    expect(container.querySelector('.escrefused')?.textContent)
      .toContain('the read answered with no record')
    expect(container.querySelector('.esccard')).toBeNull()
    expect(container.querySelector('.esccalm')).toBeNull()
  })

  it('(K8) rendered delivery attempts pass axe and add no focusable elements',
     async () => {
    const { container } = await mountLane(wireLane([wirePage({
      manual_required_at: null,
      attempts: [{
        slot: 'primary',
        try_no: 1,
        state: 'accepted',
        seat_ref: 'oncall-rev1',
        created_at: ago(10),
        observed_at: ago(10),
      }],
    })]))
    const result = await axe.run(container, { resultTypes: ['violations'] })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
    const metaLines = [...container.querySelectorAll('.esc .escmeta')]
    expect(metaLines.length).toBeGreaterThanOrEqual(2)
    expect(metaLines[1].querySelectorAll('button, a, input, select, textarea, [tabindex]'))
      .toHaveLength(0)
  })
})
