import { useCallback, useContext, useEffect, useId, useRef, useState } from 'react'

import type { CardNotice } from './CaseRoom'
import type { LedgerEntry } from './Ledger'
import { hasVisibleCharacter } from './reason'
import {
  authEpochOf, Drafts, tagAuthError, useAct, useActed, useConsoleRead, useDraft,
  useInFlight, useRefusal, useSeatMemory,
} from './session'
import { visibleOrFallback } from './visibleText'

// Wave J (issue 3747) — Quiet Cockpit CaseRoom / Notice Action Controls (5 controls)
// per Founder Ruling B2 + Standing F5 (`DRAFT, not locked` operator labels).
//
// Sibling surface mounted below `<CaseRoom>` inside `<SessionRead>` when a
// card is open:
//   1. Withdraw approved notice      POST /api/console/notices/{notice_id}/withdraw
//   2. Draft instruction line        POST /api/console/notices/{notice_id}/instruction
//   3. Record correction             POST /api/console/cards/{card_id}/corrections
//   4. Open confession notice        POST /api/console/cards/{card_id}/confessions
//   5. Reopen terminal card          POST /api/console/cards/{card_id}/reopen
//
// Routine operator labels only under Standing F5, carrying the single
// `DRAFT, not locked` mark. Every committing act uses the house 900ms
// `HoldToSign` ceremony (ink ring with `data-safety-motion` + accessible
// Enter/click Confirm/Cancel step), `useDraft` wired to `useAct`, `useInFlight`
// single-flight disarming, `useRefusal` with DON'T 6 visible-glyph fallback,
// and strict server payloads with no client-supplied actor fields.

export const HOLD_MS = 900

const COMPAT_CLICK_MS = 450
const MAX_HARMED_RECIPIENTS = 500
const DRAFT_MARK = 'DRAFT, not locked'
const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i
const MEMBER_REF_RE = /^[!-~]{1,64}$/
const TZ_AWARE_ISO_RE = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})(?::(\d{2})(?:\.(\d{1,6}))?)?(Z|([+-])(\d{2}):(\d{2}))$/i
const EDITABLE_NOTICE_STATES = new Set(['draft', 'pending_approval'])
const REOPENABLE_STATES = new Set([
  'resolved',
  'resolved_pending_proof',
  'closed_unverified',
  'closed_not_campus',
])

export type Seat = {
  handle: string
  display_name?: string
}

type ReadOutcome<T> =
  | { kind: 'ok'; data: T }
  | { kind: 'forbidden'; message: string }
  | { kind: 'not_found'; message: string }
  | { kind: 'failed'; message: string }

type CardActionSnapshot = {
  cardId: string
  seatHandle: string
  openEpoch: number
  acted: number
  caseRoomActed: number
  holdsActed: number
  notices: ReadOutcome<CardNotice[]>
  ledger: ReadOutcome<LedgerEntry[]>
  cardBase: string | null
}

type CardBanner =
  | { kind: 'acted'; message: string }
  | { kind: 'stale'; key: string; message: string }

function bannerKey(cardId: string): string {
  return `cna:banner:${cardId}`
}

function parseBanner(raw: string | null): CardBanner | null {
  if (!raw) return null
  try {
    const parsed: unknown = JSON.parse(raw)
    if (!isObject(parsed)) return null
    if (
      parsed.kind === 'acted'
      && typeof parsed.message === 'string'
      && parsed.message.length > 0
    ) {
      return { kind: 'acted', message: parsed.message }
    }
    if (
      parsed.kind === 'stale'
      && typeof parsed.key === 'string'
      && parsed.key.length > 0
      && typeof parsed.message === 'string'
      && parsed.message.length > 0
    ) {
      return { kind: 'stale', key: parsed.key, message: parsed.message }
    }
    return null
  } catch {
    return null
  }
}

function serializeBanner(banner: CardBanner | null): string | null {
  return banner ? JSON.stringify(banner) : null
}

type HoldNamed = { act: string; name: string }

const CONFIRM = (label: string) => `Confirm: ${label.replace(/^Hold to /, '')}`

function signerName(seat: Seat): string {
  return seat.display_name || seat.handle
}

function isObject(v: unknown): v is Record<string, unknown> {
  return v !== null && typeof v === 'object' && !Array.isArray(v)
}

function isValidNotice(v: unknown): v is CardNotice {
  if (!isObject(v)) return false
  if (typeof v.notice_id !== 'string' || typeof v.state !== 'string') return false
  if (typeof v.owner_ref !== 'string') return false
  if (!isObject(v.words)) return false
  return v.words.instruction === null || typeof v.words.instruction === 'string'
}

function isValidLedgerEntry(v: unknown): v is LedgerEntry {
  if (!isObject(v)) return false
  return typeof v.event_id === 'string'
    && typeof v.seq === 'number'
    && typeof v.literal === 'string'
    && typeof v.recorded_at === 'string'
}

function parseHarmedRefs(raw: string): {
  refs: string[]
  invalid: string[]
  blankOnlyPunctuation: boolean
  tooMany: boolean
} {
  const parts = raw
    .split(/[\s,]+/)
    .map((part) => part.trim())
    .filter((part) => part.length > 0)
  const invalid = parts.filter((part) => !MEMBER_REF_RE.test(part))
  const blankOnlyPunctuation = hasVisibleCharacter(raw) && parts.length === 0
  const tooMany = parts.length > MAX_HARMED_RECIPIENTS
  return { refs: parts, invalid, blankOnlyPunctuation, tooMany }
}

function isTzAwareIso(raw: string): boolean {
  const trimmed = raw.trim()
  const match = TZ_AWARE_ISO_RE.exec(trimmed)
  if (!match) return false
  const year = Number(match[1])
  const month = Number(match[2])
  const day = Number(match[3])
  const hour = Number(match[4])
  const minute = Number(match[5])
  const second = match[6] !== undefined ? Number(match[6]) : 0
  if (month < 1 || month > 12) return false
  if (day < 1 || day > 31) return false
  if (hour > 23 || minute > 59 || second > 59) return false
  if (match[8].toUpperCase() !== 'Z') {
    const offHour = Number(match[10])
    const offMin = Number(match[11])
    if (offHour > 23 || offMin > 59) return false
  }
  const utcCheck = new Date(Date.UTC(year, month - 1, day, hour, minute, second))
  if (
    utcCheck.getUTCFullYear() !== year
    || utcCheck.getUTCMonth() !== month - 1
    || utcCheck.getUTCDate() !== day
    || utcCheck.getUTCHours() !== hour
    || utcCheck.getUTCMinutes() !== minute
    || utcCheck.getUTCSeconds() !== second
  ) {
    return false
  }
  return Number.isFinite(Date.parse(trimmed))
}

async function throwRefusal(r: Response, fallback: string): Promise<never> {
  const parsed = await r.json().catch(() => null)
  const detail = typeof parsed?.detail === 'string'
    ? parsed.detail
    : parsed?.detail !== null
      && typeof parsed?.detail === 'object'
      && !Array.isArray(parsed.detail)
      && typeof (parsed.detail as { message?: unknown }).message === 'string'
      ? (parsed.detail as { message: string }).message
      : null
  throw new Error(detail || `${fallback} (${r.status})`)
}

async function readErrorSentence(r: Response, fallback: string): Promise<string> {
  try {
    await throwRefusal(r, fallback)
    return `${fallback} (${r.status})`
  } catch (err) {
    return visibleOrFallback((err as Error).message, `${fallback} (${r.status})`)
  }
}

async function postAction({
  url,
  payload,
  fallback,
  answer,
  onStatus,
}: {
  url: string
  payload: Record<string, unknown>
  fallback: string
  answer: (r: Response) => Response
  onStatus?: (status: number) => void
}): Promise<Record<string, unknown> | null> {
  let raw: Response
  try {
    raw = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
  } catch (err) {
    throw new Error(visibleOrFallback((err as Error)?.message, fallback))
  }
  const r = answer(raw)
  if (!r.ok) {
    onStatus?.(r.status)
    try {
      await throwRefusal(r, fallback)
    } catch (err) {
      const next = new Error(
        visibleOrFallback((err as Error)?.message, `${fallback} (${r.status})`),
      )
      tagAuthError(next, r)
      throw next
    }
  }
  const body: unknown = await r.json().catch(() => null)
  return isObject(body) ? body : null
}

