import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import {
  ATTESTATION_REASON_CODES,
  CardWorkActions,
  CLOSE_CAUSES,
  HOLD_MS,
  TAXONOMY_LEAVES,
  URGENCY_BANDS,
  type Seat,
} from './CardWorkActions'
import { Drafts, SeatMemoryScope, SessionEnds, useSeatMemory } from './session'

const CARD = '11111111-2222-4333-8444-555555555555'
const WO_1 = '22222222-2222-4333-8444-555555555501'
const WO_2 = '22222222-2222-4333-8444-555555555502'
const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function lateDispositionBody(
  workOrders: Array<{
    wo_id: string
    state: string
    created_at: string
    local_close_causes: string[]
    abandoned: boolean
    foreign_provenance: 'unknown'
  }> = [
    {
      wo_id: WO_1,
      state: 'linked',
      created_at: '2026-12-20T12:00:00Z',
      local_close_causes: [],
      abandoned: false,
      foreign_provenance: 'unknown',
    },
    {
      wo_id: WO_2,
      state: 'status_synced',
      created_at: '2026-12-20T13:00:00Z',
      local_close_causes: [],
      abandoned: false,
      foreign_provenance: 'unknown',
    },
  ],
) {
  return {
    card_id: CARD,
    base: 'active',
    applicable: true,
    holds: {
      card_id: CARD,
      overlay: 'none',
      live_overlays: [],
      unserved: [],
      in_flight: [],
      open_tasks: [],
      correction_holds: [],
      rest_holds: [],
    },
    audiences: [],
    work_orders: workOrders,
    last_inch: [],
    capabilities: {
      finalizer: 'unavailable',
      reporter_return: 'unavailable',
      appeal: 'report_door',
      late_proof: 'not_evaluated',
      acceptance_transfer: 'unavailable',
      same_human_evaluation: 'not_evaluated',
    },
  }
}

type LoggedPost = { url: string; method: string; body: Record<string, unknown> }

function mockConsoleApi(
  handlers: {
    lateDisposition?: () => Promise<Response> | Response
    post?: (url: string, body: Record<string, unknown>) => Promise<Response> | Response
  } = {},
) {
  const posts: LoggedPost[] = []
  const gets: string[] = []
  const spy = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    const method = (init?.method || 'GET').toUpperCase()
    if (method === 'POST') {
      const parsed = init?.body ? (JSON.parse(String(init.body)) as Record<string, unknown>) : {}
      posts.push({ url, method, body: parsed })
      if (handlers.post) return handlers.post(url, parsed)
      return json({ ok: true }, 200)
    }
    gets.push(url)
    if (url.endsWith('/late-disposition')) {
      if (handlers.lateDisposition) return handlers.lateDisposition()
      return json(lateDispositionBody(), 200)
    }
    return json({ detail: `unexpected GET ${url}` }, 404)
  })
  return { posts, gets, spy }
}

/** Harness that provides real Drafts + SessionEnds context like ConsoleShell. */
function WithSeatDrafts({
  cardId = CARD,
  seat = SEAT,
  mounted = true,
  onSessionEnd = () => {},
}: {
  cardId?: string
  seat?: Seat | null
  mounted?: boolean
  onSessionEnd?: () => void
}) {
  const seatKey = seat ? `tenant-1|op-1|${seat.handle}` : null
  const memory = useSeatMemory(seatKey)
  return (
    <main className="console">
      <SessionEnds.Provider value={onSessionEnd}>
        <Drafts.Provider value={memory}>
          {mounted && <CardWorkActions cardId={cardId} seat={seat} />}
        </Drafts.Provider>
      </SessionEnds.Provider>
    </main>
  )
}

async function holdButton(btn: HTMLButtonElement) {
  fireEvent.pointerDown(btn, { button: 0 })
  await act(async () => {
    await vi.advanceTimersByTimeAsync(HOLD_MS)
  })
  fireEvent.pointerUp(btn)
}

afterEach(() => {
  vi.useRealTimers()
  cleanup()
  vi.restoreAllMocks()
})

