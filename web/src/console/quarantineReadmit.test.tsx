// Pure contract, geometry, pointer-identity, and seat-settlement tests for
// `quarantineReadmit.ts` (issue 961).
import { describe, expect, it } from 'vitest'

import {
  FORBIDDEN_QUARANTINE_ID,
  SHIFT_TOLERANCE_PX,
  SUPPRESS_CLICK_MS,
  classifyReadmitSettlement,
  isMatchingStepPointerEnd,
  isNonPrimaryPointer,
  isSecondaryPointer,
  isSyntheticDefaultPointer,
  optionalNullableVisibleString,
  pointOutsideRect,
  readBoxRect,
  rectShifted,
  validOpenQuarantine,
  validQuarantineId,
  validQuarantined,
} from './quarantineReadmit'
import type { BoxRect, OpenQuarantine, Quarantined } from './quarantineReadmit'

const QID_A = 'cccccccc-0000-4000-8000-000000000001'
const QID_B = 'cccccccc-0000-4000-8000-000000000002'

function sampleRow(over: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    quarantine_id: QID_A,
    reason: 'undrainable intake_overflow row: ValueError',
    quarantined_at: '2026-08-14T09:00:00.000Z',
    source: 'spine.intake_overflow',
    readmittable: true,
    claimed_channel: 'member_sms',
    claimed_tier: 'unverified',
    claimed_lane: 'normal',
    ...over,
  }
}

describe('validQuarantineId — fail-closed identifier contract', () => {
  it('accepts clean canonical ids', () => {
    for (const id of [QID_A, 'q-1', 'row_42', 'quarantine.v1', 'A9']) {
      expect(validQuarantineId(id), `expected ${id} to be valid`).toBe(true)
      expect(FORBIDDEN_QUARANTINE_ID.test(id)).toBe(false)
    }
  })

  it('rejects non-strings', () => {
    for (const bad of [null, undefined, 0, 42, true, {}, []]) {
      expect(validQuarantineId(bad)).toBe(false)
    }
  })

  it('rejects blank, whitespace, control, and invisible/default-ignorable characters', () => {
    const cases: Array<[string, string]> = [
      ['empty string', ''],
      ['spaces only', '   '],
      ['embedded space', 'q 1'],
      ['embedded tab', 'q\t1'],
      ['embedded newline', 'q\n1'],
      ['NUL control char', 'q\u00001'],
      ['US control char', 'q\u001f1'],
      ['DEL control char', 'q\u007f1'],
      ['zero-width space U+200B alone', '\u200b'],
      ['embedded zero-width space U+200B', 'q\u200b1'],
      ['embedded BOM U+FEFF', 'q\ufeff1'],
      ['combining grapheme joiner U+034F', 'q\u034f1'],
      ['Hangul filler U+3164', 'q\u31641'],
      ['Braille blank U+2800', 'q\u28001'],
      ['variation selector U+FE0F', 'q\ufe0f1'],
      ['variation selector supplement U+E0100', 'q\u{e0100}1'],
      ['combining mark only', '\u0301'],
      ['ideographic space U+3000', 'q\u30001'],
    ]
    for (const [label, value] of cases) {
      expect(validQuarantineId(value), label).toBe(false)
    }
  })

  it('rejects path-traversal segments and URL/path delimiter characters', () => {
    const cases: Array<[string, string]> = [
      ['single dot', '.'],
      ['double dot', '..'],
      ['query mark ?', 'q?x=1'],
      ['fragment hash', 'q#x'],
      ['percent encoding %', 'q%2f1'],
      ['forward slash /', 'q/1'],
      ['backslash \\', 'q\\1'],
    ]
    for (const [label, value] of cases) {
      expect(validQuarantineId(value), label).toBe(false)
    }
  })
})

describe('optionalNullableVisibleString', () => {
  it('accepts undefined, null, and genuinely visible strings', () => {
    expect(optionalNullableVisibleString(undefined)).toBe(true)
    expect(optionalNullableVisibleString(null)).toBe(true)
    expect(optionalNullableVisibleString('member_sms')).toBe(true)
    expect(optionalNullableVisibleString('  ok  ')).toBe(true)
  })

  it('rejects blank, invisible-only, and non-string values', () => {
    for (const bad of ['', '   ', '\u200b', '\u2800', '\u3164', 123, false, {}, []]) {
      expect(optionalNullableVisibleString(bad)).toBe(false)
    }
  })
})

