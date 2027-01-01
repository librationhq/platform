import { type ReactNode, useEffect, useId, useLayoutEffect, useMemo, useRef, useState } from 'react'
import { SafetyLine } from './SafetyLine'
import {
  disarmConsequentialPresses,
  hasArmedPointerPress,
  isPointerPressHeld,
  protectUrgentFocus,
  releaseUrgentFocusProtection,
  subscribeArmedPointerPress,
  subscribePointerPressHeld,
} from './inputSafety'
import reviewResponseWords from './review_response_words.json'

// The member report surface — §6 step 1's daylight half. Laws carried
// here: the standing safety line above everything (SafetyLine) · the
// queued-banner mortality honesty (W2-A1: a browser tab is not durable
// storage and pretending otherwise is a silent-loss path) · on
// emergency_redirect the §5.8 deflection renders and the seal stages AT
// that render (Deflection's effect) · fictional registers only.
//
// Issue #504, slice D: no session layer exists, so the page claims nobody.
// It sends no `reporter_ref` and shows no "reporting as" line; the server
// seals such a report's actor as `anonymous`, each on its own card and
// envelope. ~~One fictional address stood in for every member~~, which
// sealed every web report on a campus under one "person" and linked them.

type Result = {
  disposition: 'admitted' | 'queued'
  card_id: string | null
  report_id: string | null
  emergency_redirect: boolean
  // Her key to that one report's status (ruling 144); null when queued or
  // on a campus that is not fictional. Since the appeals' round 5b it also
  // proves the contest below (ruling 252; one report, one capability —
  // the founder's batch, the addendum to item 38), in place of the
  // ~~`receipt_token`~~ the page once held for it. Held in this component's
  // state, never in storage or a cookie; it rides only her status link and
  // the contest's body.
  receipt: string | null
  // Render authority stays in this page's state; never in its status link,
  // storage, cookie, or contest body.
  render_token: string | null
  safety_line_elevated?: unknown
}

// The contest's reply: the server's own words ~~and DRAFT mark~~, shown as
// sent, and its §5.8 verdict (doors 5063 and 5064, B2: it was dropped).
// The page carries ruling 147's page mark once, in its standing header
// (MB-1's W1 refuses it doubled), so the contest's words carry ruling 69's
// sentence mark instead, as the receipt link's sentence does.
type Contest = {
  words: string | null
  mark: string | null
  queued: boolean
}

// An appeal carries what it needs to be sent again for its own receipt
// after a newer receipt has replaced that one on screen.
type AppealAttempt = {
  receipt: string
  number: number
  why: string
  reportId: string | null
  renderToken: string | null
}
type AppealGuidance = {
  attempt: AppealAttempt
  queued: boolean
  reportId: string | null
  renderToken: string | null
  deferredUntilRelease?: boolean
  preAnnounced?: boolean
  keepFormSurface?: boolean
}
// Issue 1063 (DD-009): the contest reply's `emergency_report`, when her
// emergency was born on (or folded into) a new card: that card's report and
// a render capability for it, or none when the server could mint none.
function bornEmergency(value: unknown): { reportId: string; renderToken: string | null } | null {
  if (typeof value !== 'object' || value === null || Array.isArray(value)
      || !('report_id' in value) || typeof value.report_id !== 'string' || !value.report_id) return null
  const token = 'render_token' in value ? value.render_token : null
  return { reportId: value.report_id, renderToken: typeof token === 'string' && token ? token : null }
}
// An appeal's outcome she cannot see in its receipt's status is never
// dropped: a lost or refused reply stays on the page with its own receipt
// and retry until she sends it again, and a late reply that was received
// shows the server's words with its own receipt.
type AppealNotice = { attempt: AppealAttempt; reply: Contest | 'sending' | 'failed' }
// One render seal per card; `show` reaches the warning now on screen.
type Seal = { pending: boolean; confirmed: boolean; show: (state: 'confirmed' | 'failed') => void }

function hasActiveTextSelection(doc: Document, sentFrom: Element | null = null): boolean {
  const active = doc.activeElement
  if (
    active instanceof HTMLTextAreaElement ||
    (active instanceof HTMLInputElement &&
      typeof active.selectionStart === 'number' &&
      typeof active.selectionEnd === 'number')
  ) {
    if (
      active !== sentFrom &&
      !active.matches(':disabled') &&
      active.selectionStart !== null &&
      active.selectionEnd !== null &&
      active.selectionStart !== active.selectionEnd
    ) {
      return true
    }
  }
  const sel = doc.defaultView?.getSelection?.()
  if (!sel || sel.rangeCount === 0 || sel.isCollapsed) return false
  if (
    sentFrom &&
    sel.anchorNode &&
    sentFrom.contains(sel.anchorNode) &&
    sel.focusNode &&
    sentFrom.contains(sel.focusNode)
  ) {
    return false
  }
  return true
}

// The page never moves focus off a control that calls for help (any
// telephone link, and anything in a warning or the standing line), nor off
// a field she is typing in, nor off an active text selection. Every focus
// the page moves goes through placeFocus, which applies that rule.
// `sentFrom` is the field a report was just sent from: it was disabled
// while the report was out, so she was not typing in it.
function holdsHer(el: Element | null, sentFrom: Element | null) {
  const doc = el?.ownerDocument ?? (typeof document !== 'undefined' ? document : null)
  if (doc && hasActiveTextSelection(doc, sentFrom)) return true
  if (!el || el === el.ownerDocument.body) return false
  if (el.closest('a[href^="tel:"], .deflection, .safety-line')) return true
  const field = el.closest<HTMLElement>('textarea, input, select, [contenteditable]')
  return field !== null && field !== sentFrom && !field.matches(':disabled')
}
// Where a telephone link belongs, so that the same link can be found again
// when the page draws its surface anew: a warning (by its receipt), or her
// report's status. Other links are never drawn anew by this page.
function callScope(el: Element) {
  const warning = el.closest('.deflection')
  if (warning) return 'warning ' + (warning.querySelector('a[href^="/r/"]')?.getAttribute('href') ?? '')
  return el.closest('[id="report-status"]') ? 'status' : null
}
// Where the link was: it and each of its ancestors, with the elements before
// each, nearest first, so that her place can be found once the link is gone.
type Step = { el: Element; before: Element[] }
type LastCall = { el: Element; href: string; scope: string | null; trail: Step[] }
type WarningControlKind = 'heading' | 'status' | 'retry'
type LastWarningControl = { el: Element; receipt: string; kind: WarningControlKind }
function warningControlOf(el: Element): LastWarningControl | null {
  const warning = el.closest('.deflection')
  if (!warning) return null
  const receipt = warning.querySelector('a[href^="/r/"]')?.getAttribute('href') ?? ''
  const target = el.closest('h1, h2, a[href^="/r/"], button')
  if (!target || !warning.contains(target)) return null
  const kind: WarningControlKind = target.matches('h1, h2') ? 'heading'
    : target.matches('a[href^="/r/"]') ? 'status' : 'retry'
  return { el: target, receipt, kind }
}
function sameWarningControl(doc: Document, last: LastWarningControl): HTMLElement | undefined {
  const warnings = [...doc.querySelectorAll<HTMLElement>('.deflection')]
  const match = warnings.find(w =>
    (w.querySelector('a[href^="/r/"]')?.getAttribute('href') ?? '') === last.receipt)
  if (!match) return undefined
  if (last.kind === 'heading') return match.querySelector<HTMLElement>('h1, h2') ?? undefined
  if (last.kind === 'status') return match.querySelector<HTMLElement>('a[href^="/r/"]') ?? undefined
  return match.querySelector<HTMLElement>('button') ?? undefined
}
function trailOf(link: Element) {
  const trail: Step[] = []
  for (let el: Element | null = link; el; el = el.parentElement) {
    const before: Element[] = []
    for (let s = el.previousElementSibling; s; s = s.previousElementSibling) before.push(s)
    trail.push({ el, before })
  }
  return trail
}
// The page took away the telephone link she was on: the same link where the
// page drew its surface anew; else the link with the same number nearest in
// reading order to where she was (the next one on, else the last one before).
function sameCall(doc: Document, last: LastCall) {
  const links = [...doc.querySelectorAll<HTMLElement>('a[href^="tel:"]')]
    .filter(link => link.getAttribute('href') === last.href && !link.closest('[data-urgent-announcement]'))
  const scoped = last.scope ? links.find(link => callScope(link) === last.scope) : undefined
  if (scoped) return scoped
  const kept = last.trail.findIndex(step => step.el.isConnected)
  if (kept < 1) return undefined
  const parent = last.trail[kept].el
  const mark = last.trail[kept - 1].before.find(el => el.isConnected && el.parentElement === parent)
  const after = (link: Element) => {
    const position = (mark ?? parent).compareDocumentPosition(link)
    return (position & Node.DOCUMENT_POSITION_FOLLOWING) !== 0
      && (!mark || (position & Node.DOCUMENT_POSITION_CONTAINED_BY) === 0)
  }
  return links.find(after) ?? links.filter(link => !after(link)).at(-1)
}
// Focus the target unless she is held where she is. If the page took away
// the telephone link she was on, she is put on the same number instead.
// With no target, only that: she is put back on her number, or left alone.
function placeFocus(
  target: HTMLElement | null,
  last: LastCall | null,
  sentFrom: Element | null = null,
  lastWarning: LastWarningControl | null = null,
) {
  const doc = target?.ownerDocument ?? document
  if (holdsHer(doc.activeElement, sentFrom)) return false
  const same = last && !last.el.isConnected ? sameCall(doc, last) : undefined
  if (same) {
    same.focus()
    return false
  }
  const sameWarning = lastWarning && !lastWarning.el.isConnected
    ? sameWarningControl(doc, lastWarning) : undefined
  if (sameWarning) {
    sameWarning.focus()
    return false
  }
  if (!target) return false
  target.focus()
  return true
}

