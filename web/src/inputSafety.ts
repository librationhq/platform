// Stationary touch, layout-shift, startup fallback replacement, and
// press-release input safety for the member surface.
// Never references StandingSafetyPresence or build/test mode branches.

type RectSnapshot = {
  top: number
  left: number
  width: number
  height: number
}

type ActionDescriptor = {
  element: HTMLElement
  key: string
  disabled: boolean
  rect: RectSnapshot
}

type PressKind = 'mouse' | 'touch' | 'pen'

type PressRecord = {
  kind: PressKind
  pointerId: number | null
  touchId: number | null
  downTarget: EventTarget | null
  downAction: ActionDescriptor | null
  downDisabled: boolean
  downDisabledElement: HTMLElement | null
  downDisabledRect: RectSnapshot | null
  downClientX: number
  downClientY: number
  upClientX: number
  upClientY: number
  displacedDisabledArmed: boolean
  upAction: ActionDescriptor | null
  altUpAction: ActionDescriptor | null
  upTarget: EventTarget | null
  upTargetMismatch: boolean
  scrollX: number
  scrollY: number
  width: number
  height: number
  shifted: boolean
  disarmed: boolean
  deferralReleased: boolean
  pointerUpSeen: boolean
  mouseDownSeen: boolean
  touchEndSeen: boolean
  touchEndPrevented: boolean
  suppressCompatFocus: boolean
  supersededByKeyboardFocus: boolean
  restoreFocusOnCompatBlur: HTMLElement | null
  downFocusGen: number
  upFocusGen: number
  compatMouseTarget: EventTarget | null
  compatMouseTimer: ReturnType<typeof setTimeout> | null
}

type OrphanUp = {
  kind: PressKind
  pointerId: number | null
  upAction: ActionDescriptor | null
  upTarget: EventTarget | null
  sawUpTarget: boolean
  targetMismatch: boolean
  scrollChanged: boolean
  viewportChanged: boolean
  scrollX: number
  scrollY: number
  width: number
  height: number
  rootReplaced: boolean
  headerGeometryChanged: boolean
  verifiedConnectedStandingLink: boolean
  touchEndPrevented: boolean
  suppressCompatFocus: boolean
  restoreFocusOnCompatBlur: HTMLElement | null
  upFocusGen: number
  compatMouseTarget: EventTarget | null
}

type SettledTouch = {
  record: PressRecord
  timer: ReturnType<typeof setTimeout>
}

type FallbackFocus = {
  el: Element
  href: string | null
}

type DisplacedDisabledGuard = {
  rect: RectSnapshot | null
  downX: number
  downY: number
  upX: number
  upY: number
  originElement: HTMLElement | null
  scrollX: number
  scrollY: number
  width: number
  height: number
  timer: ReturnType<typeof setTimeout>
}

const INTERACTIVE_SELECTOR =
  'a[href], button, input[type="submit"], input[type="button"], [role="button"], [role="link"]'
// Mobile browsers can synthesize compatibility mouse/click events 15-350ms after touchend.
const TOUCH_COMPAT_MS = 450
const DISPLACED_DISABLED_GUARD_MS = 600
const DISPLACED_RECT_PAD = 12
const DISPLACED_POINT_RADIUS = 28

let installed = false
let activeMouse: PressRecord | null = null
let settledMouse: PressRecord | null = null
let mouseReleaseTimer: ReturnType<typeof setTimeout> | null = null

let activeTouches: PressRecord[] = []
let settledTouches: SettledTouch[] = []
const cancelledPostMountTouchIds = new Set<number>()

let orphanMouseUp: OrphanUp | null = null
let orphanMouseTimer: ReturnType<typeof setTimeout> | null = null
let orphanTouchUp: OrphanUp | null = null
let orphanTouchTimer: ReturnType<typeof setTimeout> | null = null

let startupScrollX = 0
let startupScrollY = 0
let startupWidth = 0
let startupHeight = 0
let startupStandingRects = new Map<Element, RectSnapshot>()
let startupRootFontSize: string | null = null
let sawStartupFallback = false
let fallbackWasReplaced = false
let preLoadMousePressPossible = true
let preLoadTouchPressPossible = true
let preLoadBareClickPossible = true
let pendingFallbackFocus: FallbackFocus | null = null

let protectedUrgentHeading: HTMLElement | null = null
let releasingStaleFocusTarget: HTMLElement | null = null
let staleFocusReleaseTimer: ReturnType<typeof setTimeout> | null = null
let sawCompatMouseSinceTouchEndPrevent = false
let inInvalidCompatMouseSequence = false
let restoringFallbackFocus = false
let sawKeyboardNavForSettled = false
let keyboardNavSettledTimer: ReturnType<typeof setTimeout> | null = null
let deliberateKeyboardFocusElement: HTMLElement | null = null
let pendingKeyboardFocusNav = false
let pendingKeyboardFocusTimer: ReturnType<typeof setTimeout> | null = null
let displacedDisabledGuard: DisplacedDisabledGuard | null = null
let focusGeneration = 0

const holdListeners = new Set<(held: boolean) => void>()
let lastNotifiedHeld = false
const armedHoldListeners = new Set<(held: boolean) => void>()
let lastNotifiedArmedHeld = false

function snapshotRect(el: Element): RectSnapshot {
  const r = el.getBoundingClientRect()
  return { top: r.top, left: r.left, width: r.width, height: r.height }
}

function hasNonZeroRect(rect: RectSnapshot): boolean {
  return rect.width > 0 || rect.height > 0
}

function readRootFontSize(): string | null {
  if (typeof window === 'undefined' || typeof document === 'undefined') return null
  try {
    const computed = window.getComputedStyle(document.documentElement).fontSize
    return computed || document.documentElement.style.fontSize || null
  } catch {
    return document.documentElement.style.fontSize || null
  }
}

function captureStartupStandingHeaderSnapshot() {
  startupStandingRects = new Map<Element, RectSnapshot>()
  if (typeof window === 'undefined' || typeof document === 'undefined') {
    startupRootFontSize = null
    return
  }
  startupRootFontSize = readRootFontSize()
  const header = document.getElementById('standing-safety')
  if (!header) return
  for (const control of header.querySelectorAll<HTMLElement>(INTERACTIVE_SELECTOR)) {
    startupStandingRects.set(control, snapshotRect(control))
  }
}

function standingHeaderGeometryChanged(
  clickAction?: ActionDescriptor | null,
  event?: MouseEvent,
): boolean {
  if (startupRootFontSize !== null) {
    const currentFontSize = readRootFontSize()
    if (currentFontSize !== null && currentFontSize !== startupRootFontSize) {
      return true
    }
  }
  if (clickAction) {
    const initialRect = startupStandingRects.get(clickAction.element)
    if (initialRect && hasNonZeroRect(initialRect)) {
      if (
        hasNonZeroRect(clickAction.rect) &&
        (Math.abs(clickAction.rect.top - initialRect.top) > 4 ||
          Math.abs(clickAction.rect.left - initialRect.left) > 4 ||
          Math.abs(clickAction.rect.width - initialRect.width) > 4 ||
          Math.abs(clickAction.rect.height - initialRect.height) > 4)
      ) {
        return true
      }
      if (event && pointOutsideRect(event.clientX, event.clientY, initialRect)) {
        return true
      }
    }
  }
  for (const [el, initialRect] of startupStandingRects) {
    if (!el.isConnected || !hasNonZeroRect(initialRect)) continue
    const now = snapshotRect(el)
    if (
      hasNonZeroRect(now) &&
      (Math.abs(now.top - initialRect.top) > 4 || Math.abs(now.left - initialRect.left) > 4)
    ) {
      return true
    }
  }
  return false
}

function isEmergencyLinkAction(action: ActionDescriptor | null): boolean {
  if (!action) return false
  return action.key.startsWith('tel:') || action.key === 'href:/emergency-help'
}

function isTrueEmergencyLinkAction(action: ActionDescriptor | null): boolean {
  if (!action) return false
  if (
    action.key === 'tel:911' ||
    action.key === 'tel:555-0199' ||
    action.key === 'href:/emergency-help'
  ) {
    return true
  }
  return action.element.closest('#standing-safety, .safety-line') !== null
}

function clearDisplacedDisabledGuard() {
  if (displacedDisabledGuard !== null) {
    clearTimeout(displacedDisabledGuard.timer)
    displacedDisabledGuard = null
  }
}

function armDisplacedDisabledGuard(record: PressRecord) {
  clearDisplacedDisabledGuard()
  const rect =
    record.downDisabledRect && hasNonZeroRect(record.downDisabledRect)
      ? record.downDisabledRect
      : record.downAction && hasNonZeroRect(record.downAction.rect)
        ? record.downAction.rect
        : null
  displacedDisabledGuard = {
    rect,
    downX: record.downClientX,
    downY: record.downClientY,
    upX: record.upClientX,
    upY: record.upClientY,
    originElement: record.downDisabledElement,
    scrollX: window.scrollX,
    scrollY: window.scrollY,
    width: window.innerWidth,
    height: window.innerHeight,
    timer: setTimeout(() => {
      displacedDisabledGuard = null
    }, DISPLACED_DISABLED_GUARD_MS),
  }
}

function withinPointRadius(x1: number, y1: number, x2: number, y2: number, radius: number): boolean {
  if (x2 === 0 && y2 === 0) return false
  const dx = x1 - x2
  const dy = y1 - y2
  return dx * dx + dy * dy <= radius * radius
}

function pointOverlapsDisplacedGuard(
  guard: DisplacedDisabledGuard,
  targetElement: Element | null,
  clientX: number,
  clientY: number,
): boolean {
  if (clientX === 0 && clientY === 0) return false
  const hasDownPoint = guard.downX !== 0 || guard.downY !== 0
  const hasUpPoint = guard.upX !== 0 || guard.upY !== 0
  if (guard.rect && hasNonZeroRect(guard.rect)) {
    // When concrete press/release coordinates exist, guard only a tight radius around
    // the user's actual contact point so deliberate moves across a wide disabled field
    // or button (e.g. 82px to Retry or 183px to Facilities) succeed on the first tap.
    if (hasDownPoint || hasUpPoint) {
      return (
        (hasDownPoint && withinPointRadius(clientX, clientY, guard.downX, guard.downY, DISPLACED_POINT_RADIUS)) ||
        (hasUpPoint && withinPointRadius(clientX, clientY, guard.upX, guard.upY, DISPLACED_POINT_RADIUS))
      )
    }
    return (
      clientX >= guard.rect.left - DISPLACED_RECT_PAD &&
      clientX <= guard.rect.left + guard.rect.width + DISPLACED_RECT_PAD &&
      clientY >= guard.rect.top - DISPLACED_RECT_PAD &&
      clientY <= guard.rect.top + guard.rect.height + DISPLACED_RECT_PAD
    )
  }
  // Without layout geometry (zero bounding rect), only guard the same control
  // re-enabling at the exact same coordinates rather than conflating distinct controls.
  if (
    targetElement !== null &&
    guard.originElement !== null &&
    targetElement === guard.originElement &&
    (hasDownPoint || hasUpPoint)
  ) {
    return (
      (hasDownPoint && withinPointRadius(clientX, clientY, guard.downX, guard.downY, DISPLACED_POINT_RADIUS)) ||
      (hasUpPoint && withinPointRadius(clientX, clientY, guard.upX, guard.upY, DISPLACED_POINT_RADIUS))
    )
  }
  return false
}

function displacedGuardScrollExceeded(guard: DisplacedDisabledGuard): boolean {
  return (
    Math.hypot(window.scrollX - guard.scrollX, window.scrollY - guard.scrollY) >
    DISPLACED_POINT_RADIUS
  )
}

function applyDisplacedDisabledGuardToFreshPress(
  record: PressRecord,
  target: EventTarget | null,
  clientX: number,
  clientY: number,
) {
  const guard = displacedDisabledGuard
  if (!guard) return
  const scrollMoved = displacedGuardScrollExceeded(guard)
  const viewportMoved =
    window.innerWidth !== guard.width || window.innerHeight !== guard.height
  if (scrollMoved || viewportMoved) {
    clearDisplacedDisabledGuard()
    return
  }
  const targetAction = describeAction(target)
  const targetEl = elementOfTarget(target)
  if (
    isTrueEmergencyLinkAction(targetAction) ||
    (targetEl !== null && targetEl.closest('#standing-safety, .safety-line') !== null)
  ) {
    clearDisplacedDisabledGuard()
    return
  }
  if (!pointOverlapsDisplacedGuard(guard, targetAction?.element ?? targetEl, clientX, clientY)) {
    clearDisplacedDisabledGuard()
    return
  }
  if (targetAction !== null) {
    record.disarmed = true
    record.suppressCompatFocus = true
    clearDisplacedDisabledGuard()
  }
}

function clearStaleFocusGuard() {
  releasingStaleFocusTarget = null
  inInvalidCompatMouseSequence = false
  if (staleFocusReleaseTimer !== null) {
    clearTimeout(staleFocusReleaseTimer)
    staleFocusReleaseTimer = null
  }
}

function clearAllRestoreFocusTargets(
  matchHeading?: HTMLElement,
  preserveKeyboardSuperseded = false,
) {
  const clearRecord = (
    rec: { restoreFocusOnCompatBlur: HTMLElement | null; supersededByKeyboardFocus?: boolean } | null,
  ) => {
    if (!rec) return
    if (preserveKeyboardSuperseded && rec.supersededByKeyboardFocus) return
    if (!matchHeading || rec.restoreFocusOnCompatBlur === matchHeading) {
      rec.restoreFocusOnCompatBlur = null
    }
  }
  clearRecord(activeMouse)
  clearRecord(settledMouse)
  for (const rec of activeTouches) clearRecord(rec)
  for (const entry of settledTouches) clearRecord(entry.record)
  clearRecord(orphanMouseUp)
  clearRecord(orphanTouchUp)
}

function hasValidEmergencyPress(): boolean {
  return (
    (activeMouse !== null && !activeMouse.disarmed && isEmergencyLinkAction(activeMouse.downAction)) ||
    (settledMouse !== null && !settledMouse.disarmed && isEmergencyLinkAction(settledMouse.downAction)) ||
    activeTouches.some((p) => !p.disarmed && isEmergencyLinkAction(p.downAction)) ||
    settledTouches.some((entry) => !entry.record.disarmed && isEmergencyLinkAction(entry.record.downAction))
  )
}

function isFallbackReplacedNow(): boolean {
  return fallbackWasReplaced || (sawStartupFallback && !servedFallbackMain())
}

function hasPendingStaleCompatRelease(): boolean {
  return (
    (settledMouse?.suppressCompatFocus ?? false) ||
    settledTouches.some((entry) => entry.record.suppressCompatFocus) ||
    (orphanTouchUp?.suppressCompatFocus ?? false) ||
    (orphanMouseUp?.suppressCompatFocus ?? false)
  )
}

function releaseStaleFocusGuardIfDone() {
  if (hasPendingStaleCompatRelease()) return
  queueMicrotask(() => {
    if (!hasPendingStaleCompatRelease()) {
      clearStaleFocusGuard()
    }
  })
}

function clearUrgentFocusProtection(preserveKeyboardSuperseded = false) {
  protectedUrgentHeading = null
  clearStaleFocusGuard()
  clearAllRestoreFocusTargets(undefined, preserveKeyboardSuperseded)
}

function clearPendingKeyboardFocusNav() {
  pendingKeyboardFocusNav = false
  if (pendingKeyboardFocusTimer !== null) {
    clearTimeout(pendingKeyboardFocusTimer)
    pendingKeyboardFocusTimer = null
  }
}

function markPendingKeyboardFocusNav() {
  clearPendingKeyboardFocusNav()
  pendingKeyboardFocusNav = true
  pendingKeyboardFocusTimer = setTimeout(() => {
    pendingKeyboardFocusNav = false
    pendingKeyboardFocusTimer = null
  }, 0)
}

function clearKeyboardNavForSettled(clearPendingFocus = true) {
  if (clearPendingFocus) {
    clearPendingKeyboardFocusNav()
  }
  sawKeyboardNavForSettled = false
  if (keyboardNavSettledTimer !== null) {
    clearTimeout(keyboardNavSettledTimer)
    keyboardNavSettledTimer = null
  }
}

function markKeyboardNavForSettled() {
  clearKeyboardNavForSettled(false)
  sawKeyboardNavForSettled = true
  keyboardNavSettledTimer = setTimeout(() => {
    sawKeyboardNavForSettled = false
    keyboardNavSettledTimer = null
  }, 0)
}

