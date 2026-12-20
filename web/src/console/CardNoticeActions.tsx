import { useCallback, useEffect, useId, useRef, useState } from 'react'

import type { CardNotice } from './CaseRoom'
import type { LedgerEntry } from './Ledger'
import { hasVisibleCharacter } from './reason'
import {
  authEpochOf, tagAuthError, useAct, useActed, useConsoleRead, useDraft,
  useInFlight, useRefusal,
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

const DRAFT_MARK = 'DRAFT, not locked'
const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i
const MEMBER_REF_RE = /^[!-~]{1,64}$/
const TZ_AWARE_ISO_RE = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2}(?:\.\d{1,6})?)?(?:Z|[+-]\d{2}:\d{2})$/i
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
  acted: number
  notices: ReadOutcome<CardNotice[]>
  ledger: ReadOutcome<LedgerEntry[]>
  cardBase: string | null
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

function parseHarmedRefs(raw: string): { refs: string[]; invalid: string[] } {
  const parts = raw
    .split(/[\s,]+/)
    .map((part) => part.trim())
    .filter((part) => part.length > 0)
  const invalid = parts.filter((part) => !MEMBER_REF_RE.test(part))
  return { refs: parts, invalid }
}

function isTzAwareIso(raw: string): boolean {
  const trimmed = raw.trim()
  return TZ_AWARE_ISO_RE.test(trimmed) && Number.isFinite(Date.parse(trimmed))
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

async function postAction(
  url: string,
  payload: Record<string, unknown>,
  fallback: string,
  answer: (r: Response) => Response,
): Promise<Record<string, unknown> | null> {
  const r = answer(await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  }))
  if (!r.ok) {
    try {
      await throwRefusal(r, fallback)
    } catch (err) {
      const next = new Error(
        visibleOrFallback((err as Error).message, `${fallback} (${r.status})`),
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
  const held = useRef(false)
  const readyRef = useRef(ready)
  readyRef.current = ready
  const onCommitRef = useRef(onCommit)
  onCommitRef.current = onCommit
  const lastDraft = useRef(draftKey)
  const control = useRef<HTMLButtonElement | null>(null)
  const stepRef = useRef<HTMLDivElement | null>(null)
  const returnFocus = useRef(false)

  const stop = useCallback(() => {
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    holdSource.current = null
    setHolding(false)
  }, [])

  const cancelHold = useCallback(() => {
    held.current = false
    stop()
  }, [stop])

  useEffect(() => cancelHold, [cancelHold])
  useEffect(() => {
    if (!ready) {
      cancelHold()
      if (!inFlight.current && !sendingRef.current) {
        confirmingRef.current = false
        setConfirming(false)
      }
    }
  }, [ready, cancelHold])
  useEffect(() => {
    if (busy) stop()
  }, [busy, stop])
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
    stop()
    if (!readyRef.current || inFlight.current || sendingRef.current) return
    if (source === 'pointer') held.current = true
    void send()
  }

  function start(source: 'pointer' | 'key') {
    if (!readyRef.current || inFlight.current || sendingRef.current || timer.current !== null) {
      return
    }
    held.current = false
    holdSource.current = source
    setHolding(true)
    timer.current = setTimeout(commit, HOLD_MS)
  }

  function openStep() {
    if (!ready || confirming || inFlight.current || busy) return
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
          start('pointer')
        }}
        onPointerUp={stop}
        onPointerLeave={cancelHold}
        onPointerCancel={cancelHold}
        onContextMenu={cancelHold}
        onClick={() => {
          if (held.current) { held.current = false; return }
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
            start('key')
          }
        }}
        onKeyUp={(ev) => { if (ev.key === ' ') stop() }}
        onBlur={cancelHold}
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

// ── Control 1: Withdraw approved notice ─────────────────────────────────────