function HoldToSign({
  ready,
  sending,
  draftKey,
  label,
  small,
  weight,
  named,
  onCommit,
}: {
  ready: boolean
  sending: boolean
  draftKey?: string
  label: string
  small: string
  weight: string
  named?: HoldNamed
  onCommit: () => Promise<boolean>
}) {
  const weightId = useId()
  const [holding, setHolding] = useState(false)
  const [confirming, setConfirming] = useState(false)
  const [localSending, setLocalSending] = useState(false)
  const busy = sending || localSending
  const confirmingRef = useRef(false)
  const inFlight = useRef(false)
  const sendingRef = useRef(busy)
  sendingRef.current = busy
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const holdSource = useRef<'pointer' | 'key' | null>(null)
  const activePointerId = useRef<number | null>(null)
  const committedPointerId = useRef<number | null>(null)
  const suppressClickUntil = useRef<number>(0)
  const pointerHeldCommitted = useRef(false)
  const detachHoldGuards = useRef<(() => void) | null>(null)
  const detachPostCommitPointer = useRef<(() => void) | null>(null)
  const stepInteracting = useRef(false)
  const stepInteractSeq = useRef(0)
  const readyRef = useRef(ready)
  readyRef.current = ready
  const onCommitRef = useRef(onCommit)
  onCommitRef.current = onCommit
  const lastDraft = useRef(draftKey)
  const control = useRef<HTMLButtonElement | null>(null)
  const stepRef = useRef<HTMLDivElement | null>(null)
  const returnFocus = useRef(false)

  const clearPostCommitPointer = useCallback(() => {
    if (detachPostCommitPointer.current !== null) {
      detachPostCommitPointer.current()
      detachPostCommitPointer.current = null
    }
    pointerHeldCommitted.current = false
    committedPointerId.current = null
  }, [])

  const clearClickSuppression = useCallback(() => {
    suppressClickUntil.current = 0
    clearPostCommitPointer()
  }, [clearPostCommitPointer])

  const armClickSuppression = useCallback(() => {
    suppressClickUntil.current = Date.now() + COMPAT_CLICK_MS
  }, [])

  const finishPostCommitPointer = useCallback((pointerId?: number) => {
    if (!pointerHeldCommitted.current) return
    if (
      committedPointerId.current !== null
      && typeof pointerId === 'number'
      && pointerId !== committedPointerId.current
    ) {
      return
    }
    clearPostCommitPointer()
    armClickSuppression()
  }, [clearPostCommitPointer, armClickSuppression])

  const watchPostCommitPointer = useCallback((pointerId: number | null) => {
    clearPostCommitPointer()
    pointerHeldCommitted.current = true
    committedPointerId.current = pointerId
    const onWindowRelease = (ev: PointerEvent) => {
      finishPostCommitPointer(typeof ev.pointerId === 'number' ? ev.pointerId : undefined)
    }
    const onHide = () => {
      clearClickSuppression()
    }
    const onVisibility = () => {
      if (document.hidden || document.visibilityState === 'hidden') {
        onHide()
      }
    }
    window.addEventListener('pointerup', onWindowRelease, { capture: true })
    window.addEventListener('pointercancel', onWindowRelease, { capture: true })
    window.addEventListener('pagehide', onHide)
    document.addEventListener('visibilitychange', onVisibility)
    detachPostCommitPointer.current = () => {
      window.removeEventListener('pointerup', onWindowRelease, { capture: true })
      window.removeEventListener('pointercancel', onWindowRelease, { capture: true })
      window.removeEventListener('pagehide', onHide)
      document.removeEventListener('visibilitychange', onVisibility)
    }
  }, [clearPostCommitPointer, finishPostCommitPointer, clearClickSuppression])

  const clearStepInteracting = useCallback(() => {
    stepInteractSeq.current += 1
    stepInteracting.current = false
  }, [])

  const markStepInteracting = useCallback(() => {
    const seq = ++stepInteractSeq.current
    stepInteracting.current = true
    queueMicrotask(() => {
      if (stepInteractSeq.current === seq) stepInteracting.current = false
    })
  }, [])

  const detachGuards = useCallback(() => {
    if (detachHoldGuards.current !== null) {
      detachHoldGuards.current()
      detachHoldGuards.current = null
    }
  }, [])

  const stop = useCallback(() => {
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    detachGuards()
    holdSource.current = null
    activePointerId.current = null
    setHolding(false)
  }, [detachGuards])

  const close = useCallback((dismissed: boolean) => {
    clearStepInteracting()
    confirmingRef.current = false
    setConfirming(false)
    if (dismissed) {
      if (control.current && !control.current.disabled) {
        returnFocus.current = false
        control.current.focus()
      } else {
        returnFocus.current = true
      }
    } else {
      returnFocus.current = false
    }
  }, [clearStepInteracting])

  const abortHold = useCallback((watchRelease = false) => {
    const wasPointerHolding = timer.current !== null && holdSource.current === 'pointer'
    const pointerId = activePointerId.current
    const hadPointerCommit = pointerHeldCommitted.current
    const committedId = committedPointerId.current
    clearPostCommitPointer()
    stop()
    if (wasPointerHolding || hadPointerCommit) {
      if (watchRelease) {
        watchPostCommitPointer(wasPointerHolding ? pointerId : committedId)
      }
      armClickSuppression()
    }
  }, [clearPostCommitPointer, stop, watchPostCommitPointer, armClickSuppression])

  const attachGuards = useCallback(() => {
    detachGuards()
    const onScrollOrResize = () => {
      abortHold(true)
    }
    const onPopState = () => {
      abortHold(true)
      if (confirmingRef.current && !inFlight.current && !sendingRef.current) {
        close(false)
      }
    }
    const onHide = () => {
      stop()
      clearClickSuppression()
      if (confirmingRef.current && !inFlight.current && !sendingRef.current) {
        close(false)
      }
    }
    const onVisibility = () => {
      if (document.hidden || document.visibilityState === 'hidden') {
        onHide()
      }
    }
    window.addEventListener('scroll', onScrollOrResize, { capture: true, passive: true })
    window.addEventListener('resize', onScrollOrResize, { passive: true })
    window.addEventListener('popstate', onPopState)
    window.addEventListener('pagehide', onHide)
    document.addEventListener('visibilitychange', onVisibility)
    const vv = window.visualViewport
    if (vv) {
      vv.addEventListener('resize', onScrollOrResize, { passive: true })
      vv.addEventListener('scroll', onScrollOrResize, { passive: true })
    }
    detachHoldGuards.current = () => {
      window.removeEventListener('scroll', onScrollOrResize, { capture: true })
      window.removeEventListener('resize', onScrollOrResize)
      window.removeEventListener('popstate', onPopState)
      window.removeEventListener('pagehide', onHide)
      document.removeEventListener('visibilitychange', onVisibility)
      if (vv) {
        vv.removeEventListener('resize', onScrollOrResize)
        vv.removeEventListener('scroll', onScrollOrResize)
      }
    }
  }, [detachGuards, abortHold, stop, clearClickSuppression, close])

  useEffect(() => () => {
    stop()
    clearClickSuppression()
    clearStepInteracting()
  }, [stop, clearClickSuppression, clearStepInteracting])
  useEffect(() => {
    if (!confirming) return
    const dismissOnLeave = () => {
      if (confirmingRef.current && !inFlight.current && !sendingRef.current) {
        close(false)
      }
    }
    const onVisibility = () => {
      if (document.hidden || document.visibilityState === 'hidden') {
        dismissOnLeave()
      }
    }
    window.addEventListener('popstate', dismissOnLeave)
    window.addEventListener('pagehide', dismissOnLeave)
    document.addEventListener('visibilitychange', onVisibility)
    return () => {
      window.removeEventListener('popstate', dismissOnLeave)
      window.removeEventListener('pagehide', dismissOnLeave)
      document.removeEventListener('visibilitychange', onVisibility)
    }
  }, [confirming, close])
  useEffect(() => {
    if (!ready) {
      stop()
      if (!inFlight.current && !sendingRef.current) {
        clearClickSuppression()
        clearStepInteracting()
        confirmingRef.current = false
        setConfirming(false)
      }
    }
  }, [ready, stop, clearClickSuppression, clearStepInteracting])
  useEffect(() => {
    if (busy) stop()
  }, [busy, stop])
  useEffect(() => {
    if (lastDraft.current !== draftKey) {
      lastDraft.current = draftKey
      stop()
      if (!inFlight.current && !sendingRef.current) {
        clearClickSuppression()
        clearStepInteracting()
        confirmingRef.current = false
        setConfirming(false)
      }
    }
  }, [draftKey, stop, clearClickSuppression, clearStepInteracting])
  useEffect(() => {
    if (confirming) stepRef.current?.focus()
  }, [confirming])
  useEffect(() => {
    if (!busy && !ready) returnFocus.current = false
  }, [busy, ready])
  useEffect(() => {
    if (!returnFocus.current || confirming || busy || !ready) return
    returnFocus.current = false
    const at = document.activeElement
    if (at && at !== document.body && at !== control.current) return
    control.current?.focus()
  }, [ready, confirming, busy])

  async function send(): Promise<boolean> {
    if (inFlight.current || sendingRef.current) return false
    inFlight.current = true
    setLocalSending(true)
    try {
      return await onCommitRef.current()
    } finally {
      inFlight.current = false
      setLocalSending(false)
    }
  }

  const commit = () => {
    const source = holdSource.current
    const pointerId = activePointerId.current
    stop()
    if (
      !readyRef.current
      || inFlight.current
      || sendingRef.current
      || document.hidden
      || document.visibilityState === 'hidden'
    ) {
      return
    }
    if (source === 'pointer') {
      watchPostCommitPointer(pointerId)
      armClickSuppression()
    }
    void send()
  }

  function start(source: 'pointer' | 'key', pointerId: number | null) {
    if (!readyRef.current || inFlight.current || sendingRef.current || timer.current !== null) {
      return
    }
    if (document.hidden || document.visibilityState === 'hidden') return
    clearClickSuppression()
    holdSource.current = source
    activePointerId.current = pointerId
    setHolding(true)
    attachGuards()
    timer.current = setTimeout(commit, HOLD_MS)
  }

  function openStep() {
    stop()
    if (!ready || confirming || inFlight.current || busy) return
    confirmingRef.current = true
    setConfirming(true)
  }

  async function confirm() {
    clearStepInteracting()
    if (!readyRef.current || inFlight.current || sendingRef.current) return
    let accepted = false
    try {
      accepted = await send()
    } finally {
      if (accepted) {
        if (confirmingRef.current) close(false)
        else returnFocus.current = false
      } else if (confirmingRef.current) {
        const at = document.activeElement
        const stillHere = !at || at === document.body
          || stepRef.current?.contains(at) === true
        close(stillHere)
      }
    }
  }

  const confirmId = named ? `${named.act}-confirm` : undefined
  const cancelId = named ? `${named.act}-cancel` : undefined

  return (
    <div className="actrow">
      <button
        type="button"
        ref={control}
        id={named ? named.act : undefined}
        className={`fill signhold${holding ? ' holding' : ''}`}
        disabled={!ready || busy}
        aria-labelledby={named ? `${named.name} ${named.act}` : undefined}
        aria-describedby={weightId}
        onPointerDown={(ev) => {
          if (ev.button !== 0) return
          start('pointer', typeof ev.pointerId === 'number' ? ev.pointerId : null)
        }}
        onPointerUp={(ev) => {
          const pid = typeof ev.pointerId === 'number' ? ev.pointerId : undefined
          if (
            holdSource.current === 'pointer'
            && activePointerId.current !== null
            && pid !== undefined
            && pid !== activePointerId.current
          ) {
            return
          }
          stop()
          finishPostCommitPointer(pid)
        }}
        onPointerLeave={(ev) => {
          if (holdSource.current === 'key') return
          const pid = typeof ev.pointerId === 'number' ? ev.pointerId : undefined
          if (
            holdSource.current === 'pointer'
            && activePointerId.current !== null
            && pid !== undefined
            && pid !== activePointerId.current
          ) {
            return
          }
          if (
            pointerHeldCommitted.current
            && committedPointerId.current !== null
            && pid !== undefined
            && pid !== committedPointerId.current
          ) {
            return
          }
          abortHold(false)
        }}
        onPointerCancel={(ev) => {
          const pid = typeof ev.pointerId === 'number' ? ev.pointerId : undefined
          if (
            holdSource.current === 'pointer'
            && activePointerId.current !== null
            && pid !== undefined
            && pid !== activePointerId.current
          ) {
            return
          }
          if (
            pointerHeldCommitted.current
            && committedPointerId.current !== null
            && pid !== undefined
            && pid !== committedPointerId.current
          ) {
            return
          }
          abortHold(false)
        }}
        onTouchCancel={() => { abortHold(false) }}
        onContextMenu={() => { abortHold(true) }}
        onClick={() => {
          if (pointerHeldCommitted.current || Date.now() < suppressClickUntil.current) {
            clearClickSuppression()
            return
          }
          clearClickSuppression()
          openStep()
        }}
        onKeyDown={(ev) => {
          if (
            ev.key === 'Enter'
            && !ev.ctrlKey && !ev.altKey && !ev.metaKey && !ev.shiftKey
          ) {
            ev.preventDefault()
            clearClickSuppression()
            if (!ev.repeat) openStep()
          }
          if (
            ev.key === ' '
            && !ev.repeat
            && !ev.ctrlKey && !ev.altKey && !ev.metaKey && !ev.shiftKey
          ) {
            ev.preventDefault()
            start('key', null)
          }
        }}
        onKeyUp={(ev) => { if (ev.key === ' ') stop() }}
        onBlur={() => {
          if (timer.current !== null) {
            abortHold(true)
          } else if (!inFlight.current && !sendingRef.current) {
            finishPostCommitPointer()
          }
        }}
      >
        {label}
        <small>{small}</small>
        <span className="holdring" data-safety-motion aria-hidden="true" />
      </button>
      <p className="wnote" id={weightId}>{weight}</p>
      {confirming && (
        <div
          role="group"
          aria-label={named ? undefined : CONFIRM(label)}
          aria-labelledby={named && confirmId ? `${named.name} ${confirmId}` : undefined}
          aria-describedby={weightId}
          tabIndex={-1}
          ref={stepRef}
          className="confirmstep"
          onPointerDown={markStepInteracting}
          onMouseDown={markStepInteracting}
          onKeyDown={(ev) => {
            if (ev.key === 'Escape') {
              ev.preventDefault()
              if (!inFlight.current && !sendingRef.current) close(true)
            }
          }}
          onBlur={(ev) => {
            const next = ev.relatedTarget as Node | null
            if (!next) {
              if (inFlight.current || sendingRef.current || stepInteracting.current) return
              close(false)
              return
            }
            if (!stepRef.current?.contains(next) && !inFlight.current && !sendingRef.current) {
              close(false)
            }
          }}
        >
          <small>{small}</small>{' '}
          <button
            type="button"
            className="fill"
            id={confirmId}
            aria-labelledby={named && confirmId ? `${named.name} ${confirmId}` : undefined}
            aria-describedby={weightId}
            disabled={!ready || busy}
            onClick={() => { void confirm() }}
          >
            {CONFIRM(label)}
          </button>{' '}
          <button
            type="button"
            className="quiet"
            id={cancelId}
            aria-labelledby={named && cancelId ? `${named.name} ${cancelId}` : undefined}
            disabled={busy}
            onClick={() => {
              clearStepInteracting()
              if (!inFlight.current && !sendingRef.current) close(true)
            }}
          >
            Cancel
          </button>
        </div>
      )}
    </div>
  )
}

