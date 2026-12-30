import { useCallback, useContext, useEffect, useId, useRef, useState } from 'react'

import {
  HOLD_MS,
  SHIFT_TOLERANCE_PX,
  createHoldToSignStore,
  useHoldToSignCeremony,
  type HoldToSignStore,
} from './holdToSign'
import {
  authEpochOf, Drafts, tagAuthError, useAct, useActed, useConsoleRead, useDraft,
  useInFlight, useRefusal, type DraftStore,
} from './session'
import { hasGenuinelyVisibleGlyph, visibleOrFallback } from './visibleText'

// Wave N (issue 3748 Group 2) — Quiet Cockpit PG-1 On-Call Roster & Live
// Manual-Required Controls.
//
// Mirrors `packages/spine/api/oncall_roster.py`:
//   * `GET /api/console/oncall/roster` — reads the current insert-only roster
//     revision (`{ revision, primary, backup }`), showing seat refs and
//     two-character endpoint tails only (never full numbers).
//   * `PUT /api/console/oncall/roster` — writes a new revision with a primary
//     seat and dialable fictional SMS endpoint, and optionally a distinct
//     backup pair (all-or-none, `extra="forbid"`, no `reason` field).
//   * `GET /api/console/pages/manual-required` — live unanswered pages whose
//     manual path is due (including expired backup windows before a worker
//     beat stamps `manual_required_at`), paired with
//     `POST /api/console/pages/{page_id}/manual-fallback`.
//
// Routine operator labels under Founder Ruling F5 (`DRAFT, not locked`).
// Every committing act delegates its ceremony to the shared `holdToSign.ts`
// module (`HOLD_MS = 900`, `data-safety-motion` ink ring, issue 961 accessible
// confirm step, issue 3095 draft-change cancellation, remount-persistent
// `HoldToSignStore`, `useInFlight` single-flight locking, and issue 1090
// multi-row accessible naming).

export { HOLD_MS, SHIFT_TOLERANCE_PX }

const SEAT_REF_RE = /^[!-~]{1,64}$/
const DIALLING_URI_RE = /\b(?:tel|sms|mailto|callto):/i
const EMAIL_RE = /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/
const DIALABLE_FICTIONAL_RE = /^\+1[2-9]\d{2}55501\d\d$/
const MAX_REF_DIGITS = 4

export type Seat = {
  handle: string
  display_name?: string
}

export type RosterSeat = {
  seat_ref: string
  endpoint_tail: string
}

export type OnCallRosterData = {
  revision: number | null
  primary: RosterSeat | null
  backup: RosterSeat | null
}

export type ManualRequiredPage = {
  page_id: string
  subject_kind: string
  escalated_at: string
  manual_required_at: string
  cascade: string
}

export type ManualRequiredListing = {
  pages: ManualRequiredPage[]
  prompt: string
}

type ManualOutcome = '' | 'attempted' | 'reached' | 'unreachable'

type RosterReadState =
  | { kind: 'ok'; data: OnCallRosterData }
  | { kind: 'forbidden'; message: string }
  | { kind: 'failed' }

type ManualReadState =
  | { kind: 'ok'; data: ManualRequiredListing }
  | { kind: 'forbidden'; message: string }
  | { kind: 'failed' }

type HoldNamed = {
  act: string
  name: string
  description?: string
}

const CONFIRM = (label: string) => `Confirm: ${label.replace(/^Hold to /, '')}`

const MANUAL_STALE_REFUSAL_KEY = 'oncall-manual:stale-refusal'

type PanelRefusal = {
  seat: string
  pageId: string
  message: string
}

function serializePanelRefusal(v: PanelRefusal): string {
  return JSON.stringify(v)
}

function parsePanelRefusal(raw: string | null): PanelRefusal | null {
  if (!raw) return null
  try {
    const parsed: unknown = JSON.parse(raw)
    if (!isPlainObject(parsed)) return null
    if (
      typeof parsed.seat !== 'string'
      || !safeId(parsed.pageId)
      || typeof parsed.message !== 'string'
      || !hasGenuinelyVisibleGlyph(parsed.message)
    ) {
      return null
    }
    return {
      seat: parsed.seat,
      pageId: parsed.pageId,
      message: parsed.message,
    }
  } catch {
    return null
  }
}

const errorHttpStatus = new WeakMap<Error, number>()

function httpStatusOf(err: unknown): number | undefined {
  return err instanceof Error ? errorHttpStatus.get(err) : undefined
}

function signerName(seat: Seat): string {
  return seat.display_name || seat.handle
}

function isPlainObject(v: unknown): v is Record<string, unknown> {
  return v !== null && typeof v === 'object' && !Array.isArray(v)
}

function isIsoDate(v: unknown): v is string {
  return typeof v === 'string' && v.length > 0 && !Number.isNaN(Date.parse(v))
}

function safeId(v: unknown): v is string {
  if (typeof v !== 'string') return false
  const trimmed = v.trim()
  return trimmed.length > 0
    && trimmed !== '.'
    && trimmed !== '..'
    && !/\s/.test(v)
    && hasGenuinelyVisibleGlyph(v)
}

function isValidRosterSeat(v: unknown): v is RosterSeat {
  if (!isPlainObject(v)) return false
  return typeof v.seat_ref === 'string'
    && v.seat_ref.length > 0
    && hasGenuinelyVisibleGlyph(v.seat_ref)
    && typeof v.endpoint_tail === 'string'
    && v.endpoint_tail.length >= 1
    && v.endpoint_tail.length <= 4
    && hasGenuinelyVisibleGlyph(v.endpoint_tail)
}

function isValidRoster(v: unknown): v is OnCallRosterData {
  if (!isPlainObject(v)) return false
  if (
    !Object.hasOwn(v, 'revision')
    || !Object.hasOwn(v, 'primary')
    || !Object.hasOwn(v, 'backup')
  ) {
    return false
  }
  if (v.revision === null) {
    return v.primary === null && v.backup === null
  }
  if (typeof v.revision !== 'number' || !Number.isInteger(v.revision) || v.revision < 1) {
    return false
  }
  if (!isValidRosterSeat(v.primary)) return false
  if (v.backup !== null && !isValidRosterSeat(v.backup)) return false
  return true
}

