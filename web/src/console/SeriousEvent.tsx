import { useCallback, useEffect, useId, useRef, useState } from 'react'

import { hasVisibleCharacter } from './reason'
import {
  authEpochOf, useAct, useActed, useConsoleRead, useDraft, useInFlight,
  useRefusal,
} from './session'

// Phase 3B Quiet Cockpit UI — Serious-Event Mode Panel.
// Mirrors `packages/spine/notify/serious_event.py` and
// `packages/spine/api/console_api.py` (/send-posture/serious-event*):
// ordinary notices stay strictly bounded while serious-event mode opens a
// time-bounded, human-authorized window (5..240 min, up to 3 renewals /
// 480 min total) and suspends campus automation on campus-wide episodes.

export const HOLD_MS = 900
export const MIN_TTL_MINUTES = 5
export const MAX_TTL_MINUTES = 240
export const DEFAULT_TTL_MINUTES = 60

const MAX_REASON_LENGTH = 512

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

export type SeriousEventPosture = {
  active: boolean
  campus_wide_active: boolean
  automation_suspended: boolean
  episodes: SeriousEventEpisode[]
}

const ZONE_NAME_RE = /^[!-~]{1,64}$/
const CONTROL_OR_BREAK_RE = /[\x00-\x1f\x7f-\x9f\u2028\u2029]/
const BIDI_RE = /[\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]/
const VISIBLE_GLYPH_CHAR = /[^\p{C}\p{Z}\s]/u

function isExtraNonVisible(cp: number): boolean {
  return (
    cp === 0x034f
    || cp === 0x17b4
    || cp === 0x17b5
    || cp === 0x2800
    || cp === 0x115f
    || cp === 0x1160
    || cp === 0x3164
    || cp === 0xffa0
    || (cp >= 0x180b && cp <= 0x180f)
    || (cp >= 0xfe00 && cp <= 0xfe0f)
    || (cp >= 0xe0100 && cp <= 0xe01ef)
  )
}

function hasGenuinelyVisibleGlyph(text: string): boolean {
  for (const ch of text) {
    if (!VISIBLE_GLYPH_CHAR.test(ch)) continue
    const cp = ch.codePointAt(0)
    if (cp === undefined || isExtraNonVisible(cp)) continue
    return true
  }
  return false
}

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

function isValidPosture(v: unknown): v is SeriousEventPosture {
  if (v === null || typeof v !== 'object' || Array.isArray(v)) return false
  const o = v as Record<string, unknown>
  if (
    typeof o.active !== 'boolean'
    || typeof o.campus_wide_active !== 'boolean'
    || typeof o.automation_suspended !== 'boolean'
    || !Array.isArray(o.episodes)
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
    const body = await r.json().catch(() => null)
    const detail = typeof body?.detail === 'string'
      ? body.detail
      : body?.detail !== null
        && typeof body?.detail === 'object'
        && !Array.isArray(body.detail)
        && typeof (body.detail as { message?: unknown }).message === 'string'
        ? (body.detail as { message: string }).message
        : null
    throw new Error(detail || `${fallback} (${r.status})`)
  }
  const next: unknown = await r.json().catch(() => null)
  if (!isValidPosture(next)) {
    return null
  }
  return next
}

const CONFIRM = (label: string) => `Confirm: ${label.replace(/^Hold to /, '')}`

type HoldNamed = { act: string; name: string }

