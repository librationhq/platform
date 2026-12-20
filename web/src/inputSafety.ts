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

type PressKind = 'mouse' | 'touch'

type PressRecord = {
  kind: PressKind
  pointerId: number | null
  touchId: number | null
  downAction: ActionDescriptor | null
  scrollX: number
  scrollY: number
  width: number
  height: number
  shifted: boolean
}

type OrphanUp = {
  kind: PressKind
  scrollChanged: boolean
  viewportChanged: boolean
  rootReplaced: boolean
}

type SettledTouch = {
  record: PressRecord
  timer: ReturnType<typeof setTimeout>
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
let activeMouse: PressRecord | null = null
let settledMouse: PressRecord | null = null
let mouseReleaseTimer: ReturnType<typeof setTimeout> | null = null

let activeTouches: PressRecord[] = []
let settledTouches: SettledTouch[] = []

let orphanMouseUp: OrphanUp | null = null
let orphanMouseTimer: ReturnType<typeof setTimeout> | null = null
let orphanTouchUp: OrphanUp | null = null
let orphanTouchTimer: ReturnType<typeof setTimeout> | null = null

let startupScrollX = 0
let startupScrollY = 0
let startupWidth = 0
let startupHeight = 0
let sawStartupFallback = false
let fallbackWasReplaced = false
let preLoadPressPossible = true
let preLoadBareClickPossible = true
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

function isHeldNow(): boolean {
  return (
    activeMouse !== null ||
    settledMouse !== null ||
    activeTouches.length > 0 ||
    settledTouches.length > 0
  )
}

function notifyHoldState() {
  const held = isHeldNow()
  if (held === lastNotifiedHeld) return
  lastNotifiedHeld = held
  for (const listener of holdListeners) listener(held)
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

function clearOrphanTouch() {
  clearOrphanTouchTimer()
  orphanTouchUp = null
}

function clearSettledTouches() {
  for (const entry of settledTouches) {
    clearTimeout(entry.timer)
  }
  settledTouches = []
}

function createPress(
  target: EventTarget | null,
  kind: PressKind,
  pointerId: number | null,
  touchId: number | null,
): PressRecord {
  return {
    kind,
    pointerId,
    touchId,
    downAction: describeAction(target),
    scrollX: window.scrollX,
    scrollY: window.scrollY,
    width: window.innerWidth,
    height: window.innerHeight,
    shifted: false,
  }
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

function scheduleSettledMouseRelease() {
  clearMouseTimer()
  mouseReleaseTimer = setTimeout(() => {
    settledMouse = null
    mouseReleaseTimer = null
    notifyHoldState()
  }, 0)
}

function scheduleOrphanMouseRelease() {
  clearOrphanMouseTimer()
  orphanMouseTimer = setTimeout(() => {
    orphanMouseUp = null
    orphanMouseTimer = null
  }, 0)
}

function scheduleOrphanTouchRelease() {
  clearOrphanTouchTimer()
  orphanTouchTimer = setTimeout(() => {
    orphanTouchUp = null
    orphanTouchTimer = null
  }, TOUCH_COMPAT_MS)
}

function settleTouchRecord(record: PressRecord) {
  const entry: SettledTouch = {
    record,
    timer: setTimeout(() => {
      const idx = settledTouches.indexOf(entry)
      if (idx !== -1) settledTouches.splice(idx, 1)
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
    notifyHoldState()
  }, TOUCH_COMPAT_MS)
}

function refreshLastSettledTouch() {
  const last = settledTouches[settledTouches.length - 1]
  if (last) refreshSettledTouchEntry(last)
}

function evictSettledTouchByPointerId(pointerId: number) {
  for (let i = settledTouches.length - 1; i >= 0; i--) {
    if (settledTouches[i].record.pointerId === pointerId) {
      clearTimeout(settledTouches[i].timer)
      settledTouches.splice(i, 1)
    }
  }
}

function evictSettledTouchByTouchId(touchId: number) {
  for (let i = settledTouches.length - 1; i >= 0; i--) {
    if (settledTouches[i].record.touchId === touchId) {
      clearTimeout(settledTouches[i].timer)
      settledTouches.splice(i, 1)
    }
  }
}

function clearPreLoadFlags() {
  preLoadPressPossible = false
  preLoadBareClickPossible = false
}

function setPreLoadFlags() {
  preLoadPressPossible = true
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

function cancelClick(event: MouseEvent, clickAction: ActionDescriptor | null) {
  event.preventDefault()
  event.stopImmediatePropagation()
  // Never leave keyboard focus stranded on a suppressed substituted target
  // so an immediate Enter keypress cannot activate it.
  if (clickAction) {
    const active = document.activeElement
    if (active instanceof HTMLElement && clickAction.element.contains(active)) {
      active.blur()
    }
  }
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
  const pid = pointerIdOf(event)
  if (isTouchPointer(event)) {
    // Do not clear preLoadPressPossible on a second touch/pen contact after a
    // served fallback: a palm/thumb graze must not disarm a held pre-load finger.
    if (!sawStartupFallback && !servedFallbackMain()) clearPreLoadFlags()
    if (pid !== null) {
      evictSettledTouchByPointerId(pid)
      if (activeTouches.some((p) => p.pointerId === pid)) return
    }
    activeTouches.push(createPress(event.target, 'touch', pid, null))
    notifyHoldState()
    return
  }
  if (event.button !== 0) return
  // Do not clear preLoadPressPossible on mouse down after a served fallback:
  // a pre-load touch may still be held down.
  if (!sawStartupFallback && !servedFallbackMain()) clearPreLoadFlags()
  clearSettledMouse()
  clearOrphanMouse()
  activeMouse = createPress(event.target, 'mouse', pid, null)
  notifyHoldState()
}

function onTouchStart(event: TouchEvent) {
  if (!sawStartupFallback && !servedFallbackMain()) clearPreLoadFlags()
  if (event.changedTouches && event.changedTouches.length > 0) {
    for (const touch of Array.from(event.changedTouches)) {
      evictSettledTouchByTouchId(touch.identifier)
      if (activeTouches.some((p) => p.touchId === touch.identifier)) continue
      const unlinked = activeTouches.find((p) => p.touchId === null)
      if (unlinked) {
        unlinked.touchId = touch.identifier
      } else {
        activeTouches.push(createPress(event.target, 'touch', null, touch.identifier))
      }
    }
  } else if (!activeTouches.some((p) => p.touchId === null) && activeTouches.length === 0) {
    activeTouches.push(createPress(event.target, 'touch', null, -1))
  }
  notifyHoldState()
}

function onMouseDown(event: MouseEvent) {
  if (event.button !== 0) return
  if (isAwaitingTouchCompat() || activeMouse !== null) return
  if (!sawStartupFallback && !servedFallbackMain()) clearPreLoadFlags()
  clearSettledMouse()
  clearOrphanMouse()
  activeMouse = createPress(event.target, 'mouse', null, null)
  notifyHoldState()
}

function createOrphan(kind: PressKind): OrphanUp {
  return {
    kind,
    scrollChanged: scrollChangedSinceStartup(),
    viewportChanged: viewportChangedSinceStartup(),
    rootReplaced: fallbackWasReplaced,
  }
}

function onPointerUp(event: PointerEvent) {
  const pid = pointerIdOf(event)
  if (isTouchPointer(event)) {
    const idx = activeTouches.findIndex((p) => p.pointerId === pid)
    if (idx !== -1) {
      const [record] = activeTouches.splice(idx, 1)
      settleTouchRecord(record)
      return
    }
    if (pid !== null) {
      const settledMatch = settledTouches.find((entry) => entry.record.pointerId === pid)
      if (settledMatch) {
        refreshSettledTouchEntry(settledMatch)
        return
      }
    } else if (settledTouches.length > 0) {
      refreshLastSettledTouch()
      return
    }
    if (orphanTouchUp) {
      scheduleOrphanTouchRelease()
      return
    }
    if (!preLoadPressPossible) return
    orphanTouchUp = createOrphan('touch')
    scheduleOrphanTouchRelease()
    return
  }

  if (activeMouse) {
    settledMouse = activeMouse
    activeMouse = null
    scheduleSettledMouseRelease()
    return
  }
  if (settledMouse || orphanMouseUp) return
  if (!preLoadPressPossible) return
  orphanMouseUp = createOrphan('mouse')
  scheduleOrphanMouseRelease()
}

function onTouchEnd(event: TouchEvent) {
  if (event.changedTouches && event.changedTouches.length > 0) {
    let matched = false
    for (const touch of Array.from(event.changedTouches)) {
      const idx = activeTouches.findIndex((p) => p.touchId === touch.identifier)
      if (idx !== -1) {
        const [record] = activeTouches.splice(idx, 1)
        settleTouchRecord(record)
        matched = true
        continue
      }
      const settledMatch = settledTouches.find((entry) => entry.record.touchId === touch.identifier)
      if (settledMatch) {
        refreshSettledTouchEntry(settledMatch)
        matched = true
      }
    }
    if (matched) return
  } else if (activeTouches.length > 0) {
    const record = activeTouches.pop()!
    settleTouchRecord(record)
    return
  } else if (settledTouches.length > 0) {
    refreshLastSettledTouch()
    return
  }
  if (orphanTouchUp) {
    scheduleOrphanTouchRelease()
    return
  }
  if (!preLoadPressPossible) return
  orphanTouchUp = createOrphan('touch')
  scheduleOrphanTouchRelease()
}

function onMouseUp() {
  if (activeMouse) {
    settledMouse = activeMouse
    activeMouse = null
    scheduleSettledMouseRelease()
    return
  }
  if (isAwaitingTouchCompat()) return
  if (settledMouse || orphanMouseUp) return
  if (!preLoadPressPossible) return
  orphanMouseUp = createOrphan('mouse')
  scheduleOrphanMouseRelease()
}

function onPointerCancel(event: PointerEvent) {
  const pid = pointerIdOf(event)
  if (isTouchPointer(event)) {
    activeTouches = activeTouches.filter((p) => p.pointerId !== pid)
    for (let i = settledTouches.length - 1; i >= 0; i--) {
      if (settledTouches[i].record.pointerId === pid) {
        clearTimeout(settledTouches[i].timer)
        settledTouches.splice(i, 1)
      }
    }
    notifyHoldState()
    return
  }
  if (activeMouse && (activeMouse.pointerId === null || activeMouse.pointerId === pid)) {
    activeMouse = null
  }
  clearSettledMouse()
  clearOrphanMouse()
  notifyHoldState()
}

function onTouchCancel(event: TouchEvent) {
  if (event.changedTouches && event.changedTouches.length > 0) {
    const ids = new Set(Array.from(event.changedTouches, (t) => t.identifier))
    activeTouches = activeTouches.filter((p) => p.touchId === null || !ids.has(p.touchId))
    for (let i = settledTouches.length - 1; i >= 0; i--) {
      const tid = settledTouches[i].record.touchId
      if (tid !== null && ids.has(tid)) {
        clearTimeout(settledTouches[i].timer)
        settledTouches.splice(i, 1)
      }
    }
  } else {
    activeTouches = []
    clearSettledTouches()
    clearOrphanTouch()
  }
  notifyHoldState()
}

function onPressCancel() {
  activeMouse = null
  activeTouches = []
  clearSettledMouse()
  clearSettledTouches()
  clearOrphanMouse()
  clearOrphanTouch()
  notifyHoldState()
}

function onKeyDown(_event: KeyboardEvent) {
  // Never clear preLoadPressPossible or settledTouches on keydown:
  // non-pointer keyboard clicks are bypassed directly in onClickCapture,
  // while delayed touch compatibility clicks remain guarded.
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
  markAllShiftedIfMoved(true)
  if (servedFallbackMain()) {
    sawStartupFallback = true
    fallbackWasReplaced = false
    setPreLoadFlags()
    startupWidth = window.innerWidth
    startupHeight = window.innerHeight
  }
}

function onScroll() {
  markAllShiftedIfMoved(false)
  if (servedFallbackMain()) {
    sawStartupFallback = true
    fallbackWasReplaced = false
    setPreLoadFlags()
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
    setPreLoadFlags()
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

function handleOrphanClick(
  orphan: OrphanUp,
  event: MouseEvent,
  clickAction: ActionDescriptor | null,
  inStandingHeader: boolean,
) {
  if (!clickAction) return
  if (orphan.kind === 'touch') {
    clearPreLoadFlags()
  }
  if (inStandingHeader && !orphan.scrollChanged && !orphan.viewportChanged) {
    return
  }
  if (orphan.rootReplaced || orphan.scrollChanged || orphan.viewportChanged) {
    if (orphan.kind !== 'touch' && !inStandingHeader) clearPreLoadFlags()
    cancelClick(event, clickAction)
  }
}

function consumeSettledTouch(pointerId: number | null): PressRecord | null {
  if (settledTouches.length === 0) return null
  if (pointerId !== null) {
    const idx = settledTouches.findIndex((entry) => entry.record.pointerId === pointerId)
    if (idx === -1) return null
    const [entry] = settledTouches.splice(idx, 1)
    clearTimeout(entry.timer)
    return entry.record
  }
  const [entry] = settledTouches.splice(0, 1)
  clearTimeout(entry.timer)
  return entry.record
}

function consumeActiveTouch(pointerId: number | null): PressRecord | null {
  if (activeTouches.length === 0) return null
  if (pointerId !== null) {
    const idx = activeTouches.findIndex((record) => record.pointerId === pointerId)
    if (idx === -1) return null
    const [record] = activeTouches.splice(idx, 1)
    return record
  }
  const [record] = activeTouches.splice(0, 1)
  return record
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
    queueMicrotask(() => {
      notifyHoldState()
    })
    if (shouldCancelPressClick(press, event)) {
      cancelClick(event, clickAction)
      return
    }
    // A deliberate non-cancelled post-mount touch tap on a tel: link proves
    // subsequent bare assistive clicks (without pointerup) are safe to allow,
    // while keeping preLoadPressPossible armed for any real pre-load finger release.
    if (press.kind === 'touch' && clickAction && clickAction.key.startsWith('tel:')) {
      preLoadBareClickPossible = false
    }
  }

  // Explicit mouse click only consumes mouse tracking; never clears a held touch.
  if (rawPointerType === 'mouse') {
    if (settledMouse) {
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
    return
  }

  // Explicit touch/pen click only consumes touch tracking.
  if (rawPointerType === 'touch' || rawPointerType === 'pen') {
    const settled = consumeSettledTouch(eventPointerId)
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
    const active = consumeActiveTouch(eventPointerId)
    if (active) {
      handlePress(active)
      return
    }
    if (preLoadBareClickPossible && pointerClick) {
      if (!clickAction) {
        if (!sawStartupFallback && !servedFallbackMain()) clearPreLoadFlags()
        return
      }
      if (!servedFallbackMain()) clearPreLoadFlags()
      const scrollMoved = scrollChangedSinceStartup()
      const viewportMoved = viewportChangedSinceStartup()
      if (inStandingHeader && !scrollMoved && !viewportMoved) return
      if (fallbackWasReplaced || scrollMoved || viewportMoved) {
        cancelClick(event, clickAction)
      }
    }
    return
  }

  // Non-pointer keyboard clicks (Enter/Space) pass through without draining
  // active or settled touch compatibility state.
  if (!pointerClick) return

  // Legacy/compat or synthetic click without pointerType on plain non-interactive
  // text may consume mouse tracking, but never drains active, settled, or orphan touches.
  if (!clickAction) {
    if (settledMouse) {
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

  const settledTouch = consumeSettledTouch(eventPointerId)
  if (settledTouch) {
    handlePress(settledTouch)
    return
  }
  if (orphanTouchUp) {
    const orphan = orphanTouchUp
    clearOrphanTouch()
    handleOrphanClick(orphan, event, clickAction, inStandingHeader)
    return
  }
  if (settledMouse) {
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
  if (activeTouches.length > 0) {
    const active = consumeActiveTouch(eventPointerId)
    if (active) {
      handlePress(active)
      return
    }
  }
  if (activeMouse) {
    const press = activeMouse
    activeMouse = null
    handlePress(press)
    return
  }

  // Real pointer click with no preceding down event observed by JS:
  // only possible from a pre-load press while preLoadBareClickPossible is still true.
  if (preLoadBareClickPossible) {
    if (!servedFallbackMain()) clearPreLoadFlags()
    const scrollMoved = scrollChangedSinceStartup()
    const viewportMoved = viewportChangedSinceStartup()
    if (inStandingHeader && !scrollMoved && !viewportMoved) return
    if (fallbackWasReplaced || scrollMoved || viewportMoved) {
      cancelClick(event, clickAction)
    }
  }
}

export function captureStartupFallbackSnapshot() {
  if (typeof window === 'undefined' || typeof document === 'undefined') return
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
  activeMouse = null
  activeTouches = []
  clearSettledMouse()
  clearSettledTouches()
  clearOrphanMouse()
  clearOrphanTouch()
  sawStartupFallback = false
  fallbackWasReplaced = false
  setPreLoadFlags()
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
  return isHeldNow()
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
