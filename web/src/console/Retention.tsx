import { useCallback, useEffect, useId, useRef, useState } from 'react'

import { hasVisibleCharacter } from './reason'
import {
  authEpochOf, useAct, useActed, useConsoleRead, useDraft, useInFlight,
  useRefusal,
} from './session'

// Issue 3743 (Founder Ruling B3): Retention Policies (two-human dual control),
// Legal Holds, and Retention Clock Pauses Quiet Cockpit panel.
//
// Routine operator labels only, under Founder Ruling F5 (`PANEL-SITTING-1`)
// carrying the single `DRAFT, not locked` mark in the section header.
// Silently hides on 401/403 for non-authorized operational seats (exact pattern
// of `RecordRequests.tsx`), fails closed on 500 or malformed payloads (never
// showing false calm before an authoritative GET completes), and shares one
// hardened `HoldToSign` ceremony (`HOLD_MS = 900`, `.holdring` with
// `data-safety-motion`, accessible `.confirmstep` with 450ms dwell / 24px
// reflow guard, pointerId isolation, and window blur/visibilitychange cleanup).

export const HOLD_MS = 900

const DRAFT_MARK = 'DRAFT, not locked'
const CONFIRM_DWELL_MS = 450
const CONFIRM_SAME_SPOT_PX = 24
const POLICY_REF_RE = /^[!-~]{1,128}$/
const MIN_RETENTION_SECONDS = 60
const MAX_RETENTION_SECONDS = 315_360_000
const MIN_TTL_SECONDS = 60
const MAX_TTL_SECONDS = 86400
const DEFAULT_TTL_SECONDS = 86400

const CONFIRM = (label: string) => `Confirm: ${label.replace(/^Hold to /, '')}`
const CANCEL = 'Cancel'

const PAUSE_CAUSES: ReadonlyArray<[string, string]> = [
  ['hold', 'Legal or administrative hold'],
  ['discovery', 'Discovery / records review'],
  ['restore', 'Restore-reach / follow-up'],
  ['exit', 'Exit / handoff review'],
]

const HOLD_SCOPE_KINDS: ReadonlyArray<[string, string]> = [
  ['tenant', 'Whole campus (tenant)'],
  ['card', 'Specific card'],
  ['report', 'Specific report'],
  ['person', 'Specific reporter / person reference'],
]

const REFUSED: Record<number, string> = {
  401: 'Your operator session ended. Sign in again before acting.',
  403: 'This seat is not authorized for that retention action (or a second distinct operator is required).',
  404: 'That retention record is not readable from this seat.',
  409: 'That retention action conflicts with the current state. Refresh and review before acting again.',
  422: 'Check the entered values and provide a single-line visible reason before acting.',
}

const WEIGHT = {
  propose: 'Records a pending retention schedule proposal in your name. A second distinct authorized operator must co-sign before it takes effect.',
  coSign: 'Co-signs this proposal and immediately establishes or supersedes the campus retention schedule in both operators’ names.',
  refuse: 'Permanently refuses this pending proposal and seals your reason on the audit chain.',
  revoke: 'Withdraws this pending proposal without changing the active retention schedule.',
  placeHold: 'Places a legal hold that blocks automated content shredding for covered records until lifted.',
  liftHold: 'Lifts this legal hold and seals your reason. Protected shielded records remain preserved.',
  pauseClock: 'Manually pauses this report retention clock. Manual pauses are never auto-resumed by the worker.',
  resumeClock: 'Resumes manual pause(s) on this report retention clock and extends expiry by the paused span.',
}

export type Seat = { handle: string; display_name?: string }

export type RetentionPolicy = {
  policy_id: string
  data_class: string
  policy_ref: string
  retention_seconds: number
  established_by: string
  established_at: string
  superseded_at: string | null
  superseded_by: string | null
  co_signed_by: string | null
  proposal_id: string | null
}

export type RetentionPolicyProposal = {
  proposal_id: string
  data_class: string
  policy_ref: string
  retention_seconds: number
  action_commitment: string
  state: string
  proposed_by: string
  proposal_reason: string
  proposed_at: string
  ttl_seconds: number
  expires_at: string
  co_signed_by: string | null
  co_sign_reason: string | null
  co_signed_at: string | null
  decided_by: string | null
  decision_reason: string | null
  decided_at: string | null
  resulting_policy_id: string | null
}

export type LegalHoldScope =
  | { kind: 'tenant' }
  | { kind: 'card'; card_id: string }
  | { kind: 'report'; report_id: string }
  | { kind: 'person'; person_ref?: string; person_ref_redacted?: boolean }
  | { kind: 'unknown' }

export type LegalHoldItem = {
  hold_id: string
  scope: LegalHoldScope
  placed_by: string
  placed_at: string
  lifted_at: string | null
}

export type OpenRetentionPause = {
  pause_id: string
  cause: string
  paused_by: string | null
  paused_at: string
  is_worker_pause: boolean
}

export type RetentionClockItem = {
  clock_id: string
  card_id: string | null
  report_id: string | null
  subject_ref: string
  data_class: string
  policy_ref: string
  state: string
  expires_at: string
  shredded?: boolean
  open_pauses: OpenRetentionPause[]
}

export type RetentionListing = {
  active_policy: RetentionPolicy | null
  policy_history: RetentionPolicy[]
  pending_proposals: RetentionPolicyProposal[]
  legal_holds: LegalHoldItem[]
  clocks: RetentionClockItem[]
  can_manage_policy: boolean
  can_manage_holds: boolean
}