function isStartupKeyboardFocused(el: HTMLElement): boolean {
  if (!el.isConnected || el === document.body) return false
  if (typeof CSS !== 'undefined' && typeof CSS.supports === 'function') {
    try {
      if (CSS.supports('selector(:focus-visible)')) {
        return el.matches(':focus-visible')
      }
    } catch {
      // Fall through when selector(:focus-visible) detection is unavailable.
    }
  }
  return el.closest(INTERACTIVE_SELECTOR) !== null
}

function captureStartupKeyboardFocus() {
  if (typeof document === 'undefined') return
  const active = document.activeElement
  if (active instanceof HTMLElement && isStartupKeyboardFocused(active)) {
    deliberateKeyboardFocusElement = active
  }
}

function supersedeActivePressesOnFocusMove(target: HTMLElement) {
  if (restoringFallbackFocus || target === document.body) return
  const supersede = (rec: PressRecord | null) => {
    if (!rec) return
    if (rec.downAction !== null && isEmergencyLinkAction(rec.downAction) && rec.downAction.element.isConnected) return
    if (targetsOverlap(rec.downTarget, target)) {
      if (rec.supersededByKeyboardFocus) {
        rec.restoreFocusOnCompatBlur = target
      }
      return
    }
    const downEl = elementOfTarget(rec.downTarget)
    const downLabel = downEl?.closest('label')
    if (downLabel instanceof HTMLLabelElement && downLabel.control === target) return
    rec.supersededByKeyboardFocus = true
    rec.suppressCompatFocus = true
    rec.disarmed = true
    rec.restoreFocusOnCompatBlur = target
  }
  supersede(activeMouse)
  for (const rec of activeTouches) supersede(rec)
  if (sawKeyboardNavForSettled && !pendingKeyboardFocusNav && !inInvalidCompatMouseSequence) {
    clearKeyboardNavForSettled(false)
    if (settledMouse?.supersededByKeyboardFocus) {
      settledMouse.restoreFocusOnCompatBlur = target
    }
    for (const entry of settledTouches) {
      if (entry.record.supersededByKeyboardFocus) {
        entry.record.restoreFocusOnCompatBlur = target
      }
    }
  }
}

function currentProtectedFocus(): HTMLElement | null {
  if (typeof document === 'undefined') return null
  const active = document.activeElement
  if (!(active instanceof HTMLElement) || active === document.body) {
    if (protectedUrgentHeading && protectedUrgentHeading.isConnected) {
      return protectedUrgentHeading
    }
    return null
  }
  if (active === protectedUrgentHeading && active.isConnected) return active
  if (active.closest('.deflection, .safety-line, a[href^="tel:"]') !== null) return active
  return null
}

function armStaleFocusGuard(target: HTMLElement | null, durationMs = 0) {
  if (!target || !target.isConnected) return
  releasingStaleFocusTarget = target
  if (staleFocusReleaseTimer !== null) clearTimeout(staleFocusReleaseTimer)
  staleFocusReleaseTimer = setTimeout(() => {
    releasingStaleFocusTarget = null
    inInvalidCompatMouseSequence = false
    staleFocusReleaseTimer = null
  }, durationMs)
}

function restoreStaleFocusIfLost(expected: HTMLElement | null) {
  if (!expected || !expected.isConnected) return
  if (releasingStaleFocusTarget !== expected) return
  const active = document.activeElement
  if (
    !inInvalidCompatMouseSequence &&
    active instanceof HTMLElement &&
    active !== expected &&
    active.closest('a[href^="tel:"], .safety-line') !== null
  ) {
    clearStaleFocusGuard()
    return
  }
  if (active !== expected) {
    restoringFallbackFocus = true
    try {
      expected.focus()
    } finally {
      restoringFallbackFocus = false
    }
  }
}

function isDisabledControl(el: HTMLElement): boolean {
  return el.matches(':disabled') || el.getAttribute('aria-disabled') === 'true'
}

function actionKey(el: HTMLElement): string {
  const explicit = el.getAttribute('data-action-key')
  if (explicit) return explicit
  if (el.tagName === 'A') {
    const href = el.getAttribute('href') ?? ''
    return href.startsWith('tel:') ? href : `href:${href}`
  }
  if (el.tagName === 'BUTTON' || el.tagName === 'INPUT') {
    const type = el.getAttribute('type') ?? 'button'
    return `btn:${type}:${(el.textContent ?? '').replace(/\s+/g, ' ').trim()}`
  }
  return `role:${el.getAttribute('role') ?? el.tagName}`
}

function elementOfTarget(target: EventTarget | null): Element | null {
  if (target instanceof Element) return target
  if (target instanceof Node) return target.parentElement
  return null
}

function isConnectedPermanentStandingLinkNode(target: EventTarget | null): boolean {
  if (!(target instanceof Node) || !target.isConnected) return false
  const el = elementOfTarget(target)
  if (!el) return false
  const root = document.getElementById('root')
  if (root && root.contains(el)) return false
  const header = document.getElementById('standing-safety')
  if (!header || !header.contains(el)) return false
  const link = el.closest<HTMLElement>('a[href]')
  return link !== null && link.isConnected && header.contains(link) && (!root || !root.contains(link))
}

function describeAction(target: EventTarget | null): ActionDescriptor | null {
  const origin = elementOfTarget(target)
  if (!origin) return null
  const el = origin.closest<HTMLElement>(INTERACTIVE_SELECTOR)
  if (!el) return null
  return {
    element: el,
    key: actionKey(el),
    disabled: isDisabledControl(el),
    rect: snapshotRect(el),
  }
}

function isServedFallbackMain(main: Element | null): boolean {
  if (!main) return false
  if (
    main.hasAttribute('data-emergency-help') ||
    main.hasAttribute('data-standing-safety-fallback') ||
    main.classList.contains('deflection') ||
    main.querySelector('textarea, form') !== null
  ) {
    return false
  }
  return (
    main.querySelector('a[href="tel:911"]') !== null &&
    main.querySelector('a[href="tel:555-0100"]') !== null
  )
}

function servedFallbackMain(): Element | null {
  const root = document.getElementById('root')
  const main = root?.querySelector(':scope > main') ?? null
  return isServedFallbackMain(main) ? main : null
}

function isHeldNow(): boolean {
  return (
    (activeMouse !== null && !activeMouse.deferralReleased) ||
    (settledMouse !== null && !settledMouse.deferralReleased) ||
    activeTouches.length > 0 ||
    settledTouches.length > 0
  )
}

function isArmedHeldNow(): boolean {
  return (
    (activeMouse !== null && !activeMouse.deferralReleased) ||
    (settledMouse !== null && !settledMouse.disarmed && !settledMouse.deferralReleased) ||
    activeTouches.length > 0 ||
    settledTouches.some((entry) => !entry.record.disarmed)
  )
}

function notifyHoldState() {
  const held = isHeldNow()
  if (held !== lastNotifiedHeld) {
    lastNotifiedHeld = held
    for (const listener of holdListeners) listener(held)
  }
  const armedHeld = isArmedHeldNow()
  if (armedHeld !== lastNotifiedArmedHeld) {
    lastNotifiedArmedHeld = armedHeld
    for (const listener of armedHoldListeners) listener(armedHeld)
  }
}

function clearMouseTimer() {
  if (mouseReleaseTimer !== null) {
    clearTimeout(mouseReleaseTimer)
    mouseReleaseTimer = null
  }
}

function clearOrphanMouseTimer() {
  if (orphanMouseTimer !== null) {
    clearTimeout(orphanMouseTimer)
    orphanMouseTimer = null
  }
}

function clearOrphanTouchTimer() {
  if (orphanTouchTimer !== null) {
    clearTimeout(orphanTouchTimer)
    orphanTouchTimer = null
  }
}

function clearSettledMouse() {
  clearMouseTimer()
  settledMouse = null
}

function clearOrphanMouse() {
  clearOrphanMouseTimer()
  orphanMouseUp = null
}

function clearRecordCompatMouse(record: PressRecord | null) {
  if (!record) return
  record.compatMouseTarget = null
  if (record.compatMouseTimer !== null) {
    clearTimeout(record.compatMouseTimer)
    record.compatMouseTimer = null
  }
}

function setRecordCompatMouse(record: PressRecord | null, target: EventTarget | null) {
  if (!record) return
  clearRecordCompatMouse(record)
  record.compatMouseTarget = target
  if (target !== null) {
    record.compatMouseTimer = setTimeout(() => {
      record.compatMouseTarget = null
      record.compatMouseTimer = null
    }, TOUCH_COMPAT_MS)
  }
}

function clearOrphanTouch() {
  clearOrphanTouchTimer()
  orphanTouchUp = null
}

function clearSettledTouches() {
  for (const entry of settledTouches) {
    clearTimeout(entry.timer)
    clearRecordCompatMouse(entry.record)
  }
  settledTouches = []
}

function isFocusedAction(clickAction: ActionDescriptor | null): boolean {
  if (!clickAction || typeof document === 'undefined') return false
  const active = document.activeElement
  return active instanceof HTMLElement && active !== document.body && clickAction.element.contains(active)
}

function isActiveDeliberateOtherControl(
  restoreFocus: HTMLElement | null,
  eventTarget: EventTarget | null,
): boolean {
  if (typeof document === 'undefined') return false
  const active = document.activeElement
  if (!(active instanceof HTMLElement) || active === document.body) return false
  if (restoreFocus && active === restoreFocus) return false
  if (targetsOverlap(eventTarget, active)) return false
  const targetAction = describeAction(eventTarget)
  if (targetAction && targetAction.element.contains(active)) return false
  return (
    active.closest(
      'a[href], button, .safety-line, textarea, input, select, [contenteditable]',
    ) !== null
  )
}

function findDisabledControlAtPoint(
  downEl: Element | null,
  clientX: number,
  clientY: number,
): HTMLElement | null {
  const direct =
    downEl instanceof HTMLElement
      ? downEl.closest<HTMLElement>('textarea, input, select, button, [aria-disabled="true"]')
      : null
  if (direct && isDisabledControl(direct)) return direct
  if (direct || !downEl || (clientX === 0 && clientY === 0)) return null
  if (describeAction(downEl) !== null) return null
  const scope = downEl.closest('form') ?? downEl.closest('#root, main')
  if (!scope) return null
  const candidates = scope.querySelectorAll<HTMLElement>(
    'button:disabled, textarea:disabled, input:disabled, select:disabled, [aria-disabled="true"]',
  )
  for (const candidate of candidates) {
    if (!isDisabledControl(candidate)) continue
    const rect = snapshotRect(candidate)
    if (!hasNonZeroRect(rect)) continue
    if (
      clientX >= rect.left - 2 &&
      clientX <= rect.left + rect.width + 2 &&
      clientY >= rect.top - 2 &&
      clientY <= rect.top + rect.height + 2
    ) {
      return candidate
    }
  }
  return null
}

function createPress(
  target: EventTarget | null,
  kind: PressKind,
  pointerId: number | null,
  touchId: number | null,
  clientX = 0,
  clientY = 0,
): PressRecord {
  const downEl = elementOfTarget(target)
  const disabledControl = findDisabledControlAtPoint(downEl, clientX, clientY)
  const downDisabled = disabledControl !== null
  return {
    kind,
    pointerId,
    touchId,
    downTarget: target,
    downAction: describeAction(target),
    downDisabled,
    downDisabledElement: downDisabled ? disabledControl : null,
    downDisabledRect: downDisabled && disabledControl ? snapshotRect(disabledControl) : null,
    downClientX: clientX,
    downClientY: clientY,
    upClientX: 0,
    upClientY: 0,
    displacedDisabledArmed: false,
    upAction: null,
    altUpAction: null,
    upTarget: null,
    upTargetMismatch: false,
    scrollX: window.scrollX,
    scrollY: window.scrollY,
    width: window.innerWidth,
    height: window.innerHeight,
    shifted: false,
    disarmed: false,
    deferralReleased: false,
    pointerUpSeen: false,
    mouseDownSeen: false,
    touchEndSeen: false,
    touchEndPrevented: false,
    suppressCompatFocus: false,
    supersededByKeyboardFocus: false,
    restoreFocusOnCompatBlur: null,
    downFocusGen: focusGeneration,
    upFocusGen: focusGeneration,
    compatMouseTarget: null,
    compatMouseTimer: null,
  }
}

function targetsOverlap(a: EventTarget | null, b: EventTarget | null): boolean {
  if (!a || !b) return false
  if (a === b) return true
  if (a instanceof Element && b instanceof Node && a.contains(b)) return true
  if (b instanceof Element && a instanceof Node && b.contains(a)) return true
  return false
}

function findUnlinkedIndex(
  list: PressRecord[],
  field: 'touchId' | 'pointerId',
  target: EventTarget | null,
  predicate?: (p: PressRecord) => boolean,
): number {
  const matches = (p: PressRecord) =>
    p.kind === 'touch' && p[field] === null && (!predicate || predicate(p))
  const targetAction = describeAction(target)
  if (target !== null) {
    const exact = list.findIndex(
      (p) => matches(p) && (targetsOverlap(p.downTarget, target) || targetsOverlap(p.upTarget, target)),
    )
    if (exact !== -1) return exact
  }
  if (targetAction !== null) {
    const byAction = list.findIndex(
      (p) =>
        matches(p) &&
        (p.downAction?.key === targetAction.key || p.upAction?.key === targetAction.key),
    )
    if (byAction !== -1) return byAction
  }
  return list.findIndex(matches)
}

function pointerIdOf(event: PointerEvent): number | null {
  return typeof event.pointerId === 'number' ? event.pointerId : null
}

function isTouchPointer(event: PointerEvent): boolean {
  return event.pointerType === 'touch' || event.pointerType === 'pen'
}

function isAwaitingTouchCompat(): boolean {
  return settledTouches.length > 0 || orphanTouchUp !== null
}

function hasActivePenPress(): boolean {
  return activeTouches.some((p) => p.kind === 'pen')
}

function hasSettledPenPress(): boolean {
  return settledTouches.some((entry) => entry.record.kind === 'pen')
}

function scheduleSettledMouseRelease() {
  clearMouseTimer()
  mouseReleaseTimer = setTimeout(() => {
    settledMouse = null
    mouseReleaseTimer = null
    releaseStaleFocusGuardIfDone()
    notifyHoldState()
  }, 0)
}

function scheduleOrphanMouseRelease() {
  clearOrphanMouseTimer()
  orphanMouseTimer = setTimeout(() => {
    orphanMouseUp = null
    orphanMouseTimer = null
    releaseStaleFocusGuardIfDone()
  }, 0)
}

function scheduleOrphanTouchRelease() {
  clearOrphanTouchTimer()
  orphanTouchTimer = setTimeout(() => {
    orphanTouchUp = null
    orphanTouchTimer = null
    releaseStaleFocusGuardIfDone()
  }, TOUCH_COMPAT_MS)
}

function settleTouchRecord(record: PressRecord) {
  const entry: SettledTouch = {
    record,
    timer: setTimeout(() => {
      const idx = settledTouches.indexOf(entry)
      if (idx !== -1) settledTouches.splice(idx, 1)
      clearRecordCompatMouse(entry.record)
      releaseStaleFocusGuardIfDone()
      notifyHoldState()
    }, TOUCH_COMPAT_MS),
  }
  settledTouches.push(entry)
}

function refreshSettledTouchEntry(entry: SettledTouch) {
  clearTimeout(entry.timer)
  entry.timer = setTimeout(() => {
    const idx = settledTouches.indexOf(entry)
    if (idx !== -1) settledTouches.splice(idx, 1)
    clearRecordCompatMouse(entry.record)
    releaseStaleFocusGuardIfDone()
    notifyHoldState()
  }, TOUCH_COMPAT_MS)
}

function refreshLastSettledTouch() {
  const last = settledTouches[settledTouches.length - 1]
  if (last) refreshSettledTouchEntry(last)
}

function clearPreLoadFlags() {
  preLoadMousePressPossible = false
  preLoadTouchPressPossible = false
  preLoadBareClickPossible = false
}

function setPreLoadFlags() {
  preLoadMousePressPossible = true
  preLoadTouchPressPossible = true
  preLoadBareClickPossible = true
}

function scrollChangedSinceStartup(): boolean {
  return (
    Math.abs(window.scrollY - startupScrollY) > 4 ||
    Math.abs(window.scrollX - startupScrollX) > 4
  )
}

