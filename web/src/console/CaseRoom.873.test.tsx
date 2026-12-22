/** Wave AM — Red-first witnesses for issue 873:
 *  Surface wire-refused delivery rungs (`DeliveryRung.refused`) on
 *  `CaseRoom.tsx` via `WithheldWhy.tsx` (`WIRE_REFUSED_LABELS`, `DRAFT_MARK`),
 *  covering all 7 concrete `Unsendable.kind` values, prototype/unknown/
 *  whitespace/non-string fallbacks, composed `issue 483` ended+refused rungs,
 *  fold separation, and never mislabelling as SMS STOP, presumed, or read.
 *
 *  Fictional data only. Zero colour literals, zero inline styles, zero raw
 *  `setTimeout` delays (`test_console_design.py`). */
import { cleanup, render, waitFor } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CaseRoom } from './CaseRoom'
import type { CardNotice, CardNotices, DeliveryRung, Seat } from './CaseRoom'
import { DRAFT_MARK, WITHHELD_WHY_LABELS } from './WithheldWhy'

const CARD = '11111111-2222-4333-8444-555555550873'
const N1 = 'aaaaaaaa-0000-4000-8000-000000000873'

const WCAG_22_AA_TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']

const ALL_REFUSAL_KINDS = [
  'seal',
  'belt',
  'legacy',
  'malformed',
  'no_artifact',
  'no_snapshot',
  'no_reason_refs',
] as const

const SIGNED_WORDS = {
  source: 'signed_artifact' as const,
  body: 'Campus notice about Cadwell Commons. Avoid the north stairwell until facilities clears the line. — Meridian Ridge College',
  refusal: null,
  instruction: 'Avoid the north stairwell until facilities clears the line.',
}

type RungWithRefused = DeliveryRung & { refused?: string | null }

function makeDispatchedNotice(
  deliveries: RungWithRefused[],
  over: Partial<CardNotice> = {},
): CardNotice {
  return {
    notice_id: N1,
    state: 'dispatching',
    owner_ref: 'ops-lead',
    urgency: 'elevated',
    harm_correction: false,
    expiry: '2026-12-21T20:00:00.000Z',
    approval: {
      approver_ref: 'dean-okonkwo',
      reason: 'Cadwell Commons steam shutoff',
      approved_at: '2026-12-21T17:00:00.000Z',
    },
    recipient_count: 18,
    deliveries: deliveries as DeliveryRung[],
    confession: null,
    words: SIGNED_WORDS,
    ...over,
  }
}

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

async function expectWcag22AaClean(root: HTMLElement) {
  const result = await axe.run(root, {
    runOnly: { type: 'tag', values: WCAG_22_AA_TAGS },
    resultTypes: ['violations'],
  })
  expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
}

async function mountRead(notices: CardNotice[], seat: Seat | null = null) {
  const payload: CardNotices = { card_id: CARD, notices }
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(jsonResponse(payload))
  const view = render(
    <main className="console">
      <CaseRoom cardId={CARD} seat={seat} />
    </main>,
  )
  await waitFor(() => expect(view.container.querySelector('.casenote')).toBeTruthy())
  return view
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
})