// Keep an existing intended keyboard focus inside the viewport when earlier
// urgent guidance or appeal notices insert above it, without moving focus.
function keepFocusedInViewport(main: HTMLElement | null) {
  if (!main || typeof window === 'undefined') return
  const doc = main.ownerDocument
  const active = doc.activeElement
  if (!(active instanceof HTMLElement) || active === doc.body || !main.contains(active)) return
  if (typeof active.scrollIntoView !== 'function') return
  const vv = window.visualViewport
  const vpTop = vv ? (vv.offsetTop ?? 0) : 0
  const vpLeft = vv ? (vv.offsetLeft ?? 0) : 0
  const vpHeight = vv ? vv.height : (window.innerHeight || doc.documentElement.clientHeight)
  const vpWidth = vv ? vv.width : (window.innerWidth || doc.documentElement.clientWidth)
  const vpBottom = vpTop + vpHeight
  const vpRight = vpLeft + vpWidth
  const rect = active.getBoundingClientRect()
  if (
    rect.width === 0 &&
    rect.height === 0 &&
    rect.top === 0 &&
    rect.left === 0 &&
    rect.bottom === 0 &&
    rect.right === 0
  ) {
    return
  }
  if (
    rect.top < vpTop ||
    rect.bottom > vpBottom ||
    rect.left < vpLeft ||
    rect.right > vpRight
  ) {
    try {
      active.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: 'instant' })
    } catch {
      active.scrollIntoView({ block: 'nearest', inline: 'nearest' })
    }
  }
}

// Minimum exposure time (ms) after first painted frame before an unengaged
// temporary safety-guidance withdrawal preserves layout so a reader reaching
// for its links cannot have Send pulled under their finger, while ordinary
// fast initial posture replies still settle with zero reserved height.
const POSTURE_EXPOSURE_MS = 150

function readRootFontPx(): number | null {
  if (typeof window === 'undefined' || typeof document === 'undefined') return null
  const inlinePx = parseFloat(document.documentElement.style.fontSize)
  try {
    const computedPx = parseFloat(window.getComputedStyle(document.documentElement).fontSize)
    if (Number.isFinite(computedPx) && computedPx > 0) return computedPx
  } catch {
    // Fall back to inline style when computed style is unavailable.
  }
  return Number.isFinite(inlinePx) && inlinePx > 0 ? inlinePx : null
}

function readContentWidth(el: HTMLElement | null): number {
  if (!el) return 0
  const rect = el.getBoundingClientRect()
  if (rect.width <= 0) return 0
  try {
    const style = window.getComputedStyle(el)
    const padL = parseFloat(style.paddingLeft) || 0
    const padR = parseFloat(style.paddingRight) || 0
    const borderL = parseFloat(style.borderLeftWidth) || 0
    const borderR = parseFloat(style.borderRightWidth) || 0
    const inner = rect.width - padL - padR - borderL - borderR
    return inner > 0 ? inner : rect.width
  } catch {
    return rect.width
  }
}

function effectiveTopMargin(el: Element): number {
  const style = window.getComputedStyle(el)
  const own = parseFloat(style.marginTop) || 0
  const padTop = parseFloat(style.paddingTop) || 0
  const borderTop = parseFloat(style.borderTopWidth) || 0
  if (padTop === 0 && borderTop === 0 && el.firstElementChild) {
    const child = parseFloat(window.getComputedStyle(el.firstElementChild).marginTop) || 0
    return Math.max(own, child)
  }
  return own
}

function precedingFlowBottomMargin(el: Element): number {
  let cursor: Element | null = el
  while (cursor) {
    let prev: Element | null = cursor.previousElementSibling
    while (prev) {
      const prevStyle = window.getComputedStyle(prev)
      const prevRect = prev.getBoundingClientRect()
      if (
        prevStyle.position !== 'fixed' &&
        prevStyle.position !== 'absolute' &&
        prevRect.height > 0
      ) {
        const own = parseFloat(prevStyle.marginBottom) || 0
        const padBot = parseFloat(prevStyle.paddingBottom) || 0
        const borderBot = parseFloat(prevStyle.borderBottomWidth) || 0
        if (padBot === 0 && borderBot === 0 && prev.lastElementChild) {
          const child = parseFloat(window.getComputedStyle(prev.lastElementChild).marginBottom) || 0
          return Math.max(own, child)
        }
        return own
      }
      prev = prev.previousElementSibling
    }
    const parent: Element | null = cursor.parentElement
    if (!parent || parent.tagName === 'MAIN' || parent.tagName === 'BODY') break
    const parentStyle = window.getComputedStyle(parent)
    if ((parseFloat(parentStyle.paddingTop) || 0) > 0 || (parseFloat(parentStyle.borderTopWidth) || 0) > 0) {
      break
    }
    cursor = parent
  }
  return 0
}

// Measure the exact vertical span occupied by the temporary elevated intake
// guidance so withdrawing it after user engagement keeps controls below it
// (<form>/#content/Send or post-submit #report-status/#contest-why/Ask) at
// their exact pixel coordinates (0px drift).
function measurePostureLayoutHold(
  guidanceEl: HTMLElement | null,
  anchorEl: HTMLElement | null,
): {
  holdPx: number
  anchorEl: HTMLElement
  beforeAnchorTop: number
  beforeAnchorDocTop: number
  beforeScrollX: number
  beforeScrollY: number
} | null {
  if (typeof window === 'undefined' || !guidanceEl || !anchorEl) return null
  const guidanceRect = guidanceEl.getBoundingClientRect()
  const anchorRect = anchorEl.getBoundingClientRect()
  const beforeScrollX = window.scrollX
  const beforeScrollY = window.scrollY
  const beforeAnchorTop = anchorRect.top
  const beforeAnchorDocTop = beforeAnchorTop + beforeScrollY
  if (guidanceRect.height <= 0) return null

  let mTop = 0
  let mBot = 0
  let prevMarginBot = 0
  let nextMarginTop = 0
  try {
    const gStyle = window.getComputedStyle(guidanceEl)
    mTop = parseFloat(gStyle.marginTop) || 0
    mBot = parseFloat(gStyle.marginBottom) || 0
    prevMarginBot = precedingFlowBottomMargin(guidanceEl)
    nextMarginTop = effectiveTopMargin(anchorEl)
  } catch {
    // Fall back to border-box height if computed styles are unavailable.
  }

  const withGuidanceSpan =
    Math.max(prevMarginBot, mTop) + guidanceRect.height + Math.max(mBot, nextMarginTop)
  const holdPx = Math.max(
    0,
    Math.round((withGuidanceSpan - prevMarginBot - nextMarginTop) * 100) / 100,
  )
  return {
    holdPx,
    anchorEl,
    beforeAnchorTop,
    beforeAnchorDocTop,
    beforeScrollX,
    beforeScrollY,
  }
}

type PostureLayoutHold = {
  px: number
  initialPx: number
  location: 'form' | 'status'
  initialContentWidth: number
  initialFontPx: number | null
}

// ReportIn.content_text counts Unicode code points. Native maxlength clips
// the edit in UTF-16 units before we can keep the complete draft.
const contestLimit = 20_000

function contestExcess(value: string): number {
  if (value.length <= contestLimit) return 0
  let count = 0
  for (const _ of value) count++
  return Math.max(0, count - contestLimit)
}

