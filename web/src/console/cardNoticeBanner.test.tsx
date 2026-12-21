import { render } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import {
  MAX_CARD_BANNERS,
  cardBannersStorageKey,
  clearCardBanners,
  dismissCardBanner,
  isNonEmptyVisible,
  isTzAwareIso,
  isUuid,
  makeCardBannerKey,
  parseCardBanners,
  parseCardBase,
  parseCardLedgerWire,
  parseCardNoticesWire,
  parseConfessionResponse,
  parseCorrectionResponse,
  parseHarmedRefs,
  parseInstructionResponse,
  parseReopenResponse,
  parseWithdrawResponse,
  readCardBanners,
  recordCardBanner,
  selectApprovedNotices,
  selectCorrectionEntries,
  selectEditableNotices,
  sortCardBanners,
} from './cardNoticeBanner'
import type { CardBannerEntry, CardBannerStore } from './cardNoticeBanner'
import { SeatMemoryScope, useSeatMemory } from './session'
import type { DraftStore } from './session'

const CARD_A = 'aaaa1111-1111-4111-8111-aaaa1111aaaa'
const CARD_B = 'bbbb2222-2222-4222-8222-bbbb2222bbbb'
const NOTICE_A = 'cccc3333-3333-4333-8333-cccc3333cccc'
const NOTICE_B = 'dddd4444-4444-4444-8444-dddd4444dddd'
const NOTICE_C = 'eeee5555-5555-4555-8555-eeee5555eeee'
const EVENT_A = 'ffff6666-6666-4666-8666-ffff6666ffff'

function makeMemoryStore(): CardBannerStore & {
  writes: number
  raw: Map<string, string>
} {
  const raw = new Map<string, string>()
  const store = {
    writes: 0,
    raw,
    get: (key: string) => raw.get(key) || '',
    set: (key: string, value: string) => {
      store.writes += 1
      if (value) raw.set(key, value)
      else raw.delete(key)
    },
  }
  return store
}

function captureSeatStore(seat: string | null) {
  let captured: DraftStore | null = null
  function Probe({ activeSeat }: { activeSeat: string | null }) {
    captured = useSeatMemory(activeSeat)
    return null
  }
  const view = render(
    <SeatMemoryScope>
      <Probe activeSeat={seat} />
    </SeatMemoryScope>,
  )
  return {
    getStore: () => captured,
    rerenderSeat: (nextSeat: string | null) => {
      view.rerender(
        <SeatMemoryScope>
          <Probe activeSeat={nextSeat} />
        </SeatMemoryScope>,
      )
    },
    unmountInnerAndRemount: (nextSeat: string | null) => {
      function Shell({ mounted, activeSeat }: { mounted: boolean; activeSeat: string | null }) {
        return (
          <SeatMemoryScope>
            {mounted ? <Probe activeSeat={activeSeat} /> : null}
          </SeatMemoryScope>
        )
      }
      const shell = render(<Shell mounted activeSeat={seat} />)
      return {
        getStore: () => captured,
        unmountChild: () => { shell.rerender(<Shell mounted={false} activeSeat={seat} />) },
        remountChild: (remountSeat: string | null = nextSeat) => {
          shell.rerender(<Shell mounted activeSeat={remountSeat} />)
        },
        unmountAll: () => { shell.unmount() },
      }
    },
    unmount: () => { view.unmount() },
  }
}

describe('cardNoticeBanner key helpers', () => {
  it('builds deterministic card storage keys and per-act entry keys', () => {
    expect(cardBannersStorageKey(CARD_A)).toBe(`cna:banners:${CARD_A}`)
    expect(makeCardBannerKey('withdraw', NOTICE_A)).toBe(`withdraw:${NOTICE_A}`)
    expect(makeCardBannerKey('instruction', `  ${NOTICE_B}  `)).toBe(`instruction:${NOTICE_B}`)
    expect(makeCardBannerKey('reopen', null)).toBe('reopen:card')
    expect(makeCardBannerKey('reopen')).toBe('reopen:card')
    expect(makeCardBannerKey('correction', '   ')).toBe('correction:card')
    expect(makeCardBannerKey('confession', '\u200b\u2800')).toBe('confession:card')
  })
})

