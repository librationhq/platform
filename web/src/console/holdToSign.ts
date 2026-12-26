import { useCallback, useEffect, useRef, useState } from 'react'
import type {
  FocusEvent as ReactFocusEvent,
  KeyboardEvent as ReactKeyboardEvent,
  MouseEvent as ReactMouseEvent,
  PointerEvent as ReactPointerEvent,
  RefObject,
  TouchEvent as ReactTouchEvent,
} from 'react'

// Shared house Hold-to-Sign + accessible two-step confirm ceremony module
// (DESIGN.md §7.5, issue 961). Keeps ZERO operator prose so panel labels stay
// declarative in each surface's JSX and compatible with panel-sentence and
// shared-gate checks.

/** Standard deliberation hold duration (DESIGN.md §7.5 `--dur-hold-sign`). */
export const HOLD_MS = 900

/** Freeze-switch deliberation hold duration (DESIGN.md §7.5 `--dur-freeze-throw`). */
export const FREEZE_HOLD_MS = 3000

/** Pointer press duration threshold distinguishing an aborted mid-hold from a
 *  deliberate short tap that opens the two-step confirm control. */
export const DEFAULT_ABORTED_HOLD_CLICK_MS = 250

/** Bounded trailing compatibility-click suppression window (matching
 *  `--dur-hold-drain: 450ms`), tracked via timestamps rather than extra timers
 *  so `setTimeout` stays reserved exclusively for drawn deliberation clocks. */
export const DEFAULT_COMPAT_CLICK_MS = 450

/** Maximum target rect shift or pointer travel (px) tolerated before a hold or
 *  short tap is treated as shifted and safely aborted. */
export const SHIFT_TOLERANCE_PX = 4

/** Bounds fuzz (px) applied when a disabled button retargets `pointerup` to an
 *  ancestor element. */
export const RETARGET_FUZZ_PX = 12

export type BoxRect = {
  left: number
  top: number
  right: number
  bottom: number
  width: number
  height: number
}

export type Point = {
  x: number
  y: number
}

export type PointerLike = {
  target?: EventTarget | null
  button?: number
  isPrimary?: boolean
  pointerId?: number
  pointerType?: string
  isTrusted?: boolean
  clientX?: unknown
  clientY?: unknown
  nativeEvent?: { isTrusted?: boolean }
}

export type TouchLike = {
  identifier: number
  clientX?: unknown
  clientY?: unknown
}

export type TouchEventLike = {
  target?: EventTarget | null
  touches?: ArrayLike<TouchLike> | null
  changedTouches?: ArrayLike<TouchLike> | null
}

export type KeyLike = {
  key?: string
  code?: string
  repeat?: boolean
  ctrlKey?: boolean
  metaKey?: boolean
  altKey?: boolean
  shiftKey?: boolean
}

export type HoldToSignEntryState = {
  readonly pointerHeldCommitted: boolean
  readonly spaceHeldCommitted: boolean
  readonly committedPointerId: number | null
  readonly committedTouchId: number | null
  readonly suppressNextClick: boolean
  readonly suppressClickUntil: number
}

type InternalEntry = {
  pointerHeldCommitted: boolean
  spaceHeldCommitted: boolean
  committedPointerId: number | null
  committedTouchId: number | null
  committedPointerType: string
  detachPointerRelease: (() => void) | null
  detachSpaceRelease: (() => void) | null
  suppressNextClick: boolean
  suppressClickUntil: number
  suppressMode: 'none' | 'raf' | 'timed'
  transientRafId: number | null
  detachTransientClick: (() => void) | null
  lastControlRect: BoxRect | null
  startControlRect: BoxRect | null
  activeMountId: number | null
  getControlEl: (() => HTMLButtonElement | null) | null
  getClockNow: (() => number) | null
  getCompatClickMs: (() => number) | null
}

export type HoldToSignStore = {
  getState: (ceremonyKey: string) => HoldToSignEntryState | null
  abandon: (ceremonyKey: string) => void
  dispose: () => void
  /** @internal */
  _getEntry: (ceremonyKey: string) => InternalEntry | null
  /** @internal */
  _acquireEntry: (ceremonyKey: string) => InternalEntry
  /** @internal */
  _clearTransientSuppression: (entry: InternalEntry) => void
  /** @internal */
  _armTransientClickSuppression: (
    entry: InternalEntry,
    mode: 'raf' | 'timed',
    compatClickMs: number,
    clockNow: () => number,
  ) => void
  /** @internal */
  _clearPointerReleaseWatch: (entry: InternalEntry) => void
  /** @internal */
  _watchPointerRelease: (
    entry: InternalEntry,
    params: {
      pointerId: number | null
      touchId: number | null
      pointerType: string
      lastControlRect: BoxRect | null
      startControlRect: BoxRect | null
    },
  ) => void
  /** @internal */
  _clearSpaceReleaseWatch: (entry: InternalEntry) => void
  /** @internal */
  _watchSpaceRelease: (entry: InternalEntry) => void
  /** @internal */
  _migrateEntry: (
    fromKey: string,
    toKey: string,
    clockNow: () => number,
    compatClickMs: number,
  ) => void
}

export type UseHoldToSignCeremonyOptions = {
  holdMs?: number
  abortedHoldClickMs?: number
  compatClickMs?: number
  ready: boolean
  busy: boolean
  draftKey: string
  seatEpoch: number
  ceremonyKey?: string
  store?: HoldToSignStore
  onCommit: () => Promise<boolean | void> | boolean | void
  restoreFocusOnRefusal?: boolean
  clockNow?: () => number
}

export type HoldToSignCeremonyResult = {
  holding: boolean
  confirming: boolean
  localSending: boolean
  staleConfirm: boolean
  controlRef: RefObject<HTMLButtonElement | null>
  stepRef: RefObject<HTMLDivElement | null>
  confirmBtnRef: RefObject<HTMLButtonElement | null>
  holdButtonProps: {
    ref: RefObject<HTMLButtonElement | null>
    disabled: boolean
    onPointerDown: (ev: ReactPointerEvent<HTMLButtonElement>) => void
    onPointerMove: (ev: ReactPointerEvent<HTMLButtonElement>) => void
    onPointerUp: (ev: ReactPointerEvent<HTMLButtonElement>) => void
    onPointerCancel: (ev: ReactPointerEvent<HTMLButtonElement>) => void
    onPointerLeave: (ev: ReactPointerEvent<HTMLButtonElement>) => void
    onTouchStart: (ev: ReactTouchEvent<HTMLButtonElement>) => void
    onTouchMove: (ev: ReactTouchEvent<HTMLButtonElement>) => void
    onTouchEnd: (ev: ReactTouchEvent<HTMLButtonElement>) => void
    onTouchCancel: (ev: ReactTouchEvent<HTMLButtonElement>) => void
    onKeyDown: (ev: ReactKeyboardEvent<HTMLButtonElement>) => void
    onKeyUp: (ev: ReactKeyboardEvent<HTMLButtonElement>) => void
    onBlur: (ev: ReactFocusEvent<HTMLButtonElement>) => void
    onClick: (ev: ReactMouseEvent<HTMLButtonElement>) => void
  }
  confirmStepProps: {
    ref: RefObject<HTMLDivElement | null>
    tabIndex: number
    onPointerDown: (ev: ReactPointerEvent<HTMLDivElement>) => void
    onTouchStart: (ev: ReactTouchEvent<HTMLDivElement>) => void
    onBlur: (ev: ReactFocusEvent<HTMLDivElement>) => void
    onContextMenu: (ev: ReactMouseEvent<HTMLDivElement>) => void
    onKeyDown: (ev: ReactKeyboardEvent<HTMLDivElement>) => void
  }
  confirmButtonProps: {
    ref: RefObject<HTMLButtonElement | null>
    disabled: boolean
    onClick: (ev: ReactMouseEvent<HTMLButtonElement>) => void
    onKeyDown: (ev: ReactKeyboardEvent<HTMLButtonElement>) => void
    onKeyUp: (ev: ReactKeyboardEvent<HTMLButtonElement>) => void
  }
  cancelButtonProps: {
    disabled: boolean
    onClick: (ev: ReactMouseEvent<HTMLButtonElement>) => void
  }
  dismissStep: (restoreFocus: boolean) => void
  abortHold: () => void
}

function defaultClockNow(): number {
  return Date.now()
}

function isDocumentHidden(): boolean {
  return typeof document !== 'undefined'
    && (document.visibilityState === 'hidden' || document.hidden === true)
}

export function readBoxRect(el: HTMLElement | null): BoxRect | null {
  if (!el || typeof el.getBoundingClientRect !== 'function') return null
  const r = el.getBoundingClientRect()
  if (
    !Number.isFinite(r.left)
    || !Number.isFinite(r.top)
    || !Number.isFinite(r.right)
    || !Number.isFinite(r.bottom)
    || !Number.isFinite(r.width)
    || !Number.isFinite(r.height)
  ) {
    return null
  }
  if (r.width <= 0 && r.height <= 0) return null
  return {
    left: r.left,
    top: r.top,
    right: r.right,
    bottom: r.bottom,
    width: r.width,
    height: r.height,
  }
}

export function rectShifted(
  a: BoxRect | null,
  b: BoxRect | null,
  tolerancePx = SHIFT_TOLERANCE_PX,
): boolean {
  if (!a || !b) return false
  return (
    Math.hypot(b.left - a.left, b.top - a.top) > tolerancePx
    || Math.hypot(b.right - a.right, b.bottom - a.bottom) > tolerancePx
    || Math.abs(b.width - a.width) > tolerancePx
    || Math.abs(b.height - a.height) > tolerancePx
  )
}

/** Reads finite `(clientX, clientY)` coordinates, explicitly accepting `(0, 0)`
 *  so no untrusted `(0, 0)` bypass can skip movement or bounds checks. */
export function readPoint(
  ev: { clientX?: unknown; clientY?: unknown } | null | undefined,
): Point | null {
  if (!ev) return null
  const x = ev.clientX
  const y = ev.clientY
  if (typeof x === 'number' && Number.isFinite(x) && typeof y === 'number' && Number.isFinite(y)) {
    return { x, y }
  }
  return null
}

export function pointMoved(
  a: Point | null,
  b: Point | null,
  tolerancePx = SHIFT_TOLERANCE_PX,
): boolean {
  if (!a || !b) return false
  return Math.hypot(b.x - a.x, b.y - a.y) > tolerancePx
}

export function isPointInRect(
  pt: Point | null,
  rect: BoxRect | null,
  fuzzPx = 0,
): boolean {
  if (!pt || !rect) return false
  return (
    rect.width > 0
    && rect.height > 0
    && pt.x >= rect.left - fuzzPx
    && pt.x <= rect.right + fuzzPx
    && pt.y >= rect.top - fuzzPx
    && pt.y <= rect.bottom + fuzzPx
  )
}