export function ReportPage() {
  const [text, setText] = useState('')
  const [submittedText, setSubmittedText] = useState<string | null>(null)
  const [failedText, setFailedText] = useState<string | null>(null)
  const [state, setState] = useState<'idle' | 'sending' | 'done' | 'failed'>(
    'idle',
  )
  const [result, setResult] = useState<Result | null>(null)
  const [why, setWhy] = useState('')
  const excess = useMemo(() => contestExcess(why), [why])
  const canContest = excess === 0 && Boolean(why.trim())
  const [contestState, setContest] = useState<Contest | 'sending' | 'failed' | null>(
    null,
  )
  // Only the displayed receipt may show its ordinary appeal outcome.
  const contest = state === 'done' ? contestState : null
  const contestAttempt = useRef<AppealAttempt | null>(null)
  const attemptNumber = useRef(0)
  const [appealGuidance, setAppealGuidance] = useState<AppealGuidance[]>([])
  const [notices, setNotices] = useState<AppealNotice[]>([])
  // The receipt whose status she can see, read when a reply arrives.
  const shownNow = useRef<string | null>(null)
  // One card, one seal, even when its warning moves on the page.
  const [seals] = useState(() => new Map<string, Seal>())
  // Earlier warnings that have already had their chance to focus never steal
  // focus from a newer current-appeal warning when the tree switches.
  const [offeredWarnings] = useState(() => new Set<number>())
  const mainRef = useRef<HTMLElement>(null)
  const formRef = useRef<HTMLFormElement>(null)
  const guidanceRef = useRef<HTMLElement>(null)
  const statusRef = useRef<HTMLDivElement>(null)
  const priorReceiptRef = useRef<HTMLDivElement>(null)
  const appealFormRef = useRef<HTMLFormElement>(null)
  const askParagraphRef = useRef<HTMLParagraphElement>(null)
  const retryButtonRef = useRef<HTMLButtonElement>(null)
  const failureNoticeId = useId()
  // The telephone link she last moved to, kept so that a link the page
  // draws anew under her can be found again.
  const lastCall = useRef<LastCall | null>(null)
  const lastWarningControl = useRef<LastWarningControl | null>(null)
  // The retry she sent from an earlier receipt's notice, until that notice takes her place.
  const retried = useRef<number | null>(null)
  useEffect(() => {
    const noted = (event: FocusEvent) => {
      const target = event.target instanceof Element ? event.target : null
      const rawLink = target ? target.closest('a[href^="tel:"]') : null
      const link = rawLink && !rawLink.closest('[data-urgent-announcement]') ? rawLink : null
      lastCall.current = link
        ? { el: link, href: link.getAttribute('href') ?? '', scope: callScope(link), trail: trailOf(link) } : null
      lastWarningControl.current = !link && target ? warningControlOf(target) : null
    }
    // She left the link herself (it is still on the page): forget it. A link
    // the page drew away is no longer connected, and is kept.
    const left = (event: FocusEvent) => {
      const target = event.target
      queueMicrotask(() => {
        if (lastCall.current?.el === target && target instanceof Element && target.isConnected) lastCall.current = null
        if (lastWarningControl.current?.el === target && target instanceof Element && target.isConnected) {
          lastWarningControl.current = null
        }
      })
    }
    document.addEventListener('focusin', noted)
    document.addEventListener('focusout', left)
    return () => {
      document.removeEventListener('focusin', noted)
      document.removeEventListener('focusout', left)
    }
  }, [])
  const place = (target: HTMLElement) => placeFocus(target, lastCall.current, null, lastWarningControl.current)
  const reportField = useRef<HTMLTextAreaElement>(null)
  const [completion, setCompletion] = useState(0)
  const [contestAnswered, setContestAnswered] = useState(0)
  const responseLatch = useRef(false)
  const [responseElevated, setResponseElevated] = useState(false)
  const live = useRef(false)
  const submissionGeneration = useRef(0)
  const submissionController = useRef<AbortController | null>(null)
  const failedDraftRef = useRef<string | null>(null)
  const draftEditedRef = useRef(false)
  const deferredUrgentNoticesRef = useRef<Set<AppealAttempt>>(new Set())
  const [deferredUrgentSeq, setDeferredUrgentSeq] = useState(0)
  const revealDeferredUrgentGuidance = () => {
    if (deferredUrgentNoticesRef.current.size > 0) {
      const toClear = new Set(deferredUrgentNoticesRef.current)
      deferredUrgentNoticesRef.current.clear()
      setNotices((previous) => previous.filter((item) => !toClear.has(item.attempt)))
    }
    setAppealGuidance((previous) => {
      if (!previous.some((item) => item.deferredUntilRelease)) return previous
      const doc = mainRef.current?.ownerDocument ?? document
      const active = doc.activeElement
      const inEditor = active instanceof HTMLElement
        && active.closest('textarea, input, select, [contenteditable]') !== null
        && !active.matches(':disabled')
      const busyNow = draftEditedRef.current || inEditor || hasActiveTextSelection(doc)
      return previous.map((item) =>
        item.deferredUntilRelease
          ? { ...item, deferredUntilRelease: false, keepFormSurface: item.keepFormSurface || busyNow }
          : item,
      )
    })
  }
  useEffect(() => {
    live.current = true
    return () => {
      live.current = false
      ++submissionGeneration.current
      submissionController.current?.abort()
      submissionController.current = null
      deferredUrgentNoticesRef.current.clear()
    }
  }, [])
  // §5.1a(iv): uncertainty keeps help prominent. Only a successful,
  // explicit false can reduce it to the permanent root safety strip.
  const [elevateSafetyLine, setElevateSafetyLine] = useState(true)
  const [guidanceFocused, setGuidanceFocused] = useState(false)
  const [postureLayoutHold, setPostureLayoutHold] = useState<PostureLayoutHold | null>(null)
  const postureLayoutHoldRef = useRef<PostureLayoutHold | null>(null)
  postureLayoutHoldRef.current = postureLayoutHold
  const elevateSafetyLineRef = useRef(true)
  const guidanceFocusedRef = useRef(false)
  const completedGuidanceRef = useRef(false)
  const textRef = useRef(text)
  textRef.current = text
  const pointerOverMainRef = useRef(false)
  const guidanceExposedRef = useRef(false)
  const pendingLayoutAnchorRef = useRef<{
    location: 'form' | 'status'
    anchorEl: HTMLElement
    beforeAnchorTop: number
    beforeAnchorDocTop: number
    beforeScrollX: number
    beforeScrollY: number
    calibrated: boolean
  } | null>(null)
  const pendingPostureLower = useRef(false)

  const clearPostureLayoutHold = () => {
    pendingLayoutAnchorRef.current = null
    postureLayoutHoldRef.current = null
    setPostureLayoutHold(null)
  }

  const findPostureAnchorElement = (completed: boolean): HTMLElement | null => {
    if (!completed) return formRef.current
    const nextInStatus = guidanceRef.current?.nextElementSibling
    if (nextInStatus instanceof HTMLElement && nextInStatus.getBoundingClientRect().height > 0) {
      return nextInStatus
    }
    const candidates = [priorReceiptRef.current, appealFormRef.current, askParagraphRef.current]
    for (const candidate of candidates) {
      if (candidate && candidate.isConnected && candidate.getBoundingClientRect().height > 0) {
        return candidate
      }
    }
    return nextInStatus instanceof HTMLElement
      ? nextInStatus
      : (priorReceiptRef.current ?? appealFormRef.current ?? askParagraphRef.current)
  }

  const hasEngagedWithExposedLayout = (relatedFocusTarget: EventTarget | null = null) => {
    if (completedGuidanceRef.current) return true
    if (textRef.current.length > 0) return true
    if (pendingPostureLower.current) return true
    if (pointerOverMainRef.current) return true
    const main = mainRef.current
    const doc = main?.ownerDocument ?? (typeof document !== 'undefined' ? document : null)
    if (doc) {
      const active = doc.activeElement
      if (active instanceof Element && main !== null && main.contains(active)) return true
      if (relatedFocusTarget instanceof Node && main !== null && main.contains(relatedFocusTarget)) {
        return true
      }
      if (hasActiveTextSelection(doc)) return true
    }
    if (typeof window !== 'undefined' && window.scrollY > 0) {
      return true
    }
    if (guidanceExposedRef.current) return true
    return false
  }

  const capturePostureHoldBeforeLower = (relatedFocusTarget: EventTarget | null = null) => {
    if (!hasEngagedWithExposedLayout(relatedFocusTarget)) return
    const completed = completedGuidanceRef.current
    const anchorEl = findPostureAnchorElement(completed)
    const measured = measurePostureLayoutHold(guidanceRef.current, anchorEl)
    if (!measured || measured.holdPx <= 0) return
    const location: 'form' | 'status' = completed ? 'status' : 'form'
    pendingLayoutAnchorRef.current = {
      location,
      anchorEl: measured.anchorEl,
      beforeAnchorTop: measured.beforeAnchorTop,
      beforeAnchorDocTop: measured.beforeAnchorDocTop,
      beforeScrollX: measured.beforeScrollX,
      beforeScrollY: measured.beforeScrollY,
      calibrated: false,
    }
    setPostureLayoutHold({
      px: measured.holdPx,
      initialPx: measured.holdPx,
      location,
      initialContentWidth: readContentWidth(mainRef.current),
      initialFontPx: readRootFontPx(),
    })
  }

  useEffect(() => subscribePointerPressHeld((held) => {
    if (!held && pendingPostureLower.current && !responseLatch.current) {
      if (!guidanceFocusedRef.current) {
        capturePostureHoldBeforeLower()
      }
      pendingPostureLower.current = false
      elevateSafetyLineRef.current = false
      setElevateSafetyLine(false)
    }
  }), [])
  useEffect(() => subscribeArmedPointerPress((armedHeld) => {
    if (armedHeld) return
    revealDeferredUrgentGuidance()
  }), [])
  useEffect(() => {
    const controller = new AbortController()
    let active = true
    async function readPosture() {
      try {
        const response = await fetch('/api/intake/safety-posture', {
          signal: controller.signal,
        })
        if (!response.ok) return
        const posture: unknown = await response.json()
        if (!active || typeof posture !== 'object' || posture === null
            || Array.isArray(posture) || !('elevate_safety_line' in posture)) {
          return
        }
        if (posture.elevate_safety_line === true) {
          pendingPostureLower.current = false
          clearPostureLayoutHold()
          elevateSafetyLineRef.current = true
          setElevateSafetyLine(true)
        } else if (posture.elevate_safety_line === false && !responseLatch.current) {
          if (isPointerPressHeld()) {
            pendingPostureLower.current = true
          } else {
            if (!guidanceFocusedRef.current) {
              capturePostureHoldBeforeLower()
            }
            elevateSafetyLineRef.current = false
            setElevateSafetyLine(false)
          }
        }
      } catch {
        // A failed read cannot lower the posture or block the form/help.
      }
    }
    void readPosture()
    return () => {
      active = false
      controller.abort()
    }
  }, [])

  async function submitReport(isRetry = false) {
    if (!live.current || submissionController.current) return
    const draftText = text
    if (!isRetry && failedDraftRef.current !== null && draftText === failedDraftRef.current) return
    const controller = new AbortController()
    submissionController.current = controller
    const generation = ++submissionGeneration.current
    const current = () => live.current
      && submissionGeneration.current === generation && !controller.signal.aborted
    disarmConsequentialPresses()
    setState('sending')
    try {
      const r = await fetch('/api/reports', {
        method: 'POST',
        signal: controller.signal,
        headers: { 'Content-Type': 'application/json' },
        // The channel, the tier, AND the provenance are the SERVER's
        // facts — the edge refuses a body that claims any of them. So is
        // who she is: no session exists, so the body names nobody.
        body: JSON.stringify({
          content_text: draftText,
        }),
      })
      if (!r.ok) throw new Error(r.statusText)
      const body: unknown = await r.json()
      if (!current()) return
      if (typeof body !== 'object' || body === null || Array.isArray(body)) {
        throw new Error('Invalid report response')
      }
      const received = body as Result
      if (received.safety_line_elevated === true) {
        responseLatch.current = true
        pendingPostureLower.current = false
        clearPostureLayoutHold()
        setResponseElevated(true)
      }
      if (received.receipt !== result?.receipt) {
        contestAttempt.current = null
        setContest(null)
        setWhy('')
      }
      disarmConsequentialPresses()
      failedDraftRef.current = null
      clearPostureLayoutHold()
      setFailedText(null)
      setSubmittedText(draftText)
      setResult(received)
      setState('done')
      setCompletion((value) => value + 1)
    } catch {
      // Client abort/departure is not evidence of server cancellation/nonreceipt.
      if (current()) {
        // Set synchronously before finally clears submissionController so a
        // microtask requestSubmit() before React commits cannot duplicate POST.
        disarmConsequentialPresses()
        failedDraftRef.current = draftText
        clearPostureLayoutHold()
        setFailedText(draftText)
        setState('failed')
        setCompletion((value) => value + 1)
      }
    } finally {
      if (submissionController.current === controller) submissionController.current = null
    }
  }

  const failedUnchanged = state === 'failed' && failedText !== null && text === failedText

  async function submit(e: React.FormEvent) {
    e.preventDefault()
    if (failedUnchanged || (failedDraftRef.current !== null && text === failedDraftRef.current)) return
    await submitReport(false)
  }

  function retryReport() {
    if (document.activeElement === retryButtonRef.current && statusRef.current) {
      placeFocus(statusRef.current, lastCall.current, null, lastWarningControl.current)
    }
    void submitReport(true)
  }

  function editContest(value: string) {
    disarmConsequentialPresses()
    setWhy(value)
  }

  // ruling 252: "this is wrong", through the same door, proved by ~~the
  // receipt's token~~ her receipt and naming nobody (the server refuses a
  // named body).
  async function contestIt(e: React.FormEvent, expectedReceipt?: string) {
    e.preventDefault()
    if (!live.current || contestAttempt.current) return
    if (!result?.receipt) return
    if (expectedReceipt !== undefined && result.receipt !== expectedReceipt) return
    const field = e.currentTarget.querySelector('textarea')
    if (!field) return
    // An edit without an input event must be reviewed before a fresh submit.
    if (field.value !== why) {
      editContest(field.value)
      return
    }
    if (!canContest) return
    // Her form leaves the page while the contest is out. Her status stays,
    // and her answer is told there, so she waits on it, not on the page's
    // body. The field she wrote in leaves with the form, so it does not hold her.
    const focusTarget = (draftEdited || state === 'failed')
      ? (priorReceiptRef.current ?? statusRef.current) : statusRef.current
    if (focusTarget) {
      placeFocus(focusTarget, lastCall.current, field, lastWarningControl.current)
    }
    disarmConsequentialPresses()
    clearPostureLayoutHold()
    setContest('sending')
    const attempt = { receipt: result.receipt, number: ++attemptNumber.current, why,
      reportId: result.report_id, renderToken: result.render_token }
    if (state === 'failed') retried.current = attempt.number
    contestAttempt.current = attempt
    setNotices(previous => previous.filter(item => item.attempt.receipt !== attempt.receipt))
    await sendAppeal(attempt)
  }

  // Her retry for an earlier receipt, from that receipt's own notice.
  function appealAgain(item: AppealNotice) {
    if (!live.current || item.reply !== 'failed') return
    disarmConsequentialPresses()
    const attempt = { ...item.attempt, number: ++attemptNumber.current }
    retried.current = attempt.number
    setNotices(previous => previous.map(other => other === item
      ? { attempt, reply: 'sending' } : other))
    void sendAppeal(attempt)
  }

  async function sendAppeal(attempt: AppealAttempt) {
    const current = () => live.current && contestAttempt.current === attempt
    try {
      const r = await fetch('/api/reports', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          content_text: attempt.why,
          appeal: { receipt: attempt.receipt },
        }),
      })
      if (!r.ok) throw new Error(r.statusText)
      const reply: unknown = await r.json()
      if (!live.current) return
      if (typeof reply !== 'object' || reply === null || Array.isArray(reply)) {
        throw new Error('Invalid appeal response')
      }
      const data = reply as Record<string, unknown>
      if (data.safety_line_elevated === true) {
        responseLatch.current = true
        pendingPostureLower.current = false
        clearPostureLayoutHold()
        setResponseElevated(true)
      }
      const queued = data.disposition === 'queued'
      if (data.emergency_redirect === true) {
        const admitted = data.disposition === 'appealed' && data.report_id === attempt.reportId
        // Issue 1063: where her own card could not be held, her emergency
        // was born on a new card, and its render is confirmed there, never
        // on her own report.
        const born = admitted ? bornEmergency(data.emergency_report) : null
        const pointerBusy = hasArmedPointerPress()
        const doc = mainRef.current?.ownerDocument ?? document
        const active = doc.activeElement
        const inEditor = active instanceof HTMLElement
          && active.closest('textarea, input, select, [contenteditable]') !== null
          && !active.matches(':disabled')
        const busyForm = draftEditedRef.current || inEditor || hasActiveTextSelection(doc)
        setAppealGuidance(previous => [...previous, {
          attempt, queued,
          reportId: born ? born.reportId : admitted ? attempt.reportId : null,
          renderToken: born ? born.renderToken : admitted ? attempt.renderToken : null,
          deferredUntilRelease: pointerBusy,
          preAnnounced: false,
          keepFormSurface: busyForm,
        }])
        // Her warning carries this receipt from here on; when an armed pointer
        // contact is held, defer removing the sending notice until release so
        // layout does not shift under the held contact.
        if (pointerBusy) {
          deferredUrgentNoticesRef.current.add(attempt)
          setDeferredUrgentSeq((seq) => seq + 1)
        } else {
          setNotices(previous => previous.filter(item => item.attempt !== attempt))
        }
        if (current()) {
          // Do not render an empty .banner--ok or move focus to #report-status
          // for an emergency redirect; the warning (and hasResultWarning) owns it.
          setContest(null)
        }
      } else {
        const words: Contest = {
          words: typeof data.words === 'string' ? data.words : null,
          mark: typeof data.mark === 'string' ? data.mark : null,
          queued,
        }
        if (current()) {
          disarmConsequentialPresses()
          setContest(words)
          setContestAnswered(value => value + 1)
        }
        if (shownNow.current !== attempt.receipt) {
          disarmConsequentialPresses()
          setNotices(previous => [...previous.filter(item => item.attempt.receipt !== attempt.receipt),
            { attempt, reply: words }])
        }
      }
    } catch {
      if (!live.current) return
      disarmConsequentialPresses()
      if (current()) {
        contestAttempt.current = null
        setContest('failed')
        setContestAnswered(value => value + 1)
      }
      setNotices(previous => [...previous.filter(item => item.attempt.receipt !== attempt.receipt),
        { attempt, reply: 'failed' }])
    }
  }

  const draftEdited = state === 'done' && result !== null && !result.emergency_redirect
    && submittedText !== null && text !== submittedText
  draftEditedRef.current = draftEdited

  // Her next report's send takes away her status's outcome, and any
  // telephone link in it: if she was on one, she is put on the same number.
  useEffect(() => {
    if (state === 'sending') placeFocus(null, lastCall.current, null, lastWarningControl.current)
  }, [state])
  useEffect(() => {
    if (completion > 0 && (state === 'done' || state === 'failed')) {
      const status = statusRef.current
      if (status) placeFocus(status, lastCall.current, reportField.current, lastWarningControl.current)
    }
  }, [completion, state])
  // Her contest's answer is told in her status, as her report's is, and
  // takes her there by the same rule. While her next report is out the
  // answer is not shown, and she is not moved. A place she chose inside her
  // status (her receipt link) is already beside the answer, and she keeps it.
  useEffect(() => {
    const target = draftEdited ? priorReceiptRef.current : statusRef.current
    if (contestAnswered > 0 && state === 'done' && target
        && !target.contains(target.ownerDocument.activeElement)) {
      placeFocus(target, lastCall.current, null, lastWarningControl.current)
    }
  }, [contestAnswered])
  // The receipt on screen tells its own outcome in its status; every other
  // receipt's appeal outcome is told here, with that receipt's link.
  const shownReceipt = state === 'done' ? result?.receipt ?? null : null
  shownNow.current = shownReceipt
  const visibleAppealGuidance = appealGuidance.filter((item) => !item.deferredUntilRelease)
  const deferredUrgentCount = appealGuidance.length - visibleAppealGuidance.length

  // Mark deferred urgent guidance as preAnnounced ONLY after a render with
  // deferredUrgentCount > 0 actually commits [data-urgent-announcement] to the DOM.
  // If pointer release batches before commit, preAnnounced stays false so the
  // mounted <Deflection> heading itself announces assertively.
  const hasUnmarkedDeferredUrgent = appealGuidance.some(
    (item) => item.deferredUntilRelease && !item.preAnnounced,
  )
  useEffect(() => {
    if (!hasUnmarkedDeferredUrgent) return
    setAppealGuidance((previous) => {
      if (!previous.some((item) => item.deferredUntilRelease && !item.preAnnounced)) {
        return previous
      }
      return previous.map((item) =>
        item.deferredUntilRelease && !item.preAnnounced
          ? { ...item, preAnnounced: true }
          : item,
      )
    })
  }, [hasUnmarkedDeferredUrgent, deferredUrgentSeq])

  // Bound urgent deflection deferral so emergency 911 guidance and its §5.8 seal
  // can never stall indefinitely if a browser or OS drops pointer-release events.
  const hasDeferredUrgent = deferredUrgentCount > 0
  useEffect(() => {
    if (!hasDeferredUrgent) return
    const timer = setTimeout(() => {
      disarmConsequentialPresses()
      revealDeferredUrgentGuidance()
    }, DEFER_URGENT_MAX_MS)
    return () => { clearTimeout(timer) }
  }, [hasDeferredUrgent])

  // Keep intended focus visible when earlier urgent guidance or appeal notices
  // shift layout above it (including when shownReceipt flips A -> null and
  // surfaces an already-present notice for A). Runs after child Deflection
  // effects so genuine focus handoffs to a new urgent warning are preserved.
  useEffect(() => {
    if (visibleAppealGuidance.length === 0 && notices.length === 0) return
    keepFocusedInViewport(mainRef.current)
  }, [visibleAppealGuidance.length, appealGuidance, notices, shownReceipt])

  const showGuidance = elevateSafetyLine || responseElevated || guidanceFocused
  const completedGuidance = state === 'done' && result !== null
  completedGuidanceRef.current = completedGuidance

  useEffect(() => {
    if (!showGuidance) {
      guidanceExposedRef.current = false
      pointerOverMainRef.current = false
      return
    }
    const main = mainRef.current
    if (!main) return
    let rafId: number | null = null
    let exposureTimer: ReturnType<typeof setTimeout> | null = null
    let sawScrolledAway = typeof window !== 'undefined' && window.scrollY > 0

    const clearExposure = () => {
      if (rafId !== null && typeof cancelAnimationFrame === 'function') {
        cancelAnimationFrame(rafId)
        rafId = null
      }
      if (exposureTimer !== null) {
        clearTimeout(exposureTimer)
        exposureTimer = null
      }
    }

    const scheduleExposure = () => {
      clearExposure()
      guidanceExposedRef.current = false
      const armTimer = () => {
        rafId = null
        exposureTimer = setTimeout(() => {
          exposureTimer = null
          guidanceExposedRef.current = true
        }, POSTURE_EXPOSURE_MS)
      }
      if (typeof window !== 'undefined' && typeof window.requestAnimationFrame === 'function') {
        rafId = window.requestAnimationFrame(armTimer)
      } else {
        armTimer()
      }
    }

    scheduleExposure()

    const onPointerOverMain = (event: Event) => {
      if (event.target instanceof Node && main.contains(event.target)) {
        pointerOverMainRef.current = true
      }
    }
    const onPointerLeaveMain = () => {
      pointerOverMainRef.current = false
    }
    const onScroll = () => {
      if (typeof window === 'undefined') return
      if (window.scrollY > 0) {
        sawScrolledAway = true
      } else if (sawScrolledAway) {
        // A transient scroll that returned to scrollY === 0 before passive
        // exposure elapsed resets the timer, without wiping an already-earned
        // exposure on a brief wheel bounce back to the top.
        sawScrolledAway = false
        if (!guidanceExposedRef.current) scheduleExposure()
      }
    }
    main.addEventListener('pointermove', onPointerOverMain, true)
    main.addEventListener('mousemove', onPointerOverMain, true)
    main.addEventListener('pointerdown', onPointerOverMain, true)
    main.addEventListener('touchstart', onPointerOverMain, true)
    main.addEventListener('mousedown', onPointerOverMain, true)
    main.addEventListener('pointerleave', onPointerLeaveMain)
    main.addEventListener('mouseleave', onPointerLeaveMain)
    window.addEventListener('scroll', onScroll, true)
    return () => {
      clearExposure()
      guidanceExposedRef.current = false
      pointerOverMainRef.current = false
      main.removeEventListener('pointermove', onPointerOverMain, true)
      main.removeEventListener('mousemove', onPointerOverMain, true)
      main.removeEventListener('pointerdown', onPointerOverMain, true)
      main.removeEventListener('touchstart', onPointerOverMain, true)
      main.removeEventListener('mousedown', onPointerOverMain, true)
      main.removeEventListener('pointerleave', onPointerLeaveMain)
      main.removeEventListener('mouseleave', onPointerLeaveMain)
      window.removeEventListener('scroll', onScroll, true)
    }
  }, [showGuidance, completedGuidance])

  const hasPostureLayoutHold = postureLayoutHold !== null
  useEffect(() => {
    if (!hasPostureLayoutHold || typeof window === 'undefined') return
    const rescaleGeometry = () => {
      const hold = postureLayoutHoldRef.current
      if (!hold) return
      const currentContentWidth = readContentWidth(mainRef.current)
      const currentFontPx = readRootFontPx()
      let scale = 1
      if (hold.initialContentWidth > 0 && currentContentWidth > 0) {
        scale *= hold.initialContentWidth / currentContentWidth
      }
      if (
        hold.initialFontPx !== null &&
        hold.initialFontPx > 0 &&
        currentFontPx !== null &&
        currentFontPx > 0
      ) {
        const fontRatio = currentFontPx / hold.initialFontPx
        scale *= fontRatio * fontRatio
      }
      const nextPx = Math.min(
        hold.initialPx,
        Math.max(0, Math.round(hold.initialPx * scale * 64) / 64),
      )
      if (Math.abs(nextPx - hold.px) > 0.25) {
        setPostureLayoutHold((prev) =>
          prev && prev.location === hold.location ? { ...prev, px: nextPx } : prev,
        )
      }
    }
    window.addEventListener('resize', rescaleGeometry)
    window.addEventListener('orientationchange', rescaleGeometry)
    window.visualViewport?.addEventListener('resize', rescaleGeometry)
    let mutationObserver: MutationObserver | null = null
    if (typeof MutationObserver !== 'undefined' && document.documentElement) {
      mutationObserver = new MutationObserver(rescaleGeometry)
      mutationObserver.observe(document.documentElement, {
        attributes: true,
        attributeFilter: ['style', 'class'],
      })
    }
    let resizeObserver: ResizeObserver | null = null
    if (typeof ResizeObserver !== 'undefined' && mainRef.current) {
      resizeObserver = new ResizeObserver(rescaleGeometry)
      resizeObserver.observe(mainRef.current)
    }
    return () => {
      window.removeEventListener('resize', rescaleGeometry)
      window.removeEventListener('orientationchange', rescaleGeometry)
      window.visualViewport?.removeEventListener('resize', rescaleGeometry)
      mutationObserver?.disconnect()
      resizeObserver?.disconnect()
    }
  }, [hasPostureLayoutHold])

  useLayoutEffect(() => {
    const anchor = pendingLayoutAnchorRef.current
    if (!anchor || showGuidance) return
    if (
      (anchor.location === 'form' && completedGuidance) ||
      (anchor.location === 'status' && !completedGuidance)
    ) {
      pendingLayoutAnchorRef.current = null
      return
    }
    const anchorEl = anchor.anchorEl.isConnected
      ? anchor.anchorEl
      : findPostureAnchorElement(anchor.location === 'status')
    if (!anchorEl || typeof window === 'undefined') {
      pendingLayoutAnchorRef.current = null
      return
    }
    const nowRect = anchorEl.getBoundingClientRect()
    const nowDocTop = nowRect.top + window.scrollY
    const docDrift = nowDocTop - anchor.beforeAnchorDocTop
    if (
      !anchor.calibrated &&
      Math.abs(docDrift) > 0.25 &&
      postureLayoutHold !== null &&
      postureLayoutHold.location === anchor.location &&
      postureLayoutHold.px > 0
    ) {
      const nextHold = Math.max(0, Math.round((postureLayoutHold.px - docDrift) * 100) / 100)
      anchor.calibrated = true
      if (Math.abs(nextHold - postureLayoutHold.px) > 0.25) {
        setPostureLayoutHold((prev) =>
          prev && prev.location === anchor.location
            ? { ...prev, px: nextHold, initialPx: nextHold }
            : prev,
        )
        return
      }
    }
    if (
      typeof window.scrollTo === 'function' &&
      (Math.abs(window.scrollY - anchor.beforeScrollY) > 0.5 ||
        Math.abs(window.scrollX - anchor.beforeScrollX) > 0.5)
    ) {
      try {
        window.scrollTo({
          left: anchor.beforeScrollX,
          top: anchor.beforeScrollY,
          behavior: 'instant',
        })
      } catch {
        window.scrollTo(anchor.beforeScrollX, anchor.beforeScrollY)
      }
    }
    const finalTop = anchorEl.getBoundingClientRect().top
    if (Math.abs(finalTop - anchor.beforeAnchorTop) > 1) {
      keepFocusedInViewport(mainRef.current)
    }
    pendingLayoutAnchorRef.current = null
  }, [showGuidance, completedGuidance, postureLayoutHold])

  // An emergency appeal still needs its own guidance when a newer receipt
  // is on screen. Only a render for the admitted original can confirm it.
  const currentAppealMatch = state === 'done' && !result?.emergency_redirect
    ? visibleAppealGuidance.find(item => item.attempt === contestAttempt.current) ?? null
    : null
  const currentAppealGuidance = currentAppealMatch !== null
    && !currentAppealMatch.keepFormSurface
    && !draftEdited
  const deferredUrgentAnnouncement = (
    <div
      aria-live="assertive"
      aria-atomic="true"
      data-urgent-announcement=""
      style={{
        position: 'fixed',
        width: '1px',
        height: '1px',
        padding: 0,
        margin: '-1px',
        overflow: 'hidden',
        clip: 'rect(0, 0, 0, 0)',
        clipPath: 'inset(50%)',
        whiteSpace: 'nowrap',
        border: 0,
        pointerEvents: 'none',
      }}
    >
      {deferredUrgentCount > 0 ? (
        <span key={deferredUrgentSeq}>
          If someone may be in danger, call <a href="tel:911" tabIndex={-1}>911</a> now
        </span>
      ) : null}
    </div>
  )
  const renderWarning = (
    item: AppealGuidance,
    isSecondary: boolean,
    extraLiveAnnouncement?: ReactNode,
  ) => (
    <Deflection key={item.attempt.number} reportId={item.reportId} queued={item.queued}
                receipt={item.attempt.receipt} renderToken={item.renderToken} appeal
                seals={seals} place={place}
                attemptNumber={item.attempt.number} offeredWarnings={offeredWarnings}
                secondary={isSecondary} preAnnounced={item.preAnnounced}
                extraLiveAnnouncement={extraLiveAnnouncement} />
  )
  const primaryAppealWarning = currentAppealGuidance ? currentAppealMatch : null
  const secondaryWarnings = visibleAppealGuidance
    .filter(item => item !== primaryAppealWarning)
    .map(item => renderWarning(item, true))
  const warnings = primaryAppealWarning
    ? [renderWarning(primaryAppealWarning, false, result?.emergency_redirect ? undefined : deferredUrgentAnnouncement), ...secondaryWarnings]
    : secondaryWarnings
  const hasResultNotice = Boolean(result?.receipt
    && notices.some(item => item.attempt.receipt === result.receipt))
  const hasResultWarning = Boolean(result?.receipt
    && appealGuidance.some(item => item.attempt.receipt === result.receipt))
  const showPriorReceipt =
    (draftEdited && result !== null && !result.emergency_redirect)
    || (state === 'failed' && result !== null && !result.emergency_redirect
      && result.disposition === 'admitted' && Boolean(result.card_id)
      && !hasResultNotice && !hasResultWarning)
  const showAppealForm = Boolean(result?.receipt)
    && contestState !== 'sending' && !(contestState && typeof contestState === 'object')
    && !hasResultWarning
    && (state === 'done' || (state === 'failed' && showPriorReceipt))
  // Her retry's button leaves with its reviewResponseWords.unconfirmed notice while the retry is
  // out; its notice stays, and tells the answer, so it takes her place once.
  // A later retry's mark is not this notice's to use up: she may press it
  // before this notice's own effect has run.
  const takeRetry = (number: number) => (target: HTMLElement) => {
    if (retried.current === number) retried.current = null
    return place(target)
  }
  const earlierAppeals = (
    <div aria-live="polite">
      {notices.filter(item => item.attempt.receipt !== shownReceipt).map(item => (
        <AppealOutcomeNotice key={item.attempt.number} item={item}
                          place={retried.current === item.attempt.number ? takeRetry(item.attempt.number) : undefined}
                          onRetry={() => { appealAgain(item) }} />
      ))}
    </div>
  )

  if (currentAppealGuidance || (state === 'done' && result?.emergency_redirect)) {
    // A queued submission has no report_id yet — the deflection still
    // renders (guidance to a person never waits on a queue), but its
    // seal needs a report to attach to, so it seals only when there is
    // one. Claiming a seal for a record that does not exist would be
    // the false event the whole seal-at-render rule exists to prevent.
    return <>
      {result?.emergency_redirect && <Deflection
        reportId={result.report_id}
        queued={result.disposition === 'queued'}
        receipt={result.receipt}
        renderToken={result.render_token}
        seals={seals} place={place}
        extraLiveAnnouncement={deferredUrgentAnnouncement}
      />}
      {warnings}
      {earlierAppeals}
    </>
  }

  const guidance = (
    <section
      ref={guidanceRef}
      className="intake-emergency-guidance"
      aria-labelledby="intake-emergency-heading"
      onFocus={() => {
        guidanceFocusedRef.current = true
        setGuidanceFocused(true)
      }}
      onBlur={(event) => {
        // A safe reply must not remove the link someone is using.
        if (!event.currentTarget.contains(event.relatedTarget)) {
          if (!elevateSafetyLineRef.current && !responseLatch.current) {
            capturePostureHoldBeforeLower(event.relatedTarget)
          }
          guidanceFocusedRef.current = false
          setGuidanceFocused(false)
        }
      }}
    >
      <h2 id="intake-emergency-heading">If someone may be in danger</h2>
      <SafetyLine />
    </section>
  )

  return <>
    <main ref={mainRef}>
      <h1>Report a campus issue</h1>
      <div className="intake-orientation">
        <p>
          Use this form to report a non-emergency campus issue. No account or
          sign-in is required to write a report here.
        </p>
        <p>
          If someone may be in immediate danger, use the emergency phone numbers
          at the top of this page. Do not use this form. After you send a
          report, status information appears below this form on this page.{' '}
          <small>DRAFT — not seated</small>
        </p>
      </div>
      {/* ARCHITECTURE.md 5.8: an earlier receipt's emergency direction is
          read before any other response on the page. */}
      {warnings}
      {earlierAppeals}
      {deferredUrgentAnnouncement}
      {showGuidance && !completedGuidance && guidance}
      {!showGuidance && !completedGuidance && postureLayoutHold?.location === 'form' && postureLayoutHold.px > 0 && (
        <div
          aria-hidden="true"
          data-posture-layout-hold=""
          style={{ height: `${postureLayoutHold.px}px`, pointerEvents: 'none' }}
        />
      )}
      <form
        ref={formRef}
        onSubmit={submit}
        className={draftEdited ? 'report-form report-form--edited' : 'report-form'}
        data-draft-state={draftEdited ? 'edited' : undefined}
        aria-describedby={draftEdited ? undefined : 'report-status'}
      >
        <label htmlFor="content">What is happening, and where?</label>
        <textarea
          id="content"
          ref={reportField}
          required
          rows={5}
          maxLength={20000}
          value={text}
          onChange={(e) => {
            disarmConsequentialPresses()
            if (postureLayoutHold?.location === 'status') {
              clearPostureLayoutHold()
            }
            setText(e.target.value)
            if (failedDraftRef.current !== null || failedText !== null) {
              failedDraftRef.current = null
              setFailedText(null)
            }
          }}
          disabled={state === 'sending'}
        />
        <button
          type="submit"
          data-action-key="report-submit"
          disabled={state === 'sending' || failedUnchanged || !text.trim()}
        >
          {state === 'sending' ? 'Sending…' : 'Send report'}
        </button>
      </form>
      <div
        id="report-status"
        ref={statusRef}
        tabIndex={-1}
        role="status"
        aria-live="polite"
      >
        {/* Identity changes on every completion; the live status node stays. */}
        <div key={completion}>
          {showGuidance && completedGuidance && guidance}
          {!showGuidance && completedGuidance && postureLayoutHold?.location === 'status' && postureLayoutHold.px > 0 && (
            <div
              aria-hidden="true"
              data-posture-layout-hold=""
              style={{ height: `${postureLayoutHold.px}px`, pointerEvents: 'none' }}
            />
          )}
          {state === 'sending' && (
            <div className="banner banner--pending">
              <strong>Not yet received.</strong> If this page closes before
              confirmation, your report is NOT saved. Call Campus Facilities{' '}
              <strong><a href="tel:555-0100">555-0100 (demo)</a></strong>, or use the manual path.
            </div>
          )}
          {/* Ruling 201: unseated words render under the DRAFT mark.
              ponytail: a static mark; WS-1's instrument refuses them on a
              real campus, and until it lands this page is fictional only. */}
          {state === 'failed' && (
            <div className="report-failure">
              <div id={failureNoticeId} className="banner banner--pending">
                {/* A failed reply is not proof the server did not commit. */}
                <strong>We could not confirm that your report was
                received.</strong> Your words are still in the form. You can
                send them again. To reach someone by phone, call Campus
                Facilities at <a href="tel:555-0100">555-0100 (demo)</a>. If
                anyone is in danger, call <a href="tel:911">911</a> now.{' '}
                <small>DRAFT — not seated</small>
              </div>
              {failedUnchanged && (
                <button
                  ref={retryButtonRef}
                  type="button"
                  className="button--retry"
                  data-action-key="report-retry"
                  disabled={!text.trim()}
                  aria-describedby={failureNoticeId}
                  onClick={retryReport}
                >
                  Send report again
                </button>
              )}
            </div>
          )}
          {state === 'done' && !draftEdited && result && !result.emergency_redirect &&
            result.disposition === 'admitted' && result.card_id && (
            <div className="banner banner--ok">
              <strong>Received.</strong> Your report is on the record.
              {result.receipt && <ReceiptLink receipt={result.receipt} />}
            </div>
          )}
          {state === 'done' && !draftEdited && result && !result.emergency_redirect &&
            result.disposition === 'queued' && (
            <div className="banner">
              <strong>Received, and waiting in line.</strong> Campus is
              getting an unusual number of reports right now, so yours is
              queued rather than opened yet — it is saved, it is not lost,
              and it will be picked up.{' '}
              <strong>If this is urgent, do not wait for us.</strong> Call
              Campus Facilities <strong><a href="tel:555-0100">555-0100 (demo)</a></strong>, or <a href="tel:911">911</a> if
              anyone is in danger.
            </div>
          )}
        </div>
        {!draftEdited && contest === 'failed' && (
          <div className="banner banner--pending">
            <strong>{reviewResponseWords.unconfirmed}</strong>{' '}
            {reviewResponseWords.retry}
          </div>
        )}
        {!draftEdited && contest && typeof contest === 'object' && (
          contest.queued ? (
            <div className="banner">
              <QueuedAppealWords />
            </div>
          ) : (
            <div className="banner banner--ok">
              {contest.words} <small>DRAFT — not seated</small>
            </div>
          )
        )}
      </div>
      {showPriorReceipt && result && (
        <div
          ref={priorReceiptRef}
          tabIndex={-1}
          className="prior-receipt"
          data-prior-receipt="true"
          aria-live="polite"
        >
          {result.disposition === 'admitted' && result.card_id && (
            <div className="banner banner--ok banner--prior" data-receipt-state="prior">
              <strong>Received.</strong> Your report is on the record.
              {result.receipt && <ReceiptLink receipt={result.receipt} />}
            </div>
          )}
          {result.disposition === 'queued' && (
            <div className="banner banner--prior" data-receipt-state="prior">
              <strong>Received, and waiting in line.</strong> Campus is
              getting an unusual number of reports right now, so yours is
              queued rather than opened yet — it is saved, it is not lost,
              and it will be picked up.{' '}
              <strong>If this is urgent, do not wait for us.</strong> Call
              Campus Facilities <strong><a href="tel:555-0100">555-0100 (demo)</a></strong>, or <a href="tel:911">911</a> if
              anyone is in danger.
            </div>
          )}
          {draftEdited && contest === 'failed' && (
            <div className="banner banner--pending">
              <strong>{reviewResponseWords.unconfirmed}</strong>{' '}
              {reviewResponseWords.retry}
            </div>
          )}
          {draftEdited && contest && typeof contest === 'object' && (
            contest.queued ? (
              <div className="banner">
                <QueuedAppealWords />
              </div>
            ) : (
              <div className="banner banner--ok">
                {contest.words} <small>DRAFT — not seated</small>
              </div>
            )
          )}
        </div>
      )}
      {showAppealForm && result?.receipt && (
        <form
          ref={appealFormRef}
          onSubmit={(e) => { void contestIt(e, result.receipt ?? undefined) }}
          aria-describedby={showPriorReceipt ? undefined : 'report-status'}
        >
          <label htmlFor="contest-why">
            What is wrong with how this was handled?
          </label>
          <div id="contest-limit" aria-live="polite" aria-atomic="true" style={{ display: 'grid' }}>
            Up to {contestLimit.toLocaleString('en-US')} characters.
            {/* Keep the hint's space when it wraps so the controls stay put. */}
            <span style={{ gridArea: '2 / 1', visibility: excess ? 'hidden' : 'visible' }}>
              Spaces and line breaks count.
            </span>
            {excess > 0 && (
              <strong style={{ gridArea: '2 / 1' }}>
                Remove {excess} {excess === 1 ? 'character' : 'characters'}.
              </strong>
            )}
          </div>
          <textarea
            id="contest-why"
            required
            rows={3}
            aria-describedby="contest-limit"
            aria-invalid={excess > 0 || undefined}
            value={why}
            onInput={(e) => editContest(e.currentTarget.value)}
            onChange={(e) => {
              // React can skip onChange when input restores the value before a silent edit.
              // Handle input above and keep this path for change-only edits.
              if (e.nativeEvent.type !== 'input') editContest(e.currentTarget.value)
            }}
          />
          <button
            type="submit"
            data-action-key={`appeal-submit:${result.receipt}`}
            disabled={!canContest}
          >
            Say this is wrong
          </button>
          <p className="dim"><small>DRAFT — not seated</small></p>
        </form>
      )}
      {/* #528: any person may ask a named human what the campus holds or
          did about her. After the guidance, outside the banner. H-29 is
          the founder's DRAFT (ruling 69). */}
      <p ref={askParagraphRef}><a href="/ask">Ask a person at the campus</a>{' '}
        <small>DRAFT — not seated</small></p>
    </main>
  </>
}