describe('R3-F1a: multi-entry per-act card banner preservation', () => {
  it('preserves Notice A 409 refusal alongside Notice B 200 confirmation', () => {
    const store = makeMemoryStore()

    recordCardBanner(store, CARD_A, {
      kind: 'refused',
      act: 'withdraw',
      targetId: NOTICE_A,
      text: 'Notice A is already dispatching and cannot be withdrawn.',
    })
    const afterB = recordCardBanner(store, CARD_A, {
      kind: 'confirmed',
      act: 'withdraw',
      targetId: NOTICE_B,
      text: `Notice withdrawn (${NOTICE_B}) by dean-rivera.`,
    })

    expect(afterB).toHaveLength(2)
    // Refusals always sort above confirmations regardless of arrival order
    expect(afterB[0]).toMatchObject({
      key: `withdraw:${NOTICE_A}`,
      kind: 'refused',
      act: 'withdraw',
      targetId: NOTICE_A,
      text: 'Notice A is already dispatching and cannot be withdrawn.',
      seq: 1,
    })
    expect(afterB[1]).toMatchObject({
      key: `withdraw:${NOTICE_B}`,
      kind: 'confirmed',
      act: 'withdraw',
      targetId: NOTICE_B,
      text: `Notice withdrawn (${NOTICE_B}) by dean-rivera.`,
      seq: 2,
    })
    expect(readCardBanners(store, CARD_A)).toEqual(afterB)
  })

  it('preserves both entries when confirmation lands first and refusal lands second', () => {
    const store = makeMemoryStore()

    recordCardBanner(store, CARD_A, {
      kind: 'confirmed',
      act: 'withdraw',
      targetId: NOTICE_B,
      text: `Notice withdrawn (${NOTICE_B}) by dean-rivera.`,
    })
    const afterA = recordCardBanner(store, CARD_A, {
      kind: 'refused',
      act: 'withdraw',
      targetId: NOTICE_A,
      text: 'Notice A is already dispatching.',
    })

    expect(afterA.map((e) => [e.key, e.kind])).toEqual([
      [`withdraw:${NOTICE_A}`, 'refused'],
      [`withdraw:${NOTICE_B}`, 'confirmed'],
    ])
  })

  it('keeps distinct act kinds and targets independent on one card', () => {
    const store = makeMemoryStore()

    recordCardBanner(store, CARD_A, {
      kind: 'refused',
      act: 'reopen',
      text: 'Card is already active.',
    })
    recordCardBanner(store, CARD_A, {
      kind: 'confirmed',
      act: 'correction',
      text: 'Correction staged by ops-chen.',
    })
    recordCardBanner(store, CARD_A, {
      kind: 'confirmed',
      act: 'confession',
      text: 'Confession notice opened.',
    })
    const all = recordCardBanner(store, CARD_A, {
      kind: 'refused',
      act: 'instruction',
      targetId: NOTICE_C,
      text: 'Approved notice words cannot be edited.',
    })

    expect(all.map((e) => [e.key, e.kind, e.seq])).toEqual([
      [`instruction:${NOTICE_C}`, 'refused', 4],
      ['reopen:card', 'refused', 1],
      ['confession:card', 'confirmed', 3],
      ['correction:card', 'confirmed', 2],
    ])
  })
})