function HoldToSign(
  { ready, label, small, weight, named, onCommit }:
  {
    ready: boolean
    label: string
    small: string
    weight: string
    named?: HoldNamed
    onCommit: () => Promise<boolean>
  },
) {
  const weightId = useId()
  const [holding, setHolding] = useState(false)
  const [confirming, setConfirming] = useState(false)
  const [sending, setSending] = useState(false)
  const confirmingRef = useRef(false)
  const inFlight = useRef(false)
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const holdSource = useRef<'pointer' | 'key' | null>(null)
  const held = useRef(false)
  const readyRef = useRef(ready)
  readyRef.current = ready
  const control = useRef<HTMLButtonElement | null>(null)
  const stepRef = useRef<HTMLDivElement | null>(null)
  const returnFocus = useRef(false)

  const stop = useCallback(() => {
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    holdSource.current = null
    setHolding(false)
  }, [])
  useEffect(() => stop, [stop])
  useEffect(() => { if (!ready) stop() }, [ready, stop])
  useEffect(() => { if (confirming) stepRef.current?.focus() }, [confirming])
  useEffect(() => {
    if (!sending && !ready) returnFocus.current = false
  }, [sending, ready])
  useEffect(() => {
    if (!returnFocus.current || confirming || !ready) return
    returnFocus.current = false
    const at = document.activeElement
    if (at && at !== document.body && at !== control.current) return
    control.current?.focus()
  }, [ready, confirming])

  async function send(): Promise<boolean> {
    if (inFlight.current) return false
    inFlight.current = true
    setSending(true)
    try {
      return await onCommit()
    } finally {
      inFlight.current = false
      setSending(false)
    }
  }

  const commit = () => {
    const source = holdSource.current
    stop()
    if (!readyRef.current) return
    if (source === 'pointer') held.current = true
    void send()
  }

  function start(source: 'pointer' | 'key') {
    if (!ready || inFlight.current || timer.current !== null) return
    if (source === 'pointer') held.current = false
    holdSource.current = source
    setHolding(true)
    timer.current = setTimeout(commit, HOLD_MS)
  }

  function openStep() {
    if (!ready || confirming || inFlight.current) return
    confirmingRef.current = true
    setConfirming(true)
  }

  function close(dismissed: boolean) {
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
  }

  async function confirm() {
    if (!ready || inFlight.current) return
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

  return (
    <div className="actrow">
      <button
        type="button"
        ref={control}
        id={named?.act}
        className={`fill signhold${holding ? ' holding' : ''}`}
        disabled={!ready}
        aria-labelledby={named ? `${named.name} ${named.act}` : undefined}
        aria-describedby={weightId}
        onPointerDown={() => start('pointer')}
        onPointerUp={stop}
        onPointerLeave={stop}
        onPointerCancel={stop}
        onClick={() => {
          if (held.current) { held.current = false; return }
          openStep()
        }}
        onKeyDown={(ev) => {
          if (ev.key === 'Enter') {
            ev.preventDefault()
            if (!ev.repeat) openStep()
          }
          if (ev.key === ' ' && !ev.repeat) { ev.preventDefault(); start('key') }
        }}
        onKeyUp={(ev) => { if (ev.key === ' ') stop() }}
        onBlur={stop}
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
          tabIndex={-1}
          ref={stepRef}
          className="confirmstep"
          onKeyDown={(ev) => {
            if (ev.key === 'Escape') { ev.preventDefault(); close(true) }
          }}
          onBlur={(ev) => {
            const next = ev.relatedTarget as Node | null
            if (!next) {
              if (inFlight.current && ev.target instanceof HTMLButtonElement && ev.target.disabled) {
                return
              }
              close(false)
              return
            }
            if (!stepRef.current?.contains(next)) close(false)
          }}
        >
          <small>{small}</small>{' '}
          <button
            type="button"
            id={confirmId}
            aria-labelledby={named && confirmId ? `${named.name} ${confirmId}` : undefined}
            disabled={sending}
            onClick={() => { void confirm() }}
          >
            {CONFIRM(label)}
          </button>{' '}
          <button type="button" onClick={() => { close(true) }}>Cancel</button>
        </div>
      )}
    </div>
  )
}

