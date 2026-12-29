import {
  useCallback, useContext, useEffect, useId, useLayoutEffect, useRef, useState,
  useSyncExternalStore,
} from 'react'

import { isSpaceKey } from './holdToSign'
import { hasVisibleCharacter } from './reason'
import {
  authEpochOf, Drafts, useAct, useActed, useConsoleRead, useDraft, useInFlight,
  useRefusal, type DraftStore,
} from './session'
import { hasGenuinelyVisibleGlyph, visibleOrFallback } from './visibleText'

// Phase 3B Quiet Cockpit UI — Serious-Event Mode Panel.
// Mirrors `packages/spine/notify/serious_event.py` and
// `packages/spine/api/console_api.py` (/send-posture/serious-event*):
// ordinary notices stay strictly bounded while serious-event mode opens a
// time-bounded, human-authorized window (5..240 min, up to 3 renewals /
// 480 min total) and suspends campus automation on campus-wide episodes.

export const HOLD_MS = 900
/** Genuine cancellation drain duration, matching `--dur-hold-drain` in
 *  `console-tokens.css` (DESIGN.md §7.5). Driven via `requestAnimationFrame`
 *  so `setTimeout` stays reserved exclusively for `HOLD_MS`. */
export const DRAIN_MS = 450
/** Maximum target rect shift (px) tolerated for a stationary touch before the
 *  hold cancels safely. */
export const SHIFT_TOLERANCE_PX = 4
export const MIN_TTL_MINUTES = 5
export const MAX_TTL_MINUTES = 240
export const DEFAULT_TTL_MINUTES = 60

const MAX_REASON_LENGTH = 512
const COUNTDOWN_TICK_MS = 15_000
const MAX_EXPIRY_RETRIES = 4
const STALE_REFUSAL_KEY = 'serious-event:stale-refusal'
const NOBODY = () => () => {}

export type Seat = {
  handle: string
  display_name?: string
}

export type SeriousEventEpisode = {
  mode_id: string
  activated_by: string
  reason: string
  scope_zone: string | null
  activated_at: string
  ttl_minutes: number
  expires_at: string
  supersedes_mode_id: string | null
}

export type SeriousEventPostureScope = 'campus_wide' | 'zone_scoped' | 'none'

export type SeriousEventSeatScope = {
  posture_scope: SeriousEventPostureScope
  may_activate_campus_wide: boolean
  allowed_zones: string[]
}

export type SeriousEventPosture = {
  active: boolean
  campus_wide_active: boolean
  automation_suspended: boolean
  episodes: SeriousEventEpisode[]
  this_seat: SeriousEventSeatScope
}

const ZONE_NAME_RE = /^[!-~]{1,64}$/
const CONTROL_OR_BREAK_RE = /[\x00-\x1f\x7f-\x9f\u2028\u2029]/
const BIDI_RE = /[\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]/

function reasonProblem(text: string): string | null {
  if (text.length === 0) return 'Enter a visible reason before holding.'
  if (text.length > MAX_REASON_LENGTH) {
    return `Reason must be at most ${MAX_REASON_LENGTH} characters.`
  }
  if (CONTROL_OR_BREAK_RE.test(text)) {
    return 'Reason must be one plain line without control or line-break characters.'
  }
  if (BIDI_RE.test(text)) {
    return 'Reason must not contain bidirectional control characters.'
  }
  if (!hasGenuinelyVisibleGlyph(text)) {
    return 'Reason must contain at least one visible character.'
  }
  return null
}

function parseTtlMinutes(raw: string): number | null {
  if (!/^\d+$/.test(raw)) return null
  const n = Number(raw)
  if (!Number.isSafeInteger(n) || n < MIN_TTL_MINUTES || n > MAX_TTL_MINUTES) {
    return null
  }
  return n
}

function encodeTtlDraft(raw: string): string {
  return `=${raw}`
}

function decodeTtlDraft(stored: string): string {
  if (stored === '') return String(DEFAULT_TTL_MINUTES)
  return stored.startsWith('=') ? stored.slice(1) : stored
}

function parseScopeZone(
  raw: string,
): { ok: true; value: string | null } | { ok: false } {
  if (raw === '') return { ok: true, value: null }
  if (ZONE_NAME_RE.test(raw)) return { ok: true, value: raw }
  return { ok: false }
}

function isIsoDate(v: unknown): v is string {
  return typeof v === 'string' && v.length > 0 && !Number.isNaN(Date.parse(v))
}

function isValidEpisode(v: unknown): v is SeriousEventEpisode {
  if (v === null || typeof v !== 'object' || Array.isArray(v)) return false
  const o = v as Record<string, unknown>
  if (typeof o.mode_id !== 'string' || o.mode_id.trim().length === 0) return false
  if (typeof o.activated_by !== 'string' || o.activated_by.length === 0) return false
  if (typeof o.reason !== 'string' || o.reason.length === 0) return false
  if (
    o.scope_zone !== null
    && (typeof o.scope_zone !== 'string' || !ZONE_NAME_RE.test(o.scope_zone))
  ) {
    return false
  }
  if (!isIsoDate(o.activated_at) || !isIsoDate(o.expires_at)) return false
  if (
    typeof o.ttl_minutes !== 'number'
    || !Number.isInteger(o.ttl_minutes)
    || o.ttl_minutes < MIN_TTL_MINUTES
    || o.ttl_minutes > MAX_TTL_MINUTES
  ) {
    return false
  }
  if (o.supersedes_mode_id !== null && typeof o.supersedes_mode_id !== 'string') {
    return false
  }
  return true
}

function isValidSeatScope(v: unknown): v is SeriousEventSeatScope {
  if (v === null || typeof v !== 'object' || Array.isArray(v)) return false
  const o = v as Record<string, unknown>
  if (
    o.posture_scope !== 'campus_wide'
    && o.posture_scope !== 'zone_scoped'
    && o.posture_scope !== 'none'
  ) {
    return false
  }
  if (typeof o.may_activate_campus_wide !== 'boolean') return false
  if (!Array.isArray(o.allowed_zones)) return false
  const seenZones = new Set<string>()
  for (const z of o.allowed_zones) {
    if (
      typeof z !== 'string'
      || z.length === 0
      || z !== z.trim()
      || CONTROL_OR_BREAK_RE.test(z)
      || BIDI_RE.test(z)
      || !ZONE_NAME_RE.test(z)
      || seenZones.has(z)
    ) {
      return false
    }
    seenZones.add(z)
  }
  if (o.posture_scope === 'campus_wide') {
    return o.may_activate_campus_wide === true && o.allowed_zones.length === 0
  }
  if (o.posture_scope === 'zone_scoped') {
    return o.may_activate_campus_wide === false && o.allowed_zones.length > 0
  }
  return o.may_activate_campus_wide === false && o.allowed_zones.length === 0
}

function isValidPosture(v: unknown): v is SeriousEventPosture {
  if (v === null || typeof v !== 'object' || Array.isArray(v)) return false
  const o = v as Record<string, unknown>
  if (
    typeof o.active !== 'boolean'
    || typeof o.campus_wide_active !== 'boolean'
    || typeof o.automation_suspended !== 'boolean'
    || !Array.isArray(o.episodes)
    || !isValidSeatScope(o.this_seat)
  ) {
    return false
  }
  if (!o.episodes.every(isValidEpisode)) return false
  const seenIds = new Set<string>()
  for (const ep of o.episodes) {
    if (seenIds.has(ep.mode_id)) return false
    seenIds.add(ep.mode_id)
  }
  const hasEpisodes = o.episodes.length > 0
  if (o.active !== hasEpisodes) return false
  const hasCampusWide = o.episodes.some((ep) => ep.scope_zone === null)
  if (o.campus_wide_active !== hasCampusWide) return false
  if (o.automation_suspended !== hasCampusWide) return false
  if (o.this_seat.posture_scope === 'none' && hasEpisodes) return false
  if (o.this_seat.posture_scope === 'zone_scoped') {
    const allowedSet = new Set(o.this_seat.allowed_zones)
    if (o.episodes.some((ep) => ep.scope_zone === null || !allowedSet.has(ep.scope_zone))) {
      return false
    }
  }
  return true
}

function remainingMinutes(expiresIso: string, nowFn: () => Date): number {
  const diffMs = Date.parse(expiresIso) - nowFn().getTime()
  return Math.max(0, Math.round(diffMs / 60000))
}

function formatUtcClock(iso: string): string {
  const d = new Date(iso)
  const hh = String(d.getUTCHours()).padStart(2, '0')
  const mm = String(d.getUTCMinutes()).padStart(2, '0')
  return `${hh}:${mm} UTC`
}

function signerName(seat: Seat): string {
  return seat.display_name || seat.handle
}

async function throwSeriousEventRefusal(
  r: Response,
  fallback: string,
): Promise<never> {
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

async function postSeriousEvent(
  url: string,
  payload: Record<string, unknown>,
  fallback: string,
  answer: (r: Response) => Response,
  onResponse?: (r: Response) => void,
): Promise<SeriousEventPosture | null> {
  const r = answer(await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  }))
  onResponse?.(r)
  if (!r.ok) {
    try {
      await throwSeriousEventRefusal(r, fallback)
    } catch (err) {
      throw new Error(visibleOrFallback((err as Error).message, `${fallback} (${r.status})`))
    }
  }
  const next: unknown = await r.json().catch(() => null)
  if (!isValidPosture(next)) {
    return null
  }
  return next
}

const CONFIRM = (label: string) => `Confirm: ${label.replace(/^Hold to /, '')}`