describe('CardWorkActions — Wave K issue 3748 Group 1 (6 controls)', () => {
  it('renders F5 DRAFT mark once, enforces HOLD_MS=900, carries safety-motion holdrings, and withholds acts when signed out', async () => {
    expect(HOLD_MS).toBe(900)
    expect(TAXONOMY_LEAVES).toHaveLength(36)
    expect(URGENCY_BANDS).toEqual(['routine', 'elevated', 'urgent', 'critical'])
    expect(ATTESTATION_REASON_CODES.map(([code]) => code)).toEqual([
      'no_affected_person_identified',
      'affected_people_unreachable',
      'contact_would_create_safety_or_privacy_risk',
      'effect_requires_instrumented_or_regulated_test',
      'pre_service_no_person_yet',
      'reporter_declined_and_no_sample_population',
    ])
    expect(CLOSE_CAUSES.map(([cause]) => cause)).toEqual(['done', 'released', 'cancelled'])

    mockConsoleApi()
    const unsigned = render(<CardWorkActions cardId={CARD} seat={null} />)
    expect(unsigned.container.querySelectorAll('.signhold')).toHaveLength(0)
    expect(unsigned.container.textContent).toContain('DRAFT, not locked')
    expect(unsigned.container.textContent).toContain('Sign in')
    unsigned.unmount()

    const signed = render(<CardWorkActions cardId={CARD} seat={SEAT} />)
    await waitFor(() => {
      expect(signed.container.querySelector('[id$="-cwa-wo-select"]')).toBeTruthy()
    })
    const draftMarks = [...signed.container.querySelectorAll('.exportnote')].filter(
      (el) => el.textContent === 'DRAFT, not locked',
    )
    expect(draftMarks).toHaveLength(1)
    const holdButtons = [...signed.container.querySelectorAll('button.signhold')]
    expect(holdButtons).toHaveLength(6)
    for (const btn of holdButtons) {
      expect(btn.querySelector('span.holdring[data-safety-motion][aria-hidden="true"]')).toBeTruthy()
    }
    expect(signed.container.querySelectorAll('[style]')).toHaveLength(0)
  })

  it('Control 1 (Ratify triage): happy path posts exact schema, clears drafts on 2xx, refuses ZWSP, and preserves drafts on 409', async () => {
    vi.useFakeTimers()
    let failNext = true
    const api = mockConsoleApi({
      post: () =>
        failNext
          ? json({ detail: 'card is not in triage_review or triaged' }, 409)
          : json({ ratified: true, card_id: CARD }, 200),
    })

    const { container } = render(<WithSeatDrafts />)
    const classSel = container.querySelector('[id$="-cwa-ratify-class"]') as HTMLSelectElement
    const entityIn = container.querySelector('[id$="-cwa-ratify-entity"]') as HTMLInputElement
    const urgencySel = container.querySelector('[id$="-cwa-ratify-urgency"]') as HTMLSelectElement
    const safetySel = container.querySelector('[id$="-cwa-ratify-safety"]') as HTMLSelectElement
    const reasonIn = container.querySelector('[id$="-cwa-ratify-reason"]') as HTMLInputElement
    const row = reasonIn.closest('.esc') as HTMLElement
    const btn = row.querySelector('button.signhold') as HTMLButtonElement

    // Initially disarmed
    expect(btn.disabled).toBe(true)

    // Populate fields but ZWSP reason -> must stay disarmed
    fireEvent.change(classSel, { target: { value: 'access.vertical_transport' } })
    fireEvent.change(entityIn, { target: { value: 'bldg-aspen-hall' } })
    fireEvent.change(urgencySel, { target: { value: 'urgent' } })
    fireEvent.change(safetySel, { target: { value: 'yes' } })
    fireEvent.change(reasonIn, { target: { value: '\u200b' } })
    expect(btn.disabled).toBe(true)

    // Visible reason but ZWSP entity_ref -> must stay disarmed
    fireEvent.change(reasonIn, { target: { value: 'Elevator outage verified by facilities desk' } })
    fireEvent.change(entityIn, { target: { value: '\u200b' } })
    expect(btn.disabled).toBe(true)

    // Valid entity_ref but unset safety_adjacent -> must stay disarmed (never silently defaults to false)
    fireEvent.change(entityIn, { target: { value: 'bldg-aspen-hall' } })
    fireEvent.change(safetySel, { target: { value: '' } })
    expect(btn.disabled).toBe(true)

    // Complete all required fields -> armed
    fireEvent.change(safetySel, { target: { value: 'yes' } })
    expect(btn.disabled).toBe(false)

    // First attempt returns 409 -> refusal shown, drafts preserved
    await holdButton(btn)
    await act(async () => {})
    expect(api.posts).toHaveLength(1)
    expect(api.posts[0]).toEqual({
      url: `/api/console/cards/${CARD}/ratify`,
      method: 'POST',
      body: {
        issue_class: 'access.vertical_transport',
        entity_ref: 'bldg-aspen-hall',
        urgency: 'urgent',
        safety_adjacent: true,
        reason: 'Elevator outage verified by facilities desk',
      },
    })
    expect(within(row).getByRole('status').textContent).toContain('card is not in triage_review or triaged')
    expect(reasonIn.value).toBe('Elevator outage verified by facilities desk')
    expect(entityIn.value).toBe('bldg-aspen-hall')

    // Editing clears stale refusal
    fireEvent.change(reasonIn, { target: { value: 'Elevator outage verified at 14:00' } })
    expect(within(row).queryByRole('status')).toBeNull()

    // Retry succeeds -> drafts cleared and button disarmed
    failNext = false
    await holdButton(btn)
    await act(async () => {})
    expect(api.posts).toHaveLength(2)
    expect(api.posts[1].body).toEqual({
      issue_class: 'access.vertical_transport',
      entity_ref: 'bldg-aspen-hall',
      urgency: 'urgent',
      safety_adjacent: true,
      reason: 'Elevator outage verified at 14:00',
    })
    expect(classSel.value).toBe('')
    expect(entityIn.value).toBe('')
    expect(urgencySel.value).toBe('')
    expect(safetySel.value).toBe('')
    expect(reasonIn.value).toBe('')
    expect(btn.disabled).toBe(true)
  })

  it('Control 2 (Manual route override): happy path, ZWSP refusal, and Ruling 245 409 surfacing', async () => {
    vi.useFakeTimers()
    let failNext = true
    const api = mockConsoleApi({
      post: () =>
        failNext
          ? json({ detail: 'manual route refused: work is already acknowledged on this card' }, 409)
          : json({ routed: 'manual', card_id: CARD, owner_ref: 'facilities-night' }, 200),
    })

    const { container } = render(<WithSeatDrafts />)
    const ownerIn = container.querySelector('[id$="-cwa-route-owner"]') as HTMLInputElement
    const reasonIn = container.querySelector('[id$="-cwa-route-reason"]') as HTMLInputElement
    const row = reasonIn.closest('.esc') as HTMLElement
    const btn = row.querySelector('button.signhold') as HTMLButtonElement

    fireEvent.change(ownerIn, { target: { value: 'facilities-night' } })
    fireEvent.change(reasonIn, { target: { value: '\u200b' } })
    expect(btn.disabled).toBe(true)

    fireEvent.change(ownerIn, { target: { value: '\u200b' } })
    fireEvent.change(reasonIn, { target: { value: 'Day rota gap; night desk confirmed coverage' } })
    expect(btn.disabled).toBe(true)

    fireEvent.change(ownerIn, { target: { value: 'facilities-night' } })
    expect(btn.disabled).toBe(false)

    await holdButton(btn)
    await act(async () => {})
    expect(within(row).getByRole('status').textContent).toContain('already acknowledged')
    expect(ownerIn.value).toBe('facilities-night')
    expect(reasonIn.value).toBe('Day rota gap; night desk confirmed coverage')

    failNext = false
    await holdButton(btn)
    await act(async () => {})
    expect(api.posts[1]).toEqual({
      url: `/api/console/cards/${CARD}/route`,
      method: 'POST',
      body: {
        owner_ref: 'facilities-night',
        reason: 'Day rota gap; night desk confirmed coverage',
      },
    })
    expect(ownerIn.value).toBe('')
    expect(reasonIn.value).toBe('')
    expect(btn.disabled).toBe(true)
  })

  it('Control 3 (Close as not-campus): happy path, ZWSP refusal, and live-holds 409 refusal', async () => {
    vi.useFakeTimers()
    let failNext = true
    const api = mockConsoleApi({
      post: () =>
        failNext
          ? json({ detail: 'refused: live emergency overlay blocks terminal disposition' }, 409)
          : json({ disposed: 'not_campus', card_id: CARD }, 200),
    })

    const { container } = render(<WithSeatDrafts />)
    const reasonIn = container.querySelector('[id$="-cwa-not-campus-reason"]') as HTMLInputElement
    const row = reasonIn.closest('.esc') as HTMLElement
    const btn = row.querySelector('button.signhold') as HTMLButtonElement

    fireEvent.change(reasonIn, { target: { value: '\u200b\u200d' } })
    expect(btn.disabled).toBe(true)

    fireEvent.change(reasonIn, { target: { value: 'Municipal sidewalk outside campus boundary' } })
    expect(btn.disabled).toBe(false)

    await holdButton(btn)
    await act(async () => {})
    expect(within(row).getByRole('status').textContent).toContain('live emergency overlay')
    expect(reasonIn.value).toBe('Municipal sidewalk outside campus boundary')

    failNext = false
    await holdButton(btn)
    await act(async () => {})
    expect(api.posts[1]).toEqual({
      url: `/api/console/cards/${CARD}/not-campus`,
      method: 'POST',
      body: { reason: 'Municipal sidewalk outside campus boundary' },
    })
    expect(reasonIn.value).toBe('')
    expect(btn.disabled).toBe(true)
  })

  it('Control 4 (Attest verification): omits empty override_reason, includes non-empty override_reason, blocks ZWSP, and surfaces 403/409', async () => {
    vi.useFakeTimers()
    let nextResponse: Response = json({ detail: 'shield seat may not attest verification (ruling 140)' }, 403)
    const api = mockConsoleApi({
      post: () => nextResponse,
    })

    const { container } = render(<WithSeatDrafts />)
    const codeSel = container.querySelector('[id$="-cwa-attest-code"]') as HTMLSelectElement
    const evidenceIn = container.querySelector('[id$="-cwa-attest-evidence"]') as HTMLInputElement
    const overrideIn = container.querySelector('[id$="-cwa-attest-override"]') as HTMLInputElement
    const row = evidenceIn.closest('.esc') as HTMLElement
    const btn = row.querySelector('button.signhold') as HTMLButtonElement

    // ZWSP evidence disarmed
    fireEvent.change(codeSel, { target: { value: 'effect_requires_instrumented_or_regulated_test' } })
    fireEvent.change(evidenceIn, { target: { value: '\u200b' } })
    expect(btn.disabled).toBe(true)

    // Visible evidence, ZWSP override_reason disarmed
    fireEvent.change(evidenceIn, { target: { value: 'Fire panel sensor test passed with tech #14' } })
    fireEvent.change(overrideIn, { target: { value: '\u200b' } })
    expect(btn.disabled).toBe(true)

    // Empty override_reason -> armed
    fireEvent.change(overrideIn, { target: { value: '' } })
    expect(btn.disabled).toBe(false)

    // 403 shield seat refusal preserved
    await holdButton(btn)
    await act(async () => {})
    expect(within(row).getByRole('status').textContent).toContain('ruling 140')
    expect(api.posts[0]).toEqual({
      url: `/api/console/cards/${CARD}/attest-verification`,
      method: 'POST',
      body: {
        reason_code: 'effect_requires_instrumented_or_regulated_test',
        evidence: 'Fire panel sensor test passed with tech #14',
      },
    })
    expect('override_reason' in api.posts[0].body).toBe(false)

    // 409 weakening requires override_reason
    nextResponse = json({ detail: 'weakening reporter_ride_back requires override_reason' }, 409)
    await holdButton(btn)
    await act(async () => {})
    expect(within(row).getByRole('status').textContent).toContain('override_reason')
    expect(evidenceIn.value).toBe('Fire panel sensor test passed with tech #14')

    // 200 WITH override_reason included -> drafts cleared
    nextResponse = json({ verified: true }, 200)
    fireEvent.change(overrideIn, { target: { value: 'Reporter phone unreachable for 72h window' } })
    await holdButton(btn)
    await act(async () => {})
    expect(api.posts[2]).toEqual({
      url: `/api/console/cards/${CARD}/attest-verification`,
      method: 'POST',
      body: {
        reason_code: 'effect_requires_instrumented_or_regulated_test',
        evidence: 'Fire panel sensor test passed with tech #14',
        override_reason: 'Reporter phone unreachable for 72h window',
      },
    })
    expect(codeSel.value).toBe('')
    expect(evidenceIn.value).toBe('')
    expect(overrideIn.value).toBe('')
    expect(btn.disabled).toBe(true)

    // 200 WITHOUT override_reason -> key omitted cleanly
    fireEvent.change(codeSel, { target: { value: 'pre_service_no_person_yet' } })
    fireEvent.change(evidenceIn, { target: { value: 'Pre-opening door latch inspected' } })
    await holdButton(btn)
    await act(async () => {})
    expect(api.posts[3].body).toEqual({
      reason_code: 'pre_service_no_person_yet',
      evidence: 'Pre-opening door latch inspected',
    })
    expect('override_reason' in api.posts[3].body).toBe(false)
  })

  it('Control 5 (Approve reporter ride-back): happy path, ZWSP refusal, and 403/409 surfacing', async () => {
    vi.useFakeTimers()
    let nextResponse: Response = json({ detail: 'shield seat forbidden (ruling 140)' }, 403)
    const api = mockConsoleApi({ post: () => nextResponse })

    const { container } = render(<WithSeatDrafts />)
    const reasonIn = container.querySelector('[id$="-cwa-ride-back-reason"]') as HTMLInputElement
    const row = reasonIn.closest('.esc') as HTMLElement
    const btn = row.querySelector('button.signhold') as HTMLButtonElement

    fireEvent.change(reasonIn, { target: { value: '\u200b' } })
    expect(btn.disabled).toBe(true)

    fireEvent.change(reasonIn, { target: { value: 'Work done on north entrance; confirm with reporter' } })
    expect(btn.disabled).toBe(false)

    await holdButton(btn)
    await act(async () => {})
    expect(within(row).getByRole('status').textContent).toContain('ruling 140')

    nextResponse = json({ detail: 'ride-back refused: not_work_done' }, 409)
    await holdButton(btn)
    await act(async () => {})
    expect(within(row).getByRole('status').textContent).toContain('not_work_done')

    nextResponse = json({ ask_id: 'ask-1', state: 'approved' }, 200)
    await holdButton(btn)
    await act(async () => {})
    expect(api.posts[2]).toEqual({
      url: `/api/console/cards/${CARD}/ride-back`,
      method: 'POST',
      body: { reason: 'Work done on north entrance; confirm with reporter' },
    })
    expect(reasonIn.value).toBe('')
    expect(btn.disabled).toBe(true)
  })

  it('Control 6 (Close work order): populates from /late-disposition, labels done vs released/cancelled, omits blank note, blocks ZWSP note, refreshes on 2xx', async () => {
    vi.useFakeTimers()
    let nextPost: Response = json({ detail: 'work order is already closed' }, 409)
    const api = mockConsoleApi({
      post: () => nextPost,
    })

    const { container } = render(<WithSeatDrafts />)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })

    const woSel = container.querySelector('[id$="-cwa-wo-select"]') as HTMLSelectElement
    const causeSel = container.querySelector('[id$="-cwa-wo-cause"]') as HTMLSelectElement
    const noteIn = container.querySelector('[id$="-cwa-wo-note"]') as HTMLInputElement
    expect(woSel).toBeTruthy()
    expect(woSel.textContent).toContain(WO_1)
    expect(woSel.textContent).toContain(WO_2)

    const row = woSel.closest('.esc') as HTMLElement
    expect(row.textContent).toContain('resolve_work_done')
    const btn = row.querySelector('button.signhold') as HTMLButtonElement
    expect(btn.disabled).toBe(true)

    fireEvent.change(woSel, { target: { value: WO_1 } })
    fireEvent.change(causeSel, { target: { value: 'done' } })
    expect(btn.disabled).toBe(false)

    // ZWSP-only optional note disarms
    fireEvent.change(noteIn, { target: { value: '\u200b' } })
    expect(btn.disabled).toBe(true)
    fireEvent.change(noteIn, { target: { value: '' } })
    expect(btn.disabled).toBe(false)

    // 409 preserves drafts
    await holdButton(btn)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    const woSelMid = container.querySelector('[id$="-cwa-wo-select"]') as HTMLSelectElement
    const causeSelMid = container.querySelector('[id$="-cwa-wo-cause"]') as HTMLSelectElement
    const rowMid = woSelMid.closest('.esc') as HTMLElement
    const btnMid = rowMid.querySelector('button.signhold') as HTMLButtonElement
    expect(within(rowMid).getByRole('status').textContent).toContain('already closed')
    expect(woSelMid.value).toBe(WO_1)
    expect(causeSelMid.value).toBe('done')

    // 200 without note -> omits note, clears drafts, re-reads /late-disposition
    const getsBefore = api.gets.filter((u) => u.endsWith('/late-disposition')).length
    nextPost = json({ wo_id: WO_1, state: 'closed', cause: 'done', closed_by: SEAT.handle }, 200)
    await holdButton(btnMid)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(api.posts[1]).toEqual({
      url: `/api/console/work-orders/${WO_1}/close`,
      method: 'POST',
      body: { cause: 'done' },
    })
    expect('note' in api.posts[1].body).toBe(false)
    expect(api.gets.filter((u) => u.endsWith('/late-disposition')).length).toBeGreaterThan(getsBefore)
    const woSelAfter = container.querySelector('[id$="-cwa-wo-select"]') as HTMLSelectElement
    const causeSelAfter = container.querySelector('[id$="-cwa-wo-cause"]') as HTMLSelectElement
    const noteInAfter = container.querySelector('[id$="-cwa-wo-note"]') as HTMLInputElement
    const btnAfter = woSelAfter.closest('.esc')!.querySelector('button.signhold') as HTMLButtonElement
    expect(woSelAfter.value).toBe('')
    expect(causeSelAfter.value).toBe('')
    expect(noteInAfter.value).toBe('')

    // 200 with note and released cause
    fireEvent.change(woSelAfter, { target: { value: WO_2 } })
    fireEvent.change(causeSelAfter, { target: { value: 'released' } })
    fireEvent.change(noteInAfter, { target: { value: 'Vendor system silent; releasing lease' } })
    await holdButton(btnAfter)
    await act(async () => {})
    expect(api.posts[2]).toEqual({
      url: `/api/console/work-orders/${WO_2}/close`,
      method: 'POST',
      body: { cause: 'released', note: 'Vendor system silent; releasing lease' },
    })
  })

  it('Control 6: renders honest admission on failed /late-disposition read and factual empty note when no work orders exist', async () => {
    mockConsoleApi({
      lateDisposition: () => json({ detail: 'shield seat cannot read late disposition' }, 403),
    })
    const denied = render(<CardWorkActions cardId={CARD} seat={SEAT} />)
    await waitFor(() => {
      expect(denied.container.querySelector('.escrefused[role="status"]')).toBeTruthy()
    })
    expect(denied.container.querySelector('[id$="-cwa-wo-select"]')).toBeNull()
    expect(denied.container.textContent).not.toContain('No work orders recorded')
    denied.unmount()

    vi.restoreAllMocks()
    mockConsoleApi({
      lateDisposition: () => json(lateDispositionBody([]), 200),
    })
    const empty = render(<CardWorkActions cardId={CARD} seat={SEAT} />)
    await waitFor(() => {
      expect(empty.container.textContent).toContain('No work orders recorded on this card.')
    })
    expect(empty.container.querySelector('[id$="-cwa-wo-select"]')).toBeNull()
  })

  it('hardened 900ms hold cancels on early release, pointerLeave, pointerCancel, blur, Space keyUp, unmount, and prevents double-fire while sending', async () => {
    vi.useFakeTimers()
    let resolvePending!: (r: Response) => void
    const api = mockConsoleApi({
      post: () => new Promise<Response>((r) => { resolvePending = r }),
    })

    const { container, unmount } = render(<WithSeatDrafts />)
    const reasonIn = container.querySelector('[id$="-cwa-not-campus-reason"]') as HTMLInputElement
    const row = reasonIn.closest('.esc') as HTMLElement
    const btn = row.querySelector('button.signhold') as HTMLButtonElement
    fireEvent.change(reasonIn, { target: { value: 'City park property outside campus' } })

    // Early pointerUp at 500ms -> 0 posts
    fireEvent.pointerDown(btn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.pointerUp(btn)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(api.posts).toHaveLength(0)

    // pointerLeave at 500ms -> 0 posts
    fireEvent.pointerDown(btn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.pointerLeave(btn)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(api.posts).toHaveLength(0)

    // pointerCancel at 500ms -> 0 posts
    fireEvent.pointerDown(btn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.pointerCancel(btn)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(api.posts).toHaveLength(0)

    // blur at 500ms -> 0 posts
    fireEvent.pointerDown(btn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.blur(btn)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(api.posts).toHaveLength(0)

    // Space keyUp at 500ms -> 0 posts
    fireEvent.keyDown(btn, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.keyUp(btn, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(api.posts).toHaveLength(0)

    // Full hold starts one pending POST; second hold while pending sends nothing
    fireEvent.pointerDown(btn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(api.posts).toHaveLength(1)
    expect(btn.disabled).toBe(true)
    fireEvent.pointerDown(btn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS * 2) })
    expect(api.posts).toHaveLength(1)

    // Resolve pending 422 list -> visible fallback (never [object Object])
    await act(async () => {
      resolvePending(json({ detail: [{ loc: ['body', 'reason'], msg: 'bad' }] }, 422))
    })
    expect(within(row).getByRole('status').textContent).not.toContain('[object Object]')
    expect(within(row).getByRole('status').textContent).toContain('(422)')

    // Unmount mid-hold -> never fires
    fireEvent.pointerDown(btn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(400) })
    unmount()
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS * 2) })
    expect(api.posts).toHaveLength(1)
  })

  it('supports accessible Enter confirm step, Escape dismissal, and preserves drafts across unmount/remount on 409 while clearing on 2xx', async () => {
    let nextResponse: Response = json({ detail: '\u200b' }, 409)
    const api = mockConsoleApi({ post: () => nextResponse })

    const view = render(<WithSeatDrafts mounted />)
    await waitFor(() => {
      expect(view.container.querySelector('[id$="-cwa-wo-select"]')).toBeTruthy()
    })
    const reasonIn = view.container.querySelector('[id$="-cwa-not-campus-reason"]') as HTMLInputElement
    const row = reasonIn.closest('.esc') as HTMLElement
    const btn = row.querySelector('button.signhold') as HTMLButtonElement

    fireEvent.change(reasonIn, { target: { value: 'Off-campus private parking lot' } })
    fireEvent.keyDown(btn, { key: 'Enter' })
    const confirmGroup = within(row).getByRole('group')
    expect(confirmGroup).toBeTruthy()
    fireEvent.keyDown(confirmGroup, { key: 'Escape' })
    expect(within(row).queryByRole('group')).toBeNull()

    // Re-open confirm step and confirm -> blank ZWSP 409 detail falls back visibly (DON'T 6)
    fireEvent.keyDown(btn, { key: 'Enter' })
    const confirmBtn = within(within(row).getByRole('group')).getByRole('button', { name: /Confirm:/ })
    fireEvent.click(confirmBtn)
    await waitFor(() => expect(api.posts).toHaveLength(1))
    expect(within(row).getByRole('status').textContent).toContain('(409)')

    // Unmount & remount within SeatMemoryScope -> draft persists after refusal
    view.rerender(<WithSeatDrafts mounted={false} />)
    expect(view.container.querySelector('[id$="-cwa-not-campus-reason"]')).toBeNull()
    view.rerender(<WithSeatDrafts mounted />)
    const remountedIn = view.container.querySelector('[id$="-cwa-not-campus-reason"]') as HTMLInputElement
    expect(remountedIn.value).toBe('Off-campus private parking lot')

    // Now succeed 200 -> draft cleared in memory too
    nextResponse = json({ disposed: 'not_campus', card_id: CARD }, 200)
    const remountedRow = remountedIn.closest('.esc') as HTMLElement
    const remountedBtn = remountedRow.querySelector('button.signhold') as HTMLButtonElement
    fireEvent.keyDown(remountedBtn, { key: 'Enter' })
    fireEvent.click(within(within(remountedRow).getByRole('group')).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => expect(remountedIn.value).toBe(''))

    view.rerender(<WithSeatDrafts mounted={false} />)
    view.rerender(<WithSeatDrafts mounted />)
    expect((view.container.querySelector('[id$="-cwa-not-campus-reason"]') as HTMLInputElement).value).toBe('')
    expect(screen.queryByText('Off-campus private parking lot')).toBeNull()
  })

  it('passes axe-core WCAG 2.2 AA with all 6 controls populated', async () => {
    mockConsoleApi()
    const { container } = render(<WithSeatDrafts />)
    await waitFor(() => {
      expect(container.querySelector('[id$="-cwa-wo-select"]')).toBeTruthy()
    })
    const result = await axe.run(container, { resultTypes: ['violations'] })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })

  it('P0-1: contextmenu cancels 900ms hold and modifier+Space/Enter never arms hold or opens confirm step', async () => {
    vi.useFakeTimers()
    const api = mockConsoleApi()
    const { container } = render(<WithSeatDrafts />)
    const reasonIn = container.querySelector('[id$="-cwa-not-campus-reason"]') as HTMLInputElement
    const row = reasonIn.closest('.esc') as HTMLElement
    const btn = row.querySelector('button.signhold') as HTMLButtonElement
    fireEvent.change(reasonIn, { target: { value: 'Outside campus parcel boundary' } })

    // contextmenu mid-hold cancels timer
    fireEvent.pointerDown(btn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.contextMenu(btn)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(api.posts).toHaveLength(0)

    // Modifier + Space never starts a hold
    for (const mod of [{ metaKey: true }, { ctrlKey: true }, { altKey: true }, { shiftKey: true }]) {
      fireEvent.keyDown(btn, { key: ' ', ...mod })
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS * 2) })
      expect(api.posts).toHaveLength(0)
    }

    // Modifier + Enter never opens confirmstep
    for (const mod of [{ metaKey: true }, { ctrlKey: true }, { altKey: true }, { shiftKey: true }]) {
      fireEvent.keyDown(btn, { key: 'Enter', ...mod })
      expect(within(row).queryByRole('group')).toBeNull()
    }
  })

  it('P0-2: Card A -> Card B -> Card A round-trip preserves drafts and late Card A 200 never leaks onto Card B', async () => {
    vi.useFakeTimers()
    const CARD_B = '11111111-2222-4333-8444-555555555599'
    let resolveCardA!: (r: Response) => void
    mockConsoleApi({
      post: (url) => {
        if (url.includes(CARD)) return new Promise<Response>((r) => { resolveCardA = r })
        return json({ ok: true }, 200)
      },
      lateDisposition: () => json({ detail: 'not found' }, 404),
    })

    const view = render(<WithSeatDrafts cardId={CARD} />)
    const reasonA = view.container.querySelector('[id$="-cwa-not-campus-reason"]') as HTMLInputElement
    const routeOwnerA = view.container.querySelector('[id$="-cwa-route-owner"]') as HTMLInputElement
    fireEvent.change(routeOwnerA, { target: { value: 'facilities-north' } })
    fireEvent.change(reasonA, { target: { value: 'Card A municipal street' } })

    // Start in-flight POST on Card A
    const btnA = reasonA.closest('.esc')!.querySelector('button.signhold') as HTMLButtonElement
    fireEvent.pointerDown(btnA, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })

    // Switch to Card B while Card A is in flight
    view.rerender(<WithSeatDrafts cardId={CARD_B} />)
    const routeOwnerB = view.container.querySelector('[id$="-cwa-route-owner"]') as HTMLInputElement
    expect(routeOwnerB.value).toBe('')
    fireEvent.change(routeOwnerB, { target: { value: 'facilities-south' } })

    // Late 200 OK from Card A settles while viewing Card B -> must NOT leak status onto Card B
    await act(async () => {
      resolveCardA(json({ disposed: 'not_campus', card_id: CARD }, 200))
    })
    const topStatus = view.container.querySelector('section[aria-label="Card work actions"] > p[role="status"]') as HTMLElement
    expect(topStatus.textContent).toBe('')
    expect(routeOwnerB.value).toBe('facilities-south')

    // Switch back to Card A -> Card A's untouched routeOwner draft survived round-trip; Card A's accepted not-campus draft is empty
    view.rerender(<WithSeatDrafts cardId={CARD} />)
    expect((view.container.querySelector('[id$="-cwa-route-owner"]') as HTMLInputElement).value).toBe('facilities-north')
    expect((view.container.querySelector('[id$="-cwa-not-campus-reason"]') as HTMLInputElement).value).toBe('')
  })

  it('P1-1: pointerLeave and post-commit release suppress trailing compat click, and fresh click after release opens confirmstep', async () => {
    vi.useFakeTimers()
    mockConsoleApi({
      post: () => json({ detail: 'blocked by live hold' }, 409),
    })

    const { container } = render(<WithSeatDrafts />)
    const reasonIn = container.querySelector('[id$="-cwa-not-campus-reason"]') as HTMLInputElement
    const row = reasonIn.closest('.esc') as HTMLElement
    const btn = row.querySelector('button.signhold') as HTMLButtonElement
    fireEvent.change(reasonIn, { target: { value: 'Public right-of-way' } })

    // Cancel pointer hold via pointerLeave -> trailing synthetic click on release must NOT open confirmstep
    fireEvent.pointerDown(btn, { button: 0, pointerId: 1, isPrimary: true })
    expect(btn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    fireEvent.pointerLeave(btn, { pointerId: 1, isPrimary: true })
    expect(btn.classList.contains('holding')).toBe(false)
    fireEvent.pointerUp(btn, { button: 0, pointerId: 1, isPrimary: true })
    fireEvent.click(btn)
    expect(within(row).queryByRole('group')).toBeNull()

    // Wait past drain -> deliberate bare click opens confirmstep
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.click(btn)
    expect(within(row).getByRole('group')).toBeTruthy()
    fireEvent.keyDown(within(row).getByRole('group'), { key: 'Escape' })
    expect(within(row).queryByRole('group')).toBeNull()

    // Pointer hold commits -> 409 refusal -> release with NO trailing click -> after drain a bare click MUST open confirmstep (never swallowed!)
    fireEvent.pointerDown(btn, { button: 0, pointerId: 2, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    await act(async () => {})
    expect(within(row).getByRole('status').textContent).toContain('blocked by live hold')
    fireEvent.pointerUp(btn, { button: 0, pointerId: 2, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.click(btn)
    expect(within(row).getByRole('group')).toBeTruthy()
  })

  it('P1-2: confirmstep stays mounted while sending, disables Cancel and blocks Escape mid-flight, and lands focus cleanly on status after 200 OK', async () => {
    let resolvePost!: (r: Response) => void
    mockConsoleApi({
      post: () => new Promise<Response>((r) => { resolvePost = r }),
    })

    const { container } = render(<WithSeatDrafts />)
    await waitFor(() => expect(container.querySelector('[id$="-cwa-wo-select"]')).toBeTruthy())
    const reasonIn = container.querySelector('[id$="-cwa-not-campus-reason"]') as HTMLInputElement
    const row = reasonIn.closest('.esc') as HTMLElement
    const btn = row.querySelector('button.signhold') as HTMLButtonElement
    fireEvent.change(reasonIn, { target: { value: 'City park parcel' } })

    // Open confirmstep via Enter and click Confirm
    btn.focus()
    fireEvent.keyDown(btn, { key: 'Enter' })
    const group = within(row).getByRole('group')
    const confirmBtn = within(group).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    const cancelBtn = within(group).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement
    confirmBtn.focus()
    fireEvent.click(confirmBtn)

    // While in flight: confirmstep MUST stay mounted, Cancel disabled, Escape blocked
    await waitFor(() => expect(cancelBtn.disabled).toBe(true))
    expect(within(row).getByRole('group')).toBeTruthy()
    expect(confirmBtn.disabled).toBe(true)
    fireEvent.keyDown(within(row).getByRole('group'), { key: 'Escape' })
    expect(within(row).getByRole('group')).toBeTruthy()

    // Settle 200 OK -> confirmstep closes and focus moves to top status banner (never stranded on document.body!)
    await act(async () => {
      resolvePost(json({ disposed: 'not_campus', card_id: CARD }, 200))
    })
    const topStatus = container.querySelector('section[aria-label="Card work actions"] > p[role="status"]') as HTMLElement
    await waitFor(() => {
      expect(within(row).queryByRole('group')).toBeNull()
      expect(document.activeElement).toBe(topStatus)
      expect(document.activeElement).not.toBe(document.body)
    })
  })

  it('P1-3: Control 6 filters out closed work orders, offers one that never crossed for release only, and refuses to offer hold ceremony when none are closable', async () => {
    const WO_CLOSED = '22222222-2222-4333-8444-555555555510'
    const WO_DRAFT = '22222222-2222-4333-8444-555555555511'
    const WO_PUSHED = '22222222-2222-4333-8444-555555555512'
    const WO_FAILED = '22222222-2222-4333-8444-555555555513'
    mockConsoleApi({
      lateDisposition: () => json(lateDispositionBody([
        { wo_id: WO_CLOSED, state: 'closed', created_at: '2026-12-20T10:00:00Z', local_close_causes: ['done'], abandoned: false, foreign_provenance: 'unknown' },
        { wo_id: WO_DRAFT, state: 'draft', created_at: '2026-12-20T10:05:00Z', local_close_causes: [], abandoned: false, foreign_provenance: 'unknown' },
        { wo_id: WO_PUSHED, state: 'pushed', created_at: '2026-12-20T10:10:00Z', local_close_causes: [], abandoned: false, foreign_provenance: 'unknown' },
        { wo_id: WO_FAILED, state: 'push_failed', created_at: '2026-12-20T10:15:00Z', local_close_causes: [], abandoned: false, foreign_provenance: 'unknown' },
        { wo_id: WO_1, state: 'linked', created_at: '2026-12-20T11:00:00Z', local_close_causes: [], abandoned: false, foreign_provenance: 'unknown' },
      ]), 200),
    })

    const mixed = render(<CardWorkActions cardId={CARD} seat={SEAT} />)
    await waitFor(() => expect(mixed.container.querySelector('[id$="-cwa-wo-select"]')).toBeTruthy())
    const sel = mixed.container.querySelector('[id$="-cwa-wo-select"]') as HTMLSelectElement
    const optionVals = [...sel.options].map((o) => o.value).filter(Boolean)
    expect(optionVals).toEqual([WO_DRAFT, WO_PUSHED, WO_FAILED, WO_1])

    const causeSel = mixed.container.querySelector('[id$="-cwa-wo-cause"]') as HTMLSelectElement
    const btn = sel.closest('.esc')!.querySelector('button.signhold') as HTMLButtonElement
    const causeVals = () => [...causeSel.options].map((o) => o.value).filter(Boolean)
    fireEvent.change(sel, { target: { value: WO_1 } })
    fireEvent.change(causeSel, { target: { value: 'done' } })
    expect(btn.disabled).toBe(false)
    for (const stranded of [WO_DRAFT, WO_PUSHED, WO_FAILED]) {
      fireEvent.change(sel, { target: { value: stranded } })
      expect(causeVals()).toEqual(['released'])
      expect(btn.disabled).toBe(true)
    }
    fireEvent.change(causeSel, { target: { value: 'released' } })
    expect(btn.disabled).toBe(false)
    mixed.unmount()

    vi.restoreAllMocks()
    mockConsoleApi({
      lateDisposition: () => json(lateDispositionBody([
        { wo_id: WO_CLOSED, state: 'closed', created_at: '2026-12-20T10:00:00Z', local_close_causes: ['done'], abandoned: false, foreign_provenance: 'unknown' },
      ]), 200),
    })
    const noneClosable = render(<CardWorkActions cardId={CARD} seat={SEAT} />)
    await waitFor(() => {
      expect(noneClosable.container.textContent).toContain('No closable work orders')
    })
    expect(noneClosable.container.querySelector('[id$="-cwa-wo-select"]')).toBeNull()
  })

  it('P2-1, P2-2, P2-3: blank fetch rejection uses visible fallback, stale status clears on refusal & re-announces repeat ratification, and Control 6 stays mounted during refetch', async () => {
    vi.useFakeTimers()
    let mode: 'ok' | 'blankReject' = 'ok'
    let resolveSecondGet!: (r: Response) => void
    let getCount = 0
    mockConsoleApi({
      lateDisposition: () => {
        getCount += 1
        if (getCount === 1) return json(lateDispositionBody(), 200)
        return new Promise<Response>((r) => { resolveSecondGet = r })
      },
      post: () => {
        if (mode === 'blankReject') return Promise.reject(new Error('\u200b'))
        return json({ ratified: true, card_id: CARD }, 200)
      },
    })

    const { container } = render(<WithSeatDrafts />)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(container.querySelector('[id$="-cwa-wo-select"]')).toBeTruthy()

    const classSel = container.querySelector('[id$="-cwa-ratify-class"]') as HTMLSelectElement
    const entityIn = container.querySelector('[id$="-cwa-ratify-entity"]') as HTMLInputElement
    const urgencySel = container.querySelector('[id$="-cwa-ratify-urgency"]') as HTMLSelectElement
    const safetySel = container.querySelector('[id$="-cwa-ratify-safety"]') as HTMLSelectElement
    const reasonIn = container.querySelector('[id$="-cwa-ratify-reason"]') as HTMLInputElement
    const ratifyRow = reasonIn.closest('.esc') as HTMLElement
    const ratifyBtn = ratifyRow.querySelector('button.signhold') as HTMLButtonElement
    const topStatus = container.querySelector('section[aria-label="Card work actions"] > p[role="status"]') as HTMLElement

    // Ratify #1 -> 200 OK; triggers refetch #2 (held pending) -> P2-3: Control 6 MUST remain mounted during refetch!
    fireEvent.change(classSel, { target: { value: 'access.entrance' } })
    fireEvent.change(entityIn, { target: { value: 'bldg-aspen-hall' } })
    fireEvent.change(urgencySel, { target: { value: 'routine' } })
    fireEvent.change(safetySel, { target: { value: 'no' } })
    fireEvent.change(reasonIn, { target: { value: 'First ratification' } })
    await holdButton(ratifyBtn)
    await act(async () => {})
    expect(topStatus.textContent).toContain(`Triage ratified on card ${CARD}.`)
    expect(topStatus.getAttribute('data-announce-seq')).toBe('1')
    expect(container.querySelector('[id$="-cwa-wo-select"]')).toBeTruthy()

    // Settle refetch #2
    await act(async () => { resolveSecondGet(json(lateDispositionBody(), 200)) })

    // P2-1 & P2-2: Blank fetch rejection on next act clears stale statusMessage and shows visible fallback refusal
    mode = 'blankReject'
    const ncReason = container.querySelector('[id$="-cwa-not-campus-reason"]') as HTMLInputElement
    const ncRow = ncReason.closest('.esc') as HTMLElement
    const ncBtn = ncRow.querySelector('button.signhold') as HTMLButtonElement
    fireEvent.change(ncReason, { target: { value: 'Municipal lane' } })
    expect(topStatus.textContent).toBe('')
    await holdButton(ncBtn)
    await act(async () => {})
    const ncRefusal = within(ncRow).getByRole('status')
    expect(ncRefusal.textContent).toContain('closing as not-campus was refused')

    // P2-2: Repeat ratification increments announce seq cleanly
    mode = 'ok'
    fireEvent.change(classSel, { target: { value: 'access.entrance' } })
    fireEvent.change(entityIn, { target: { value: 'bldg-aspen-hall' } })
    fireEvent.change(urgencySel, { target: { value: 'urgent' } })
    fireEvent.change(safetySel, { target: { value: 'yes' } })
    fireEvent.change(reasonIn, { target: { value: 'Superseding ratification' } })
    await holdButton(ratifyBtn)
    await act(async () => {})
    expect(topStatus.textContent).toContain(`Triage ratified on card ${CARD}.`)
    expect(topStatus.getAttribute('data-announce-seq')).toBe('2')
  })

  it('F1: withholds stale CloseWorkOrderAct during in-flight post-close and post-not-campus re-reads (no contradictory WO form alongside confirmation)', async () => {
    vi.useFakeTimers()
    let getCount = 0
    let resolveSecondGet!: (r: Response) => void
    let resolveThirdGet!: (r: Response) => void
    mockConsoleApi({
      lateDisposition: () => {
        getCount += 1
        if (getCount === 1) return json(lateDispositionBody(), 200)
        if (getCount === 2) return new Promise<Response>((r) => { resolveSecondGet = r })
        return new Promise<Response>((r) => { resolveThirdGet = r })
      },
      post: (url) => {
        if (url.endsWith('/close')) {
          return json({ wo_id: WO_1, state: 'closed', cause: 'done', closed_by: SEAT.handle }, 200)
        }
        return json({ disposed: 'not_campus', card_id: CARD }, 200)
      },
    })

    const { container } = render(<WithSeatDrafts />)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })

    const woSel = container.querySelector('[id$="-cwa-wo-select"]') as HTMLSelectElement
    const causeSel = container.querySelector('[id$="-cwa-wo-cause"]') as HTMLSelectElement
    const woBtn = woSel.closest('.esc')!.querySelector('button.signhold') as HTMLButtonElement
    const topStatus = container.querySelector('section[aria-label="Card work actions"] > p[role="status"]') as HTMLElement

    fireEvent.change(woSel, { target: { value: WO_1 } })
    fireEvent.change(causeSel, { target: { value: 'done' } })
    await holdButton(woBtn)
    await act(async () => {})

    // Post-close confirmation is shown AND GET #2 is still in flight -> stale WO_1 form MUST be withheld!
    expect(topStatus.textContent).toContain(`Work order ${WO_1} closed (done).`)
    expect(container.querySelector('[id$="-cwa-wo-select"]')).toBeNull()

    // Resolve GET #2 with WO_1 closed and WO_2 still status_synced -> fresh form mounts without WO_1
    await act(async () => {
      resolveSecondGet(json(lateDispositionBody([
        { wo_id: WO_1, state: 'closed', created_at: '2026-12-20T12:00:00Z', local_close_causes: ['done'], abandoned: false, foreign_provenance: 'unknown' },
        { wo_id: WO_2, state: 'status_synced', created_at: '2026-12-20T13:00:00Z', local_close_causes: [], abandoned: false, foreign_provenance: 'unknown' },
      ]), 200))
    })
    const freshSel = container.querySelector('[id$="-cwa-wo-select"]') as HTMLSelectElement
    expect(freshSel).toBeTruthy()
    expect([...freshSel.options].map((o) => o.value).filter(Boolean)).toEqual([WO_2])

    // Closing the card as not-campus also withholds stale WO form while GET #3 is in flight
    const ncIn = container.querySelector('[id$="-cwa-not-campus-reason"]') as HTMLInputElement
    const ncBtn = ncIn.closest('.esc')!.querySelector('button.signhold') as HTMLButtonElement
    fireEvent.change(ncIn, { target: { value: 'Outside campus boundary' } })
    await holdButton(ncBtn)
    await act(async () => {})
    expect(topStatus.textContent).toContain(`Card ${CARD} closed as not campus.`)
    expect(container.querySelector('[id$="-cwa-wo-select"]')).toBeNull()

    await act(async () => {
      resolveThirdGet(json(lateDispositionBody([]), 200))
    })
    expect(container.querySelector('[id$="-cwa-wo-select"]')).toBeNull()
    expect(container.textContent).toContain('No work orders recorded on this card.')
  })

  it('F2: confirmed 200 OK statusNotice and Control 6 409 refusal both survive failed follow-up /late-disposition re-reads', async () => {
    vi.useFakeTimers()
    let getCount = 0
    let failGetWith: 'ok' | '500' | 'network' | 'closed' = 'ok'
    let postResponse: Response = json({ wo_id: WO_1, state: 'closed', cause: 'done', closed_by: SEAT.handle }, 200)
    mockConsoleApi({
      lateDisposition: () => {
        getCount += 1
        if (failGetWith === '500') return json({ detail: 'db unreachable' }, 500)
        if (failGetWith === 'network') return Promise.reject(new Error('offline'))
        if (failGetWith === 'closed') {
          return json(lateDispositionBody([
            { wo_id: WO_1, state: 'closed', created_at: '2026-12-20T12:00:00Z', local_close_causes: ['done'], abandoned: false, foreign_provenance: 'unknown' },
          ]), 200)
        }
        return json(lateDispositionBody(), 200)
      },
      post: () => postResponse,
    })

    // Part A: Control 6 200 OK confirmation survives a 500 follow-up GET /late-disposition
    let storeRef: ReturnType<typeof useSeatMemory> = null
    function WithExposedStore() {
      const memory = useSeatMemory(`tenant-1|op-1|${SEAT.handle}`)
      storeRef = memory
      return (
        <main className="console">
          <SessionEnds.Provider value={() => {}}>
            <Drafts.Provider value={memory}>
              <CardWorkActions cardId={CARD} seat={SEAT} />
            </Drafts.Provider>
          </SessionEnds.Provider>
        </main>
      )
    }

    const view = render(<WithExposedStore />)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })

    const topStatus = view.container.querySelector('section[aria-label="Card work actions"] > p[role="status"]') as HTMLElement
    const woSel = view.container.querySelector('[id$="-cwa-wo-select"]') as HTMLSelectElement
    const causeSel = view.container.querySelector('[id$="-cwa-wo-cause"]') as HTMLSelectElement
    const woBtn = woSel.closest('.esc')!.querySelector('button.signhold') as HTMLButtonElement

    fireEvent.change(woSel, { target: { value: WO_1 } })
    fireEvent.change(causeSel, { target: { value: 'done' } })
    failGetWith = '500'
    await holdButton(woBtn)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(topStatus.textContent).toContain(`Work order ${WO_1} closed (done).`)
    expect(view.container.querySelector('.escrefused[role="status"]')?.textContent).toContain('(500)')
    expect(view.container.querySelector('[id$="-cwa-wo-select"]')).toBeNull()

    // Part B: Reload healthy work orders, trigger Control 6 409 refusal, then fail follow-up GET via sibling holds act -> 409 refusal MUST survive!
    failGetWith = 'ok'
    await act(async () => {
      storeRef!.markActed(`holds:${CARD}`)
      await Promise.resolve()
      await Promise.resolve()
    })
    const woSel2 = view.container.querySelector('[id$="-cwa-wo-select"]') as HTMLSelectElement
    const causeSel2 = view.container.querySelector('[id$="-cwa-wo-cause"]') as HTMLSelectElement
    const woBtn2 = woSel2.closest('.esc')!.querySelector('button.signhold') as HTMLButtonElement
    expect(woSel2).toBeTruthy()

    postResponse = json({ detail: 'work order is already closed by colleague' }, 409)
    fireEvent.change(woSel2, { target: { value: WO_1 } })
    fireEvent.change(causeSel2, { target: { value: 'done' } })
    await holdButton(woBtn2)
    await act(async () => {})
    expect(view.container.textContent).toContain('work order is already closed by colleague')

    // Sibling holds act triggers follow-up GET /late-disposition which fails with network error -> 409 refusal MUST NOT be erased!
    const getsBeforeFail = getCount
    failGetWith = 'network'
    await act(async () => {
      storeRef!.markActed(`holds:${CARD}`)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(getCount).toBeGreaterThan(getsBeforeFail)
    expect(view.container.querySelector('[id$="-cwa-wo-select"]')).toBeNull()
    expect(view.container.querySelector('.escrefused[role="status"]')?.textContent).toContain('offline')
    expect(view.container.textContent).toContain('work order is already closed by colleague')

    // Even when a later follow-up GET succeeds with 0 closable work orders, the 409 refusal STILL survives!
    failGetWith = 'closed'
    await act(async () => {
      storeRef!.markActed(`caseroom:${CARD}`)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(view.container.querySelector('[id$="-cwa-wo-select"]')).toBeNull()
    expect(view.container.querySelector('.escrefused[role="status"]')?.textContent).toContain('work order is already closed by colleague')
  })

  it('F3: releasing a completed 900ms pointer hold after >450ms 409/422/500 refusal never opens .confirmstep, while a subsequent fresh assistive click does', async () => {
    vi.useFakeTimers()
    let resolvePost!: (r: Response) => void
    mockConsoleApi({
      post: () => new Promise<Response>((r) => { resolvePost = r }),
    })

    const { container } = render(<WithSeatDrafts />)
    const reasonIn = container.querySelector('[id$="-cwa-not-campus-reason"]') as HTMLInputElement
    const row = reasonIn.closest('.esc') as HTMLElement
    const btn = row.querySelector('button.signhold') as HTMLButtonElement
    fireEvent.change(reasonIn, { target: { value: 'Municipal transit stop outside campus' } })

    for (const [status, detail] of [
      [409, 'blocked by active overlay'],
      [422, 'invalid disposition state'],
      [500, 'upstream timeout'],
    ] as const) {
      // Hold pointer down for full 900ms -> commit starts pending POST (do NOT release pointer yet!)
      fireEvent.pointerDown(btn, { button: 0 })
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
      expect(btn.disabled).toBe(true)

      // POST takes 700ms (> 450ms SUPPRESS_CLICK_MS!) before settling with refusal
      await act(async () => { await vi.advanceTimersByTimeAsync(700) })
      await act(async () => { resolvePost(json({ detail }, status)) })
      expect(btn.disabled).toBe(false)
      expect(within(row).getByRole('status').textContent).toContain(detail)

      // Operator now lifts finger/mouse -> pointerUp followed by browser trailing synthetic click
      fireEvent.pointerUp(btn)
      fireEvent.click(btn)
      expect(within(row).queryByRole('group')).toBeNull()

      // Subsequent fresh assistive click (bare click with no pointerDown) MUST immediately open .confirmstep
      fireEvent.click(btn)
      const group = within(row).getByRole('group')
      expect(group).toBeTruthy()
      fireEvent.keyDown(group, { key: 'Escape' })
      expect(within(row).queryByRole('group')).toBeNull()
    }

    // Slow >450ms 200 OK where draft is re-armed while pointer is still held: release MUST NOT open .confirmstep
    fireEvent.pointerDown(btn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    await act(async () => { await vi.advanceTimersByTimeAsync(700) })
    await act(async () => { resolvePost(json({ disposed: 'not_campus', card_id: CARD }, 200)) })
    // Re-arm button before pointerUp (simulating ready dropping false->true while pointer stayed down)
    fireEvent.change(reasonIn, { target: { value: 'Second reason after slow 200' } })
    expect(btn.disabled).toBe(false)
    fireEvent.pointerUp(btn)
    fireEvent.click(btn)
    expect(within(row).queryByRole('group')).toBeNull()
    // Subsequent fresh assistive click MUST open .confirmstep
    fireEvent.click(btn)
    expect(within(row).getByRole('group')).toBeTruthy()
  })

  it('F4: active 900ms hold cancels on hidden visibilitychange, pagehide, popstate, capture scroll, and resize, and deterministically cleans up all listeners', async () => {
    vi.useFakeTimers()
    const api = mockConsoleApi()

    // Track listener attach/detach balance on window and document
    const winAdded: Array<[string, EventListenerOrEventListenerObject, unknown]> = []
    const winRemoved: Array<[string, EventListenerOrEventListenerObject, unknown]> = []
    const docAdded: Array<[string, EventListenerOrEventListenerObject, unknown]> = []
    const docRemoved: Array<[string, EventListenerOrEventListenerObject, unknown]> = []
    const origWinAdd = window.addEventListener.bind(window)
    const origWinRemove = window.removeEventListener.bind(window)
    const origDocAdd = document.addEventListener.bind(document)
    const origDocRemove = document.removeEventListener.bind(document)
    const trackedEvents = new Set(['visibilitychange', 'pagehide', 'popstate', 'scroll', 'resize'])

    vi.spyOn(window, 'addEventListener').mockImplementation((type, listener, options) => {
      if (trackedEvents.has(type)) winAdded.push([type, listener, options])
      return origWinAdd(type, listener, options)
    })
    vi.spyOn(window, 'removeEventListener').mockImplementation((type, listener, options) => {
      if (trackedEvents.has(type)) winRemoved.push([type, listener, options])
      return origWinRemove(type, listener, options)
    })
    vi.spyOn(document, 'addEventListener').mockImplementation((type, listener, options) => {
      if (trackedEvents.has(type)) docAdded.push([type, listener, options])
      return origDocAdd(type, listener, options)
    })
    vi.spyOn(document, 'removeEventListener').mockImplementation((type, listener, options) => {
      if (trackedEvents.has(type)) docRemoved.push([type, listener, options])
      return origDocRemove(type, listener, options)
    })

    const { container, unmount } = render(<WithSeatDrafts />)
    const reasonIn = container.querySelector('[id$="-cwa-not-campus-reason"]') as HTMLInputElement
    const row = reasonIn.closest('.esc') as HTMLElement
    const btn = row.querySelector('button.signhold') as HTMLButtonElement
    fireEvent.change(reasonIn, { target: { value: 'County easement outside campus' } })

    // Idle mount must NOT bind hold-cancellation listeners
    expect(winAdded).toHaveLength(0)
    expect(docAdded).toHaveLength(0)

    // 1. visibilitychange (hidden) cancels active hold; visible visibilitychange does NOT cancel
    let hiddenVal = false
    let visState = 'visible'
    Object.defineProperty(document, 'hidden', { configurable: true, get: () => hiddenVal })
    Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => visState })
    try {
      fireEvent.pointerDown(btn, { button: 0 })
      expect(btn.classList.contains('holding')).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(400) })
      // Non-hidden visibilitychange must NOT cancel
      act(() => { document.dispatchEvent(new Event('visibilitychange')) })
      expect(btn.classList.contains('holding')).toBe(true)
      // Hidden visibilitychange MUST cancel + suppress trailing click
      hiddenVal = true
      visState = 'hidden'
      act(() => { document.dispatchEvent(new Event('visibilitychange')) })
      expect(btn.classList.contains('holding')).toBe(false)
      fireEvent.click(btn)
      expect(within(row).queryByRole('group')).toBeNull()
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
      expect(api.posts).toHaveLength(0)
    } finally {
      delete (document as unknown as Record<string, unknown>).hidden
      delete (document as unknown as Record<string, unknown>).visibilityState
    }

    // 2. pagehide cancels active hold
    fireEvent.pointerDown(btn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    act(() => { window.dispatchEvent(new Event('pagehide')) })
    expect(btn.classList.contains('holding')).toBe(false)
    fireEvent.click(btn)
    expect(within(row).queryByRole('group')).toBeNull()
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(api.posts).toHaveLength(0)

    // 3. popstate cancels active hold
    fireEvent.pointerDown(btn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    act(() => { window.dispatchEvent(new Event('popstate')) })
    expect(btn.classList.contains('holding')).toBe(false)
    fireEvent.click(btn)
    expect(within(row).queryByRole('group')).toBeNull()
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(api.posts).toHaveLength(0)

    // 4. scroll (non-bubbling event on inner scrollable container -> caught via capture!) cancels active hold
    const scroller = document.createElement('div')
    container.appendChild(scroller)
    fireEvent.pointerDown(btn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    act(() => { scroller.dispatchEvent(new Event('scroll', { bubbles: false })) })
    expect(btn.classList.contains('holding')).toBe(false)
    fireEvent.click(btn)
    expect(within(row).queryByRole('group')).toBeNull()
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(api.posts).toHaveLength(0)

    // 5. resize cancels active hold (and Space-key hold too)
    fireEvent.keyDown(btn, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    act(() => { window.dispatchEvent(new Event('resize')) })
    expect(btn.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(api.posts).toHaveLength(0)

    // 6. Early release + unmount both clean up every listener deterministically
    fireEvent.pointerDown(btn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(200) })
    fireEvent.pointerUp(btn)
    fireEvent.pointerDown(btn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(200) })
    unmount()

    expect(winAdded.length).toBeGreaterThan(0)
    expect(docAdded.length).toBeGreaterThan(0)
    expect(winRemoved).toHaveLength(winAdded.length)
    expect(docRemoved).toHaveLength(docAdded.length)
  })

  it('[R2-F2] persists 409 stale refusal and 200 OK confirmation across issue 941 route unmount/remount inside SeatMemoryScope, survives 500 re-read, and clears on healthy unmount or seat switch', async () => {
    const SEAT_B: Seat = { handle: 'ops-patel', display_name: 'Ops Patel' }
    let woOpen = true
    let failRead = false
    let resolvePost!: (r: Response) => void
    let postCount = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.includes(`/work-orders/${WO_1}/close`)) {
        postCount += 1
        return new Promise<Response>((res) => { resolvePost = res })
      }
      if (url.endsWith('/late-disposition')) {
        if (failRead) return Promise.resolve(json({ detail: 'read store unavailable' }, 500))
        return Promise.resolve(json(lateDispositionBody(woOpen ? undefined : [])))
      }
      return Promise.resolve(json({ ok: true }))
    })

    function ScopedHost({ mounted, seat = SEAT }: { mounted: boolean; seat?: Seat }) {
      const store = useSeatMemory(seat.handle)
      return (
        <Drafts.Provider value={store}>
          <main className="console">
            {mounted ? <CardWorkActions cardId={CARD} seat={seat} /> : <p>away</p>}
          </main>
        </Drafts.Provider>
      )
    }

    // Part A: 409 refusal settling while unmounted hydrates on remount after WO_1 leaves closable list
    const viewA = render(
      <SeatMemoryScope>
        <ScopedHost mounted />
      </SeatMemoryScope>,
    )
    const woRowA = await waitFor(() => {
      const sel = viewA.container.querySelector('[id$="-cwa-wo-select"]')
      expect(sel).toBeTruthy()
      return sel!.closest('.esc') as HTMLElement
    })
    fireEvent.change(viewA.container.querySelector('[id$="-cwa-wo-select"]')!, { target: { value: WO_1 } })
    fireEvent.change(viewA.container.querySelector('[id$="-cwa-wo-cause"]')!, { target: { value: 'done' } })
    fireEvent.click(woRowA.querySelector('button.signhold') as HTMLButtonElement)
    fireEvent.click(within(woRowA).getByRole('button', { name: /Confirm:/i }))
    await waitFor(() => expect(postCount).toBe(1))

    // Unmount before 409 settles
    viewA.rerender(<SeatMemoryScope><ScopedHost mounted={false} /></SeatMemoryScope>)
    woOpen = false
    await act(async () => {
      resolvePost(json({ detail: 'work order already closed by another seat' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })

    // Remount -> 409 refusal MUST hydrate visibly even though WO_1 is no longer closable
    viewA.rerender(<SeatMemoryScope><ScopedHost mounted /></SeatMemoryScope>)
    expect(await screen.findByText(/work order already closed by another seat/i)).toBeTruthy()
    expect(await screen.findByText(/No work orders recorded on this card\./i)).toBeTruthy()

    // Unmount AFTER healthy settled read clears presented banner so subsequent remount is clean
    viewA.rerender(<SeatMemoryScope><ScopedHost mounted={false} /></SeatMemoryScope>)
    viewA.rerender(<SeatMemoryScope><ScopedHost mounted /></SeatMemoryScope>)
    await screen.findByText(/No work orders recorded on this card\./i)
    expect(screen.queryByText(/work order already closed by another seat/i)).toBeNull()
    viewA.unmount()

    // Part B: 200 OK settling while unmounted survives failed 500 follow-up read on remount and clears on seat switch
    woOpen = true
    failRead = false
    postCount = 0
    const viewB = render(
      <SeatMemoryScope>
        <ScopedHost mounted />
      </SeatMemoryScope>,
    )
    const woRowB = await waitFor(() => {
      const sel = viewB.container.querySelector('[id$="-cwa-wo-select"]')
      expect(sel).toBeTruthy()
      return sel!.closest('.esc') as HTMLElement
    })
    fireEvent.change(viewB.container.querySelector('[id$="-cwa-wo-select"]')!, { target: { value: WO_1 } })
    fireEvent.change(viewB.container.querySelector('[id$="-cwa-wo-cause"]')!, { target: { value: 'done' } })
    fireEvent.click(woRowB.querySelector('button.signhold') as HTMLButtonElement)
    fireEvent.click(within(woRowB).getByRole('button', { name: /Confirm:/i }))
    await waitFor(() => expect(postCount).toBe(1))

    viewB.rerender(<SeatMemoryScope><ScopedHost mounted={false} /></SeatMemoryScope>)
    failRead = true
    await act(async () => {
      resolvePost(json({ closed: true, wo_id: WO_1 }, 200))
      await Promise.resolve()
      await Promise.resolve()
    })

    viewB.rerender(<SeatMemoryScope><ScopedHost mounted /></SeatMemoryScope>)
    expect(await screen.findByText(/Work-order list unavailable \(500\)/i)).toBeTruthy()
    expect(screen.getByText(new RegExp(`Work order ${WO_1} closed`, 'i'))).toBeTruthy()

    // Unmount while follow-up read was 500 (NOT healthy settled) -> banner MUST survive remount!
    viewB.rerender(<SeatMemoryScope><ScopedHost mounted={false} /></SeatMemoryScope>)
    viewB.rerender(<SeatMemoryScope><ScopedHost mounted /></SeatMemoryScope>)
    expect(await screen.findByText(new RegExp(`Work order ${WO_1} closed`, 'i'))).toBeTruthy()

    // Seat switch wipes persisted banner immediately
    failRead = false
    viewB.rerender(<SeatMemoryScope><ScopedHost mounted seat={SEAT_B} /></SeatMemoryScope>)
    expect(viewB.container.textContent).not.toContain(`Work order ${WO_1} closed`)
  })

  it('[R2-F3] visibilitychange (hidden) and pagehide during in-flight pointer-committed POST leak 0 listeners and allow immediate bare assistive click', async () => {
    vi.useFakeTimers()
    let resolvePost!: (r: Response) => void
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        return new Promise<Response>((res) => { resolvePost = res })
      }
      if (url.endsWith('/late-disposition')) return Promise.resolve(json(lateDispositionBody()))
      return Promise.resolve(json({ ok: true }))
    })

    const activeWin = new Set<string>()
    const origAdd = window.addEventListener.bind(window)
    const origRem = window.removeEventListener.bind(window)
    const ids = new WeakMap<object, number>()
    let seq = 1
    const tag = (type: string, fn: unknown, opts: unknown) => {
      const cap = typeof opts === 'boolean' ? opts : Boolean((opts as AddEventListenerOptions)?.capture)
      let id = 0
      if (fn && (typeof fn === 'object' || typeof fn === 'function')) {
        id = ids.get(fn as object) || 0
        if (!id) { id = seq++; ids.set(fn as object, id) }
      }
      return `${type}:${id}:${cap}`
    }
    vi.spyOn(window, 'addEventListener').mockImplementation((t, fn, opts) => {
      if (t === 'pointerup' || t === 'pointercancel') activeWin.add(tag(t, fn, opts))
      return origAdd(t, fn, opts)
    })
    vi.spyOn(window, 'removeEventListener').mockImplementation((t, fn, opts) => {
      if (t === 'pointerup' || t === 'pointercancel') activeWin.delete(tag(t, fn, opts))
      return origRem(t, fn, opts)
    })

    const { container } = render(<WithSeatDrafts />)
    const reasonIn = container.querySelector('[id$="-cwa-not-campus-reason"]') as HTMLInputElement
    const row = reasonIn.closest('.esc') as HTMLElement
    const btn = row.querySelector('button.signhold') as HTMLButtonElement
    fireEvent.change(reasonIn, { target: { value: 'Off-campus easement' } })

    for (const mode of ['visibilitychange', 'pagehide'] as const) {
      fireEvent.pointerDown(btn, { button: 0, pointerId: mode === 'pagehide' ? 2 : 1, isPrimary: true })
      expect(btn.classList.contains('holding')).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
      expect(activeWin.size).toBe(2)

      if (mode === 'visibilitychange') {
        Object.defineProperty(document, 'hidden', { configurable: true, get: () => true })
        Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' })
        act(() => { document.dispatchEvent(new Event('visibilitychange')) })
        delete (document as unknown as Record<string, unknown>).hidden
        delete (document as unknown as Record<string, unknown>).visibilityState
      } else {
        act(() => { window.dispatchEvent(new Event('pagehide')) })
      }
      expect(activeWin.size).toBe(0)

      await act(async () => {
        await vi.advanceTimersByTimeAsync(600)
        resolvePost(json({ detail: 'server check failed' }, 422))
        await Promise.resolve()
        await Promise.resolve()
      })
      expect(btn.disabled).toBe(false)
      expect(activeWin.size).toBe(0)

      // Bare issue 961 assistive click opens .confirmstep immediately
      fireEvent.click(btn)
      const group = within(row).getByRole('group')
      expect(group).toBeTruthy()
      fireEvent.keyDown(group, { key: 'Escape' })
      expect(within(row).queryByRole('group')).toBeNull()
    }
  })

  it('[R2-F4] mid-hold abort (scroll, resize, visualViewport, on-button contextmenu, blur) suppresses trailing click when pointer releases >450ms later, popstate cleans up cleanly, and fresh tap opens confirmstep', async () => {
    vi.useFakeTimers()
    mockConsoleApi()

    const vvTarget = new EventTarget()
    const origVv = Object.getOwnPropertyDescriptor(window, 'visualViewport')
    Object.defineProperty(window, 'visualViewport', { configurable: true, value: vvTarget })

    try {
      const { container } = render(<WithSeatDrafts />)
      const reasonIn = container.querySelector('[id$="-cwa-not-campus-reason"]') as HTMLInputElement
      const row = reasonIn.closest('.esc') as HTMLElement
      const btn = row.querySelector('button.signhold') as HTMLButtonElement
      fireEvent.change(reasonIn, { target: { value: 'Checking R2-F4 mid-hold abort release.' } })

      const aborts: Array<[string, () => void]> = [
        ['scroll', () => { window.dispatchEvent(new Event('scroll')) }],
        ['resize', () => { window.dispatchEvent(new Event('resize')) }],
        ['visualViewport.resize', () => { vvTarget.dispatchEvent(new Event('resize')) }],
        ['visualViewport.scroll', () => { vvTarget.dispatchEvent(new Event('scroll')) }],
        ['contextmenu', () => { fireEvent.contextMenu(btn) }],
        ['blur', () => { fireEvent.blur(btn) }],
      ]

      for (const [idx, [label, trigger]] of aborts.entries()) {
        const pid = 50 + idx
        fireEvent.pointerDown(btn, { button: 0, pointerId: pid, isPrimary: true })
        expect(btn.classList.contains('holding'), `${label} must start hold`).toBe(true)
        await act(async () => { await vi.advanceTimersByTimeAsync(200) })
        act(() => { trigger() })
        expect(btn.classList.contains('holding'), `${label} must cancel hold`).toBe(false)

        // Finger stays down for >450ms, then lifts on the button -> trailing click MUST be suppressed
        await act(async () => { await vi.advanceTimersByTimeAsync(650) })
        fireEvent.pointerUp(btn, { button: 0, pointerId: pid, isPrimary: true })
        fireEvent.click(btn)
        expect(within(row).queryByRole('group'), `${label} trailing click must not open confirmstep`).toBeNull()

        // Fresh deliberate tap opens .confirmstep cleanly
        fireEvent.pointerDown(btn, { button: 0, pointerId: pid + 100, isPrimary: true })
        await act(async () => { await vi.advanceTimersByTimeAsync(40) })
        fireEvent.pointerUp(btn, { button: 0, pointerId: pid + 100, isPrimary: true })
        fireEvent.click(btn)
        const group = within(row).getByRole('group')
        expect(group, `${label} fresh tap must open confirmstep`).toBeTruthy()
        fireEvent.keyDown(group, { key: 'Escape' })
        expect(within(row).queryByRole('group')).toBeNull()
      }

      // popstate (navigation) cancels hold, suppresses immediate trailing click, and never locks out subsequent clicks if pointerup is dropped
      fireEvent.pointerDown(btn, { button: 0, pointerId: 99, isPrimary: true })
      expect(btn.classList.contains('holding')).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(200) })
      act(() => { window.dispatchEvent(new Event('popstate')) })
      expect(btn.classList.contains('holding')).toBe(false)
      fireEvent.click(btn)
      expect(within(row).queryByRole('group')).toBeNull()
      await act(async () => { await vi.advanceTimersByTimeAsync(500) })
      fireEvent.click(btn)
      expect(within(row).getByRole('group')).toBeTruthy()
      fireEvent.keyDown(within(row).getByRole('group'), { key: 'Escape' })
    } finally {
      if (origVv) Object.defineProperty(window, 'visualViewport', origVv)
      else delete (window as unknown as Record<string, unknown>).visualViewport
    }
  })

  it('[holdToSign v2] prevented on-button contextmenu preserves release suppression while off-button contextmenu tears down cleanly, and card switch abandons prior card listeners', async () => {
    vi.useFakeTimers()
    const CARD_B = '11111111-2222-4333-8444-555555555598'
    const api = mockConsoleApi()

    const activeWin = new Set<string>()
    const origAdd = window.addEventListener.bind(window)
    const origRem = window.removeEventListener.bind(window)
    const ids = new WeakMap<object, number>()
    let seq = 1
    const tag = (type: string, fn: unknown, opts: unknown) => {
      const cap = typeof opts === 'boolean' ? opts : Boolean((opts as AddEventListenerOptions)?.capture)
      let id = 0
      if (fn && (typeof fn === 'object' || typeof fn === 'function')) {
        id = ids.get(fn as object) || 0
        if (!id) { id = seq++; ids.set(fn as object, id) }
      }
      return `${type}:${id}:${cap}`
    }
    vi.spyOn(window, 'addEventListener').mockImplementation((t, fn, opts) => {
      if (t === 'pointerup' || t === 'pointercancel' || t === 'contextmenu') {
        activeWin.add(tag(t, fn, opts))
      }
      return origAdd(t, fn, opts)
    })
    vi.spyOn(window, 'removeEventListener').mockImplementation((t, fn, opts) => {
      if (t === 'pointerup' || t === 'pointercancel' || t === 'contextmenu') {
        activeWin.delete(tag(t, fn, opts))
      }
      return origRem(t, fn, opts)
    })

    const view = render(<WithSeatDrafts cardId={CARD} />)
    const reasonIn = view.container.querySelector('[id$="-cwa-not-campus-reason"]') as HTMLInputElement
    const row = reasonIn.closest('.esc') as HTMLElement
    const btn = row.querySelector('button.signhold') as HTMLButtonElement
    const innerSmall = btn.querySelector('small') as HTMLElement
    fireEvent.change(reasonIn, { target: { value: 'Checking on-button vs off-button contextmenu.' } })

    // 1. On-button contextmenu (including inner <small>) calls preventDefault, cancels hold,
    //    preserves release watch, and swallows trailing click after pointer release
    fireEvent.pointerDown(btn, { button: 0, pointerId: 10, pointerType: 'touch', isPrimary: true })
    expect(btn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    const onBtnEv = new MouseEvent('contextmenu', { bubbles: true, cancelable: true })
    act(() => { innerSmall.dispatchEvent(onBtnEv) })
    expect(onBtnEv.defaultPrevented).toBe(true)
    expect(btn.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })
    fireEvent.pointerUp(btn, { button: 0, pointerId: 10, pointerType: 'touch', isPrimary: true })
    fireEvent.click(btn)
    expect(within(row).queryByRole('group')).toBeNull()
    expect(api.posts).toHaveLength(0)

    // 2. Off-button contextmenu (document.body) is NOT prevented, tears down hold + watchers
    //    to 0 listeners, and allows immediate bare assistive click -> .confirmstep
    fireEvent.pointerDown(btn, { button: 0, pointerId: 11, pointerType: 'touch', isPrimary: true })
    expect(btn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    const offBtnEv = new MouseEvent('contextmenu', { bubbles: true, cancelable: true })
    act(() => { document.body.dispatchEvent(offBtnEv) })
    expect(offBtnEv.defaultPrevented).toBe(false)
    expect(btn.classList.contains('holding')).toBe(false)
    expect(activeWin.size).toBe(0)
    fireEvent.click(btn)
    const group = within(row).getByRole('group')
    expect(group).toBeTruthy()
    expect(document.activeElement).toBe(group)
    fireEvent.click(within(group).getByRole('button', { name: 'Cancel' }))
    expect(within(row).queryByRole('group')).toBeNull()
    expect(document.activeElement).toBe(btn)

    // 3. Card switch mid-hold abandons prior card's store listeners cleanly (0 leaked listeners)
    fireEvent.pointerDown(btn, { button: 0, pointerId: 12, pointerType: 'touch', isPrimary: true })
    expect(btn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(400) })
    view.rerender(<WithSeatDrafts cardId={CARD_B} />)
    expect(activeWin.size).toBe(0)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(api.posts).toHaveLength(0)

    // 4. Unmount cleans up deterministically
    view.unmount()
    expect(activeWin.size).toBe(0)
  })

  it('[Pre-Attack P0] standalone CardWorkActions shares fallback Drafts context so WO close re-fetches and Control 6 refusals never leak across cardId or seat changes', async () => {
    const CARD_B = '11111111-2222-4333-8444-555555555597'
    const SEAT_B: Seat = { handle: 'ops-patel', display_name: 'Ops Patel' }
    let wo1Closed = false
    let nextPost: Response = json({ wo_id: WO_1, state: 'closed', cause: 'done' }, 200)
    const gets: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if ((init?.method || 'GET').toUpperCase() === 'POST') {
        if (nextPost.ok) wo1Closed = true
        return nextPost
      }
      gets.push(url)
      if (url.endsWith('/late-disposition')) {
        const requestedCard = url.includes(CARD_B) ? CARD_B : CARD
        const orders = requestedCard === CARD_B
          ? [{
            wo_id: WO_2,
            state: 'linked',
            created_at: '2026-12-20T13:00:00Z',
            local_close_causes: [],
            abandoned: false,
            foreign_provenance: 'unknown' as const,
          }]
          : wo1Closed
            ? [{
              wo_id: WO_1,
              state: 'closed',
              created_at: '2026-12-20T12:00:00Z',
              local_close_causes: ['done'],
              abandoned: false,
              foreign_provenance: 'unknown' as const,
            }, {
              wo_id: WO_2,
              state: 'status_synced',
              created_at: '2026-12-20T13:00:00Z',
              local_close_causes: [],
              abandoned: false,
              foreign_provenance: 'unknown' as const,
            }]
            : undefined
        return json({ ...lateDispositionBody(orders), card_id: requestedCard }, 200)
      }
      return json({ detail: 'unexpected' }, 404)
    })

    // Standalone render with NO outer Drafts.Provider
    const view = render(<CardWorkActions cardId={CARD} seat={SEAT} />)
    const getWoSelect = () =>
      view.container.querySelector('select[id$="-cwa-wo-select"]') as HTMLSelectElement | null
    const getCauseSelect = () =>
      view.container.querySelector('select[id$="-cwa-wo-cause"]') as HTMLSelectElement | null

    await waitFor(() => expect(getWoSelect()).toBeTruthy())
    const getsBeforeClose = gets.length
    fireEvent.change(getWoSelect()!, { target: { value: WO_1 } })
    fireEvent.change(getCauseSelect()!, { target: { value: 'done' } })
    const woRow = getWoSelect()!.closest('.esc') as HTMLElement
    fireEvent.click(woRow.querySelector('button.signhold') as HTMLButtonElement)
    fireEvent.click(within(woRow).getByRole('button', { name: /Confirm:/ }))

    // (a) Closing WO_1 MUST trigger a /late-disposition re-fetch and remove WO_1 from Control 6
    await waitFor(() => {
      expect(gets.length).toBeGreaterThan(getsBeforeClose)
      const sel = getWoSelect()
      expect(sel).toBeTruthy()
      const vals = [...sel!.options].map((o) => o.value).filter(Boolean)
      expect(vals).toEqual([WO_2])
    })

    // (b) Trigger a 409 refusal on Card A / Seat A, then switch cardId and seat -> refusal MUST NOT leak
    nextPost = json({ detail: 'standalone work order already closed' }, 409)
    fireEvent.change(getWoSelect()!, { target: { value: WO_2 } })
    fireEvent.change(getCauseSelect()!, { target: { value: 'done' } })
    const woRow2 = getWoSelect()!.closest('.esc') as HTMLElement
    fireEvent.click(woRow2.querySelector('button.signhold') as HTMLButtonElement)
    fireEvent.click(within(woRow2).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => {
      expect(view.container.textContent).toContain('standalone work order already closed')
    })

    view.rerender(<CardWorkActions cardId={CARD_B} seat={SEAT} />)
    expect(view.container.textContent).not.toContain('standalone work order already closed')

    view.rerender(<CardWorkActions cardId={CARD} seat={SEAT} />)
    await waitFor(() => {
      expect(view.container.textContent).toContain('standalone work order already closed')
    })

    view.rerender(<CardWorkActions cardId={CARD} seat={SEAT_B} />)
    expect(view.container.textContent).not.toContain('standalone work order already closed')
  })

  it('[Pre-Attack P1-DOM] dual-mounted CardWorkActions produces zero duplicate DOM ids and never puts whitespace or raw cardId into HTML IDs / ARIA IDREFS', async () => {
    mockConsoleApi()
    const dual = render(
      <div>
        <WithSeatDrafts cardId={CARD} seat={SEAT} />
        <WithSeatDrafts cardId={CARD} seat={SEAT} />
      </div>,
    )
    await waitFor(() => {
      const selects = dual.container.querySelectorAll('select[id$="-cwa-wo-select"]')
      expect(selects).toHaveLength(2)
    })
    const ids = [...dual.container.querySelectorAll('[id]')].map((el) => el.id)
    expect(ids.length).toBeGreaterThan(20)
    expect(new Set(ids).size).toBe(ids.length)
    for (const id of ids) {
      expect(/\s/.test(id), `id ${JSON.stringify(id)} must not contain whitespace`).toBe(false)
      expect(id.includes(CARD), `id ${JSON.stringify(id)} must not interpolate raw cardId`).toBe(false)
    }
    dual.unmount()

    // Whitespace cardId never produces whitespace-corrupted IDs or broken ARIA IDREFS
    const bad = render(<WithSeatDrafts cardId="card with spaces" seat={SEAT} />)
    for (const el of [...bad.container.querySelectorAll('[id]')]) {
      expect(/\s/.test(el.id), `id ${JSON.stringify(el.id)} must not contain whitespace`).toBe(false)
    }
    bad.unmount()
  })

  it('[Pre-Attack P1-safeId] rejects invisible filler glyphs, backslashes, and duplicate wo_ids in parseWorkOrders, and fires 0 GETs / 0 armed controls for unsafe cardId', async () => {
    const badOrdersCases = [
      [{ wo_id: '\u2800', state: 'linked', created_at: '2026-12-20T12:00:00Z', local_close_causes: [], abandoned: false, foreign_provenance: 'unknown' as const }],
      [{ wo_id: '\u3164', state: 'linked', created_at: '2026-12-20T12:00:00Z', local_close_causes: [], abandoned: false, foreign_provenance: 'unknown' as const }],
      [{ wo_id: 'wo\\escape', state: 'linked', created_at: '2026-12-20T12:00:00Z', local_close_causes: [], abandoned: false, foreign_provenance: 'unknown' as const }],
      [
        { wo_id: WO_1, state: 'linked', created_at: '2026-12-20T12:00:00Z', local_close_causes: [], abandoned: false, foreign_provenance: 'unknown' as const },
        { wo_id: WO_1, state: 'status_synced', created_at: '2026-12-20T13:00:00Z', local_close_causes: [], abandoned: false, foreign_provenance: 'unknown' as const },
      ],
    ]
    for (const badOrders of badOrdersCases) {
      vi.restoreAllMocks()
      mockConsoleApi({
        lateDisposition: () => json(lateDispositionBody(badOrders), 200),
      })
      const view = render(<CardWorkActions cardId={CARD} seat={SEAT} />)
      await waitFor(() => {
        expect(view.container.querySelector('.escrefused[role="status"]')?.textContent).toContain('incomplete')
      })
      expect(view.container.querySelector('select[id$="-cwa-wo-select"]')).toBeNull()
      view.unmount()
    }

    for (const badCardId of ['..', '.', '\u2800', '\u3164', 'card/1', 'card\\1', 'card 1']) {
      vi.restoreAllMocks()
      const api = mockConsoleApi()
      const view = render(<CardWorkActions cardId={badCardId} seat={SEAT} />)
      await act(async () => {
        await Promise.resolve()
        await Promise.resolve()
      })
      expect(api.gets, `unsafe cardId ${JSON.stringify(badCardId)} must fire 0 GETs`).toHaveLength(0)
      expect(view.container.querySelectorAll('button.signhold')).toHaveLength(0)
      expect(view.container.querySelector('.escrefused[role="status"]')).toBeTruthy()
      view.unmount()
    }
  })

  it('[Pre-Attack P1-storeSwap] swapping Drafts.Provider store for the same seatHandle re-fetches /late-disposition and clears stale woRead and confirmation banner', async () => {
    let getCount = 0
    let resolveSwapGet!: (r: Response) => void
    mockConsoleApi({
      lateDisposition: () => {
        getCount += 1
        if (getCount === 1) return json(lateDispositionBody(), 200)
        return new Promise<Response>((r) => { resolveSwapGet = r })
      },
    })

    const stableSessionEnd = () => {}
    let store1Ref: ReturnType<typeof useSeatMemory> = null
    function InPlaceStoreSwapHost({ scopeSlot }: { scopeSlot: 1 | 2 }) {
      const store1 = useSeatMemory(`tenant-1|op-1|${SEAT.handle}`)
      const store2 = useSeatMemory(`tenant-1|op-1|${SEAT.handle}`)
      store1Ref = store1
      const activeStore = scopeSlot === 1 ? store1 : store2
      return (
        <main className="console">
          <SessionEnds.Provider value={stableSessionEnd}>
            <Drafts.Provider value={activeStore}>
              <CardWorkActions cardId={CARD} seat={SEAT} />
            </Drafts.Provider>
          </SessionEnds.Provider>
        </main>
      )
    }

    const view = render(<InPlaceStoreSwapHost scopeSlot={1} />)
    const getWoSelect = () =>
      view.container.querySelector('select[id$="-cwa-wo-select"]') as HTMLSelectElement | null
    await waitFor(() => expect(getWoSelect()).toBeTruthy())
    expect(getCount).toBe(1)

    // Seed an acted banner on store1 WITHOUT changing acted/woActed epochs (both remain 0 on store1 and store2)
    act(() => {
      store1Ref!.setRefusal(
        `cwa:banner:${CARD}`,
        JSON.stringify({ kind: 'acted', seq: 1, message: `Triage ratified on card ${CARD}.` }),
      )
    })
    const topStatus = view.container.querySelector('section[aria-label="Card work actions"] > p[role="status"]') as HTMLElement
    expect(topStatus.textContent).toContain(`Triage ratified on card ${CARD}.`)

    // Swap Drafts.Provider to fresh store2 for the SAME seatHandle -> must drop stale woRead + stale banner and re-fetch!
    view.rerender(<InPlaceStoreSwapHost scopeSlot={2} />)
    expect(getCount).toBe(2)
    expect(getWoSelect()).toBeNull()
    expect(topStatus.textContent).toBe('')

    await act(async () => {
      resolveSwapGet(json(lateDispositionBody([
        { wo_id: WO_2, state: 'linked', created_at: '2026-12-20T14:00:00Z', local_close_causes: [], abandoned: false, foreign_provenance: 'unknown' },
      ]), 200))
    })
    await waitFor(() => {
      const sel = getWoSelect()
      expect(sel).toBeTruthy()
      expect([...sel!.options].map((o) => o.value).filter(Boolean)).toEqual([WO_2])
    })
  })

  it('[Pre-Attack P2] invisible-only seat.display_name falls back to seat.handle in attribution', async () => {
    mockConsoleApi()
    const { container } = render(
      <WithSeatDrafts cardId={CARD} seat={{ handle: 'dean-rivera', display_name: '\u2800' }} />,
    )
    await waitFor(() => {
      expect(container.querySelector('select[id$="-cwa-wo-select"]')).toBeTruthy()
    })
    const smalls = [...container.querySelectorAll('button.signhold small')].map((el) => el.textContent || '')
    expect(smalls).toHaveLength(6)
    for (const text of smalls) {
      expect(text).toContain('dean-rivera')
      expect(text).not.toContain('\u2800')
    }
  })

  it('[R1 P1-1] mounted work-order close 409 re-fetches /late-disposition, renders .escrefused (not .refused), and moves focus to refusal when WO form unmounts', async () => {
    let getCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      const method = init?.method || 'GET'
      if (method === 'GET' && url.endsWith('/late-disposition')) {
        getCount += 1
        return json(
          getCount === 1
            ? lateDispositionBody([
                { wo_id: WO_1, state: 'linked', created_at: '2026-12-20T12:00:00Z', local_close_causes: [], abandoned: false, foreign_provenance: 'unknown' },
              ])
            : lateDispositionBody([
                { wo_id: WO_1, state: 'closed', created_at: '2026-12-20T12:00:00Z', local_close_causes: ['done'], abandoned: false, foreign_provenance: 'unknown' },
              ]),
          200,
        )
      }
      if (method === 'POST' && url.endsWith(`/work-orders/${WO_1}/close`)) {
        return json({ detail: 'Work order was already closed.' }, 409)
      }
      throw new Error(`unexpected ${method} ${url}`)
    })

    const { container } = render(<WithSeatDrafts cardId={CARD} seat={SEAT} />)
    await waitFor(() => expect(container.querySelector('select[id$="-cwa-wo-select"]')).toBeTruthy())
    expect(getCount).toBe(1)

    fireEvent.change(container.querySelector('select[id$="-cwa-wo-select"]')!, { target: { value: WO_1 } })
    fireEvent.change(container.querySelector('select[id$="-cwa-wo-cause"]')!, { target: { value: 'done' } })
    const holdBtn = screen.getByRole('button', { name: /Hold to close work order/i })
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const confirmBtn = screen.getByRole('button', { name: /Confirm: close work order/i })
    confirmBtn.focus()
    fireEvent.click(confirmBtn)

    await waitFor(() => expect(getCount).toBe(2))
    await waitFor(() => expect(container.querySelector('select[id$="-cwa-wo-select"]')).toBeNull())
    expect(container.querySelector('p.refused')).toBeNull()
    const refusal = container.querySelector('p.escrefused[role="status"]') as HTMLElement
    expect(refusal).toBeTruthy()
    expect(refusal.textContent).toContain('Work order was already closed.')
    await waitFor(() => expect(document.activeElement).toBe(refusal))
  })

  it('[R1 P1-6] in-flight sibling rejection never clears a concurrent committed 200 OK confirmation banner', async () => {
    const routePost = { resolve: (_r: Response) => {} }
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      const method = init?.method || 'GET'
      if (method === 'GET' && url.endsWith('/late-disposition')) {
        return json(lateDispositionBody([]), 200)
      }
      if (method === 'POST' && url.endsWith(`/cards/${CARD}/route`)) {
        return await new Promise<Response>((resolve) => { routePost.resolve = resolve })
      }
      if (method === 'POST' && url.endsWith(`/cards/${CARD}/not-campus`)) {
        return json({ ok: true }, 200)
      }
      throw new Error(`unexpected ${method} ${url}`)
    })

    const { container } = render(<WithSeatDrafts cardId={CARD} seat={SEAT} />)
    await waitFor(() => expect(container.querySelector('input[id$="-cwa-route-owner"]')).toBeTruthy())

    // Start ManualRoute POST (held in flight)
    fireEvent.change(container.querySelector('input[id$="-cwa-route-owner"]')!, { target: { value: 'ops-night' } })
    fireEvent.change(container.querySelector('input[id$="-cwa-route-reason"]')!, { target: { value: 'Night coverage handoff' } })
    fireEvent.keyDown(screen.getByRole('button', { name: /Hold to override route/i }), { key: 'Enter' })
    fireEvent.click(screen.getByRole('button', { name: /Confirm: override route/i }))

    // Commit NotCampus POST -> 200 OK banner appears
    fireEvent.change(container.querySelector('input[id$="-cwa-not-campus-reason"]')!, { target: { value: 'Outside campus boundary' } })
    fireEvent.keyDown(screen.getByRole('button', { name: /Hold to close as not-campus/i }), { key: 'Enter' })
    fireEvent.click(screen.getByRole('button', { name: /Confirm: close as not-campus/i }))

    const topStatus = container.querySelector('section[aria-label="Card work actions"] > p[role="status"]') as HTMLElement
    await waitFor(() => expect(topStatus.textContent).toContain(`Card ${CARD} closed as not campus.`))

    // Now the earlier in-flight ManualRoute POST fails 500 -> must NOT clear the committed 200 banner
    await act(async () => {
      routePost.resolve(json({ detail: 'Route service temporarily unavailable.' }, 500))
      await Promise.resolve()
      await Promise.resolve()
    })
    await waitFor(() => {
      expect(container.textContent).toContain('Route service temporarily unavailable.')
    })
    expect(topStatus.textContent).toContain(`Card ${CARD} closed as not campus.`)
  })
})