function ActivateForm(
  { seat, route, sending, once, setRefused, onUpdated, onSettled, onClose }:
  {
    seat: Seat
    route: string
    sending: boolean
    once: (send: () => Promise<void>) => Promise<void>
    setRefused: (message: string | null, authAtEpoch?: number) => void
    onUpdated: (next: SeriousEventPosture | null) => void
    onSettled: () => void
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

  const ttlRaw = decodeTtlDraft(ttlDraft)
  const rProblem = reasonProblem(reason)
  const ttl = parseTtlMinutes(ttlRaw)
  const zone = parseScopeZone(zoneRaw)
  const ready = hasVisibleCharacter(reason) && rProblem === null
    && ttl !== null && zone.ok && !sending

  async function submit(): Promise<boolean> {
    if (ttl === null || !zone.ok) return false
    let accepted = false
    await once(async () => {
      setRefused(null)
      let res: Response | null = null
      try {
        const next = await postSeriousEvent(
          route,
          { reason, ttl_minutes: ttl, scope_zone: zone.value },
          'serious-event activation was refused',
          answer,
          (r) => { res = r },
        )
        accepted = true
        if (mounted.current) {
          onClose()
          onUpdated(next)
        } else {
          onSettled()
        }
      } catch (err) {
        setRefused((err as Error).message, authEpochOf(res))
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
          setTtlDraft(encodeTtlDraft(e.target.value))
        }}
      />
      {ttl === null && (
        <p className="sehint" id={ttlErrId}>
          Whole minutes from {MIN_TTL_MINUTES} to {MAX_TTL_MINUTES}.
        </p>
      )}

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
        onChange={(e) => { setRefused(null); setZoneRaw(e.target.value) }}
      />
      {!zone.ok && (
        <p className="sehint" id={zoneErrId}>
          1 to 64 printable ASCII characters without spaces, or blank for campus-wide.
        </p>
      )}

      <HoldToSign
        ready={ready}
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
  { episode, episodeNameIds, seat, route, sending, once, setRefused, onUpdated, onSettled, onClose }:
  {
    episode: SeriousEventEpisode
    episodeNameIds: string
    seat: Seat
    route: string
    sending: boolean
    once: (send: () => Promise<void>) => Promise<void>
    setRefused: (message: string | null, authAtEpoch?: number) => void
    onUpdated: (next: SeriousEventPosture | null) => void
    onSettled: () => void
    onClose: () => void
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
  const mounted = useRef(true)

  useEffect(() => {
    mounted.current = true
    return () => { mounted.current = false }
  }, [])

  const ttlRaw = decodeTtlDraft(ttlDraft)
  const rProblem = reasonProblem(reason)
  const ttl = parseTtlMinutes(ttlRaw)
  const ready = hasVisibleCharacter(reason) && rProblem === null
    && ttl !== null && !sending

  async function submit(): Promise<boolean> {
    if (ttl === null) return false
    let accepted = false
    await once(async () => {
      setRefused(null)
      let res: Response | null = null
      try {
        const next = await postSeriousEvent(
          route,
          { reason, ttl_minutes: ttl },
          'serious-event renewal was refused',
          answer,
          (r) => { res = r },
        )
        accepted = true
        if (mounted.current) {
          onClose()
          onUpdated(next)
        } else {
          onSettled()
        }
      } catch (err) {
        setRefused((err as Error).message, authEpochOf(res))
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
  { episode, episodeNameIds, seat, route, sending, once, setRefused, onUpdated, onSettled, onClose }:
  {
    episode: SeriousEventEpisode
    episodeNameIds: string
    seat: Seat
    route: string
    sending: boolean
    once: (send: () => Promise<void>) => Promise<void>
    setRefused: (message: string | null, authAtEpoch?: number) => void
    onUpdated: (next: SeriousEventPosture | null) => void
    onSettled: () => void
    onClose: () => void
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
  const mounted = useRef(true)

  useEffect(() => {
    mounted.current = true
    return () => { mounted.current = false }
  }, [])

  const rProblem = reasonProblem(reason)
  const ready = hasVisibleCharacter(reason) && rProblem === null && !sending

  async function submit(): Promise<boolean> {
    let accepted = false
    await once(async () => {
      setRefused(null)
      let res: Response | null = null
      try {
        const next = await postSeriousEvent(
          route,
          { reason },
          'serious-event stand-down was refused',
          answer,
          (r) => { res = r },
        )
        accepted = true
        if (mounted.current) {
          onClose()
          onUpdated(next)
        } else {
          onSettled()
        }
      } catch (err) {
        setRefused((err as Error).message, authEpochOf(res))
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
          setReason(e.target.value)
        }}
        onBlur={() => setReasonTouched(true)}
      />
      {reasonTouched && rProblem !== null && (
        <p className="sehint" id={reasonErrId}>{rProblem}</p>
      )}

      <HoldToSign
        ready={ready}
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
  { episode, seat, canAct, now, onUpdated, onSettled }:
  {
    episode: SeriousEventEpisode
    seat: Seat | null
    canAct: boolean
    now: () => Date
    onUpdated: (next: SeriousEventPosture | null) => void
    onSettled: () => void
  },
) {
  const [panel, setPanel] = useState<'none' | 'renew' | 'stand-down'>('none')
  const left = remainingMinutes(episode.expires_at, now)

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

  return (
    <div className="seep">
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
            id={renewToggleId}
            className="ghost freezecover"
            disabled={episodeBusy}
            aria-labelledby={`${episodeNameIds} ${renewToggleId}`}
            onClick={() => setPanel((p) => (p === 'renew' ? 'none' : 'renew'))}
          >
            Renew
          </button>
          <button
            type="button"
            id={standDownToggleId}
            className="ghost freezecover"
            disabled={episodeBusy}
            aria-labelledby={`${episodeNameIds} ${standDownToggleId}`}
            onClick={() => setPanel((p) => (p === 'stand-down' ? 'none' : 'stand-down'))}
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
          setRefused={setRenewRefused}
          onUpdated={onUpdated}
          onSettled={onSettled}
          onClose={() => setPanel('none')}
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
          setRefused={setStandDownRefused}
          onUpdated={onUpdated}
          onSettled={onSettled}
          onClose={() => setPanel('none')}
        />
      )}
      {renewRefused && <p className="refused" role="status">{renewRefused}</p>}
      {standDownRefused && <p className="refused" role="status">{standDownRefused}</p>}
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
  const [activating, setActivating] = useState(false)
  const read = useConsoleRead()
  const [acted, markActed] = useActed('serious-event')
  const activateRoute = '/api/console/send-posture/serious-event/activate'
  const [activateSending, onceActivate] = useInFlight(activateRoute)
  const [activateRefused, setActivateRefused] = useRefusal(activateRoute)

  const handleUpdated = useCallback((next: SeriousEventPosture | null) => {
    setActivateRefused(null)
    if (next !== null) {
      setPosture(next)
      setUnread(false)
    } else {
      setPosture(null)
      setUnread(false)
      markActed()
    }
  }, [markActed, setActivateRefused])

  useEffect(() => {
    if (!reading) return
    let live = true
    read('/api/console/send-posture/serious-event')
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(r.statusText))))
      .then((data: unknown) => {
        if (!live) return
        if (isValidPosture(data)) {
          setPosture(data)
          setUnread(false)
        } else {
          setPosture(null)
          setUnread(true)
        }
      })
      .catch(() => {
        if (!live) return
        setPosture(null)
        setUnread(true)
      })
    return () => { live = false }
  }, [reading, read, acted])

  if (!reading) return null

  return (
    <div className="sebox">
      {unread && (
        <div className="kv">
          <span className="k">Serious-event mode</span>
          <span className="v warn">could not read</span>
        </div>
      )}

      {posture && (
        <>
          <div className="kv">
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

          {posture.episodes.map((ep) => (
            <EpisodeItem
              key={ep.mode_id}
              episode={ep}
              seat={seat}
              canAct={seat !== null}
              now={now}
              onUpdated={handleUpdated}
              onSettled={markActed}
            />
          ))}

          {seat === null && (
            <p className="unsigned">
              Asking is free; acting signs your name. Sign in to change
              serious-event mode.
            </p>
          )}
          {seat !== null && !activating && (
            <button
              type="button"
              className="ghost freezecover"
              disabled={activateSending}
              onClick={() => setActivating(true)}
            >
              Activate serious-event mode
            </button>
          )}
          {seat !== null && activating && (
            <ActivateForm
              seat={seat}
              route={activateRoute}
              sending={activateSending}
              once={onceActivate}
              setRefused={setActivateRefused}
              onUpdated={handleUpdated}
              onSettled={markActed}
              onClose={() => setActivating(false)}
            />
          )}
        </>
      )}
      {activateRefused && <p className="refused" role="status">{activateRefused}</p>}
    </div>
  )
}