function findTouchInList(
  list: ArrayLike<TouchLike> | null | undefined,
  touchId: number | null,
): TouchLike | null {
  if (!list || list.length === 0) return null
  if (touchId === null) {
    const first = list[0]
    return first !== undefined ? first : null
  }
  for (let i = 0; i < list.length; i += 1) {
    const item = list[i]
    if (item !== undefined && item.identifier === touchId) {
      return item
    }
  }
  return null
}

function readEventPoint(
  ev: (PointerLike & TouchEventLike) | null | undefined,
  touchId: number | null = null,
): Point | null {
  if (!ev) return null
  if (ev.changedTouches && ev.changedTouches.length > 0) {
    const touch = findTouchInList(ev.changedTouches, touchId)
    return readPoint(touch)
  }
  if (ev.touches && ev.touches.length > 0) {
    const touch = findTouchInList(ev.touches, touchId)
    return readPoint(touch)
  }
  return readPoint(ev)
}

function isDisabledControl(el: HTMLElement): boolean {
  return 'disabled' in el && Boolean((el as HTMLButtonElement).disabled)
}

function isTargetControlOrDisabledAncestor(
  el: HTMLElement,
  target: EventTarget | null | undefined,
): boolean {
  if (!(target instanceof Node)) return false
  if (el.contains(target)) return true
  if (isDisabledControl(el) && target.contains(el)) return true
  return false
}

/** Checks whether a pointer or touch event is located on `el`.
 *  - Always checks `getBoundingClientRect()` whenever `rect.width > 0 && rect.height > 0`
 *    and finite `(clientX, clientY)` are present, EVEN when `el.contains(ev.target)` is
 *    true (handling W3C Pointer Events Level 2 implicit touch pointer capture).
 *  - Handles disabled-button ancestor-retargeted `pointerup` using `RETARGET_FUZZ_PX`
 *    via `target.contains(el)` without any upward DOM-tree traversal. */
export function isPointerOnControl(
  el: HTMLElement | null,
  ev: (PointerLike & TouchEventLike) | null | undefined,
  fuzzPx = 0,
  touchId: number | null = null,
): boolean {
  if (!el || !ev) return false
  const rect = readBoxRect(el)
  const hasRect = rect !== null && rect.width > 0 && rect.height > 0
  const pt = readEventPoint(ev, touchId)
  const target = ev.target !== undefined ? ev.target : null

  if (target instanceof Node && el.contains(target)) {
    if (hasRect && pt !== null) {
      return isPointInRect(pt, rect, fuzzPx)
    }
    return true
  }

  if (isDisabledControl(el) && target instanceof Node && target.contains(el)) {
    if (hasRect && pt !== null) {
      return isPointInRect(pt, rect, Math.max(fuzzPx, RETARGET_FUZZ_PX))
    }
    return true
  }

  if (!(target instanceof Node)) {
    if (hasRect && pt !== null) {
      return isPointInRect(pt, rect, fuzzPx)
    }
    return false
  }

  return false
}

export function isSyntheticDefaultPointer(ev: PointerLike): boolean {
  const trusted = ev.isTrusted === true
    || (ev.nativeEvent !== undefined && ev.nativeEvent.isTrusted === true)
  return !trusted && !ev.pointerType && (!ev.pointerId || ev.pointerId === 0)
}

export function isSecondaryPointer(ev: PointerLike): boolean {
  return ev.isPrimary === false && !isSyntheticDefaultPointer(ev)
}

export function isNonPrimaryPointerDown(ev: PointerLike): boolean {
  if (typeof ev.button === 'number' && ev.button !== 0) return true
  return isSecondaryPointer(ev)
}

export function isMatchingPointerEnd(
  trackedPointerId: number | null,
  ev: PointerLike,
): boolean {
  if (isSecondaryPointer(ev)) return false
  if (typeof ev.button === 'number' && ev.button !== 0 && ev.button !== -1) return false
  if (trackedPointerId !== null && typeof ev.pointerId === 'number') {
    return ev.pointerId === trackedPointerId
  }
  return true
}

export function isEnterKey(ev: KeyLike): boolean {
  return ev.key === 'Enter' || ev.code === 'NumpadEnter'
}

export function isSpaceKey(ev: KeyLike): boolean {
  return (
    ev.key === ' '
    || ev.key === '\u00a0'
    || ev.key === 'Space'
    || ev.key === 'Spacebar'
    || ev.code === 'Space'
  )
}

export function hasModifierKey(ev: KeyLike): boolean {
  return Boolean(ev.ctrlKey || ev.metaKey || ev.altKey || ev.shiftKey)
}

function isTouchLikeEvent(ev: PointerLike & TouchEventLike): boolean {
  return ev.pointerType === 'touch' || (ev.changedTouches !== undefined && ev.changedTouches !== null)
}

function isParameterlessTouchEvent(ev: TouchEventLike): boolean {
  const hasChanged = ev.changedTouches !== undefined
    && ev.changedTouches !== null
    && ev.changedTouches.length > 0
  const hasTouches = ev.touches !== undefined
    && ev.touches !== null
    && ev.touches.length > 0
  return !hasChanged && !hasTouches
}

function isMismatchedPointerType(trackedPointerType: string, ev: PointerLike): boolean {
  return trackedPointerType !== '' && Boolean(ev.pointerType) && ev.pointerType !== trackedPointerType
}

function isMatchingTouchEnd(
  trackedPointerType: string,
  trackedTouchId: number | null,
  ev: TouchEventLike,
  isCancel: boolean,
): boolean {
  if (trackedPointerType !== 'touch') return false
  if (isCancel && isParameterlessTouchEvent(ev)) return true
  const zeroTouchesRemaining = ev.touches !== undefined
    && ev.touches !== null
    && ev.touches.length === 0
  if (trackedTouchId !== null) {
    if (findTouchInList(ev.changedTouches, trackedTouchId) !== null) return true
    return zeroTouchesRemaining
  }
  return zeroTouchesRemaining || isParameterlessTouchEvent(ev)
}

function canLateBindTouchStart(
  ev: TouchEventLike,
  touchId: number,
  startPoint: Point | null,
  controlEl: HTMLElement | null,
): boolean {
  const touches = ev.touches
  if (!touches || touches.length <= 1) return true
  const rect = readBoxRect(controlEl)
  for (let i = 0; i < touches.length; i += 1) {
    const t = touches[i]
    if (!t || t.identifier === touchId) continue
    const otherPt = readPoint(t)
    if (otherPt === null) return false
    if (startPoint === null || !pointMoved(startPoint, otherPt)) return false
    if (rect !== null && isPointInRect(otherPt, rect, SHIFT_TOLERANCE_PX)) return false
  }
  return true
}

function makeEmptyEntry(): InternalEntry {
  return {
    pointerHeldCommitted: false,
    spaceHeldCommitted: false,
    committedPointerId: null,
    committedTouchId: null,
    committedPointerType: '',
    detachPointerRelease: null,
    detachSpaceRelease: null,
    suppressNextClick: false,
    suppressClickUntil: 0,
    suppressMode: 'none',
    transientRafId: null,
    detachTransientClick: null,
    lastControlRect: null,
    startControlRect: null,
    activeMountId: null,
    getControlEl: null,
    getClockNow: null,
    getCompatClickMs: null,
  }
}

let nextMountSeq = 1

/** Creates a parent-owned, remount-persistent ceremony store keyed by
 *  `ceremonyKey`. Call `store.dispose()` when the store owner unmounts to
 *  deterministically tear down all window listeners and animation frames. */