describe('validQuarantined and validOpenQuarantine', () => {
  it('accepts a valid Quarantined row including nullable optional fields', () => {
    const full = sampleRow()
    expect(validQuarantined(full)).toBe(true)

    const nullable = sampleRow({
      source: null,
      claimed_channel: null,
      claimed_tier: null,
      claimed_lane: null,
      readmittable: false,
    })
    expect(validQuarantined(nullable)).toBe(true)
  })

  it('rejects non-objects, arrays, and malformed fields in validQuarantined', () => {
    for (const bad of [null, undefined, 'row', 7, [], [sampleRow()]]) {
      expect(validQuarantined(bad)).toBe(false)
    }
    expect(validQuarantined(sampleRow({ quarantine_id: '../escape' }))).toBe(false)
    expect(validQuarantined(sampleRow({ quarantine_id: '' }))).toBe(false)
    expect(validQuarantined(sampleRow({ reason: '' }))).toBe(false)
    expect(validQuarantined(sampleRow({ reason: '   \u200b  ' }))).toBe(false)
    expect(validQuarantined(sampleRow({ reason: 42 }))).toBe(false)
    expect(validQuarantined(sampleRow({ quarantined_at: 'not-a-date' }))).toBe(false)
    expect(validQuarantined(sampleRow({ quarantined_at: 1700000000 }))).toBe(false)
    expect(validQuarantined(sampleRow({ readmittable: 'true' }))).toBe(false)
    expect(validQuarantined(sampleRow({ readmittable: 1 }))).toBe(false)
    expect(validQuarantined(sampleRow({ source: '   ' }))).toBe(false)
    expect(validQuarantined(sampleRow({ claimed_channel: '\u2800' }))).toBe(false)
    expect(validQuarantined(sampleRow({ claimed_tier: '' }))).toBe(false)
    expect(validQuarantined(sampleRow({ claimed_lane: 99 }))).toBe(false)
  })

  it('accepts an empty or clean multi-row OpenQuarantine payload', () => {
    const empty: OpenQuarantine = { quarantined: [] }
    expect(validOpenQuarantine(empty)).toBe(true)

    const multi: OpenQuarantine = {
      quarantined: [
        sampleRow({ quarantine_id: QID_A }) as Quarantined,
        sampleRow({ quarantine_id: QID_B, claimed_lane: 'tripwire_lexicon' }) as Quarantined,
      ],
    }
    expect(validOpenQuarantine(multi)).toBe(true)
  })

  it('rejects non-objects, non-array quarantined, malformed rows, and duplicate quarantine_id', () => {
    for (const bad of [null, undefined, [], {}, { quarantined: null }, { quarantined: 'x' }]) {
      expect(validOpenQuarantine(bad)).toBe(false)
    }
    expect(
      validOpenQuarantine({
        quarantined: [sampleRow({ quarantine_id: QID_A }), sampleRow({ quarantine_id: '' })],
      }),
    ).toBe(false)
    expect(
      validOpenQuarantine({
        quarantined: [
          sampleRow({ quarantine_id: QID_A }),
          sampleRow({ quarantine_id: QID_A, reason: 'second row with colliding id' }),
        ],
      }),
    ).toBe(false)
  })
})

