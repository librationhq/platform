// Issue 515: Case Room delivery-honesty ladder withheld-reason witnesses.
//
// Proves every non-STOP withheld cause renders as its own fate row with a
// distinct truthful operator label (`DRAFT, not locked`), never claiming the
// person texted STOP, while identical `(channel, state, why)` rows still fold
// counts cleanly and genuine SMS `opted_out` keeps the exact founder-locked
// L355 sentence from `lexicon.ts`.
import { render, waitFor } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CaseRoom } from './CaseRoom'
import type { CardNotice, CardNotices, DeliveryRung } from './CaseRoom'
import {
  DRAFT_MARK,
  WITHHELD_WHY_LABELS,
  WithheldWhyLabel,
  normalizeWithheldWhy,
  withheldCauseKey,
  withheldCauseLabel,
} from './WithheldWhy'
import { sentence } from './lexicon'

const CARD = '11111111-2222-4333-8444-555555555555'
const N1 = 'aaaaaaaa-0000-4000-8000-000000000515'

const ALL_CAUSES = [
  'opted_out',
  'no_endpoint',
  'declaration_revoked',
  'sibling_delivered',
  'notice_resolved',
  'notice_expired',
  'notice_dispatch_expired',
  'unclassified',
] as const

function fate(
  channel: string,
  why: string | null | undefined,
  count: number,
  state = 'endpoint_suppressed',
): DeliveryRung {
  return {
    channel,
    state,
    count,
    honesty: 'did_not_go',
    claims_read: false,
    ...(why === undefined ? {} : { why }),
  }
}

function noticeWith(deliveries: DeliveryRung[]): CardNotices {
  const n: CardNotice = {
    notice_id: N1,
    state: 'dispatch_expired',
    owner_ref: 'ops-lead',
    urgency: 'elevated',
    harm_correction: false,
    expiry: '2026-12-20T18:00:00.000Z',
    approval: {
      approver_ref: 'dean-okonkwo',
      reason: 'Cadwell Commons steam shutoff',
      approved_at: '2026-12-20T17:00:00.000Z',
    },
    recipient_count: 12,
    deliveries,
    confession: null,
    words: {
      source: 'signed_artifact',
      body: 'Campus notice about Cadwell Commons. Avoid the north stairwell. — Meridian Ridge College',
      refusal: null,
      instruction: 'Avoid the north stairwell.',
    },
  }
  return { card_id: CARD, notices: [n] }
}

async function mountCaseRoom(deliveries: DeliveryRung[]) {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(
    new Response(JSON.stringify(noticeWith(deliveries)), {
      status: 200,
      headers: { 'Content-Type': 'application/json' },
    }),
  )
  const view = render(
    <main className="console">
      <CaseRoom cardId={CARD} />
    </main>,
  )
  await waitFor(() =>
    expect(view.container.querySelector('.deliverypanel')).toBeTruthy(),
  )
  return view
}

afterEach(() => {
  vi.restoreAllMocks()
})

describe('WithheldWhy vocabulary and F5 DRAFT mark', () => {
  it('maps every withheld.py cause to a distinct non-STOP, non-read-claiming label', () => {
    expect(Object.keys(WITHHELD_WHY_LABELS).sort()).toEqual([...ALL_CAUSES].sort())
    const labels = ALL_CAUSES.map((cause) => WITHHELD_WHY_LABELS[cause])
    expect(new Set(labels).size).toBe(ALL_CAUSES.length)

    for (const cause of ALL_CAUSES) {
      const label = withheldCauseLabel(cause, 'email')
      expect(label).toBe(WITHHELD_WHY_LABELS[cause])
      expect(label.trim().length).toBeGreaterThan(10)
      expect(label).not.toMatch(/\bstop\b/i)
      expect(label).not.toMatch(/\btexted\b/i)
      expect(label).not.toMatch(/\b(confirmed|read|reading|seen|viewed|opened|acknowledged)\b/i)
    }
    expect(DRAFT_MARK).toBe('DRAFT, not locked')
  })

  it('normalizes missing, blank, unknown, and Object.prototype keys to unclassified', () => {
    for (const bad of [null, undefined, '', '   ', 'future_cause', 'constructor', 'toString', '__proto__']) {
      expect(normalizeWithheldWhy(bad)).toBe('unclassified')
      expect(withheldCauseLabel(bad, 'sms')).toBe(WITHHELD_WHY_LABELS.unclassified)
    }
    expect(withheldCauseKey('endpoint_suppressed', 'opted_out', true)).toBe('stop')
    expect(withheldCauseKey('endpoint_suppressed', 'opted_out', false)).toBe('opted_out')
    expect(withheldCauseKey('endpoint_suppressed', 'notice_dispatch_expired', false)).toBe('notice_dispatch_expired')
    expect(withheldCauseKey('endpoint_suppressed', null, false)).toBe('unclassified')
    expect(withheldCauseKey('failed', null, false)).toBe('')
  })

  it('renders the operator label paired with the F5 DRAFT_MARK', () => {
    const { container } = render(
      <div className="fate held">
        <WithheldWhyLabel why="notice_dispatch_expired" channel="SMS" />
      </div>,
    )
    expect(container.textContent).toBe(
      `${WITHHELD_WHY_LABELS.notice_dispatch_expired} · ${DRAFT_MARK}`,
    )
    expect(container.querySelector('.exportnote')?.textContent).toBe(DRAFT_MARK)
    expect(container.textContent).not.toMatch(/\bstop\b/i)
  })
})