function viewportChangedSinceStartup(): boolean {
  return (
    window.innerWidth !== startupWidth ||
    window.innerHeight !== startupHeight
  )
}

function pointOutsideRect(x: number, y: number, rect: RectSnapshot): boolean {
  if (rect.width <= 0 || rect.height <= 0) return false
  if (x === 0 && y === 0) return false
  return (
    x < rect.left - 1 ||
    x > rect.left + rect.width + 1 ||
    y < rect.top - 1 ||
    y > rect.top + rect.height + 1
  )
}

function cancelClick(
  event: MouseEvent,
  clickAction: ActionDescriptor | null,
  restoreFocus: HTMLElement | null = null,
  preserveRestoreFocus = false,
) {
  event.preventDefault()
  event.stopImmediatePropagation()
  inInvalidCompatMouseSequence = false
  if (
    restoreFocus &&
    restoreFocus.isConnected &&
    (preserveRestoreFocus ||
      (protectedUrgentHeading !== null && protectedUrgentHeading.isConnected))
  ) {
    if (!isActiveDeliberateOtherControl(restoreFocus, event.target) && document.activeElement !== restoreFocus) {
      restoringFallbackFocus = true
      try {
        restoreFocus.focus()
      } finally {
        restoringFallbackFocus = false
      }
    }
    return
  }
  // Never leave accidental pointer-driven focus stranded on a suppressed substituted
  // target so an immediate Enter keypress cannot activate it; preserve deliberate
  // keyboard Tab focus chosen independently before the stale touch released.
  if (clickAction) {
    const active = document.activeElement
    const hasDeliberateKeyboardFocus =
      deliberateKeyboardFocusElement !== null &&
      active instanceof HTMLElement &&
      active === deliberateKeyboardFocusElement &&
      clickAction.element.contains(active)
    if (
      active instanceof HTMLElement &&
      clickAction.element.contains(active) &&
      !hasDeliberateKeyboardFocus
    ) {
      active.blur()
    }
  }
}

function isPressInvalidForTarget(press: PressRecord, target: EventTarget | null): boolean {
  if (press.disarmed || press.suppressCompatFocus || press.downDisabled) return true
  const targetAction = describeAction(target)
  const down = press.downAction
  if (!down) return targetAction !== null || isRecordShiftedNow(press)
  if (down.disabled) return true
  if (!targetAction) {
    return true
  }
  if (down.key !== targetAction.key) return true
  if (press.upAction && press.upAction.key !== targetAction.key) return true
  if (
    press.upAction &&
    press.upAction.element !== targetAction.element &&
    press.upAction.element.isConnected
  ) {
    return true
  }
  const scrollMoved =
    Math.abs(window.scrollY - press.scrollY) > 4 ||
    Math.abs(window.scrollX - press.scrollX) > 4
  const viewportMoved =
    window.innerWidth !== press.width || window.innerHeight !== press.height
  if (down.element !== targetAction.element) {
    if (down.element.isConnected) return true
    if (scrollMoved || viewportMoved || press.shifted) return true
    if (!targetAction.key.startsWith('tel:')) return true
    return false
  }
  const rectMoved =
    down.rect.width > 0 &&
    targetAction.rect.width > 0 &&
    (Math.abs(targetAction.rect.top - down.rect.top) > 4 ||
      Math.abs(targetAction.rect.left - down.rect.left) > 4)
  if (press.shifted || scrollMoved || viewportMoved || rectMoved) {
    const checkX =
      press.upClientX !== 0 || press.upClientY !== 0 ? press.upClientX : press.downClientX
    const checkY =
      press.upClientX !== 0 || press.upClientY !== 0 ? press.upClientY : press.downClientY
    if (pointOutsideRect(checkX, checkY, targetAction.rect)) {
      return true
    }
  }
  return false
}

function recordPressUpTarget(
  press: PressRecord,
  target: EventTarget | null,
  clientX = 0,
  clientY = 0,
) {
  press.upFocusGen = focusGeneration
  if (clientX !== 0 || clientY !== 0) {
    press.upClientX = clientX
    press.upClientY = clientY
  }
  if (target instanceof Node) {
    const el = target.isConnected ? elementOfTarget(target) : null
    const nextAction = el ? describeAction(el) : null
    if (press.upTarget === null) {
      press.upTarget = target
      press.upAction = nextAction
      if (press.downAction !== null && (nextAction?.key ?? null) !== press.downAction.key) {
        press.upTargetMismatch = true
      }
    } else if (
      !target.isConnected ||
      (press.upAction?.key ?? null) !== (nextAction?.key ?? null)
    ) {
      press.disarmed = true
      press.upTargetMismatch = true
      if (nextAction) press.altUpAction = nextAction
    }
  }
  if (press.suppressCompatFocus) {
    if (press.supersededByKeyboardFocus && !hasValidEmergencyPress()) {
      const active = typeof document !== 'undefined' ? document.activeElement : null
      const currentTarget =
        active instanceof HTMLElement && active !== document.body && active.isConnected
          ? active
          : press.restoreFocusOnCompatBlur && press.restoreFocusOnCompatBlur.isConnected
            ? press.restoreFocusOnCompatBlur
            : protectedUrgentHeading !== null && protectedUrgentHeading.isConnected
              ? currentProtectedFocus()
              : null
      press.restoreFocusOnCompatBlur = currentTarget
      if (currentTarget) armStaleFocusGuard(currentTarget, 0)
    } else if (
      protectedUrgentHeading !== null &&
      protectedUrgentHeading.isConnected &&
      !hasValidEmergencyPress()
    ) {
      press.restoreFocusOnCompatBlur = press.restoreFocusOnCompatBlur ?? currentProtectedFocus()
      armStaleFocusGuard(press.restoreFocusOnCompatBlur, 0)
    } else {
      press.restoreFocusOnCompatBlur = null
    }
  }
}

function isConnectedStandingEmergencyOrphan(orphan: OrphanUp): boolean {
  if (orphan.rootReplaced || isFallbackReplacedNow()) return false
  return (
    !orphan.targetMismatch &&
    orphan.upAction !== null &&
    isEmergencyLinkAction(orphan.upAction) &&
    orphan.upAction.element.isConnected &&
    orphan.upAction.element.closest('#standing-safety') !== null &&
    !orphan.scrollChanged &&
    !orphan.viewportChanged &&
    !orphan.headerGeometryChanged &&
    !standingHeaderGeometryChanged(orphan.upAction)
  )
}

function preventInvalidTouchEnd(event: TouchEvent) {
  if (!event.cancelable) return
  event.preventDefault()
  sawCompatMouseSinceTouchEndPrevent = false
  queueMicrotask(() => {
    if (!sawCompatMouseSinceTouchEndPrevent) {
      clearStaleFocusGuard()
    }
  })
}

function orphanTargetMatchesClick(orphan: OrphanUp, clickAction: ActionDescriptor): boolean {
  if (orphan.targetMismatch) return false
  if (!orphan.sawUpTarget) return true
  if (!orphan.upAction) return false
  if (orphan.upAction.key !== clickAction.key) return false
  if (orphan.upAction.element !== clickAction.element && orphan.upAction.element.isConnected) {
    return false
  }
  return true
}

function isOrphanInvalidForTarget(
  orphan: OrphanUp,
  target: EventTarget | null,
  inStandingHeader: boolean,
): boolean {
  if (orphan.suppressCompatFocus) return true
  const fallbackReplaced = orphan.rootReplaced || isFallbackReplacedNow()
  if (fallbackReplaced && !orphan.verifiedConnectedStandingLink) return true
  const targetAction = describeAction(target)
  if (!targetAction) return orphan.sawUpTarget && orphan.upAction !== null
  if (!orphanTargetMatchesClick(orphan, targetAction)) return true
  if (inStandingHeader) {
    return (
      orphan.scrollChanged ||
      orphan.viewportChanged ||
      orphan.headerGeometryChanged ||
      standingHeaderGeometryChanged(targetAction)
    )
  }
  return orphan.scrollChanged || orphan.viewportChanged
}

function shouldCancelPressClick(press: PressRecord, event: MouseEvent): boolean {
  const clickAction = describeAction(event.target)
  if (!clickAction) return press.suppressCompatFocus || press.downAction !== null
  if (press.disarmed) return true
  const down = press.downAction
  if (!down) return true
  if (down.disabled) return true
  if (down.key !== clickAction.key) return true
  if (press.upTarget instanceof Node) {
    if (!press.upTarget.isConnected) return true
    if (!press.upAction) return true
    if (press.upAction.key !== clickAction.key) return true
    if (press.upAction.element !== clickAction.element && press.upAction.element.isConnected) {
      return true
    }
  }

  const scrollMoved =
    Math.abs(window.scrollY - press.scrollY) > 4 ||
    Math.abs(window.scrollX - press.scrollX) > 4
  const viewportMoved =
    window.innerWidth !== press.width || window.innerHeight !== press.height

  if (down.element !== clickAction.element) {
    if (down.element.isConnected) return true
    if (scrollMoved || viewportMoved || press.shifted) return true
    if (!clickAction.key.startsWith('tel:')) return true
    return false
  }

  const rectMoved =
    down.rect.width > 0 &&
    clickAction.rect.width > 0 &&
    (Math.abs(clickAction.rect.top - down.rect.top) > 4 ||
      Math.abs(clickAction.rect.left - down.rect.left) > 4)

  if (press.shifted || scrollMoved || viewportMoved || rectMoved) {
    if (pointOutsideRect(event.clientX, event.clientY, clickAction.rect)) {
      return true
    }
  }
  return false
}

function onPointerDown(event: PointerEvent) {
  clearKeyboardNavForSettled()
  const pid = pointerIdOf(event)
  if (isTouchPointer(event)) {
    const pressKind: PressKind = event.pointerType === 'pen' ? 'pen' : 'touch'
    clearUrgentFocusProtection()
    // Do not clear preLoadTouchPressPossible on a second touch/pen contact after a
    // served fallback: a palm/thumb graze must not disarm a held pre-load finger.
    if (!sawStartupFallback && !servedFallbackMain()) clearPreLoadFlags()
    if (pid !== null) {
      if (activeTouches.some((p) => p.pointerId === pid)) return
      if (pressKind === 'touch') {
        const unlinkedIdx = findUnlinkedIndex(activeTouches, 'pointerId', event.target)
        if (unlinkedIdx !== -1) {
          activeTouches[unlinkedIdx].pointerId = pid
          return
        }
      }
    }
    const record = createPress(
      event.target,
      pressKind,
      pid,
      null,
      event.clientX,
      event.clientY,
    )
    applyDisplacedDisabledGuardToFreshPress(record, event.target, event.clientX, event.clientY)
    activeTouches.push(record)
    notifyHoldState()
    return
  }
  if (event.button !== 0) return
  clearUrgentFocusProtection()
  // Once a post-mount mouse down occurs, no pre-load mouse press can still be held;
  // keep preLoadTouchPressPossible armed after a served fallback for any pre-load finger.
  if (!servedFallbackMain()) {
    if (!sawStartupFallback) clearPreLoadFlags()
    else {
      preLoadMousePressPossible = false
      preLoadBareClickPossible = false
    }
  }
  clearSettledMouse()
  clearOrphanMouse()
  activeMouse = createPress(event.target, 'mouse', pid, null, event.clientX, event.clientY)
  applyDisplacedDisabledGuardToFreshPress(activeMouse, event.target, event.clientX, event.clientY)
  notifyHoldState()
}

function onTouchStart(event: TouchEvent) {
  clearKeyboardNavForSettled()
  clearUrgentFocusProtection()
  if (!sawStartupFallback && !servedFallbackMain()) clearPreLoadFlags()
  if (event.changedTouches && event.changedTouches.length > 0) {
    for (const touch of Array.from(event.changedTouches)) {
      cancelledPostMountTouchIds.delete(touch.identifier)
      // Never evict settledTouches by touch.identifier: Android Chrome/WebView
      // reuses touch.identifier === 0 across consecutive single-finger taps while
      // the prior tap's trailing compatibility click is still in flight.
      if (activeTouches.some((p) => p.kind === 'touch' && p.touchId === touch.identifier)) continue
      const touchTarget = touch.target ?? event.target
      const tx = typeof touch.clientX === 'number' ? touch.clientX : 0
      const ty = typeof touch.clientY === 'number' ? touch.clientY : 0
      const unlinkedIdx = findUnlinkedIndex(activeTouches, 'touchId', touchTarget)
      if (unlinkedIdx !== -1) {
        activeTouches[unlinkedIdx].touchId = touch.identifier
      } else {
        const record = createPress(touchTarget, 'touch', null, touch.identifier, tx, ty)
        applyDisplacedDisabledGuardToFreshPress(record, touchTarget, tx, ty)
        activeTouches.push(record)
      }
    }
  } else if (!activeTouches.some((p) => p.kind === 'touch')) {
    const record = createPress(event.target, 'touch', null, -1, 0, 0)
    activeTouches.push(record)
  }
  notifyHoldState()
}

function findInvalidActiveTouchesForMouseEvent(event: MouseEvent): PressRecord[] {
  const targetAction = describeAction(event.target)
  const targetIsEmergency = isEmergencyLinkAction(targetAction)
  return activeTouches.filter((rec) => {
    const scrollMoved =
      Math.abs(window.scrollY - rec.scrollY) > 4 ||
      Math.abs(window.scrollX - rec.scrollX) > 4
    const viewportMoved =
      window.innerWidth !== rec.width || window.innerHeight !== rec.height
    const shiftedOrDisconnected =
      rec.shifted ||
      scrollMoved ||
      viewportMoved ||
      (rec.downAction !== null && !rec.downAction.element.isConnected)
    // Never let an unrelated non-shifted keyboard-superseded field touch block
    // or poison mouse/AT events targeting an emergency link (e.g. standing 911).
    const supersededMatchesTarget = rec.supersededByKeyboardFocus && !targetIsEmergency
    return (
      (shiftedOrDisconnected || supersededMatchesTarget) &&
      isPressInvalidForTarget(rec, event.target)
    )
  })
}

function findInvalidTouchCompatForMouseEvent(event: MouseEvent): {
  invalid: boolean
  restoreFocus: HTMLElement | null
  preserveRestoreFocus: boolean
  matchedRecord: PressRecord | null
  matchedOrphan: boolean
} {
  const targetAction = describeAction(event.target)
  const inStandingHeader =
    targetAction !== null && targetAction.element.closest('#standing-safety') !== null

  // If a fresh valid settled touch explicitly matches this target, allow compat mouse events for it.
  for (let i = settledTouches.length - 1; i >= 0; i--) {
    const rec = settledTouches[i].record
    if (
      !isPressInvalidForTarget(rec, event.target) &&
      ((targetAction !== null && rec.upAction?.key === targetAction.key) ||
        (targetAction === null && rec.upAction === null && rec.downAction === null))
    ) {
      return {
        invalid: false,
        restoreFocus: null,
        preserveRestoreFocus: false,
        matchedRecord: rec,
        matchedOrphan: false,
      }
    }
  }

  for (let i = settledTouches.length - 1; i >= 0; i--) {
    const rec = settledTouches[i].record
    if (isPressInvalidForTarget(rec, event.target)) {
      const active = typeof document !== 'undefined' ? document.activeElement : null
      const fallbackActive =
        rec.supersededByKeyboardFocus &&
        active instanceof HTMLElement &&
        active !== document.body &&
        active.isConnected &&
        !targetsOverlap(event.target, active)
          ? active
          : null
      return {
        invalid: true,
        restoreFocus:
          rec.restoreFocusOnCompatBlur ??
          fallbackActive ??
          (rec.suppressCompatFocus ? currentProtectedFocus() : null),
        preserveRestoreFocus: rec.supersededByKeyboardFocus,
        matchedRecord: rec,
        matchedOrphan: false,
      }
    }
  }

  if (orphanTouchUp && isOrphanInvalidForTarget(orphanTouchUp, event.target, inStandingHeader)) {
    return {
      invalid: true,
      restoreFocus:
        orphanTouchUp.restoreFocusOnCompatBlur ??
        (orphanTouchUp.suppressCompatFocus ? currentProtectedFocus() : null),
      preserveRestoreFocus: false,
      matchedRecord: null,
      matchedOrphan: true,
    }
  }
  return {
    invalid: false,
    restoreFocus: null,
    preserveRestoreFocus: false,
    matchedRecord: null,
    matchedOrphan: false,
  }
}