describe('geometry helpers — readBoxRect, rectShifted, pointOutsideRect', () => {
  it('exports the expected shift tolerance and click suppression constants', () => {
    expect(SHIFT_TOLERANCE_PX).toBe(4)
    expect(SUPPRESS_CLICK_MS).toBe(450)
  })

  it('readBoxRect returns null for null, non-measurable, or all-zero rects and exact BoxRect otherwise', () => {
    expect(readBoxRect(null)).toBeNull()

    const zeroEl = document.createElement('button')
    zeroEl.getBoundingClientRect = () =>
      ({ left: 0, top: 0, right: 0, bottom: 0, width: 0, height: 0, x: 0, y: 0, toJSON: () => ({}) }) as DOMRect
    expect(readBoxRect(zeroEl)).toBeNull()

    const measuredEl = document.createElement('button')
    measuredEl.getBoundingClientRect = () =>
      ({ left: 12, top: 34, right: 112, bottom: 74, width: 100, height: 40, x: 12, y: 34, toJSON: () => ({}) }) as DOMRect
    expect(readBoxRect(measuredEl)).toEqual({
      left: 12,
      top: 34,
      right: 112,
      bottom: 74,
      width: 100,
      height: 40,
    })
  })

  it('rectShifted ignores null inputs, tolerates shifts up to SHIFT_TOLERANCE_PX, and flags larger shifts', () => {
    const base: BoxRect = { left: 10, top: 20, right: 110, bottom: 60, width: 100, height: 40 }
    expect(rectShifted(null, base)).toBe(false)
    expect(rectShifted(base, null)).toBe(false)
    expect(rectShifted(null, null)).toBe(false)

    // Exactly at tolerance boundary (4px) on every axis -> not shifted.
    expect(
      rectShifted(base, {
        ...base,
        left: base.left + SHIFT_TOLERANCE_PX,
        top: base.top - SHIFT_TOLERANCE_PX,
        width: base.width + SHIFT_TOLERANCE_PX,
        height: base.height - SHIFT_TOLERANCE_PX,
      }),
    ).toBe(false)

    // Beyond tolerance (> 4px) on each individual axis -> shifted.
    expect(rectShifted(base, { ...base, left: base.left + SHIFT_TOLERANCE_PX + 1 })).toBe(true)
    expect(rectShifted(base, { ...base, top: base.top - SHIFT_TOLERANCE_PX - 0.1 })).toBe(true)
    expect(rectShifted(base, { ...base, width: base.width + SHIFT_TOLERANCE_PX + 1 })).toBe(true)
    expect(rectShifted(base, { ...base, height: base.height - SHIFT_TOLERANCE_PX - 1 })).toBe(true)
  })

  it('pointOutsideRect treats edges as inside and strictly external coordinates as outside', () => {
    const rect: BoxRect = { left: 10, top: 20, right: 110, bottom: 60, width: 100, height: 40 }
    expect(pointOutsideRect(50, 40, rect)).toBe(false)
    expect(pointOutsideRect(10, 20, rect)).toBe(false)
    expect(pointOutsideRect(110, 60, rect)).toBe(false)
    expect(pointOutsideRect(9.9, 40, rect)).toBe(true)
    expect(pointOutsideRect(110.1, 40, rect)).toBe(true)
    expect(pointOutsideRect(50, 19.9, rect)).toBe(true)
    expect(pointOutsideRect(50, 60.1, rect)).toBe(true)
  })
})