describe('issue 873: wire-refused delivery rungs on CaseRoom', () => {
  it('renders every concrete Unsendable.kind as a distinct ✕ .fate.gone row with DRAFT mark, never STOP or read', async () => {
    const errorSpy = vi.spyOn(console, 'error').mockImplementation(() => {})
    const deliveries: RungWithRefused[] = ALL_REFUSAL_KINDS.map((kind, i) => ({
      channel: 'sms',
      state: 'queued',
      count: i + 1,
      honesty: 'did_not_go',
      claims_read: false,
      why: null,
      refused: kind,
    }))

    const { container } = await mountRead([makeDispatchedNotice(deliveries)])
    expect(container.querySelector('.entry.confirmed')).toBeNull()
    expect(container.querySelector('.entry.presumed')).toBeNull()
    expect(container.querySelector('.fate.held')).toBeNull()

    const goneRows = [...container.querySelectorAll('.fate.gone')].map((el) => el.textContent!)
    expect(goneRows).toHaveLength(ALL_REFUSAL_KINDS.length)

    const labelBodies = new Set<string>()
    for (let i = 0; i < ALL_REFUSAL_KINDS.length; i += 1) {
      const row = goneRows[i]
      expect(row.startsWith(`✕ ${i + 1} SMS · `)).toBe(true)
      expect(row).toContain('wire refused')
      expect(row).toContain(DRAFT_MARK)
      expect(row).not.toBe(`✕ ${i + 1} SMS · queued`)
      expect(row).not.toMatch(/\bstop\b/i)
      expect(row).not.toMatch(/\btexted\b/i)
      expect(row).not.toMatch(/\b(confirmed|read|reading|seen|viewed|opened|acknowledged|delivered)\b/i)
      labelBodies.add(row.replace(/^✕ \d+ SMS · /, ''))
    }
    // Every Unsendable.kind gets its own distinct operator explanation
    expect(labelBodies.size).toBe(ALL_REFUSAL_KINDS.length)
    expect(errorSpy).not.toHaveBeenCalled()
    await expectWcag22AaClean(container)
  })

  it('routes prototype keys (__proto__, toString, constructor), unknown strings, and whitespace/control-only refused strings to unclassified wire-refusal label (never dropping refusal)', async () => {
    const errorSpy = vi.spyOn(console, 'error').mockImplementation(() => {})
    const weirdValues = ['__proto__', 'toString', 'constructor', 'future_wire_kind', '   ', '\u200b']
    for (const raw of weirdValues) {
      const { container, unmount } = await mountRead([
        makeDispatchedNotice([
          {
            channel: 'sms',
            state: 'queued',
            count: 2,
            honesty: 'did_not_go',
            claims_read: false,
            why: null,
            refused: raw,
          },
        ]),
      ])
      const gone = container.querySelector('.fate.gone')
      expect(gone, `missing .fate.gone for refused=${JSON.stringify(raw)}`).toBeTruthy()
      expect(gone!.textContent).toContain('✕ 2 SMS · ')
      expect(gone!.textContent).toContain('wire refused')
      expect(gone!.textContent).toContain('not classified')
      expect(gone!.textContent).toContain(DRAFT_MARK)
      expect(gone!.textContent).not.toContain('function ')
      expect(gone!.textContent).not.toMatch(/\bstop\b/i)
      expect(container.querySelector('.fate.held')).toBeNull()
      unmount()
      vi.restoreAllMocks()
    }
    expect(errorSpy).not.toHaveBeenCalled()
  })

  it('preserves BOTH wire refusal and withheld cause on composed issue 483+873 ended endpoint_suppressed rungs and NEVER claims SMS STOP', async () => {
    const errorSpy = vi.spyOn(console, 'error').mockImplementation(() => {})
    const deliveries: RungWithRefused[] = [
      // Ended wire-refused notice: clock withdrew queued rows with why=notice_dispatch_expired AND refused=legacy
      {
        channel: 'sms',
        state: 'endpoint_suppressed',
        count: 3,
        honesty: 'did_not_go',
        claims_read: false,
        why: 'notice_dispatch_expired',
        refused: 'legacy',
      },
      // Ended wire-refused notice: even if an endpoint_suppressed row carries why=opted_out AND refused=legacy,
      // saysStop() must NEVER claim the recipient texted STOP or render ◦ .fate.held!
      {
        channel: 'sms',
        state: 'endpoint_suppressed',
        count: 1,
        honesty: 'did_not_go',
        claims_read: false,
        why: 'opted_out',
        refused: 'legacy',
      },
      // Non-refused SMS STOP on the same ladder stays separate and keeps founder L355 verbatim
      {
        channel: 'sms',
        state: 'endpoint_suppressed',
        count: 1,
        honesty: 'did_not_go',
        claims_read: false,
        why: 'opted_out',
        refused: null,
      },
    ]

    const { container } = await mountRead([
      makeDispatchedNotice(deliveries, { state: 'dispatch_expired' }),
    ])

    const heldRows = [...container.querySelectorAll('.fate.held')].map((el) => el.textContent!)
    const goneRows = [...container.querySelectorAll('.fate.gone')].map((el) => el.textContent!)

    // Only the non-refused SMS opted_out row renders as ◦ .fate.held with STOP
    expect(heldRows).toEqual(['◦ 1 SMS · they texted STOP — honored ahead of the roster'])

    // Both wire-refused ended rungs render as ✕ .fate.gone, preserving BOTH refusal AND withheld cause
    expect(goneRows).toHaveLength(2)
    expect(goneRows[0]).toContain('✕ 3 SMS · ')
    expect(goneRows[0]).toContain('wire refused')
    expect(goneRows[0]).toContain('predates signed words')
    expect(goneRows[0]).toContain(WITHHELD_WHY_LABELS.notice_dispatch_expired)
    expect(goneRows[0]).toContain(DRAFT_MARK)
    expect(goneRows[0]).not.toMatch(/\bstop\b/i)

    expect(goneRows[1]).toContain('✕ 1 SMS · ')
    expect(goneRows[1]).toContain('wire refused')
    expect(goneRows[1]).toContain('predates signed words')
    expect(goneRows[1]).toContain(WITHHELD_WHY_LABELS.opted_out)
    expect(goneRows[1]).toContain(DRAFT_MARK)
    expect(goneRows[1]).not.toMatch(/\bstop\b/i)
    expect(goneRows[1]).not.toMatch(/\btexted\b/i)
    expect(errorSpy).not.toHaveBeenCalled()
  })

  it('never folds refused rungs with non-refused rungs or with different refusal kinds, while summing identical refusal kinds cleanly', async () => {
    const errorSpy = vi.spyOn(console, 'error').mockImplementation(() => {})
    const deliveries: RungWithRefused[] = [
      { channel: 'sms', state: 'queued', count: 2, honesty: 'did_not_go', claims_read: false, why: null, refused: 'seal' },
      { channel: 'sms', state: 'queued', count: 3, honesty: 'did_not_go', claims_read: false, why: null, refused: 'seal' },
      { channel: 'sms', state: 'queued', count: 4, honesty: 'did_not_go', claims_read: false, why: null, refused: 'belt' },
      { channel: 'sms', state: 'queued', count: 1, honesty: 'did_not_go', claims_read: false, why: null, refused: null },
      { channel: 'sms', state: 'queued', count: 2, honesty: 'did_not_go', claims_read: false, why: null, refused: 'unknown_a' },
      { channel: 'sms', state: 'queued', count: 5, honesty: 'did_not_go', claims_read: false, why: null, refused: '__proto__' },
    ]
    const { container } = await mountRead([makeDispatchedNotice(deliveries)])
    const goneRows = [...container.querySelectorAll('.fate.gone')].map((el) => el.textContent!)
    expect(goneRows).toHaveLength(4)
    expect(goneRows[0]).toContain('✕ 5 SMS · wire refused')
    expect(goneRows[0]).toContain('approval hash')
    expect(goneRows[1]).toContain('✕ 4 SMS · wire refused')
    expect(goneRows[1]).toContain('does not match this notice')
    expect(goneRows[2]).toBe('✕ 1 SMS · queued')
    expect(goneRows[3]).toContain('✕ 7 SMS · wire refused')
    expect(goneRows[3]).toContain('not classified')
    expect(errorSpy).not.toHaveBeenCalled()
  })

  it('forces a wire-refused rung out of presumed/confirmed even if a malformed payload claims honesty=presumed', async () => {
    const { container } = await mountRead([
      makeDispatchedNotice([
        {
          channel: 'sms',
          state: 'queued',
          count: 6,
          honesty: 'presumed',
          claims_read: false,
          why: null,
          refused: 'seal',
        },
      ]),
    ])
    expect(container.querySelector('.entry.presumed')).toBeNull()
    expect(container.querySelector('.entry.confirmed')).toBeNull()
    const gone = container.querySelector('.fate.gone')
    expect(gone).toBeTruthy()
    expect(gone!.textContent).toContain('✕ 6 SMS · wire refused')
  })

  it('fails closed on non-string runtime d.refused (123, {}, true, [\'seal\'], 0): never leaks into .entry.presumed and never falsifies SMS STOP', async () => {
    const malformedValues: unknown[] = [123, {}, true, ['seal'], 0]
    for (const raw of malformedValues) {
      // P1-1a: honesty=presumed + non-string refused must never claim presumed
      const viewA = await mountRead([
        makeDispatchedNotice([
          {
            channel: 'sms',
            state: 'queued',
            count: 4,
            honesty: 'presumed',
            claims_read: false,
            why: null,
            refused: raw as string,
          },
        ]),
      ])
      expect(viewA.container.querySelector('.entry.presumed'), `presumed leaked for ${JSON.stringify(raw)}`).toBeNull()
      const goneA = viewA.container.querySelector('.fate.gone')
      expect(goneA, `missing .fate.gone for ${JSON.stringify(raw)}`).toBeTruthy()
      expect(goneA!.textContent).toContain('✕ 4 SMS · wire refused')
      expect(goneA!.textContent).toContain('not classified')
      viewA.unmount()
      vi.restoreAllMocks()

      // P1-1b: sms endpoint_suppressed + opted_out + non-string refused must never claim SMS STOP
      const viewB = await mountRead([
        makeDispatchedNotice([
          {
            channel: 'sms',
            state: 'endpoint_suppressed',
            count: 2,
            honesty: 'did_not_go',
            claims_read: false,
            why: 'opted_out',
            refused: raw as string,
          },
        ]),
      ])
      expect(viewB.container.querySelector('.fate.held'), `STOP leaked for ${JSON.stringify(raw)}`).toBeNull()
      const goneB = viewB.container.querySelector('.fate.gone')
      expect(goneB, `missing .fate.gone STOP guard for ${JSON.stringify(raw)}`).toBeTruthy()
      expect(goneB!.textContent).toContain('wire refused')
      expect(goneB!.textContent).toContain('not classified')
      expect(goneB!.textContent).not.toMatch(/\bstop\b/i)
      expect(goneB!.textContent).not.toMatch(/\btexted\b/i)
      viewB.unmount()
      vi.restoreAllMocks()
    }
  })
})