describe('R3-F1b: unmounted settlement persistence and targeted same-key replacement', () => {
  it('persists unmounted settlements across route switch and replaces only retried key', () => {
    const harness = captureSeatStore('dean-rivera')
    const route = harness.unmountInnerAndRemount('dean-rivera')
    const storeBeforeUnmount = route.getStore()
    expect(storeBeforeUnmount).not.toBeNull()

    // Panel unmounts (operator visits /emergency-help) while two acts are in flight
    route.unmountChild()

    // Both in-flight acts settle while unmounted
    recordCardBanner(storeBeforeUnmount!, CARD_A, {
      kind: 'refused',
      act: 'withdraw',
      targetId: NOTICE_A,
      text: 'Notice A could not be withdrawn (409).',
    })
    recordCardBanner(storeBeforeUnmount!, CARD_A, {
      kind: 'confirmed',
      act: 'withdraw',
      targetId: NOTICE_B,
      text: `Notice withdrawn (${NOTICE_B}) by dean-rivera.`,
    })

    // Operator returns to /console; panel remounts under same SeatMemoryScope
    route.remountChild('dean-rivera')
    const storeOnRemount = route.getStore()
    expect(storeOnRemount).not.toBeNull()

    const hydrated = readCardBanners(storeOnRemount!, CARD_A)
    expect(hydrated.map((e) => [e.key, e.kind])).toEqual([
      [`withdraw:${NOTICE_A}`, 'refused'],
      [`withdraw:${NOTICE_B}`, 'confirmed'],
    ])

    // Retrying Notice A and succeeding replaces ONLY withdraw:NOTICE_A; Notice B stays intact
    const afterRetry = recordCardBanner(storeOnRemount!, CARD_A, {
      kind: 'confirmed',
      act: 'withdraw',
      targetId: NOTICE_A,
      text: `Notice withdrawn (${NOTICE_A}) by dean-rivera.`,
    })

    expect(afterRetry).toHaveLength(2)
    expect(afterRetry.map((e) => [e.key, e.kind, e.seq])).toEqual([
      [`withdraw:${NOTICE_A}`, 'confirmed', 3],
      [`withdraw:${NOTICE_B}`, 'confirmed', 2],
    ])

    route.unmountAll()
    harness.unmount()
  })
})

describe('seat isolation across DraftStore instances and SeatMemoryScope switches', () => {
  it('isolates banners between independent DraftStore instances', () => {
    const seatA = captureSeatStore('dean-rivera')
    const seatB = captureSeatStore('ops-patel')

    recordCardBanner(seatA.getStore()!, CARD_A, {
      kind: 'refused',
      act: 'withdraw',
      targetId: NOTICE_A,
      text: 'Notice A refusal for dean-rivera.',
    })

    expect(readCardBanners(seatA.getStore()!, CARD_A)).toHaveLength(1)
    expect(readCardBanners(seatB.getStore()!, CARD_A)).toEqual([])

    seatA.unmount()
    seatB.unmount()
  })

  it('wipes prior seat banners when another seat signs in under the same SeatMemoryScope', () => {
    const scope = captureSeatStore('dean-rivera')

    recordCardBanner(scope.getStore()!, CARD_A, {
      kind: 'refused',
      act: 'withdraw',
      targetId: NOTICE_A,
      text: 'Dean Rivera refusal.',
    })
    expect(readCardBanners(scope.getStore()!, CARD_A)).toHaveLength(1)

    scope.rerenderSeat('ops-patel')
    expect(readCardBanners(scope.getStore()!, CARD_A)).toEqual([])

    scope.unmount()
  })
})