function hasValidSettledTouchMatchForTarget(target: EventTarget | null): boolean {
  if (settledTouches.length === 0) return false
  const targetAction = describeAction(target)
  return settledTouches.some((entry) => {
    const rec = entry.record
    return (
      rec.kind === 'touch' &&
      !isPressInvalidForTarget(rec, target) &&
      ((targetAction !== null && rec.upAction?.key === targetAction.key) ||
        (targetAction === null && rec.upAction === null && rec.downAction === null))
    )
  })
}

function hasValidPenMatchForTarget(target: EventTarget | null): boolean {
  const targetAction = describeAction(target)
  const matchesValidPen = (rec: PressRecord) =>
    rec.kind === 'pen' &&
    !isPressInvalidForTarget(rec, target) &&
    (targetsOverlap(rec.downTarget, target) ||
      targetsOverlap(rec.upTarget, target) ||
      (targetAction !== null &&
        (rec.downAction?.key === targetAction.key || rec.upAction?.key === targetAction.key)) ||
      (targetAction === null && rec.downAction === null && rec.upAction === null))
  return (
    activeTouches.some(matchesValidPen) ||
    settledTouches.some((entry) => matchesValidPen(entry.record))
  )
}

function onMouseDown(event: MouseEvent) {
  if (event.button !== 0) return
  clearKeyboardNavForSettled()
  // If a fresh valid settled touch or active/settled pen press explicitly matches this
  // target while activeMouse already received its own mousedown or targets a distinct
  // element, let the touch/pen compat mousedown proceed untouched.
  if (
    activeMouse !== null &&
    (activeMouse.mouseDownSeen || !targetsOverlap(activeMouse.downTarget, event.target)) &&
    (hasValidSettledTouchMatchForTarget(event.target) || hasValidPenMatchForTarget(event.target))
  ) {
    return
  }
  // A fresh mouse pointerdown already set activeMouse: never let stale touch compat hijack it.
  if (activeMouse !== null) {
    activeMouse.mouseDownSeen = true
    if (activeMouse.suppressCompatFocus && event.cancelable) {
      event.preventDefault()
    }
    return
  }
  // If a fresh valid settled touch explicitly matches this target (e.g. finger tap on tel:911
  // while a disarmed pen rests on Send/textarea), let its compat mousedown proceed untouched.
  if (hasValidSettledTouchMatchForTarget(event.target)) {
    return
  }
  // W3C Pointer Events §10: primary pen emits a synchronous compat mousedown right after
  // pointerdown(pen). Handle it against active pen presses so it never creates a phantom
  // activeMouse or misclassifies a valid pen tap as stale touch compatibility.
  if (hasActivePenPress()) {
    const targetAction = describeAction(event.target)
    const targetIsEmergency = isEmergencyLinkAction(targetAction)
    const matchingValidPen = activeTouches.some(
      (p) => p.kind === 'pen' && !isPressInvalidForTarget(p, event.target),
    )
    if (matchingValidPen) {
      return
    }
    const invalidPens = activeTouches.filter(
      (p) => p.kind === 'pen' && isPressInvalidForTarget(p, event.target),
    )
    const allSupersededNonShifted =
      targetIsEmergency &&
      invalidPens.length > 0 &&
      invalidPens.every((rec) => {
        const scrollMoved =
          Math.abs(window.scrollY - rec.scrollY) > 4 ||
          Math.abs(window.scrollX - rec.scrollX) > 4
        const viewportMoved =
          window.innerWidth !== rec.width || window.innerHeight !== rec.height
        const shiftedOrDisconnected =
          rec.shifted ||
          scrollMoved ||
          viewportMoved ||
          (rec.downAction !== null && !rec.downAction.element.isConnected)
        return rec.supersededByKeyboardFocus && !shiftedOrDisconnected
      })
    if (!allSupersededNonShifted) {
      const matchingInvalidPen = invalidPens[invalidPens.length - 1] ?? null
      if (matchingInvalidPen) {
        setRecordCompatMouse(matchingInvalidPen, event.target)
        sawCompatMouseSinceTouchEndPrevent = true
        if (event.cancelable) event.preventDefault()
        if (matchingInvalidPen.suppressCompatFocus) {
          const active = typeof document !== 'undefined' ? document.activeElement : null
          const fallbackActive =
            matchingInvalidPen.supersededByKeyboardFocus &&
            active instanceof HTMLElement &&
            active !== document.body &&
            active.isConnected &&
            !targetsOverlap(event.target, active)
              ? active
              : null
          const restoreFocus =
            matchingInvalidPen.restoreFocusOnCompatBlur ??
            fallbackActive ??
            currentProtectedFocus()
          if (
            restoreFocus &&
            restoreFocus.isConnected &&
            (matchingInvalidPen.supersededByKeyboardFocus ||
              (protectedUrgentHeading !== null && protectedUrgentHeading.isConnected))
          ) {
            if (isActiveDeliberateOtherControl(restoreFocus, event.target)) {
              const preserve = document.activeElement as HTMLElement
              clearStaleFocusGuard()
              inInvalidCompatMouseSequence = true
              armStaleFocusGuard(preserve, 0)
              queueMicrotask(() => {
                restoreStaleFocusIfLost(preserve)
              })
            } else {
              inInvalidCompatMouseSequence = true
              armStaleFocusGuard(restoreFocus, 0)
              queueMicrotask(() => {
                restoreStaleFocusIfLost(restoreFocus)
              })
            }
          }
        }
      }
      return
    }
  }
  if (isAwaitingTouchCompat()) {
    const compat = findInvalidTouchCompatForMouseEvent(event)
    if (compat.matchedRecord) {
      setRecordCompatMouse(compat.matchedRecord, event.target)
    } else if (compat.matchedOrphan && orphanTouchUp) {
      orphanTouchUp.compatMouseTarget = event.target
    }
    if (compat.invalid) {
      sawCompatMouseSinceTouchEndPrevent = true
      if (event.cancelable) event.preventDefault()
      if (
        compat.restoreFocus &&
        compat.restoreFocus.isConnected &&
        (compat.preserveRestoreFocus || (protectedUrgentHeading !== null && protectedUrgentHeading.isConnected))
      ) {
        if (isActiveDeliberateOtherControl(compat.restoreFocus, event.target)) {
          // AT (e.g. VoiceOver) already moved focus onto a deliberate protected control
          // without keydown: prevent compat mousedown and preserve that control instead
          // of yanking focus back to urgentHeading.
          const preserve = document.activeElement as HTMLElement
          clearStaleFocusGuard()
          inInvalidCompatMouseSequence = true
          armStaleFocusGuard(preserve, 0)
          queueMicrotask(() => {
            restoreStaleFocusIfLost(preserve)
          })
        } else {
          inInvalidCompatMouseSequence = true
          armStaleFocusGuard(compat.restoreFocus, 0)
          queueMicrotask(() => {
            restoreStaleFocusIfLost(compat.restoreFocus)
          })
        }
      } else if (
        deliberateKeyboardFocusElement !== null &&
        deliberateKeyboardFocusElement.isConnected &&
        document.activeElement === deliberateKeyboardFocusElement
      ) {
        const preserve = deliberateKeyboardFocusElement
        inInvalidCompatMouseSequence = true
        armStaleFocusGuard(preserve, 0)
        queueMicrotask(() => {
          restoreStaleFocusIfLost(preserve)
        })
      }
    }
    return
  }
  const invalidActive = findInvalidActiveTouchesForMouseEvent(event)
  if (invalidActive.length > 0) {
    for (const rec of invalidActive) setRecordCompatMouse(rec, event.target)
    if (event.cancelable) event.preventDefault()
    return
  }
  clearUrgentFocusProtection()
  if (!servedFallbackMain()) {
    if (!sawStartupFallback) clearPreLoadFlags()
    else {
      preLoadMousePressPossible = false
      preLoadBareClickPossible = false
    }
  }
  clearSettledMouse()
  clearOrphanMouse()
  activeMouse = createPress(event.target, 'mouse', null, null, event.clientX, event.clientY)
  activeMouse.mouseDownSeen = true
  applyDisplacedDisabledGuardToFreshPress(activeMouse, event.target, event.clientX, event.clientY)
  notifyHoldState()
}

function createOrphan(kind: PressKind, target: EventTarget | null, pointerId: number | null): OrphanUp {
  const disconnectedTarget = target instanceof Node && !target.isConnected
  const el = disconnectedTarget ? null : elementOfTarget(target)
  const upAction = el ? describeAction(el) : null
  const scrollChanged = scrollChangedSinceStartup()
  const viewportChanged = viewportChangedSinceStartup()
  const headerGeometryChanged = standingHeaderGeometryChanged(upAction)
  const orphan: OrphanUp = {
    kind,
    pointerId,
    upAction,
    upTarget: target instanceof Node ? target : null,
    sawUpTarget: target instanceof Node,
    targetMismatch: disconnectedTarget,
    scrollChanged,
    viewportChanged,
    scrollX: window.scrollX,
    scrollY: window.scrollY,
    width: window.innerWidth,
    height: window.innerHeight,
    rootReplaced: isFallbackReplacedNow(),
    headerGeometryChanged,
    // For touch, fail closed until onTouchEnd verifies connected touchstart targets (W3C Touch Events §5.6).
    // For mouse/pen, W3C UI Events §5.3.2 only dispatches a click on an <a> inside permanent #standing-safety
    // when mousedown and mouseup hit that exact connected link, so an unchanged connected standing link is safe.
    verifiedConnectedStandingLink:
      (kind === 'mouse' || kind === 'pen') &&
      !disconnectedTarget &&
      isConnectedPermanentStandingLinkNode(target) &&
      !scrollChanged &&
      !viewportChanged &&
      !headerGeometryChanged,
    touchEndPrevented: false,
    suppressCompatFocus: false,
    restoreFocusOnCompatBlur: null,
    upFocusGen: focusGeneration,
    compatMouseTarget: null,
  }
  if (protectedUrgentHeading !== null && protectedUrgentHeading.isConnected && !isConnectedStandingEmergencyOrphan(orphan)) {
    orphan.suppressCompatFocus = true
    orphan.verifiedConnectedStandingLink = false
    if (!hasValidEmergencyPress()) {
      const restore = currentProtectedFocus()
      orphan.restoreFocusOnCompatBlur = restore
      if (restore) armStaleFocusGuard(restore, 0)
    }
  }
  return orphan
}

function mergeOrphanUpTarget(orphan: OrphanUp, target: EventTarget | null) {
  orphan.upFocusGen = focusGeneration
  if (target instanceof Node && !target.isConnected) {
    orphan.targetMismatch = true
    orphan.verifiedConnectedStandingLink = false
    return
  }
  const el = elementOfTarget(target)
  if (!el) return
  const nextAction = describeAction(el)
  if (!orphan.sawUpTarget) {
    orphan.sawUpTarget = true
    orphan.upAction = nextAction
    orphan.upTarget = target instanceof Node ? target : null
    return
  }
  const prevKey = orphan.upAction?.key ?? null
  const nextKey = nextAction?.key ?? null
  if (prevKey !== nextKey) {
    orphan.targetMismatch = true
    orphan.verifiedConnectedStandingLink = false
  } else if (
    orphan.upAction &&
    nextAction &&
    orphan.upAction.element !== nextAction.element &&
    orphan.upAction.element.isConnected
  ) {
    orphan.targetMismatch = true
    orphan.verifiedConnectedStandingLink = false
  }
}

function onPointerUp(event: PointerEvent) {
  clearKeyboardNavForSettled()
  const pid = pointerIdOf(event)
  if (isTouchPointer(event)) {
    const pressKind: PressKind = event.pointerType === 'pen' ? 'pen' : 'touch'
    let idx = activeTouches.findIndex((p) => p.pointerId === pid)
    if (idx === -1 && pid !== null && pressKind === 'touch') {
      idx = findUnlinkedIndex(activeTouches, 'pointerId', event.target)
      if (idx !== -1) activeTouches[idx].pointerId = pid
    }
    if (idx !== -1) {
      const [record] = activeTouches.splice(idx, 1)
      record.pointerUpSeen = true
      recordPressUpTarget(record, event.target, event.clientX, event.clientY)
      if (record.displacedDisabledArmed) armDisplacedDisabledGuard(record)
      settleTouchRecord(record)
      notifyHoldState()
      return
    }
    if (pid !== null) {
      let settledMatch: SettledTouch | undefined
      for (let i = settledTouches.length - 1; i >= 0; i--) {
        if (settledTouches[i].record.pointerId === pid && !settledTouches[i].record.pointerUpSeen) {
          settledMatch = settledTouches[i]
          break
        }
      }
      if (!settledMatch && pressKind === 'touch') {
        const unlinkedIdx = findUnlinkedIndex(
          settledTouches.map((e) => e.record),
          'pointerId',
          event.target,
          (p) => !p.pointerUpSeen,
        )
        if (unlinkedIdx !== -1) {
          settledMatch = settledTouches[unlinkedIdx]
          settledMatch.record.pointerId = pid
        }
      }
      if (settledMatch) {
        settledMatch.record.pointerUpSeen = true
        recordPressUpTarget(settledMatch.record, event.target, event.clientX, event.clientY)
        if (settledMatch.record.displacedDisabledArmed) armDisplacedDisabledGuard(settledMatch.record)
        refreshSettledTouchEntry(settledMatch)
        return
      }
      if (settledTouches.some((e) => e.record.pointerId === pid && e.record.pointerUpSeen)) {
        return
      }
    } else if (settledTouches.length > 0) {
      const last = settledTouches[settledTouches.length - 1]
      if (!last.record.pointerUpSeen) {
        last.record.pointerUpSeen = true
        recordPressUpTarget(last.record, event.target, event.clientX, event.clientY)
        if (last.record.displacedDisabledArmed) armDisplacedDisabledGuard(last.record)
        refreshLastSettledTouch()
      }
      return
    }
    if (orphanTouchUp) {
      mergeOrphanUpTarget(orphanTouchUp, event.target)
      scheduleOrphanTouchRelease()
      return
    }
    if (!preLoadTouchPressPossible) return
    orphanTouchUp = createOrphan(pressKind, event.target, pid)
    scheduleOrphanTouchRelease()
    return
  }

  if (event.button !== 0) return
  if (activeMouse) {
    activeMouse.pointerUpSeen = true
    recordPressUpTarget(activeMouse, event.target, event.clientX, event.clientY)
    if (activeMouse.displacedDisabledArmed) armDisplacedDisabledGuard(activeMouse)
    settledMouse = activeMouse
    activeMouse = null
    scheduleSettledMouseRelease()
    notifyHoldState()
    return
  }
  if (settledMouse) {
    settledMouse.pointerUpSeen = true
    recordPressUpTarget(settledMouse, event.target, event.clientX, event.clientY)
    return
  }
  if (orphanMouseUp) {
    mergeOrphanUpTarget(orphanMouseUp, event.target)
    return
  }
  if (!preLoadMousePressPossible) return
  orphanMouseUp = createOrphan('mouse', event.target, pid)
  scheduleOrphanMouseRelease()
}

