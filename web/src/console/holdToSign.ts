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
  readonly committedPointerId: number | null
  readonly committedTouchId: number | null
  readonly suppressNextClick: boolean
  readonly suppressClickUntil: number
}

type InternalEntry = {
  pointerHeldCommitted: boolean
  committedPointerId: number | null
  committedTouchId: number | null
  committedPointerType: string
  detachPointerRelease: (() => void) | null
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
  onCommit: () => Promise<void> | void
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
    onContextMenu: (ev: ReactMouseEvent<HTMLButtonElement>) => void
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

function makeEmptyEntry(): InternalEntry {
  return {
    pointerHeldCommitted: false,
    committedPointerId: null,
    committedTouchId: null,
    committedPointerType: '',
    detachPointerRelease: null,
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
    ) => {
      if (!entry.pointerHeldCommitted) return

      if (isTouchEvent) {
        if (entry.committedTouchId !== null) {
          if (findTouchInList(ev.changedTouches, entry.committedTouchId) === null) {
            return
          }
        } else if (entry.committedPointerId !== null) {
          return
        } else if (entry.committedPointerType !== 'touch' && !isParameterlessTouchEvent(ev)) {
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
      let onControl = false
      if (controlEl !== null && controlEl.isConnected) {
        if (
          isPointerOnControl(controlEl, ev, 0, trackedTouchId)
          || (startRect !== null && pt !== null && isPointInRect(pt, startRect, 0))
        ) {
          onControl = true
        } else {
          const target = ev.target !== undefined ? ev.target : null
          if (!(target instanceof Node) && readBoxRect(controlEl) === null) {
            onControl = true
          }
        }
      } else {
        if (pt !== null && (savedRect !== null || startRect !== null)) {
          onControl = (savedRect !== null && isPointInRect(pt, savedRect, RETARGET_FUZZ_PX))
            || (startRect !== null && isPointInRect(pt, startRect, 0))
        } else {
          const target = ev.target !== undefined ? ev.target : null
          const isOtherLiveElement =
            target instanceof Node
            && target !== document
            && target !== document.documentElement
            && target !== document.body
            && target.isConnected
          onControl = !isOtherLiveElement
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

    const onWindowPointerEnd = (ev: PointerEvent) => {
      resolveRelease(ev, false)
    }
    const onWindowTouchEnd = (ev: TouchEvent) => {
      resolveRelease(ev, true)
    }
    const onWindowAbandon = () => {
      clearPointerReleaseWatch(entry)
      clearTransientSuppression(entry)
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

    window.addEventListener('pointerup', onWindowPointerEnd, true)
    window.addEventListener('pointercancel', onWindowPointerEnd, true)
    window.addEventListener('touchend', onWindowTouchEnd, true)
    window.addEventListener('touchcancel', onWindowTouchEnd, true)
    window.addEventListener('blur', onWindowBlur, false)
    window.addEventListener('pagehide', onWindowAbandon, false)
    window.addEventListener('popstate', onWindowAbandon, false)
    if (typeof document !== 'undefined') {
      document.addEventListener('visibilitychange', onVisibilityChange, false)
    }

    entry.detachPointerRelease = () => {
      window.removeEventListener('pointerup', onWindowPointerEnd, true)
      window.removeEventListener('pointercancel', onWindowPointerEnd, true)
      window.removeEventListener('touchend', onWindowTouchEnd, true)
      window.removeEventListener('touchcancel', onWindowTouchEnd, true)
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

    if (!hasWatch && !hasActiveSuppression) {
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

  function dispose(): void {
    disposed = true
    for (const entry of map.values()) {
      clearPointerReleaseWatch(entry)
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
      committedPointerId: entry.committedPointerId,
      committedTouchId: entry.committedTouchId,
      suppressNextClick: entry.suppressNextClick,
      suppressClickUntil: entry.suppressClickUntil,
    }
  }

  return {
    getState,
    dispose,
    _getEntry: getEntryIfPresent,
    _acquireEntry: acquireEntry,
    _clearTransientSuppression: clearTransientSuppression,
    _armTransientClickSuppression: armTransientClickSuppression,
    _clearPointerReleaseWatch: clearPointerReleaseWatch,
    _watchPointerRelease: watchPointerRelease,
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

  const holdActiveRef = useRef(false)
  const holdTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const holdSourceRef = useRef<'pointer' | 'key' | null>(null)
  const holdStartedAtRef = useRef(0)
  const activePointerIdRef = useRef<number | null>(null)
  const activePointerTypeRef = useRef('')
  const activeTouchIdRef = useRef<number | null>(null)
  const pendingTouchIdRef = useRef<number | null>(null)
  const startRectRef = useRef<BoxRect | null>(null)
  const startPointRef = useRef<Point | null>(null)
  const detachHoldListenersRef = useRef<(() => void) | null>(null)

  const stepPointerDownRef = useRef(false)
  const stepPointerIdRef = useRef<number | null>(null)
  const stepPointerTypeRef = useRef('')
  const stepTouchIdRef = useRef<number | null>(null)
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
  }, [])

  const dismissStep = useCallback((restoreFocus: boolean) => {
    detachStepPointerWatch()
    confirmSpaceDownRef.current = false
    confirmingRef.current = false
    if (mountedRef.current) {
      setConfirming(false)
    }
    if (restoreFocus) {
      if (controlRef.current && !controlRef.current.disabled) {
        returnFocusRef.current = false
        focusControl(controlRef.current)
      } else {
        returnFocusRef.current = true
      }
    } else {
      returnFocusRef.current = false
    }
  }, [detachStepPointerWatch])

  const stopHold = useCallback(() => {
    if (holdTimerRef.current !== null) {
      clearTimeout(holdTimerRef.current)
      holdTimerRef.current = null
    }
    if (detachHoldListenersRef.current !== null) {
      detachHoldListenersRef.current()
      detachHoldListenersRef.current = null
    }
    holdActiveRef.current = false
    holdSourceRef.current = null
    holdStartedAtRef.current = 0
    activePointerIdRef.current = null
    activePointerTypeRef.current = ''
    activeTouchIdRef.current = null
    pendingTouchIdRef.current = null
    startRectRef.current = null
    startPointRef.current = null
    if (mountedRef.current) {
      setHolding(false)
    }
  }, [])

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
    const wasTouch = activePointerTypeRef.current === 'touch'
    const elapsed = clockNowRef.current() - holdStartedAtRef.current
    const shifted = wasPointer
      && rectShifted(startRectRef.current, readBoxRect(controlRef.current))
    if (wasPointer) {
      transferActivePointerToStore()
    }
    stopHold()
    if (wasPointer && (elapsed >= abortedHoldClickMsRef.current || shifted)) {
      armSuppression(wasTouch)
    }
  }, [armSuppression, stopHold, transferActivePointerToStore])

  const executeCommit = useCallback(async () => {
    if (inFlightRef.current || busyRef.current || !readyRef.current) return
    inFlightRef.current = true
    if (mountedRef.current) {
      setLocalSending(true)
    }
    try {
      await onCommitRef.current()
    } catch {
      // Caller owns refusal presentation; guarantee local ceremony cleanup.
    } finally {
      inFlightRef.current = false
      if (mountedRef.current) {
        setLocalSending(false)
      }
      if (confirmingRef.current) {
        dismissStep(false)
      }
    }
  }, [dismissStep])

  const handlePointerReleaseDuringHold = useCallback((
    ev: PointerLike & TouchEventLike,
    isTouchEvent: boolean,
  ) => {
    if (!holdActiveRef.current || holdSourceRef.current !== 'pointer') return
    if (isTouchEvent) {
      if (activeTouchIdRef.current !== null) {
        if (findTouchInList(ev.changedTouches, activeTouchIdRef.current) === null) {
          return
        }
      } else if (activePointerIdRef.current !== null) {
        return
      } else if (activePointerTypeRef.current !== 'touch') {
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
      if (activeTouchIdRef.current !== null) {
        if (findTouchInList(ev.changedTouches, activeTouchIdRef.current) === null) {
          return
        }
      } else if (activePointerIdRef.current !== null) {
        return
      } else if (activePointerTypeRef.current !== 'touch' && !isParameterlessTouchEvent(ev)) {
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
      if (activeTouchIdRef.current !== null) {
        if (findTouchInList(ev.changedTouches, activeTouchIdRef.current) === null
            && findTouchInList(ev.touches, activeTouchIdRef.current) === null) {
          return
        }
      } else if (activePointerIdRef.current !== null) {
        return
      } else if (activePointerTypeRef.current !== 'touch' && !isParameterlessTouchEvent(ev)) {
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

    const shifted = rectShifted(startRectRef.current, readBoxRect(controlRef.current))
    const pt = readEventPoint(ev, activeTouchIdRef.current)
    const moved = pointMoved(startPointRef.current, pt)
    if (shifted || moved) {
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
    const onLayoutShiftCheck = () => {
      if (!holdActiveRef.current) return
      if (rectShifted(startRectRef.current, readBoxRect(controlRef.current))) {
        const wasPointer = holdSourceRef.current === 'pointer'
        const wasTouch = activePointerTypeRef.current === 'touch'
        if (wasPointer) transferActivePointerToStore()
        stopHold()
        if (wasPointer) armSuppression(wasTouch)
      }
    }
    const onScrollOrResize = () => {
      if (!holdActiveRef.current) return
      const wasPointer = holdSourceRef.current === 'pointer'
      const wasTouch = activePointerTypeRef.current === 'touch'
      if (wasPointer) transferActivePointerToStore()
      stopHold()
      if (wasPointer) armSuppression(wasTouch)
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

    window.addEventListener('pointerup', onWindowPointerUp, true)
    window.addEventListener('pointercancel', onWindowPointerCancel, true)
    window.addEventListener('touchend', onWindowTouchEnd, true)
    window.addEventListener('touchcancel', onWindowTouchCancel, true)
    window.addEventListener('scroll', onScrollOrResize, { capture: true, passive: true })
    window.addEventListener('resize', onScrollOrResize, { passive: true })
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
      window.removeEventListener('pointerup', onWindowPointerUp, true)
      window.removeEventListener('pointercancel', onWindowPointerCancel, true)
      window.removeEventListener('touchend', onWindowTouchEnd, true)
      window.removeEventListener('touchcancel', onWindowTouchCancel, true)
      window.removeEventListener('scroll', onScrollOrResize, { capture: true })
      window.removeEventListener('resize', onScrollOrResize, false)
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
    armSuppression,
    handlePointerCancelDuringHold,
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
    ) {
      stopHold()
      return
    }
    const wasPointer = holdSourceRef.current === 'pointer'
    const wasTouch = activePointerTypeRef.current === 'touch'
    if (rectShifted(startRectRef.current, readBoxRect(controlRef.current))) {
      if (wasPointer) {
        transferActivePointerToStore()
      }
      stopHold()
      if (wasPointer) {
        armSuppression(wasTouch)
      }
      return
    }

    if (wasPointer) {
      transferActivePointerToStore()
    }
    stopHold()
    void executeCommit()
  }, [armSuppression, executeCommit, stopHold, transferActivePointerToStore])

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
    ) {
      return
    }
    const entry = getEntry()
    activeStoreRef.current._clearPointerReleaseWatch(entry)
    activeStoreRef.current._clearTransientSuppression(entry)

    holdActiveRef.current = true
    holdSourceRef.current = source
    holdStartedAtRef.current = clockNowRef.current()
    activePointerIdRef.current = pointerId
    activePointerTypeRef.current = pointerType
    activeTouchIdRef.current = touchId
    pendingTouchIdRef.current = touchId
    startRectRef.current = readBoxRect(controlRef.current)
    startPointRef.current = point
    if (mountedRef.current) {
      setHolding(true)
    }
    attachHoldListeners()
    if (holdMsRef.current === FREEZE_HOLD_MS) {
      holdTimerRef.current = setTimeout(onHoldComplete, FREEZE_HOLD_MS)
    } else {
      holdTimerRef.current = setTimeout(onHoldComplete, HOLD_MS)
    }
  }, [attachHoldListeners, getEntry, onHoldComplete])

  const openStep = useCallback(() => {
    if (
      !readyRef.current
      || inFlightRef.current
      || busyRef.current
      || confirmingRef.current
    ) {
      return
    }
    if (holdActiveRef.current) {
      if (holdSourceRef.current === 'pointer') {
        transferActivePointerToStore()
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
  }, [stopHold, transferActivePointerToStore])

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
        const elapsed = clockNowRef.current() - holdStartedAtRef.current
        if (wasPointer || elapsed >= abortedHoldClickMsRef.current) {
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
  }, [detachStepPointerWatch, stopHold, transferActivePointerToStore])

  // Global navigation/visibility listeners while `.confirmstep` is open.
  // Every dismissal guard gates strictly on instance `inFlightRef.current`.
  useEffect(() => {
    if (!confirming || typeof window === 'undefined') return
    const dismissIfPreFlight = () => {
      if (confirmingRef.current && !inFlightRef.current) {
        dismissStep(false)
      }
    }
    const onVisibility = () => {
      if (isDocumentHidden()) {
        dismissIfPreFlight()
      }
    }
    window.addEventListener('pagehide', dismissIfPreFlight, false)
    window.addEventListener('popstate', dismissIfPreFlight, false)
    document.addEventListener('visibilitychange', onVisibility, false)
    return () => {
      window.removeEventListener('pagehide', dismissIfPreFlight, false)
      window.removeEventListener('popstate', dismissIfPreFlight, false)
      document.removeEventListener('visibilitychange', onVisibility, false)
    }
  }, [confirming, dismissStep])

  // Close `.confirmstep` immediately on `!ready`, peer `busy`, `draftKey` change,
  // or `seatEpoch` change — ALWAYS gated strictly on instance `inFlightRef.current`.
  // Preserves store-level click suppression and release watchers across `seatEpoch`
  // changes (F1c).
  useEffect(() => {
    if (!ready) {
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
  useEffect(() => {
    if (!busy && !ready) {
      returnFocusRef.current = false
    }
  }, [busy, ready])

  useEffect(() => {
    if (!returnFocusRef.current || confirming || busy || !ready) return
    returnFocusRef.current = false
    const at = document.activeElement
    if (at && at !== document.body && at !== controlRef.current) return
    focusControl(controlRef.current)
  }, [busy, confirming, ready])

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
        if (stepTouchIdRef.current !== null) {
          if (findTouchInList(ev.changedTouches, stepTouchIdRef.current) === null) {
            return
          }
        } else if (stepPointerIdRef.current !== null) {
          return
        } else if (stepPointerTypeRef.current !== 'touch' && !isParameterlessTouchEvent(ev)) {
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

    window.addEventListener('pointerup', onWinPointerUp, true)
    window.addEventListener('pointercancel', onWinPointerCancel, true)
    window.addEventListener('touchend', onWinTouchEnd, true)
    window.addEventListener('touchcancel', onWinTouchCancel, true)

    detachStepListenersRef.current = () => {
      window.removeEventListener('pointerup', onWinPointerUp, true)
      window.removeEventListener('pointercancel', onWinPointerCancel, true)
      window.removeEventListener('touchend', onWinTouchEnd, true)
      window.removeEventListener('touchcancel', onWinTouchCancel, true)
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
    onPointerDown: (ev) => {
      if (isNonPrimaryPointerDown(ev)) return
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

      const touchId = pointerType === 'touch' ? pendingTouchIdRef.current : null
      startHold('pointer', pointerType, pointerId, touchId, pt)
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
      const changed = ev.changedTouches
      const touch = changed && changed.length > 0 ? changed[0] : null
      const touchId = touch !== null && touch !== undefined && typeof touch.identifier === 'number'
        ? touch.identifier
        : null
      if (touchId === null) return

      // Handle `pointerdown`-before-`touchstart` adoption without resetting.
      if (holdActiveRef.current && holdSourceRef.current === 'pointer') {
        if (activeTouchIdRef.current === null && activePointerTypeRef.current === 'touch') {
          activeTouchIdRef.current = touchId
          pendingTouchIdRef.current = touchId
          if (startPointRef.current === null) {
            startPointRef.current = readPoint(touch)
          }
        }
        return
      }

      startHold('pointer', 'touch', null, touchId, readPoint(touch))
    },
    onTouchMove: (ev) => {
      handlePointerMoveDuringHold(ev, true)
    },
    onTouchEnd: (ev) => {
      handlePointerReleaseDuringHold(ev, true)
    },
    onTouchCancel: (ev) => {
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
        if (!readyRef.current || busyRef.current || inFlightRef.current || confirmingRef.current) {
          return
        }
        if (holdActiveRef.current) {
          if (holdSourceRef.current === 'pointer') {
            transferActivePointerToStore()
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
      if (isSpaceKey(ev)) {
        ev.preventDefault()
        if (holdActiveRef.current && holdSourceRef.current === 'key') {
          stopHold()
        }
      }
    },
    onBlur: () => {
      if (!holdActiveRef.current) return
      const wasPointer = holdSourceRef.current === 'pointer'
      const wasTouch = activePointerTypeRef.current === 'touch'
      const elapsed = clockNowRef.current() - holdStartedAtRef.current
      const shifted = wasPointer
        && rectShifted(startRectRef.current, readBoxRect(controlRef.current))
      if (wasPointer) {
        transferActivePointerToStore()
      }
      stopHold()
      if (wasPointer && (elapsed >= abortedHoldClickMsRef.current || shifted)) {
        armSuppression(wasTouch)
      }
    },
    onContextMenu: (ev) => {
      if (!holdActiveRef.current) return
      ev.preventDefault()
      const wasPointer = holdSourceRef.current === 'pointer'
      const wasTouch = activePointerTypeRef.current === 'touch'
      if (wasPointer) transferActivePointerToStore()
      stopHold()
      armSuppression(wasTouch)
    },
    onClick: (ev) => {
      if (!readyRef.current || busyRef.current || inFlightRef.current || confirmingRef.current) {
        return
      }
      const entry = getEntry()
      if (entry.pointerHeldCommitted) {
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
      if (isNonPrimaryPointerDown(ev)) return
      const pointerId = typeof ev.pointerId === 'number' ? ev.pointerId : null
      const pointerType = ev.pointerType || 'mouse'
      if (stepPointerDownRef.current) {
        if (
          stepPointerIdRef.current === null
          && stepTouchIdRef.current !== null
          && (ev.pointerType === 'touch' || !ev.pointerType)
        ) {
          stepPointerIdRef.current = pointerId
          stepPointerTypeRef.current = 'touch'
        }
        return
      }
      stepPointerDownRef.current = true
      stepPointerIdRef.current = pointerId
      stepPointerTypeRef.current = pointerType
      attachStepPointerWatch()
    },
    onTouchStart: (ev) => {
      const changed = ev.changedTouches
      const touch = changed && changed.length > 0 ? changed[0] : null
      const touchId = touch !== null && touch !== undefined && typeof touch.identifier === 'number'
        ? touch.identifier
        : null
      if (touchId === null) return
      if (stepPointerDownRef.current) {
        if (stepTouchIdRef.current === null && stepPointerTypeRef.current === 'touch') {
          stepTouchIdRef.current = touchId
        }
        return
      }
      stepPointerDownRef.current = true
      stepTouchIdRef.current = touchId
      stepPointerTypeRef.current = 'touch'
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
      if (isSpaceKey(ev)) {
        ev.preventDefault()
        if (!confirmSpaceDownRef.current) return
        confirmSpaceDownRef.current = false
        if (hasModifierKey(ev)) return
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