describe('burst eviction policy preserves unacknowledged refusals', () => {
  it('evicts oldest confirmed banners first and never drops a refusal under confirmation burst', () => {
    const store = makeMemoryStore()

    recordCardBanner(store, CARD_A, {
      kind: 'refused',
      act: 'withdraw',
      targetId: NOTICE_A,
      text: 'Unacknowledged 409 refusal on Notice A.',
    })

    for (let i = 1; i <= 40; i += 1) {
      recordCardBanner(store, CARD_A, {
        kind: 'confirmed',
        act: 'withdraw',
        targetId: `notice-burst-${i}`,
        text: `Notice burst ${i} withdrawn.`,
      })
    }

    const entries = readCardBanners(store, CARD_A)
    expect(entries).toHaveLength(MAX_CARD_BANNERS)
    expect(entries[0]).toMatchObject({
      key: `withdraw:${NOTICE_A}`,
      kind: 'refused',
      text: 'Unacknowledged 409 refusal on Notice A.',
    })
    const keys = entries.map((e) => e.key)
    expect(keys).toContain('withdraw:notice-burst-40')
    expect(keys).toContain('withdraw:notice-burst-10')
    expect(keys).not.toContain('withdraw:notice-burst-1')
    expect(keys).not.toContain('withdraw:notice-burst-9')
  })

  it('never lets a new confirmation evict any refusal when already at capacity with refusals', () => {
    const store = makeMemoryStore()

    for (let i = 1; i <= MAX_CARD_BANNERS; i += 1) {
      recordCardBanner(store, CARD_A, {
        kind: 'refused',
        act: 'instruction',
        targetId: `refused-${i}`,
        text: `Refusal ${i} requires operator attention.`,
      })
    }

    const afterConfirm = recordCardBanner(store, CARD_A, {
      kind: 'confirmed',
      act: 'withdraw',
      targetId: NOTICE_B,
      text: 'Confirmation during full-refusal saturation.',
    })

    expect(afterConfirm).toHaveLength(MAX_CARD_BANNERS)
    expect(afterConfirm.every((e) => e.kind === 'refused')).toBe(true)
    expect(afterConfirm.some((e) => e.key === `withdraw:${NOTICE_B}`)).toBe(false)
  })

  it('caps refusal-only bursts by evicting the oldest refusal once all slots hold refusals', () => {
    const store = makeMemoryStore()

    for (let i = 1; i <= MAX_CARD_BANNERS + 3; i += 1) {
      recordCardBanner(store, CARD_A, {
        kind: 'refused',
        act: 'withdraw',
        targetId: `refused-only-${i}`,
        text: `Refusal ${i}.`,
      })
    }

    const entries = readCardBanners(store, CARD_A)
    expect(entries).toHaveLength(MAX_CARD_BANNERS)
    expect(entries[0].key).toBe(`withdraw:refused-only-${MAX_CARD_BANNERS + 3}`)
    expect(entries.some((e) => e.key === 'withdraw:refused-only-1')).toBe(false)
    expect(entries.some((e) => e.key === 'withdraw:refused-only-4')).toBe(true)
  })
})