describe('pointer identity and multi-touch palm rejection helpers', () => {
  const bareJsdomSynthetic = {
    isTrusted: false,
    pointerType: '',
    pointerId: 0,
    isPrimary: false,
  }

  it('isSyntheticDefaultPointer identifies only bare jsdom synthetic pointer events', () => {
    expect(isSyntheticDefaultPointer(bareJsdomSynthetic)).toBe(true)
    expect(isSyntheticDefaultPointer({ isTrusted: false, isPrimary: false })).toBe(true)

    expect(
      isSyntheticDefaultPointer({ isTrusted: true, pointerType: '', pointerId: 0, isPrimary: false }),
    ).toBe(false)
    expect(
      isSyntheticDefaultPointer({ isTrusted: false, pointerType: 'touch', pointerId: 0, isPrimary: false }),
    ).toBe(false)
    expect(
      isSyntheticDefaultPointer({ isTrusted: false, pointerType: 'mouse', pointerId: 0, isPrimary: false }),
    ).toBe(false)
    expect(
      isSyntheticDefaultPointer({ isTrusted: false, pointerType: 'pen', pointerId: 0, isPrimary: false }),
    ).toBe(false)
    expect(
      isSyntheticDefaultPointer({ isTrusted: false, pointerType: '', pointerId: 2, isPrimary: false }),
    ).toBe(false)
    expect(isSyntheticDefaultPointer({ isPrimary: false })).toBe(false)
  })

  it('isSecondaryPointer flags resting palm and secondary fingers while admitting primary and bare jsdom default', () => {
    expect(
      isSecondaryPointer({ isPrimary: false, pointerType: 'touch', pointerId: 2, isTrusted: true }),
    ).toBe(true)
    expect(
      isSecondaryPointer({ isPrimary: false, pointerType: 'pen', pointerId: 3, isTrusted: false }),
    ).toBe(true)
    expect(isSecondaryPointer({ isPrimary: false, pointerId: 2, isTrusted: false })).toBe(true)

    expect(
      isSecondaryPointer({ isPrimary: true, pointerType: 'touch', pointerId: 1, isTrusted: true }),
    ).toBe(false)
    expect(
      isSecondaryPointer({ isPrimary: true, pointerType: 'mouse', pointerId: 1, isTrusted: true }),
    ).toBe(false)
    expect(isSecondaryPointer(bareJsdomSynthetic)).toBe(false)
    expect(isSecondaryPointer({ button: 0 })).toBe(false)
  })

  it('isNonPrimaryPointer rejects right/middle mouse clicks and secondary touch/palm', () => {
    expect(isNonPrimaryPointer({ button: 2, isPrimary: true, pointerType: 'mouse', pointerId: 1 })).toBe(true)
    expect(isNonPrimaryPointer({ button: 1, isPrimary: true, pointerType: 'mouse', pointerId: 1 })).toBe(true)
    expect(isNonPrimaryPointer({ ...bareJsdomSynthetic, button: 2 })).toBe(true)
    expect(
      isNonPrimaryPointer({ button: 0, isPrimary: false, pointerType: 'touch', pointerId: 2, isTrusted: true }),
    ).toBe(true)

    expect(
      isNonPrimaryPointer({ button: 0, isPrimary: true, pointerType: 'mouse', pointerId: 1, isTrusted: true }),
    ).toBe(false)
    expect(
      isNonPrimaryPointer({ isPrimary: true, pointerType: 'touch', pointerId: 1, isTrusted: true }),
    ).toBe(false)
    expect(
      isNonPrimaryPointer({ isPrimary: true, pointerType: 'pen', pointerId: 1, isTrusted: true }),
    ).toBe(false)
    expect(isNonPrimaryPointer({ ...bareJsdomSynthetic, button: 0 })).toBe(false)
    expect(isNonPrimaryPointer(bareJsdomSynthetic)).toBe(false)
  })

  it('isMatchingStepPointerEnd requires matching primary pointerId and rejects secondary/non-primary releases', () => {
    // Secondary finger pointerId 2 releasing or cancelling never ends primary pointerId 1.
    expect(
      isMatchingStepPointerEnd(1, {
        isPrimary: false,
        pointerType: 'touch',
        pointerId: 2,
        isTrusted: true,
      }),
    ).toBe(false)
    expect(
      isMatchingStepPointerEnd(1, {
        isPrimary: true,
        pointerType: 'touch',
        pointerId: 2,
        isTrusted: true,
      }),
    ).toBe(false)

    // Matching primary pointerId 1 ends the confirm press.
    expect(
      isMatchingStepPointerEnd(1, {
        button: 0,
        isPrimary: true,
        pointerType: 'touch',
        pointerId: 1,
        isTrusted: true,
      }),
    ).toBe(true)

    // Non-primary mouse buttons are ignored even when pointerId matches or activePointerId is null.
    expect(
      isMatchingStepPointerEnd(1, {
        button: 2,
        isPrimary: true,
        pointerType: 'mouse',
        pointerId: 1,
        isTrusted: true,
      }),
    ).toBe(false)
    expect(isMatchingStepPointerEnd(null, { button: 2 })).toBe(false)
    expect(isMatchingStepPointerEnd(null, { button: 1 })).toBe(false)

    // Secondary pointer is ignored even when activePointerId is null.
    expect(
      isMatchingStepPointerEnd(null, {
        isPrimary: false,
        pointerType: 'touch',
        pointerId: 2,
        isTrusted: true,
      }),
    ).toBe(false)

    // Mouse-only mouseup with no pointerId succeeds for primary button 0 or undefined.
    expect(isMatchingStepPointerEnd(null, { button: 0 })).toBe(true)
    expect(isMatchingStepPointerEnd(null, {})).toBe(true)
    expect(isMatchingStepPointerEnd(1, { button: 0 })).toBe(true)

    // Bare jsdom synthetic pointerdown (pointerId 0) paired with bare jsdom pointerup (pointerId 0).
    expect(isMatchingStepPointerEnd(0, bareJsdomSynthetic)).toBe(true)
    expect(isMatchingStepPointerEnd(1, bareJsdomSynthetic)).toBe(false)
  })

  it('isMatchingStepPointerEnd accepts W3C pointercancel button -1 for matching primary pointer and rejects button 2', () => {
    expect(
      isMatchingStepPointerEnd(1, {
        button: -1,
        isPrimary: true,
        pointerType: 'touch',
        pointerId: 1,
        isTrusted: true,
      }),
    ).toBe(true)
    expect(
      isMatchingStepPointerEnd(1, {
        button: 2,
        isPrimary: true,
        pointerType: 'mouse',
        pointerId: 1,
        isTrusted: true,
      }),
    ).toBe(false)
  })
})