function isValidManualPage(v: unknown): v is ManualRequiredPage {
  if (!isPlainObject(v)) return false
  return safeId(v.page_id)
    && typeof v.subject_kind === 'string'
    && hasGenuinelyVisibleGlyph(v.subject_kind)
    && isIsoDate(v.escalated_at)
    && isIsoDate(v.manual_required_at)
    && typeof v.cascade === 'string'
    && hasGenuinelyVisibleGlyph(v.cascade)
}

function isValidManualListing(v: unknown): v is ManualRequiredListing {
  if (!isPlainObject(v)) return false
  if (
    !Array.isArray(v.pages)
    || typeof v.prompt !== 'string'
    || !hasGenuinelyVisibleGlyph(v.prompt)
  ) {
    return false
  }
  const seenIds = new Set<string>()
  for (const item of v.pages) {
    if (!isValidManualPage(item)) return false
    if (seenIds.has(item.page_id)) return false
    seenIds.add(item.page_id)
  }
  return true
}

function hasRosterDraftOrSending(store: DraftStore | null): boolean {
  return Boolean(
    store && (
      store.get('oncall-roster:primary-ref')
      || store.get('oncall-roster:primary-endpoint')
      || store.get('oncall-roster:backup-ref')
      || store.get('oncall-roster:backup-endpoint')
      || store.sending('/api/console/oncall/roster')
      || store.refusal('/api/console/oncall/roster')
    ),
  )
}

function digitCount(text: string): number {
  let n = 0
  for (const ch of text) {
    if (ch >= '0' && ch <= '9') n += 1
  }
  return n
}

function seatRefProblem(raw: string): string | null {
  if (raw.length === 0) return 'Enter a seat ref (1 to 64 visible ASCII characters, no spaces).'
  if (!SEAT_REF_RE.test(raw)) {
    return 'A seat ref must be 1 to 64 visible ASCII characters with no spaces.'
  }
  if (EMAIL_RE.test(raw) || raw.includes('@') || DIALLING_URI_RE.test(raw)) {
    return 'A seat ref must name a seat, not an email address or dialling URI.'
  }
  if (digitCount(raw) > MAX_REF_DIGITS) {
    return 'A seat ref may hold at most four digits.'
  }
  return null
}

function endpointProblem(raw: string): string | null {
  if (raw.length === 0) {
    return 'Enter a dialable fictional SMS number (for example +12015550142).'
  }
  if (!DIALABLE_FICTIONAL_RE.test(raw)) {
    return 'Write +1, then an admitted 3-digit area code (such as 201), then 555, then 0100 to 0199, with no spaces or marks.'
  }
  return null
}