describe('fail-closed parsing, sorting, and blank-input rejection', () => {
  it('returns empty array on undefined, null, empty, malformed, or non-array JSON without throwing', () => {
    expect(parseCardBanners(undefined)).toEqual([])
    expect(parseCardBanners(null)).toEqual([])
    expect(parseCardBanners('')).toEqual([])
    expect(parseCardBanners('{not-valid-json')).toEqual([])
    expect(parseCardBanners('null')).toEqual([])
    expect(parseCardBanners('{}')).toEqual([])
    expect(parseCardBanners('"just a string"')).toEqual([])
    expect(parseCardBanners('42')).toEqual([])
    expect(parseCardBanners('true')).toEqual([])
  })

  it('rejects prototype-pollution, missing/extra fields, invalid enums, blank text, and bad seq', () => {
    const polluted = JSON.stringify([
      JSON.parse(
        '{"__proto__":{"polluted":true},"key":"reopen:card","kind":"refused","act":"reopen","targetId":null,"text":"Refused","seq":1}',
      ),
      {
        constructor: 'bad',
        key: 'reopen:card',
        kind: 'refused',
        act: 'reopen',
        targetId: null,
        text: 'Refused',
        seq: 2,
      },
      {
        key: 'reopen:card',
        kind: 'refused',
        act: 'reopen',
        targetId: null,
        text: 'Refused',
        seq: 3,
        extra: 'unexpected',
      },
      {
        key: 'withdraw:wrong-target',
        kind: 'refused',
        act: 'withdraw',
        targetId: NOTICE_A,
        text: 'Mismatched key',
        seq: 4,
      },
      {
        key: 'reopen:card',
        kind: 'stale',
        act: 'reopen',
        targetId: null,
        text: 'Invalid kind',
        seq: 5,
      },
      {
        key: 'approve:card',
        kind: 'confirmed',
        act: 'approve',
        targetId: null,
        text: 'Invalid act',
        seq: 6,
      },
      {
        key: 'reopen:card',
        kind: 'refused',
        act: 'reopen',
        targetId: null,
        text: '   \u200b\u2800\u3164  ',
        seq: 7,
      },
      {
        key: 'reopen:card',
        kind: 'refused',
        act: 'reopen',
        targetId: null,
        text: 'Zero seq',
        seq: 0,
      },
      {
        key: 'reopen:card',
        kind: 'refused',
        act: 'reopen',
        targetId: null,
        text: 'Negative seq',
        seq: -2,
      },
      {
        key: 'reopen:card',
        kind: 'refused',
        act: 'reopen',
        targetId: null,
        text: 'Float seq',
        seq: 1.5,
      },
    ])

    expect(parseCardBanners(polluted)).toEqual([])
    expect(({} as Record<string, unknown>).polluted).toBeUndefined()
  })

  it('preserves valid entries when mixed with corrupt entries and deduplicates by key', () => {
    const raw = JSON.stringify([
      {
        key: `withdraw:${NOTICE_A}`,
        kind: 'refused',
        act: 'withdraw',
        targetId: NOTICE_A,
        text: 'Older refusal',
        seq: 1,
      },
      { bad: true },
      {
        key: `withdraw:${NOTICE_A}`,
        kind: 'confirmed',
        act: 'withdraw',
        targetId: NOTICE_A,
        text: 'Newer confirmation',
        seq: 3,
      },
      {
        key: 'reopen:card',
        kind: 'refused',
        act: 'reopen',
        targetId: null,
        text: 'Card reopen refused',
        seq: 2,
      },
    ])

    expect(parseCardBanners(raw)).toEqual([
      {
        key: 'reopen:card',
        kind: 'refused',
        act: 'reopen',
        targetId: null,
        text: 'Card reopen refused',
        seq: 2,
      },
      {
        key: `withdraw:${NOTICE_A}`,
        kind: 'confirmed',
        act: 'withdraw',
        targetId: NOTICE_A,
        text: 'Newer confirmation',
        seq: 3,
      },
    ])
  })

  it('ignores blank or invisible banner text without clobbering existing entries', () => {
    const store = makeMemoryStore()
    recordCardBanner(store, CARD_A, {
      kind: 'refused',
      act: 'withdraw',
      targetId: NOTICE_A,
      text: 'Notice A refusal.',
    })
    const writesBefore = store.writes

    for (const blank of ['', '   ', '\u200b', '\u2800', '\u3164']) {
      const after = recordCardBanner(store, CARD_A, {
        kind: 'confirmed',
        act: 'withdraw',
        targetId: NOTICE_A,
        text: blank,
      })
      expect(after).toHaveLength(1)
      expect(after[0].kind).toBe('refused')
    }
    expect(store.writes).toBe(writesBefore)
  })

  it('sortCardBanners does not mutate its input and breaks equal-seq ties deterministically', () => {
    const input: CardBannerEntry[] = [
      { key: 'withdraw:b', kind: 'confirmed', act: 'withdraw', targetId: 'b', text: 'B', seq: 2 },
      { key: 'withdraw:a', kind: 'confirmed', act: 'withdraw', targetId: 'a', text: 'A', seq: 2 },
      { key: 'reopen:card', kind: 'refused', act: 'reopen', targetId: null, text: 'R', seq: 1 },
    ]
    const snapshot = [...input]
    const sorted = sortCardBanners(input)
    expect(input).toEqual(snapshot)
    expect(sorted.map((e) => e.key)).toEqual(['reopen:card', 'withdraw:a', 'withdraw:b'])
  })
})