export function createHoldToSignStore(): HoldToSignStore {
  const map = new Map<string, InternalEntry>()
  let disposed = false

  function getEntryIfPresent(ceremonyKey: string): InternalEntry | null {
    const existing = map.get(ceremonyKey)
    return existing !== undefined ? existing : null
  }

  function acquireEntry(ceremonyKey: string): InternalEntry {
    const existing = map.get(ceremonyKey)
    if (existing) return existing
    const fresh = makeEmptyEntry()
    map.set(ceremonyKey, fresh)
    return fresh
  }

  function clearTransientSuppression(entry: InternalEntry): void {
    if (entry.transientRafId !== null && typeof cancelAnimationFrame === 'function') {
      cancelAnimationFrame(entry.transientRafId)
    }
    entry.transientRafId = null
    if (entry.detachTransientClick !== null) {
      entry.detachTransientClick()
      entry.detachTransientClick = null
    }
    entry.suppressNextClick = false
    entry.suppressClickUntil = 0
    entry.suppressMode = 'none'
  }

  function armTransientClickSuppression(
    entry: InternalEntry,
    mode: 'raf' | 'timed',
    compatClickMs: number,
    clockNow: () => number,
  ): void {
    if (disposed) return
    clearTransientSuppression(entry)
    entry.suppressNextClick = true
    entry.suppressMode = mode
    if (mode === 'timed') {
      entry.suppressClickUntil = clockNow() + compatClickMs
      // Deliberately attaches NO touchcancel listener so a secondary or stray
      // touchcancel never wipes an already-ended touch's timed suppression window.
      entry.detachTransientClick = null
      return
    }
    entry.suppressClickUntil = 0
    if (typeof requestAnimationFrame === 'function') {
      const rafId = requestAnimationFrame(() => {
        if (entry.transientRafId === rafId && entry.suppressMode === 'raf') {
          entry.transientRafId = null
          entry.suppressNextClick = false
          entry.suppressClickUntil = 0
          entry.suppressMode = 'none'
        }
      })
      entry.transientRafId = rafId
      entry.detachTransientClick = () => {
        if (entry.transientRafId === rafId && typeof cancelAnimationFrame === 'function') {
          cancelAnimationFrame(rafId)
          entry.transientRafId = null
        }
      }
    }
  }

  function clearPointerReleaseWatch(entry: InternalEntry): void {
    if (entry.detachPointerRelease !== null) {
      entry.detachPointerRelease()
      entry.detachPointerRelease = null
    }
    entry.pointerHeldCommitted = false
    entry.committedPointerId = null
    entry.committedTouchId = null
    entry.committedPointerType = ''
    entry.startControlRect = null
  }

  function watchPointerRelease(
    entry: InternalEntry,
    params: {
      pointerId: number | null
      touchId: number | null
      pointerType: string
      lastControlRect: BoxRect | null
      startControlRect: BoxRect | null
    },
  ): void {
    if (disposed) return
    clearPointerReleaseWatch(entry)
    entry.pointerHeldCommitted = true
    entry.committedPointerId = params.pointerId
    entry.committedTouchId = params.touchId
    entry.committedPointerType = params.pointerType
    entry.startControlRect = params.startControlRect
    if (params.lastControlRect !== null) {
      entry.lastControlRect = params.lastControlRect
    }

    if (typeof window === 'undefined') return

    const resolveRelease = (
      ev: PointerLike & TouchEventLike,
      isTouchEvent: boolean,
      isCancel: boolean,
    ) => {
      if (!entry.pointerHeldCommitted) return

      if (isTouchEvent) {
        if (!isMatchingTouchEnd(entry.committedPointerType, entry.committedTouchId, ev, isCancel)) {
          return
        }
      } else {
        if (entry.committedPointerId === null && entry.committedTouchId !== null) {
          return
        }
        if (isMismatchedPointerType(entry.committedPointerType, ev)) {
          return
        }
        if (!isMatchingPointerEnd(entry.committedPointerId, ev)) {
          return
        }
      }

      const trackedTouchId = entry.committedTouchId
      const wasTouch = isTouchEvent || entry.committedPointerType === 'touch' || isTouchLikeEvent(ev)
      const controlEl = entry.getControlEl !== null ? entry.getControlEl() : null
      const clockNow = entry.getClockNow !== null ? entry.getClockNow : defaultClockNow
      const compatClickMs = entry.getCompatClickMs !== null
        ? entry.getCompatClickMs()
        : DEFAULT_COMPAT_CLICK_MS
      const savedRect = entry.lastControlRect
      const startRect = entry.startControlRect

      clearPointerReleaseWatch(entry)

      const pt = readEventPoint(ev, trackedTouchId)
      const target = ev.target !== undefined ? ev.target : null
      let onControl = false
      if (controlEl !== null && controlEl.isConnected) {
        const targetOnControl = isTargetControlOrDisabledAncestor(controlEl, target)
        if (targetOnControl) {
          if (
            isPointerOnControl(controlEl, ev, 0, trackedTouchId)
            || (startRect !== null && pt !== null && isPointInRect(pt, startRect, 0))
          ) {
            onControl = true
          }
        } else if (!isTouchEvent && !(target instanceof Node)) {
          if (readBoxRect(controlEl) !== null) {
            onControl = isPointerOnControl(controlEl, ev, 0, trackedTouchId)
          } else {
            onControl = true
          }
        }
      } else {
        const isOtherLiveElement =
          target instanceof Node
          && target !== document
          && target !== document.documentElement
          && target !== document.body
          && target.isConnected
        if (isOtherLiveElement) {
          onControl = false
        } else if (pt !== null && (savedRect !== null || startRect !== null)) {
          onControl = (savedRect !== null && isPointInRect(pt, savedRect, RETARGET_FUZZ_PX))
            || (startRect !== null && isPointInRect(pt, startRect, 0))
        } else {
          onControl = true
        }
      }

      if (onControl) {
        armTransientClickSuppression(
          entry,
          wasTouch ? 'timed' : 'raf',
          compatClickMs,
          clockNow,
        )
      } else {
        clearTransientSuppression(entry)
      }
    }

    const onWindowPointerUp = (ev: PointerEvent) => {
      resolveRelease(ev, false, false)
    }
    const onWindowPointerCancel = (ev: PointerEvent) => {
      resolveRelease(ev, false, true)
    }
    const onWindowTouchEnd = (ev: TouchEvent) => {
      resolveRelease(ev, true, false)
    }
    const onWindowTouchCancel = (ev: TouchEvent) => {
      resolveRelease(ev, true, true)
    }
    const onWindowAbandon = () => {
      clearPointerReleaseWatch(entry)
      clearTransientSuppression(entry)
    }
    const onWindowContextMenu = (ev: MouseEvent) => {
      const controlEl = entry.getControlEl !== null ? entry.getControlEl() : null
      if (controlEl !== null && ev.target instanceof Node && controlEl.contains(ev.target)) {
        ev.preventDefault()
        return
      }
      onWindowAbandon()
    }
    const onWindowBlur = (ev: Event) => {
      if (ev.target instanceof Node) return
      onWindowAbandon()
    }
    const onVisibilityChange = () => {
      if (isDocumentHidden()) {
        onWindowAbandon()
      }
    }

    window.addEventListener('pointerup', onWindowPointerUp, true)
    window.addEventListener('pointercancel', onWindowPointerCancel, true)
    window.addEventListener('touchend', onWindowTouchEnd, true)
    window.addEventListener('touchcancel', onWindowTouchCancel, true)
    window.addEventListener('contextmenu', onWindowContextMenu, true)
    window.addEventListener('blur', onWindowBlur, false)
    window.addEventListener('pagehide', onWindowAbandon, false)
    window.addEventListener('popstate', onWindowAbandon, false)
    if (typeof document !== 'undefined') {
      document.addEventListener('visibilitychange', onVisibilityChange, false)
    }

    entry.detachPointerRelease = () => {
      window.removeEventListener('pointerup', onWindowPointerUp, true)
      window.removeEventListener('pointercancel', onWindowPointerCancel, true)
      window.removeEventListener('touchend', onWindowTouchEnd, true)
      window.removeEventListener('touchcancel', onWindowTouchCancel, true)
      window.removeEventListener('contextmenu', onWindowContextMenu, true)
      window.removeEventListener('blur', onWindowBlur, false)
      window.removeEventListener('pagehide', onWindowAbandon, false)
      window.removeEventListener('popstate', onWindowAbandon, false)
      if (typeof document !== 'undefined') {
        document.removeEventListener('visibilitychange', onVisibilityChange, false)
      }
    }
  }

  function clearSpaceReleaseWatch(entry: InternalEntry): void {
    if (entry.detachSpaceRelease !== null) {
      entry.detachSpaceRelease()
      entry.detachSpaceRelease = null
    }
    entry.spaceHeldCommitted = false
  }

  function watchSpaceRelease(entry: InternalEntry): void {
    if (disposed) return
    clearSpaceReleaseWatch(entry)
    entry.spaceHeldCommitted = true
    if (typeof window === 'undefined') return

    const onWindowKeyUp = (ev: KeyboardEvent) => {
      if (!entry.spaceHeldCommitted || !isSpaceKey(ev)) return
      const controlEl = entry.getControlEl !== null ? entry.getControlEl() : null
      const clockNow = entry.getClockNow !== null ? entry.getClockNow : defaultClockNow
      const compatClickMs = entry.getCompatClickMs !== null
        ? entry.getCompatClickMs()
        : DEFAULT_COMPAT_CLICK_MS
      clearSpaceReleaseWatch(entry)
      if (controlEl === null || !controlEl.isConnected || !controlEl.disabled) {
        armTransientClickSuppression(entry, 'raf', compatClickMs, clockNow)
      } else {
        clearTransientSuppression(entry)
      }
    }
    const onWindowAbandon = () => {
      clearSpaceReleaseWatch(entry)
      clearTransientSuppression(entry)
    }
    const onWindowContextMenu = (ev: MouseEvent) => {
      const controlEl = entry.getControlEl !== null ? entry.getControlEl() : null
      if (controlEl !== null && ev.target instanceof Node && controlEl.contains(ev.target)) {
        ev.preventDefault()
        return
      }
      onWindowAbandon()
    }
    const onWindowBlur = (ev: Event) => {
      if (ev.target instanceof Node) return
      onWindowAbandon()
    }
    const onVisibilityChange = () => {
      if (isDocumentHidden()) {
        onWindowAbandon()
      }
    }

    window.addEventListener('keyup', onWindowKeyUp, true)
    window.addEventListener('contextmenu', onWindowContextMenu, true)
    window.addEventListener('blur', onWindowBlur, false)
    window.addEventListener('pagehide', onWindowAbandon, false)
    window.addEventListener('popstate', onWindowAbandon, false)
    if (typeof document !== 'undefined') {
      document.addEventListener('visibilitychange', onVisibilityChange, false)
    }

    entry.detachSpaceRelease = () => {
      window.removeEventListener('keyup', onWindowKeyUp, true)
      window.removeEventListener('contextmenu', onWindowContextMenu, true)
      window.removeEventListener('blur', onWindowBlur, false)
      window.removeEventListener('pagehide', onWindowAbandon, false)
      window.removeEventListener('popstate', onWindowAbandon, false)
      if (typeof document !== 'undefined') {
        document.removeEventListener('visibilitychange', onVisibilityChange, false)
      }
    }
  }

  function migrateEntry(
    fromKey: string,
    toKey: string,
    clockNow: () => number,
    compatClickMs: number,
  ): void {
    if (disposed || fromKey === toKey) return
    const prevEntry = map.get(fromKey)
    if (!prevEntry) return

    const hasWatch = prevEntry.pointerHeldCommitted
    const hasSpaceWatch = prevEntry.spaceHeldCommitted
    const prevSuppressNext = prevEntry.suppressNextClick
    const prevSuppressMode = prevEntry.suppressMode
    const prevSuppressUntil = prevEntry.suppressClickUntil
    const hasActiveSuppression = prevSuppressNext
      && (
        prevSuppressMode === 'raf'
        || (
          prevSuppressMode === 'timed'
          && (prevSuppressUntil === 0 || clockNow() <= prevSuppressUntil)
        )
      )

    if (!hasWatch && !hasSpaceWatch && !hasActiveSuppression) {
      if (prevSuppressNext) {
        clearTransientSuppression(prevEntry)
      }
      return
    }

    const nextEntry = acquireEntry(toKey)

    if (hasWatch) {
      const watchParams = {
        pointerId: prevEntry.committedPointerId,
        touchId: prevEntry.committedTouchId,
        pointerType: prevEntry.committedPointerType,
        lastControlRect: prevEntry.lastControlRect,
        startControlRect: prevEntry.startControlRect,
      }
      clearPointerReleaseWatch(prevEntry)
      watchPointerRelease(nextEntry, watchParams)
    }

    if (hasSpaceWatch) {
      clearSpaceReleaseWatch(prevEntry)
      watchSpaceRelease(nextEntry)
    }

    if (hasActiveSuppression) {
      clearTransientSuppression(prevEntry)
      if (prevSuppressMode === 'raf') {
        armTransientClickSuppression(nextEntry, 'raf', compatClickMs, clockNow)
      } else {
        clearTransientSuppression(nextEntry)
        nextEntry.suppressNextClick = true
        nextEntry.suppressMode = 'timed'
        nextEntry.suppressClickUntil = prevSuppressUntil
        nextEntry.detachTransientClick = null
      }
    } else if (prevSuppressNext) {
      clearTransientSuppression(prevEntry)
    }
  }

  function abandon(ceremonyKey: string): void {
    const entry = map.get(ceremonyKey)
    if (!entry) return
    clearPointerReleaseWatch(entry)
    clearSpaceReleaseWatch(entry)
    clearTransientSuppression(entry)
  }

  function dispose(): void {
    disposed = true
    for (const entry of map.values()) {
      clearPointerReleaseWatch(entry)
      clearSpaceReleaseWatch(entry)
      clearTransientSuppression(entry)
      entry.activeMountId = null
      entry.getControlEl = null
      entry.getClockNow = null
      entry.getCompatClickMs = null
      entry.lastControlRect = null
    }
    map.clear()
  }

  function getState(ceremonyKey: string): HoldToSignEntryState | null {
    const entry = map.get(ceremonyKey)
    if (!entry) return null
    return {
      pointerHeldCommitted: entry.pointerHeldCommitted,
      spaceHeldCommitted: entry.spaceHeldCommitted,
      committedPointerId: entry.committedPointerId,
      committedTouchId: entry.committedTouchId,
      suppressNextClick: entry.suppressNextClick,
      suppressClickUntil: entry.suppressClickUntil,
    }
  }

  return {
    getState,
    abandon,
    dispose,
    _getEntry: getEntryIfPresent,
    _acquireEntry: acquireEntry,
    _clearTransientSuppression: clearTransientSuppression,
    _armTransientClickSuppression: armTransientClickSuppression,
    _clearPointerReleaseWatch: clearPointerReleaseWatch,
    _watchPointerRelease: watchPointerRelease,
    _clearSpaceReleaseWatch: clearSpaceReleaseWatch,
    _watchSpaceRelease: watchSpaceRelease,
    _migrateEntry: migrateEntry,
  }
}