// ── Control 1: Withdraw approved notice ─────────────────────────────────────

function WithdrawNoticeAct({
  notice,
  seat,
  onActed,
  onStale,
  onClearStatus,
}: {
  notice: CardNotice
  seat: Seat
  onActed: (message: string) => void
  onStale: (key: string, message: string, authAtEpoch?: number) => void
  onClearStatus: () => void
}) {
  const url = `/api/console/notices/${encodeURIComponent(notice.notice_id)}/withdraw`
  const [reason, setReason] = useDraft(`cna:withdraw:${notice.notice_id}`)
  const answer = useAct(setReason)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)
  const ready = hasVisibleCharacter(reason) && !sending

  const inputId = `cna-withdraw-reason-${notice.notice_id}`
  const labelId = `cna-withdraw-reason-label-${notice.notice_id}`
  const whoId = `cna-withdraw-who-${notice.notice_id}`

  async function commit(): Promise<boolean> {
    let accepted = false
    await once(async () => {
      setRefused(null)
      onClearStatus()
      let status = 0
      try {
        await postAction({
          url,
          payload: { reason },
          fallback: 'the withdrawal was refused',
          answer,
          onStatus: (s) => { status = s },
        })
        accepted = true
        onActed(`Notice withdrawn (${notice.notice_id}) by ${signerName(seat)}.`)
      } catch (err) {
        const msg = visibleOrFallback((err as Error)?.message, 'the withdrawal was refused')
        const authEpoch = authEpochOf(err)
        setRefused(msg, authEpoch)
        if (status === 404 || status === 409) {
          onStale(`withdraw:${notice.notice_id}`, msg, authEpoch)
        }
      }
    })
    return accepted
  }

  return (
    <article className="esc" data-notice-id={notice.notice_id}>
      <div className="esckick">approved notice</div>
      <div className="escwho" id={whoId}>{notice.notice_id}</div>
      <div className="escmeta">
        {notice.approval
          ? `Approved by ${notice.approval.approver_ref} · owner ${notice.owner_ref}`
          : `Owner ${notice.owner_ref}`}
      </div>
      <div className="escact">
        <label className="reasonlabel" htmlFor={inputId} id={labelId}>
          Why this approved notice is withdrawn
        </label>
        <input
          id={inputId}
          className="reasonin"
          value={reason}
          disabled={sending}
          aria-labelledby={`${whoId} ${labelId}`}
          onChange={(ev) => {
            setRefused(null)
            onClearStatus()
            setReason(ev.target.value)
          }}
        />
        <HoldToSign
          ready={ready}
          sending={sending}
          draftKey={`${notice.notice_id}\u0000${reason}`}
          label="Hold to withdraw notice"
          small={`withdrawn by ${signerName(seat)} · reason required · sealed`}
          weight="Recalls this approved notice before dispatch and supersedes its prior approval on the record."
          named={{ act: `cna-withdraw-act-${notice.notice_id}`, name: whoId }}
          onCommit={commit}
        />
        {refused && (
          <p className="refused" role="status">{refused}</p>
        )}
      </div>
    </article>
  )
}