type ActFn = (
  url: string,
  body: unknown,
  done: string,
  answer: (r: Response) => Response,
) => Promise<boolean>

type Named = { act: string; name: string; description?: string }

const by = (seat: Seat) => seat.display_name || seat.handle

function isObject(v: unknown): v is Record<string, unknown> {
  return v !== null && typeof v === 'object' && !Array.isArray(v)
}

function isPolicy(v: unknown): v is RetentionPolicy {
  if (!isObject(v)) return false
  return typeof v.policy_id === 'string'
    && typeof v.data_class === 'string'
    && typeof v.policy_ref === 'string'
    && typeof v.retention_seconds === 'number'
    && typeof v.established_by === 'string'
    && typeof v.established_at === 'string'
}

function isProposal(v: unknown): v is RetentionPolicyProposal {
  if (!isObject(v)) return false
  return typeof v.proposal_id === 'string'
    && typeof v.data_class === 'string'
    && typeof v.policy_ref === 'string'
    && typeof v.retention_seconds === 'number'
    && typeof v.action_commitment === 'string'
    && typeof v.state === 'string'
    && typeof v.proposed_by === 'string'
    && typeof v.proposal_reason === 'string'
    && typeof v.proposed_at === 'string'
    && typeof v.expires_at === 'string'
}

function isLegalHold(v: unknown): v is LegalHoldItem {
  if (!isObject(v) || !isObject(v.scope)) return false
  return typeof v.hold_id === 'string'
    && typeof v.scope.kind === 'string'
    && typeof v.placed_by === 'string'
    && typeof v.placed_at === 'string'
    && (v.lifted_at === null || typeof v.lifted_at === 'string')
}

function isOpenPause(v: unknown): v is OpenRetentionPause {
  if (!isObject(v)) return false
  return typeof v.pause_id === 'string'
    && typeof v.cause === 'string'
    && typeof v.paused_at === 'string'
    && typeof v.is_worker_pause === 'boolean'
    && (v.paused_by === null || typeof v.paused_by === 'string')
}

function isClock(v: unknown): v is RetentionClockItem {
  if (!isObject(v)) return false
  return typeof v.clock_id === 'string'
    && typeof v.subject_ref === 'string'
    && typeof v.data_class === 'string'
    && typeof v.policy_ref === 'string'
    && typeof v.state === 'string'
    && typeof v.expires_at === 'string'
    && Array.isArray(v.open_pauses)
    && v.open_pauses.every(isOpenPause)
}

function validListing(v: unknown): v is RetentionListing {
  if (!isObject(v)) return false
  return (v.active_policy === null || isPolicy(v.active_policy))
    && Array.isArray(v.policy_history)
    && v.policy_history.every(isPolicy)
    && Array.isArray(v.pending_proposals)
    && v.pending_proposals.every(isProposal)
    && Array.isArray(v.legal_holds)
    && v.legal_holds.every(isLegalHold)
    && Array.isArray(v.clocks)
    && v.clocks.every(isClock)
    && typeof v.can_manage_policy === 'boolean'
    && typeof v.can_manage_holds === 'boolean'
}

function formatDuration(seconds: number): string {
  if (seconds % 86400 === 0) {
    const days = seconds / 86400
    return `${days} ${days === 1 ? 'day' : 'days'} (${seconds}s)`
  }
  if (seconds % 3600 === 0) {
    const hours = seconds / 3600
    return `${hours} ${hours === 1 ? 'hour' : 'hours'} (${seconds}s)`
  }
  return `${seconds}s`
}

function formatScope(scope: LegalHoldScope): string {
  if (scope.kind === 'tenant') return 'Campus-wide hold (tenant)'
  if (scope.kind === 'card') return `Card hold (${scope.card_id})`
  if (scope.kind === 'report') return `Report hold (${scope.report_id})`
  if (scope.kind === 'person') {
    if (scope.person_ref_redacted !== false || !scope.person_ref) {
      return 'Person hold (identifier redacted to shield seats)'
    }
    return `Person hold (${scope.person_ref})`
  }
  return 'Unrecognized hold scope (fail-closed)'
}

function parsePositiveInt(raw: string, min: number, max: number): number | null {
  if (!/^\d+$/.test(raw)) return null
  const n = Number(raw)
  if (!Number.isSafeInteger(n) || n < min || n > max) return null
  return n
}

function isSameSeat(a: string, b: string): boolean {
  return a.normalize('NFKC').toLowerCase() === b.normalize('NFKC').toLowerCase()
}

function isSecondaryPointer(ev: { isPrimary?: boolean; button?: number; pointerId?: number }, activeId: number | null): boolean {
  if (ev.isPrimary === false) return true
  if (activeId !== null && typeof ev.pointerId === 'number' && ev.pointerId !== activeId) return true
  return false
}