function age(iso: string, now: () => number): string {
  const opened = Date.parse(iso)
  if (Number.isNaN(opened)) return ''
  const mins = Math.max(0, Math.floor((now() - opened) / 60000))
  if (mins < 60) return `${mins}m`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}h`
  return `${Math.floor(hours / 24)}d`
}

function cascadeLabel(cascade: string): string {
  if (cascade === 'backup') return 'backup window expired'
  if (cascade === 'none_configured') return 'no backup configured'
  return cascade
}

async function throwOnCallRefusal(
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

async function readForbiddenMessage(
  r: Response,
  fallback: string,
): Promise<string> {
  const sentinel = '\u0000'
  try {
    await throwOnCallRefusal(r, sentinel)
  } catch (err) {
    const raw = err instanceof Error ? err.message : ''
    if (raw !== `${sentinel} (${r.status})` && hasGenuinelyVisibleGlyph(raw)) {
      return raw
    }
  }
  return fallback
}

async function parseRosterPutResponse(
  r: Response,
  fallback: string,
): Promise<OnCallRosterData | null> {
  if (!r.ok) {
    try {
      await throwOnCallRefusal(r, fallback)
    } catch (err) {
      const raw = err instanceof Error ? err.message : ''
      const next = new Error(visibleOrFallback(raw, `${fallback} (${r.status})`))
      errorHttpStatus.set(next, r.status)
      tagAuthError(next, r)
      throw next
    }
  }
  const parsed: unknown = await r.json().catch(() => null)
  return isValidRoster(parsed) ? parsed : null
}

async function assertManualFallbackOk(
  r: Response,
  fallback: string,
): Promise<void> {
  if (!r.ok) {
    try {
      await throwOnCallRefusal(r, fallback)
    } catch (err) {
      const raw = err instanceof Error ? err.message : ''
      const next = new Error(visibleOrFallback(raw, `${fallback} (${r.status})`))
      errorHttpStatus.set(next, r.status)
      tagAuthError(next, r)
      throw next
    }
  }
}

function HoldToSign({
  ready,
  sending,
  draftKey,
  seatEpoch,
  ceremonyKey,
  holdStore,
  label,
  small,
  weight,
  named,
  onCommit,
}: {
  ready: boolean
  sending: boolean
  draftKey: string
  seatEpoch: number
  ceremonyKey: string
  holdStore?: HoldToSignStore
  label: string
  small: string
  weight: string
  named?: HoldNamed
  onCommit: () => Promise<boolean>
}) {
  const weightId = useId()
  const ceremony = useHoldToSignCeremony({
    holdMs: HOLD_MS,
    ready,
    busy: sending,
    draftKey,
    seatEpoch,
    ceremonyKey,
    store: holdStore,
    onCommit,
    restoreFocusOnRefusal: true,
  })

  const confirmId = named ? `${named.act}-confirm` : undefined
  const described = named && named.description
    ? `${named.description} ${weightId}`
    : weightId

  return (
    <div className="actrow">
      <button
        type="button"
        id={named ? named.act : undefined}
        className={`fill signhold${ceremony.holding ? ' holding' : ''}`}
        aria-labelledby={named ? `${named.name} ${named.act}` : undefined}
        aria-describedby={described}
        {...ceremony.holdButtonProps}
      >
        {label}
        <small>{small}</small>
        <span className="holdring" data-safety-motion aria-hidden="true" />
      </button>
      <p className="wnote" id={weightId}>{weight}</p>
      {ceremony.confirming && (
        <div
          role="group"
          aria-label={named ? undefined : CONFIRM(label)}
          aria-labelledby={named && confirmId ? `${named.name} ${confirmId}` : undefined}
          aria-describedby={named && named.description ? named.description : weightId}
          className="confirmstep"
          {...ceremony.confirmStepProps}
        >
          <small>{small}</small>{' '}
          <button
            type="button"
            className="fill"
            id={confirmId}
            aria-labelledby={named && confirmId ? `${named.name} ${confirmId}` : undefined}
            aria-describedby={named && named.description ? named.description : weightId}
            {...ceremony.confirmButtonProps}
          >
            {CONFIRM(label)}
          </button>{' '}
          <button
            type="button"
            className="quiet"
            {...ceremony.cancelButtonProps}
          >
            Cancel
          </button>
        </div>
      )}
    </div>
  )
}

function RosterUpdateForm({
  seat,
  seatEpoch,
  holdStore,
  captureGen,
  isOriginCurrent,
  onSaved,
  onCancel,
}: {
  seat: Seat
  seatEpoch: number
  holdStore?: HoldToSignStore
  captureGen: () => number
  isOriginCurrent: (originSeat: string, originGen: number) => boolean
  onSaved: (next: OnCallRosterData | null, originSeat: string, originGen: number) => void
  onCancel: () => void
}) {
  const baseId = useId()
  const primaryRefId = `${baseId}-primary-ref`
  const primaryRefHintId = `${baseId}-primary-ref-hint`
  const primaryEpId = `${baseId}-primary-ep`
  const primaryEpHintId = `${baseId}-primary-ep-hint`
  const backupRefId = `${baseId}-backup-ref`
  const backupRefHintId = `${baseId}-backup-ref-hint`
  const backupEpId = `${baseId}-backup-ep`
  const backupEpHintId = `${baseId}-backup-ep-hint`

  const [primaryRef, setPrimaryRef] = useDraft('oncall-roster:primary-ref')
  const [primaryEndpoint, setPrimaryEndpoint] = useDraft('oncall-roster:primary-endpoint')
  const [backupRef, setBackupRef] = useDraft('oncall-roster:backup-ref')
  const [backupEndpoint, setBackupEndpoint] = useDraft('oncall-roster:backup-endpoint')
  const answer = useAct(setPrimaryRef, setPrimaryEndpoint, setBackupRef, setBackupEndpoint)

  const route = '/api/console/oncall/roster'
  const [sending, once] = useInFlight(route)
  const [refused, setRefused] = useRefusal(route)

  const primaryRefErr = primaryRef.length > 0 ? seatRefProblem(primaryRef) : null
  const primaryEpErr = primaryEndpoint.length > 0 ? endpointProblem(primaryEndpoint) : null
  const hasBackupRef = backupRef.length > 0
  const hasBackupEndpoint = backupEndpoint.length > 0
  const backupMismatch = hasBackupRef !== hasBackupEndpoint
  const backupSameAsPrimary = hasBackupRef && primaryRef.length > 0 && backupRef === primaryRef

  const backupRefErr = hasBackupRef
    ? (seatRefProblem(backupRef)
      || (backupSameAsPrimary ? 'The backup seat ref must differ from the primary seat ref.' : null))
    : (backupMismatch ? 'Enter a backup seat ref to pair with the backup SMS endpoint.' : null)
  const backupEpErr = hasBackupEndpoint
    ? endpointProblem(backupEndpoint)
    : (backupMismatch ? 'Enter a backup SMS endpoint to pair with the backup seat ref.' : null)

  const primaryValid = seatRefProblem(primaryRef) === null && endpointProblem(primaryEndpoint) === null
  const backupValid = !hasBackupRef && !hasBackupEndpoint
    ? true
    : (hasBackupRef && hasBackupEndpoint
      && seatRefProblem(backupRef) === null
      && endpointProblem(backupEndpoint) === null
      && backupRef !== primaryRef)
  const ready = primaryValid && backupValid

  const draftKey = [primaryRef, primaryEndpoint, backupRef, backupEndpoint].join('\u0000')

  const commit = async (): Promise<boolean> => {
    const originSeat = seat.handle
    const originGen = captureGen()
    let accepted = false
    await once(async () => {
      setRefused(null)
      const body: Record<string, unknown> = {
        primary_ref: primaryRef,
        primary_endpoint: primaryEndpoint,
      }
      if (hasBackupRef && hasBackupEndpoint) {
        body.backup_ref = backupRef
        body.backup_endpoint = backupEndpoint
      }
      try {
        const r = answer(await fetch('/api/console/oncall/roster', {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(body),
        }))
        const next = await parseRosterPutResponse(
          r,
          'The on-call roster update was refused',
        )
        accepted = true
        onSaved(next, originSeat, originGen)
      } catch (err) {
        if (!isOriginCurrent(originSeat, originGen)) return
        const raw = err instanceof Error ? err.message : ''
        const msg = visibleOrFallback(
          raw,
          'Could not reach the server to save the on-call roster.',
        )
        setRefused(msg, authEpochOf(err))
      }
    })
    return accepted
  }

  return (
    <div className="escact">
      <p className="escmeta">
        Fictional campus only. Every revision is insert-only and keeps only the last two characters of each number in readbacks.
      </p>

      <label className="reasonlabel" htmlFor={primaryRefId}>
        Primary seat ref
      </label>
      <input
        id={primaryRefId}
        className="reasonin"
        type="text"
        maxLength={64}
        autoComplete="off"
        value={primaryRef}
        disabled={sending}
        aria-invalid={primaryRefErr !== null ? 'true' : undefined}
        aria-describedby={primaryRefHintId}
        onChange={(ev) => { setRefused(null); setPrimaryRef(ev.target.value) }}
      />
      <p className="escmeta" id={primaryRefHintId}>
        {primaryRefErr || 'The primary seat needs an active operator who can be on call on this campus. Type the sign-in name exactly, capital letters included.'}
      </p>

      <label className="reasonlabel" htmlFor={primaryEpId}>
        Primary SMS endpoint
      </label>
      <input
        id={primaryEpId}
        className="reasonin"
        type="text"
        autoComplete="off"
        value={primaryEndpoint}
        disabled={sending}
        aria-invalid={primaryEpErr !== null ? 'true' : undefined}
        aria-describedby={primaryEpHintId}
        onChange={(ev) => { setRefused(null); setPrimaryEndpoint(ev.target.value) }}
      />
      <p className="escmeta" id={primaryEpHintId}>
        {primaryEpErr || 'Dialable fictional SMS number: +1, an admitted area code (for example 201), 555, and 0100 to 0199.'}
      </p>

      <label className="reasonlabel" htmlFor={backupRefId}>
        Backup seat ref (optional)
      </label>
      <input
        id={backupRefId}
        className="reasonin"
        type="text"
        maxLength={64}
        autoComplete="off"
        value={backupRef}
        disabled={sending}
        aria-invalid={backupRefErr !== null ? 'true' : undefined}
        aria-describedby={backupRefHintId}
        onChange={(ev) => { setRefused(null); setBackupRef(ev.target.value) }}
      />
      <p className="escmeta" id={backupRefHintId}>
        {backupRefErr || 'The backup seat needs a different active operator who can be on call on this campus, with a different pager number. Type the sign-in name exactly, capital letters included.'}
      </p>

      <label className="reasonlabel" htmlFor={backupEpId}>
        Backup SMS endpoint (optional)
      </label>
      <input
        id={backupEpId}
        className="reasonin"
        type="text"
        autoComplete="off"
        value={backupEndpoint}
        disabled={sending}
        aria-invalid={backupEpErr !== null ? 'true' : undefined}
        aria-describedby={backupEpHintId}
        onChange={(ev) => { setRefused(null); setBackupEndpoint(ev.target.value) }}
      />
      <p className="escmeta" id={backupEpHintId}>
        {backupEpErr || 'Dialable fictional SMS number paired with the backup seat ref.'}
      </p>

      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={draftKey}
        seatEpoch={seatEpoch}
        ceremonyKey={route}
        holdStore={holdStore}
        label="Hold to save on-call roster"
        small={`set by ${signerName(seat)} · new revision`}
        weight="Writes a new on-call roster revision for unanswered pages on this fictional campus. Wire acceptance never proves a human was reached."
        onCommit={commit}
      />

      <div className="actrow">
        <button type="button" className="quiet" disabled={sending} onClick={onCancel}>
          Close roster form
        </button>
      </div>

      {refused && <p className="refused" role="status">{refused}</p>}
    </div>
  )
}

function ManualFallbackRow({
  page,
  seat,
  seatEpoch,
  holdStore,
  now,
  captureGen,
  isOriginCurrent,
  onEdit,
  onRecorded,
  onStaleConflict,
}: {
  page: ManualRequiredPage
  seat: Seat
  seatEpoch: number
  holdStore?: HoldToSignStore
  now: () => number
  captureGen: () => number
  isOriginCurrent: (originSeat: string, originGen: number) => boolean
  onEdit: (pageId: string) => void
  onRecorded: (pageId: string, outcome: string, originSeat: string, originGen: number) => void
  onStaleConflict: (
    pageId: string,
    message: string,
    originSeat: string,
    originGen: number,
    authAtEpoch?: number,
  ) => void
}) {
  const rowBaseId = useId()
  const whoId = `${rowBaseId}-oncall-manual-who-${page.page_id}`
  const metaId = `${rowBaseId}-oncall-manual-meta-${page.page_id}`
  const outcomeId = `${rowBaseId}-oncall-manual-outcome-${page.page_id}`
  const outcomeLabelId = `${rowBaseId}-oncall-manual-outcome-label-${page.page_id}`
  const reachedId = `${rowBaseId}-oncall-manual-reached-${page.page_id}`
  const reachedLabelId = `${rowBaseId}-oncall-manual-reached-label-${page.page_id}`
  const reachedHintId = `${rowBaseId}-oncall-manual-reached-hint-${page.page_id}`
  const holdId = `${rowBaseId}-oncall-manual-hold-${page.page_id}`

  const [chosen, setOutcome] = useDraft(`oncall-manual:outcome:${page.page_id}`)
  const outcome = chosen as ManualOutcome
  const [reachedRef, setReachedRef] = useDraft(`oncall-manual:reached:${page.page_id}`)
  const answer = useAct(setOutcome, setReachedRef)

  const route = `/api/console/pages/${encodeURIComponent(page.page_id)}/manual-fallback`
  const [sending, once] = useInFlight(route)
  const [refused, setRefused] = useRefusal(route)

  const reachedErr = outcome === 'reached' && reachedRef.length > 0
    ? seatRefProblem(reachedRef)
    : null
  const ready = outcome !== ''
    && (outcome !== 'reached' || seatRefProblem(reachedRef) === null)
  const draftKey = [outcome, reachedRef].join('\u0000')

  const commit = async (): Promise<boolean> => {
    const originSeat = seat.handle
    const originGen = captureGen()
    let accepted = false
    await once(async () => {
      setRefused(null)
      onEdit(page.page_id)
      const body: Record<string, unknown> = outcome === 'reached'
        ? { outcome, reached_ref: reachedRef }
        : { outcome }
      try {
        const r = answer(await fetch(
          `/api/console/pages/${encodeURIComponent(page.page_id)}/manual-fallback`,
          {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body),
          },
        ))
        await assertManualFallbackOk(
          r,
          'The manual-path record was refused',
        )
        accepted = true
        onRecorded(page.page_id, outcome, originSeat, originGen)
      } catch (err) {
        if (!isOriginCurrent(originSeat, originGen)) return
        const raw = err instanceof Error ? err.message : ''
        const msg = visibleOrFallback(
          raw,
          'Could not reach the server to record the manual path.',
        )
        const authEpoch = authEpochOf(err)
        setRefused(msg, authEpoch)
        const status = httpStatusOf(err)
        if (status === 409 || status === 404 || status === 403) {
          onStaleConflict(page.page_id, msg, originSeat, originGen, authEpoch)
        }
      }
    })
    return accepted
  }

  const escalatedAge = age(page.escalated_at, now)
  const dueAge = age(page.manual_required_at, now)

  return (
    <div className="esc high" data-manual-page-id={page.page_id}>
      <div className="esckick">manual path required</div>
      <div className="escwho" id={whoId}>
        {page.subject_kind} · {page.page_id}
      </div>
      <div className="escmeta" id={metaId}>
        {cascadeLabel(page.cascade)}
        {escalatedAge ? ` · escalated ${escalatedAge} ago` : ''}
        {dueAge ? ` · manual due ${dueAge} ago` : ''}
      </div>
      <div className="escact">
        <label className="reasonlabel" htmlFor={outcomeId} id={outcomeLabelId}>
          Outcome of manual path
        </label>
        <select
          id={outcomeId}
          className="reasonin"
          aria-labelledby={`${whoId} ${outcomeLabelId}`}
          aria-describedby={metaId}
          value={outcome}
          disabled={sending}
          onChange={(ev) => {
            setRefused(null)
            onEdit(page.page_id)
            setOutcome(ev.target.value as ManualOutcome)
            setReachedRef('')
          }}
        >
          <option value="">Choose an outcome</option>
          <option value="attempted">Attempted</option>
          <option value="reached">Reached</option>
          <option value="unreachable">Unreachable</option>
        </select>

        {outcome === 'reached' && (
          <>
            <label className="reasonlabel" htmlFor={reachedId} id={reachedLabelId}>
              Reached seat reference
            </label>
            <input
              id={reachedId}
              className="reasonin"
              type="text"
              maxLength={64}
              autoComplete="off"
              aria-labelledby={`${whoId} ${reachedLabelId}`}
              aria-describedby={reachedErr ? `${metaId} ${reachedHintId}` : metaId}
              aria-invalid={reachedErr !== null ? 'true' : undefined}
              value={reachedRef}
              disabled={sending}
              onChange={(ev) => { setRefused(null); onEdit(page.page_id); setReachedRef(ev.target.value) }}
            />
            {reachedErr && (
              <p className="escmeta" id={reachedHintId}>{reachedErr}</p>
            )}
          </>
        )}

        <HoldToSign
          ready={ready}
          sending={sending}
          draftKey={draftKey}
          seatEpoch={seatEpoch}
          ceremonyKey={route}
          holdStore={holdStore}
          label="Hold to record manual path"
          small={`recorded by ${signerName(seat)}`}
          weight="Records your account of the campus manual path once in your name. A manual record is a human claim, not proof of reach and not a page acknowledgment."
          named={{ act: holdId, name: whoId, description: metaId }}
          onCommit={commit}
        />

        {refused && <p className="refused" role="status">{refused}</p>}
      </div>
    </div>
  )
}

type FocusOrigin = { kind: 'roster' } | { kind: 'manual'; pageId: string } | null

export function OnCallRoster({
  seat,
  now = Date.now,
  holdStore,
}: {
  seat: Seat | null
  now?: () => number
  holdStore?: HoldToSignStore
}) {
  const store = useContext(Drafts)
  const [rosterEntry, setRosterEntry] = useState<{
    seat: string
    seq: number
    acted: number
    state: RosterReadState
  } | null>(null)
  const [manualEntry, setManualEntry] = useState<{
    seat: string
    seq: number
    acted: number
    localRemoved?: boolean
    state: ManualReadState
  } | null>(null)
  const [editing, setEditing] = useState(() => hasRosterDraftOrSending(store))
  const [statusNotice, setStatusNotice] = useState<{ seat: string; text: string } | null>(null)
  const [panelRefusalRaw, setPanelRefusalRaw] = useRefusal(MANUAL_STALE_REFUSAL_KEY)
  const panelRefusal = parsePanelRefusal(panelRefusalRaw)
  const panelRefusalRef = useRef<PanelRefusal | null>(panelRefusal)
  panelRefusalRef.current = panelRefusal
  const presentedPanelRefusalRef = useRef<string | null>(null)
  const [rosterReload, setRosterReload] = useState(0)
  const [manualReload, setManualReload] = useState(0)
  const [rosterActed, markRosterActed] = useActed('oncall-roster')
  const [dispatchActed, markDispatchActed] = useActed('dispatch')
  const read = useConsoleRead()

  const rosterCardRef = useRef<HTMLDivElement | null>(null)
  const statusRef = useRef<HTMLParagraphElement | null>(null)
  const focusStatusOrigin = useRef<FocusOrigin>(null)
  const rosterReqSeq = useRef(0)
  const manualReqSeq = useRef(0)
  const unmounted = useRef(false)
  const seatSessionGenRef = useRef(0)
  const rosterActedRef = useRef(rosterActed)
  rosterActedRef.current = rosterActed
  const dispatchActedRef = useRef(dispatchActed)
  dispatchActedRef.current = dispatchActed
  const localManualActedRef = useRef<number | null>(null)
  const prevRosterActedRef = useRef(rosterActed)
  const prevRosterReloadRef = useRef(rosterReload)
  const prevRosterSeatRef = useRef<string | null>(null)
  const skipRosterActedRef = useRef<number | null>(null)

  useEffect(() => {
    unmounted.current = false
    return () => {
      unmounted.current = true
      rosterReqSeq.current += 1
      manualReqSeq.current += 1
    }
  }, [])

  const seatHandle = seat ? seat.handle : null
  const activeSeatRef = useRef<string | null>(seatHandle)
  activeSeatRef.current = seatHandle
  const activeStoreRef = useRef<DraftStore | null>(store)
  activeStoreRef.current = store
  const [ownHoldStore, setOwnHoldStore] = useState<HoldToSignStore | null>(() => (
    holdStore === undefined ? createHoldToSignStore() : null
  ))
  const ownHoldStoreRef = useRef<HoldToSignStore | null>(ownHoldStore)
  useEffect(() => {
    if (holdStore !== undefined) {
      if (ownHoldStoreRef.current !== null) {
        ownHoldStoreRef.current.dispose()
        ownHoldStoreRef.current = null
        setOwnHoldStore(null)
      }
      return
    }
    let current = ownHoldStoreRef.current
    if (current === null) {
      current = createHoldToSignStore()
      ownHoldStoreRef.current = current
      setOwnHoldStore(current)
    }
    return () => {
      if (ownHoldStoreRef.current === current) {
        current.dispose()
        ownHoldStoreRef.current = null
      }
    }
  }, [holdStore])
  const activeHoldStore = holdStore !== undefined
    ? holdStore
    : (ownHoldStore !== null ? ownHoldStore : undefined)
  const renderedSeatRef = useRef<string | null>(seatHandle)
  const renderedStoreRef = useRef<DraftStore | null>(store)
  if (renderedSeatRef.current !== seatHandle || renderedStoreRef.current !== store) {
    renderedSeatRef.current = seatHandle
    renderedStoreRef.current = store
    seatSessionGenRef.current += 1
  }
  const seatEpoch = seatSessionGenRef.current
  const prevSeat = useRef<string | null>(seatHandle)
  const prevStore = useRef<DraftStore | null>(store)

  useEffect(() => {
    if (prevSeat.current !== seatHandle || prevStore.current !== store) {
      prevSeat.current = seatHandle
      prevStore.current = store
      rosterReqSeq.current += 1
      manualReqSeq.current += 1
      skipRosterActedRef.current = null
      localManualActedRef.current = null
      focusStatusOrigin.current = null
      prevRosterActedRef.current = rosterActedRef.current
      setRosterEntry(null)
      setManualEntry(null)
      setEditing(hasRosterDraftOrSending(store))
      setStatusNotice(null)
      presentedPanelRefusalRef.current = null
      if (!store) setPanelRefusalRaw(null)
    }
  }, [seatHandle, store, setPanelRefusalRaw])

  useEffect(() => {
    if (!store) return
    return () => {
      const shown = presentedPanelRefusalRef.current
      presentedPanelRefusalRef.current = null
      if (shown !== null && store.refusal(MANUAL_STALE_REFUSAL_KEY) === shown) {
        store.setRefusal(MANUAL_STALE_REFUSAL_KEY, null)
      }
    }
  }, [store])

  useEffect(() => {
    if (!seatHandle) return
    const actedChanged = rosterActed !== prevRosterActedRef.current
    const reloadChanged = rosterReload !== prevRosterReloadRef.current
    const seatChanged = seatHandle !== prevRosterSeatRef.current
    prevRosterActedRef.current = rosterActed
    prevRosterReloadRef.current = rosterReload
    prevRosterSeatRef.current = seatHandle

    if (actedChanged && !hasRosterDraftOrSending(store)) {
      setEditing(false)
    }
    if (
      actedChanged
      && !reloadChanged
      && !seatChanged
      && skipRosterActedRef.current === rosterActed
    ) {
      skipRosterActedRef.current = null
      return
    }
    skipRosterActedRef.current = null

    const seq = ++rosterReqSeq.current
    const forActed = rosterActed
    let live = true
    read('/api/console/oncall/roster')
      .then(async (r): Promise<RosterReadState> => {
        if (r.status === 403) {
          const message = await readForbiddenMessage(
            r,
            'On-call roster is not available for this seat.',
          )
          return { kind: 'forbidden', message }
        }
        if (!r.ok) return { kind: 'failed' }
        const body: unknown = await r.json().catch(() => null)
        if (!isValidRoster(body)) return { kind: 'failed' }
        return { kind: 'ok', data: body }
      })
      .catch((): RosterReadState => ({ kind: 'failed' }))
      .then((state) => {
        if (!live || unmounted.current || seq !== rosterReqSeq.current) return
        setRosterEntry({ seat: seatHandle, seq, acted: forActed, state })
        if (state.kind === 'forbidden') setEditing(false)
      })
    return () => {
      live = false
      if (rosterReqSeq.current === seq) rosterReqSeq.current += 1
    }
  }, [seatHandle, rosterReload, rosterActed, store, read])

  useEffect(() => {
    if (!seatHandle) return
    const seq = ++manualReqSeq.current
    const forActed = dispatchActed
    let live = true
    read('/api/console/pages/manual-required')
      .then(async (r): Promise<ManualReadState> => {
        if (r.status === 403) {
          const message = await readForbiddenMessage(
            r,
            'Manual-required pages are not available for this seat.',
          )
          return { kind: 'forbidden', message }
        }
        if (!r.ok) return { kind: 'failed' }
        const body: unknown = await r.json().catch(() => null)
        if (!isValidManualListing(body)) return { kind: 'failed' }
        return { kind: 'ok', data: body }
      })
      .catch((): ManualReadState => ({ kind: 'failed' }))
      .then((state) => {
        if (!live || unmounted.current || seq !== manualReqSeq.current) return
        if (localManualActedRef.current === forActed) {
          localManualActedRef.current = null
        }
        setManualEntry({ seat: seatHandle, seq, acted: forActed, state })
      })
    return () => {
      live = false
      if (manualReqSeq.current === seq) manualReqSeq.current += 1
    }
  }, [seatHandle, manualReload, dispatchActed, store, read])

  useEffect(() => {
    const origin = focusStatusOrigin.current
    if (!origin || !statusNotice || statusNotice.seat !== seatHandle) return
    focusStatusOrigin.current = null
    const at = document.activeElement
    const lost = !at || at === document.body || !at.isConnected
    let inOrigin = false
    if (!lost && at instanceof Element) {
      if (origin.kind === 'roster') {
        inOrigin = at instanceof Node && Boolean(rosterCardRef.current?.contains(at))
      } else {
        inOrigin = at.closest('[data-manual-page-id]')?.getAttribute('data-manual-page-id') === origin.pageId
      }
    }
    if (!lost && !inOrigin) return
    statusRef.current?.focus()
  }, [statusNotice, rosterEntry, manualEntry])

  const captureGen = useCallback(() => seatSessionGenRef.current, [])
  const isOriginCurrent = useCallback(
    (originSeat: string, originGen: number) => (
      (!unmounted.current || activeStoreRef.current !== null)
      && originGen === seatSessionGenRef.current
      && activeSeatRef.current === originSeat
      && activeStoreRef.current === renderedStoreRef.current
    ),
    [],
  )

  const handleRosterSaved = useCallback((
    next: OnCallRosterData | null,
    originSeat: string,
    originGen: number,
  ) => {
    if (originGen !== seatSessionGenRef.current || activeSeatRef.current !== originSeat) {
      return
    }
    if (unmounted.current) {
      markRosterActed()
      return
    }
    setEditing(false)
    focusStatusOrigin.current = { kind: 'roster' }
    if (next) {
      const seq = ++rosterReqSeq.current
      const nextActed = rosterActedRef.current + 1
      setRosterEntry({ seat: originSeat, seq, acted: nextActed, state: { kind: 'ok', data: next } })
      setStatusNotice({
        seat: originSeat,
        text: next.revision !== null
          ? `On-call roster saved (revision ${next.revision}).`
          : 'On-call roster saved.',
      })
      skipRosterActedRef.current = nextActed
      markRosterActed()
    } else {
      setStatusNotice({ seat: originSeat, text: 'On-call roster saved.' })
      markRosterActed()
    }
  }, [markRosterActed])

  const handleManualRecorded = useCallback((
    pageId: string,
    outcome: string,
    originSeat: string,
    originGen: number,
  ) => {
    if (originGen !== seatSessionGenRef.current || activeSeatRef.current !== originSeat) {
      return
    }
    if (unmounted.current) {
      if (panelRefusalRef.current && panelRefusalRef.current.pageId === pageId) {
        setPanelRefusalRaw(null)
      }
      markDispatchActed()
      return
    }
    focusStatusOrigin.current = { kind: 'manual', pageId }
    presentedPanelRefusalRef.current = null
    setPanelRefusalRaw(null)
    setStatusNotice({ seat: originSeat, text: `Manual path recorded for page ${pageId} (${outcome}).` })
    localManualActedRef.current = dispatchActedRef.current + 1
    setManualEntry((prev) => {
      if (!prev || prev.seat !== originSeat || prev.state.kind !== 'ok') return prev
      return {
        ...prev,
        localRemoved: true,
        state: {
          kind: 'ok',
          data: {
            ...prev.state.data,
            pages: prev.state.data.pages.filter((p) => p.page_id !== pageId),
          },
        },
      }
    })
    markDispatchActed()
  }, [markDispatchActed, setPanelRefusalRaw])

  const handleManualConflict = useCallback((
    pageId: string,
    message: string,
    originSeat: string,
    originGen: number,
    authAtEpoch?: number,
  ) => {
    if (originGen !== seatSessionGenRef.current || activeSeatRef.current !== originSeat) {
      return
    }
    if (unmounted.current && activeStoreRef.current === null) return
    presentedPanelRefusalRef.current = null
    setPanelRefusalRaw(
      serializePanelRefusal({ seat: originSeat, pageId, message }),
      authAtEpoch,
    )
    if (activeStoreRef.current !== null) {
      markDispatchActed()
    } else {
      setManualReload((n) => n + 1)
    }
  }, [markDispatchActed, setPanelRefusalRaw])

  const handleManualEdit = useCallback((pageId: string) => {
    const cur = panelRefusalRef.current
    if (cur && cur.pageId === pageId) {
      presentedPanelRefusalRef.current = null
      setPanelRefusalRaw(null)
    }
  }, [setPanelRefusalRaw])

  const clearPanelRefusal = useCallback(() => {
    presentedPanelRefusalRef.current = null
    setPanelRefusalRaw(null)
  }, [setPanelRefusalRaw])

  const roster = seatHandle && rosterEntry && rosterEntry.seat === seatHandle && rosterEntry.acted === rosterActed
    ? rosterEntry.state
    : null
  const manualSettled = Boolean(
    seatHandle
    && manualEntry !== null
    && manualEntry.seat === seatHandle
    && manualEntry.acted === dispatchActed,
  )
  const manualLocalTransition = Boolean(
    seatHandle
    && manualEntry !== null
    && manualEntry.seat === seatHandle
    && manualEntry.localRemoved === true
    && localManualActedRef.current === dispatchActed,
  )
  const manual = manualEntry && (manualSettled || manualLocalTransition) ? manualEntry.state : null
  const shownStatusNotice = seatHandle && statusNotice && statusNotice.seat === seatHandle ? statusNotice.text : ''
  const matchedPanelRefusal = seatHandle && panelRefusal && panelRefusal.seat === seatHandle ? panelRefusal : null
  const showPanelRefusal = matchedPanelRefusal !== null
    && !(manual && manual.kind === 'ok' && manual.data.pages.some((p) => p.page_id === matchedPanelRefusal.pageId))

  useEffect(() => {
    if (
      matchedPanelRefusal !== null
      && panelRefusalRaw !== null
      && manualSettled
      && manual !== null
      && manual.kind === 'ok'
    ) {
      presentedPanelRefusalRef.current = panelRefusalRaw
    }
  }, [matchedPanelRefusal, panelRefusalRaw, manualSettled, manual])

  if (!seat || !seatHandle) return null

  if (roster === null && manual === null && !shownStatusNotice && !showPanelRefusal) return null

  return (
    <section className="holds" aria-label="On-call roster and manual-required pages">
      <p className="exportnote">DRAFT, not locked</p>
      <p role="status" aria-live="polite" tabIndex={-1} ref={statusRef}>{shownStatusNotice}</p>
      {showPanelRefusal && (
        <p className="escrefused" role="status">{matchedPanelRefusal.message}</p>
      )}

      {roster !== null && (
        <div className="card esccard" ref={rosterCardRef}>
          <div className="escwhat">On-call roster</div>
          {roster.kind === 'failed' && (
            <>
              <p className="escrefused" role="status">
                <b>On-call roster could not be read from this seat.</b> Refresh to check again.
              </p>
              <div className="actrow">
                <button
                  type="button"
                  className="quiet"
                  onClick={() => { setStatusNotice(null); setRosterReload((n) => n + 1) }}
                >
                  Refresh on-call roster
                </button>
              </div>
            </>
          )}
          {roster.kind === 'forbidden' && (
            <p className="escmeta" role="status">{roster.message}</p>
          )}
          {roster.kind === 'ok' && (
            <>
              {roster.data.revision === null || roster.data.primary === null ? (
                <p className="escmeta">
                  No on-call roster is set for this campus. Unanswered pages cannot be sent over the fictional SMS seam until a primary seat is configured.
                </p>
              ) : (
                <>
                  <p className="escmeta">
                    Revision {roster.data.revision} · primary{' '}
                    <span className="mono">{roster.data.primary.seat_ref}</span>{' '}
                    (SMS ending in <span className="mono">{roster.data.primary.endpoint_tail}</span>)
                  </p>
                  <p className="escmeta">
                    {roster.data.backup ? (
                      <>
                        Backup{' '}
                        <span className="mono">{roster.data.backup.seat_ref}</span>{' '}
                        (SMS ending in <span className="mono">{roster.data.backup.endpoint_tail}</span>)
                      </>
                    ) : (
                      'No backup seat configured (unanswered primary pages go straight to the manual path).'
                    )}
                  </p>
                  <p className="escmeta">
                    Wire acceptance on the fictional SMS seam never proves a human was reached.
                  </p>
                </>
              )}
              {!editing && (
                <div className="actrow">
                  <button
                    type="button"
                    className="quiet"
                    onClick={() => { setStatusNotice(null); setEditing(true) }}
                  >
                    {roster.data.revision === null ? 'Set on-call roster' : 'Update on-call roster'}
                  </button>
                  <button
                    type="button"
                    className="quiet"
                    onClick={() => { setStatusNotice(null); setRosterReload((n) => n + 1) }}
                  >
                    Refresh on-call roster
                  </button>
                </div>
              )}
              {editing && (
                <RosterUpdateForm
                  seat={seat}
                  seatEpoch={seatEpoch}
                  holdStore={activeHoldStore}
                  captureGen={captureGen}
                  isOriginCurrent={isOriginCurrent}
                  onSaved={handleRosterSaved}
                  onCancel={() => { setEditing(false) }}
                />
              )}
            </>
          )}
        </div>
      )}

      {manual !== null && (
        <>
          {manual.kind === 'failed' && (
            <div className="card esccard">
              <div className="escwhat">Manual-required pages</div>
              <p className="escrefused" role="status">
                <b>Manual-required pages could not be read from this seat.</b> Refresh to check again.
              </p>
              <div className="actrow">
                <button
                  type="button"
                  className="quiet"
                  onClick={() => { setStatusNotice(null); clearPanelRefusal(); setManualReload((n) => n + 1) }}
                >
                  Refresh manual-required pages
                </button>
              </div>
            </div>
          )}
          {manual.kind === 'forbidden' && (
            <div className="card esccard">
              <div className="escwhat">Manual-required pages</div>
              <p className="escmeta" role="status">{manual.message}</p>
            </div>
          )}
          {manualSettled && manual.kind === 'ok' && manual.data.pages.length === 0 && (
            <div className="card esccard">
              <div className="escwhat">Manual-required pages</div>
              <p className="esccalm">No pages are waiting for a manual path.</p>
              <div className="actrow">
                <button
                  type="button"
                  className="quiet"
                  onClick={() => { setStatusNotice(null); clearPanelRefusal(); setManualReload((n) => n + 1) }}
                >
                  Refresh manual-required pages
                </button>
              </div>
            </div>
          )}
          {manual.kind === 'ok' && manual.data.pages.length > 0 && (
            <div className="card esccard">
              <div className="escwhat">
                {`${manual.data.pages.length} ${manual.data.pages.length === 1 ? 'page' : 'pages'} waiting for a manual path`}
              </div>
              <p className="escmeta">{manual.data.prompt}</p>
              <div className="actrow">
                <button
                  type="button"
                  className="quiet"
                  onClick={() => { setStatusNotice(null); clearPanelRefusal(); setManualReload((n) => n + 1) }}
                >
                  Refresh manual-required pages
                </button>
              </div>
              {manual.data.pages.map((page) => (
                <ManualFallbackRow
                  key={page.page_id}
                  page={page}
                  seat={seat}
                  seatEpoch={seatEpoch}
                  holdStore={activeHoldStore}
                  now={now}
                  captureGen={captureGen}
                  isOriginCurrent={isOriginCurrent}
                  onEdit={handleManualEdit}
                  onRecorded={handleManualRecorded}
                  onStaleConflict={handleManualConflict}
                />
              ))}
            </div>
          )}
        </>
      )}
    </section>
  )
}