// ── Control 2: Draft instruction line ───────────────────────────────────────

function NoticeInstructionAct({
  notice,
  seat,
  onActed,
  onStale,
  onClearStatus,
}: {
  notice: CardNotice
  seat: Seat
  onActed: (message: string) => void
  onStale: (key: string, message: string, authAtEpoch?: number) => void
  onClearStatus: () => void
}) {
  const url = `/api/console/notices/${encodeURIComponent(notice.notice_id)}/instruction`
  const [line, setLine] = useDraft(`cna:instruction:${notice.notice_id}`)
  const answer = useAct(setLine)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)

  const saveReady = hasVisibleCharacter(line) && !sending
  const clearReady = !sending
  const inputId = `cna-inst-line-${notice.notice_id}`
  const labelId = `cna-inst-line-label-${notice.notice_id}`
  const whoId = `cna-inst-who-${notice.notice_id}`

  async function saveLine(): Promise<boolean> {
    let accepted = false
    await once(async () => {
      setRefused(null)
      onClearStatus()
      let status = 0
      try {
        const res = await postAction({
          url,
          payload: { line },
          fallback: 'the instruction update was refused',
          answer,
          onStatus: (s) => { status = s },
        })
        accepted = true
        const typedBy = res && typeof res.typed_by === 'string' ? res.typed_by : signerName(seat)
        onActed(`Instruction line saved for ${notice.notice_id} by ${typedBy}.`)
      } catch (err) {
        const msg = visibleOrFallback((err as Error)?.message, 'the instruction update was refused')
        const authEpoch = authEpochOf(err)
        setRefused(msg, authEpoch)
        if (status === 404 || status === 409) {
          onStale(`inst:${notice.notice_id}`, msg, authEpoch)
        }
      }
    })
    return accepted
  }

  async function clearLine(): Promise<boolean> {
    let accepted = false
    await once(async () => {
      setRefused(null)
      onClearStatus()
      let status = 0
      try {
        const res = await postAction({
          url,
          payload: { line: null },
          fallback: 'clearing the instruction was refused',
          answer,
          onStatus: (s) => { status = s },
        })
        accepted = true
        const typedBy = res && typeof res.typed_by === 'string' ? res.typed_by : signerName(seat)
        onActed(`Instruction line cleared for ${notice.notice_id} by ${typedBy}.`)
      } catch (err) {
        const msg = visibleOrFallback((err as Error)?.message, 'clearing the instruction was refused')
        const authEpoch = authEpochOf(err)
        setRefused(msg, authEpoch)
        if (status === 404 || status === 409) {
          onStale(`inst:${notice.notice_id}`, msg, authEpoch)
        }
      }
    })
    return accepted
  }

  return (
    <article className="esc" data-notice-id={notice.notice_id}>
      <div className="esckick">{notice.state}</div>
      <div className="escwho" id={whoId}>{notice.notice_id}</div>
      <div className="escmeta">
        {notice.words.instruction !== null
          ? `Current instruction: ${notice.words.instruction}`
          : 'No instruction line recorded yet.'}
      </div>
      <div className="escact">
        <label className="reasonlabel" htmlFor={inputId} id={labelId}>
          Operator instruction line (editable before approval)
        </label>
        <input
          id={inputId}
          className="reasonin"
          value={line}
          disabled={sending}
          aria-labelledby={`${whoId} ${labelId}`}
          onChange={(ev) => {
            setRefused(null)
            onClearStatus()
            setLine(ev.target.value)
          }}
        />
        <HoldToSign
          ready={saveReady}
          sending={sending}
          draftKey={`save\u0000${notice.notice_id}\u0000${line}`}
          label="Hold to save instruction"
          small={`typed by ${signerName(seat)} · editable until signed`}
          weight="Writes this operator-typed instruction line into the notice draft before approval."
          named={{ act: `cna-inst-save-${notice.notice_id}`, name: whoId }}
          onCommit={saveLine}
        />
        <HoldToSign
          ready={clearReady}
          sending={sending}
          draftKey={`clear\u0000${notice.notice_id}\u0000${line}`}
          label="Hold to clear instruction"
          small={`cleared by ${signerName(seat)} · sets line to null`}
          weight="Clears the operator instruction slot on this draft so it renders empty."
          named={{ act: `cna-inst-clear-${notice.notice_id}`, name: whoId }}
          onCommit={clearLine}
        />
        {refused && (
          <p className="refused" role="status">{refused}</p>
        )}
      </div>
    </article>
  )
}

// ── Control 3: Record correction ────────────────────────────────────────────