describe('dismissCardBanner and clearCardBanners', () => {
  it('dismisses one banner key, ignores unknown keys cleanly, and clears storage when empty', () => {
    const store = makeMemoryStore()

    recordCardBanner(store, CARD_A, {
      kind: 'refused',
      act: 'withdraw',
      targetId: NOTICE_A,
      text: 'Refusal A.',
    })
    recordCardBanner(store, CARD_A, {
      kind: 'confirmed',
      act: 'withdraw',
      targetId: NOTICE_B,
      text: 'Confirmed B.',
    })
    recordCardBanner(store, CARD_B, {
      kind: 'refused',
      act: 'reopen',
      text: 'Other card refusal.',
    })

    const writesBeforeNoop = store.writes
    const unchanged = dismissCardBanner(store, CARD_A, 'withdraw:nonexistent')
    expect(unchanged).toHaveLength(2)
    expect(store.writes).toBe(writesBeforeNoop)

    const remaining = dismissCardBanner(store, CARD_A, `withdraw:${NOTICE_A}`)
    expect(remaining.map((e) => e.key)).toEqual([`withdraw:${NOTICE_B}`])

    const empty = dismissCardBanner(store, CARD_A, `withdraw:${NOTICE_B}`)
    expect(empty).toEqual([])
    expect(store.get(cardBannersStorageKey(CARD_A))).toBe('')
    expect(readCardBanners(store, CARD_B)).toHaveLength(1)

    clearCardBanners(store, CARD_B)
    expect(readCardBanners(store, CARD_B)).toEqual([])
    expect(store.get(cardBannersStorageKey(CARD_B))).toBe('')
  })
})