function onTouchEnd(event: TouchEvent) {
  clearKeyboardNavForSettled()
  let shouldPrevent = false
  const preventedRecords: PressRecord[] = []
  const unmatchedPreLoadTouches: Touch[] = []
  if (event.changedTouches && event.changedTouches.length > 0) {
    let matched = false
    let consumedCancelled = false
    for (const touch of Array.from(event.changedTouches)) {
      const target = touch.target ?? event.target
      const tx = typeof touch.clientX === 'number' ? touch.clientX : 0
      const ty = typeof touch.clientY === 'number' ? touch.clientY : 0
      const idx = activeTouches.findIndex((p) => p.kind === 'touch' && p.touchId === touch.identifier)
      if (idx !== -1) {
        const [record] = activeTouches.splice(idx, 1)
        record.touchId = null
        record.touchEndSeen = true
        recordPressUpTarget(record, target, tx, ty)
        if (record.displacedDisabledArmed) armDisplacedDisabledGuard(record)
        settleTouchRecord(record)
        if (isPressInvalidForTarget(record, target)) {
          shouldPrevent = true
          preventedRecords.push(record)
        }
        matched = true
        continue
      }
      // Scan newest-first, preferring target/action overlap and !touchEndSeen so an
      // earlier detached-button Tap 1 (missed touchend, reused touch.identifier=0)
      // never hijacks or cancels an immediate Tap 2 on standing or heading tel:911.
      const touchTargetAction = describeAction(target)
      let settledMatch: SettledTouch | undefined
      for (let i = settledTouches.length - 1; i >= 0; i--) {
        const rec = settledTouches[i].record
        if (
          rec.kind === 'touch' &&
          rec.touchId === touch.identifier &&
          !rec.touchEndSeen &&
          (targetsOverlap(rec.downTarget, target) ||
            targetsOverlap(rec.upTarget, target) ||
            (touchTargetAction !== null &&
              (rec.downAction?.key === touchTargetAction.key ||
                rec.upAction?.key === touchTargetAction.key)))
        ) {
          settledMatch = settledTouches[i]
          break
        }
      }
      if (!settledMatch) {
        for (let i = settledTouches.length - 1; i >= 0; i--) {
          const rec = settledTouches[i].record
          if (rec.kind === 'touch' && rec.touchId === touch.identifier && !rec.touchEndSeen) {
            settledMatch = settledTouches[i]
            break
          }
        }
      }
      if (settledMatch) {
        settledMatch.record.touchId = null
        settledMatch.record.touchEndSeen = true
        recordPressUpTarget(settledMatch.record, target, tx, ty)
        if (settledMatch.record.displacedDisabledArmed) armDisplacedDisabledGuard(settledMatch.record)
        refreshSettledTouchEntry(settledMatch)
        if (isPressInvalidForTarget(settledMatch.record, target)) {
          shouldPrevent = true
          preventedRecords.push(settledMatch.record)
        }
        matched = true
        continue
      }
      const unlinkedActiveIdx = findUnlinkedIndex(activeTouches, 'touchId', target)
      if (unlinkedActiveIdx !== -1) {
        const [record] = activeTouches.splice(unlinkedActiveIdx, 1)
        record.touchId = null
        record.touchEndSeen = true
        recordPressUpTarget(record, target, tx, ty)
        if (record.displacedDisabledArmed) armDisplacedDisabledGuard(record)
        settleTouchRecord(record)
        if (isPressInvalidForTarget(record, target)) {
          shouldPrevent = true
          preventedRecords.push(record)
        }
        matched = true
        continue
      }
      const unlinkedSettledIdx = findUnlinkedIndex(
        settledTouches.map((e) => e.record),
        'touchId',
        target,
        (p) => !p.touchEndSeen,
      )
      if (unlinkedSettledIdx !== -1) {
        const entry = settledTouches[unlinkedSettledIdx]
        entry.record.touchId = null
        entry.record.touchEndSeen = true
        recordPressUpTarget(entry.record, target, tx, ty)
        if (entry.record.displacedDisabledArmed) armDisplacedDisabledGuard(entry.record)
        refreshSettledTouchEntry(entry)
        if (isPressInvalidForTarget(entry.record, target)) {
          shouldPrevent = true
          preventedRecords.push(entry.record)
        }
        matched = true
        continue
      }
      if (cancelledPostMountTouchIds.delete(touch.identifier)) {
        consumedCancelled = true
        continue
      }
      unmatchedPreLoadTouches.push(touch)
    }
    if (event.touches && event.touches.length === 0) {
      for (let i = activeTouches.length - 1; i >= 0; i--) {
        if (activeTouches[i].kind === 'touch' && activeTouches[i].touchId === null) {
          const [record] = activeTouches.splice(i, 1)
          record.touchEndSeen = true
          recordPressUpTarget(record, event.target)
          settleTouchRecord(record)
          if (isPressInvalidForTarget(record, event.target)) {
            shouldPrevent = true
            preventedRecords.push(record)
          }
          matched = true
        }
      }
    }
    const hasUnmatchedPreLoad = unmatchedPreLoadTouches.length > 0
    if (matched || consumedCancelled) {
      notifyHoldState()
      if (shouldPrevent) {
        preventInvalidTouchEnd(event)
        if (event.defaultPrevented) {
          for (const rec of preventedRecords) rec.touchEndPrevented = true
        }
      }
      if (!hasUnmatchedPreLoad) return
    }
  } else {
    let lastActiveTouchIdx = -1
    for (let i = activeTouches.length - 1; i >= 0; i--) {
      if (activeTouches[i].kind === 'touch') {
        lastActiveTouchIdx = i
        break
      }
    }
    if (lastActiveTouchIdx !== -1) {
      const [record] = activeTouches.splice(lastActiveTouchIdx, 1)
      record.touchId = null
      record.touchEndSeen = true
      recordPressUpTarget(record, event.target)
      if (record.displacedDisabledArmed) armDisplacedDisabledGuard(record)
      settleTouchRecord(record)
      notifyHoldState()
      if (isPressInvalidForTarget(record, event.target)) {
        preventInvalidTouchEnd(event)
        if (event.defaultPrevented) record.touchEndPrevented = true
      }
      return
    }
    let lastSettledTouch: SettledTouch | undefined
    for (let i = settledTouches.length - 1; i >= 0; i--) {
      if (settledTouches[i].record.kind === 'touch' && !settledTouches[i].record.touchEndSeen) {
        lastSettledTouch = settledTouches[i]
        break
      }
    }
    if (lastSettledTouch) {
      lastSettledTouch.record.touchId = null
      lastSettledTouch.record.touchEndSeen = true
      recordPressUpTarget(lastSettledTouch.record, event.target)
      if (lastSettledTouch.record.displacedDisabledArmed) {
        armDisplacedDisabledGuard(lastSettledTouch.record)
      }
      refreshSettledTouchEntry(lastSettledTouch)
      if (isPressInvalidForTarget(lastSettledTouch.record, event.target)) {
        preventInvalidTouchEnd(event)
        if (event.defaultPrevented) lastSettledTouch.record.touchEndPrevented = true
      }
      return
    }
  }
  // Per W3C Touch Events §5.6, touchend's target (and changedTouches[].target)
  // is always the original touchstart node — even if React removed it from #root.
  // A genuine stationary tap on permanent standing-header tel:911 (outside #root)
  // keeps target.isConnected === true with zero scroll/viewport/font/rect shift,
  // whereas any press started on a replaced #root fallback node is disconnected.
  const orphanSourceTouches: Touch[] =
    unmatchedPreLoadTouches.length > 0
      ? unmatchedPreLoadTouches
      : event.changedTouches && event.changedTouches.length > 0
        ? Array.from(event.changedTouches)
        : []
  const touchEndTargets: EventTarget[] =
    orphanSourceTouches.length > 0
      ? orphanSourceTouches.map((t) => t.target ?? event.target).filter((t): t is EventTarget => t !== null)
      : event.target !== null
        ? [event.target]
        : []
  const primaryTouchTarget = touchEndTargets[0] ?? event.target
  const anyDisconnected = touchEndTargets.some((t) => !(t instanceof Node) || !t.isConnected)
  const allConnectedStandingLink =
    touchEndTargets.length > 0 &&
    touchEndTargets.every((t) => isConnectedPermanentStandingLinkNode(t)) &&
    (unmatchedPreLoadTouches.length > 0 || event.target === null || isConnectedPermanentStandingLinkNode(event.target))
  const targetAction = anyDisconnected ? null : describeAction(primaryTouchTarget)
  const inStandingHeader =
    targetAction !== null && targetAction.element.closest('#standing-safety') !== null
  const canVerifyStationaryStandingLink = (orphan: OrphanUp) =>
    allConnectedStandingLink &&
    !anyDisconnected &&
    !orphan.targetMismatch &&
    !orphan.suppressCompatFocus &&
    !orphan.scrollChanged &&
    !orphan.viewportChanged &&
    !orphan.headerGeometryChanged &&
    !scrollChangedSinceStartup() &&
    !viewportChangedSinceStartup() &&
    !standingHeaderGeometryChanged(orphan.upAction)
  if (orphanTouchUp) {
    if (anyDisconnected) {
      orphanTouchUp.targetMismatch = true
      orphanTouchUp.verifiedConnectedStandingLink = false
    } else {
      mergeOrphanUpTarget(orphanTouchUp, primaryTouchTarget)
      if (canVerifyStationaryStandingLink(orphanTouchUp)) {
        orphanTouchUp.verifiedConnectedStandingLink = true
      }
    }
    scheduleOrphanTouchRelease()
    if (isOrphanInvalidForTarget(orphanTouchUp, primaryTouchTarget, inStandingHeader)) {
      preventInvalidTouchEnd(event)
      if (event.defaultPrevented) orphanTouchUp.touchEndPrevented = true
    }
    return
  }
  if (!preLoadTouchPressPossible) return
  orphanTouchUp = createOrphan('touch', primaryTouchTarget, null)
  if (anyDisconnected) {
    orphanTouchUp.targetMismatch = true
    orphanTouchUp.verifiedConnectedStandingLink = false
  } else if (canVerifyStationaryStandingLink(orphanTouchUp)) {
    orphanTouchUp.verifiedConnectedStandingLink = true
  }
  scheduleOrphanTouchRelease()
  if (isOrphanInvalidForTarget(orphanTouchUp, primaryTouchTarget, inStandingHeader)) {
    preventInvalidTouchEnd(event)
    if (event.defaultPrevented) orphanTouchUp.touchEndPrevented = true
  }
}

function onMouseUp(event: MouseEvent) {
  if (event.button !== 0) return
  clearKeyboardNavForSettled()
  // If a fresh valid settled touch or active/settled pen press explicitly matches this
  // target while activeMouse has a pointerId (so its own release arrives via pointerup)
  // or targets a distinct control, let the touch/pen compat mouseup proceed untouched
  // without turning activeMouse into a poisoned settledMouse.
  if (
    activeMouse !== null &&
    (activeMouse.pointerId !== null || !targetsOverlap(activeMouse.downTarget, event.target)) &&
    (hasValidSettledTouchMatchForTarget(event.target) || hasValidPenMatchForTarget(event.target))
  ) {
    return
  }
  if (activeMouse) {
    recordPressUpTarget(activeMouse, event.target, event.clientX, event.clientY)
    if (activeMouse.displacedDisabledArmed) armDisplacedDisabledGuard(activeMouse)
    settledMouse = activeMouse
    activeMouse = null
    scheduleSettledMouseRelease()
    notifyHoldState()
    if (settledMouse.suppressCompatFocus && event.cancelable) event.preventDefault()
    if (
      settledMouse.restoreFocusOnCompatBlur &&
      !isActiveDeliberateOtherControl(settledMouse.restoreFocusOnCompatBlur, event.target)
    ) {
      restoreStaleFocusIfLost(settledMouse.restoreFocusOnCompatBlur)
    }
    return
  }
  // A fresh mouse pointerup already set settledMouse: handle it before stale touch compat.
  if (settledMouse) {
    recordPressUpTarget(settledMouse, event.target, event.clientX, event.clientY)
    if (settledMouse.suppressCompatFocus && event.cancelable) event.preventDefault()
    if (
      settledMouse.restoreFocusOnCompatBlur &&
      !isActiveDeliberateOtherControl(settledMouse.restoreFocusOnCompatBlur, event.target)
    ) {
      restoreStaleFocusIfLost(settledMouse.restoreFocusOnCompatBlur)
    }
    return
  }
  // If a fresh valid settled touch explicitly matches this target (e.g. finger tap on tel:911
  // while an invalid pen rests or settled on Send/tel:911), let its compat mouseup proceed untouched.
  if (hasValidSettledTouchMatchForTarget(event.target)) {
    return
  }
  // W3C Pointer Events §10: primary pen emits a synchronous compat mouseup right after
  // pointerup(pen). Handle it against pen presses so it never spawns a phantom orphanMouseUp
  // or stamps stale touch compatMouseTarget onto the pen's target.
  if (hasActivePenPress() || hasSettledPenPress()) {
    const targetAction = describeAction(event.target)
    const penMatches = (p: PressRecord) =>
      p.kind === 'pen' &&
      (targetsOverlap(p.upTarget, event.target) ||
        targetsOverlap(p.downTarget, event.target) ||
        (targetAction !== null &&
          (p.upAction?.key === targetAction.key || p.downAction?.key === targetAction.key)))
    let matchedPen: PressRecord | null = null
    for (let i = settledTouches.length - 1; i >= 0; i--) {
      if (penMatches(settledTouches[i].record)) {
        matchedPen = settledTouches[i].record
        break
      }
    }
    if (!matchedPen) {
      for (let i = activeTouches.length - 1; i >= 0; i--) {
        if (penMatches(activeTouches[i])) {
          matchedPen = activeTouches[i]
          break
        }
      }
    }
    if (matchedPen) {
      if (isPressInvalidForTarget(matchedPen, event.target)) {
        setRecordCompatMouse(matchedPen, event.target)
        if (event.cancelable) event.preventDefault()
        if (
          matchedPen.restoreFocusOnCompatBlur &&
          matchedPen.restoreFocusOnCompatBlur.isConnected &&
          !isActiveDeliberateOtherControl(matchedPen.restoreFocusOnCompatBlur, event.target)
        ) {
          restoreStaleFocusIfLost(matchedPen.restoreFocusOnCompatBlur)
        }
      }
      return
    }
  }
  if (isAwaitingTouchCompat()) {
    const compat = findInvalidTouchCompatForMouseEvent(event)
    if (compat.matchedRecord) {
      setRecordCompatMouse(compat.matchedRecord, event.target)
    } else if (compat.matchedOrphan && orphanTouchUp) {
      orphanTouchUp.compatMouseTarget = event.target
    }
    if (compat.invalid) {
      if (event.cancelable) event.preventDefault()
      if (
        compat.restoreFocus &&
        compat.restoreFocus.isConnected &&
        (compat.preserveRestoreFocus || (protectedUrgentHeading !== null && protectedUrgentHeading.isConnected)) &&
        !isActiveDeliberateOtherControl(compat.restoreFocus, event.target)
      ) {
        restoreStaleFocusIfLost(compat.restoreFocus)
      } else if (
        deliberateKeyboardFocusElement !== null &&
        deliberateKeyboardFocusElement.isConnected &&
        releasingStaleFocusTarget === deliberateKeyboardFocusElement
      ) {
        restoreStaleFocusIfLost(deliberateKeyboardFocusElement)
      }
    }
    return
  }
  const invalidActive = findInvalidActiveTouchesForMouseEvent(event)
  if (invalidActive.length > 0) {
    for (const rec of invalidActive) setRecordCompatMouse(rec, event.target)
    if (event.cancelable) event.preventDefault()
    return
  }
  if (orphanMouseUp) {
    mergeOrphanUpTarget(orphanMouseUp, event.target)
    return
  }
  if (!preLoadMousePressPossible) return
  orphanMouseUp = createOrphan('mouse', event.target, null)
  scheduleOrphanMouseRelease()
}

function onPointerCancel(event: PointerEvent) {
  const pid = pointerIdOf(event)
  if (isTouchPointer(event)) {
    const pressKind: PressKind = event.pointerType === 'pen' ? 'pen' : 'touch'
    const beforeActive = activeTouches.length
    activeTouches = activeTouches.filter((p) => {
      if (p.pointerId === pid) {
        if (p.kind === 'touch' && p.touchId !== null) {
          cancelledPostMountTouchIds.add(p.touchId)
        }
        clearRecordCompatMouse(p)
        return false
      }
      return true
    })
    const removed = beforeActive - activeTouches.length
    // Never erase settledTouches on pointercancel: a record only enters settledTouches
    // after pointerup or touchend already fired, so any pointercancel belongs to an
    // active (un-lifted) press or a reused-pointerId Tap 2 (W3C Pointer Events §5.2.6).
    if (removed === 0 && pid !== null && pressKind === 'touch') {
      const unlinkedIdx = findUnlinkedIndex(activeTouches, 'pointerId', event.target)
      if (unlinkedIdx !== -1) {
        const unlinked = activeTouches[unlinkedIdx]
        if (unlinked.kind === 'touch' && unlinked.touchId !== null) {
          cancelledPostMountTouchIds.add(unlinked.touchId)
        }
        clearRecordCompatMouse(unlinked)
        activeTouches.splice(unlinkedIdx, 1)
      }
    }
    releaseStaleFocusGuardIfDone()
    notifyHoldState()
    return
  }
  if (activeMouse && (activeMouse.pointerId === null || activeMouse.pointerId === pid)) {
    activeMouse = null
  }
  clearSettledMouse()
  clearOrphanMouse()
  releaseStaleFocusGuardIfDone()
  notifyHoldState()
}

function onPointerMove(event: PointerEvent) {
  if (isTouchPointer(event)) return
  if (activeMouse && typeof event.buttons === 'number' && (event.buttons & 1) === 0) {
    activeMouse = null
    releaseStaleFocusGuardIfDone()
    notifyHoldState()
  }
}