function RecordCorrectionAct({
  cardId,
  notices,
  entries,
  ledgerError,
  ledgerNotFound,
  noticesError,
  seat,
  onRefresh,
  onActed,
  onStale,
  onCorrectionEventId,
  onClearStatus,
}: {
  cardId: string
  notices: CardNotice[]
  entries: LedgerEntry[]
  ledgerError: string | null
  ledgerNotFound: boolean
  noticesError: string | null
  seat: Seat
  onRefresh: () => void
  onActed: (message: string) => void
  onStale: (key: string, message: string, authAtEpoch?: number) => void
  onCorrectionEventId: (eventId: string) => void
  onClearStatus: () => void
}) {
  const url = `/api/console/cards/${encodeURIComponent(cardId)}/corrections`
  const [correctsEventId, setCorrectsEventId] = useDraft(`cna:corr-event:${cardId}`)
  const [correctsNoticeId, setCorrectsNoticeId] = useDraft(`cna:corr-notice:${cardId}`)
  const [harmedRaw, setHarmedRaw] = useDraft(`cna:corr-harmed:${cardId}`)
  const [reason, setReason] = useDraft(`cna:corr-reason:${cardId}`)
  const answer = useAct(setReason, setCorrectsEventId, setCorrectsNoticeId, setHarmedRaw)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)

  const trimmedEventId = correctsEventId.trim()
  const trimmedNoticeId = correctsNoticeId.trim()
  const validEventId = UUID_RE.test(trimmedEventId)
  const validNoticeId = trimmedNoticeId.length === 0 || UUID_RE.test(trimmedNoticeId)
  const parsedHarmed = parseHarmedRefs(harmedRaw)
  const validHarmed = parsedHarmed.invalid.length === 0
    && !parsedHarmed.blankOnlyPunctuation
    && !parsedHarmed.tooMany
  const ready = hasVisibleCharacter(reason) && validEventId && validNoticeId && validHarmed && !sending

  const selectEventId = `cna-corr-event-select-${cardId}`
  const inputEventId = `cna-corr-event-input-${cardId}`
  const eventHintId = `cna-corr-event-hint-${cardId}`
  const selectNoticeId = `cna-corr-notice-select-${cardId}`
  const noticeHintId = `cna-corr-notice-hint-${cardId}`
  const inputHarmedId = `cna-corr-harmed-${cardId}`
  const harmedHintId = `cna-corr-harmed-hint-${cardId}`
  const inputReasonId = `cna-corr-reason-${cardId}`
  const eventInvalid = trimmedEventId.length > 0 && !validEventId
  const noticeInvalid = trimmedNoticeId.length > 0 && !validNoticeId
  const harmedInvalid = !validHarmed
  const selectedLedgerMatch = entries.some((e) => e.event_id === trimmedEventId) ? trimmedEventId : ''
  const hasUnlistedNotice = trimmedNoticeId.length > 0
    && !notices.some((n) => n.notice_id === trimmedNoticeId)
  const harmedHintText = parsedHarmed.blankOnlyPunctuation
    ? 'Enter at least one harmed recipient member ref, or clear the field if no recipients were harmed.'
    : parsedHarmed.tooMany
      ? `At most ${MAX_HARMED_RECIPIENTS} harmed recipient refs may be listed on one correction.`
      : 'Each harmed recipient ref must be 1–64 printable ASCII characters with no spaces.'

  async function commit(): Promise<boolean> {
    let accepted = false
    await once(async () => {
      setRefused(null)
      onClearStatus()
      let status = 0
      try {
        const res = await postAction({
          url,
          payload: {
            reason,
            corrects_event_id: trimmedEventId,
            corrects_notice_id: trimmedNoticeId.length > 0 ? trimmedNoticeId : null,
            harmed_recipients: parsedHarmed.refs,
          },
          fallback: 'the correction was refused',
          answer,
          onStatus: (s) => { status = s },
        })
        accepted = true
        const issuedBy = res && typeof res.issued_by === 'string' ? res.issued_by : signerName(seat)
        const harmFlag = res && res.harm_correction === true
        const returnedEventId = res && typeof res.event_id === 'string'
          && hasVisibleCharacter(res.event_id)
          ? res.event_id
          : null
        if (returnedEventId) {
          onCorrectionEventId(returnedEventId)
          onActed(
            `Correction recorded (${returnedEventId}) by ${issuedBy}${harmFlag ? ' — prefilled for confession below' : ''}.`,
          )
        } else {
          onActed(
            `Correction staged by ${issuedBy}${harmFlag ? ' (harm correction — confession opens once folded into the ledger)' : ''}.`,
          )
        }
      } catch (err) {
        const msg = visibleOrFallback((err as Error)?.message, 'the correction was refused')
        const authEpoch = authEpochOf(err)
        setRefused(msg, authEpoch)
        if (status === 404 || status === 409) {
          onStale(`corr:${cardId}`, msg, authEpoch)
        }
      }
    })
    return accepted
  }

  return (
    <div className="escact">
      {ledgerError !== null && (
        <>
          <p className="escrefused" role="status">{ledgerError}</p>
          <div className="actrow">
            <button type="button" className="quiet" onClick={onRefresh}>
              Refresh
            </button>
          </div>
        </>
      )}
      {ledgerError === null && ledgerNotFound && (
        <p className="escmeta">
          Sealed ledger events could not be listed here; enter the corrected event UUID directly.
        </p>
      )}
      {entries.length > 0 && (
        <>
          <label className="reasonlabel" htmlFor={selectEventId}>
            Select sealed event from card ledger
          </label>
          <select
            id={selectEventId}
            className="reasonin"
            value={selectedLedgerMatch}
            disabled={sending}
            onChange={(ev) => {
              setRefused(null)
              onClearStatus()
              if (ev.target.value) setCorrectsEventId(ev.target.value)
            }}
          >
            <option value="">Choose a sealed event…</option>
            {entries.map((entry) => (
              <option key={entry.event_id} value={entry.event_id}>
                {`#${entry.seq} · ${entry.literal} · ${entry.event_id}`}
              </option>
            ))}
          </select>
        </>
      )}
      <label className="reasonlabel" htmlFor={inputEventId}>
        Corrected event ID (UUID)
      </label>
      <input
        id={inputEventId}
        className="reasonin"
        value={correctsEventId}
        disabled={sending}
        aria-invalid={eventInvalid || undefined}
        aria-describedby={eventInvalid ? eventHintId : undefined}
        onChange={(ev) => {
          setRefused(null)
          onClearStatus()
          setCorrectsEventId(ev.target.value)
        }}
      />
      {eventInvalid && (
        <p className="sehint" id={eventHintId}>Enter a valid UUID for the event being corrected.</p>
      )}

      {noticesError !== null && (
        <>
          <p className="escrefused" role="status">{noticesError}</p>
          <div className="actrow">
            <button type="button" className="quiet" onClick={onRefresh}>
              Refresh
            </button>
          </div>
        </>
      )}
      <label className="reasonlabel" htmlFor={selectNoticeId}>
        Corrected notice (optional)
      </label>
      <select
        id={selectNoticeId}
        className="reasonin"
        value={trimmedNoticeId}
        disabled={sending}
        aria-invalid={noticeInvalid || undefined}
        aria-describedby={noticeInvalid ? noticeHintId : undefined}
        onChange={(ev) => {
          setRefused(null)
          onClearStatus()
          setCorrectsNoticeId(ev.target.value)
        }}
      >
        <option value="">None (no specific notice)</option>
        {hasUnlistedNotice && (
          <option value={trimmedNoticeId}>
            {`${trimmedNoticeId} · not in current notices list`}
          </option>
        )}
        {notices.map((n) => (
          <option key={n.notice_id} value={n.notice_id}>
            {`${n.notice_id} · ${n.state}`}
          </option>
        ))}
      </select>
      {noticeInvalid && (
        <p className="sehint" id={noticeHintId}>
          Select a valid notice UUID or choose None.
        </p>
      )}

      <label className="reasonlabel" htmlFor={inputHarmedId}>
        Harmed recipient refs (optional, up to 500 comma- or space-separated member refs)
      </label>
      <input
        id={inputHarmedId}
        className="reasonin"
        value={harmedRaw}
        disabled={sending}
        aria-invalid={harmedInvalid || undefined}
        aria-describedby={harmedInvalid ? harmedHintId : undefined}
        onChange={(ev) => {
          setRefused(null)
          onClearStatus()
          setHarmedRaw(ev.target.value)
        }}
      />
      {harmedInvalid && (
        <p className="sehint" id={harmedHintId}>
          {harmedHintText}
        </p>
      )}

      <label className="reasonlabel" htmlFor={inputReasonId}>
        Why the record is being corrected
      </label>
      <input
        id={inputReasonId}
        className="reasonin"
        value={reason}
        disabled={sending}
        onChange={(ev) => {
          setRefused(null)
          onClearStatus()
          setReason(ev.target.value)
        }}
      />

      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={`${cardId}\u0000${correctsEventId}\u0000${correctsNoticeId}\u0000${harmedRaw}\u0000${reason}`}
        label="Hold to record correction"
        small={`issued by ${signerName(seat)} · reason required · append-only`}
        weight="Appends a correction event pointing to the sealed event without rewriting prior records."
        onCommit={commit}
      />
      {refused && (
        <p className="refused" role="status">{refused}</p>
      )}
    </div>
  )
}

// ── Control 4: Open confession notice ───────────────────────────────────────

