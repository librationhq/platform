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

type PressRecord = {
  downAction: ActionDescriptor | null
  fromTouch: boolean
  scrollX: number
  scrollY: number
  width: number
  height: number
  shifted: boolean
}

type OrphanUp = {
  scrollChanged: boolean
  viewportChanged: boolean
  rootReplaced: boolean
}

type FallbackFocus = {
  el: Element
  href: string | null
}

const INTERACTIVE_SELECTOR =
  'a[href], button, input[type="submit"], input[type="button"], [role="button"], [role="link"]'
// Mobile browsers can synthesize compatibility mouse/click events 15-350ms after touchend.
const TOUCH_COMPAT_MS = 450

let installed = false
let activePress: PressRecord | null = null
let settledPress: PressRecord | null = null
let awaitingTouchClick = false
let orphanUp: OrphanUp | null = null
let releaseTimer: ReturnType<typeof setTimeout> | null = null

let startupScrollX = 0
let startupScrollY = 0
let startupWidth = 0
let startupHeight = 0
let sawStartupFallback = false
let fallbackWasReplaced = false
let preLoadPressPossible = true
let pendingFallbackFocus: FallbackFocus | null = null

const holdListeners = new Set<(held: boolean) => void>()
let lastNotifiedHeld = false

function snapshotRect(el: Element): RectSnapshot {
  const r = el.getBoundingClientRect()
  return { top: r.top, left: r.left, width: r.width, height: r.height }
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

function describeAction(target: EventTarget | null): ActionDescriptor | null {
  if (!(target instanceof Element)) return null
  const el = target.closest<HTMLElement>(INTERACTIVE_SELECTOR)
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

function notifyHoldState() {
  const held = activePress !== null || settledPress !== null
  if (held === lastNotifiedHeld) return
  lastNotifiedHeld = held
  for (const listener of holdListeners) listener(held)
}

function clearReleaseTimer() {
  if (releaseTimer !== null) {
    clearTimeout(releaseTimer)
    releaseTimer = null
  }
}

function clearSettled() {
  clearReleaseTimer()
  settledPress = null
  awaitingTouchClick = false
  orphanUp = null
  notifyHoldState()
}

function beginPress(target: EventTarget | null, fromTouch: boolean) {
  clearReleaseTimer()
  settledPress = null
  orphanUp = null
  awaitingTouchClick = false
  if (!servedFallbackMain()) preLoadPressPossible = false
  activePress = {
    downAction: describeAction(target),
    fromTouch,
    scrollX: window.scrollX,
    scrollY: window.scrollY,
    width: window.innerWidth,
    height: window.innerHeight,
    shifted: false,
  }
  notifyHoldState()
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

function cancelClick(event: MouseEvent) {
  event.preventDefault()
  event.stopImmediatePropagation()
}

function shouldCancelPressClick(press: PressRecord, event: MouseEvent): boolean {
  const clickAction = describeAction(event.target)
  if (!clickAction) return false
  const down = press.downAction
  if (!down) return true
  if (down.disabled) return true
  if (down.key !== clickAction.key) return true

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
  if (event.pointerType === 'mouse' && event.button !== 0) return
  beginPress(
    event.target,
    event.pointerType === 'touch' || event.pointerType === 'pen',
  )
}

function onTouchStart(event: TouchEvent) {
  if (activePress) {
    activePress.fromTouch = true
    return
  }
  beginPress(event.target, true)
}

function onMouseDown(event: MouseEvent) {
  if (event.button !== 0) return
  if (awaitingTouchClick || activePress) return
  beginPress(event.target, false)
}

function scheduleSettledRelease(delayMs: number) {
  clearReleaseTimer()
  releaseTimer = setTimeout(() => {
    clearSettled()
  }, delayMs)
}

function onPressUp(isMouseUp: boolean, isTouch: boolean) {
  if (isMouseUp && awaitingTouchClick) return
  if (activePress) {
    settledPress = activePress
    activePress = null
    const touchGesture = settledPress.fromTouch || isTouch
    if (touchGesture) awaitingTouchClick = true
    scheduleSettledRelease(touchGesture ? TOUCH_COMPAT_MS : 0)
    return
  }
  if (settledPress) {
    if (isTouch && !awaitingTouchClick) {
      awaitingTouchClick = true
      scheduleSettledRelease(TOUCH_COMPAT_MS)
    }
    return
  }
  if (orphanUp) {
    if (isTouch && !awaitingTouchClick) {
      awaitingTouchClick = true
      scheduleSettledRelease(TOUCH_COMPAT_MS)
    }
    return
  }
  if (!preLoadPressPossible) return

  orphanUp = {
    scrollChanged: scrollChangedSinceStartup(),
    viewportChanged: viewportChangedSinceStartup(),
    rootReplaced: fallbackWasReplaced,
  }
  if (isTouch) awaitingTouchClick = true
  scheduleSettledRelease(isTouch ? TOUCH_COMPAT_MS : 0)
}

function onPressCancel() {
  clearReleaseTimer()
  activePress = null
  settledPress = null
  awaitingTouchClick = false
  orphanUp = null
  notifyHoldState()
}

function onKeyDown(event: KeyboardEvent) {
  if (!servedFallbackMain()) preLoadPressPossible = false
  if (event.key === 'Enter' || event.key === ' ') {
    clearSettled()
  }
}

function onResize() {
  if (activePress) activePress.shifted = true
  if (settledPress) settledPress.shifted = true
  if (servedFallbackMain()) {
    sawStartupFallback = true
    fallbackWasReplaced = false
    preLoadPressPossible = true
    startupWidth = window.innerWidth
    startupHeight = window.innerHeight
  }
}

function onScroll() {
  if (activePress) activePress.shifted = true
  if (settledPress) settledPress.shifted = true
  if (servedFallbackMain()) {
    sawStartupFallback = true
    fallbackWasReplaced = false
    preLoadPressPossible = true
    startupScrollX = window.scrollX
    startupScrollY = window.scrollY
  }
}

function onFocusIn(event: FocusEvent) {
  const target = event.target instanceof Element ? event.target : null
  const fallback = servedFallbackMain()
  if (target && fallback && fallback.contains(target)) {
    sawStartupFallback = true
    fallbackWasReplaced = false
    preLoadPressPossible = true
    pendingFallbackFocus = { el: target, href: target.getAttribute('href') }
  } else if (target && target !== document.body) {
    pendingFallbackFocus = null
  }
}

function onFocusOut(event: FocusEvent) {
  const target = event.target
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

function onClickCapture(event: MouseEvent) {
  const clickAction = describeAction(event.target)
  const inStandingHeader =
    clickAction !== null &&
    clickAction.element.closest('#standing-safety') !== null

  if (orphanUp) {
    const orphan = orphanUp
    orphanUp = null
    awaitingTouchClick = false
    preLoadPressPossible = false
    clearReleaseTimer()
    if (!clickAction) return
    if (inStandingHeader && !orphan.scrollChanged && !orphan.viewportChanged) {
      return
    }
    if (orphan.rootReplaced || orphan.scrollChanged || orphan.viewportChanged) {
      cancelClick(event)
    }
    return
  }

  const pointerClick = isPointerClick(event)
  const press = settledPress ?? (pointerClick ? activePress : null)
  if (press) {
    settledPress = null
    activePress = null
    awaitingTouchClick = false
    clearReleaseTimer()
    queueMicrotask(() => {
      notifyHoldState()
    })
    if (shouldCancelPressClick(press, event)) {
      cancelClick(event)
    }
    return
  }

  // Real pointer click with no preceding down event observed by JS:
  // only possible from a pre-load press while preLoadPressPossible is still true.
  if (preLoadPressPossible && pointerClick) {
    if (!servedFallbackMain()) preLoadPressPossible = false
    if (!clickAction) return
    const scrollMoved = scrollChangedSinceStartup()
    const viewportMoved = viewportChangedSinceStartup()
    if (inStandingHeader && !scrollMoved && !viewportMoved) return
    if (fallbackWasReplaced || scrollMoved || viewportMoved) {
      cancelClick(event)
    }
  }
}

export function captureStartupFallbackSnapshot() {
  if (typeof window === 'undefined' || typeof document === 'undefined') return
  const fallback = servedFallbackMain()
  if (!fallback) return
  sawStartupFallback = true
  fallbackWasReplaced = false
  preLoadPressPossible = true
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
  window.addEventListener(
    'pointerup',
    (event) => onPressUp(false, event.pointerType === 'touch' || event.pointerType === 'pen'),
    true,
  )
  window.addEventListener('touchend', () => onPressUp(false, true), true)
  window.addEventListener('mouseup', () => onPressUp(true, false), true)
  window.addEventListener('pointercancel', onPressCancel, true)
  window.addEventListener('touchcancel', onPressCancel, true)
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
  pendingFallbackFocus = null

  if (document.activeElement && document.activeElement !== document.body) {
    return
  }

  if (captured.href && captured.href.startsWith('tel:')) {
    const inMain = [...document.querySelectorAll<HTMLElement>('#root main a[href^="tel:"]')]
      .find((link) => link.getAttribute('href') === captured.href)
    const anywhere = inMain ?? [...document.querySelectorAll<HTMLElement>('a[href^="tel:"]')]
      .find((link) => link.getAttribute('href') === captured.href)
    if (anywhere) {
      anywhere.focus()
      return
    }
  }

  const heading = document.querySelector<HTMLElement>('#root main h1, main h1')
  if (heading) {
    if (!heading.hasAttribute('tabindex')) heading.setAttribute('tabindex', '-1')
    heading.focus()
    return
  }
  const main = document.querySelector<HTMLElement>('#root main, main')
  if (main) {
    if (!main.hasAttribute('tabindex')) main.setAttribute('tabindex', '-1')
    main.focus()
  }
}

export function resetInputSafetyForTests() {
  clearReleaseTimer()
  activePress = null
  settledPress = null
  awaitingTouchClick = false
  orphanUp = null
  sawStartupFallback = false
  fallbackWasReplaced = false
  preLoadPressPossible = true
  pendingFallbackFocus = null
  if (typeof window !== 'undefined') {
    startupScrollX = window.scrollX
    startupScrollY = window.scrollY
    startupWidth = window.innerWidth
    startupHeight = window.innerHeight
  }
  notifyHoldState()
}

export function isPointerPressHeld(): boolean {
  return activePress !== null || settledPress !== null
}

export function subscribePointerPressHeld(listener: (held: boolean) => void): () => void {
  ensureInputSafety()
  holdListeners.add(listener)
  return () => {
    holdListeners.delete(listener)
  }
}

// Install immediately on module evaluation (runs before main.tsx's createRoot().render()).
ensureInputSafety()