function onMouseMove(event: MouseEvent) {
  if (activeMouse && typeof event.buttons === 'number' && (event.buttons & 1) === 0) {
    activeMouse = null
    releaseStaleFocusGuardIfDone()
    notifyHoldState()
  }
}

function onTouchCancel(event: TouchEvent) {
  if (event.changedTouches && event.changedTouches.length > 0) {
    const changed = Array.from(event.changedTouches)
    const ids = new Set(changed.map((t) => t.identifier))
    for (const id of ids) cancelledPostMountTouchIds.delete(id)
    let matchedCount = 0
    activeTouches = activeTouches.filter((p) => {
      if (p.kind === 'touch' && p.touchId !== null && ids.has(p.touchId)) {
        clearRecordCompatMouse(p)
        matchedCount += 1
        return false
      }
      return true
    })
    // Never erase already-lifted settledTouches (pointerUpSeen || touchEndSeen) on
    // touchcancel: a detached-button Tap 1 can settle via pointerup without touchend,
    // and a reused-identifier Tap 2 cancel must never delete Tap 1's settled guard.
    let unmatched = changed.length - matchedCount
    if (unmatched > 0) {
      const noTouchesRemain = Boolean(event.touches && event.touches.length === 0)
      for (let i = activeTouches.length - 1; i >= 0 && (unmatched > 0 || noTouchesRemain); i--) {
        if (activeTouches[i].kind === 'touch' && activeTouches[i].touchId === null) {
          clearRecordCompatMouse(activeTouches[i])
          activeTouches.splice(i, 1)
          unmatched -= 1
        }
      }
    }
  } else {
    cancelledPostMountTouchIds.clear()
    activeTouches = activeTouches.filter((p) => {
      if (p.kind === 'touch') {
        clearRecordCompatMouse(p)
        return false
      }
      return true
    })
    for (let i = settledTouches.length - 1; i >= 0; i--) {
      const rec = settledTouches[i].record
      if (rec.kind === 'touch' && !rec.pointerUpSeen && !rec.touchEndSeen) {
        clearTimeout(settledTouches[i].timer)
        clearRecordCompatMouse(rec)
        settledTouches.splice(i, 1)
      }
    }
  }
  releaseStaleFocusGuardIfDone()
  notifyHoldState()
}

function onPressCancel() {
  clearDisplacedDisabledGuard()
  clearPendingKeyboardFocusNav()
  deliberateKeyboardFocusElement = null
  clearRecordCompatMouse(activeMouse)
  activeMouse = null
  for (const rec of activeTouches) clearRecordCompatMouse(rec)
  activeTouches = []
  cancelledPostMountTouchIds.clear()
  clearSettledMouse()
  clearSettledTouches()
  clearOrphanMouse()
  clearOrphanTouch()
  clearStaleFocusGuard()
  // Window blur / visibility hide cancels any in-flight pointer contact, so a
  // pre-load press started before module load can no longer remain held afterward.
  if (!servedFallbackMain()) {
    clearPreLoadFlags()
  }
  notifyHoldState()
}

function onKeyDown(event: KeyboardEvent) {
  // Never clear settledTouches on keydown: non-pointer keyboard clicks are
  // bypassed directly in onClickCapture while delayed touch compat clicks stay guarded.
  if (
    event.key !== 'Shift' &&
    event.key !== 'Control' &&
    event.key !== 'Alt' &&
    event.key !== 'Meta'
  ) {
    focusGeneration += 1
    clearDisplacedDisabledGuard()
    clearUrgentFocusProtection(true)
    markKeyboardNavForSettled()
    if (!event.defaultPrevented) {
      if (event.key === 'Tab') {
        markPendingKeyboardFocusNav()
      } else if (
        event.key === 'ArrowUp' ||
        event.key === 'ArrowDown' ||
        event.key === 'ArrowLeft' ||
        event.key === 'ArrowRight' ||
        event.key === 'Home' ||
        event.key === 'End'
      ) {
        const inEditable =
          event.target instanceof Element &&
          event.target.closest('textarea, input, select, [contenteditable]') !== null
        if (!inEditable) {
          markPendingKeyboardFocusNav()
        }
      }
    }
    if (
      activeMouse !== null ||
      settledMouse !== null ||
      activeTouches.length > 0 ||
      settledTouches.length > 0
    ) {
      queueMicrotask(() => {
        const active = typeof document !== 'undefined' ? document.activeElement : null
        if (active instanceof HTMLElement && active !== document.body) {
          supersedeActivePressesOnFocusMove(active)
        }
      })
    }
    // Once post-mount keyboard interaction occurs, bare assistive clicks (e.g. VoiceOver VO+Space)
    // are no longer ambiguous with pre-load bare clicks. Never clear preLoadTouchPressPossible or
    // preLoadMousePressPossible here: an external keyboard action in an editor can coexist with
    // a held physical pre-load touch or mouse contact.
    if (!servedFallbackMain()) {
      preLoadBareClickPossible = false
    }
  }
  // An off-window mouse release cannot emit mouseup in-window; Escape/Tab unblocks
  // deferred layout while keeping the activeMouse click-safety record intact.
  if ((event.key === 'Escape' || event.key === 'Tab') && activeMouse) {
    activeMouse.deferralReleased = true
    releaseStaleFocusGuardIfDone()
    notifyHoldState()
  }
}

function markShiftedIfMoved(record: PressRecord, isResize: boolean) {
  if (isResize) {
    if (window.innerWidth !== record.width || window.innerHeight !== record.height) {
      record.shifted = true
    }
    return
  }
  if (
    Math.abs(window.scrollY - record.scrollY) > 4 ||
    Math.abs(window.scrollX - record.scrollX) > 4
  ) {
    record.shifted = true
  }
}

function markAllShiftedIfMoved(isResize: boolean) {
  if (activeMouse) markShiftedIfMoved(activeMouse, isResize)
  if (settledMouse) markShiftedIfMoved(settledMouse, isResize)
  for (const record of activeTouches) markShiftedIfMoved(record, isResize)
  for (const entry of settledTouches) markShiftedIfMoved(entry.record, isResize)
}

function onResize() {
  clearDisplacedDisabledGuard()
  markAllShiftedIfMoved(true)
  if (servedFallbackMain()) {
    if (!sawStartupFallback) {
      startupWidth = window.innerWidth
      startupHeight = window.innerHeight
    }
    sawStartupFallback = true
    fallbackWasReplaced = false
    setPreLoadFlags()
  }
}

function onScroll() {
  if (displacedDisabledGuard && displacedGuardScrollExceeded(displacedDisabledGuard)) {
    clearDisplacedDisabledGuard()
  }
  markAllShiftedIfMoved(false)
  if (servedFallbackMain()) {
    if (!sawStartupFallback) {
      startupScrollX = window.scrollX
      startupScrollY = window.scrollY
    }
    sawStartupFallback = true
    fallbackWasReplaced = false
    setPreLoadFlags()
  }
}

function onFocusIn(event: FocusEvent) {
  const target = event.target instanceof Element ? event.target : null
  const fallback = servedFallbackMain()
  if (target && fallback && fallback.contains(target)) {
    sawStartupFallback = true
    fallbackWasReplaced = false
    setPreLoadFlags()
    pendingFallbackFocus = { el: target, href: target.getAttribute('href') }
  } else if (target && target !== document.body) {
    if (!restoringFallbackFocus && !inInvalidCompatMouseSequence) {
      focusGeneration += 1
      if (target instanceof HTMLElement && pendingKeyboardFocusNav) {
        deliberateKeyboardFocusElement = target
        clearPendingKeyboardFocusNav()
      } else {
        deliberateKeyboardFocusElement = null
      }
    }
    pendingFallbackFocus = null
    if (target instanceof HTMLElement) {
      supersedeActivePressesOnFocusMove(target)
    }
    // Post-mount focus movement (e.g. VoiceOver swipe or keyboard focus onto a control)
    // means a subsequent bare click on that focused control is assistive activation, not
    // an unobserved pre-load press; preLoadPressPossible stays armed for real pointerup.
    if (!restoringFallbackFocus && !fallback) {
      preLoadBareClickPossible = false
    }
  }
}

function onFocusOut(event: FocusEvent) {
  const target = event.target
  if (
    deliberateKeyboardFocusElement !== null &&
    target === deliberateKeyboardFocusElement &&
    event.relatedTarget !== deliberateKeyboardFocusElement &&
    !inInvalidCompatMouseSequence &&
    !restoringFallbackFocus
  ) {
    deliberateKeyboardFocusElement = null
  }
  if (
    releasingStaleFocusTarget &&
    target === releasingStaleFocusTarget &&
    releasingStaleFocusTarget.isConnected
  ) {
    const expected = releasingStaleFocusTarget
    const related = event.relatedTarget
    if (
      !inInvalidCompatMouseSequence &&
      related instanceof HTMLElement &&
      related.closest('a[href^="tel:"], .safety-line') !== null
    ) {
      clearStaleFocusGuard()
    } else if (!(related instanceof HTMLElement && related === expected)) {
      queueMicrotask(() => {
        restoreStaleFocusIfLost(expected)
      })
    }
  }
  queueMicrotask(() => {
    if (
      pendingFallbackFocus?.el === target &&
      target instanceof Element &&
      target.isConnected
    ) {
      pendingFallbackFocus = null
    }
  })
}

function isPointerClick(event: MouseEvent): boolean {
  const pointerType =
    'pointerType' in event ? (event as PointerEvent).pointerType : ''
  if (pointerType === 'mouse' || pointerType === 'touch' || pointerType === 'pen') {
    return true
  }
  return (
    event.clientX !== 0 ||
    event.clientY !== 0 ||
    event.screenX !== 0 ||
    event.screenY !== 0
  )
}

function handleOrphanClick(
  orphan: OrphanUp,
  event: MouseEvent,
  clickAction: ActionDescriptor | null,
  inStandingHeader: boolean,
) {
  if (!clickAction) {
    if (orphan.suppressCompatFocus) {
      cancelClick(event, null, orphan.restoreFocusOnCompatBlur)
      releaseStaleFocusGuardIfDone()
    }
    return
  }
  if (orphan.kind === 'touch') {
    clearPreLoadFlags()
  } else {
    preLoadMousePressPossible = false
    preLoadBareClickPossible = false
  }
  const targetChanged = !orphanTargetMatchesClick(orphan, clickAction)
  const headerShifted =
    inStandingHeader &&
    (orphan.headerGeometryChanged || standingHeaderGeometryChanged(clickAction, event))
  const fallbackReplaced = orphan.rootReplaced || isFallbackReplacedNow()
  const scrollNowMoved =
    orphan.scrollChanged ||
    scrollChangedSinceStartup() ||
    Math.abs(window.scrollY - orphan.scrollY) > 4 ||
    Math.abs(window.scrollX - orphan.scrollX) > 4
  const viewportNowMoved =
    orphan.viewportChanged ||
    viewportChangedSinceStartup() ||
    window.innerWidth !== orphan.width ||
    window.innerHeight !== orphan.height
  if (
    orphan.verifiedConnectedStandingLink &&
    inStandingHeader &&
    !orphan.suppressCompatFocus &&
    !targetChanged &&
    !headerShifted &&
    !scrollNowMoved &&
    !viewportNowMoved
  ) {
    return
  }
  if (orphan.suppressCompatFocus || targetChanged || headerShifted || fallbackReplaced) {
    if (orphan.kind !== 'touch' && !inStandingHeader) clearPreLoadFlags()
    cancelClick(event, clickAction, orphan.restoreFocusOnCompatBlur)
    releaseStaleFocusGuardIfDone()
    return
  }
  if (inStandingHeader && !scrollNowMoved && !viewportNowMoved) {
    return
  }
  if (scrollNowMoved || viewportNowMoved) {
    if (orphan.kind !== 'touch' && !inStandingHeader) clearPreLoadFlags()
    cancelClick(event, clickAction, orphan.restoreFocusOnCompatBlur)
    releaseStaleFocusGuardIfDone()
  }
}

function handlePreLoadBareClick(
  event: MouseEvent,
  clickAction: ActionDescriptor | null,
  inStandingHeader: boolean,
  rawPointerType = '',
) {
  if (!preLoadBareClickPossible) return
  if (!clickAction) {
    if (!sawStartupFallback && !servedFallbackMain()) clearPreLoadFlags()
    return
  }
  if (isVoiceOverEmergencyActivation(clickAction, rawPointerType, false)) {
    return
  }
  if (!servedFallbackMain()) clearPreLoadFlags()
  const scrollMoved = scrollChangedSinceStartup()
  const viewportMoved = viewportChangedSinceStartup()
  const headerShifted = inStandingHeader && standingHeaderGeometryChanged(clickAction, event)
  const fallbackReplaced = isFallbackReplacedNow()
  if (inStandingHeader && !fallbackReplaced && !scrollMoved && !viewportMoved && !headerShifted) {
    return
  }
  if (fallbackReplaced || scrollMoved || viewportMoved || headerShifted) {
    cancelClick(event, clickAction)
  }
}

function isRecordShiftedNow(rec: PressRecord): boolean {
  return (
    rec.shifted ||
    Math.abs(window.scrollY - rec.scrollY) > 4 ||
    Math.abs(window.scrollX - rec.scrollX) > 4 ||
    window.innerWidth !== rec.width ||
    window.innerHeight !== rec.height
  )
}

function isVoiceOverEmergencyActivation(
  clickAction: ActionDescriptor | null,
  rawPointerType: string,
  hasMatchingCompatMouse: boolean,
): boolean {
  return (
    rawPointerType === '' &&
    clickAction !== null &&
    isTrueEmergencyLinkAction(clickAction) &&
    isFocusedAction(clickAction) &&
    !hasMatchingCompatMouse
  )
}

function isShiftedSettledTouchSameFocus(rec: PressRecord): boolean {
  return (
    !rec.touchEndPrevented &&
    !rec.supersededByKeyboardFocus &&
    focusGeneration === rec.upFocusGen &&
    isRecordShiftedNow(rec)
  )
}

function isOrphanShiftedLive(
  orphan: OrphanUp,
  clickAction: ActionDescriptor,
  event: MouseEvent,
  inStandingHeader: boolean,
): boolean {
  return (
    orphan.rootReplaced ||
    isFallbackReplacedNow() ||
    orphan.scrollChanged ||
    scrollChangedSinceStartup() ||
    Math.abs(window.scrollY - orphan.scrollY) > 4 ||
    Math.abs(window.scrollX - orphan.scrollX) > 4 ||
    orphan.viewportChanged ||
    viewportChangedSinceStartup() ||
    window.innerWidth !== orphan.width ||
    window.innerHeight !== orphan.height ||
    orphan.headerGeometryChanged ||
    (inStandingHeader && standingHeaderGeometryChanged(clickAction, event))
  )
}

function isSuspiciousTouchForFallbackMatch(
  rec: PressRecord,
  clickAction: ActionDescriptor | null,
  rawPointerType: string,
): boolean {
  if (clickAction && targetsOverlap(rec.compatMouseTarget, clickAction.element)) {
    return true
  }
  // Restrict VoiceOver VO+Space empty-pointerType assistive exemption strictly
  // to true emergency links (tel:911, Campus Safety, /emergency-help, #standing-safety)
  // with no compat mouse event or unshifted direct target match; consequential controls
  // and non-emergency Facilities (tel:555-0100) are never exempted.
  const shiftedWithoutNewFocus = isShiftedSettledTouchSameFocus(rec)
  if (
    rawPointerType === '' &&
    isTrueEmergencyLinkAction(clickAction) &&
    !shiftedWithoutNewFocus &&
    (isFocusedAction(clickAction) || (rec.touchEndPrevented && rec.upAction === null))
  ) {
    return false
  }
  return (
    isRecordShiftedNow(rec) ||
    rec.upTargetMismatch ||
    (rec.downAction !== null && !rec.downAction.element.isConnected) ||
    (rec.upTarget instanceof Node && !rec.upTarget.isConnected) ||
    (rec.upAction === null && (rec.disarmed || rec.suppressCompatFocus))
  )
}