function OpenConfessionAct({
  cardId,
  correctionEntries,
  ledgerError,
  handoffEventId,
  seat,
  onRefresh,
  onHandoffConsumed,
  onActed,
  onStale,
  onClearStatus,
}: {
  cardId: string
  correctionEntries: LedgerEntry[]
  ledgerError: string | null
  handoffEventId: string | null
  seat: Seat
  onRefresh: () => void
  onHandoffConsumed: () => void
  onActed: (message: string) => void
  onStale: (key: string, message: string, authAtEpoch?: number) => void
  onClearStatus: () => void
}) {
  const url = `/api/console/cards/${encodeURIComponent(cardId)}/confessions`
  const [correctionEventId, setCorrectionEventId] = useDraft(`cna:conf-event:${cardId}`)
  const [expiry, setExpiry] = useDraft(`cna:conf-expiry:${cardId}`)
  const answer = useAct(setCorrectionEventId, setExpiry)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)

  useEffect(() => {
    if (handoffEventId) {
      setRefused(null)
      setCorrectionEventId(handoffEventId)
      onHandoffConsumed()
    }
  }, [handoffEventId, setCorrectionEventId, setRefused, onHandoffConsumed])

  const trimmedEventId = correctionEventId.trim()
  const trimmedExpiry = expiry.trim()
  const validEventId = UUID_RE.test(trimmedEventId)
  const validExpiry = isTzAwareIso(trimmedExpiry)
  const ready = validEventId && validExpiry && !sending

  const selectId = `cna-conf-select-${cardId}`
  const eventInputId = `cna-conf-event-${cardId}`
  const eventHintId = `cna-conf-event-hint-${cardId}`
  const expiryInputId = `cna-conf-expiry-${cardId}`
  const expiryHintId = `cna-conf-expiry-hint-${cardId}`
  const eventInvalid = trimmedEventId.length > 0 && !validEventId
  const expiryInvalid = trimmedExpiry.length > 0 && !validExpiry
  const selectedMatch = correctionEntries.some((e) => e.event_id === trimmedEventId)
    ? trimmedEventId
    : ''

  async function commit(): Promise<boolean> {
    let accepted = false
    await once(async () => {
      setRefused(null)
      onClearStatus()
      let status = 0
      try {
        const res = await postAction({
          url,
          payload: {
            correction_event_id: trimmedEventId,
            expiry: trimmedExpiry,
          },
          fallback: 'authorizing the confession was refused',
          answer,
          onStatus: (s) => { status = s },
        })
        accepted = true
        const noticeId = res && typeof res.notice_id === 'string' ? res.notice_id : 'approved'
        const approvedBy = res && typeof res.approved_by === 'string' ? res.approved_by : signerName(seat)
        const authorizedBy = res && typeof res.authorized_by === 'string'
          ? res.authorized_by
          : signerName(seat)
        onActed(
          `Confession notice opened (${noticeId}) — approved by ${approvedBy}, authorized by ${authorizedBy}.`,
        )
      } catch (err) {
        const msg = visibleOrFallback(
          (err as Error)?.message,
          'authorizing the confession was refused',
        )
        const authEpoch = authEpochOf(err)
        setRefused(msg, authEpoch)
        if (status === 404 || status === 409) {
          onStale(`conf:${cardId}`, msg, authEpoch)
        }
      }
    })
    return accepted
  }

  return (
    <div className="escact">
      {ledgerError !== null && (
        <>
          <p className="escrefused" role="status">{ledgerError}</p>
          <div className="actrow">
            <button type="button" className="quiet" onClick={onRefresh}>
              Refresh
            </button>
          </div>
        </>
      )}
      {correctionEntries.length > 0 && (
        <>
          <label className="reasonlabel" htmlFor={selectId}>
            Select folded correction event
          </label>
          <select
            id={selectId}
            className="reasonin"
            value={selectedMatch}
            disabled={sending}
            onChange={(ev) => {
              setRefused(null)
              onClearStatus()
              if (ev.target.value) setCorrectionEventId(ev.target.value)
            }}
          >
            <option value="">Choose a folded correction…</option>
            {correctionEntries.map((entry) => (
              <option key={entry.event_id} value={entry.event_id}>
                {`#${entry.seq} · ${entry.event_id}`}
              </option>
            ))}
          </select>
        </>
      )}

      <label className="reasonlabel" htmlFor={eventInputId}>
        Correction event ID (folded UUID)
      </label>
      <input
        id={eventInputId}
        className="reasonin"
        value={correctionEventId}
        disabled={sending}
        aria-invalid={eventInvalid || undefined}
        aria-describedby={eventInvalid ? eventHintId : undefined}
        onChange={(ev) => {
          setRefused(null)
          onClearStatus()
          setCorrectionEventId(ev.target.value)
        }}
      />
      {eventInvalid && (
        <p className="sehint" id={eventHintId}>Enter a valid UUID for the folded correction event.</p>
      )}

      <label className="reasonlabel" htmlFor={expiryInputId}>
        Confession expiry (ISO-8601 with timezone offset, e.g. 2026-12-22T18:00:00Z)
      </label>
      <input
        id={expiryInputId}
        className="reasonin"
        value={expiry}
        disabled={sending}
        aria-invalid={expiryInvalid || undefined}
        aria-describedby={expiryInvalid ? expiryHintId : undefined}
        onChange={(ev) => {
          setRefused(null)
          onClearStatus()
          setExpiry(ev.target.value)
        }}
      />
      {expiryInvalid && (
        <p className="sehint" id={expiryHintId}>
          Confession expiry must be a valid calendar ISO-8601 timestamp with an explicit timezone offset (Z or ±HH:MM).
        </p>
      )}

      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={`${cardId}\u0000${correctionEventId}\u0000${expiry}`}
        label="Hold to authorize confession"
        small={`authorized by ${signerName(seat)} · uses sealed correction reason`}
        weight="Authorizes the confession notice for the harmed set named in the folded correction event."
        onCommit={commit}
      />
      {refused && (
        <p className="refused" role="status">{refused}</p>
      )}
    </div>
  )
}

// ── Control 5: Reopen terminal card ─────────────────────────────────────────

function ReopenCardAct({
  cardId,
  cardBase,
  seat,
  onActed,
  onStale,
  onClearStatus,
}: {
  cardId: string
  cardBase: string | null
  seat: Seat
  onActed: (message: string) => void
  onStale: (key: string, message: string, authAtEpoch?: number) => void
  onClearStatus: () => void
}) {
  const url = `/api/console/cards/${encodeURIComponent(cardId)}/reopen`
  const [reason, setReason] = useDraft(`cna:reopen:${cardId}`)
  const answer = useAct(setReason)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)
  const ready = hasVisibleCharacter(reason) && !sending

  const inputId = `cna-reopen-reason-${cardId}`

  async function commit(): Promise<boolean> {
    let accepted = false
    await once(async () => {
      setRefused(null)
      onClearStatus()
      let status = 0
      try {
        const res = await postAction({
          url,
          payload: { reason },
          fallback: 'reopening the card was refused',
          answer,
          onStatus: (s) => { status = s },
        })
        accepted = true
        const prior = res && typeof res.prior_terminal === 'string'
          ? res.prior_terminal
          : cardBase || 'terminal'
        const reopenedBy = res && typeof res.reopened_by === 'string'
          ? res.reopened_by
          : signerName(seat)
        onActed(`Card reopened for correction from ${prior} by ${reopenedBy}.`)
      } catch (err) {
        const msg = visibleOrFallback((err as Error)?.message, 'reopening the card was refused')
        const authEpoch = authEpochOf(err)
        setRefused(msg, authEpoch)
        if (status === 404 || status === 409) {
          onStale(`reopen:${cardId}`, msg, authEpoch)
        }
      }
    })
    return accepted
  }

  return (
    <div className="escact">
      <p className="escmeta">
        {cardBase !== null
          ? `Card state: ${cardBase} (eligible to reopen for correction).`
          : 'Card terminal state was not read from preflight; the server enforces terminal-state eligibility.'}
      </p>
      <label className="reasonlabel" htmlFor={inputId}>
        Why this closed card must be reopened
      </label>
      <input
        id={inputId}
        className="reasonin"
        value={reason}
        disabled={sending}
        onChange={(ev) => {
          setRefused(null)
          onClearStatus()
          setReason(ev.target.value)
        }}
      />
      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={`${cardId}\u0000${reason}`}
        label="Hold to reopen card"
        small={`reopened by ${signerName(seat)} · reason required · sealed`}
        weight="Moves a terminal card to reopened_for_correction so a confession can ride its frozen audience."
        onCommit={commit}
      />
      {refused && (
        <p className="refused" role="status">{refused}</p>
      )}
    </div>
  )
}

// ── Panel root ──────────────────────────────────────────────────────────────