function focusControl(el: HTMLElement | null): void {
  if (!el) return
  try {
    el.focus({ preventScroll: true })
  } catch {
    el.focus()
  }
}

export function useHoldToSignCeremony(
  options: UseHoldToSignCeremonyOptions,
): HoldToSignCeremonyResult {
  const holdMs = options.holdMs !== undefined ? options.holdMs : HOLD_MS
  const abortedHoldClickMs = options.abortedHoldClickMs !== undefined
    ? options.abortedHoldClickMs
    : DEFAULT_ABORTED_HOLD_CLICK_MS
  const compatClickMs = options.compatClickMs !== undefined
    ? options.compatClickMs
    : DEFAULT_COMPAT_CLICK_MS
  const mountIdRef = useRef<number>(0)
  if (mountIdRef.current === 0) {
    mountIdRef.current = nextMountSeq
    nextMountSeq += 1
  }

  const ceremonyKey = options.ceremonyKey !== undefined
    ? options.ceremonyKey
    : `__mount:${mountIdRef.current}`
  const clockNow = options.clockNow !== undefined ? options.clockNow : defaultClockNow
  const { ready, busy, draftKey, seatEpoch, onCommit } = options

  const fallbackStoreRef = useRef<HoldToSignStore | null>(null)
  if (options.store === undefined && fallbackStoreRef.current === null) {
    fallbackStoreRef.current = createHoldToSignStore()
  }
  const activeStore = options.store !== undefined
    ? options.store
    : (fallbackStoreRef.current as HoldToSignStore)
  const storeIsExternal = options.store !== undefined

  const [holding, setHolding] = useState(false)
  const [confirming, setConfirming] = useState(false)
  const [localSending, setLocalSending] = useState(false)

  const controlRef = useRef<HTMLButtonElement | null>(null)
  const stepRef = useRef<HTMLDivElement | null>(null)
  const confirmBtnRef = useRef<HTMLButtonElement | null>(null)

  const mountedRef = useRef(true)
  const readyRef = useRef(ready)
  readyRef.current = ready
  const busyRef = useRef(busy)
  busyRef.current = busy
  const draftKeyRef = useRef(draftKey)
  draftKeyRef.current = draftKey
  const seatEpochRef = useRef(seatEpoch)
  seatEpochRef.current = seatEpoch
  const ceremonyKeyRef = useRef(ceremonyKey)
  ceremonyKeyRef.current = ceremonyKey
  const onCommitRef = useRef(onCommit)
  onCommitRef.current = onCommit
  const restoreFocusOnRefusalRef = useRef(options.restoreFocusOnRefusal)
  restoreFocusOnRefusalRef.current = options.restoreFocusOnRefusal
  const clockNowRef = useRef(clockNow)
  clockNowRef.current = clockNow
  const holdMsRef = useRef(holdMs)
  holdMsRef.current = holdMs
  const abortedHoldClickMsRef = useRef(abortedHoldClickMs)
  abortedHoldClickMsRef.current = abortedHoldClickMs
  const compatClickMsRef = useRef(compatClickMs)
  compatClickMsRef.current = compatClickMs
  const activeStoreRef = useRef(activeStore)
  activeStoreRef.current = activeStore
  const storeIsExternalRef = useRef(storeIsExternal)
  storeIsExternalRef.current = storeIsExternal

  const inFlightRef = useRef(false)
  const confirmingRef = useRef(false)
  const stepDraftKeyRef = useRef(draftKey)
  const stepSeatEpochRef = useRef(seatEpoch)
  const stepCeremonyKeyRef = useRef(ceremonyKey)
  const lastDraftKeyRef = useRef(draftKey)
  const lastSeatEpochRef = useRef(seatEpoch)
  const lastCeremonyKeyRef = useRef(ceremonyKey)
  const returnFocusRef = useRef(false)
  const returnFocusOriginRef = useRef<{
    draftKey: string
    seatEpoch: number
    ceremonyKey: string
  } | null>(null)

  const holdActiveRef = useRef(false)
  const holdTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const holdSourceRef = useRef<'pointer' | 'key' | null>(null)
  const holdStartedAtRef = useRef(0)
  const activePointerIdRef = useRef<number | null>(null)
  const activePointerTypeRef = useRef('')
  const activeTouchIdRef = useRef<number | null>(null)
  const pendingTouchIdRef = useRef<number | null>(null)
  const pendingTouchAtRef = useRef<number>(0)
  const pendingTouchPointRef = useRef<Point | null>(null)
  const detachPendingTouchRef = useRef<(() => void) | null>(null)
  const startRectRef = useRef<BoxRect | null>(null)
  const startPointRef = useRef<Point | null>(null)
  const detachHoldListenersRef = useRef<(() => void) | null>(null)

  const stepPointerDownRef = useRef(false)
  const stepPointerIdRef = useRef<number | null>(null)
  const stepPointerTypeRef = useRef('')
  const stepTouchIdRef = useRef<number | null>(null)
  const stepStartPointRef = useRef<Point | null>(null)
  const detachStepListenersRef = useRef<(() => void) | null>(null)
  const confirmSpaceDownRef = useRef(false)

  const getEntry = useCallback((): InternalEntry => {
    return activeStoreRef.current._acquireEntry(ceremonyKeyRef.current)
  }, [])

  // Bind current mounted control accessor to the store entry so remounted
  // instances immediately receive release-bounds checks from persistent watchers.
  // Under React.StrictMode double-effect invocation, recreate a disposed
  // fallback store on re-entry before binding so activeStoreRef never points
  // at a permanently disposed store.
  useEffect(() => {
    mountedRef.current = true
    if (!storeIsExternalRef.current && fallbackStoreRef.current === null) {
      fallbackStoreRef.current = createHoldToSignStore()
      activeStoreRef.current = fallbackStoreRef.current
    }
    const store = storeIsExternalRef.current
      ? activeStore
      : (fallbackStoreRef.current as HoldToSignStore)
    activeStoreRef.current = store
    const key = ceremonyKey
    const mountId = mountIdRef.current
    const entry = store._acquireEntry(key)
    entry.activeMountId = mountId
    entry.getControlEl = () => controlRef.current
    entry.getClockNow = () => clockNowRef.current()
    entry.getCompatClickMs = () => compatClickMsRef.current

    return () => {
      if (entry.activeMountId === mountId) {
        const rect = readBoxRect(controlRef.current)
        if (rect !== null) {
          entry.lastControlRect = rect
        }
        entry.getControlEl = null
        entry.activeMountId = null
      }
    }
  }, [activeStore, ceremonyKey])

  // If caller switches from fallback store to an external store, dispose fallback.
  useEffect(() => {
    if (storeIsExternal && fallbackStoreRef.current !== null) {
      fallbackStoreRef.current.dispose()
      fallbackStoreRef.current = null
    }
  }, [storeIsExternal])

  const detachStepPointerWatch = useCallback(() => {
    if (detachStepListenersRef.current !== null) {
      detachStepListenersRef.current()
      detachStepListenersRef.current = null
    }
    stepPointerDownRef.current = false
    stepPointerIdRef.current = null
    stepPointerTypeRef.current = ''
    stepTouchIdRef.current = null
    stepStartPointRef.current = null
  }, [])

  const dismissStep = useCallback((restoreFocus: boolean) => {
    detachStepPointerWatch()
    confirmSpaceDownRef.current = false
    confirmingRef.current = false
    if (mountedRef.current) {
      setConfirming(false)
    }
    if (restoreFocus && !isDocumentHidden() && readyRef.current) {
      if (controlRef.current && !controlRef.current.disabled) {
        returnFocusRef.current = false
        returnFocusOriginRef.current = null
        focusControl(controlRef.current)
      } else {
        returnFocusRef.current = true
        returnFocusOriginRef.current = {
          draftKey: draftKeyRef.current,
          seatEpoch: seatEpochRef.current,
          ceremonyKey: ceremonyKeyRef.current,
        }
      }
    } else {
      returnFocusRef.current = false
      returnFocusOriginRef.current = null
    }
  }, [detachStepPointerWatch])

  const clearPendingTouch = useCallback(() => {
    if (detachPendingTouchRef.current !== null) {
      detachPendingTouchRef.current()
      detachPendingTouchRef.current = null
    }
    pendingTouchIdRef.current = null
    pendingTouchAtRef.current = 0
    pendingTouchPointRef.current = null
  }, [])

  const armPendingTouch = useCallback((touchId: number, point: Point | null) => {
    clearPendingTouch()
    pendingTouchIdRef.current = touchId
    pendingTouchAtRef.current = clockNowRef.current()
    pendingTouchPointRef.current = point
    if (typeof window === 'undefined') return

    const onPendingTouchEnd = (ev: TouchEvent) => {
      if (pendingTouchIdRef.current === null) return
      const zeroTouches = ev.touches !== undefined && ev.touches !== null && ev.touches.length === 0
      if (
        findTouchInList(ev.changedTouches, pendingTouchIdRef.current) !== null
        || zeroTouches
        || isParameterlessTouchEvent(ev)
      ) {
        clearPendingTouch()
      }
    }
    const onPendingAbandon = () => {
      clearPendingTouch()
    }
    const onPendingBlur = (ev: Event) => {
      if (ev.target instanceof Node) return
      clearPendingTouch()
    }
    const onPendingVisibility = () => {
      if (isDocumentHidden()) {
        clearPendingTouch()
      }
    }

    window.addEventListener('touchend', onPendingTouchEnd, true)
    window.addEventListener('touchcancel', onPendingTouchEnd, true)
    window.addEventListener('contextmenu', onPendingAbandon, true)
    window.addEventListener('blur', onPendingBlur, false)
    window.addEventListener('pagehide', onPendingAbandon, false)
    if (typeof document !== 'undefined') {
      document.addEventListener('visibilitychange', onPendingVisibility, false)
    }

    detachPendingTouchRef.current = () => {
      window.removeEventListener('touchend', onPendingTouchEnd, true)
      window.removeEventListener('touchcancel', onPendingTouchEnd, true)
      window.removeEventListener('contextmenu', onPendingAbandon, true)
      window.removeEventListener('blur', onPendingBlur, false)
      window.removeEventListener('pagehide', onPendingAbandon, false)
      if (typeof document !== 'undefined') {
        document.removeEventListener('visibilitychange', onPendingVisibility, false)
      }
    }
  }, [clearPendingTouch])

  const stopHold = useCallback(() => {
    if (holdTimerRef.current !== null) {
      clearTimeout(holdTimerRef.current)
      holdTimerRef.current = null
    }
    if (detachHoldListenersRef.current !== null) {
      detachHoldListenersRef.current()
      detachHoldListenersRef.current = null
    }
    clearPendingTouch()
    holdActiveRef.current = false
    holdSourceRef.current = null
    holdStartedAtRef.current = 0
    activePointerIdRef.current = null
    activePointerTypeRef.current = ''
    activeTouchIdRef.current = null
    startRectRef.current = null
    startPointRef.current = null
    if (mountedRef.current) {
      setHolding(false)
    }
  }, [clearPendingTouch])

  const armSuppression = useCallback((wasTouch: boolean) => {
    const entry = getEntry()
    activeStoreRef.current._armTransientClickSuppression(
      entry,
      wasTouch ? 'timed' : 'raf',
      compatClickMsRef.current,
      clockNowRef.current,
    )
  }, [getEntry])

  const transferActivePointerToStore = useCallback(() => {
    if (!holdActiveRef.current || holdSourceRef.current !== 'pointer') return
    const entry = getEntry()
    const pointerId = activePointerIdRef.current
    const touchId = activeTouchIdRef.current
    const pointerType = activePointerTypeRef.current || 'mouse'
    const startRect = startRectRef.current
    const rect = readBoxRect(controlRef.current) || startRect
    activeStoreRef.current._watchPointerRelease(entry, {
      pointerId,
      touchId,
      pointerType,
      lastControlRect: rect,
      startControlRect: startRect,
    })
  }, [getEntry])

  const abortHold = useCallback(() => {
    if (!holdActiveRef.current) return
    const wasPointer = holdSourceRef.current === 'pointer'
    const wasKey = holdSourceRef.current === 'key'
    const wasTouch = activePointerTypeRef.current === 'touch'
    const elapsed = clockNowRef.current() - holdStartedAtRef.current
    const shifted = wasPointer
      && rectShifted(startRectRef.current, readBoxRect(controlRef.current))
    if (wasPointer) {
      transferActivePointerToStore()
    } else if (wasKey) {
      activeStoreRef.current._watchSpaceRelease(getEntry())
    }
    stopHold()
    if (wasPointer && (elapsed >= abortedHoldClickMsRef.current || shifted)) {
      armSuppression(wasTouch)
    }
  }, [armSuppression, getEntry, stopHold, transferActivePointerToStore])

  const executeCommit = useCallback(async () => {
    if (inFlightRef.current || busyRef.current || !readyRef.current || isDocumentHidden()) return
    const wasConfirming = confirmingRef.current
    const originDraftKey = draftKeyRef.current
    const originSeatEpoch = seatEpochRef.current
    const originCeremonyKey = ceremonyKeyRef.current
    inFlightRef.current = true
    if (mountedRef.current) {
      setLocalSending(true)
    }
    let refused = false
    try {
      const result = await onCommitRef.current()
      if (result === false) {
        refused = true
      }
    } catch {
      refused = true
      // Caller owns refusal presentation; guarantee local ceremony cleanup.
    } finally {
      inFlightRef.current = false
      if (mountedRef.current) {
        setLocalSending(false)
      }
      const activeEl = typeof document !== 'undefined' ? document.activeElement : null
      const stepEl = stepRef.current
      const focusLostOrInStep = activeEl === null
        || activeEl === document.body
        || activeEl === document.documentElement
        || (stepEl !== null && stepEl.contains(activeEl))
      const sameOrigin = draftKeyRef.current === originDraftKey
        && seatEpochRef.current === originSeatEpoch
        && ceremonyKeyRef.current === originCeremonyKey
      const restoreConfigured = restoreFocusOnRefusalRef.current !== undefined
        ? restoreFocusOnRefusalRef.current
        : wasConfirming
      const shouldRestoreFocus = mountedRef.current
        && refused
        && sameOrigin
        && readyRef.current
        && !isDocumentHidden()
        && restoreConfigured
        && focusLostOrInStep
      if (confirmingRef.current) {
        dismissStep(shouldRestoreFocus)
      } else if (shouldRestoreFocus) {
        if (controlRef.current && !controlRef.current.disabled) {
          returnFocusRef.current = false
          returnFocusOriginRef.current = null
          focusControl(controlRef.current)
        } else {
          returnFocusRef.current = true
          returnFocusOriginRef.current = {
            draftKey: originDraftKey,
            seatEpoch: originSeatEpoch,
            ceremonyKey: originCeremonyKey,
          }
        }
      } else {
        returnFocusRef.current = false
        returnFocusOriginRef.current = null
      }
    }
  }, [dismissStep])

  const handlePointerReleaseDuringHold = useCallback((
    ev: PointerLike & TouchEventLike,
    isTouchEvent: boolean,
  ) => {
    if (!holdActiveRef.current || holdSourceRef.current !== 'pointer') return
    if (isTouchEvent) {
      if (!isMatchingTouchEnd(activePointerTypeRef.current, activeTouchIdRef.current, ev, false)) {
        return
      }
    } else {
      if (activePointerIdRef.current === null && activeTouchIdRef.current !== null) {
        return
      }
      if (isMismatchedPointerType(activePointerTypeRef.current, ev)) {
        return
      }
      if (!isMatchingPointerEnd(activePointerIdRef.current, ev)) {
        return
      }
    }

    // Evaluate elapsed time, target rect shift, and pointer travel BEFORE
    // stopHold() clears start geometry and timing refs.
    const elapsed = clockNowRef.current() - holdStartedAtRef.current
    const shifted = rectShifted(startRectRef.current, readBoxRect(controlRef.current))
    const pt = readEventPoint(ev, activeTouchIdRef.current)
    const moved = pointMoved(startPointRef.current, pt)
    const wasTouch = isTouchEvent || activePointerTypeRef.current === 'touch' || isTouchLikeEvent(ev)
    const entry = getEntry()

    stopHold()

    if (shifted || moved || elapsed >= abortedHoldClickMsRef.current) {
      activeStoreRef.current._armTransientClickSuppression(
        entry,
        wasTouch ? 'timed' : 'raf',
        compatClickMsRef.current,
        clockNowRef.current,
      )
    } else {
      activeStoreRef.current._clearTransientSuppression(entry)
    }
  }, [getEntry, stopHold])

  const handlePointerCancelDuringHold = useCallback((
    ev: PointerLike & TouchEventLike,
    isTouchEvent: boolean,
  ) => {
    if (!holdActiveRef.current || holdSourceRef.current !== 'pointer') return
    if (isTouchEvent) {
      if (!isMatchingTouchEnd(activePointerTypeRef.current, activeTouchIdRef.current, ev, true)) {
        return
      }
    } else {
      if (activePointerIdRef.current === null && activeTouchIdRef.current !== null) {
        return
      }
      if (isMismatchedPointerType(activePointerTypeRef.current, ev)) {
        return
      }
      if (!isMatchingPointerEnd(activePointerIdRef.current, ev)) {
        return
      }
    }
    const wasTouch = isTouchEvent || activePointerTypeRef.current === 'touch' || isTouchLikeEvent(ev)
    stopHold()
    armSuppression(wasTouch)
  }, [armSuppression, stopHold])

  const handlePointerMoveDuringHold = useCallback((
    ev: PointerLike & TouchEventLike,
    isTouchEvent: boolean,
  ) => {
    if (!holdActiveRef.current || holdSourceRef.current !== 'pointer') return
    if (isTouchEvent) {
      if (activePointerTypeRef.current !== 'touch') return
      if (activeTouchIdRef.current !== null) {
        if (findTouchInList(ev.changedTouches, activeTouchIdRef.current) === null
            && findTouchInList(ev.touches, activeTouchIdRef.current) === null) {
          return
        }
      } else if (activePointerIdRef.current !== null) {
        return
      } else if (!isParameterlessTouchEvent(ev)) {
        return
      }
    } else {
      if (activePointerIdRef.current === null && activeTouchIdRef.current !== null) {
        return
      }
      if (isMismatchedPointerType(activePointerTypeRef.current, ev)) {
        return
      }
      if (!isMatchingPointerEnd(activePointerIdRef.current, ev)) {
        return
      }
    }

    const currentRect = readBoxRect(controlRef.current)
    const shifted = rectShifted(startRectRef.current, currentRect)
    const pt = readEventPoint(ev, activeTouchIdRef.current)
    const moved = pointMoved(startPointRef.current, pt)
    const outsideControl = currentRect !== null
      && pt !== null
      && !isPointInRect(pt, currentRect, SHIFT_TOLERANCE_PX)
    if (shifted || moved || outsideControl) {
      const wasTouch = isTouchEvent || activePointerTypeRef.current === 'touch' || isTouchLikeEvent(ev)
      transferActivePointerToStore()
      stopHold()
      armSuppression(wasTouch)
    }
  }, [armSuppression, stopHold, transferActivePointerToStore])

  const attachHoldListeners = useCallback(() => {
    if (detachHoldListenersRef.current !== null) {
      detachHoldListenersRef.current()
      detachHoldListenersRef.current = null
    }
    if (typeof window === 'undefined') return

    const onWindowPointerMove = (ev: PointerEvent) => {
      handlePointerMoveDuringHold(ev, false)
    }
    const onWindowTouchMove = (ev: TouchEvent) => {
      handlePointerMoveDuringHold(ev, true)
    }
    const onWindowPointerUp = (ev: PointerEvent) => {
      handlePointerReleaseDuringHold(ev, false)
    }
    const onWindowPointerCancel = (ev: PointerEvent) => {
      handlePointerCancelDuringHold(ev, false)
    }
    const onWindowTouchEnd = (ev: TouchEvent) => {
      handlePointerReleaseDuringHold(ev, true)
    }
    const onWindowTouchCancel = (ev: TouchEvent) => {
      handlePointerCancelDuringHold(ev, true)
    }
    const onWindowContextMenu = (ev: MouseEvent) => {
      if (!holdActiveRef.current) return
      const target = ev.target
      const onControl = controlRef.current !== null
        && target instanceof Node
        && controlRef.current.contains(target)
      const wasPointer = holdSourceRef.current === 'pointer'
      const wasKey = holdSourceRef.current === 'key'
      const wasTouch = activePointerTypeRef.current === 'touch'
      if (onControl) {
        ev.preventDefault()
        // A long press sends this menu while the finger is still down, and with
        // the menu prevented its release is still reported.
        if (wasTouch) return
        if (wasPointer) {
          transferActivePointerToStore()
          stopHold()
          armSuppression(false)
          return
        }
        if (wasKey) {
          activeStoreRef.current._watchSpaceRelease(getEntry())
          stopHold()
          return
        }
      }
      const entry = getEntry()
      stopHold()
      activeStoreRef.current._clearPointerReleaseWatch(entry)
      activeStoreRef.current._clearSpaceReleaseWatch(entry)
      activeStoreRef.current._clearTransientSuppression(entry)
    }
    const onLayoutShiftCheck = () => {
      if (!holdActiveRef.current) return
      if (rectShifted(startRectRef.current, readBoxRect(controlRef.current))) {
        const wasPointer = holdSourceRef.current === 'pointer'
        const wasKey = holdSourceRef.current === 'key'
        const wasTouch = activePointerTypeRef.current === 'touch'
        if (wasPointer) transferActivePointerToStore()
        else if (wasKey) activeStoreRef.current._watchSpaceRelease(getEntry())
        stopHold()
        if (wasPointer) armSuppression(wasTouch)
      }
    }
    const onScrollOrResize = (ev: Event) => {
      if (!holdActiveRef.current) return
      // A scroll inside something that does not hold the button cannot move it:
      // the reason box scrolls its own text back when the press takes its focus.
      if (ev.target instanceof Element && !ev.target.contains(controlRef.current)) return
      const wasPointer = holdSourceRef.current === 'pointer'
      const wasKey = holdSourceRef.current === 'key'
      const wasTouch = activePointerTypeRef.current === 'touch'
      if (wasPointer) transferActivePointerToStore()
      else if (wasKey) activeStoreRef.current._watchSpaceRelease(getEntry())
      stopHold()
      if (wasPointer) armSuppression(wasTouch)
    }
    const onWindowKeyDown = (ev: KeyboardEvent) => {
      // With Command down macOS sends no keyup for Space, and the shortcuts of
      // input methods and window managers can swallow it with any other modifier.
      if (holdSourceRef.current === 'key' && hasModifierKey(ev)) stopHold()
    }
    const onPageHideOrPopState = () => {
      if (!holdActiveRef.current) return
      const wasPointer = holdSourceRef.current === 'pointer'
      const wasTouch = activePointerTypeRef.current === 'touch'
      stopHold()
      if (wasPointer) armSuppression(wasTouch)
    }
    const onVisibilityChange = () => {
      if (isDocumentHidden()) {
        onPageHideOrPopState()
      }
    }

    window.addEventListener('pointermove', onWindowPointerMove, true)
    window.addEventListener('touchmove', onWindowTouchMove, true)
    window.addEventListener('pointerup', onWindowPointerUp, true)
    window.addEventListener('pointercancel', onWindowPointerCancel, true)
    window.addEventListener('touchend', onWindowTouchEnd, true)
    window.addEventListener('touchcancel', onWindowTouchCancel, true)
    window.addEventListener('contextmenu', onWindowContextMenu, true)
    window.addEventListener('scroll', onScrollOrResize, { capture: true, passive: true })
    window.addEventListener('resize', onScrollOrResize, { passive: true })
    // Safari gives a pressed button no focus, so no blur of the button reports
    // that the window was left.
    window.addEventListener('blur', abortHold, false)
    window.addEventListener('keydown', onWindowKeyDown, true)
    window.addEventListener('pagehide', onPageHideOrPopState, false)
    window.addEventListener('popstate', onPageHideOrPopState, false)
    document.addEventListener('visibilitychange', onVisibilityChange, false)

    const vv = window.visualViewport
    if (vv) {
      vv.addEventListener('resize', onScrollOrResize, { passive: true })
      vv.addEventListener('scroll', onScrollOrResize, { passive: true })
    }

    let ro: ResizeObserver | null = null
    if (typeof ResizeObserver === 'function' && controlRef.current) {
      ro = new ResizeObserver(onLayoutShiftCheck)
      ro.observe(controlRef.current)
    }

    let po: PerformanceObserver | null = null
    if (typeof PerformanceObserver === 'function') {
      try {
        po = new PerformanceObserver(onLayoutShiftCheck)
        po.observe({ type: 'layout-shift', buffered: false })
      } catch {
        po = null
      }
    }

    detachHoldListenersRef.current = () => {
      window.removeEventListener('pointermove', onWindowPointerMove, true)
      window.removeEventListener('touchmove', onWindowTouchMove, true)
      window.removeEventListener('pointerup', onWindowPointerUp, true)
      window.removeEventListener('pointercancel', onWindowPointerCancel, true)
      window.removeEventListener('touchend', onWindowTouchEnd, true)
      window.removeEventListener('touchcancel', onWindowTouchCancel, true)
      window.removeEventListener('contextmenu', onWindowContextMenu, true)
      window.removeEventListener('scroll', onScrollOrResize, { capture: true })
      window.removeEventListener('resize', onScrollOrResize, false)
      window.removeEventListener('blur', abortHold, false)
      window.removeEventListener('keydown', onWindowKeyDown, true)
      window.removeEventListener('pagehide', onPageHideOrPopState, false)
      window.removeEventListener('popstate', onPageHideOrPopState, false)
      document.removeEventListener('visibilitychange', onVisibilityChange, false)
      if (vv) {
        vv.removeEventListener('resize', onScrollOrResize)
        vv.removeEventListener('scroll', onScrollOrResize)
      }
      if (ro !== null) ro.disconnect()
      if (po !== null) po.disconnect()
    }
  }, [
    abortHold,
    armSuppression,
    getEntry,
    handlePointerCancelDuringHold,
    handlePointerMoveDuringHold,
    handlePointerReleaseDuringHold,
    stopHold,
    transferActivePointerToStore,
  ])

  const onHoldComplete = useCallback(() => {
    if (
      !readyRef.current
      || inFlightRef.current
      || busyRef.current
      || confirmingRef.current
      || isDocumentHidden()
    ) {
      stopHold()
      return
    }
    const wasPointer = holdSourceRef.current === 'pointer'
    const wasKey = holdSourceRef.current === 'key'
    const wasTouch = activePointerTypeRef.current === 'touch'
    if (rectShifted(startRectRef.current, readBoxRect(controlRef.current))) {
      if (wasPointer) {
        transferActivePointerToStore()
      } else if (wasKey) {
        activeStoreRef.current._watchSpaceRelease(getEntry())
      }
      stopHold()
      if (wasPointer) {
        armSuppression(wasTouch)
      }
      return
    }

    if (wasPointer) {
      transferActivePointerToStore()
    } else if (wasKey) {
      activeStoreRef.current._watchSpaceRelease(getEntry())
    }
    stopHold()
    void executeCommit()
  }, [armSuppression, executeCommit, getEntry, stopHold, transferActivePointerToStore])

  const completeHold = useCallback(() => {
    if (
      !isDocumentHidden()
      && (
        !readyRef.current
        || inFlightRef.current
        || busyRef.current
        || confirmingRef.current
      )
    ) {
      abortHold()
      return
    }
    onHoldComplete()
  }, [abortHold, onHoldComplete])

  const startHold = useCallback((
    source: 'pointer' | 'key',
    pointerType: string,
    pointerId: number | null,
    touchId: number | null,
    point: Point | null,
  ) => {
    if (
      !readyRef.current
      || inFlightRef.current
      || busyRef.current
      || confirmingRef.current
      || holdActiveRef.current
      || isDocumentHidden()
    ) {
      return
    }
    const now = clockNowRef.current()
    let resolvedTouchId = touchId
    if (
      resolvedTouchId === null
      && pointerType === 'touch'
      && pendingTouchIdRef.current !== null
    ) {
      const age = now - pendingTouchAtRef.current
      const samePoint = pendingTouchPointRef.current === null
        || point === null
        || !pointMoved(pendingTouchPointRef.current, point)
      if (age >= 0 && age <= 32 && samePoint) {
        resolvedTouchId = pendingTouchIdRef.current
      }
    }
    clearPendingTouch()

    const entry = getEntry()
    activeStoreRef.current._clearPointerReleaseWatch(entry)
    activeStoreRef.current._clearSpaceReleaseWatch(entry)
    activeStoreRef.current._clearTransientSuppression(entry)

    holdActiveRef.current = true
    holdSourceRef.current = source
    holdStartedAtRef.current = now
    activePointerIdRef.current = pointerId
    activePointerTypeRef.current = pointerType
    activeTouchIdRef.current = resolvedTouchId
    startRectRef.current = readBoxRect(controlRef.current)
    startPointRef.current = point
    if (mountedRef.current) {
      setHolding(true)
    }
    attachHoldListeners()
    if (holdMsRef.current === FREEZE_HOLD_MS) {
      holdTimerRef.current = setTimeout(completeHold, FREEZE_HOLD_MS)
    } else {
      holdTimerRef.current = setTimeout(completeHold, HOLD_MS)
    }
  }, [attachHoldListeners, clearPendingTouch, completeHold, getEntry])

  const openStep = useCallback(() => {
    if (
      !readyRef.current
      || inFlightRef.current
      || busyRef.current
      || confirmingRef.current
      || isDocumentHidden()
    ) {
      return
    }
    if (holdActiveRef.current) {
      if (holdSourceRef.current === 'pointer') {
        transferActivePointerToStore()
      } else if (holdSourceRef.current === 'key') {
        activeStoreRef.current._watchSpaceRelease(getEntry())
      }
      stopHold()
    }
    stepDraftKeyRef.current = draftKeyRef.current
    stepSeatEpochRef.current = seatEpochRef.current
    stepCeremonyKeyRef.current = ceremonyKeyRef.current
    confirmingRef.current = true
    if (mountedRef.current) {
      setConfirming(true)
    }
  }, [getEntry, stopHold, transferActivePointerToStore])

  // Unmount cleanup:
  // - If a pointer hold is active on unmount (F1b), transfer release tracking
  //   to the external store so lifting after remount suppresses trailing clicks.
  // - If using an internal fallback store, deterministically dispose it so ZERO
  //   window listeners or rAF handles ever leak, and recreate + re-bind on
  //   React.StrictMode double-effect re-entry.
  useEffect(() => {
    mountedRef.current = true
    if (!storeIsExternalRef.current && fallbackStoreRef.current === null) {
      fallbackStoreRef.current = createHoldToSignStore()
      activeStoreRef.current = fallbackStoreRef.current
      const entry = fallbackStoreRef.current._acquireEntry(ceremonyKeyRef.current)
      entry.activeMountId = mountIdRef.current
      entry.getControlEl = () => controlRef.current
      entry.getClockNow = () => clockNowRef.current()
      entry.getCompatClickMs = () => compatClickMsRef.current
    }
    return () => {
      mountedRef.current = false
      if (holdActiveRef.current && storeIsExternalRef.current) {
        const wasPointer = holdSourceRef.current === 'pointer'
        const wasKey = holdSourceRef.current === 'key'
        const elapsed = clockNowRef.current() - holdStartedAtRef.current
        if (wasPointer) {
          transferActivePointerToStore()
        } else if (wasKey) {
          activeStoreRef.current._watchSpaceRelease(getEntry())
        } else if (elapsed >= abortedHoldClickMsRef.current) {
          transferActivePointerToStore()
        }
      }
      stopHold()
      detachStepPointerWatch()
      if (!storeIsExternalRef.current && fallbackStoreRef.current !== null) {
        fallbackStoreRef.current.dispose()
        fallbackStoreRef.current = null
      }
    }
  }, [detachStepPointerWatch, getEntry, stopHold, transferActivePointerToStore])

  // Global navigation/visibility/interaction listeners while `.confirmstep` is open.
  // Every dismissal guard gates strictly on instance `inFlightRef.current`.
  useEffect(() => {
    if (!confirming || typeof window === 'undefined') return
    const dismissIfPreFlight = () => {
      if (confirmingRef.current && !inFlightRef.current) {
        dismissStep(false)
      }
    }
    const onWindowContextMenu = () => {
      detachStepPointerWatch()
      confirmSpaceDownRef.current = false
      dismissIfPreFlight()
    }
    const onWindowPointerDown = (ev: PointerEvent) => {
      if (!confirmingRef.current || inFlightRef.current) return
      const target = ev.target
      const stepEl = stepRef.current
      if (stepEl && target instanceof Node && stepEl.contains(target)) {
        return
      }
      dismissStep(false)
    }
    const onWindowBlur = (ev: Event) => {
      if (ev.target instanceof Node) return
      dismissIfPreFlight()
    }
    const onWindowKeyDown = (ev: KeyboardEvent) => {
      if (ev.key !== 'Escape') return
      if (confirmingRef.current && !inFlightRef.current) {
        ev.preventDefault()
        ev.stopPropagation()
        dismissStep(true)
      }
    }
    const onVisibility = () => {
      if (isDocumentHidden()) {
        dismissIfPreFlight()
      }
    }
    window.addEventListener('contextmenu', onWindowContextMenu, true)
    window.addEventListener('pointerdown', onWindowPointerDown, true)
    window.addEventListener('blur', onWindowBlur, true)
    window.addEventListener('keydown', onWindowKeyDown, true)
    window.addEventListener('pagehide', dismissIfPreFlight, false)
    window.addEventListener('popstate', dismissIfPreFlight, false)
    document.addEventListener('visibilitychange', onVisibility, false)
    return () => {
      window.removeEventListener('contextmenu', onWindowContextMenu, true)
      window.removeEventListener('pointerdown', onWindowPointerDown, true)
      window.removeEventListener('blur', onWindowBlur, true)
      window.removeEventListener('keydown', onWindowKeyDown, true)
      window.removeEventListener('pagehide', dismissIfPreFlight, false)
      window.removeEventListener('popstate', dismissIfPreFlight, false)
      document.removeEventListener('visibilitychange', onVisibility, false)
    }
  }, [confirming, detachStepPointerWatch, dismissStep])

  // Close `.confirmstep` immediately on `!ready`, peer `busy`, `draftKey` change,
  // or `seatEpoch` change — ALWAYS gated strictly on instance `inFlightRef.current`.
  // Preserves store-level click suppression and release watchers across `seatEpoch`
  // changes (F1c).
  useEffect(() => {
    if (!ready) {
      returnFocusRef.current = false
      returnFocusOriginRef.current = null
      if (holdActiveRef.current) {
        abortHold()
      }
      if (confirmingRef.current && !inFlightRef.current) {
        dismissStep(false)
      }
    }
  }, [ready, abortHold, dismissStep])

  useEffect(() => {
    if (busy) {
      if (holdActiveRef.current) {
        abortHold()
      }
      if (confirmingRef.current && !inFlightRef.current) {
        dismissStep(false)
      }
    }
  }, [busy, abortHold, dismissStep])

  useEffect(() => {
    if (lastDraftKeyRef.current !== draftKey) {
      lastDraftKeyRef.current = draftKey
      returnFocusRef.current = false
      returnFocusOriginRef.current = null
      if (holdActiveRef.current) {
        abortHold()
      }
      if (confirmingRef.current && !inFlightRef.current) {
        dismissStep(false)
      }
    }
  }, [draftKey, abortHold, dismissStep])

  useEffect(() => {
    if (lastSeatEpochRef.current !== seatEpoch) {
      lastSeatEpochRef.current = seatEpoch
      returnFocusRef.current = false
      returnFocusOriginRef.current = null
      if (holdActiveRef.current) {
        abortHold()
      }
      if (confirmingRef.current && !inFlightRef.current) {
        dismissStep(false)
      }
    }
  }, [seatEpoch, abortHold, dismissStep])

  useEffect(() => {
    if (lastCeremonyKeyRef.current !== ceremonyKey) {
      const prevKey = lastCeremonyKeyRef.current
      lastCeremonyKeyRef.current = ceremonyKey
      returnFocusRef.current = false
      returnFocusOriginRef.current = null
      activeStoreRef.current._migrateEntry(
        prevKey,
        ceremonyKey,
        clockNowRef.current,
        compatClickMsRef.current,
      )
      if (holdActiveRef.current) {
        abortHold()
      }
      if (confirmingRef.current && !inFlightRef.current) {
        dismissStep(false)
      }
    }
  }, [ceremonyKey, abortHold, dismissStep])

  // Focus moves to the `.confirmstep` container itself (never directly onto
  // Confirm) so a second Enter immediately after opening commits nothing.
  useEffect(() => {
    if (confirming) {
      focusControl(stepRef.current)
    }
  }, [confirming])

  // Deferred focus return if control was temporarily disabled when dismissed.
  // Clears immediately whenever `!ready`, document is hidden, or seat/draft/ceremony
  // origin changed so focus never jumps unexpectedly later.
  useEffect(() => {
    if (!busy && !localSending && !ready) {
      returnFocusRef.current = false
      returnFocusOriginRef.current = null
    }
  }, [busy, localSending, ready])

  useEffect(() => {
    if (!returnFocusRef.current || confirming || busy || localSending || !ready) return
    const origin = returnFocusOriginRef.current
    returnFocusRef.current = false
    returnFocusOriginRef.current = null
    if (isDocumentHidden()) return
    if (
      origin !== null
      && (
        origin.draftKey !== draftKey
        || origin.seatEpoch !== seatEpoch
        || origin.ceremonyKey !== ceremonyKey
      )
    ) {
      return
    }
    const at = document.activeElement
    if (
      at
      && at !== document.body
      && at !== document.documentElement
      && at !== controlRef.current
    ) {
      return
    }
    focusControl(controlRef.current)
  }, [busy, ceremonyKey, confirming, draftKey, localSending, ready, seatEpoch])

  const attachStepPointerWatch = useCallback(() => {
    if (detachStepListenersRef.current !== null) {
      detachStepListenersRef.current()
      detachStepListenersRef.current = null
    }
    if (typeof window === 'undefined') return

    const onStepPointerEnd = (
      ev: PointerLike & TouchEventLike,
      isTouchEvent: boolean,
      isCancel: boolean,
    ) => {
      if (!stepPointerDownRef.current) return
      if (isTouchEvent) {
        if (!isMatchingTouchEnd(stepPointerTypeRef.current, stepTouchIdRef.current, ev, isCancel)) {
          return
        }
      } else {
        if (stepPointerIdRef.current === null && stepTouchIdRef.current !== null) {
          return
        }
        if (isMismatchedPointerType(stepPointerTypeRef.current, ev)) {
          return
        }
        if (!isMatchingPointerEnd(stepPointerIdRef.current, ev)) {
          return
        }
      }

      const trackedTouchId = stepTouchIdRef.current
      detachStepPointerWatch()

      if (isCancel) {
        if (confirmingRef.current && !inFlightRef.current) {
          dismissStep(false)
        }
        return
      }

      if (!isPointerOnControl(stepRef.current, ev, 0, trackedTouchId)) {
        if (confirmingRef.current && !inFlightRef.current) {
          dismissStep(false)
        }
      }
    }

    const onWinPointerUp = (ev: PointerEvent) => onStepPointerEnd(ev, false, false)
    const onWinPointerCancel = (ev: PointerEvent) => onStepPointerEnd(ev, false, true)
    const onWinTouchEnd = (ev: TouchEvent) => onStepPointerEnd(ev, true, false)
    const onWinTouchCancel = (ev: TouchEvent) => onStepPointerEnd(ev, true, true)
    const onWinContextMenu = () => {
      detachStepPointerWatch()
      confirmSpaceDownRef.current = false
      if (confirmingRef.current && !inFlightRef.current) {
        dismissStep(false)
      }
    }

    window.addEventListener('pointerup', onWinPointerUp, true)
    window.addEventListener('pointercancel', onWinPointerCancel, true)
    window.addEventListener('touchend', onWinTouchEnd, true)
    window.addEventListener('touchcancel', onWinTouchCancel, true)
    window.addEventListener('contextmenu', onWinContextMenu, true)

    detachStepListenersRef.current = () => {
      window.removeEventListener('pointerup', onWinPointerUp, true)
      window.removeEventListener('pointercancel', onWinPointerCancel, true)
      window.removeEventListener('touchend', onWinTouchEnd, true)
      window.removeEventListener('touchcancel', onWinTouchCancel, true)
      window.removeEventListener('contextmenu', onWinContextMenu, true)
    }
  }, [detachStepPointerWatch, dismissStep])

  const staleConfirm = confirming
    && (
      draftKey !== stepDraftKeyRef.current
      || seatEpoch !== stepSeatEpochRef.current
      || ceremonyKey !== stepCeremonyKeyRef.current
    )

  const confirmCommit = useCallback(() => {
    if (
      !readyRef.current
      || busyRef.current
      || inFlightRef.current
      || !confirmingRef.current
      || isDocumentHidden()
      || draftKeyRef.current !== stepDraftKeyRef.current
      || seatEpochRef.current !== stepSeatEpochRef.current
      || ceremonyKeyRef.current !== stepCeremonyKeyRef.current
    ) {
      return
    }
    detachStepPointerWatch()
    confirmSpaceDownRef.current = false
    void executeCommit()
  }, [detachStepPointerWatch, executeCommit])

  const holdButtonProps: HoldToSignCeremonyResult['holdButtonProps'] = {
    ref: controlRef,
    disabled: !ready || busy || localSending,
    onPointerDown: (ev) => {
      if (hasModifierKey(ev) || isNonPrimaryPointerDown(ev)) return
      const pointerId = typeof ev.pointerId === 'number' ? ev.pointerId : null
      const pointerType = ev.pointerType || 'mouse'
      const pt = readPoint(ev)

      // Handle `touchstart`-before-`pointerdown` adoption without restarting.
      if (holdActiveRef.current && holdSourceRef.current === 'pointer') {
        if (
          activePointerIdRef.current === null
          && activeTouchIdRef.current !== null
          && (ev.pointerType === 'touch' || !ev.pointerType)
        ) {
          activePointerIdRef.current = pointerId
          activePointerTypeRef.current = 'touch'
          if (startPointRef.current === null && pt !== null) {
            startPointRef.current = pt
          }
        }
        return
      }

      startHold('pointer', pointerType, pointerId, null, pt)
    },
    onPointerMove: (ev) => {
      handlePointerMoveDuringHold(ev, false)
    },
    onPointerUp: (ev) => {
      handlePointerReleaseDuringHold(ev, false)
    },
    onPointerCancel: (ev) => {
      handlePointerCancelDuringHold(ev, false)
    },
    onPointerLeave: (ev) => {
      if (!holdActiveRef.current || holdSourceRef.current !== 'pointer') return
      if (activePointerIdRef.current === null && activeTouchIdRef.current !== null) return
      if (isMismatchedPointerType(activePointerTypeRef.current, ev)) return
      if (!isMatchingPointerEnd(activePointerIdRef.current, ev)) return
      const wasTouch = activePointerTypeRef.current === 'touch'
      transferActivePointerToStore()
      stopHold()
      armSuppression(wasTouch)
    },
    onTouchStart: (ev) => {
      if (hasModifierKey(ev)) return
      const changed = ev.changedTouches
      const touch = changed && changed.length > 0 ? changed[0] : null
      const touchId = touch !== null && touch !== undefined && typeof touch.identifier === 'number'
        ? touch.identifier
        : null
      if (touchId === null) return
      const touchPt = readPoint(touch)

      // Handle `pointerdown`-before-`touchstart` adoption without resetting.
      // Reject close secondary-finger hijack while allowing W3C-order
      // late-bind when any other active touch (e.g. a resting bezel thumb) is
      // far off-control and away from `startPointRef.current`.
      if (holdActiveRef.current && holdSourceRef.current === 'pointer') {
        if (
          activeTouchIdRef.current === null
          && activePointerTypeRef.current === 'touch'
          && !pointMoved(startPointRef.current, touchPt)
          && canLateBindTouchStart(ev, touchId, startPointRef.current, controlRef.current)
        ) {
          activeTouchIdRef.current = touchId
          if (startPointRef.current === null) {
            startPointRef.current = touchPt
          }
        }
        return
      }

      const canStartNow = readyRef.current
        && !inFlightRef.current
        && !busyRef.current
        && !confirmingRef.current
        && !isDocumentHidden()
      if (!canStartNow) {
        if (pendingTouchIdRef.current === null && !(ev.touches && ev.touches.length > 1)) {
          armPendingTouch(touchId, touchPt)
        }
        return
      }

      startHold('pointer', 'touch', null, touchId, touchPt)
    },
    onTouchMove: (ev) => {
      handlePointerMoveDuringHold(ev, true)
    },
    onTouchEnd: (ev) => {
      if (!holdActiveRef.current && pendingTouchIdRef.current !== null) {
        clearPendingTouch()
      }
      handlePointerReleaseDuringHold(ev, true)
    },
    onTouchCancel: (ev) => {
      if (!holdActiveRef.current && pendingTouchIdRef.current !== null) {
        clearPendingTouch()
      }
      handlePointerCancelDuringHold(ev, true)
    },
    onKeyDown: (ev) => {
      if (ev.key === 'Tab') {
        confirmSpaceDownRef.current = false
        return
      }
      if (isEnterKey(ev)) {
        ev.preventDefault()
        if (ev.repeat || hasModifierKey(ev)) return
        if (
          !readyRef.current
          || busyRef.current
          || inFlightRef.current
          || confirmingRef.current
          || isDocumentHidden()
        ) {
          return
        }
        if (holdActiveRef.current) {
          if (holdSourceRef.current === 'pointer') {
            transferActivePointerToStore()
          } else if (holdSourceRef.current === 'key') {
            activeStoreRef.current._watchSpaceRelease(getEntry())
          }
          stopHold()
        }
        activeStoreRef.current._clearTransientSuppression(getEntry())
        openStep()
        return
      }
      if (isSpaceKey(ev)) {
        ev.preventDefault()
        if (ev.repeat || hasModifierKey(ev)) return
        startHold('key', 'keyboard', null, null, null)
      }
    },
    onKeyUp: (ev) => {
      if (isEnterKey(ev) && hasModifierKey(ev)) ev.preventDefault()
      if (!isSpaceKey(ev)) return
      ev.preventDefault()
      if (holdActiveRef.current && holdSourceRef.current === 'key') {
        stopHold()
      } else {
        // The hold of this press is already over, so its click opens nothing.
        armSuppression(false)
      }
    },
    onBlur: () => {
      clearPendingTouch()
      if (!holdActiveRef.current) return
      const wasPointer = holdSourceRef.current === 'pointer'
      const wasKey = holdSourceRef.current === 'key'
      const wasTouch = activePointerTypeRef.current === 'touch'
      const elapsed = clockNowRef.current() - holdStartedAtRef.current
      const shifted = wasPointer
        && rectShifted(startRectRef.current, readBoxRect(controlRef.current))
      if (wasPointer) {
        transferActivePointerToStore()
      } else if (wasKey) {
        activeStoreRef.current._watchSpaceRelease(getEntry())
      }
      stopHold()
      if (wasPointer && (elapsed >= abortedHoldClickMsRef.current || shifted)) {
        armSuppression(wasTouch)
      }
    },
    onClick: (ev) => {
      if (hasModifierKey(ev)) {
        ev.preventDefault()
        return
      }
      if (
        !readyRef.current
        || busyRef.current
        || inFlightRef.current
        || confirmingRef.current
        || isDocumentHidden()
      ) {
        return
      }
      const entry = getEntry()
      if (entry.pointerHeldCommitted || entry.spaceHeldCommitted) {
        ev.preventDefault()
        return
      }
      if (entry.suppressNextClick) {
        if (entry.suppressMode === 'timed') {
          const now = clockNowRef.current()
          if (now <= entry.suppressClickUntil) {
            ev.preventDefault()
            activeStoreRef.current._clearTransientSuppression(entry)
            return
          }
          activeStoreRef.current._clearTransientSuppression(entry)
        } else {
          ev.preventDefault()
          activeStoreRef.current._clearTransientSuppression(entry)
          return
        }
      }
      if (holdActiveRef.current) {
        if (holdSourceRef.current === 'pointer') {
          transferActivePointerToStore()
        } else if (holdSourceRef.current === 'key') {
          activeStoreRef.current._watchSpaceRelease(getEntry())
        }
        stopHold()
      }
      openStep()
    },
  }

  const confirmStepProps: HoldToSignCeremonyResult['confirmStepProps'] = {
    ref: stepRef,
    tabIndex: -1,
    onPointerDown: (ev) => {
      if (hasModifierKey(ev) || isNonPrimaryPointerDown(ev)) return
      const pointerId = typeof ev.pointerId === 'number' ? ev.pointerId : null
      const pointerType = ev.pointerType || 'mouse'
      const pt = readPoint(ev)
      if (stepPointerDownRef.current) {
        if (
          stepPointerIdRef.current === null
          && stepTouchIdRef.current !== null
          && (ev.pointerType === 'touch' || !ev.pointerType)
        ) {
          stepPointerIdRef.current = pointerId
          stepPointerTypeRef.current = 'touch'
          if (stepStartPointRef.current === null && pt !== null) {
            stepStartPointRef.current = pt
          }
        }
        return
      }
      stepPointerDownRef.current = true
      stepPointerIdRef.current = pointerId
      stepPointerTypeRef.current = pointerType
      stepStartPointRef.current = pt
      attachStepPointerWatch()
    },
    onTouchStart: (ev) => {
      if (hasModifierKey(ev)) return
      const changed = ev.changedTouches
      const touch = changed && changed.length > 0 ? changed[0] : null
      const touchId = touch !== null && touch !== undefined && typeof touch.identifier === 'number'
        ? touch.identifier
        : null
      if (touchId === null) return
      const touchPt = readPoint(touch)
      if (stepPointerDownRef.current) {
        if (
          stepTouchIdRef.current === null
          && stepPointerTypeRef.current === 'touch'
          && !pointMoved(stepStartPointRef.current, touchPt)
          && canLateBindTouchStart(ev, touchId, stepStartPointRef.current, stepRef.current)
        ) {
          stepTouchIdRef.current = touchId
          if (stepStartPointRef.current === null) {
            stepStartPointRef.current = touchPt
          }
        }
        return
      }
      stepPointerDownRef.current = true
      stepTouchIdRef.current = touchId
      stepPointerTypeRef.current = 'touch'
      stepStartPointRef.current = touchPt
      attachStepPointerWatch()
    },
    onBlur: (ev) => {
      const next = ev.relatedTarget
      if (next !== confirmBtnRef.current) {
        confirmSpaceDownRef.current = false
      }
      if (next instanceof Node && stepRef.current && stepRef.current.contains(next)) {
        return
      }
      if (next === null && stepPointerDownRef.current) {
        return
      }
      if (confirmingRef.current && !inFlightRef.current) {
        dismissStep(false)
      }
    },
    onContextMenu: () => {
      detachStepPointerWatch()
      confirmSpaceDownRef.current = false
      if (confirmingRef.current && !inFlightRef.current) {
        dismissStep(false)
      }
    },
    onKeyDown: (ev) => {
      if (ev.key === 'Escape') {
        ev.preventDefault()
        ev.stopPropagation()
        if (!inFlightRef.current) {
          dismissStep(true)
        }
      }
    },
  }

  const confirmButtonProps: HoldToSignCeremonyResult['confirmButtonProps'] = {
    ref: confirmBtnRef,
    disabled: !ready || busy || localSending || staleConfirm,
    onClick: (ev) => {
      ev.preventDefault()
      if (hasModifierKey(ev)) return
      confirmCommit()
    },
    onKeyDown: (ev) => {
      if (ev.key === 'Tab') {
        confirmSpaceDownRef.current = false
        return
      }
      if (isEnterKey(ev)) {
        ev.preventDefault()
        if (ev.repeat || hasModifierKey(ev)) return
        confirmCommit()
        return
      }
      if (isSpaceKey(ev)) {
        ev.preventDefault()
        if (ev.repeat || hasModifierKey(ev)) return
        confirmSpaceDownRef.current = true
      }
    },
    onKeyUp: (ev) => {
      if (hasModifierKey(ev)) {
        if (isSpaceKey(ev)) {
          ev.preventDefault()
          confirmSpaceDownRef.current = false
        } else if (isEnterKey(ev)) {
          ev.preventDefault()
        }
        return
      }
      if (isSpaceKey(ev)) {
        ev.preventDefault()
        if (!confirmSpaceDownRef.current) return
        confirmSpaceDownRef.current = false
        confirmCommit()
      }
    },
  }

  const cancelButtonProps: HoldToSignCeremonyResult['cancelButtonProps'] = {
    disabled: localSending,
    onClick: (ev) => {
      ev.preventDefault()
      if (!inFlightRef.current) {
        dismissStep(true)
      }
    },
  }

  return {
    holding,
    confirming,
    localSending,
    staleConfirm,
    controlRef,
    stepRef,
    confirmBtnRef,
    holdButtonProps,
    confirmStepProps,
    confirmButtonProps,
    cancelButtonProps,
    dismissStep,
    abortHold,
  }
}