describe('strict fail-closed wire contract validators', () => {
  it('validates visible text, UUIDs, timezone-aware ISO timestamps, and harmed refs', () => {
    expect(isNonEmptyVisible('Notice withdrawn')).toBe(true)
    expect(isNonEmptyVisible('')).toBe(false)
    expect(isNonEmptyVisible('   \u200b\u2800')).toBe(false)
    expect(isNonEmptyVisible(null)).toBe(false)

    expect(isUuid(CARD_A)).toBe(true)
    expect(isUuid('not-a-uuid')).toBe(false)
    expect(isUuid(`${CARD_A}x`)).toBe(false)

    expect(isTzAwareIso('2026-12-22T18:00:00Z')).toBe(true)
    expect(isTzAwareIso('2026-12-22T18:00:00.123456-05:00')).toBe(true)
    expect(isTzAwareIso('2026-12-22T18:00:00')).toBe(false)
    expect(isTzAwareIso('2026-02-30T18:00:00Z')).toBe(false)
    expect(isTzAwareIso('2026-12-22T18:00:00+25:00')).toBe(false)
    expect(isTzAwareIso('2026-12-22T18:00:00+00:60')).toBe(false)

    expect(parseHarmedRefs('member-alpha, member-beta\nmember-gamma')).toEqual({
      refs: ['member-alpha', 'member-beta', 'member-gamma'],
      invalid: [],
      blankOnlyPunctuation: false,
      tooMany: false,
    })
    expect(parseHarmedRefs(',,, ,')).toMatchObject({
      refs: [],
      blankOnlyPunctuation: true,
    })
    expect(parseHarmedRefs('bad\u00e9ref')).toMatchObject({
      invalid: ['bad\u00e9ref'],
    })
    const overCap = Array.from({ length: 501 }, (_, i) => `m-${i}`).join(' ')
    expect(parseHarmedRefs(overCap).tooMany).toBe(true)
  })

  it('validates card notices, ledger, and card base reads fail-closed', () => {
    const validNoticeApproved = {
      notice_id: NOTICE_A,
      state: 'approved',
      owner_ref: 'ops-chen',
      urgency: 'urgent',
      harm_correction: false,
      expiry: '2026-12-22T18:00:00Z',
      approval: {
        approver_ref: 'dean-rivera',
        reason: 'Confirmed outage',
        approved_at: '2026-12-21T12:00:00Z',
      },
      recipient_count: 14,
      deliveries: [],
      confession: null,
      words: {
        source: 'signed_artifact',
        body: 'Water shutoff in Hall B.',
        refusal: null,
        instruction: 'Use east stairwell.',
      },
    }
    const validNoticeDraft = {
      ...validNoticeApproved,
      notice_id: NOTICE_B,
      state: 'draft',
      approval: null,
      words: {
        source: 'notice_columns',
        body: 'Draft notice.',
        refusal: null,
        instruction: null,
      },
    }

    const parsedNotices = parseCardNoticesWire({
      notices: [validNoticeApproved, validNoticeDraft],
    })
    expect(parsedNotices).not.toBeNull()
    expect(selectApprovedNotices(parsedNotices!.notices).map((n) => n.notice_id)).toEqual([NOTICE_A])
    expect(selectEditableNotices(parsedNotices!.notices).map((n) => n.notice_id)).toEqual([NOTICE_B])

    // Reject blank notice_id, missing words, non-string instruction, corrupt approval, proto pollution
    expect(parseCardNoticesWire({ notices: [{ ...validNoticeApproved, notice_id: '  ' }] })).toBeNull()
    expect(parseCardNoticesWire({ notices: [{ ...validNoticeApproved, words: null }] })).toBeNull()
    expect(
      parseCardNoticesWire({
        notices: [{ ...validNoticeApproved, words: { instruction: 123 } }],
      }),
    ).toBeNull()
    expect(
      parseCardNoticesWire({
        notices: [{ ...validNoticeApproved, approval: { approver_ref: '' } }],
      }),
    ).toBeNull()
    expect(
      parseCardNoticesWire(JSON.parse('{"__proto__":{"polluted":true},"notices":[]}')),
    ).toBeNull()

    const validLedger = parseCardLedgerWire({
      entries: [
        {
          event_id: EVENT_A,
          seq: 4,
          literal: 'correction.issued',
          actor_type: 'human',
          actor_ref: 'dean-rivera',
          actor_kind: 'seat',
          recorded_at: '2026-12-21T12:05:00Z',
        },
        {
          event_id: NOTICE_C,
          seq: 1,
          literal: 'card.opened',
          actor_type: 'human',
          actor_ref: 'ops-chen',
          actor_kind: 'seat',
          recorded_at: '2026-12-21T11:00:00Z',
        },
      ],
    })
    expect(validLedger).not.toBeNull()
    expect(selectCorrectionEntries(validLedger!.entries).map((e) => e.event_id)).toEqual([EVENT_A])
    expect(parseCardLedgerWire({ entries: [{ event_id: EVENT_A, seq: -1, literal: 'x', recorded_at: '2026-12-21T00:00:00Z' }] })).toBeNull()
    expect(parseCardLedgerWire({ entries: [{ event_id: ' ', seq: 1, literal: 'x', recorded_at: '2026-12-21T00:00:00Z' }] })).toBeNull()

    expect(parseCardBase({ base: 'resolved' })).toBe('resolved')
    expect(parseCardBase({ base: '   \u200b' })).toBeNull()
    expect(parseCardBase(null)).toBeNull()
  })

  it('validates all five POST act response wire contracts fail-closed', () => {
    // 1. Withdraw
    expect(
      parseWithdrawResponse({
        notice_id: NOTICE_A,
        state: 'withdrawn',
        held_rows_withdrawn: 2,
        superseded_approval_id: EVENT_A,
      }),
    ).toEqual({
      notice_id: NOTICE_A,
      state: 'withdrawn',
      held_rows_withdrawn: 2,
      superseded_approval_id: EVENT_A,
    })
    expect(parseWithdrawResponse({ notice_id: NOTICE_A, state: 'approved', held_rows_withdrawn: 0 })).toBeNull()
    expect(parseWithdrawResponse({ notice_id: NOTICE_A, state: 'withdrawn', held_rows_withdrawn: -1 })).toBeNull()
    expect(parseWithdrawResponse({ notice_id: NOTICE_A, state: 'withdrawn', held_rows_withdrawn: 0, extra: 1 })).toBeNull()
    expect(parseWithdrawResponse({ notice_id: '   ', state: 'withdrawn', held_rows_withdrawn: 0 })).toBeNull()

    // 2. Instruction
    expect(
      parseInstructionResponse({
        notice_id: NOTICE_B,
        instruction: 'Use the north entrance.',
        typed_by: 'ops-chen',
      }),
    ).toEqual({
      notice_id: NOTICE_B,
      instruction: 'Use the north entrance.',
      typed_by: 'ops-chen',
    })
    expect(
      parseInstructionResponse({
        notice_id: NOTICE_B,
        instruction: null,
        typed_by: 'ops-chen',
      }),
    ).toEqual({
      notice_id: NOTICE_B,
      instruction: null,
      typed_by: 'ops-chen',
    })
    expect(parseInstructionResponse({ notice_id: NOTICE_B, instruction: '   ', typed_by: 'ops-chen' })).toBeNull()
    expect(parseInstructionResponse({ notice_id: NOTICE_B, instruction: null, typed_by: '\u200b' })).toBeNull()
    expect(parseInstructionResponse({ notice_id: NOTICE_B, instruction: null, typed_by: 'ops-chen', extra: true })).toBeNull()

    // 3. Correction
    expect(
      parseCorrectionResponse({
        staged: true,
        harm_correction: true,
        issued_by: 'dean-rivera',
      }),
    ).toEqual({
      staged: true,
      harm_correction: true,
      issued_by: 'dean-rivera',
    })
    expect(
      parseCorrectionResponse({
        staged: true,
        harm_correction: false,
        issued_by: 'dean-rivera',
        event_id: EVENT_A,
      }),
    ).toEqual({
      staged: true,
      harm_correction: false,
      issued_by: 'dean-rivera',
      event_id: EVENT_A,
    })
    expect(parseCorrectionResponse({ staged: 'yes', harm_correction: false, issued_by: 'dean-rivera' })).toBeNull()
    expect(parseCorrectionResponse({ staged: true, harm_correction: false, issued_by: '  ' })).toBeNull()
    expect(parseCorrectionResponse({ staged: true, harm_correction: false, issued_by: 'dean-rivera', event_id: '  ' })).toBeNull()
    expect(parseCorrectionResponse({ staged: true, harm_correction: false, issued_by: 'dean-rivera', extra: 1 })).toBeNull()

    // 4. Confession
    expect(
      parseConfessionResponse({
        notice_id: NOTICE_C,
        state: 'approved',
        approved_by: 'dean-rivera',
        authorized_by: 'ops-patel',
      }),
    ).toEqual({
      notice_id: NOTICE_C,
      state: 'approved',
      approved_by: 'dean-rivera',
      authorized_by: 'ops-patel',
    })
    expect(parseConfessionResponse({ notice_id: NOTICE_C, state: 'draft', approved_by: 'dean-rivera', authorized_by: 'ops-patel' })).toBeNull()
    expect(parseConfessionResponse({ notice_id: NOTICE_C, state: 'approved', approved_by: '', authorized_by: 'ops-patel' })).toBeNull()
    expect(parseConfessionResponse({ notice_id: NOTICE_C, state: 'approved', approved_by: 'dean-rivera', authorized_by: 'ops-patel', extra: 1 })).toBeNull()

    // 5. Reopen
    expect(
      parseReopenResponse({
        card_id: CARD_A,
        base: 'reopened_for_correction',
        prior_terminal: 'resolved',
        reopened_by: 'dean-rivera',
      }),
    ).toEqual({
      card_id: CARD_A,
      base: 'reopened_for_correction',
      prior_terminal: 'resolved',
      reopened_by: 'dean-rivera',
    })
    expect(parseReopenResponse({ card_id: CARD_A, base: 'active', prior_terminal: 'resolved', reopened_by: 'dean-rivera' })).toBeNull()
    expect(parseReopenResponse({ card_id: CARD_A, base: 'reopened_for_correction', prior_terminal: 'active', reopened_by: 'dean-rivera' })).toBeNull()
    expect(parseReopenResponse({ card_id: CARD_A, base: 'reopened_for_correction', prior_terminal: 'resolved', reopened_by: '\u2800' })).toBeNull()
    expect(parseReopenResponse({ card_id: CARD_A, base: 'reopened_for_correction', prior_terminal: 'resolved', reopened_by: 'dean-rivera', extra: 1 })).toBeNull()
  })
})