export function CardNoticeActions({
  cardId,
  seat = null,
  collapsed = false,
}: {
  cardId: string
  seat?: Seat | null
  collapsed?: boolean
}) {
  const [open, setOpen] = useState(!collapsed)
  const openRef = useRef(open)
  openRef.current = open
  const [openEpoch, setOpenEpoch] = useState(0)
  const [snapshot, setSnapshot] = useState<CardActionSnapshot | null>(null)
  const [handoffEventId, setHandoffEventId] = useState<string | null>(null)
  const [acted, markActed] = useActed(`card-actions:${cardId}`)
  const [caseRoomActed, markCaseRoomActed] = useActed(`caseroom:${cardId}`)
  const [holdsActed, markHoldsActed] = useActed(`holds:${cardId}`)
  const read = useConsoleRead()
  const reqSeq = useRef(0)
  const unmounted = useRef(false)
  const seatHandle = seat ? seat.handle : null
  const outerDrafts = useContext(Drafts)
  const fallbackDrafts = useSeatMemory(outerDrafts ? null : seatHandle)
  const store = outerDrafts || fallbackDrafts
  const [bannerState, setBannerState] = useState<{
    cardId: string
    seatHandle: string
    raw: string | null
  }>(() => ({
    cardId,
    seatHandle: seatHandle || '',
    raw: store && seatHandle ? store.refusal(bannerKey(cardId)) : null,
  }))
  const presentedRef = useRef<{ key: string; raw: string } | null>(null)
  const activeContextRef = useRef({ cardId, seatHandle })
  activeContextRef.current = { cardId, seatHandle }

  useEffect(() => {
    unmounted.current = false
    return () => {
      unmounted.current = true
      reqSeq.current += 1
    }
  }, [])

  // Hydrate unseen status/stale banners that settled while unmounted across
  // issue 941 route transitions, and on unmount (or card/seat change) clear
  // only banners that were actually presented on a healthy settled read.
  useEffect(() => {
    const key = bannerKey(cardId)
    if (!store || !seatHandle) {
      setBannerState({ cardId, seatHandle: seatHandle || '', raw: null })
      return
    }
    const follow = () => {
      setBannerState({ cardId, seatHandle, raw: store.refusal(key) })
    }
    follow()
    const unsub = store.subscribe(follow)
    return () => {
      unsub()
      const presented = presentedRef.current
      presentedRef.current = null
      if (presented !== null && presented.key === key && store.refusal(key) === presented.raw) {
        store.setRefusal(key, null)
      }
    }
  }, [store, cardId, seatHandle])

  useEffect(() => {
    setSnapshot(null)
    setHandoffEventId(null)
  }, [cardId, seatHandle])

  useEffect(() => {
    if (!open || !seatHandle) return
    const seq = ++reqSeq.current
    const encoded = encodeURIComponent(cardId)

    async function readNotices(): Promise<ReadOutcome<CardNotice[]>> {
      try {
        const r = await read(`/api/console/cards/${encoded}/notices`)
        if (r.ok) {
          const body: unknown = await r.json().catch(() => null)
          if (isObject(body) && Array.isArray(body.notices) && body.notices.every(isValidNotice)) {
            return { kind: 'ok', data: body.notices }
          }
          return { kind: 'failed', message: 'Card notices response was incomplete.' }
        }
        const message = await readErrorSentence(r, 'the notices read was refused')
        if (r.status === 403) return { kind: 'forbidden', message }
        if (r.status === 404) return { kind: 'not_found', message }
        return { kind: 'failed', message }
      } catch {
        return { kind: 'failed', message: 'Card notices could not be loaded.' }
      }
    }

    async function readLedger(): Promise<ReadOutcome<LedgerEntry[]>> {
      try {
        const r = await read(`/api/console/cards/${encoded}/ledger`)
        if (r.ok) {
          const body: unknown = await r.json().catch(() => null)
          if (isObject(body) && Array.isArray(body.entries) && body.entries.every(isValidLedgerEntry)) {
            return { kind: 'ok', data: body.entries }
          }
          return { kind: 'failed', message: 'Card ledger response was incomplete.' }
        }
        const message = await readErrorSentence(r, 'the ledger read was refused')
        if (r.status === 403) return { kind: 'forbidden', message }
        if (r.status === 404) return { kind: 'not_found', message }
        return { kind: 'failed', message }
      } catch {
        return { kind: 'failed', message: 'Card ledger could not be loaded.' }
      }
    }

    async function readCardBase(): Promise<string | null> {
      try {
        const r = await read(`/api/console/cards/${encoded}/late-disposition`)
        if (!r.ok) return null
        const body: unknown = await r.json().catch(() => null)
        if (isObject(body) && typeof body.base === 'string' && body.base.length > 0) {
          return body.base
        }
        return null
      } catch {
        return null
      }
    }

    void Promise.all([readNotices(), readLedger(), readCardBase()]).then(
      ([notices, ledger, cardBase]) => {
        if (unmounted.current || seq !== reqSeq.current) return
        setSnapshot({
          cardId,
          seatHandle,
          openEpoch,
          acted,
          caseRoomActed,
          holdsActed,
          notices,
          ledger,
          cardBase,
        })
      },
    )

    return () => {
      if (reqSeq.current === seq) reqSeq.current += 1
    }
  }, [open, openEpoch, cardId, seatHandle, acted, caseRoomActed, holdsActed, read])

  const clearStatus = useCallback(() => {
    presentedRef.current = null
    if (store) {
      store.setRefusal(bannerKey(cardId), null)
    } else if (!unmounted.current) {
      setBannerState({ cardId, seatHandle: seatHandle || '', raw: null })
    }
  }, [store, cardId, seatHandle])

  const handleActed = useCallback((message: string) => {
    const raw = serializeBanner({ kind: 'acted', message })
    if (store) {
      presentedRef.current = null
      store.setRefusal(bannerKey(cardId), raw)
    } else if (
      !unmounted.current
      && seatHandle !== null
      && activeContextRef.current.cardId === cardId
      && activeContextRef.current.seatHandle === seatHandle
    ) {
      setBannerState({ cardId, seatHandle, raw })
    }
    markActed()
    markCaseRoomActed()
    markHoldsActed()
  }, [store, cardId, seatHandle, markActed, markCaseRoomActed, markHoldsActed])

  const handleStale = useCallback((key: string, message: string, authAtEpoch?: number) => {
    const raw = serializeBanner({ kind: 'stale', key, message })
    if (store) {
      presentedRef.current = null
      store.setRefusal(bannerKey(cardId), raw, authAtEpoch)
    } else if (
      !unmounted.current
      && seatHandle !== null
      && activeContextRef.current.cardId === cardId
      && activeContextRef.current.seatHandle === seatHandle
    ) {
      setBannerState({ cardId, seatHandle, raw })
    }
    markActed()
    markCaseRoomActed()
    markHoldsActed()
  }, [store, cardId, seatHandle, markActed, markCaseRoomActed, markHoldsActed])

  const handleConfessionActed = useCallback((message: string) => {
    if (
      !unmounted.current
      && activeContextRef.current.cardId === cardId
      && activeContextRef.current.seatHandle === seatHandle
    ) {
      setHandoffEventId(null)
    }
    handleActed(message)
  }, [cardId, seatHandle, handleActed])

  const handleCorrectionEventId = useCallback((eventId: string) => {
    if (
      !unmounted.current
      && activeContextRef.current.cardId === cardId
      && activeContextRef.current.seatHandle === seatHandle
    ) {
      setHandoffEventId(eventId)
    }
  }, [cardId, seatHandle])

  const handleHandoffConsumed = useCallback(() => {
    if (!unmounted.current) {
      setHandoffEventId(null)
    }
  }, [])

  const handleRefresh = useCallback(() => {
    clearStatus()
    markActed()
  }, [clearStatus, markActed])

  const activeBannerRaw = seatHandle !== null
    && bannerState.cardId === cardId
    && bannerState.seatHandle === seatHandle
    ? bannerState.raw
    : null
  const activeBanner = parseBanner(activeBannerRaw)
  const activeStatusNotice = activeBanner && activeBanner.kind === 'acted'
    ? activeBanner.message
    : null
  const activeStaleRefusal = activeBanner && activeBanner.kind === 'stale'
    ? activeBanner
    : null

  const settled = seatHandle !== null
    && snapshot !== null
    && snapshot.cardId === cardId
    && snapshot.seatHandle === seatHandle
    && snapshot.openEpoch === openEpoch
    && snapshot.acted === acted
    && snapshot.caseRoomActed === caseRoomActed
    && snapshot.holdsActed === holdsActed
  const current = settled ? snapshot : null

  useEffect(() => {
    if (!seatHandle || !open || current === null || activeBannerRaw === null) return
    const healthySettled =
      current.notices.kind !== 'forbidden'
      && current.ledger.kind !== 'forbidden'
      && !(current.notices.kind === 'not_found' && current.ledger.kind === 'not_found')
      && (current.notices.kind === 'ok' || current.ledger.kind === 'ok')
    if (!healthySettled) return
    presentedRef.current = { key: bannerKey(cardId), raw: activeBannerRaw }
  }, [seatHandle, cardId, open, current, activeBannerRaw])

  const renderBody = () => {
    if (!seat || !seatHandle) {
      return (
        <div className="card esccard">
          <p className="unsigned">
            Asking is free; acting signs your name. Sign in to act on this card.
          </p>
        </div>
      )
    }

    const statusBanners = (
      <>
        {activeStatusNotice && (
          <p className="esccalm" role="status" aria-live="polite">{activeStatusNotice}</p>
        )}
        {activeStaleRefusal && (
          <p className="escrefused" role="status">{activeStaleRefusal.message}</p>
        )}
      </>
    )

    if (current === null) {
      if (!activeStatusNotice && !activeStaleRefusal) return null
      return statusBanners
    }

    if (current.notices.kind === 'forbidden' || current.ledger.kind === 'forbidden') {
      const msg = current.notices.kind === 'forbidden'
        ? current.notices.message
        : current.ledger.kind === 'forbidden'
          ? current.ledger.message
          : 'This seat is not authorized to read card actions.'
      return (
        <>
          {statusBanners}
          <p className="escrefused" role="status">{msg}</p>
        </>
      )
    }

    if (current.notices.kind === 'not_found' && current.ledger.kind === 'not_found') {
      return (
        <>
          {statusBanners}
          <p className="escrefused" role="status">{current.ledger.message}</p>
        </>
      )
    }

    if (current.notices.kind !== 'ok' && current.ledger.kind !== 'ok') {
      const msg = current.notices.kind === 'failed'
        ? current.notices.message
        : current.ledger.kind === 'failed'
          ? current.ledger.message
          : 'Card actions are unavailable from this seat.'
      return (
        <>
          {statusBanners}
          <p className="escrefused" role="status">{msg}</p>
          <div className="actrow">
            <button type="button" className="quiet" onClick={handleRefresh}>
              Refresh
            </button>
          </div>
        </>
      )
    }

    const noticesFailed = current.notices.kind === 'failed' ? current.notices.message : null
    const ledgerFailed = current.ledger.kind === 'failed' ? current.ledger.message : null
    const ledgerNotFound = current.ledger.kind === 'not_found'
    const notices = current.notices.kind === 'ok' ? current.notices.data : []
    const entries = current.ledger.kind === 'ok' ? current.ledger.data : []
    const approvedNotices = notices.filter((n) => n.state === 'approved')
    const editableNotices = notices.filter((n) => EDITABLE_NOTICE_STATES.has(n.state))
    const correctionEntries = entries.filter((e) => e.literal === 'correction.issued')
    const showReopenForm = current.cardBase === null || REOPENABLE_STATES.has(current.cardBase)

    const unmountedWithdrawStale = activeStaleRefusal !== null
      && activeStaleRefusal.key.startsWith('withdraw:')
      && !approvedNotices.some((n) => `withdraw:${n.notice_id}` === activeStaleRefusal.key)
      ? activeStaleRefusal.message
      : null
    const unmountedInstStale = activeStaleRefusal !== null
      && activeStaleRefusal.key.startsWith('inst:')
      && !editableNotices.some((n) => `inst:${n.notice_id}` === activeStaleRefusal.key)
      ? activeStaleRefusal.message
      : null
    const unmountedReopenStale = activeStaleRefusal !== null
      && activeStaleRefusal.key === `reopen:${cardId}`
      && !showReopenForm
      ? activeStaleRefusal.message
      : null

    return (
      <>
        <div className="actrow">
          <p className="exportnote">{DRAFT_MARK}</p>
          <button type="button" className="quiet" onClick={handleRefresh}>
            Refresh
          </button>
        </div>
        {activeStatusNotice && (
          <p className="esccalm" role="status" aria-live="polite">{activeStatusNotice}</p>
        )}

        <section className="card esccard" aria-label="Withdraw approved notice">
          <div className="escwhat">Withdraw approved notice</div>
          {unmountedWithdrawStale && (
            <p className="escrefused" role="status">{unmountedWithdrawStale}</p>
          )}
          {noticesFailed !== null ? (
            <>
              <p className="escrefused" role="status">{noticesFailed}</p>
              <div className="actrow">
                <button type="button" className="quiet" onClick={handleRefresh}>
                  Refresh
                </button>
              </div>
            </>
          ) : approvedNotices.length === 0 ? (
            <p className="esccalm">No approved notices on this card to withdraw.</p>
          ) : (
            approvedNotices.map((n) => (
              <WithdrawNoticeAct
                key={n.notice_id}
                notice={n}
                seat={seat}
                onActed={handleActed}
                onStale={handleStale}
                onClearStatus={clearStatus}
              />
            ))
          )}
        </section>

        <section className="card esccard" aria-label="Draft instruction line">
          <div className="escwhat">Draft instruction line</div>
          {unmountedInstStale && (
            <p className="escrefused" role="status">{unmountedInstStale}</p>
          )}
          {noticesFailed !== null ? (
            <>
              <p className="escrefused" role="status">{noticesFailed}</p>
              <div className="actrow">
                <button type="button" className="quiet" onClick={handleRefresh}>
                  Refresh
                </button>
              </div>
            </>
          ) : editableNotices.length === 0 ? (
            <p className="esccalm">No draft or pending-approval notices on this card.</p>
          ) : (
            editableNotices.map((n) => (
              <NoticeInstructionAct
                key={n.notice_id}
                notice={n}
                seat={seat}
                onActed={handleActed}
                onStale={handleStale}
                onClearStatus={clearStatus}
              />
            ))
          )}
        </section>

        <section className="card esccard" aria-label="Record correction">
          <div className="escwhat">Record correction</div>
          <RecordCorrectionAct
            cardId={cardId}
            notices={notices}
            entries={entries}
            ledgerError={ledgerFailed}
            ledgerNotFound={ledgerNotFound}
            noticesError={noticesFailed}
            seat={seat}
            onRefresh={handleRefresh}
            onActed={handleActed}
            onStale={handleStale}
            onCorrectionEventId={handleCorrectionEventId}
            onClearStatus={clearStatus}
          />
        </section>

        <section className="card esccard" aria-label="Open confession notice">
          <div className="escwhat">Open confession notice</div>
          <OpenConfessionAct
            cardId={cardId}
            correctionEntries={correctionEntries}
            ledgerError={ledgerFailed}
            handoffEventId={handoffEventId}
            seat={seat}
            onRefresh={handleRefresh}
            onHandoffConsumed={handleHandoffConsumed}
            onActed={handleConfessionActed}
            onStale={handleStale}
            onClearStatus={clearStatus}
          />
        </section>

        <section className="card esccard" aria-label="Reopen terminal card">
          <div className="escwhat">Reopen terminal card</div>
          {unmountedReopenStale && (
            <p className="escrefused" role="status">{unmountedReopenStale}</p>
          )}
          {showReopenForm ? (
            <ReopenCardAct
              cardId={cardId}
              cardBase={current.cardBase}
              seat={seat}
              onActed={handleActed}
              onStale={handleStale}
              onClearStatus={clearStatus}
            />
          ) : (
            <p className="esccalm">
              {`Card state is ${current.cardBase}. Reopen applies only to closed or resolved terminal cards.`}
            </p>
          )}
        </section>
      </>
    )
  }

  const content = collapsed ? (
    <section className="holds" aria-label="Card and notice actions">
      <details
        className="card esccard"
        open={open}
        onToggle={(ev) => {
          const nextOpen = ev.currentTarget.open
          if (nextOpen === openRef.current) return
          openRef.current = nextOpen
          setSnapshot(null)
          setOpen(nextOpen)
          if (nextOpen) {
            setOpenEpoch((n) => n + 1)
          }
        }}
      >
        <summary>Card and notice actions</summary>
        {open && renderBody()}
      </details>
    </section>
  ) : (
    <section className="holds" aria-label="Card and notice actions">
      {renderBody()}
    </section>
  )

  return outerDrafts ? content : (
    <Drafts.Provider value={fallbackDrafts}>{content}</Drafts.Provider>
  )
}
