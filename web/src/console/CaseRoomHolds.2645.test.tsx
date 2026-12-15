/** Issue #2645 Part 2 — CaseRoom and Holds visibility for Gate-6
 *  rolling-window `aggregate_cap_hold` (both `approved` pre-dispatch holds
 *  and quiet-hours `notice_active` executed-outbox thaw holds). */
import { render, waitFor } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CaseRoom } from './CaseRoom'
import type { CardNotice, CardNotices } from './CaseRoom'
import { Holds } from './Holds'
import type { CardHolds } from './Holds'

const CARD = '11111111-2222-4333-8444-555555552645'
const N1 = 'aaaaaaaa-0000-4000-8000-000000002645'
const HELD_AT = '2026-08-14T14:05:00.000Z'

function noticeFixture(over: Partial<CardNotice> = {}): CardNotice {
  return {
    notice_id: N1,
    state: 'approved',
    owner_ref: 'ops-lead',
    urgency: 'routine',
    harm_correction: false,
    expiry: null,
    approval: {
      approver_ref: 'dean-okonkwo',
      reason: 'Cadwell Commons water outage',
      approved_at: '2026-08-14T14:00:00.000Z',
    },
    recipient_count: 40,
    deliveries: [],
    confession: null,
    words: {
      source: 'signed_artifact',
      body: 'Campus notice about Cadwell Commons. — Meridian Ridge College',
      refusal: null,
      instruction: null,
    },
    approvable: false,
    unapprovable_reason: 'not_draft',
    ...over,
  }
}

function holdsFixture(over: Partial<CardHolds> = {}): CardHolds {
  return {
    card_id: CARD,
    overlay: 'none',
    live_overlays: ['contact_attempted', 'engaged'],
    unserved: [],
    in_flight: [{ notice_id: N1, audience_idx: 0, state: 'approved' }],
    open_tasks: [],
    correction_holds: [],
    rest_holds: [],
    ...over,
  }
}

async function mountCaseRoom(n: CardNotice) {
  const payload: CardNotices = { card_id: CARD, notices: [n] }
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(
    new Response(JSON.stringify(payload), {
      status: 200,
      headers: { 'Content-Type': 'application/json' },
    }),
  )
  const view = render(
    <main className="console"><CaseRoom cardId={CARD} /></main>,
  )
  await waitFor(() =>
    expect(view.container.querySelector('.casenote')).toBeTruthy())
  return view
}

async function mountHolds(body: CardHolds) {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(
    new Response(JSON.stringify(body), {
      status: 200,
      headers: { 'Content-Type': 'application/json' },
    }),
  )
  const view = render(
    <main className="console"><Holds cardId={CARD} /></main>,
  )
  await waitFor(() =>
    expect(view.container.querySelector('section.holds')).toBeTruthy())
  return view
}

afterEach(() => {
  vi.restoreAllMocks()
})

describe('CaseRoom issue 2645 — aggregate_cap_hold visibility', () => {
  it('surfaces cap hold on an approved notice with amber attention and never alarm', async () => {
    const reason = 'Held by rolling-window send cap (160 distinct people > cap 150 in 24h) '
      + '— signed, not dispatched; a second distinct human approval or a fresh notice is required.'
    const { container } = await mountCaseRoom(noticeFixture({
      state: 'approved',
      aggregate_cap_hold: {
        held: true,
        held_at: HELD_AT,
        cap: 150,
        combined_count: 160,
        window_seconds: 86400,
        queued_count: 0,
        reason,
      },
    }))
    const kicker = container.querySelector('.casenote > .notekick')!
    expect(kicker.className).toContain('attn')
    const status = container.querySelector('.cap-hold[role="status"]')!
    expect(status).toBeTruthy()
    expect(status.textContent).toContain(reason)
    expect(container.querySelector('.breakage')).toBeNull()

    const result = await axe.run(container, { resultTypes: ['violations'] })
    expect(result.violations).toEqual([])
  })

  it('surfaces quiet-hours thaw cap hold on notice_active while keeping queued rung presumed', async () => {
    const reason = 'Queued deliveries (40) held by rolling-window send cap '
      + '(165 distinct people > cap 150 in 24h) — cannot thaw without a second '
      + 'distinct human approval or a fresh notice.'
    const { container } = await mountCaseRoom(noticeFixture({
      state: 'notice_active',
      expiry: '2026-08-16T14:00:00.000Z',
      deliveries: [{
        channel: 'sms',
        state: 'queued',
        count: 40,
        honesty: 'presumed',
        claims_read: false,
        why: null,
      }],
      aggregate_cap_hold: {
        held: true,
        held_at: HELD_AT,
        cap: 150,
        combined_count: 165,
        window_seconds: 86400,
        queued_count: 40,
        reason,
      },
    }))
    const kicker = container.querySelector('.casenote > .notekick')!
    expect(kicker.className).toContain('attn')
    const status = container.querySelector('.cap-hold[role="status"]')!
    expect(status).toBeTruthy()
    expect(status.textContent).toContain(reason)

    // Queued rung stays presumed, never confirmed and never fabricated did_not_go.
    const presumed = container.querySelector('.entry.presumed')!
    expect(presumed).toBeTruthy()
    expect(presumed.textContent).toContain('40 on SMS')
    expect(container.querySelector('.entry.confirmed')).toBeNull()
    expect(container.querySelector('.fate')).toBeNull()
    expect(container.querySelector('.breakage')).toBeNull()

    const result = await axe.run(container, { resultTypes: ['violations'] })
    expect(result.violations).toEqual([])
  })

  it('ignores non-boolean held or empty reason strings (Finding 3 wire guard)', async () => {
    const malformedCases = [
      {
        held: 'true' as unknown as boolean,
        held_at: HELD_AT,
        cap: 150,
        combined_count: 160,
        window_seconds: 86400,
        queued_count: 0,
        reason: 'Held by rolling-window send cap.',
      },
      {
        held: true,
        held_at: HELD_AT,
        cap: 150,
        combined_count: 160,
        window_seconds: 86400,
        queued_count: 0,
        reason: '',
      },
    ]
    for (const badHold of malformedCases) {
      const { container, unmount } = await mountCaseRoom(
        noticeFixture({ aggregate_cap_hold: badHold }),
      )
      expect(container.querySelector('.cap-hold')).toBeNull()
      expect(container.querySelector('.casenote > .notekick')!.className)
        .not.toContain('attn')
      unmount()
      vi.restoreAllMocks()
    }
  })

  it('renders no cap-hold status when aggregate_cap_hold is null or omitted', async () => {
    for (const extra of [{}, { aggregate_cap_hold: null }]) {
      const { container, unmount } = await mountCaseRoom(noticeFixture(extra))
      expect(container.querySelector('.cap-hold')).toBeNull()
      expect(container.querySelector('.casenote > .notekick')!.className)
        .not.toContain('attn')
      unmount()
      vi.restoreAllMocks()
    }
  })
})

