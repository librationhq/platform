// Pure wire validators, layout-shift geometry checks, multi-touch pointer
// identity guards, and seat-settlement classification helpers for Quarantine
// re-admission (issue 961). Kept free of JSX and React state so each safety
// predicate can be tested directly and reused across the Quarantine surface.

import { hasGenuinelyVisibleGlyph } from './visibleText'

/** The wire contract, mirroring `console/quarantine_read.py`'s
 *  `QuarantinedRow` — typed so a field the read renames breaks the surface
 *  rather than blanking it. */
export type Quarantined = {
  /** WHAT THE RE-ADMIT ACT IS PERFORMED AGAINST. 0002's primary key. */
  quarantine_id: string
  /** THE MACHINE'S OWN RECORDED SENTENCE. Rendered verbatim, in mono. */
  reason: string
  /** WHEN THE MACHINE DESTROYED IT — NOT when the person reported. */
  quarantined_at: string
  source: string | null
  /** WHETHER THE ACT WILL TAKE THIS ROW — derived by the read, never taste. */
  readmittable: boolean
  claimed_channel: string | null
  claimed_tier: string | null
  claimed_lane: string | null
}

export type OpenQuarantine = { quarantined: Quarantined[] }

export const FORBIDDEN_QUARANTINE_ID = /[\s\p{C}\p{Z}\p{Default_Ignorable_Code_Point}\u034f\u115f\u1160\u17b4\u17b5\u180b-\u180f\u2800\u3164\ufe00-\ufe0f\uffa0\u{13441}\u{13442}\u{16fe4}\u{1bc9d}\u{1d159}\u{e0100}-\u{e01ef}?#%/\\]/u

export function validQuarantineId(v: unknown): v is string {
  return (
    typeof v === 'string'
    && hasGenuinelyVisibleGlyph(v)
    && v !== '.'
    && v !== '..'
    && !FORBIDDEN_QUARANTINE_ID.test(v)
  )
}

export function optionalNullableVisibleString(v: unknown): v is string | null | undefined {
  return v === undefined || v === null || (typeof v === 'string' && hasGenuinelyVisibleGlyph(v))
}

/** Validate each row from `GET /api/console/quarantine` before rendering so a
 *  malformed, blank, path-traversal, whitespace, control, or duplicate-id
 *  contract fails closed to the surface's own admission rather than crashing
 *  or rendering a broken act. */
export function validQuarantined(raw: unknown): raw is Quarantined {
  if (raw === null || typeof raw !== 'object' || Array.isArray(raw)) return false
  const o = raw as Record<string, unknown>
  if (!validQuarantineId(o.quarantine_id)) return false
  if (typeof o.reason !== 'string' || !hasGenuinelyVisibleGlyph(o.reason)) return false
  if (typeof o.quarantined_at !== 'string' || Number.isNaN(Date.parse(o.quarantined_at))) {
    return false
  }
  if (typeof o.readmittable !== 'boolean') return false
  if (!optionalNullableVisibleString(o.source)) return false
  if (!optionalNullableVisibleString(o.claimed_channel)) return false
  if (!optionalNullableVisibleString(o.claimed_tier)) return false
  if (!optionalNullableVisibleString(o.claimed_lane)) return false
  return true
}

export function validOpenQuarantine(raw: unknown): raw is OpenQuarantine {
  if (raw === null || typeof raw !== 'object' || Array.isArray(raw)) return false
  const list = (raw as { quarantined?: unknown }).quarantined
  if (!Array.isArray(list)) return false
  const seen = new Set<string>()
  for (const item of list) {
    if (!validQuarantined(item) || seen.has(item.quarantine_id)) return false
    seen.add(item.quarantine_id)
  }
  return true
}

export const SHIFT_TOLERANCE_PX = 4
export const SUPPRESS_CLICK_MS = 450

export type BoxRect = {
  left: number
  top: number
  right: number
  bottom: number
  width: number
  height: number
}

export function readBoxRect(el: HTMLElement | null): BoxRect | null {
  if (!el || typeof el.getBoundingClientRect !== 'function') return null
  const r = el.getBoundingClientRect()
  if (r.width === 0 && r.height === 0 && r.left === 0 && r.top === 0) return null
  return {
    left: r.left,
    top: r.top,
    right: r.right,
    bottom: r.bottom,
    width: r.width,
    height: r.height,
  }
}

export function rectShifted(a: BoxRect | null, b: BoxRect | null): boolean {
  if (!a || !b) return false
  return (
    Math.abs(a.left - b.left) > SHIFT_TOLERANCE_PX
    || Math.abs(a.top - b.top) > SHIFT_TOLERANCE_PX
    || Math.abs(a.width - b.width) > SHIFT_TOLERANCE_PX
    || Math.abs(a.height - b.height) > SHIFT_TOLERANCE_PX
  )
}

export function pointOutsideRect(x: number, y: number, r: BoxRect): boolean {
  return x < r.left || x > r.right || y < r.top || y > r.bottom
}

export type PointerLike = {
  button?: number
  isPrimary?: boolean
  pointerId?: number
  pointerType?: string
  isTrusted?: boolean
}

export function isSyntheticDefaultPointer(ev: PointerLike): boolean {
  // jsdom's bare `fireEvent.pointerDown(el)` builds a synthetic PointerEvent
  // with W3C PointerEventInit defaults (`isPrimary: false, pointerType: '',
  // pointerId: 0, isTrusted: false`). Every real browser pointer (`isTrusted`),
  // typed pointer (`touch`/`pen`/`mouse`), or identified pointer (`pointerId !== 0`)
  // returns false here and is strictly gated on `isPrimary`.
  return ev.isTrusted === false && !ev.pointerType && (!ev.pointerId || ev.pointerId === 0)
}

export function isSecondaryPointer(ev: PointerLike): boolean {
  return ev.isPrimary === false && !isSyntheticDefaultPointer(ev)
}

export function isNonPrimaryPointer(ev: PointerLike): boolean {
  if (typeof ev.button === 'number' && ev.button !== 0) return true
  return isSecondaryPointer(ev)
}

/** True when a release or cancel event ends the active primary pointer press
 *  for the two-step confirm control: secondary palms/fingers and non-primary
 *  mouse buttons never terminate an in-progress primary press. */
export function isMatchingStepPointerEnd(
  activePointerId: number | null,
  ev: PointerLike,
): boolean {
  if (isSecondaryPointer(ev)) return false
  if (typeof ev.button === 'number' && ev.button !== 0 && ev.button !== -1) return false
  if (activePointerId !== null && typeof ev.pointerId === 'number') {
    return ev.pointerId === activePointerId
  }
  return true
}

export type ReadmitSettlementInput = {
  mySeatHandle: string | null
  currentSeatHandle: string | null
  mySeatEpoch: number
  currentSeatEpoch: number
  rawOk: boolean
}

export type ReadmitSettlement =
  | 'apply_current'
  | 'apply_same_seat_ok'
  | 'drop_stale'

/** Classify how a settled re-admission response should be applied across seat
 *  epochs:
 *  - same epoch: always apply (success or refusal);
 *  - different epoch + 200 OK + same non-empty seat handle: apply same-seat
 *    settlement so ABA sign-out/return does not orphan a completed commit;
 *  - all other cross-epoch settlements (cross-seat, signed out, non-OK, or
 *    blank seat handle): drop silently to preserve strict seat isolation. */
export function classifyReadmitSettlement(
  input: ReadmitSettlementInput,
): ReadmitSettlement {
  const {
    mySeatHandle,
    currentSeatHandle,
    mySeatEpoch,
    currentSeatEpoch,
    rawOk,
  } = input
  if (currentSeatEpoch === mySeatEpoch) return 'apply_current'
  if (
    rawOk
    && mySeatHandle !== null
    && hasGenuinelyVisibleGlyph(mySeatHandle)
    && currentSeatHandle === mySeatHandle
  ) {
    return 'apply_same_seat_ok'
  }
  return 'drop_stale'
}