function consumeValidPlainSettledTouch(
  pointerId: number | null,
  eventTarget: EventTarget | null,
): PressRecord | null {
  if (settledTouches.length === 0) return null
  const isValidPlain = (rec: PressRecord) =>
    !rec.disarmed &&
    !rec.suppressCompatFocus &&
    !rec.downDisabled &&
    rec.downAction === null &&
    rec.upAction === null

  if (pointerId !== null) {
    const exactIdx = settledTouches.findIndex(
      (entry) => entry.record.pointerId === pointerId && isValidPlain(entry.record),
    )
    if (exactIdx !== -1) {
      const [entry] = settledTouches.splice(exactIdx, 1)
      clearTimeout(entry.timer)
      return entry.record
    }
    const unlinkedIdx = settledTouches.findIndex(
      (entry) => entry.record.pointerId === null && isValidPlain(entry.record),
    )
    if (unlinkedIdx !== -1) {
      const [entry] = settledTouches.splice(unlinkedIdx, 1)
      clearTimeout(entry.timer)
      return entry.record
    }
    return null
  }
  for (let i = settledTouches.length - 1; i >= 0; i--) {
    const rec = settledTouches[i].record
    if (
      isValidPlain(rec) &&
      (targetsOverlap(rec.upTarget, eventTarget) || targetsOverlap(rec.downTarget, eventTarget))
    ) {
      const [entry] = settledTouches.splice(i, 1)
      clearTimeout(entry.timer)
      return entry.record
    }
  }
  for (let i = settledTouches.length - 1; i >= 0; i--) {
    if (isValidPlain(settledTouches[i].record)) {
      const [entry] = settledTouches.splice(i, 1)
      clearTimeout(entry.timer)
      return entry.record
    }
  }
  return null
}

function consumeSettledTouch(
  pointerId: number | null,
  clickAction: ActionDescriptor | null = null,
  event: MouseEvent | null = null,
  rawPointerType = '',
): PressRecord | null {
  if (settledTouches.length === 0) return null
  const eventTarget = event?.target ?? null
  if (pointerId !== null) {
    if (clickAction !== null) {
      // Scan newest-first for records with this pointerId that match this control:
      // a newer gesture reusing the same pointerId on the same target (e.g. shifted
      // Help -> Campus) supersedes an older abandoned unclicked press, while an
      // unrelated gesture on a different target (e.g. textarea tap after disarmed Send)
      // does not hide the matching earlier press.
      const matchesTarget = (rec: PressRecord) =>
        rec.upAction?.key === clickAction.key ||
        rec.altUpAction?.key === clickAction.key ||
        rec.downAction?.key === clickAction.key ||
        targetsOverlap(rec.upTarget, eventTarget)
      let newestMatchingIdx = -1
      for (let i = settledTouches.length - 1; i >= 0; i--) {
        const rec = settledTouches[i].record
        if (rec.pointerId === pointerId && matchesTarget(rec)) {
          newestMatchingIdx = i
          break
        }
      }
      // Never let an older abandoned valid press with the same pointerId mask a newer
      // genuinely shifted/mismatched/disconnected press (e.g. shifted Help -> <p> whose
      // compat click hit Send), while keeping an unrelated non-shifted disarmed plain press
      // (e.g. superseded <textarea>) from overriding a valid matching tel:911 tap.
      const hasValidMatch =
        newestMatchingIdx !== -1 &&
        event !== null &&
        !shouldCancelPressClick(settledTouches[newestMatchingIdx].record, event)
      let newerSuspiciousIdx = -1
      for (let i = settledTouches.length - 1; i > newestMatchingIdx; i--) {
        const rec = settledTouches[i].record
        if (rec.pointerId !== pointerId) continue
        if (
          hasValidMatch &&
          rec.touchEndPrevented &&
          !targetsOverlap(rec.compatMouseTarget, clickAction.element)
        ) {
          continue
        }
        const detachedUnrelatedMissedTouchEnd =
          hasValidMatch &&
          isTrueEmergencyLinkAction(clickAction) &&
          rec.kind === 'touch' &&
          !rec.touchEndSeen &&
          rec.downAction !== null &&
          !rec.downAction.element.isConnected &&
          !targetsOverlap(rec.compatMouseTarget, clickAction.element) &&
          rec.upAction?.key !== clickAction.key &&
          rec.altUpAction?.key !== clickAction.key &&
          !targetsOverlap(rec.upTarget, eventTarget)
        if (detachedUnrelatedMissedTouchEnd) {
          continue
        }
        if (!isSuspiciousTouchForFallbackMatch(rec, clickAction, rawPointerType)) continue
        const genuinelyShiftedOrMismatched =
          isRecordShiftedNow(rec) ||
          rec.upTargetMismatch ||
          targetsOverlap(rec.compatMouseTarget, clickAction.element) ||
          (rec.downAction !== null && !rec.downAction.element.isConnected) ||
          (rec.upTarget instanceof Node && !rec.upTarget.isConnected)
        if (!hasValidMatch || genuinelyShiftedOrMismatched) {
          newerSuspiciousIdx = i
          break
        }
      }
      const chosenIdx = newerSuspiciousIdx !== -1 ? newerSuspiciousIdx : newestMatchingIdx
      if (chosenIdx !== -1) {
        const rec = settledTouches[chosenIdx].record
        const isValidMatch =
          newerSuspiciousIdx === -1 && event !== null && !shouldCancelPressClick(rec, event)
        if (!isValidMatch) {
          const hasSettledCompatMouseForPid = settledTouches.some(
            (entry) =>
              targetsOverlap(entry.record.compatMouseTarget, clickAction.element) ||
              isShiftedSettledTouchSameFocus(entry.record),
          )
          if (isVoiceOverEmergencyActivation(clickAction, rawPointerType, hasSettledCompatMouseForPid)) {
            return null
          }
        }
        const [entry] = settledTouches.splice(chosenIdx, 1)
        clearTimeout(entry.timer)
        clearRecordCompatMouse(entry.record)
        return entry.record
      }
      // VoiceOver VO+Space on a focused emergency link (even with pointerId 0/-1 and
      // empty pointerType) must never be hijacked by an earlier invalid settled touch.
      const hasSettledCompatMouseForPid = settledTouches.some(
        (entry) =>
          targetsOverlap(entry.record.compatMouseTarget, clickAction.element) ||
          isShiftedSettledTouchSameFocus(entry.record),
      )
      if (isVoiceOverEmergencyActivation(clickAction, rawPointerType, hasSettledCompatMouseForPid)) {
        return null
      }
    }
    const idx = settledTouches.findIndex((entry) => entry.record.pointerId === pointerId)
    if (idx !== -1) {
      const [entry] = settledTouches.splice(idx, 1)
      clearTimeout(entry.timer)
      clearRecordCompatMouse(entry.record)
      return entry.record
    }
    // Fall back to matching a touchstart-only settled touch (pointerId === null).
    if (clickAction !== null) {
      if (event !== null) {
        for (let i = settledTouches.length - 1; i >= 0; i--) {
          const rec = settledTouches[i].record
          if (
            rec.pointerId === null &&
            (rec.upAction?.key === clickAction.key || targetsOverlap(rec.upTarget, eventTarget)) &&
            !shouldCancelPressClick(rec, event)
          ) {
            const [entry] = settledTouches.splice(i, 1)
            clearTimeout(entry.timer)
            clearRecordCompatMouse(entry.record)
            return entry.record
          }
        }
      }
      for (let i = settledTouches.length - 1; i >= 0; i--) {
        const rec = settledTouches[i].record
        if (
          rec.pointerId === null &&
          (rec.upAction?.key === clickAction.key ||
            targetsOverlap(rec.upTarget, eventTarget) ||
            isSuspiciousTouchForFallbackMatch(rec, clickAction, rawPointerType))
        ) {
          const [entry] = settledTouches.splice(i, 1)
          clearTimeout(entry.timer)
          clearRecordCompatMouse(entry.record)
          return entry.record
        }
      }
    }
    return null
  }
  if (clickAction !== null) {
    // Pass 1: prefer a valid matching settled touch so a concurrent stale touch
    // releasing over the same control cannot cancel a fresh deliberate tap.
    if (event !== null) {
      for (let i = settledTouches.length - 1; i >= 0; i--) {
        const rec = settledTouches[i].record
        if (
          (rec.upAction?.key === clickAction.key || targetsOverlap(rec.upTarget, eventTarget)) &&
          !shouldCancelPressClick(rec, event)
        ) {
          const [entry] = settledTouches.splice(i, 1)
          clearTimeout(entry.timer)
          clearRecordCompatMouse(entry.record)
          return entry.record
        }
      }
    }
    // VoiceOver VO+Space on a focused emergency link with no compat mouse event
    // on that link must never be hijacked by an earlier invalid settled touch
    // whose upAction happened to collide on the same actionKey (e.g. tel:911).
    const hasSettledCompatMouse = settledTouches.some(
      (entry) =>
        targetsOverlap(entry.record.compatMouseTarget, clickAction.element) ||
        isShiftedSettledTouchSameFocus(entry.record),
    )
    if (isVoiceOverEmergencyActivation(clickAction, rawPointerType, hasSettledCompatMouse)) {
      return null
    }
    // Pass 2: match an invalid/stale settled touch targeting this control.
    for (let i = settledTouches.length - 1; i >= 0; i--) {
      const rec = settledTouches[i].record
      if (
        rec.upAction?.key === clickAction.key ||
        rec.altUpAction?.key === clickAction.key ||
        targetsOverlap(rec.upTarget, eventTarget)
      ) {
        const [entry] = settledTouches.splice(i, 1)
        clearTimeout(entry.timer)
        clearRecordCompatMouse(entry.record)
        return entry.record
      }
    }
    // Pass 3: match only a shifted/disconnected/compat-matched settled touch whose
    // compat click landed on a substituted target (never blind splice(0, 1)).
    for (let i = settledTouches.length - 1; i >= 0; i--) {
      if (isSuspiciousTouchForFallbackMatch(settledTouches[i].record, clickAction, rawPointerType)) {
        const [entry] = settledTouches.splice(i, 1)
        clearTimeout(entry.timer)
        clearRecordCompatMouse(entry.record)
        return entry.record
      }
    }
  }
  return null
}

function consumeSettledTouchForStalePlainClick(pointerId: number | null): PressRecord | null {
  if (settledTouches.length === 0) return null
  if (pointerId !== null) {
    const idx = settledTouches.findIndex(
      (entry) =>
        (entry.record.pointerId === pointerId || entry.record.pointerId === null) &&
        (entry.record.suppressCompatFocus || entry.record.disarmed),
    )
    if (idx === -1) return null
    const [entry] = settledTouches.splice(idx, 1)
    clearTimeout(entry.timer)
    clearRecordCompatMouse(entry.record)
    return entry.record
  }
  for (let i = settledTouches.length - 1; i >= 0; i--) {
    const rec = settledTouches[i].record
    const liftedOffInteractive =
      rec.upAction === null || !(rec.upTarget instanceof Node && rec.upTarget.isConnected)
    if ((rec.suppressCompatFocus || rec.disarmed) && (liftedOffInteractive || rec.supersededByKeyboardFocus)) {
      const [entry] = settledTouches.splice(i, 1)
      clearTimeout(entry.timer)
      clearRecordCompatMouse(entry.record)
      return entry.record
    }
  }
  return null
}

function consumeActiveTouch(
  pointerId: number | null,
  clickAction: ActionDescriptor | null = null,
  eventTarget: EventTarget | null = null,
  rawPointerType = '',
): PressRecord | null {
  if (activeTouches.length === 0) return null
  const matchesFallbackActive = (record: PressRecord): boolean => {
    const hasCompatMouse =
      clickAction !== null && targetsOverlap(record.compatMouseTarget, clickAction.element)
    const shiftedWithoutNewFocus =
      focusGeneration === record.downFocusGen && isRecordShiftedNow(record)
    if (
      isVoiceOverEmergencyActivation(
        clickAction,
        rawPointerType,
        hasCompatMouse || shiftedWithoutNewFocus,
      )
    ) {
      return false
    }
    if (clickAction !== null && record.downAction?.key === clickAction.key) return true
    if (targetsOverlap(record.downTarget, eventTarget)) return true
    const scrollMoved =
      Math.abs(window.scrollY - record.scrollY) > 4 ||
      Math.abs(window.scrollX - record.scrollX) > 4
    const viewportMoved =
      window.innerWidth !== record.width || window.innerHeight !== record.height
    const shiftedOrDisconnected =
      record.shifted ||
      scrollMoved ||
      viewportMoved ||
      (record.downAction !== null && !record.downAction.element.isConnected)
    if (hasCompatMouse) {
      return shiftedOrDisconnected || record.disarmed
    }
    return shiftedOrDisconnected
  }
  if (pointerId !== null) {
    const idx = activeTouches.findIndex((record) => record.pointerId === pointerId)
    if (idx !== -1) {
      const record = activeTouches[idx]
      const hasCompatMouse =
        clickAction !== null && targetsOverlap(record.compatMouseTarget, clickAction.element)
      const matchesActiveTarget =
        (clickAction !== null && record.downAction?.key === clickAction.key) ||
        targetsOverlap(record.downTarget, eventTarget)
      const activeTargetedClick =
        hasCompatMouse ||
        (focusGeneration === record.downFocusGen &&
          (matchesActiveTarget || isRecordShiftedNow(record)))
      if (isVoiceOverEmergencyActivation(clickAction, rawPointerType, activeTargetedClick)) {
        return null
      }
      activeTouches.splice(idx, 1)
      return record
    }
    const unlinkedIdx = activeTouches.findIndex(
      (record) => record.pointerId === null && matchesFallbackActive(record),
    )
    if (unlinkedIdx !== -1) {
      const [record] = activeTouches.splice(unlinkedIdx, 1)
      return record
    }
    return null
  }
  for (let i = activeTouches.length - 1; i >= 0; i--) {
    if (matchesFallbackActive(activeTouches[i])) {
      const [matched] = activeTouches.splice(i, 1)
      return matched
    }
  }
  return null
}