type HoldNamed = { act: string; name: string }
type StaleEpisodeRefusal = {
  modeId: string
  kind: 'renew' | 'stand-down'
  message: string
}
type ExpiryRetryState = {
  key: string
  attempts: number
  ticksUntilNext: number
}

function parseStaleRefusal(raw: string | null): StaleEpisodeRefusal | null {
  if (!raw) return null
  try {
    const parsed: unknown = JSON.parse(raw)
    if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) return null
    const o = parsed as Record<string, unknown>
    if (
      typeof o.modeId === 'string'
      && (o.kind === 'renew' || o.kind === 'stand-down')
      && typeof o.message === 'string'
      && hasGenuinelyVisibleGlyph(o.message)
    ) {
      return { modeId: o.modeId, kind: o.kind, message: o.message }
    }
    return null
  } catch {
    return null
  }
}

type HoldPhase = 'idle' | 'holding' | 'draining' | 'refused'
type RefusalSignal = { seq: number; status: number | null }
type BoxRect = { left: number; top: number; right: number; bottom: number }

function clockNow(): number {
  return typeof performance !== 'undefined' ? performance.now() : Date.now()
}

function readBoxRect(el: HTMLElement | null): BoxRect | null {
  if (!el || typeof el.getBoundingClientRect !== 'function') return null
  const r = el.getBoundingClientRect()
  return { left: r.left, top: r.top, right: r.right, bottom: r.bottom }
}

function rectShifted(a: BoxRect | null, b: BoxRect | null): boolean {
  if (!a || !b) return false
  return (
    Math.hypot(b.left - a.left, b.top - a.top) > SHIFT_TOLERANCE_PX
    || Math.hypot(b.right - a.right, b.bottom - a.bottom) > SHIFT_TOLERANCE_PX
  )
}