function WithdrawNoticeAct({
  notice,
  seat,
  onActed,
  onClearStatus,
}: {
  notice: CardNotice
  seat: Seat
  onActed: (message: string) => void
  onClearStatus: () => void
}) {
  const url = `/api/console/notices/${encodeURIComponent(notice.notice_id)}/withdraw`
  const [reason, setReason] = useDraft(`cna:withdraw:${notice.notice_id}`)
  const answer = useAct(setReason)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)
  const ready = hasVisibleCharacter(reason) && !sending

  const inputId = `cna-withdraw-reason-${notice.notice_id}`
  const whoId = `cna-withdraw-who-${notice.notice_id}`

  async function commit(): Promise<boolean> {
    let accepted = false
    await once(async () => {
      setRefused(null)
      onClearStatus()
      try {
        await postAction(url, { reason }, 'the withdrawal was refused', answer)
        accepted = true
        onActed(`Notice withdrawn (${notice.notice_id}) by ${signerName(seat)}.`)
      } catch (err) {
        setRefused((err as Error).message, authEpochOf(err))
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
        <label className="reasonlabel" htmlFor={inputId}>
          Why this approved notice is withdrawn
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
          draftKey={`withdraw:${notice.notice_id}`}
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
  onClearStatus,
}: {
  notice: CardNotice
  seat: Seat
  onActed: (message: string) => void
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
  const whoId = `cna-inst-who-${notice.notice_id}`

  async function saveLine(): Promise<boolean> {
    let accepted = false
    await once(async () => {
      setRefused(null)
      onClearStatus()
      try {
        const res = await postAction(
          url,
          { line },
          'the instruction update was refused',
          answer,
        )
        accepted = true
        const typedBy = res && typeof res.typed_by === 'string' ? res.typed_by : signerName(seat)
        onActed(`Instruction line saved for ${notice.notice_id} by ${typedBy}.`)
      } catch (err) {
        setRefused((err as Error).message, authEpochOf(err))
      }
    })
    return accepted
  }

  async function clearLine(): Promise<boolean> {
    let accepted = false
    await once(async () => {
      setRefused(null)
      onClearStatus()
      try {
        const res = await postAction(
          url,
          { line: null },
          'clearing the instruction was refused',
          answer,
        )
        accepted = true
        const typedBy = res && typeof res.typed_by === 'string' ? res.typed_by : signerName(seat)
        onActed(`Instruction line cleared for ${notice.notice_id} by ${typedBy}.`)
      } catch (err) {
        setRefused((err as Error).message, authEpochOf(err))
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
        <label className="reasonlabel" htmlFor={inputId}>
          Operator instruction line (editable before approval)
        </label>
        <input
          id={inputId}
          className="reasonin"
          value={line}
          disabled={sending}
          onChange={(ev) => {
            setRefused(null)
            onClearStatus()
            setLine(ev.target.value)
          }}
        />
        <HoldToSign
          ready={saveReady}
          sending={sending}
          draftKey={`inst-save:${notice.notice_id}`}
          label="Hold to save instruction"
          small={`typed by ${signerName(seat)} · editable until signed`}
          weight="Writes this operator-typed instruction line into the notice draft before approval."
          named={{ act: `cna-inst-save-${notice.notice_id}`, name: whoId }}
          onCommit={saveLine}
        />
        <HoldToSign
          ready={clearReady}
          sending={sending}
          draftKey={`inst-clear:${notice.notice_id}`}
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
  ledgerUnavailable,
  seat,
  onActed,
  onCorrectionEventId,
  onClearStatus,
}: {
  cardId: string
  notices: CardNotice[]
  entries: LedgerEntry[]
  ledgerUnavailable: boolean
  seat: Seat
  onActed: (message: string) => void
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
  const ready = hasVisibleCharacter(reason) && validEventId && validNoticeId && validHarmed && !sending

  const selectEventId = `cna-corr-event-select-${cardId}`
  const inputEventId = `cna-corr-event-input-${cardId}`
  const selectNoticeId = `cna-corr-notice-select-${cardId}`
  const inputHarmedId = `cna-corr-harmed-${cardId}`
  const inputReasonId = `cna-corr-reason-${cardId}`
  const selectedLedgerMatch = entries.some((e) => e.event_id === trimmedEventId) ? trimmedEventId : ''
  const selectedNoticeMatch = notices.some((n) => n.notice_id === trimmedNoticeId) ? trimmedNoticeId : ''

  async function commit(): Promise<boolean> {
    let accepted = false
    await once(async () => {
      setRefused(null)
      onClearStatus()
      try {
        const res = await postAction(
          url,
          {
            reason,
            corrects_event_id: trimmedEventId,
            corrects_notice_id: trimmedNoticeId.length > 0 ? trimmedNoticeId : null,
            harmed_recipients: parsedHarmed.refs,
          },
          'the correction was refused',
          answer,
        )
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
        setRefused((err as Error).message, authEpochOf(err))
      }
    })
    return accepted
  }

  return (
    <div className="escact">
      {ledgerUnavailable && (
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
        onChange={(ev) => {
          setRefused(null)
          onClearStatus()
          setCorrectsEventId(ev.target.value)
        }}
      />
      {trimmedEventId.length > 0 && !validEventId && (
        <p className="sehint">Enter a valid UUID for the event being corrected.</p>
      )}

      <label className="reasonlabel" htmlFor={selectNoticeId}>
        Corrected notice (optional)
      </label>
      <select
        id={selectNoticeId}
        className="reasonin"
        value={selectedNoticeMatch}
        disabled={sending}
        onChange={(ev) => {
          setRefused(null)
          onClearStatus()
          setCorrectsNoticeId(ev.target.value)
        }}
      >
        <option value="">None (no specific notice)</option>
        {notices.map((n) => (
          <option key={n.notice_id} value={n.notice_id}>
            {`${n.notice_id} · ${n.state}`}
          </option>
        ))}
      </select>

      <label className="reasonlabel" htmlFor={inputHarmedId}>
        Harmed recipient refs (optional, comma- or space-separated member refs)
      </label>
      <input
        id={inputHarmedId}
        className="reasonin"
        value={harmedRaw}
        disabled={sending}
        onChange={(ev) => {
          setRefused(null)
          onClearStatus()
          setHarmedRaw(ev.target.value)
        }}
      />
      {!validHarmed && (
        <p className="sehint">
          Each harmed recipient ref must be 1–64 printable ASCII characters with no spaces.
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
        draftKey={`corr:${cardId}`}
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
  handoffEventId,
  seat,
  onActed,
  onClearStatus,
}: {
  cardId: string
  correctionEntries: LedgerEntry[]
  handoffEventId: string | null
  seat: Seat
  onActed: (message: string) => void
  onClearStatus: () => void
}) {
  const url = `/api/console/cards/${encodeURIComponent(cardId)}/confessions`
  const [correctionEventId, setCorrectionEventId] = useDraft(`cna:conf-event:${cardId}`)
  const [expiry, setExpiry] = useDraft(`cna:conf-expiry:${cardId}`)
  const answer = useAct(setCorrectionEventId, setExpiry)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)
  const lastHandoffRef = useRef<string | null>(null)

  useEffect(() => {
    if (handoffEventId && handoffEventId !== lastHandoffRef.current) {
      lastHandoffRef.current = handoffEventId
      setRefused(null)
      setCorrectionEventId(handoffEventId)
    }
  }, [handoffEventId, setCorrectionEventId, setRefused])

  const trimmedEventId = correctionEventId.trim()
  const trimmedExpiry = expiry.trim()
  const validEventId = UUID_RE.test(trimmedEventId)
  const validExpiry = isTzAwareIso(trimmedExpiry)
  const ready = validEventId && validExpiry && !sending

  const selectId = `cna-conf-select-${cardId}`
  const eventInputId = `cna-conf-event-${cardId}`
  const expiryInputId = `cna-conf-expiry-${cardId}`
  const selectedMatch = correctionEntries.some((e) => e.event_id === trimmedEventId)
    ? trimmedEventId
    : ''

  async function commit(): Promise<boolean> {
    let accepted = false
    await once(async () => {
      setRefused(null)
      onClearStatus()
      try {
        const res = await postAction(
          url,
          {
            correction_event_id: trimmedEventId,
            expiry: trimmedExpiry,
          },
          'authorizing the confession was refused',
          answer,
        )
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
        setRefused((err as Error).message, authEpochOf(err))
      }
    })
    return accepted
  }

  return (
    <div className="escact">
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
        onChange={(ev) => {
          setRefused(null)
          onClearStatus()
          setCorrectionEventId(ev.target.value)
        }}
      />
      {trimmedEventId.length > 0 && !validEventId && (
        <p className="sehint">Enter a valid UUID for the folded correction event.</p>
      )}

      <label className="reasonlabel" htmlFor={expiryInputId}>
        Confession expiry (ISO-8601 with timezone offset, e.g. 2026-12-22T18:00:00Z)
      </label>
      <input
        id={expiryInputId}
        className="reasonin"
        value={expiry}
        disabled={sending}
        onChange={(ev) => {
          setRefused(null)
          onClearStatus()
          setExpiry(ev.target.value)
        }}
      />
      {trimmedExpiry.length > 0 && !validExpiry && (
        <p className="sehint">
          Confession expiry must be an ISO-8601 timestamp with an explicit timezone offset (Z or ±HH:MM).
        </p>
      )}

      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={`conf:${cardId}`}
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
  onClearStatus,
}: {
  cardId: string
  cardBase: string | null
  seat: Seat
  onActed: (message: string) => void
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
      try {
        const res = await postAction(url, { reason }, 'reopening the card was refused', answer)
        accepted = true
        const prior = res && typeof res.prior_terminal === 'string'
          ? res.prior_terminal
          : cardBase || 'terminal'
        const reopenedBy = res && typeof res.reopened_by === 'string'
          ? res.reopened_by
          : signerName(seat)
        onActed(`Card reopened for correction from ${prior} by ${reopenedBy}.`)
      } catch (err) {
        setRefused((err as Error).message, authEpochOf(err))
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
        draftKey={`reopen:${cardId}`}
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
  const [snapshot, setSnapshot] = useState<CardActionSnapshot | null>(null)
  const [statusNotice, setStatusNotice] = useState<string | null>(null)
  const [handoffEventId, setHandoffEventId] = useState<string | null>(null)
  const [acted, markActed] = useActed(`card-actions:${cardId}`)
  const [, markCaseRoomActed] = useActed(`caseroom:${cardId}`)
  const [, markHoldsActed] = useActed(`holds:${cardId}`)
  const read = useConsoleRead()
  const reqSeq = useRef(0)
  const unmounted = useRef(false)
  const seatHandle = seat ? seat.handle : null
  const activeContextRef = useRef({ cardId, seatHandle })
  activeContextRef.current = { cardId, seatHandle }

  useEffect(() => {
    unmounted.current = false
    return () => {
      unmounted.current = true
      reqSeq.current += 1
    }
  }, [])

  useEffect(() => {
    setSnapshot(null)
    setStatusNotice(null)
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
        setSnapshot({ cardId, seatHandle, acted, notices, ledger, cardBase })
      },
    )

    return () => {
      if (reqSeq.current === seq) reqSeq.current += 1
    }
  }, [open, cardId, seatHandle, acted, read])

  const clearStatus = useCallback(() => {
    setStatusNotice(null)
  }, [])

  const handleActed = useCallback((message: string) => {
    if (
      !unmounted.current
      && activeContextRef.current.cardId === cardId
      && activeContextRef.current.seatHandle === seatHandle
    ) {
      setStatusNotice(message)
    }
    markActed()
    markCaseRoomActed()
    markHoldsActed()
  }, [cardId, seatHandle, markActed, markCaseRoomActed, markHoldsActed])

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

  const handleRefresh = useCallback(() => {
    setStatusNotice(null)
    setSnapshot(null)
    markActed()
  }, [markActed])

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

    const current = snapshot !== null
      && snapshot.cardId === cardId
      && snapshot.seatHandle === seatHandle
      ? snapshot
      : null

    if (current === null) return null

    if (current.notices.kind === 'forbidden' || current.ledger.kind === 'forbidden') {
      const msg = current.notices.kind === 'forbidden'
        ? current.notices.message
        : current.ledger.kind === 'forbidden'
          ? current.ledger.message
          : 'This seat is not authorized to read card actions.'
      return <p className="escrefused" role="status">{msg}</p>
    }

    if (current.notices.kind === 'not_found' && current.ledger.kind === 'not_found') {
      return <p className="escrefused" role="status">{current.ledger.message}</p>
    }

    if (current.notices.kind !== 'ok' && current.ledger.kind !== 'ok') {
      const msg = current.notices.kind === 'failed'
        ? current.notices.message
        : current.ledger.kind === 'failed'
          ? current.ledger.message
          : 'Card actions are unavailable from this seat.'
      return (
        <>
          <p className="escrefused" role="status">{msg}</p>
          <div className="actrow">
            <button type="button" className="quiet" onClick={handleRefresh}>
              Refresh
            </button>
          </div>
        </>
      )
    }

    const notices = current.notices.kind === 'ok' ? current.notices.data : []
    const entries = current.ledger.kind === 'ok' ? current.ledger.data : []
    const approvedNotices = notices.filter((n) => n.state === 'approved')
    const editableNotices = notices.filter((n) => EDITABLE_NOTICE_STATES.has(n.state))
    const correctionEntries = entries.filter((e) => e.literal === 'correction.issued')
    const showReopenForm = current.cardBase === null || REOPENABLE_STATES.has(current.cardBase)

    return (
      <>
        <p className="exportnote">{DRAFT_MARK}</p>
        {statusNotice && (
          <p className="esccalm" role="status" aria-live="polite">{statusNotice}</p>
        )}

        <section className="card esccard" aria-label="Withdraw approved notice">
          <div className="escwhat">Withdraw approved notice</div>
          {approvedNotices.length === 0 ? (
            <p className="esccalm">No approved notices on this card to withdraw.</p>
          ) : (
            approvedNotices.map((n) => (
              <WithdrawNoticeAct
                key={n.notice_id}
                notice={n}
                seat={seat}
                onActed={handleActed}
                onClearStatus={clearStatus}
              />
            ))
          )}
        </section>

        <section className="card esccard" aria-label="Draft instruction line">
          <div className="escwhat">Draft instruction line</div>
          {editableNotices.length === 0 ? (
            <p className="esccalm">No draft or pending-approval notices on this card.</p>
          ) : (
            editableNotices.map((n) => (
              <NoticeInstructionAct
                key={n.notice_id}
                notice={n}
                seat={seat}
                onActed={handleActed}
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
            ledgerUnavailable={current.ledger.kind !== 'ok'}
            seat={seat}
            onActed={handleActed}
            onCorrectionEventId={handleCorrectionEventId}
            onClearStatus={clearStatus}
          />
        </section>

        <section className="card esccard" aria-label="Open confession notice">
          <div className="escwhat">Open confession notice</div>
          <OpenConfessionAct
            cardId={cardId}
            correctionEntries={correctionEntries}
            handoffEventId={handoffEventId}
            seat={seat}
            onActed={handleConfessionActed}
            onClearStatus={clearStatus}
          />
        </section>

        <section className="card esccard" aria-label="Reopen terminal card">
          <div className="escwhat">Reopen terminal card</div>
          {showReopenForm ? (
            <ReopenCardAct
              cardId={cardId}
              cardBase={current.cardBase}
              seat={seat}
              onActed={handleActed}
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

  if (collapsed) {
    return (
      <section className="holds" aria-label="Card and notice actions">
        <details
          className="card esccard"
          open={open}
          onToggle={(ev) => { setOpen(ev.currentTarget.open) }}
        >
          <summary>Card and notice actions</summary>
          {open && renderBody()}
        </details>
      </section>
    )
  }

  return (
    <section className="holds" aria-label="Card and notice actions">
      {renderBody()}
    </section>
  )
}