describe('Holds issue 2645 — aggregate_cap_holds visibility', () => {
  it('renders a standing amber card for an approved cap-held notice and annotates NoticeRow', async () => {
    const { container } = await mountHolds(holdsFixture({
      aggregate_cap_holds: [{
        notice_id: N1,
        audience_idx: 0,
        state: 'approved',
        held_at: HELD_AT,
        cap: 150,
        combined_count: 160,
        window_seconds: 86400,
      }],
    }))
    expect(container.querySelector('.esccalm')).toBeNull()
    const card = container.querySelector('.cap-hold-card')!
    expect(card).toBeTruthy()
    expect(card.querySelector('.esc.high')).toBeTruthy()
    expect(card.textContent).toContain('1 notice held by rolling-window send cap')
    expect(card.textContent).toContain(N1)
    expect(card.textContent).toContain('audience 0')
    expect(card.textContent).toContain('160 distinct people > cap 150 in 24h')
    expect(container.querySelector('.breakage')).toBeNull()

    const result = await axe.run(container, { resultTypes: ['violations'] })
    expect(result.violations).toEqual([])
  })

  it('renders quiet-hours thaw hold on a notice_active card and never speaks calm', async () => {
    const { container } = await mountHolds(holdsFixture({
      in_flight: [],
      aggregate_cap_holds: [{
        notice_id: N1,
        audience_idx: 1,
        state: 'notice_active',
        held_at: HELD_AT,
        cap: 150,
        combined_count: 165,
        window_seconds: 86400,
      }],
    }))
    expect(container.querySelector('.esccalm')).toBeNull()
    const card = container.querySelector('.cap-hold-card')!
    expect(card).toBeTruthy()
    expect(card.textContent).toContain('queued deliveries held')
    expect(card.textContent).toContain('notice_active')
    expect(card.textContent).toContain('165 distinct people > cap 150 in 24h')
    expect(card.textContent).toContain('cannot thaw')

    const result = await axe.run(container, { resultTypes: ['violations'] })
    expect(result.violations).toEqual([])
  })

  it('omits false greater-than or zero-hour window on malformed bounds (Finding 3)', async () => {
    const { container } = await mountHolds(holdsFixture({
      aggregate_cap_holds: [{
        notice_id: N1,
        audience_idx: 0,
        state: 'approved',
        held_at: HELD_AT,
        cap: 150,
        combined_count: 40,
        window_seconds: 0,
      }],
    }))
    const card = container.querySelector('.cap-hold-card')!
    expect(card).toBeTruthy()
    expect(card.textContent).not.toContain('40 distinct people > cap 150')
    expect(card.textContent).not.toContain('0h')
    expect(card.textContent).not.toContain('NaN')
  })

  it('preserves calm state when aggregate_cap_holds is empty or omitted', async () => {
    for (const extra of [{ in_flight: [] }, { in_flight: [], aggregate_cap_holds: [] }]) {
      const { container, unmount } = await mountHolds(holdsFixture(extra))
      expect(container.querySelector('.cap-hold-card')).toBeNull()
      expect(container.querySelector('.esccalm')).toBeTruthy()
      unmount()
      vi.restoreAllMocks()
    }
  })
})