// An earlier receipt's appeal outcome: when not received, the page's
// existing words and that receipt's own retry (her words as sent); when
// received, the server's own words under the mark; always that receipt's link.
function QueuedAppealWords() {
  return <>
    We saved what you said, but it is still waiting in line. Do not
    wait for it. Call Campus Facilities{' '}
    <strong><a href="tel:555-0100">555-0100 (demo)</a></strong>, or{' '}
    <a href="tel:911">911</a> if anyone is in danger.{' '}
    <small>DRAFT — not seated</small>
  </>
}

function AppealOutcomeNotice({ item, onRetry, place }: { item: AppealNotice; onRetry: () => void;
  place?: (target: HTMLElement) => boolean }) {
  const told = useId()
  const { reply } = item
  const notice = useRef<HTMLDivElement>(null)
  useEffect(() => {
    if (place && notice.current) place(notice.current)
  }, [])
  const queued = typeof reply === 'object' && reply.queued
  return (
    <div ref={notice} tabIndex={-1} className={reply === 'failed' ? 'banner banner--pending'
      : reply === 'sending' || queued ? 'banner' : 'banner banner--ok'}>
      {reply === 'failed' && <p>
        <span id={told}><strong>{reviewResponseWords.unconfirmed}</strong>{' '}{reviewResponseWords.retry}</span>{' '}
        <button type="button" data-action-key={`appeal-retry:${item.attempt.receipt}`}
                onClick={onRetry} aria-describedby={told}>
          Say this is wrong
        </button>
      </p>}
      {typeof reply === 'object' && (
        queued
          ? <p><QueuedAppealWords /></p>
          : <p>{reply.words} <small>DRAFT — not seated</small></p>
      )}
      <ReceiptLink receipt={item.attempt.receipt} />
    </div>
  )
}