/** Shared hardened hold + accessible `.confirmstep` ceremony (`HOLD_MS = 900`). */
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
  named?: Named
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
  const readyRef = useRef(ready)
  readyRef.current = ready
  const onCommitRef = useRef(onCommit)
  onCommitRef.current = onCommit
  const lastDraft = useRef(draftKey)

  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const holdSource = useRef<'pointer' | 'key' | null>(null)
  const activePointerId = useRef<number | null>(null)
  const held = useRef(false)

  const confirmReadyAtRef = useRef(0)
  const openTapPointRef = useRef<{ x: number; y: number } | null>(null)
  const reflowStaleAimRef = useRef(false)

  const control = useRef<HTMLButtonElement | null>(null)
  const stepRef = useRef<HTMLDivElement | null>(null)
  const returnFocus = useRef(false)

  const stop = useCallback(() => {
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    holdSource.current = null
    activePointerId.current = null
    setHolding(false)
  }, [])

  const cancelHold = useCallback(() => {
    held.current = false
    stop()
  }, [stop])

  const close = useCallback((dismissed: boolean) => {
    confirmingRef.current = false
    confirmReadyAtRef.current = 0
    openTapPointRef.current = null
    reflowStaleAimRef.current = false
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

  // Unconditional window blur & visibilitychange(hidden) latch cleanup
  useEffect(() => {
    const onAbort = () => {
      cancelHold()
      if (confirmingRef.current && !inFlight.current && !sendingRef.current) {
        close(false)
      }
    }
    const onVisibility = () => {
      if (document.hidden) onAbort()
    }
    window.addEventListener('blur', onAbort)
    document.addEventListener('visibilitychange', onVisibility)
    return () => {
      window.removeEventListener('blur', onAbort)
      document.removeEventListener('visibilitychange', onVisibility)
      cancelHold()
    }
  }, [cancelHold, close])

  useEffect(() => {
    if (!ready) {
      cancelHold()
      if (!inFlight.current && !sendingRef.current) close(false)
    }
  }, [ready, cancelHold, close])

  useEffect(() => {
    if (busy) stop()
  }, [busy, stop])

  useEffect(() => {
    if (lastDraft.current !== draftKey) {
      lastDraft.current = draftKey
      cancelHold()
      if (!inFlight.current && !sendingRef.current) close(false)
    }
  }, [draftKey, cancelHold, close])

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

  function start(source: 'pointer' | 'key', pointerId: number | null) {
    if (!readyRef.current || inFlight.current || sendingRef.current || timer.current !== null) {
      return
    }
    held.current = false
    holdSource.current = source
    activePointerId.current = pointerId
    setHolding(true)
    timer.current = setTimeout(commit, HOLD_MS)
  }

  function openStep(tapPoint: { x: number; y: number } | null) {
    if (!readyRef.current || confirmingRef.current || inFlight.current || sendingRef.current) {
      return
    }
    confirmingRef.current = true
    if (tapPoint !== null) {
      openTapPointRef.current = tapPoint
      confirmReadyAtRef.current = Date.now() + CONFIRM_DWELL_MS
      reflowStaleAimRef.current = true
    } else {
      openTapPointRef.current = null
      confirmReadyAtRef.current = 0
      reflowStaleAimRef.current = false
    }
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
  const describedBy = named?.description ? `${named.description} ${weightId}` : weightId

  return (
    <div className="actrow">
      <button
        type="button"
        ref={control}
        id={named?.act}
        className={`fill signhold${holding ? ' holding' : ''}`}
        disabled={!ready || busy}
        aria-labelledby={named ? `${named.name} ${named.act}` : undefined}
        aria-describedby={describedBy}
        onPointerDown={(ev) => {
          if (ev.button !== 0 || ev.isPrimary === false) return
          if (activePointerId.current !== null && activePointerId.current !== ev.pointerId) return
          start('pointer', ev.pointerId)
        }}
        onPointerUp={(ev) => {
          if (isSecondaryPointer(ev, activePointerId.current)) return
          if (holdSource.current === 'pointer') stop()
        }}
        onPointerLeave={(ev) => {
          if (isSecondaryPointer(ev, activePointerId.current)) return
          if (holdSource.current === 'pointer') cancelHold()
        }}
        onPointerCancel={(ev) => {
          if (isSecondaryPointer(ev, activePointerId.current)) return
          if (holdSource.current === 'pointer') cancelHold()
        }}
        onContextMenu={cancelHold}
        onClick={(ev) => {
          if (held.current) {
            held.current = false
            return
          }
          const isPointerClick = ev.clientX !== 0 || ev.clientY !== 0
          openStep(isPointerClick ? { x: ev.clientX, y: ev.clientY } : null)
        }}
        onKeyDown={(ev) => {
          if (
            ev.key === 'Enter'
            && !ev.ctrlKey && !ev.altKey && !ev.metaKey && !ev.shiftKey
          ) {
            ev.preventDefault()
            held.current = false
            if (!ev.repeat) openStep(null)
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
          if (ev.key === ' ' && holdSource.current === 'key') stop()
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
          aria-describedby={describedBy}
          tabIndex={-1}
          ref={stepRef}
          className="confirmstep"
          onPointerMove={(ev) => {
            const pt = openTapPointRef.current
            if (!pt || !reflowStaleAimRef.current) return
            if (Math.hypot(ev.clientX - pt.x, ev.clientY - pt.y) > CONFIRM_SAME_SPOT_PX) {
              reflowStaleAimRef.current = false
            }
          }}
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
            aria-describedby={describedBy}
            disabled={!ready || busy}
            onClick={(ev) => {
              const pt = openTapPointRef.current
              const isPointerTap = ev.clientX !== 0 || ev.clientY !== 0
              if (pt !== null && isPointerTap) {
                if (Date.now() < confirmReadyAtRef.current) return
                const dist = Math.hypot(ev.clientX - pt.x, ev.clientY - pt.y)
                if (reflowStaleAimRef.current && dist <= CONFIRM_SAME_SPOT_PX) {
                  reflowStaleAimRef.current = false
                  return
                }
              }
              void confirm()
            }}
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
              if (!inFlight.current && !sendingRef.current) close(true)
            }}
          >
            {CANCEL}
          </button>
        </div>
      )}
    </div>
  )
}

function ProposePolicyAct({
  seat,
  act,
  onEdit,
}: {
  seat: Seat
  act: ActFn
  onEdit: () => void
}) {
  const baseId = useId()
  const [policyRef, setPolicyRef] = useDraft('retention:propose:policyRef')
  const [durationRaw, setDurationRaw] = useDraft('retention:propose:duration')
  const [ttlRaw, setTtlRaw] = useDraft('retention:propose:ttl')
  const [reason, setReason] = useDraft('retention:propose:reason')
  const answer = useAct(setPolicyRef, setDurationRaw, setTtlRaw, setReason)
  const url = '/api/console/retention/policies/proposals'
  const [sending, once] = useInFlight(url)

  const parsedDuration = parsePositiveInt(
    durationRaw,
    MIN_RETENTION_SECONDS,
    MAX_RETENTION_SECONDS,
  )
  const parsedTtl = ttlRaw === ''
    ? DEFAULT_TTL_SECONDS
    : parsePositiveInt(ttlRaw, MIN_TTL_SECONDS, MAX_TTL_SECONDS)
  const refValid = POLICY_REF_RE.test(policyRef)
  const ready = hasVisibleCharacter(reason) && refValid && parsedDuration !== null && parsedTtl !== null && !sending

  return (
    <div className="escact">
      <div className="esc">
        <label className="reasonlabel" htmlFor={`${baseId}-ref`}>
          Policy reference
        </label>
        <input
          id={`${baseId}-ref`}
          className="reasonin"
          type="text"
          value={policyRef}
          disabled={sending}
          placeholder="e.g. meridian-90d-v2"
          onChange={(e) => { onEdit(); setPolicyRef(e.target.value) }}
        />
        <label className="reasonlabel" htmlFor={`${baseId}-dur`}>
          Retention duration (seconds, 60..315360000)
        </label>
        <input
          id={`${baseId}-dur`}
          className="reasonin"
          type="text"
          inputMode="numeric"
          value={durationRaw}
          disabled={sending}
          placeholder="e.g. 2592000 for 30 days"
          onChange={(e) => { onEdit(); setDurationRaw(e.target.value) }}
        />
        <label className="reasonlabel" htmlFor={`${baseId}-ttl`}>
          Proposal window TTL (seconds, 60..86400; blank = 86400)
        </label>
        <input
          id={`${baseId}-ttl`}
          className="reasonin"
          type="text"
          inputMode="numeric"
          value={ttlRaw}
          disabled={sending}
          placeholder="86400"
          onChange={(e) => { onEdit(); setTtlRaw(e.target.value) }}
        />
        <label className="reasonlabel" htmlFor={`${baseId}-reason`}>
          Why this schedule is proposed (required)
        </label>
        <input
          id={`${baseId}-reason`}
          className="reasonin"
          type="text"
          value={reason}
          disabled={sending}
          onChange={(e) => { onEdit(); setReason(e.target.value) }}
        />
      </div>
      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={`${policyRef}|${durationRaw}|${ttlRaw}|${reason}`}
        label="Hold to propose schedule"
        small={`proposed by ${by(seat)} · second human required · sealed`}
        weight={WEIGHT.propose}
        onCommit={async () => {
          if (parsedDuration === null || parsedTtl === null) return false
          let ok = false
          await once(async () => {
            ok = await act(
              url,
              {
                policy_ref: policyRef,
                retention_seconds: parsedDuration,
                ttl_seconds: parsedTtl,
                data_class: 'report_content',
                reason,
              },
              `Proposed retention schedule ${policyRef}; awaiting second-human co-signature.`,
              answer,
            )
          })
          return ok
        }}
      />
    </div>
  )
}

function CoSignProposalAct({
  proposal,
  seat,
  act,
  onEdit,
  nameId,
  metaId,
}: {
  proposal: RetentionPolicyProposal
  seat: Seat
  act: ActFn
  onEdit: () => void
  nameId: string
  metaId: string
}) {
  const inputId = useId()
  const [reason, setReason] = useDraft(`retention:cosign:${proposal.proposal_id}`)
  const answer = useAct(setReason)
  const url = `/api/console/retention/policies/proposals/${proposal.proposal_id}/co-sign`
  const [sending, once] = useInFlight(url)
  const ready = hasVisibleCharacter(reason) && !sending

  return (
    <div className="escact">
      <label className="reasonlabel" htmlFor={inputId}>
        Why you co-sign this proposal (required)
      </label>
      <input
        id={inputId}
        className="reasonin"
        type="text"
        value={reason}
        disabled={sending}
        aria-describedby={metaId}
        onChange={(e) => { onEdit(); setReason(e.target.value) }}
      />
      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={reason}
        label="Hold to co-sign proposal"
        small={`co-signed by ${by(seat)} · establishes schedule · sealed`}
        weight={WEIGHT.coSign}
        named={{ act: `cosign-${proposal.proposal_id}`, name: nameId, description: metaId }}
        onCommit={async () => {
          let ok = false
          await once(async () => {
            ok = await act(
              url,
              { expected_commitment: proposal.action_commitment, reason },
              `Co-signed and established retention schedule ${proposal.policy_ref}.`,
              answer,
            )
          })
          return ok
        }}
      />
    </div>
  )
}

function RefuseProposalAct({
  proposal,
  seat,
  act,
  onEdit,
  nameId,
  metaId,
}: {
  proposal: RetentionPolicyProposal
  seat: Seat
  act: ActFn
  onEdit: () => void
  nameId: string
  metaId: string
}) {
  const inputId = useId()
  const [reason, setReason] = useDraft(`retention:refuse:${proposal.proposal_id}`)
  const answer = useAct(setReason)
  const url = `/api/console/retention/policies/proposals/${proposal.proposal_id}/refuse`
  const [sending, once] = useInFlight(url)
  const ready = hasVisibleCharacter(reason) && !sending

  return (
    <div className="escact">
      <label className="reasonlabel" htmlFor={inputId}>
        Why you refuse this proposal (required)
      </label>
      <input
        id={inputId}
        className="reasonin"
        type="text"
        value={reason}
        disabled={sending}
        aria-describedby={metaId}
        onChange={(e) => { onEdit(); setReason(e.target.value) }}
      />
      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={reason}
        label="Hold to refuse proposal"
        small={`refused by ${by(seat)} · terminal · sealed`}
        weight={WEIGHT.refuse}
        named={{ act: `refuse-${proposal.proposal_id}`, name: nameId, description: metaId }}
        onCommit={async () => {
          let ok = false
          await once(async () => {
            ok = await act(
              url,
              { reason },
              `Refused retention schedule proposal ${proposal.policy_ref}.`,
              answer,
            )
          })
          return ok
        }}
      />
    </div>
  )
}

function RevokeProposalAct({
  proposal,
  seat,
  act,
  onEdit,
  nameId,
  metaId,
}: {
  proposal: RetentionPolicyProposal
  seat: Seat
  act: ActFn
  onEdit: () => void
  nameId: string
  metaId: string
}) {
  const inputId = useId()
  const [reason, setReason] = useDraft(`retention:revoke:${proposal.proposal_id}`)
  const answer = useAct(setReason)
  const url = `/api/console/retention/policies/proposals/${proposal.proposal_id}/revoke`
  const [sending, once] = useInFlight(url)
  const ready = hasVisibleCharacter(reason) && !sending

  return (
    <div className="escact">
      <label className="reasonlabel" htmlFor={inputId}>
        Why you revoke this proposal (required)
      </label>
      <input
        id={inputId}
        className="reasonin"
        type="text"
        value={reason}
        disabled={sending}
        aria-describedby={metaId}
        onChange={(e) => { onEdit(); setReason(e.target.value) }}
      />
      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={reason}
        label="Hold to revoke proposal"
        small={`revoked by ${by(seat)} · withdrawn · sealed`}
        weight={WEIGHT.revoke}
        named={{ act: `revoke-${proposal.proposal_id}`, name: nameId, description: metaId }}
        onCommit={async () => {
          let ok = false
          await once(async () => {
            ok = await act(
              url,
              { reason },
              `Revoked retention schedule proposal ${proposal.policy_ref}.`,
              answer,
            )
          })
          return ok
        }}
      />
    </div>
  )
}

function PlaceLegalHoldAct({
  seat,
  act,
  onEdit,
}: {
  seat: Seat
  act: ActFn
  onEdit: () => void
}) {
  const baseId = useId()
  const [scopeKind, setScopeKind] = useDraft('retention:hold:kind')
  const [targetVal, setTargetVal] = useDraft('retention:hold:target')
  const [reason, setReason] = useDraft('retention:hold:reason')
  const answer = useAct(setScopeKind, setTargetVal, setReason)
  const url = '/api/console/retention/legal-holds'
  const [sending, once] = useInFlight(url)

  const kind = scopeKind || 'tenant'
  const needsTarget = kind !== 'tenant'
  const targetReady = !needsTarget || hasVisibleCharacter(targetVal)
  const ready = hasVisibleCharacter(reason) && targetReady && !sending

  function buildScope(): Record<string, string> {
    if (kind === 'card') return { kind: 'card', card_id: targetVal.trim() }
    if (kind === 'report') return { kind: 'report', report_id: targetVal.trim() }
    if (kind === 'person') return { kind: 'person', person_ref: targetVal.trim() }
    return { kind: 'tenant' }
  }

  return (
    <div className="escact">
      <div className="esc">
        <label className="reasonlabel" htmlFor={`${baseId}-kind`}>
          Hold scope kind
        </label>
        <select
          id={`${baseId}-kind`}
          className="reasonin"
          value={kind}
          disabled={sending}
          onChange={(e) => { onEdit(); setScopeKind(e.target.value) }}
        >
          {HOLD_SCOPE_KINDS.map(([v, l]) => (
            <option key={v} value={v}>{l}</option>
          ))}
        </select>
        {needsTarget && (
          <>
            <label className="reasonlabel" htmlFor={`${baseId}-target`}>
              {kind === 'card'
                ? 'Target card UUID'
                : kind === 'report'
                  ? 'Target report UUID'
                  : 'Target person reference'}
            </label>
            <input
              id={`${baseId}-target`}
              className="reasonin"
              type="text"
              value={targetVal}
              disabled={sending}
              onChange={(e) => { onEdit(); setTargetVal(e.target.value) }}
            />
          </>
        )}
        <label className="reasonlabel" htmlFor={`${baseId}-reason`}>
          Why this legal hold is placed (required)
        </label>
        <input
          id={`${baseId}-reason`}
          className="reasonin"
          type="text"
          value={reason}
          disabled={sending}
          onChange={(e) => { onEdit(); setReason(e.target.value) }}
        />
      </div>
      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={`${kind}|${targetVal}|${reason}`}
        label="Hold to place legal hold"
        small={`placed by ${by(seat)} · blocks shredding · sealed`}
        weight={WEIGHT.placeHold}
        onCommit={async () => {
          let ok = false
          await once(async () => {
            ok = await act(
              url,
              { scope: buildScope(), reason },
              'Legal hold placed.',
              answer,
            )
          })
          return ok
        }}
      />
    </div>
  )
}

function LiftLegalHoldAct({
  hold,
  seat,
  act,
  onEdit,
  nameId,
  metaId,
}: {
  hold: LegalHoldItem
  seat: Seat
  act: ActFn
  onEdit: () => void
  nameId: string
  metaId: string
}) {
  const inputId = useId()
  const [reason, setReason] = useDraft(`retention:lift:${hold.hold_id}`)
  const answer = useAct(setReason)
  const url = `/api/console/retention/legal-holds/${hold.hold_id}/lift`
  const [sending, once] = useInFlight(url)
  const ready = hasVisibleCharacter(reason) && !sending

  return (
    <div className="escact">
      <label className="reasonlabel" htmlFor={inputId}>
        Why this legal hold is lifted (required)
      </label>
      <input
        id={inputId}
        className="reasonin"
        type="text"
        value={reason}
        disabled={sending}
        aria-describedby={metaId}
        onChange={(e) => { onEdit(); setReason(e.target.value) }}
      />
      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={reason}
        label="Hold to lift legal hold"
        small={`lifted by ${by(seat)} · sealed`}
        weight={WEIGHT.liftHold}
        named={{ act: `lift-${hold.hold_id}`, name: nameId, description: metaId }}
        onCommit={async () => {
          let ok = false
          await once(async () => {
            ok = await act(
              url,
              { reason },
              `Lifted legal hold ${hold.hold_id}.`,
              answer,
            )
          })
          return ok
        }}
      />
    </div>
  )
}

function PauseClockAct({
  clock,
  seat,
  act,
  onEdit,
  nameId,
  metaId,
}: {
  clock: RetentionClockItem
  seat: Seat
  act: ActFn
  onEdit: () => void
  nameId: string
  metaId: string
}) {
  const baseId = useId()
  const [cause, setCause] = useDraft(`retention:pause:cause:${clock.clock_id}`)
  const [reason, setReason] = useDraft(`retention:pause:reason:${clock.clock_id}`)
  const answer = useAct(setCause, setReason)
  const url = `/api/console/retention/clocks/${clock.clock_id}/pause`
  const [sending, once] = useInFlight(url)
  const selectedCause = cause || 'hold'
  const ready = hasVisibleCharacter(reason) && !sending

  return (
    <div className="escact">
      <label className="reasonlabel" htmlFor={`${baseId}-cause`}>
        Pause cause
      </label>
      <select
        id={`${baseId}-cause`}
        className="reasonin"
        value={selectedCause}
        disabled={sending}
        aria-describedby={metaId}
        onChange={(e) => { onEdit(); setCause(e.target.value) }}
      >
        {PAUSE_CAUSES.map(([v, l]) => (
          <option key={v} value={v}>{l}</option>
        ))}
      </select>
      <label className="reasonlabel" htmlFor={`${baseId}-reason`}>
        Why this clock is paused (required)
      </label>
      <input
        id={`${baseId}-reason`}
        className="reasonin"
        type="text"
        value={reason}
        disabled={sending}
        aria-describedby={metaId}
        onChange={(e) => { onEdit(); setReason(e.target.value) }}
      />
      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={`${selectedCause}|${reason}`}
        label="Hold to pause clock"
        small={`paused by ${by(seat)} · manual hold · sealed`}
        weight={WEIGHT.pauseClock}
        named={{ act: `pause-${clock.clock_id}`, name: nameId, description: metaId }}
        onCommit={async () => {
          let ok = false
          await once(async () => {
            ok = await act(
              url,
              { cause: selectedCause, reason },
              `Paused retention clock ${clock.clock_id}.`,
              answer,
            )
          })
          return ok
        }}
      />
    </div>
  )
}

function ResumeClockAct({
  clock,
  pause,
  seat,
  act,
  onEdit,
  nameId,
  metaId,
}: {
  clock: RetentionClockItem
  pause: OpenRetentionPause
  seat: Seat
  act: ActFn
  onEdit: () => void
  nameId: string
  metaId: string
}) {
  const inputId = useId()
  const [reason, setReason] = useDraft(`retention:resume:${pause.pause_id}`)
  const answer = useAct(setReason)
  const url = `/api/console/retention/clocks/${clock.clock_id}/resume`
  const [sending, once] = useInFlight(url)
  const ready = hasVisibleCharacter(reason) && !sending

  return (
    <div className="escact">
      <label className="reasonlabel" htmlFor={inputId}>
        Why this clock is resumed (required)
      </label>
      <input
        id={inputId}
        className="reasonin"
        type="text"
        value={reason}
        disabled={sending}
        aria-describedby={metaId}
        onChange={(e) => { onEdit(); setReason(e.target.value) }}
      />
      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={reason}
        label="Hold to resume clock"
        small={`resumed by ${by(seat)} · extends expiry · sealed`}
        weight={WEIGHT.resumeClock}
        named={{ act: `resume-${pause.pause_id}`, name: nameId, description: metaId }}
        onCommit={async () => {
          let ok = false
          await once(async () => {
            ok = await act(
              url,
              { reason, pause_id: pause.pause_id },
              `Resumed retention clock ${clock.clock_id}.`,
              answer,
            )
          })
          return ok
        }}
      />
    </div>
  )
}

type ReadSnapshot = {
  seat: string
  state: RetentionListing | 'hidden' | 'failed'
}

export function Retention({ seat }: { seat: Seat | null }) {
  const seatHandle = seat ? seat.handle : null
  const [read, setRead] = useState<ReadSnapshot | null>(null)
  const [said, setSaid] = useRefusal('retention:said')
  const [acted, markActed] = useActed('retention')
  const statusRef = useRef<HTMLParagraphElement | null>(null)
  const landAfterSuccess = useRef(false)
  const unmountedRef = useRef(false)
  const consoleRead = useConsoleRead()

  // Synchronous render-phase seat reset: zero 1-frame cross-seat leak
  if (read !== null && read.seat !== seatHandle) {
    setRead(null)
  }
  const currentRead = read !== null && read.seat === seatHandle ? read.state : null

  useEffect(() => {
    unmountedRef.current = false
    return () => {
      unmountedRef.current = true
    }
  }, [])

  useEffect(() => {
    if (!seatHandle) return
    let live = true
    consoleRead('/api/console/retention')
      .then(async (r) => {
        if (r.status === 401 || r.status === 403) {
          if (live) setRead({ seat: seatHandle, state: 'hidden' })
          return
        }
        if (!r.ok) throw new Error(String(r.status))
        const body: unknown = await r.json()
        if (!validListing(body)) throw new Error('incomplete')
        if (live) setRead({ seat: seatHandle, state: body })
      })
      .catch(() => {
        if (live) setRead({ seat: seatHandle, state: 'failed' })
      })
    return () => {
      live = false
    }
  }, [seatHandle, acted, consoleRead])

  useEffect(() => {
    if (!landAfterSuccess.current) return
    landAfterSuccess.current = false
    const at = document.activeElement
    if (!at || at === document.body) statusRef.current?.focus()
  }, [currentRead])

  const clearSaid = useCallback(() => setSaid(null), [setSaid])

  const act: ActFn = async (url, body, done, answer) => {
    setSaid(null)
    let r: Response
    try {
      r = answer(await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      }))
    } catch {
      if (!unmountedRef.current) setSaid('The retention act could not be sent.')
      return false
    }
    if (!r.ok) {
      if (!unmountedRef.current) {
        setSaid(
          REFUSED[r.status] || `The retention act was refused (${r.status}).`,
          authEpochOf(r),
        )
      }
      return false
    }
    // Notify SeatMemoryScope BEFORE checking unmount so remounting re-fetches!
    markActed()
    if (unmountedRef.current) return true
    setSaid(done)
    landAfterSuccess.current = true
    return true
  }

  if (!seat || currentRead === null || currentRead === 'hidden') return null

  return (
    <section className="holds" aria-label="Retention and legal holds">
      <div className="escwhat">
        <p className="esckick">
          Retention &amp; legal holds{' '}
          <span className="draft-mark">{DRAFT_MARK}</span>
        </p>
      </div>
      {said && (
        <p className="exportnote" role="status" tabIndex={-1} ref={statusRef}>
          {said}
        </p>
      )}
      {currentRead === 'failed' ? (
        <p className="escrefused" role="status">
          Institutional retention schedules, legal holds, and clocks could not be read from the server. Refresh before acting.
        </p>
      ) : (
        <>
          <div className="card esccard">
            <p className="escwho">Active retention schedule</p>
            {currentRead.active_policy ? (
              <p className="escmeta">
                Policy <span className="mono">{currentRead.active_policy.policy_ref}</span>
                {' · '}
                {formatDuration(currentRead.active_policy.retention_seconds)}
                {' · established by '}
                <span className="mono">{currentRead.active_policy.established_by}</span>
                {currentRead.active_policy.co_signed_by && (
                  <>
                    {' · co-signed by '}
                    <span className="mono">{currentRead.active_policy.co_signed_by}</span>
                  </>
                )}
              </p>
            ) : (
              <p className="esccalm">
                No active retention schedule established yet. Intake and the worker invent no duration until two authorized seats approve one.
              </p>
            )}
            {currentRead.policy_history.length > 0 && (
              <div className="esc">
                <p className="escmeta">Superseded schedules:</p>
                {currentRead.policy_history.map((pol) => (
                  <p key={pol.policy_id} className="escmeta">
                    <span className="mono">{pol.policy_ref}</span>
                    {' · '}
                    {formatDuration(pol.retention_seconds)}
                    {' · established by '}
                    <span className="mono">{pol.established_by}</span>
                    {pol.superseded_by && (
                      <>
                        {' · superseded by '}
                        <span className="mono">{pol.superseded_by}</span>
                      </>
                    )}
                  </p>
                ))}
              </div>
            )}
            {currentRead.can_manage_policy && (
              <ProposePolicyAct seat={seat} act={act} onEdit={clearSaid} />
            )}
          </div>

          <div className="card esccard">
            <p className="escwho">
              Pending schedule proposals (two-person approval required)
            </p>
            {currentRead.pending_proposals.length === 0 ? (
              <p className="esccalm">No pending retention schedule proposals.</p>
            ) : (
              currentRead.pending_proposals.map((p) => {
                const nameId = `proposal-ref-${p.proposal_id}`
                const metaId = `proposal-meta-${p.proposal_id}`
                const ownProposal = isSameSeat(p.proposed_by, seat.handle)
                return (
                  <article
                    key={p.proposal_id}
                    className="card esccard"
                    aria-labelledby={nameId}
                  >
                    <p className="escwho" id={nameId}>
                      Proposal <span className="mono">{p.policy_ref}</span>
                      {' · '}
                      {formatDuration(p.retention_seconds)}
                    </p>
                    <p className="escmeta" id={metaId}>
                      Proposed by <span className="mono">{p.proposed_by}</span>
                      {' · expires '}
                      <span className="mono">{p.expires_at}</span>
                      {' · reason: '}
                      {p.proposal_reason}
                    </p>
                    {ownProposal && (
                      <p className="escmeta">
                        Proposed by your seat — a second distinct authorized operator must co-sign or refuse.
                      </p>
                    )}
                    {currentRead.can_manage_policy && !ownProposal && (
                      <>
                        <CoSignProposalAct
                          proposal={p}
                          seat={seat}
                          act={act}
                          onEdit={clearSaid}
                          nameId={nameId}
                          metaId={metaId}
                        />
                        <RefuseProposalAct
                          proposal={p}
                          seat={seat}
                          act={act}
                          onEdit={clearSaid}
                          nameId={nameId}
                          metaId={metaId}
                        />
                      </>
                    )}
                    {currentRead.can_manage_policy && (
                      <RevokeProposalAct
                        proposal={p}
                        seat={seat}
                        act={act}
                        onEdit={clearSaid}
                        nameId={nameId}
                        metaId={metaId}
                      />
                    )}
                  </article>
                )
              })
            )}
          </div>

          <div className="card esccard">
            <p className="escwho">Active legal holds</p>
            {currentRead.can_manage_holds && (
              <PlaceLegalHoldAct seat={seat} act={act} onEdit={clearSaid} />
            )}
            {currentRead.legal_holds.length === 0 ? (
              <p className="esccalm">No active legal holds visible to this seat.</p>
            ) : (
              currentRead.legal_holds.map((h) => {
                const nameId = `hold-ref-${h.hold_id}`
                const metaId = `hold-meta-${h.hold_id}`
                return (
                  <article
                    key={h.hold_id}
                    className="card esccard"
                    aria-labelledby={nameId}
                  >
                    <p className="escwho" id={nameId}>
                      {formatScope(h.scope)}
                    </p>
                    <p className="escmeta" id={metaId}>
                      Hold <span className="mono">{h.hold_id}</span>
                      {' · placed by '}
                      <span className="mono">{h.placed_by}</span>
                      {' · at '}
                      <span className="mono">{h.placed_at}</span>
                    </p>
                    {currentRead.can_manage_holds && h.lifted_at === null && (
                      <LiftLegalHoldAct
                        hold={h}
                        seat={seat}
                        act={act}
                        onEdit={clearSaid}
                        nameId={nameId}
                        metaId={metaId}
                      />
                    )}
                  </article>
                )
              })
            )}
          </div>

          <div className="card esccard">
            <p className="escwho">Retention clocks &amp; manual pauses</p>
            {currentRead.clocks.length === 0 ? (
              <p className="esccalm">No report retention clocks visible to this seat.</p>
            ) : (
              currentRead.clocks.map((c) => {
                const nameId = `clock-ref-${c.clock_id}`
                const metaId = `clock-meta-${c.clock_id}`
                return (
                  <article
                    key={c.clock_id}
                    className="card esccard"
                    aria-labelledby={nameId}
                  >
                    <p className="escwho" id={nameId}>
                      Clock <span className="mono">{c.subject_ref}</span>
                      {' · '}
                      {c.state}
                      {c.shredded ? ' · content shredded' : ''}
                    </p>
                    <p className="escmeta" id={metaId}>
                      Policy <span className="mono">{c.policy_ref}</span>
                      {' · expires '}
                      <span className="mono">{c.expires_at}</span>
                    </p>
                    {c.open_pauses.map((pause) => (
                      <div key={pause.pause_id} className="esc">
                        <p className="escmeta">
                          {pause.is_worker_pause
                            ? 'Worker-managed pause (read-only)'
                            : 'Manual pause'}
                          {' · cause: '}
                          <span className="mono">{pause.cause}</span>
                          {pause.paused_by && (
                            <>
                              {' · by '}
                              <span className="mono">{pause.paused_by}</span>
                            </>
                          )}
                        </p>
                        {currentRead.can_manage_holds && !pause.is_worker_pause && !c.shredded && (
                          <ResumeClockAct
                            clock={c}
                            pause={pause}
                            seat={seat}
                            act={act}
                            onEdit={clearSaid}
                            nameId={nameId}
                            metaId={metaId}
                          />
                        )}
                      </div>
                    ))}
                    {currentRead.can_manage_holds && !c.shredded && (
                      <PauseClockAct
                        clock={c}
                        seat={seat}
                        act={act}
                        onEdit={clearSaid}
                        nameId={nameId}
                        metaId={metaId}
                      />
                    )}
                  </article>
                )
              })
            )}
          </div>
        </>
      )}
    </section>
  )
}