function onClickCapture(event: MouseEvent) {
  const clickAction = describeAction(event.target)
  const inStandingHeader =
    clickAction !== null &&
    clickAction.element.closest('#standing-safety') !== null
  const rawPointerType =
    'pointerType' in event ? (event as PointerEvent).pointerType : ''
  const eventPointerId =
    'pointerId' in event && typeof (event as PointerEvent).pointerId === 'number'
      ? (event as PointerEvent).pointerId
      : null
  const pointerClick = isPointerClick(event)

  const handlePress = (press: PressRecord) => {
    clearRecordCompatMouse(press)
    notifyHoldState()
    queueMicrotask(() => {
      notifyHoldState()
    })
    if (shouldCancelPressClick(press, event)) {
      cancelClick(event, clickAction, press.restoreFocusOnCompatBlur, press.supersededByKeyboardFocus)
      releaseStaleFocusGuardIfDone()
      return
    }
    if (clickAction !== null && targetsOverlap(clickAction.element, document.activeElement)) {
      focusGeneration += 1
    }
    // Any deliberate non-cancelled post-mount press proves subsequent bare
    // assistive clicks (without pointerup) are safe to allow, while keeping
    // preLoadPressPossible armed for any real pre-load finger release.
    if (!servedFallbackMain()) {
      preLoadBareClickPossible = false
    }
  }

  // Explicit mouse click only consumes mouse tracking; never clears a held touch.
  if (rawPointerType === 'mouse') {
    if (settledMouse) {
      if (
        !clickAction &&
        settledMouse.downDisabled &&
        !settledMouse.disarmed &&
        settledMouse.downAction === null
      ) {
        cancelClick(event, null)
        return
      }
      const press = settledMouse
      clearSettledMouse()
      handlePress(press)
      return
    }
    if (orphanMouseUp) {
      const orphan = orphanMouseUp
      clearOrphanMouse()
      handleOrphanClick(orphan, event, clickAction, inStandingHeader)
      return
    }
    if (pointerClick && activeMouse) {
      const press = activeMouse
      activeMouse = null
      handlePress(press)
      return
    }
    if (pointerClick) {
      handlePreLoadBareClick(event, clickAction, inStandingHeader, rawPointerType)
    }
    return
  }

  // Explicit touch/pen click only consumes touch tracking.
  if (rawPointerType === 'touch' || rawPointerType === 'pen') {
    if (!clickAction) {
      const validPlain = consumeValidPlainSettledTouch(eventPointerId, event.target)
      if (validPlain) {
        handlePress(validPlain)
        return
      }
      const stalePlain = consumeSettledTouchForStalePlainClick(eventPointerId)
      if (stalePlain) {
        notifyHoldState()
        cancelClick(event, null, stalePlain.restoreFocusOnCompatBlur, stalePlain.supersededByKeyboardFocus)
        releaseStaleFocusGuardIfDone()
        return
      }
      if (orphanTouchUp?.suppressCompatFocus) {
        const orphan = orphanTouchUp
        clearOrphanTouch()
        handleOrphanClick(orphan, event, null, inStandingHeader)
        return
      }
      if (eventPointerId !== null) {
        const hasUndisarmedDisabledTouch = settledTouches.some(
          (entry) =>
            (entry.record.pointerId === eventPointerId || entry.record.pointerId === null) &&
            entry.record.downDisabled &&
            !entry.record.disarmed &&
            entry.record.downAction === null,
        )
        if (hasUndisarmedDisabledTouch) {
          cancelClick(event, null)
          return
        }
        const settled = consumeSettledTouch(eventPointerId, null, event, rawPointerType)
        if (settled) {
          handlePress(settled)
          return
        }
        const active = consumeActiveTouch(eventPointerId, null, event.target, rawPointerType)
        if (active) {
          handlePress(active)
          return
        }
      }
      if (pointerClick) {
        handlePreLoadBareClick(event, null, inStandingHeader, rawPointerType)
      }
      return
    }
    const settled = consumeSettledTouch(eventPointerId, clickAction, event, rawPointerType)
    if (settled) {
      handlePress(settled)
      return
    }
    if (orphanTouchUp) {
      const orphan = orphanTouchUp
      clearOrphanTouch()
      handleOrphanClick(orphan, event, clickAction, inStandingHeader)
      return
    }
    const active = consumeActiveTouch(eventPointerId, clickAction, event.target, rawPointerType)
    if (active) {
      handlePress(active)
      return
    }
    if (pointerClick) {
      handlePreLoadBareClick(event, clickAction, inStandingHeader, rawPointerType)
    }
    return
  }

  // Non-pointer keyboard clicks (Enter/Space) pass through without draining
  // active or settled touch compatibility state.
  if (!pointerClick) return

  // Legacy/compat or synthetic click without pointerType on plain non-interactive
  // elements (h1, textarea, label, checkbox) matches fresh valid plain touches FIRST
  // before stale/orphan plain-click cancellation, and never drains unrelated interactive touches.
  if (!clickAction) {
    if (
      settledMouse &&
      !settledMouse.disarmed &&
      !settledMouse.suppressCompatFocus &&
      !settledMouse.downDisabled
    ) {
      const press = settledMouse
      clearSettledMouse()
      handlePress(press)
      return
    }
    const validPlainTouch = consumeValidPlainSettledTouch(eventPointerId, event.target)
    if (validPlainTouch) {
      handlePress(validPlainTouch)
      return
    }
    const stalePlainTouch = consumeSettledTouchForStalePlainClick(eventPointerId)
    if (stalePlainTouch) {
      notifyHoldState()
      queueMicrotask(() => {
        notifyHoldState()
      })
      cancelClick(
        event,
        null,
        stalePlainTouch.restoreFocusOnCompatBlur,
        stalePlainTouch.supersededByKeyboardFocus,
      )
      releaseStaleFocusGuardIfDone()
      return
    }
    if (orphanTouchUp?.suppressCompatFocus) {
      const orphan = orphanTouchUp
      clearOrphanTouch()
      handleOrphanClick(orphan, event, null, inStandingHeader)
      return
    }
    const hasUndisarmedDisabledPlainTouch = settledTouches.some(
      (entry) =>
        (eventPointerId === null ||
          entry.record.pointerId === eventPointerId ||
          entry.record.pointerId === null) &&
        entry.record.downDisabled &&
        !entry.record.disarmed &&
        entry.record.downAction === null,
    )
    if (hasUndisarmedDisabledPlainTouch) {
      cancelClick(event, null)
      return
    }
    if (settledMouse) {
      if (settledMouse.downDisabled && !settledMouse.disarmed && settledMouse.downAction === null) {
        cancelClick(event, null)
        return
      }
      const press = settledMouse
      clearSettledMouse()
      handlePress(press)
      return
    }
    if (orphanMouseUp) {
      const orphan = orphanMouseUp
      clearOrphanMouse()
      handleOrphanClick(orphan, event, clickAction, inStandingHeader)
      return
    }
    if (activeMouse) {
      const press = activeMouse
      activeMouse = null
      handlePress(press)
      return
    }
    if (preLoadBareClickPossible && !sawStartupFallback && !servedFallbackMain()) {
      clearPreLoadFlags()
    }
    return
  }

  // A fresh deliberate valid mouse click takes priority over lingering stale touch compat records.
  if (settledMouse && !shouldCancelPressClick(settledMouse, event)) {
    const press = settledMouse
    clearSettledMouse()
    handlePress(press)
    return
  }
  const settledTouch = consumeSettledTouch(eventPointerId, clickAction, event, rawPointerType)
  if (settledTouch) {
    handlePress(settledTouch)
    return
  }
  const orphanTargetedWithoutNewFocus =
    orphanTouchUp !== null &&
    (targetsOverlap(orphanTouchUp.compatMouseTarget, clickAction.element) ||
      (!orphanTouchUp.touchEndPrevented &&
        focusGeneration === orphanTouchUp.upFocusGen &&
        (orphanTouchUp.upAction?.key === clickAction.key ||
          targetsOverlap(orphanTouchUp.upTarget, event.target) ||
          isOrphanShiftedLive(orphanTouchUp, clickAction, event, inStandingHeader))))
  const orphanUnrelatedAssistive =
    orphanTouchUp !== null &&
    isVoiceOverEmergencyActivation(clickAction, rawPointerType, orphanTargetedWithoutNewFocus)
  if (orphanTouchUp && !orphanUnrelatedAssistive) {
    const orphan = orphanTouchUp
    clearOrphanTouch()
    handleOrphanClick(orphan, event, clickAction, inStandingHeader)
    return
  }
  if (settledMouse) {
    const mouseTargetedClick =
      focusGeneration === settledMouse.upFocusGen &&
      (targetsOverlap(settledMouse.upTarget, event.target) ||
        settledMouse.upAction?.key === clickAction.key ||
        settledMouse.altUpAction?.key === clickAction.key ||
        (!settledMouse.supersededByKeyboardFocus && isRecordShiftedNow(settledMouse)))
    if (isVoiceOverEmergencyActivation(clickAction, rawPointerType, mouseTargetedClick)) {
      return
    }
    const press = settledMouse
    clearSettledMouse()
    handlePress(press)
    return
  }
  if (orphanMouseUp) {
    const mouseOrphanTargetedClick =
      targetsOverlap(orphanMouseUp.compatMouseTarget, clickAction.element) ||
      (focusGeneration === orphanMouseUp.upFocusGen &&
        (targetsOverlap(orphanMouseUp.upTarget, event.target) ||
          orphanMouseUp.upAction?.key === clickAction.key ||
          isOrphanShiftedLive(orphanMouseUp, clickAction, event, inStandingHeader)))
    if (isVoiceOverEmergencyActivation(clickAction, rawPointerType, mouseOrphanTargetedClick)) {
      return
    }
    const orphan = orphanMouseUp
    clearOrphanMouse()
    handleOrphanClick(orphan, event, clickAction, inStandingHeader)
    return
  }
  if (activeTouches.length > 0) {
    const active = consumeActiveTouch(eventPointerId, clickAction, event.target, rawPointerType)
    if (active) {
      handlePress(active)
      return
    }
  }
  if (activeMouse) {
    const mouseActiveTargetedClick =
      focusGeneration === activeMouse.downFocusGen &&
      (targetsOverlap(activeMouse.downTarget, event.target) ||
        activeMouse.downAction?.key === clickAction.key ||
        isRecordShiftedNow(activeMouse))
    if (isVoiceOverEmergencyActivation(clickAction, rawPointerType, mouseActiveTargetedClick)) {
      return
    }
    const press = activeMouse
    activeMouse = null
    handlePress(press)
    return
  }

  // Real pointer click with no preceding down event observed by JS:
  // only possible from a pre-load press while preLoadBareClickPossible is still true.
  handlePreLoadBareClick(event, clickAction, inStandingHeader, rawPointerType)
}

export function captureStartupFallbackSnapshot() {
  if (typeof window === 'undefined' || typeof document === 'undefined') return
  captureStartupStandingHeaderSnapshot()
  captureStartupKeyboardFocus()
  const fallback = servedFallbackMain()
  if (!fallback) return
  sawStartupFallback = true
  fallbackWasReplaced = false
  setPreLoadFlags()
  startupScrollX = window.scrollX
  startupScrollY = window.scrollY
  startupWidth = window.innerWidth
  startupHeight = window.innerHeight
  const active = document.activeElement
  if (active && fallback.contains(active)) {
    pendingFallbackFocus = { el: active, href: active.getAttribute('href') }
  }
}

export function ensureInputSafety() {
  if (installed || typeof window === 'undefined' || typeof document === 'undefined') {
    return
  }
  installed = true
  startupScrollX = window.scrollX
  startupScrollY = window.scrollY
  startupWidth = window.innerWidth
  startupHeight = window.innerHeight
  captureStartupFallbackSnapshot()

  window.addEventListener('pointerdown', onPointerDown, true)
  window.addEventListener('touchstart', onTouchStart, true)
  window.addEventListener('mousedown', onMouseDown, true)
  window.addEventListener('pointerup', onPointerUp, true)
  window.addEventListener('touchend', onTouchEnd, true)
  window.addEventListener('mouseup', onMouseUp, true)
  window.addEventListener('pointermove', onPointerMove, true)
  window.addEventListener('mousemove', onMouseMove, true)
  window.addEventListener('pointercancel', onPointerCancel, true)
  window.addEventListener('touchcancel', onTouchCancel, true)
  window.addEventListener('blur', onPressCancel)
  window.addEventListener('dragstart', onPressCancel, true)
  window.addEventListener('contextmenu', onPressCancel, true)
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'hidden') onPressCancel()
  })
  window.addEventListener('keydown', onKeyDown, true)
  window.addEventListener('resize', onResize, true)
  window.addEventListener('scroll', onScroll, true)
  window.visualViewport?.addEventListener('resize', onResize)
  document.addEventListener('focusin', onFocusIn, true)
  document.addEventListener('focusout', onFocusOut, true)
  window.addEventListener('click', onClickCapture, true)
}

export function notifyMountedAppSurface() {
  if (typeof document === 'undefined') return
  const root = document.getElementById('root')
  if (sawStartupFallback && root && !servedFallbackMain()) {
    fallbackWasReplaced = true
  }
  const captured = pendingFallbackFocus
  if (!captured || captured.el.isConnected) return
  const wasDeliberate = deliberateKeyboardFocusElement === captured.el
  pendingFallbackFocus = null

  if (document.activeElement && document.activeElement !== document.body) {
    return
  }

  if (captured.href && captured.href.startsWith('tel:')) {
    const inMain = [...document.querySelectorAll<HTMLElement>('#root main a[href^="tel:"]')]
      .find((link) => link.getAttribute('href') === captured.href && !link.closest('[data-urgent-announcement]'))
    const anywhere = inMain ?? [...document.querySelectorAll<HTMLElement>('a[href^="tel:"]')]
      .find((link) => link.getAttribute('href') === captured.href && !link.closest('[data-urgent-announcement]'))
    if (anywhere) {
      restoringFallbackFocus = true
      try {
        anywhere.focus()
        if (wasDeliberate) deliberateKeyboardFocusElement = anywhere
      } finally {
        restoringFallbackFocus = false
      }
      return
    }
  }

  const heading = document.querySelector<HTMLElement>('#root main h1, main h1')
  if (heading) {
    if (!heading.hasAttribute('tabindex')) heading.setAttribute('tabindex', '-1')
    restoringFallbackFocus = true
    try {
      heading.focus()
      if (wasDeliberate) deliberateKeyboardFocusElement = heading
    } finally {
      restoringFallbackFocus = false
    }
    return
  }
  const main = document.querySelector<HTMLElement>('#root main, main')
  if (main) {
    if (!main.hasAttribute('tabindex')) main.setAttribute('tabindex', '-1')
    restoringFallbackFocus = true
    try {
      main.focus()
      if (wasDeliberate) deliberateKeyboardFocusElement = main
    } finally {
      restoringFallbackFocus = false
    }
  }
}

export function resetInputSafetyForTests() {
  focusGeneration = 0
  clearDisplacedDisabledGuard()
  clearKeyboardNavForSettled()
  deliberateKeyboardFocusElement = null
  clearRecordCompatMouse(activeMouse)
  activeMouse = null
  for (const rec of activeTouches) clearRecordCompatMouse(rec)
  activeTouches = []
  cancelledPostMountTouchIds.clear()
  restoringFallbackFocus = false
  clearSettledMouse()
  clearSettledTouches()
  clearOrphanMouse()
  clearOrphanTouch()
  clearUrgentFocusProtection()
  sawStartupFallback = false
  fallbackWasReplaced = false
  setPreLoadFlags()
  pendingFallbackFocus = null
  startupStandingRects = new Map<Element, RectSnapshot>()
  startupRootFontSize = null
  if (typeof window !== 'undefined') {
    startupScrollX = window.scrollX
    startupScrollY = window.scrollY
    startupWidth = window.innerWidth
    startupHeight = window.innerHeight
    captureStartupStandingHeaderSnapshot()
  }
  notifyHoldState()
}

export function disarmConsequentialPresses() {
  const disarmRecord = (record: PressRecord | null) => {
    if (!record) return
    if (record.downDisabled) {
      record.disarmed = true
      record.suppressCompatFocus = true
      record.displacedDisabledArmed = true
      armDisplacedDisabledGuard(record)
      return
    }
    // Plain text-selection drags (downAction === null) are never consequential
    // submits; keep them armed so layout deferral holds until physical release.
    if (record.downAction === null) return
    if (!isEmergencyLinkAction(record.downAction) || !record.downAction.element.isConnected) {
      record.disarmed = true
      record.suppressCompatFocus = true
    }
  }
  disarmRecord(activeMouse)
  disarmRecord(settledMouse)
  for (const record of activeTouches) disarmRecord(record)
  for (const entry of settledTouches) disarmRecord(entry.record)
  notifyHoldState()
}

export function protectUrgentFocus(heading: HTMLElement) {
  protectedUrgentHeading = heading
  const emergencyPressActive = hasValidEmergencyPress()
  const guardRecord = (record: PressRecord | null, settled: boolean) => {
    if (!record) return
    // Never suppress or disarm a live press on a connected emergency link (tel:911, Campus Safety, Help).
    if (!isEmergencyLinkAction(record.downAction) || !record.downAction?.element.isConnected) {
      record.disarmed = true
      record.suppressCompatFocus = true
      if (settled && !emergencyPressActive) {
        record.restoreFocusOnCompatBlur = heading
        armStaleFocusGuard(heading, 0)
      }
    }
  }
  guardRecord(activeMouse, false)
  guardRecord(settledMouse, true)
  for (const record of activeTouches) guardRecord(record, false)
  for (const entry of settledTouches) guardRecord(entry.record, true)
  if (orphanTouchUp && !isConnectedStandingEmergencyOrphan(orphanTouchUp)) {
    orphanTouchUp.suppressCompatFocus = true
    if (!emergencyPressActive) {
      orphanTouchUp.restoreFocusOnCompatBlur = heading
      armStaleFocusGuard(heading, 0)
    }
  }
  if (orphanMouseUp && !isConnectedStandingEmergencyOrphan(orphanMouseUp)) {
    orphanMouseUp.suppressCompatFocus = true
    if (!emergencyPressActive) {
      orphanMouseUp.restoreFocusOnCompatBlur = heading
      armStaleFocusGuard(heading, 0)
    }
  }
  notifyHoldState()
}

export function releaseUrgentFocusProtection(heading?: HTMLElement) {
  if (!heading || protectedUrgentHeading === heading) {
    protectedUrgentHeading = null
  }
  if (!heading || releasingStaleFocusTarget === heading) {
    clearStaleFocusGuard()
  }
  clearAllRestoreFocusTargets(heading)
}

export function isPointerPressHeld(): boolean {
  return isHeldNow()
}

export function hasArmedPointerPress(): boolean {
  return isArmedHeldNow()
}

export function subscribePointerPressHeld(listener: (held: boolean) => void): () => void {
  ensureInputSafety()
  holdListeners.add(listener)
  return () => {
    holdListeners.delete(listener)
  }
}

export function subscribeArmedPointerPress(listener: (held: boolean) => void): () => void {
  ensureInputSafety()
  armedHoldListeners.add(listener)
  return () => {
    armedHoldListeners.delete(listener)
  }
}

// Install immediately on module evaluation (runs before main.tsx's createRoot().render()).
ensureInputSafety()