function HoldToSign(
  {
    ready, sending = false, draftKey, refusalSignal = null, hasRefusal = false,
    label, small, weight, named, onCommit,
  }:
  {
    ready: boolean
    sending?: boolean
    draftKey?: string
    refusalSignal?: RefusalSignal | null
    hasRefusal?: boolean
    label: string
    small: string
    weight: string
    named?: HoldNamed
    onCommit: () => Promise<boolean>
  },
) {
  const weightId = useId()
  const [phase, setPhase] = useState<HoldPhase>('idle')
  const phaseRef = useRef<HoldPhase>('idle')
  const [confirming, setConfirming] = useState(false)
  const [localSending, setLocalSending] = useState(false)
  const busy = sending || localSending
  const confirmingRef = useRef(false)
  const inFlight = useRef(false)
  const sendingRef = useRef(busy)
  sendingRef.current = busy
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const drainRaf = useRef<number | null>(null)
  const drainStart = useRef<number | null>(null)
  const holdSource = useRef<'pointer' | 'key' | null>(null)
  const activePointerId = useRef<number | null>(null)
  const startRect = useRef<BoxRect | null>(null)
  const detachGuards = useRef<(() => void) | null>(null)
  const held = useRef(false)
  const suppressClick = useRef(false)
  const readyRef = useRef(ready)
  readyRef.current = ready
  const onCommitRef = useRef(onCommit)
  onCommitRef.current = onCommit
  const lastDraft = useRef(draftKey)
  const lastRefusalSeq = useRef<number | null>(null)
  const prevHasRefusal = useRef(hasRefusal)
  const control = useRef<HTMLButtonElement | null>(null)
  const stepRef = useRef<HTMLDivElement | null>(null)
  const returnFocus = useRef(false)

  const setHoldPhase = useCallback((next: HoldPhase) => {
    phaseRef.current = next
    setPhase(next)
  }, [])

  const stopHoldTimer = useCallback(() => {
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    if (detachGuards.current !== null) {
      detachGuards.current()
      detachGuards.current = null
    }
    holdSource.current = null
    activePointerId.current = null
    startRect.current = null
  }, [])

  const stopDrain = useCallback(() => {
    if (drainRaf.current !== null && typeof cancelAnimationFrame === 'function') {
      cancelAnimationFrame(drainRaf.current)
    }
    drainRaf.current = null
    drainStart.current = null
  }, [])

  const clearImmediate = useCallback((next: HoldPhase = 'idle') => {
    stopHoldTimer()
    stopDrain()
    setHoldPhase(next)
  }, [stopHoldTimer, stopDrain, setHoldPhase])

  const close = useCallback((dismissed: boolean) => {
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
  }, [])

  const cancelWithDrain = useCallback((suppressNextClick = false) => {
    held.current = false
    if (phaseRef.current !== 'holding') return
    if (suppressNextClick) suppressClick.current = true
    stopHoldTimer()
    stopDrain()
    if (typeof requestAnimationFrame !== 'function') {
      setHoldPhase('idle')
      return
    }
    drainStart.current = clockNow()
    setHoldPhase('draining')
    const step = () => {
      if (drainStart.current === null || clockNow() - drainStart.current >= DRAIN_MS) {
        drainRaf.current = null
        drainStart.current = null
        suppressClick.current = false
        setHoldPhase('idle')
        return
      }
      drainRaf.current = requestAnimationFrame(step)
    }
    drainRaf.current = requestAnimationFrame(step)
  }, [stopHoldTimer, stopDrain, setHoldPhase])

  const cancelHold = useCallback(() => {
    cancelWithDrain(false)
  }, [cancelWithDrain])

  const attachGuards = useCallback(() => {
    if (detachGuards.current !== null) {
      detachGuards.current()
      detachGuards.current = null
    }
    const checkShift = () => {
      if (phaseRef.current !== 'holding') return
      if (rectShifted(startRect.current, readBoxRect(control.current))) {
        cancelWithDrain(true)
      }
    }
    const onScrollOrResize = () => { cancelWithDrain(true) }
    const onHide = () => {
      held.current = false
      suppressClick.current = false
      clearImmediate('idle')
      if (confirmingRef.current && !inFlight.current && !sendingRef.current) {
        close(false)
      }
    }
    const onVisibility = () => {
      if (document.visibilityState === 'hidden') onHide()
    }
    window.addEventListener('scroll', onScrollOrResize, { capture: true, passive: true })
    window.addEventListener('resize', onScrollOrResize, { passive: true })
    window.addEventListener('pagehide', onHide)
    document.addEventListener('visibilitychange', onVisibility)
    const vv = window.visualViewport
    if (vv) {
      vv.addEventListener('resize', onScrollOrResize, { passive: true })
      vv.addEventListener('scroll', onScrollOrResize, { passive: true })
    }
    let ro: ResizeObserver | null = null
    if (typeof ResizeObserver === 'function' && control.current) {
      ro = new ResizeObserver(checkShift)
      ro.observe(control.current)
    }
    let po: PerformanceObserver | null = null
    if (typeof PerformanceObserver === 'function') {
      try {
        po = new PerformanceObserver(checkShift)
        po.observe({ type: 'layout-shift', buffered: false })
      } catch {
        po = null
      }
    }
    detachGuards.current = () => {
      window.removeEventListener('scroll', onScrollOrResize, { capture: true })
      window.removeEventListener('resize', onScrollOrResize)
      window.removeEventListener('pagehide', onHide)
      document.removeEventListener('visibilitychange', onVisibility)
      if (vv) {
        vv.removeEventListener('resize', onScrollOrResize)
        vv.removeEventListener('scroll', onScrollOrResize)
      }
      ro?.disconnect()
      po?.disconnect()
    }
  }, [cancelWithDrain, clearImmediate, close])

  useEffect(() => () => {
    held.current = false
    suppressClick.current = false
    clearImmediate('idle')
  }, [clearImmediate])

  useEffect(() => {
    if (phase !== 'holding' && phase !== 'draining' && !confirming) return
    const onPopState = () => {
      if (phaseRef.current === 'holding') cancelWithDrain(true)
      if (confirmingRef.current && !inFlight.current && !sendingRef.current) {
        close(false)
      }
    }
    const onHide = () => {
      held.current = false
      suppressClick.current = false
      clearImmediate('idle')
      if (confirmingRef.current && !inFlight.current && !sendingRef.current) {
        close(false)
      }
    }
    const onVisibility = () => {
      if (document.visibilityState === 'hidden') onHide()
    }
    window.addEventListener('popstate', onPopState)
    window.addEventListener('pagehide', onHide)
    document.addEventListener('visibilitychange', onVisibility)
    return () => {
      window.removeEventListener('popstate', onPopState)
      window.removeEventListener('pagehide', onHide)
      document.removeEventListener('visibilitychange', onVisibility)
    }
  }, [phase, confirming, cancelWithDrain, clearImmediate, close])

  useEffect(() => {
    if (!ready) {
      if (sendingRef.current) clearImmediate('idle')
      else cancelWithDrain(false)
      if (!inFlight.current && !sendingRef.current) {
        confirmingRef.current = false
        setConfirming(false)
      }
    }
  }, [ready, clearImmediate, cancelWithDrain])
  useEffect(() => { if (busy) clearImmediate('idle') }, [busy, clearImmediate])
  useEffect(() => {
    if (lastDraft.current !== draftKey) {
      lastDraft.current = draftKey
      cancelHold()
      if (!inFlight.current && !sendingRef.current) {
        confirmingRef.current = false
        setConfirming(false)
      }
    }
  }, [draftKey, cancelHold])
  useEffect(() => {
    if (refusalSignal === null) {
      if (phaseRef.current === 'refused') setHoldPhase('idle')
      return
    }
    if (lastRefusalSeq.current !== refusalSignal.seq) {
      lastRefusalSeq.current = refusalSignal.seq
      suppressClick.current = false
      clearImmediate('refused')
      if (confirmingRef.current) {
        const at = document.activeElement
        const stillHere = !at || at === document.body
          || stepRef.current?.contains(at) === true
        close(stillHere)
      }
    }
  }, [refusalSignal, clearImmediate, setHoldPhase, close])
  useEffect(() => {
    if (hasRefusal && !prevHasRefusal.current) {
      if (phaseRef.current === 'holding' || phaseRef.current === 'draining') {
        clearImmediate('refused')
      }
    } else if (!hasRefusal && prevHasRefusal.current && refusalSignal === null) {
      if (phaseRef.current === 'refused') setHoldPhase('idle')
    }
    prevHasRefusal.current = hasRefusal
  }, [hasRefusal, refusalSignal, clearImmediate, setHoldPhase])
  useEffect(() => { if (confirming) stepRef.current?.focus() }, [confirming])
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
    if (!readyRef.current || inFlight.current || sendingRef.current || confirmingRef.current) {
      clearImmediate('idle')
      return
    }
    if (rectShifted(startRect.current, readBoxRect(control.current))) {
      cancelWithDrain(true)
      return
    }
    clearImmediate('idle')
    if (source === 'pointer') held.current = true
    void send()
  }

  function start(source: 'pointer' | 'key', pointerId: number | null) {
    if (!readyRef.current || inFlight.current || sendingRef.current || timer.current !== null) {
      return
    }
    stopDrain()
    held.current = false
    suppressClick.current = false
    holdSource.current = source
    activePointerId.current = pointerId
    startRect.current = readBoxRect(control.current)
    setHoldPhase('holding')
    attachGuards()
    timer.current = setTimeout(commit, HOLD_MS)
  }

  function matchesPointer(pointerId: number | undefined): boolean {
    if (holdSource.current !== 'pointer') return false
    if (activePointerId.current === null) return true
    return pointerId === activePointerId.current
  }

  function openStep() {
    if (!ready || confirming || inFlight.current || busy) return
    if (phaseRef.current === 'holding') cancelWithDrain(false)
    confirmingRef.current = true
    setConfirming(true)
  }

  async function confirm() {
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
        id={named?.act}
        className={`fill signhold${phase === 'holding' ? ' holding' : ''}${phase === 'draining' ? ' draining' : ''}`}
        data-hold-state={phase}
        data-refusal-status={phase === 'refused' && refusalSignal?.status ? String(refusalSignal.status) : undefined}
        disabled={!ready || busy}
        aria-labelledby={named ? `${named.name} ${named.act}` : undefined}
        aria-describedby={weightId}
        onPointerDown={(ev) => {
          if (ev.button !== 0) return
          start('pointer', typeof ev.pointerId === 'number' ? ev.pointerId : null)
        }}
        onPointerMove={(ev) => {
          if (!matchesPointer(ev.pointerId)) return
          if (rectShifted(startRect.current, readBoxRect(control.current))) {
            cancelWithDrain(true)
          }
        }}
        onPointerUp={(ev) => {
          if (!matchesPointer(ev.pointerId)) return
          if (phaseRef.current === 'holding') cancelWithDrain(false)
        }}
        onPointerLeave={(ev) => {
          if (holdSource.current === 'key') return
          if (holdSource.current === 'pointer' && activePointerId.current !== null && ev.pointerId !== activePointerId.current) {
            return
          }
          cancelHold()
        }}
        onPointerCancel={(ev) => {
          if (!matchesPointer(ev.pointerId)) return
          cancelWithDrain(true)
        }}
        onTouchMove={() => {
          if (phaseRef.current !== 'holding') return
          if (rectShifted(startRect.current, readBoxRect(control.current))) {
            cancelWithDrain(true)
          }
        }}
        onTouchCancel={() => cancelWithDrain(true)}
        onContextMenu={() => cancelWithDrain(true)}
        onClick={() => {
          if (held.current) { held.current = false; return }
          if (suppressClick.current) { suppressClick.current = false; return }
          openStep()
        }}
        onKeyDown={(ev) => {
          if (
            ev.key === 'Enter'
            && !ev.ctrlKey && !ev.altKey && !ev.metaKey && !ev.shiftKey
          ) {
            ev.preventDefault()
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
        onKeyUp={(ev) => {
          if (isSpaceKey(ev) && phaseRef.current === 'holding') cancelWithDrain(false)
        }}
        onBlur={cancelHold}
      >
        {label}
        <small>{small}</small>
        <span className="holdring" data-safety-motion aria-hidden="true" />
      </button>
      <span className="wnote" id={weightId}>{weight}</span>
      {confirming && (
        <div
          role="group"
          aria-label={named ? undefined : CONFIRM(label)}
          aria-labelledby={named && confirmId ? `${named.name} ${confirmId}` : undefined}
          aria-describedby={weightId}
          tabIndex={-1}
          ref={stepRef}
          className="confirmstep"
          onKeyDown={(ev) => {
            if (ev.key === 'Escape') {
              ev.preventDefault()
              if (!inFlight.current && !sendingRef.current) close(true)
            }
          }}
          onBlur={(ev) => {
            const next = ev.relatedTarget as Node | null
            if (!next) {
              if (inFlight.current || sendingRef.current) return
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
            onClick={() => { if (!inFlight.current && !sendingRef.current) close(true) }}
          >
            Cancel
          </button>
        </div>
      )}
    </div>
  )
}

function ActivateForm(
  {
    seat, seatScope, route, sending, once, hasRefusal, setRefused,
    refusalSignal, onRefusalSignal,
    captureSessionGen, isSessionGenCurrent,
    onMutationStart, onMutationEnd, onUpdated, onStaleActivate, onClearNotice, onClose,
  }:
  {
    seat: Seat
    seatScope: SeriousEventSeatScope
    route: string
    sending: boolean
    once: (send: () => Promise<void>) => Promise<void>
    hasRefusal: boolean
    setRefused: (message: string | null, authAtEpoch?: number) => void
    refusalSignal: RefusalSignal | null
    onRefusalSignal: (signal: { status: number | null } | null) => void
    captureSessionGen: () => number
    isSessionGenCurrent: (gen: number) => boolean
    onMutationStart: (gen: number) => void
    onMutationEnd: (gen: number) => void
    onUpdated: (
      next: SeriousEventPosture | null,
      confirmation: string,
      focusTarget: 'activate' | 'status',
      gen: number,
    ) => void
    onStaleActivate: (gen: number) => void
    onClearNotice: () => void
    onClose: () => void
  },
) {
  const baseId = useId()
  const reasonId = `${baseId}-reason`
  const ttlId = `${baseId}-ttl`
  const zoneId = `${baseId}-zone`
  const reasonErrId = `${baseId}-reason-err`
  const ttlErrId = `${baseId}-ttl-err`
  const zoneErrId = `${baseId}-zone-err`

  const [reason, setReason] = useDraft('serious-event:activate')
  const [ttlDraft, setTtlDraft] = useDraft('serious-event:activate:ttl')
  const [zoneRaw, setZoneRaw] = useDraft('serious-event:activate:zone')
  const answer = useAct(setReason, setTtlDraft, setZoneRaw)
  const [reasonTouched, setReasonTouched] = useState(false)
  const mounted = useRef(true)

  useEffect(() => {
    mounted.current = true
    return () => { mounted.current = false }
  }, [])

  const isZoneScoped = seatScope.posture_scope === 'zone_scoped'
  const allowedZones = seatScope.allowed_zones

  useEffect(() => {
    if (isZoneScoped && allowedZones.length > 0 && !allowedZones.includes(zoneRaw)) {
      setZoneRaw(allowedZones[0])
    }
  }, [isZoneScoped, allowedZones, zoneRaw, setZoneRaw])

  const ttlRaw = decodeTtlDraft(ttlDraft)
  const rProblem = reasonProblem(reason)
  const ttl = parseTtlMinutes(ttlRaw)
  const zone: { ok: true; value: string | null } | { ok: false } = isZoneScoped
    ? (
      allowedZones.length === 1
        ? { ok: true, value: allowedZones[0] }
        : allowedZones.includes(zoneRaw)
          ? { ok: true, value: zoneRaw }
          : allowedZones.length > 0
            ? { ok: true, value: allowedZones[0] }
            : { ok: false }
    )
    : parseScopeZone(zoneRaw)
  const ready = hasVisibleCharacter(reason) && rProblem === null
    && ttl !== null && zone.ok

  async function submit(): Promise<boolean> {
    if (ttl === null || !zone.ok) return false
    if (isZoneScoped && (zone.value === null || !allowedZones.includes(zone.value))) {
      return false
    }
    let accepted = false
    const gen = captureSessionGen()
    await once(async () => {
      onMutationStart(gen)
      setRefused(null)
      onRefusalSignal(null)
      onClearNotice()
      let res: Response | null = null
      let status = 0
      try {
        const next = await postSeriousEvent(
          route,
          { reason, ttl_minutes: ttl, scope_zone: zone.value },
          'serious-event activation was refused',
          answer,
          (r) => {
            res = r
            status = r.status
            if (!r.ok && isSessionGenCurrent(gen)) {
              onRefusalSignal({ status: r.status })
            }
          },
        )
        accepted = true
        const msg = zone.value
          ? `Serious-event mode activated for ${zone.value}.`
          : 'Serious-event mode activated campus-wide.'
        onUpdated(next, msg, 'activate', gen)
      } catch (err) {
        if (status === 0 && isSessionGenCurrent(gen)) {
          onRefusalSignal({ status: null })
        }
        if (isSessionGenCurrent(gen)) {
          setRefused((err as Error).message, authEpochOf(res))
          if (status === 403 || status === 404 || status === 409) {
            onStaleActivate(gen)
          }
        }
      } finally {
        onMutationEnd(gen)
      }
    })
    return accepted
  }

  return (
    <div className="seform">
      <label className="reasonlabel" htmlFor={reasonId}>
        Why serious-event mode is needed
      </label>
      <textarea
        id={reasonId}
        rows={2}
        className="reasonin"
        value={reason}
        disabled={sending}
        aria-invalid={reasonTouched && rProblem !== null ? true : undefined}
        aria-describedby={reasonTouched && rProblem !== null ? reasonErrId : undefined}
        onChange={(e) => {
          setReasonTouched(true)
          setRefused(null)
          onRefusalSignal(null)
          onClearNotice()
          setReason(e.target.value)
        }}
        onBlur={() => setReasonTouched(true)}
      />
      {reasonTouched && rProblem !== null && (
        <p className="sehint" id={reasonErrId}>{rProblem}</p>
      )}

      <label className="reasonlabel" htmlFor={ttlId}>
        Duration (minutes)
      </label>
      <input
        id={ttlId}
        type="text"
        inputMode="numeric"
        className="reasonin mono"
        value={ttlRaw}
        disabled={sending}
        aria-invalid={ttl === null ? true : undefined}
        aria-describedby={ttl === null ? ttlErrId : undefined}
        onChange={(e) => {
          setRefused(null)
          onRefusalSignal(null)
          onClearNotice()
          setTtlDraft(encodeTtlDraft(e.target.value))
        }}
      />
      {ttl === null && (
        <p className="sehint" id={ttlErrId}>
          Whole minutes from {MIN_TTL_MINUTES} to {MAX_TTL_MINUTES}.
        </p>
      )}

      {isZoneScoped && allowedZones.length === 1 ? (
        <>
          <label className="reasonlabel" htmlFor={zoneId}>
            Zone scope
          </label>
          <input
            id={zoneId}
            type="text"
            className="reasonin mono"
            value={allowedZones[0]}
            readOnly
            disabled={sending}
            aria-readonly="true"
          />
        </>
      ) : isZoneScoped ? (
        <>
          <label className="reasonlabel" htmlFor={zoneId}>
            Zone scope
          </label>
          <select
            id={zoneId}
            className="reasonin mono"
            value={zone.ok && zone.value !== null ? zone.value : allowedZones[0]}
            disabled={sending}
            onChange={(e) => { setRefused(null); onRefusalSignal(null); onClearNotice(); setZoneRaw(e.target.value) }}
          >
            {allowedZones.map((z) => (
              <option key={z} value={z}>{z}</option>
            ))}
          </select>
        </>
      ) : (
        <>
          <label className="reasonlabel" htmlFor={zoneId}>
            Zone scope (leave blank for campus-wide)
          </label>
          <input
            id={zoneId}
            className="reasonin mono"
            value={zoneRaw}
            disabled={sending}
            aria-invalid={!zone.ok ? true : undefined}
            aria-describedby={!zone.ok ? zoneErrId : undefined}
            onChange={(e) => { setRefused(null); onRefusalSignal(null); onClearNotice(); setZoneRaw(e.target.value) }}
          />
          {!zone.ok && (
            <p className="sehint" id={zoneErrId}>
              1 to 64 printable ASCII characters without spaces, or blank for campus-wide.
            </p>
          )}
        </>
      )}

      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={`${zone.ok ? (zone.value !== null ? zone.value : '') : zoneRaw}\u0000${reason}\u0000${ttlRaw}`}
        refusalSignal={refusalSignal}
        hasRefusal={hasRefusal}
        label="Hold to activate serious-event mode"
        small={`signs ${signerName(seat)} · reason required · bounded window`}
        weight="Opens a bounded serious-event window; ordinary notices stay bounded."
        onCommit={submit}
      />
      <button
        type="button"
        className="ghost freezecover"
        disabled={sending}
        onClick={onClose}
      >
        Close form
      </button>
    </div>
  )
}

function RenewForm(
  {
    episode, episodeNameIds, seat, route, sending, once, hasRefusal, setRefused,
    captureSessionGen, isSessionGenCurrent,
    onMutationStart, onMutationEnd, onUpdated, onStaleRefusal, onClearNotice, onClose, onCloseAfterCommit,
  }:
  {
    episode: SeriousEventEpisode
    episodeNameIds: string
    seat: Seat
    route: string
    sending: boolean
    once: (send: () => Promise<void>) => Promise<void>
    hasRefusal: boolean
    setRefused: (message: string | null, authAtEpoch?: number) => void
    captureSessionGen: () => number
    isSessionGenCurrent: (gen: number) => boolean
    onMutationStart: (gen: number) => void
    onMutationEnd: (gen: number) => void
    onUpdated: (
      next: SeriousEventPosture | null,
      confirmation: string,
      focusTarget: 'activate' | 'status',
      gen: number,
    ) => void
    onStaleRefusal: (
      modeId: string,
      kind: 'renew' | 'stand-down',
      message: string,
      authAtEpoch: number | undefined,
      gen: number,
    ) => void
    onClearNotice: () => void
    onClose: () => void
    onCloseAfterCommit: () => void
  },
) {
  const baseId = useId()
  const reasonId = `${baseId}-reason`
  const reasonLabelId = `${baseId}-reason-label`
  const ttlId = `${baseId}-ttl`
  const ttlLabelId = `${baseId}-ttl-label`
  const reasonErrId = `${baseId}-reason-err`
  const ttlErrId = `${baseId}-ttl-err`
  const closeLabelId = `${baseId}-close-label`

  const [reason, setReason] = useDraft(`serious-event:renew:${episode.mode_id}`)
  const [ttlDraft, setTtlDraft] = useDraft(`serious-event:renew:${episode.mode_id}:ttl`)
  const answer = useAct(setReason, setTtlDraft)
  const [reasonTouched, setReasonTouched] = useState(false)
  const refusalSeqRef = useRef(0)
  const [refusalSignal, setRefusalSignal] = useState<RefusalSignal | null>(null)
  const mounted = useRef(true)

  useEffect(() => {
    mounted.current = true
    return () => { mounted.current = false }
  }, [])

  const ttlRaw = decodeTtlDraft(ttlDraft)
  const rProblem = reasonProblem(reason)
  const ttl = parseTtlMinutes(ttlRaw)
  const ready = hasVisibleCharacter(reason) && rProblem === null
    && ttl !== null

  async function submit(): Promise<boolean> {
    if (ttl === null) return false
    let accepted = false
    const gen = captureSessionGen()
    await once(async () => {
      onMutationStart(gen)
      setRefused(null)
      setRefusalSignal(null)
      onClearNotice()
      let res: Response | null = null
      let status = 0
      try {
        const next = await postSeriousEvent(
          route,
          { reason, ttl_minutes: ttl },
          'serious-event renewal was refused',
          answer,
          (r) => {
            res = r
            status = r.status
            if (!r.ok && isSessionGenCurrent(gen)) {
              refusalSeqRef.current += 1
              setRefusalSignal({ seq: refusalSeqRef.current, status: r.status })
            }
          },
        )
        accepted = true
        if (mounted.current && isSessionGenCurrent(gen)) onCloseAfterCommit()
        onUpdated(next, 'Serious-event window renewed.', 'status', gen)
      } catch (err) {
        if (status === 0 && isSessionGenCurrent(gen)) {
          refusalSeqRef.current += 1
          setRefusalSignal({ seq: refusalSeqRef.current, status: null })
        }
        if (isSessionGenCurrent(gen)) {
          const msg = (err as Error).message
          const authEpoch = authEpochOf(res)
          setRefused(msg, authEpoch)
          if (status === 403 || status === 404 || status === 409) {
            onStaleRefusal(episode.mode_id, 'renew', msg, authEpoch, gen)
          }
        }
      } finally {
        onMutationEnd(gen)
      }
    })
    return accepted
  }

  return (
    <div className="seform">
      <label className="reasonlabel" htmlFor={reasonId} id={reasonLabelId}>
        Why this window needs renewal
      </label>
      <textarea
        id={reasonId}
        rows={2}
        className="reasonin"
        value={reason}
        disabled={sending}
        aria-labelledby={`${episodeNameIds} ${reasonLabelId}`}
        aria-invalid={reasonTouched && rProblem !== null ? true : undefined}
        aria-describedby={reasonTouched && rProblem !== null ? reasonErrId : undefined}
        onChange={(e) => {
          setReasonTouched(true)
          setRefused(null)
          setRefusalSignal(null)
          onClearNotice()
          setReason(e.target.value)
        }}
        onBlur={() => setReasonTouched(true)}
      />
      {reasonTouched && rProblem !== null && (
        <p className="sehint" id={reasonErrId}>{rProblem}</p>
      )}

      <label className="reasonlabel" htmlFor={ttlId} id={ttlLabelId}>
        Renewal duration (minutes)
      </label>
      <input
        id={ttlId}
        type="text"
        inputMode="numeric"
        className="reasonin mono"
        value={ttlRaw}
        disabled={sending}
        aria-labelledby={`${episodeNameIds} ${ttlLabelId}`}
        aria-invalid={ttl === null ? true : undefined}
        aria-describedby={ttl === null ? ttlErrId : undefined}
        onChange={(e) => {
          setRefused(null)
          setRefusalSignal(null)
          onClearNotice()
          setTtlDraft(encodeTtlDraft(e.target.value))
        }}
      />
      {ttl === null && (
        <p className="sehint" id={ttlErrId}>
          Whole minutes from {MIN_TTL_MINUTES} to {MAX_TTL_MINUTES}.
        </p>
      )}

      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={`${episode.mode_id}\u0000${reason}\u0000${ttlRaw}`}
        refusalSignal={refusalSignal}
        hasRefusal={hasRefusal}
        label="Hold to renew serious-event mode"
        small={`signs ${signerName(seat)} · reason required · bounded renewal`}
        weight="Extends this serious-event window within the renewal and 480-minute caps."
        named={{ act: `se-renew-hold-${episode.mode_id}`, name: episodeNameIds }}
        onCommit={submit}
      />
      <button
        type="button"
        className="ghost freezecover"
        disabled={sending}
        aria-labelledby={`${episodeNameIds} ${closeLabelId}`}
        onClick={onClose}
      >
        <span id={closeLabelId}>Close form</span>
      </button>
    </div>
  )
}

function StandDownForm(
  {
    episode, episodeNameIds, seat, route, sending, once, hasRefusal, setRefused,
    captureSessionGen, isSessionGenCurrent,
    onMutationStart, onMutationEnd, onUpdated, onStaleRefusal, onClearNotice, onClose, onCloseAfterCommit,
  }:
  {
    episode: SeriousEventEpisode
    episodeNameIds: string
    seat: Seat
    route: string
    sending: boolean
    once: (send: () => Promise<void>) => Promise<void>
    hasRefusal: boolean
    setRefused: (message: string | null, authAtEpoch?: number) => void
    captureSessionGen: () => number
    isSessionGenCurrent: (gen: number) => boolean
    onMutationStart: (gen: number) => void
    onMutationEnd: (gen: number) => void
    onUpdated: (
      next: SeriousEventPosture | null,
      confirmation: string,
      focusTarget: 'activate' | 'status',
      gen: number,
    ) => void
    onStaleRefusal: (
      modeId: string,
      kind: 'renew' | 'stand-down',
      message: string,
      authAtEpoch: number | undefined,
      gen: number,
    ) => void
    onClearNotice: () => void
    onClose: () => void
    onCloseAfterCommit: () => void
  },
) {
  const baseId = useId()
  const reasonId = `${baseId}-reason`
  const reasonLabelId = `${baseId}-reason-label`
  const reasonErrId = `${baseId}-reason-err`
  const closeLabelId = `${baseId}-close-label`

  const [reason, setReason] = useDraft(`serious-event:stand-down:${episode.mode_id}`)
  const answer = useAct(setReason)
  const [reasonTouched, setReasonTouched] = useState(false)
  const refusalSeqRef = useRef(0)
  const [refusalSignal, setRefusalSignal] = useState<RefusalSignal | null>(null)
  const mounted = useRef(true)

  useEffect(() => {
    mounted.current = true
    return () => { mounted.current = false }
  }, [])

  const rProblem = reasonProblem(reason)
  const ready = hasVisibleCharacter(reason) && rProblem === null

  async function submit(): Promise<boolean> {
    let accepted = false
    const gen = captureSessionGen()
    await once(async () => {
      onMutationStart(gen)
      setRefused(null)
      setRefusalSignal(null)
      onClearNotice()
      let res: Response | null = null
      let status = 0
      try {
        const next = await postSeriousEvent(
          route,
          { reason },
          'serious-event stand-down was refused',
          answer,
          (r) => {
            res = r
            status = r.status
            if (!r.ok && isSessionGenCurrent(gen)) {
              refusalSeqRef.current += 1
              setRefusalSignal({ seq: refusalSeqRef.current, status: r.status })
            }
          },
        )
        accepted = true
        if (mounted.current && isSessionGenCurrent(gen)) onCloseAfterCommit()
        onUpdated(next, 'Serious-event window stood down.', 'status', gen)
      } catch (err) {
        if (status === 0 && isSessionGenCurrent(gen)) {
          refusalSeqRef.current += 1
          setRefusalSignal({ seq: refusalSeqRef.current, status: null })
        }
        if (isSessionGenCurrent(gen)) {
          const msg = (err as Error).message
          const authEpoch = authEpochOf(res)
          setRefused(msg, authEpoch)
          if (status === 403 || status === 404 || status === 409) {
            onStaleRefusal(episode.mode_id, 'stand-down', msg, authEpoch, gen)
          }
        }
      } finally {
        onMutationEnd(gen)
      }
    })
    return accepted
  }

  return (
    <div className="seform">
      <label className="reasonlabel" htmlFor={reasonId} id={reasonLabelId}>
        Why serious-event mode can stand down
      </label>
      <textarea
        id={reasonId}
        rows={2}
        className="reasonin"
        value={reason}
        disabled={sending}
        aria-labelledby={`${episodeNameIds} ${reasonLabelId}`}
        aria-invalid={reasonTouched && rProblem !== null ? true : undefined}
        aria-describedby={reasonTouched && rProblem !== null ? reasonErrId : undefined}
        onChange={(e) => {
          setReasonTouched(true)
          setRefused(null)
          setRefusalSignal(null)
          onClearNotice()
          setReason(e.target.value)
        }}
        onBlur={() => setReasonTouched(true)}
      />
      {reasonTouched && rProblem !== null && (
        <p className="sehint" id={reasonErrId}>{rProblem}</p>
      )}

      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={`${episode.mode_id}\u0000${reason}`}
        refusalSignal={refusalSignal}
        hasRefusal={hasRefusal}
        label="Hold to stand down serious-event mode"
        small={`signs ${signerName(seat)} · reason required · ends window`}
        weight="Ends this serious-event window immediately and records the stand-down."
        named={{ act: `se-stand-down-hold-${episode.mode_id}`, name: episodeNameIds }}
        onCommit={submit}
      />
      <button
        type="button"
        className="ghost freezecover"
        disabled={sending}
        aria-labelledby={`${episodeNameIds} ${closeLabelId}`}
        onClick={onClose}
      >
        <span id={closeLabelId}>Close form</span>
      </button>
    </div>
  )
}

function EpisodeItem(
  {
    episode, seat, canAct, now, fallbackRefusal,
    captureSessionGen, isSessionGenCurrent, onFormOpenChange,
    onMutationStart, onMutationEnd, onUpdated, onStaleRefusal, onClearNotice,
  }:
  {
    episode: SeriousEventEpisode
    seat: Seat | null
    canAct: boolean
    now: () => Date
    fallbackRefusal: StaleEpisodeRefusal | null
    captureSessionGen: () => number
    isSessionGenCurrent: (gen: number) => boolean
    onFormOpenChange: (modeId: string, open: boolean) => void
    onMutationStart: (gen: number) => void
    onMutationEnd: (gen: number) => void
    onUpdated: (
      next: SeriousEventPosture | null,
      confirmation: string,
      focusTarget: 'activate' | 'status',
      gen: number,
    ) => void
    onStaleRefusal: (
      modeId: string,
      kind: 'renew' | 'stand-down',
      message: string,
      authAtEpoch: number | undefined,
      gen: number,
    ) => void
    onClearNotice: () => void
  },
) {
  const [panel, setPanel] = useState<'none' | 'renew' | 'stand-down'>('none')
  const left = remainingMinutes(episode.expires_at, now)
  const renewToggleRef = useRef<HTMLButtonElement | null>(null)
  const standDownToggleRef = useRef<HTMLButtonElement | null>(null)
  const pendingFocus = useRef<'renew' | 'stand-down' | null>(null)

  const scopeId = `se-scope-${episode.mode_id}`
  const idRef = `se-id-${episode.mode_id}`
  const episodeNameIds = `${scopeId} ${idRef}`
  const renewToggleId = `se-renew-toggle-${episode.mode_id}`
  const standDownToggleId = `se-stand-down-toggle-${episode.mode_id}`

  const renewRoute = `/api/console/send-posture/serious-event/${encodeURIComponent(episode.mode_id)}/renew`
  const standDownRoute = `/api/console/send-posture/serious-event/${encodeURIComponent(episode.mode_id)}/stand-down`
  const [renewSending, onceRenew] = useInFlight(renewRoute)
  const [standDownSending, onceStandDown] = useInFlight(standDownRoute)
  const [renewRefused, setRenewRefused] = useRefusal(renewRoute)
  const [standDownRefused, setStandDownRefused] = useRefusal(standDownRoute)
  const episodeBusy = renewSending || standDownSending

  useEffect(() => {
    onFormOpenChange(episode.mode_id, panel !== 'none')
    return () => { onFormOpenChange(episode.mode_id, false) }
  }, [episode.mode_id, panel, onFormOpenChange])

  useEffect(() => {
    if (panel !== 'none' || pendingFocus.current === null) return
    const target = pendingFocus.current
    pendingFocus.current = null
    if (target === 'renew') renewToggleRef.current?.focus()
    else standDownToggleRef.current?.focus()
  }, [panel])

  const shownRenewRefused = renewRefused !== null
    ? renewRefused
    : fallbackRefusal?.kind === 'renew'
      ? fallbackRefusal.message
      : null
  const shownStandDownRefused = standDownRefused !== null
    ? standDownRefused
    : fallbackRefusal?.kind === 'stand-down'
      ? fallbackRefusal.message
      : null

  function toggleRenew() {
    onClearNotice()
    setStandDownRefused(null)
    if (panel === 'renew') {
      setRenewRefused(null)
      setPanel('none')
    } else {
      setPanel('renew')
    }
  }

  function toggleStandDown() {
    onClearNotice()
    setRenewRefused(null)
    if (panel === 'stand-down') {
      setStandDownRefused(null)
      setPanel('none')
    } else {
      setPanel('stand-down')
    }
  }

  function closeRenew() {
    pendingFocus.current = 'renew'
    onClearNotice()
    setRenewRefused(null)
    setStandDownRefused(null)
    setPanel('none')
  }

  function closeStandDown() {
    pendingFocus.current = 'stand-down'
    onClearNotice()
    setStandDownRefused(null)
    setRenewRefused(null)
    setPanel('none')
  }

  function closeAfterCommit() {
    pendingFocus.current = null
    setRenewRefused(null)
    setStandDownRefused(null)
    setPanel('none')
  }

  return (
    <div className="seep" data-episode-id={episode.mode_id}>
      <div className="kv">
        <span className="k">Scope</span>
        <span className="v mono" id={scopeId}>
          {episode.scope_zone === null ? 'campus-wide' : episode.scope_zone}
        </span>
      </div>
      <div className="kv">
        <span className="k">Episode</span>
        <span className="v mono" id={idRef}>{episode.mode_id}</span>
      </div>
      <div className="kv">
        <span className="k">Activated by</span>
        <span className="v mono">{episode.activated_by}</span>
      </div>
      <div className="kv">
        <span className="k">Reason</span>
        <span className="v">{episode.reason}</span>
      </div>
      <div className="kv">
        <span className="k">Window</span>
        <span className="v mono">
          {episode.ttl_minutes} min · {left}m left · until {formatUtcClock(episode.expires_at)}
        </span>
      </div>
      {episode.supersedes_mode_id && (
        <div className="kv">
          <span className="k">Supersedes</span>
          <span className="v mono">renews {episode.supersedes_mode_id}</span>
        </div>
      )}
      {canAct && seat && (
        <div className="seacts">
          <button
            type="button"
            ref={renewToggleRef}
            id={renewToggleId}
            className="ghost freezecover"
            disabled={episodeBusy}
            aria-labelledby={`${episodeNameIds} ${renewToggleId}`}
            onClick={toggleRenew}
          >
            Renew
          </button>
          <button
            type="button"
            ref={standDownToggleRef}
            id={standDownToggleId}
            className="ghost freezecover"
            disabled={episodeBusy}
            aria-labelledby={`${episodeNameIds} ${standDownToggleId}`}
            onClick={toggleStandDown}
          >
            Stand down
          </button>
        </div>
      )}
      {canAct && seat && panel === 'renew' && (
        <RenewForm
          episode={episode}
          episodeNameIds={episodeNameIds}
          seat={seat}
          route={renewRoute}
          sending={episodeBusy}
          once={onceRenew}
          hasRefusal={renewRefused !== null}
          setRefused={setRenewRefused}
          captureSessionGen={captureSessionGen}
          isSessionGenCurrent={isSessionGenCurrent}
          onMutationStart={onMutationStart}
          onMutationEnd={onMutationEnd}
          onUpdated={onUpdated}
          onStaleRefusal={onStaleRefusal}
          onClearNotice={onClearNotice}
          onClose={closeRenew}
          onCloseAfterCommit={closeAfterCommit}
        />
      )}
      {canAct && seat && panel === 'stand-down' && (
        <StandDownForm
          episode={episode}
          episodeNameIds={episodeNameIds}
          seat={seat}
          route={standDownRoute}
          sending={episodeBusy}
          once={onceStandDown}
          hasRefusal={standDownRefused !== null}
          setRefused={setStandDownRefused}
          captureSessionGen={captureSessionGen}
          isSessionGenCurrent={isSessionGenCurrent}
          onMutationStart={onMutationStart}
          onMutationEnd={onMutationEnd}
          onUpdated={onUpdated}
          onStaleRefusal={onStaleRefusal}
          onClearNotice={onClearNotice}
          onClose={closeStandDown}
          onCloseAfterCommit={closeAfterCommit}
        />
      )}
      {shownRenewRefused && (
        <p
          className="refused"
          role="status"
          tabIndex={-1}
          data-refusal-mode-id={episode.mode_id}
        >
          {shownRenewRefused}
        </p>
      )}
      {shownStandDownRefused && (
        <p
          className="refused"
          role="status"
          tabIndex={-1}
          data-refusal-mode-id={episode.mode_id}
        >
          {shownStandDownRefused}
        </p>
      )}
    </div>
  )
}

export function SeriousEvent(
  { seat, reading = true, now = () => new Date() }:
  {
    seat: Seat | null
    reading?: boolean
    now?: () => Date
  },
) {
  const [posture, setPosture] = useState<SeriousEventPosture | null>(null)
  const [unread, setUnread] = useState(false)
  const [readRefused, setReadRefused] = useState<string | null>(null)
  const [activating, setActivating] = useState(false)
  const [statusNotice, setStatusNotice] = useState<string | null>(null)
  const [activeMutations, setActiveMutations] = useState(0)
  const [, setTick] = useState(0)

  const store = useContext(Drafts)
  const seatHandle = seat ? seat.handle : null
  const read = useConsoleRead()
  const [acted, markActed] = useActed('serious-event')
  const activateRoute = '/api/console/send-posture/serious-event/activate'
  const [activateSending, onceActivate] = useInFlight(activateRoute)
  const [activateRefused, setActivateRefused] = useRefusal(activateRoute)
  const [staleRefusalRaw, setStaleRefusalRaw] = useRefusal(STALE_REFUSAL_KEY)
  const activateRefusalSeqRef = useRef(0)
  const [activateRefusalSignal, setActivateRefusalSignal] = useState<RefusalSignal | null>(null)
  const setActivateRefusal = useCallback((signal: { status: number | null } | null) => {
    if (signal === null) {
      setActivateRefusalSignal(null)
      return
    }
    activateRefusalSeqRef.current += 1
    setActivateRefusalSignal({ seq: activateRefusalSeqRef.current, status: signal.status })
  }, [])
  const staleRefusal = parseStaleRefusal(staleRefusalRaw)

  // Monotonic seat/session token bumped synchronously whenever seat identity,
  // `reading` gate, or `Drafts` store changes so a slow in-flight mutation
  // from Seat A can never disclose Seat A's posture into Seat B or strand
  // Seat B on an empty box / wedged Refresh button.
  const seatSessionGenRef = useRef(0)
  const readSeqRef = useRef(0)
  const prevContextRef = useRef<{
    seatHandle: string | null
    reading: boolean
    store: DraftStore | null
  }>({ seatHandle, reading, store })
  if (
    prevContextRef.current.seatHandle !== seatHandle
    || prevContextRef.current.reading !== reading
    || prevContextRef.current.store !== store
  ) {
    seatSessionGenRef.current += 1
    readSeqRef.current += 1
    prevContextRef.current = { seatHandle, reading, store }
  }

  const captureSessionGen = useCallback(() => seatSessionGenRef.current, [])
  const isSessionGenCurrent = useCallback((gen: number) => gen === seatSessionGenRef.current, [])

  const setStaleRefusal = useCallback((
    next: StaleEpisodeRefusal | null,
    authAtEpoch?: number,
  ) => {
    setStaleRefusalRaw(next ? JSON.stringify(next) : null, authAtEpoch)
  }, [setStaleRefusalRaw])

  const episodeInFlightSnapshot = useCallback(() => {
    if (!store || !posture) return false
    return posture.episodes.some((ep) => {
      const id = encodeURIComponent(ep.mode_id)
      return store.sending(`/api/console/send-posture/serious-event/${id}/renew`)
        || store.sending(`/api/console/send-posture/serious-event/${id}/stand-down`)
    })
  }, [store, posture])
  const episodeStoreSending = useSyncExternalStore(
    store ? store.subscribe : NOBODY,
    episodeInFlightSnapshot,
  )
  const anyMutating = activateSending || episodeStoreSending || activeMutations > 0
  const anyMutatingRef = useRef(anyMutating)
  anyMutatingRef.current = anyMutating

  const activatingRef = useRef(activating)
  activatingRef.current = activating
  const openEpisodeFormsRef = useRef<Set<string>>(new Set())
  const onFormOpenChange = useCallback((modeId: string, open: boolean) => {
    if (open) openEpisodeFormsRef.current.add(modeId)
    else openEpisodeFormsRef.current.delete(modeId)
  }, [])

  const panelMountedRef = useRef(true)
  useEffect(() => {
    panelMountedRef.current = true
    return () => { panelMountedRef.current = false }
  }, [])

  const onMutationStart = useCallback((gen: number) => {
    if (panelMountedRef.current && gen === seatSessionGenRef.current) {
      setActiveMutations((n) => n + 1)
    }
  }, [])
  const onMutationEnd = useCallback((gen: number) => {
    if (panelMountedRef.current && gen === seatSessionGenRef.current) {
      setActiveMutations((n) => Math.max(0, n - 1))
    }
  }, [])

  const nowRef = useRef(now)
  nowRef.current = now
  const prevReadingRef = useRef(reading)
  const prevSeatHandleRef = useRef(seatHandle)
  const prevStoreRef = useRef<DraftStore | null>(store)
  const expiryRetryRef = useRef<ExpiryRetryState | null>(null)
  const backgroundRefreshRef = useRef(false)
  const presentedActivateRef = useRef<string | null>(null)
  const presentedStaleRef = useRef<string | null>(null)
  const pendingRefusalModeIdRef = useRef<string | null>(null)
  const seboxRef = useRef<HTMLDivElement | null>(null)
  const activateToggleRef = useRef<HTMLButtonElement | null>(null)
  const statusRef = useRef<HTMLParagraphElement | null>(null)
  const readRefusedRef = useRef<HTMLParagraphElement | null>(null)
  const activateRefusedRef = useRef<HTMLParagraphElement | null>(null)
  const unmatchedStaleRefusalRef = useRef<HTMLParagraphElement | null>(null)
  const postureHeadingRef = useRef<HTMLDivElement | null>(null)
  const pendingFocusRef = useRef<'activate' | 'status' | 'refusal' | 'heading' | null>(null)

  // Record presented refusals synchronously on DOM commit so an immediate
  // Refresh click (before React flushes passive effects) clears them cleanly,
  // while skipping seat/store switch commits whose previous posture is still
  // clearing in the passive read effect below.
  useLayoutEffect(() => {
    if (
      !reading
      || readRefused !== null
      || prevSeatHandleRef.current !== seatHandle
      || prevStoreRef.current !== store
    ) {
      return
    }
    if (activateRefused !== null && (posture !== null || unread)) {
      presentedActivateRef.current = activateRefused
    }
    if (staleRefusalRaw !== null && (posture !== null || unread)) {
      presentedStaleRef.current = staleRefusalRaw
    }
  }, [reading, readRefused, seatHandle, store, activateRefused, staleRefusalRaw, posture, unread])

  useEffect(() => {
    if (!store) return
    return () => {
      const shown = presentedStaleRef.current
      presentedStaleRef.current = null
      if (shown !== null && store.refusal(STALE_REFUSAL_KEY) === shown) {
        store.setRefusal(STALE_REFUSAL_KEY, null)
      }
    }
  }, [store])

  const clearNotice = useCallback(() => {
    setStatusNotice(null)
    presentedStaleRef.current = null
    setStaleRefusal(null)
  }, [setStaleRefusal])

  const handleUpdated = useCallback((
    next: SeriousEventPosture | null,
    confirmation: string,
    focusTarget: 'activate' | 'status',
    gen: number,
  ) => {
    if (gen !== seatSessionGenRef.current) return
    presentedActivateRef.current = null
    presentedStaleRef.current = null
    pendingRefusalModeIdRef.current = null
    setActivateRefused(null)
    setActivateRefusalSignal(null)
    setStaleRefusal(null)
    expiryRetryRef.current = null
    if (!panelMountedRef.current) {
      markActed()
      return
    }
    setActivating(false)
    setStatusNotice(confirmation)
    pendingFocusRef.current = next !== null ? focusTarget : 'status'
    if (next !== null) {
      readSeqRef.current += 1
      setPosture(next)
      setUnread(false)
      setReadRefused(null)
    } else {
      setPosture(null)
      setUnread(false)
      setReadRefused(null)
      markActed()
    }
  }, [markActed, setActivateRefused, setStaleRefusal])

  const handleStaleActivate = useCallback((gen: number) => {
    if (gen !== seatSessionGenRef.current) return
    presentedActivateRef.current = null
    pendingRefusalModeIdRef.current = null
    if (panelMountedRef.current) {
      setPosture(null)
      setUnread(false)
      setReadRefused(null)
      setStatusNotice(null)
      pendingFocusRef.current = 'refusal'
    }
    markActed()
  }, [markActed])

  const handleStaleRefusal = useCallback((
    modeId: string,
    kind: 'renew' | 'stand-down',
    message: string,
    authAtEpoch: number | undefined,
    gen: number,
  ) => {
    if (gen !== seatSessionGenRef.current) return
    presentedStaleRef.current = null
    pendingRefusalModeIdRef.current = modeId
    setStaleRefusal({ modeId, kind, message }, authAtEpoch)
    if (panelMountedRef.current) {
      setPosture(null)
      setUnread(false)
      setReadRefused(null)
      setStatusNotice(null)
      pendingFocusRef.current = 'refusal'
    }
    markActed()
  }, [markActed, setStaleRefusal])

  const handleRefresh = useCallback(() => {
    if (anyMutatingRef.current) return
    setPosture(null)
    setUnread(false)
    setReadRefused(null)
    if (activateRefused !== null && presentedActivateRef.current === activateRefused) {
      presentedActivateRef.current = null
      setActivateRefused(null)
      setActivateRefusalSignal(null)
    }
    if (staleRefusalRaw !== null && presentedStaleRef.current === staleRefusalRaw) {
      presentedStaleRef.current = null
      setStaleRefusal(null)
    }
    pendingRefusalModeIdRef.current = null
    setStatusNotice(null)
    expiryRetryRef.current = null
    pendingFocusRef.current = 'heading'
    markActed()
  }, [markActed, activateRefused, staleRefusalRaw, setActivateRefused, setStaleRefusal])

  const handleCloseActivate = useCallback(() => {
    pendingFocusRef.current = 'activate'
    presentedActivateRef.current = null
    setActivateRefused(null)
    setActivateRefusalSignal(null)
    setStatusNotice(null)
    setActivating(false)
  }, [setActivateRefused])

  useEffect(() => {
    const wasReading = prevReadingRef.current
    const seatChanged = prevSeatHandleRef.current !== seatHandle
    const storeChanged = prevStoreRef.current !== store
    prevReadingRef.current = reading
    prevSeatHandleRef.current = seatHandle
    prevStoreRef.current = store
    if (!reading) {
      readSeqRef.current += 1
      setPosture(null)
      setUnread(false)
      setReadRefused(null)
      setActivating(false)
      setStatusNotice(null)
      setActiveMutations(0)
      openEpisodeFormsRef.current.clear()
      expiryRetryRef.current = null
      backgroundRefreshRef.current = false
      pendingFocusRef.current = null
      pendingRefusalModeIdRef.current = null
      presentedActivateRef.current = null
      presentedStaleRef.current = null
      setActivateRefusalSignal(null)
      if (wasReading) {
        setActivateRefused(null)
        setStaleRefusal(null)
      }
      return
    }
    if (seatChanged || storeChanged) {
      setActivating(false)
      setStatusNotice(null)
      setActiveMutations(0)
      openEpisodeFormsRef.current.clear()
      expiryRetryRef.current = null
      backgroundRefreshRef.current = false
      pendingFocusRef.current = null
      pendingRefusalModeIdRef.current = null
      presentedActivateRef.current = null
      presentedStaleRef.current = null
      setActivateRefusalSignal(null)
      if (!store) {
        setActivateRefused(null)
        setStaleRefusal(null)
      }
    }
    let live = true
    const seq = ++readSeqRef.current
    const isBackground = backgroundRefreshRef.current && !(seatChanged || storeChanged)
    backgroundRefreshRef.current = false
    if (!isBackground) {
      setPosture(null)
      setUnread(false)
      setReadRefused(null)
    }
    read('/api/console/send-posture/serious-event')
      .then(async (r) => {
        if (r.ok) return { kind: 'ok' as const, data: await r.json() }
        if (r.status === 403) {
          const sentinel = '\u0000'
          try {
            await throwSeriousEventRefusal(r, sentinel)
          } catch (err) {
            const msg = (err as Error).message
            if (msg !== `${sentinel} (${r.status})` && hasGenuinelyVisibleGlyph(msg)) {
              return { kind: 'refused' as const, message: msg }
            }
          }
        }
        throw new Error(r.statusText)
      })
      .then((res) => {
        if (!live || seq !== readSeqRef.current) return
        const activeEl = document.activeElement
        const focusedEpEl = activeEl instanceof Element ? activeEl.closest('.seep') : null
        const focusedModeId = focusedEpEl ? focusedEpEl.getAttribute('data-episode-id') : null
        const focusInsideBox = Boolean(activeEl && seboxRef.current?.contains(activeEl))
        if (res.kind === 'refused') {
          setPosture(null)
          setUnread(false)
          setReadRefused(res.message)
          setStatusNotice(null)
          expiryRetryRef.current = null
          if (focusInsideBox && pendingFocusRef.current === null) {
            pendingFocusRef.current = 'heading'
          }
        } else if (isValidPosture(res.data)) {
          if (
            focusedModeId !== null
            && !res.data.episodes.some((ep) => ep.mode_id === focusedModeId)
            && pendingFocusRef.current === null
          ) {
            pendingFocusRef.current = 'heading'
          }
          setPosture(res.data)
          if (res.data.this_seat.posture_scope === 'none') {
            setActivating(false)
            setActivateRefusalSignal(null)
          }
          if (!res.data.active || res.data.episodes.length === 0) {
            expiryRetryRef.current = null
          }
          setUnread(false)
          setReadRefused(null)
        } else {
          setPosture(null)
          setUnread(true)
          setReadRefused(null)
          expiryRetryRef.current = null
          if (focusInsideBox && pendingFocusRef.current === null) {
            pendingFocusRef.current = 'heading'
          }
        }
      })
      .catch(() => {
        if (!live || seq !== readSeqRef.current) return
        const activeEl = document.activeElement
        const focusInsideBox = Boolean(activeEl && seboxRef.current?.contains(activeEl))
        setPosture(null)
        setUnread(true)
        setReadRefused(null)
        expiryRetryRef.current = null
        if (focusInsideBox && pendingFocusRef.current === null) {
          pendingFocusRef.current = 'heading'
        }
      })
    return () => {
      live = false
      if (readSeqRef.current === seq) readSeqRef.current += 1
    }
  }, [reading, seatHandle, store, read, acted, setActivateRefused, setStaleRefusal])

  useEffect(() => {
    if (!reading || posture === null || !posture.active || posture.episodes.length === 0) {
      return
    }
    const earliestExpiryMs = Math.min(
      ...posture.episodes.map((ep) => Date.parse(ep.expires_at)),
    )
    const episodeKey = posture.episodes.map((ep) => `${ep.mode_id}@${ep.expires_at}`).sort().join(',')
    if (expiryRetryRef.current !== null && expiryRetryRef.current.key !== episodeKey) {
      expiryRetryRef.current = null
    }
    const id = setInterval(() => {
      if (nowRef.current().getTime() >= earliestExpiryMs) {
        if (
          anyMutatingRef.current
          || activatingRef.current
          || openEpisodeFormsRef.current.size > 0
        ) {
          setTick((n) => n + 1)
          return
        }
        const retry = expiryRetryRef.current
        if (retry === null || retry.key !== episodeKey) {
          expiryRetryRef.current = { key: episodeKey, attempts: 1, ticksUntilNext: 1 }
          backgroundRefreshRef.current = true
          clearInterval(id)
          markActed()
          return
        }
        if (retry.attempts < MAX_EXPIRY_RETRIES) {
          if (retry.ticksUntilNext <= 1) {
            const nextAttempts = retry.attempts + 1
            expiryRetryRef.current = {
              key: episodeKey,
              attempts: nextAttempts,
              ticksUntilNext: 1 << (nextAttempts - 1),
            }
            backgroundRefreshRef.current = true
            clearInterval(id)
            markActed()
            return
          }
          retry.ticksUntilNext -= 1
        }
      }
      setTick((n) => n + 1)
    }, COUNTDOWN_TICK_MS)
    return () => { clearInterval(id) }
  }, [reading, posture, markActed])

  useEffect(() => {
    if (posture !== null && posture.this_seat.posture_scope === 'none') {
      setActivating(false)
      setActivateRefusalSignal(null)
    }
  }, [posture])

  // In the commit itself: run later, it could take the mark of a Refresh pressed
  // on this posture for its own, and that press would then lose its focus. A
  // seat/store switch commit is left to the read effect above, which drops the mark.
  useLayoutEffect(() => {
    if (prevSeatHandleRef.current !== seatHandle || prevStoreRef.current !== store) return
    const target = pendingFocusRef.current
    if (target === null) return
    if (target === 'activate' && !activating && activateToggleRef.current) {
      pendingFocusRef.current = null
      activateToggleRef.current.focus()
    } else if (target === 'status') {
      if (posture === null && readRefused === null && !unread) return
      pendingFocusRef.current = null
      const at = document.activeElement
      if (at && at !== document.body && !seboxRef.current?.contains(at)) return
      const dest = statusRef.current || readRefusedRef.current || postureHeadingRef.current
      dest?.focus()
    } else if (target === 'activate' && posture !== null && posture.this_seat.posture_scope === 'none') {
      pendingFocusRef.current = null
      const dest = statusRef.current || postureHeadingRef.current
      dest?.focus()
    } else if (target === 'refusal' || target === 'heading') {
      if (posture === null && readRefused === null && !unread) return
      pendingFocusRef.current = null
      const targetModeId = pendingRefusalModeIdRef.current
      pendingRefusalModeIdRef.current = null
      const at = document.activeElement
      if (at && at !== document.body && !seboxRef.current?.contains(at)) return
      if (target === 'refusal') {
        const epRefusals = seboxRef.current
          ? [...seboxRef.current.querySelectorAll<HTMLElement>('.seep .refused[tabindex="-1"]')]
          : []
        const matchedEpRefusal = targetModeId !== null
          ? epRefusals.find((el) => el.getAttribute('data-refusal-mode-id') === targetModeId)
          : undefined
        const epRefusal = matchedEpRefusal || epRefusals[0]
        const dest = readRefusedRef.current
          || unmatchedStaleRefusalRef.current
          || activateRefusedRef.current
          || epRefusal
          || postureHeadingRef.current
        dest?.focus()
      } else {
        const dest = readRefusedRef.current || postureHeadingRef.current
        dest?.focus()
      }
    }
  }, [activating, posture, statusNotice, unread, readRefused, activateRefused, staleRefusal])

  if (!reading) return null

  const seatScope = posture !== null ? posture.this_seat : null
  const canAct = seat !== null && seatScope !== null && seatScope.posture_scope !== 'none'

  const unmatchedStaleRefusal = staleRefusal
    && (
      (posture !== null && !posture.episodes.some((ep) => ep.mode_id === staleRefusal.modeId))
      || unread
    )
    ? staleRefusal.message
    : null

  return (
    <div className="sebox" ref={seboxRef}>
      {readRefused && (
        <>
          <p className="refused" role="status" tabIndex={-1} ref={readRefusedRef}>{readRefused}</p>
          <div className="seacts">
            <button
              type="button"
              className="quiet"
              disabled={anyMutating}
              onClick={handleRefresh}
            >
              Refresh
            </button>
          </div>
        </>
      )}

      {statusNotice && !readRefused && (
        <p
          className="wnote"
          role="status"
          aria-live="polite"
          tabIndex={-1}
          ref={statusRef}
        >
          {statusNotice}
        </p>
      )}

      {unread && (
        <>
          <div className="kv" tabIndex={-1} ref={postureHeadingRef}>
            <span className="k">Serious-event mode</span>
            <span className="v warn">could not read</span>
          </div>
          <div className="seacts">
            <button
              type="button"
              className="quiet"
              disabled={anyMutating}
              onClick={handleRefresh}
            >
              Refresh
            </button>
          </div>
        </>
      )}

      {posture && seatScope && (
        <>
          {seatScope.posture_scope === 'none' ? (
            <>
              <div className="kv" tabIndex={-1} ref={postureHeadingRef}>
                <span className="k">Serious-event mode</span>
                <span className="v">not shown for this seat</span>
              </div>
              <p className="wnote">
                This seat does not hold a serious-event approver role. Campus-wide
                status and active windows are not shown here.
              </p>
            </>
          ) : seatScope.posture_scope === 'zone_scoped' ? (
            <>
              <div className="kv" tabIndex={-1} ref={postureHeadingRef}>
                <span className="k">Serious-event mode (your zones)</span>
                <span className={posture.active ? 'v warn' : 'v'}>
                  {posture.active ? 'active in your zones' : 'none active in your zones'}
                </span>
              </div>
              <p className="wnote">
                This seat sees only its authorized zones ({seatScope.allowed_zones.join(', ')}).
                Campus-wide status and other zones are not shown here.
              </p>
              <p className="wnote">
                Ordinary notices stay bounded; serious-event windows are capped at{' '}
                {MIN_TTL_MINUTES} to {MAX_TTL_MINUTES} minutes (up to 3 renewals,
                480 minutes total).
              </p>
            </>
          ) : (
            <>
              <div className="kv" tabIndex={-1} ref={postureHeadingRef}>
                <span className="k">Serious-event mode</span>
                <span className={posture.active ? 'v warn' : 'v'}>
                  {posture.active ? 'active' : 'inactive'}
                </span>
              </div>
              {posture.automation_suspended && (
                <div className="kv">
                  <span className="k">Automation</span>
                  <span className="v warn">campus automation suspended</span>
                </div>
              )}
              <p className="wnote">
                Ordinary notices stay bounded; serious-event windows are capped at{' '}
                {MIN_TTL_MINUTES} to {MAX_TTL_MINUTES} minutes (up to 3 renewals,
                480 minutes total).
              </p>
            </>
          )}

          {posture.episodes.map((ep) => (
            <EpisodeItem
              key={ep.mode_id}
              episode={ep}
              seat={seat}
              canAct={canAct}
              now={now}
              fallbackRefusal={staleRefusal?.modeId === ep.mode_id ? staleRefusal : null}
              captureSessionGen={captureSessionGen}
              isSessionGenCurrent={isSessionGenCurrent}
              onFormOpenChange={onFormOpenChange}
              onMutationStart={onMutationStart}
              onMutationEnd={onMutationEnd}
              onUpdated={handleUpdated}
              onStaleRefusal={handleStaleRefusal}
              onClearNotice={clearNotice}
            />
          ))}

          {seat === null && seatScope.posture_scope !== 'none' && (
            <p className="unsigned">
              Asking is free; acting signs your name. Sign in to change
              serious-event mode.
            </p>
          )}
          <div className="seacts">
            {canAct && !activating && (
              <button
                type="button"
                ref={activateToggleRef}
                className="ghost freezecover"
                disabled={activateSending}
                onClick={() => { setStatusNotice(null); setActivating(true) }}
              >
                Activate serious-event mode
              </button>
            )}
            <button
              type="button"
              className="quiet"
              disabled={anyMutating}
              onClick={handleRefresh}
            >
              Refresh
            </button>
          </div>
          {canAct && seat !== null && activating && (
            <ActivateForm
              seat={seat}
              seatScope={seatScope}
              route={activateRoute}
              sending={activateSending}
              once={onceActivate}
              hasRefusal={activateRefused !== null}
              setRefused={setActivateRefused}
              refusalSignal={activateRefusalSignal}
              onRefusalSignal={setActivateRefusal}
              captureSessionGen={captureSessionGen}
              isSessionGenCurrent={isSessionGenCurrent}
              onMutationStart={onMutationStart}
              onMutationEnd={onMutationEnd}
              onUpdated={handleUpdated}
              onStaleActivate={handleStaleActivate}
              onClearNotice={clearNotice}
              onClose={handleCloseActivate}
            />
          )}
        </>
      )}

      {!readRefused && (posture !== null || unread) && activateRefused && (
        <p className="refused" role="status" tabIndex={-1} ref={activateRefusedRef}>
          {activateRefused}
        </p>
      )}
      {!readRefused && unmatchedStaleRefusal && (
        <p className="refused" role="status" tabIndex={-1} ref={unmatchedStaleRefusalRef}>
          {unmatchedStaleRefusal}
        </p>
      )}
    </div>
  )
}