// MB-1 (ruling 144): her receipt's link to that one report's status. The
// sentence is the hand's draft (ruling 69) and carries its mark; the page's
// ruling-147 mark is the standing header's, so the link draws none.
function ReceiptLink({ receipt }: { receipt: string }) {
  return (
    <p>
      Keep this link to see what happens to your report. We cannot give it
      to you again. <small>DRAFT — not seated</small>{' '}
      <a href={`/r/${receipt}`}>Your report&apos;s status</a>
    </p>
  )
}

// How long one render-seal attempt (its headers and its body) may wait
// before the page shows the failure words and an enabled retry —
// PROVISIONAL (ruling 72): chosen by the hand on 2026-10-25, unmeasured,
// with its row in exchange/PROVISIONAL_SETTINGS.md.
const SEAL_WAIT_MS = 10_000
// Maximum deferral bound while an armed pointer contact is held so emergency
// 911 guidance and its §5.8 seal can never stall indefinitely.
const DEFER_URGENT_MAX_MS = 3_000

function Deflection({
  reportId,
  queued,
  receipt,
  renderToken,
  appeal = false,
  secondary = false,
  preAnnounced = false,
  seals,
  place,
  attemptNumber,
  offeredWarnings,
  extraLiveAnnouncement,
}: {
  reportId: string | null
  queued: boolean
  receipt: string | null
  renderToken: string | null
  appeal?: boolean
  secondary?: boolean
  preAnnounced?: boolean
  seals: Map<string, Seal>
  place: (target: HTMLElement) => boolean
  attemptNumber?: number
  offeredWarnings?: Set<number>
  extraLiveAnnouncement?: ReactNode
}) {
  // §5.8: the deflection RENDERED — confirm that render. The seal
  // fires from the render effect, never from the submit path: a seal for
  // an unshown surface would be a false event.
  // The callback deduplicates per card, including a lost reply followed by
  // a retry, and including a warning that mounts again because it moved on
  // the page (the page holds the seals). An attempted request is not a
  // confirmed seal or a human ack.
  const activeReport = useRef<string | null>(null)
  const [confirmation, setConfirmation] = useState<{
    reportId: string | null
    state: 'pending' | 'retrying' | 'failed' | 'confirmed'
  }>(() => ({ reportId,
    state: reportId !== null && seals.get(reportId)?.confirmed ? 'confirmed' : 'pending' }))
  const headingId = useId()
  const Surface = secondary ? 'section' : 'main'
  const Heading = secondary ? 'h2' : 'h1'
  const headingRef = useRef<HTMLHeadingElement>(null)
  const protectedElRef = useRef<HTMLElement | null>(null)
  const focused = useRef(false)
  const [focusKeptAway, setFocusKeptAway] = useState(false)
  useEffect(() => () => {
    if (protectedElRef.current) {
      releaseUrgentFocusProtection(protectedElRef.current)
      protectedElRef.current = null
    }
  }, [])
  useEffect(() => {
    const heading = headingRef.current
    if (focused.current || !heading) return
    if (attemptNumber !== undefined && offeredWarnings?.has(attemptNumber)) {
      focused.current = true
      return
    }
    if (attemptNumber !== undefined) offeredWarnings?.add(attemptNumber)
    // A direction is read first; it takes her place only by the page's rule.
    if (place(heading)) {
      focused.current = true
      protectedElRef.current = heading
      protectUrgentFocus(heading)
    } else {
      const active = heading.ownerDocument.activeElement
      const deflectionEl = heading.closest('.deflection')
      const inDeflection = active instanceof HTMLElement && deflectionEl !== null && deflectionEl.contains(active)
      if (inDeflection) {
        protectedElRef.current = active
        protectUrgentFocus(active)
      } else {
        if (!secondary && !preAnnounced) {
          setFocusKeptAway(true)
        }
        if (active instanceof HTMLElement && active.closest('.safety-line, a[href^="tel:"]') !== null) {
          protectedElRef.current = active
          protectUrgentFocus(active)
        }
      }
    }
  }, [secondary])

  async function confirmRender(retry = false) {
    if (reportId === null || typeof renderToken !== 'string' || !renderToken) return
    if (retry) disarmConsequentialPresses()
    const show = (state: 'confirmed' | 'failed') => {
      if (activeReport.current === reportId) {
        disarmConsequentialPresses()
        setConfirmation({ reportId, state })
      }
    }
    const earlier = seals.get(reportId)
    if (earlier && (earlier.pending || earlier.confirmed)) {
      earlier.show = show
      if (earlier.confirmed) show('confirmed')
      return
    }
    const attempt: Seal = { pending: true, confirmed: false, show }
    seals.set(reportId, attempt) // synchronous guard against repeated clicks
    setConfirmation({ reportId, state: retry ? 'retrying' : 'pending' })
    // Each attempt is bounded, headers and body; the abort lands in the catch.
    const controller = new AbortController()
    const bound = setTimeout(() => { controller.abort() }, SEAL_WAIT_MS)
    try {
      const response = await fetch(`/api/reports/${reportId}/deflection-rendered`, {
        method: 'POST',
        signal: controller.signal,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ render_token: renderToken }),
      })
      if (!response.ok) throw new Error('Render confirmation refused')
      const body: unknown = await response.json()
      if (typeof body !== 'object' || body === null || Array.isArray(body)
          || !('sealed' in body) || body.sealed !== true
          || !('already_sealed' in body) || typeof body.already_sealed !== 'boolean') {
        throw new Error('Render confirmation missing')
      }
      attempt.confirmed = true
      if (seals.get(reportId) === attempt) attempt.show('confirmed')
    } catch {
      if (seals.get(reportId) === attempt) attempt.show('failed')
    } finally {
      clearTimeout(bound)
      attempt.pending = false
    }
  }

  useEffect(() => {
    // No reportId means the submission is QUEUED: the guidance below is
    // shown regardless (it is for the person, not the record), but there
    // is no report to seal against yet. Sealing anyway would attest a
    // deflection on a record that does not exist. Without the page's capability
    // there is no authority to seal either; help still renders below.
    activeReport.current = reportId
    void confirmRender()
    return () => { activeReport.current = null }
  }, [reportId, renderToken])

  const confirmationState = confirmation.reportId === reportId
    ? confirmation.state : 'pending'

  return (
    <Surface className="deflection" aria-labelledby={secondary ? headingId : undefined}>
      <Heading
        id={headingId}
        ref={headingRef}
        tabIndex={-1}
        aria-live={(secondary || focusKeptAway) && !preAnnounced ? 'assertive' : undefined}
      >
        {focusKeptAway ? (
          <span>
            If someone may be in danger, call <a href="tel:911">911</a> now
          </span>
        ) : (
          <>If someone may be in danger, call <a href="tel:911">911</a> now</>
        )}
      </Heading>
      <p>
        Your words suggest this could be an emergency. <strong>Call <a href="tel:911">911</a></strong>,
        or Campus Safety at <strong><a href="tel:555-0199">555-0199 (demo)</a></strong> — a person
        answers, immediately.
      </p>
      {queued && appeal ? (
        <p>We saved what you said, but it is still waiting in line. Do not wait for it.{' '}
          <small>DRAFT — not seated</small></p>
      ) : queued ? (
        <p>
          Your report is <strong>saved but still waiting in line</strong> —
          campus is receiving an unusual number of reports right now, so
          it has not been opened yet and has no reference number.{' '}
          <strong>Do not wait for it.</strong> Call the numbers above.
        </p>
      ) : (
        <p>
          Your report was <strong>not discarded</strong> — it continues on
          the normal path too, and the campus team will see it.
          {confirmationState === 'confirmed' && (
            <> Redirecting you to people is a step we record, not an exit.</>
          )}
        </p>
      )}
      {/* R201: the server mints this receipt only on a fictional campus.
          Until words are seated, a receiptless reply gets no new prose. */}
      {reportId !== null && typeof receipt === 'string' && receipt.length > 0
        && typeof renderToken === 'string' && renderToken.length > 0 && (
        <div role="status" aria-live="polite">
          {confirmationState === 'confirmed' && <p>This guidance was recorded.</p>}
          {(confirmationState === 'failed' || confirmationState === 'retrying') && (
            <>
              <p>We could not confirm that this guidance was recorded. Do not
                wait for confirmation — call the numbers above.</p>
              <button type="button" data-action-key={`seal-retry:${reportId ?? ''}`}
                      onClick={() => { void confirmRender(true) }}
                      disabled={confirmationState === 'retrying'}>
                Try recording this guidance again
              </button>
            </>
          )}
        </div>
      )}
      <p className="dim">
        This screen is shown by a fixed rule, before any AI reads your
        report. It errs toward showing you this — a false alarm here is
        cheap; a missed emergency is not.
      </p>
      {receipt && <ReceiptLink receipt={receipt} />}
      {extraLiveAnnouncement}
    </Surface>
  )
}