describe('classifyReadmitSettlement — seat-epoch and ABA return classifier', () => {
  const SEAT_A = 'dean-rivera'
  const SEAT_B = 'ops-lead'

  it('returns apply_current when epoch has not changed, for both ok and error responses', () => {
    expect(
      classifyReadmitSettlement({
        mySeatHandle: SEAT_A,
        currentSeatHandle: SEAT_A,
        mySeatEpoch: 3,
        currentSeatEpoch: 3,
        rawOk: true,
      }),
    ).toBe('apply_current')
    expect(
      classifyReadmitSettlement({
        mySeatHandle: SEAT_A,
        currentSeatHandle: SEAT_A,
        mySeatEpoch: 3,
        currentSeatEpoch: 3,
        rawOk: false,
      }),
    ).toBe('apply_current')
  })

  it('returns apply_same_seat_ok on 200 OK after SEAT_A -> null -> SEAT_A or SEAT_A -> SEAT_B -> SEAT_A return', () => {
    expect(
      classifyReadmitSettlement({
        mySeatHandle: SEAT_A,
        currentSeatHandle: SEAT_A,
        mySeatEpoch: 1,
        currentSeatEpoch: 3,
        rawOk: true,
      }),
    ).toBe('apply_same_seat_ok')
  })

  it('returns drop_stale on cross-seat switch SEAT_A -> SEAT_B even on 200 OK', () => {
    expect(
      classifyReadmitSettlement({
        mySeatHandle: SEAT_A,
        currentSeatHandle: SEAT_B,
        mySeatEpoch: 1,
        currentSeatEpoch: 2,
        rawOk: true,
      }),
    ).toBe('drop_stale')
  })

  it('returns drop_stale when signed out (SEAT_A -> null) even on 200 OK', () => {
    expect(
      classifyReadmitSettlement({
        mySeatHandle: SEAT_A,
        currentSeatHandle: null,
        mySeatEpoch: 1,
        currentSeatEpoch: 2,
        rawOk: true,
      }),
    ).toBe('drop_stale')
  })

  it('returns drop_stale for same-seat return when rawOk is false (never injects stale error banner)', () => {
    expect(
      classifyReadmitSettlement({
        mySeatHandle: SEAT_A,
        currentSeatHandle: SEAT_A,
        mySeatEpoch: 1,
        currentSeatEpoch: 3,
        rawOk: false,
      }),
    ).toBe('drop_stale')
  })

  it('returns drop_stale across epoch changes when mySeatHandle is null or blank/invisible', () => {
    for (const emptyHandle of [null, '', '   ', '\u200b', '\u2800']) {
      expect(
        classifyReadmitSettlement({
          mySeatHandle: emptyHandle,
          currentSeatHandle: emptyHandle,
          mySeatEpoch: 1,
          currentSeatEpoch: 2,
          rawOk: true,
        }),
      ).toBe('drop_stale')
    }
  })
})