describe('CaseRoom issue 515 — distinct withheld causes on the delivery ladder', () => {
  it('renders every distinct withheld cause as its own row with truthful labels and zero React key warnings', async () => {
    const errorSpy = vi.spyOn(console, 'error').mockImplementation(() => {})
    const deliveries: DeliveryRung[] = [
      fate('sms', 'opted_out', 1),
      fate('sms', 'notice_dispatch_expired', 2),
      fate('sms', 'no_endpoint', 3),
      fate('sms', 'declaration_revoked', 4),
      fate('sms', 'notice_resolved', 5),
      fate('sms', 'notice_expired', 6),
      fate('sms', 'unclassified', 7),
      fate('email', 'opted_out', 1),
      fate('email', 'sibling_delivered', 2),
      fate('email', 'notice_dispatch_expired', 3),
      fate('email', 'notice_resolved', 4),
      fate('email', null, 1, 'failed'),
    ]

    const { container } = await mountCaseRoom(deliveries)
    const heldRows = [...container.querySelectorAll('.fate.held')].map((el) => el.textContent!)
    const goneRows = [...container.querySelectorAll('.fate.gone')].map((el) => el.textContent!)

    // Genuine SMS opted_out keeps the exact founder-locked STOP sentence (no DRAFT mark)
    const stopSentence = sentence('delivery:endpoint_suppressed')!
    expect(stopSentence).toBe('they texted STOP — honored ahead of the roster')
    const stopRows = heldRows.filter((row) => /\bstop\b/i.test(row))
    expect(stopRows).toEqual([`◦ 1 SMS · ${stopSentence}`])
    expect(stopRows[0]).not.toContain(DRAFT_MARK)

    // Every non-STOP cause renders on its own row with its exact distinct label + DRAFT_MARK
    expect(heldRows).toEqual([
      `◦ 1 SMS · ${stopSentence}`,
      `◦ 2 SMS · ${WITHHELD_WHY_LABELS.notice_dispatch_expired} · ${DRAFT_MARK}`,
      `◦ 3 SMS · ${WITHHELD_WHY_LABELS.no_endpoint} · ${DRAFT_MARK}`,
      `◦ 4 SMS · ${WITHHELD_WHY_LABELS.declaration_revoked} · ${DRAFT_MARK}`,
      `◦ 5 SMS · ${WITHHELD_WHY_LABELS.notice_resolved} · ${DRAFT_MARK}`,
      `◦ 6 SMS · ${WITHHELD_WHY_LABELS.notice_expired} · ${DRAFT_MARK}`,
      `◦ 7 SMS · ${WITHHELD_WHY_LABELS.unclassified} · ${DRAFT_MARK}`,
      `◦ 1 email · ${WITHHELD_WHY_LABELS.opted_out} · ${DRAFT_MARK}`,
      `◦ 2 email · ${WITHHELD_WHY_LABELS.sibling_delivered} · ${DRAFT_MARK}`,
      `◦ 3 email · ${WITHHELD_WHY_LABELS.notice_dispatch_expired} · ${DRAFT_MARK}`,
      `◦ 4 email · ${WITHHELD_WHY_LABELS.notice_resolved} · ${DRAFT_MARK}`,
    ])

    // Failed fate remains founder-ratified with no DRAFT mark
    expect(goneRows).toEqual([
      `✕ 1 email · ${sentence('delivery:failed')}`,
    ])
    expect(goneRows[0]).not.toContain(DRAFT_MARK)

    // No React duplicate-key or render console errors
    expect(errorSpy).not.toHaveBeenCalled()
  })

  it('folds identical (channel, state, why) rows and normalizes missing/unknown why into unclassified', async () => {
    const errorSpy = vi.spyOn(console, 'error').mockImplementation(() => {})
    const deliveries: DeliveryRung[] = [
      fate('sms', 'opted_out', 1),
      fate('sms', 'opted_out', 2),
      fate('sms', 'notice_dispatch_expired', 2),
      fate('sms', 'notice_dispatch_expired', 5),
      fate('sms', undefined, 1),
      fate('sms', null, 2),
      fate('sms', 'unclassified', 3),
      fate('sms', 'unknown_legacy_why', 4),
      fate('email', 'opted_out', 2),
      fate('email', 'opted_out', 3),
    ]

    const { container } = await mountCaseRoom(deliveries)
    const heldRows = [...container.querySelectorAll('.fate.held')].map((el) => el.textContent!)

    expect(heldRows).toEqual([
      '◦ 3 SMS · they texted STOP — honored ahead of the roster',
      `◦ 7 SMS · ${WITHHELD_WHY_LABELS.notice_dispatch_expired} · ${DRAFT_MARK}`,
      `◦ 10 SMS · ${WITHHELD_WHY_LABELS.unclassified} · ${DRAFT_MARK}`,
      `◦ 5 email · ${WITHHELD_WHY_LABELS.opted_out} · ${DRAFT_MARK}`,
    ])
    for (const nonStop of heldRows.slice(1)) {
      expect(nonStop).not.toMatch(/\bstop\b/i)
      expect(nonStop).not.toMatch(/\btexted\b/i)
    }
    expect(errorSpy).not.toHaveBeenCalled()
  })
})
