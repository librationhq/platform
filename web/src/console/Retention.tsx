import { useCallback, useContext, useEffect, useId, useRef, useState } from 'react'

import {
  HOLD_MS,
  createHoldToSignStore,
  useHoldToSignCeremony,
  type HoldToSignStore,
} from './holdToSign'
import { hasVisibleCharacter } from './reason'
import {
  authEpochOf, Drafts, useAct, useActed, useConsoleRead, useDraft, useInFlight,
  useRefusal,
} from './session'
import { hasGenuinelyVisibleGlyph } from './visibleText'

// Issue 3743 (Founder Ruling B3): Retention Policies (two-human dual control),
// Legal Holds, and Retention Clock Pauses Quiet Cockpit panel.
//
// Routine operator labels only, under Founder Ruling F5 (`PANEL-SITTING-1`)
// carrying the single `DRAFT, not locked` mark in the section header.
// Silently hides on 401/403 for non-authorized operational seats (exact pattern
// of `RecordRequests.tsx`), fails closed on 500 or malformed payloads (DON'T 6),
// suppresses calm empty copy and stale mutation controls while a follow-up GET
// is in flight (DON'T 2), and delegates 100% of every irreversible signing
// ceremony (`HOLD_MS = 900`, `.holdring` with `data-safety-motion`, accessible
// `.confirmstep`, pointer/touch/keyboard watchers, layout-shift aborts, and
// remount-persistent suppression) to the shared `./holdToSign` module.

export { HOLD_MS }

const DRAFT_MARK = 'DRAFT, not locked'
const POLICY_REF_RE = /^[!-~]{1,128}$/
const COMMITMENT_HEX_RE = /^[0-9a-fA-F]{64}$/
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

const UNSAFE_ID_RE = /[\s/?#%\\]/

function safeId(v: unknown): v is string {
  return typeof v === 'string'
    && v.length > 0
    && v.trim() === v
    && v !== '.'
    && v !== '..'
    && !UNSAFE_ID_RE.test(v)
    && hasGenuinelyVisibleGlyph(v)
}

function isVisibleStr(v: unknown): v is string {
  return typeof v === 'string' && v.length > 0 && hasGenuinelyVisibleGlyph(v)
}

function isNullableStr(v: unknown): v is string | null {
  return v === null || typeof v === 'string'
}

function hasUniqueIds<T>(items: T[], getId: (item: T) => string): boolean {
  const seen = new Set<string>()
  for (const item of items) {
    const id = getId(item)
    if (seen.has(id)) return false
    seen.add(id)
  }
  return true
}

function isIsoDate(v: unknown): v is string {
  return typeof v === 'string' && v.length > 0 && !Number.isNaN(Date.parse(v))
}

function isNullableIsoDate(v: unknown): v is string | null {
  return v === null || isIsoDate(v)
}

function isBoundedInt(v: unknown, min: number, max: number): v is number {
  return typeof v === 'number' && Number.isInteger(v) && Number.isSafeInteger(v) && v >= min && v <= max
}

function isPolicy(v: unknown): v is RetentionPolicy {
  if (!isObject(v)) return false
  return safeId(v.policy_id)
    && isVisibleStr(v.data_class)
    && isVisibleStr(v.policy_ref)
    && isBoundedInt(v.retention_seconds, MIN_RETENTION_SECONDS, MAX_RETENTION_SECONDS)
    && isVisibleStr(v.established_by)
    && isIsoDate(v.established_at)
    && (v.superseded_at === undefined || isNullableIsoDate(v.superseded_at))
    && (v.superseded_by === undefined || v.superseded_by === null || isVisibleStr(v.superseded_by))
    && (v.co_signed_by === undefined || v.co_signed_by === null || isVisibleStr(v.co_signed_by))
    && (v.proposal_id === undefined || v.proposal_id === null || safeId(v.proposal_id))
}

function isProposal(v: unknown): v is RetentionPolicyProposal {
  if (!isObject(v)) return false
  return safeId(v.proposal_id)
    && isVisibleStr(v.data_class)
    && isVisibleStr(v.policy_ref)
    && isBoundedInt(v.retention_seconds, MIN_RETENTION_SECONDS, MAX_RETENTION_SECONDS)
    && typeof v.action_commitment === 'string'
    && COMMITMENT_HEX_RE.test(v.action_commitment)
    && isVisibleStr(v.state)
    && isVisibleStr(v.proposed_by)
    && typeof v.proposal_reason === 'string'
    && isIsoDate(v.proposed_at)
    && isBoundedInt(v.ttl_seconds, MIN_TTL_SECONDS, MAX_TTL_SECONDS)
    && isIsoDate(v.expires_at)
    && (v.co_signed_by === undefined || isNullableStr(v.co_signed_by))
    && (v.co_sign_reason === undefined || isNullableStr(v.co_sign_reason))
    && (v.co_signed_at === undefined || isNullableIsoDate(v.co_signed_at))
    && (v.decided_by === undefined || isNullableStr(v.decided_by))
    && (v.decision_reason === undefined || isNullableStr(v.decision_reason))
    && (v.decided_at === undefined || isNullableIsoDate(v.decided_at))
    && (v.resulting_policy_id === undefined || v.resulting_policy_id === null || safeId(v.resulting_policy_id))
}

function isValidHoldScope(v: unknown): v is LegalHoldScope {
  if (!isObject(v) || typeof v.kind !== 'string') return false
  if (v.kind === 'tenant' || v.kind === 'unknown') return true
  if (v.kind === 'card') return safeId(v.card_id)
  if (v.kind === 'report') return safeId(v.report_id)
  if (v.kind === 'person') {
    if (v.person_ref_redacted === true) {
      return v.person_ref === undefined
    }
    if (v.person_ref_redacted === false) {
      return isVisibleStr(v.person_ref)
    }
    return false
  }
  return false
}

function isLegalHold(v: unknown): v is LegalHoldItem {
  if (!isObject(v)) return false
  return safeId(v.hold_id)
    && isValidHoldScope(v.scope)
    && isVisibleStr(v.placed_by)
    && isIsoDate(v.placed_at)
    && isNullableIsoDate(v.lifted_at)
}

function isOpenPause(v: unknown): v is OpenRetentionPause {
  if (!isObject(v)) return false
  return safeId(v.pause_id)
    && isVisibleStr(v.cause)
    && isIsoDate(v.paused_at)
    && typeof v.is_worker_pause === 'boolean'
    && isNullableStr(v.paused_by)
}

function isClock(v: unknown): v is RetentionClockItem {
  if (!isObject(v)) return false
  return safeId(v.clock_id)
    && (v.card_id === null || safeId(v.card_id))
    && (v.report_id === null || safeId(v.report_id))
    && isVisibleStr(v.subject_ref)
    && isVisibleStr(v.data_class)
    && isVisibleStr(v.policy_ref)
    && isVisibleStr(v.state)
    && isIsoDate(v.expires_at)
    && (v.shredded === undefined || typeof v.shredded === 'boolean')
    && Array.isArray(v.open_pauses)
    && v.open_pauses.every(isOpenPause)
    && hasUniqueIds(v.open_pauses, (p) => p.pause_id)
}

function validListing(v: unknown): v is RetentionListing {
  if (!isObject(v)) return false
  if (
    !(v.active_policy === null || isPolicy(v.active_policy))
    || !Array.isArray(v.policy_history)
    || !v.policy_history.every(isPolicy)
    || !Array.isArray(v.pending_proposals)
    || !v.pending_proposals.every(isProposal)
    || !Array.isArray(v.legal_holds)
    || !v.legal_holds.every(isLegalHold)
    || !Array.isArray(v.clocks)
    || !v.clocks.every(isClock)
    || typeof v.can_manage_policy !== 'boolean'
    || typeof v.can_manage_holds !== 'boolean'
  ) {
    return false
  }
  if (
    !hasUniqueIds(v.policy_history, (p) => p.policy_id)
    || !hasUniqueIds(v.pending_proposals, (p) => p.proposal_id)
    || !hasUniqueIds(v.legal_holds, (h) => h.hold_id)
    || !hasUniqueIds(v.clocks, (c) => c.clock_id)
  ) {
    return false
  }
  const seenPauses = new Set<string>()
  for (const clock of v.clocks) {
    for (const pause of clock.open_pauses) {
      if (seenPauses.has(pause.pause_id)) return false
      seenPauses.add(pause.pause_id)
    }
  }
  return true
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

/** Shared hold-to-sign + accessible `.confirmstep` ceremony (`HOLD_MS = 900`),
 *  delegating 100% of hold physics, pointer/touch/keyboard watchers,
 *  layout-shift aborts, and remount-persistent suppression to `./holdToSign`. */
function HoldToSign({
  ready,
  sending,
  draftKey,
  seatEpoch,
  ceremonyKey,
  store,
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
  store: HoldToSignStore
  label: string
  small: string
  weight: string
  named?: Named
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
    store,
    restoreFocusOnRefusal: true,
    onCommit,
  })

  const confirmId = named ? `${named.act}-confirm` : undefined
  const cancelId = named ? `${named.act}-cancel` : undefined
  const describedBy = named && named.description ? `${named.description} ${weightId}` : weightId

  return (
    <div className="actrow">
      <button
        type="button"
        id={named ? named.act : undefined}
        className={`fill signhold${ceremony.holding ? ' holding' : ''}`}
        aria-labelledby={named ? `${named.name} ${named.act}` : undefined}
        aria-describedby={describedBy}
        {...ceremony.holdButtonProps}
      >
        {label}
        <small>{small}</small>
        <span className="holdring" data-safety-motion aria-hidden="true" />
      </button>
      <span className="wnote" id={weightId}>{weight}</span>
      {ceremony.confirming && (
        <div
          role="group"
          aria-label={named ? undefined : CONFIRM(label)}
          aria-labelledby={named && confirmId ? `${named.name} ${confirmId}` : undefined}
          aria-describedby={describedBy}
          className="confirmstep"
          {...ceremony.confirmStepProps}
        >
          <small>{small}</small>{' '}
          <button
            type="button"
            className="fill"
            id={confirmId}
            aria-labelledby={named && confirmId ? `${named.name} ${confirmId}` : undefined}
            aria-describedby={describedBy}
            {...ceremony.confirmButtonProps}
          >
            {CONFIRM(label)}
          </button>{' '}
          <button
            type="button"
            className="quiet"
            id={cancelId}
            aria-labelledby={named && cancelId ? `${named.name} ${cancelId}` : undefined}
            {...ceremony.cancelButtonProps}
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
  seatEpoch,
  store,
  act,
  onEdit,
}: {
  seat: Seat
  seatEpoch: number
  store: HoldToSignStore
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
        draftKey={JSON.stringify([policyRef, durationRaw, ttlRaw, reason])}
        seatEpoch={seatEpoch}
        ceremonyKey="retention:propose"
        store={store}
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
  seatEpoch,
  store,
  act,
  onEdit,
  idPrefix,
  nameId,
  metaId,
}: {
  proposal: RetentionPolicyProposal
  seat: Seat
  seatEpoch: number
  store: HoldToSignStore
  act: ActFn
  onEdit: () => void
  idPrefix: string
  nameId: string
  metaId: string
}) {
  const inputId = useId()
  const [reason, setReason] = useDraft(`retention:cosign:${proposal.proposal_id}`)
  const answer = useAct(setReason)
  const url = `/api/console/retention/policies/proposals/${encodeURIComponent(proposal.proposal_id)}/co-sign`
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
        draftKey={JSON.stringify([
          proposal.proposal_id,
          proposal.action_commitment,
          proposal.policy_ref,
          proposal.retention_seconds,
          reason,
        ])}
        seatEpoch={seatEpoch}
        ceremonyKey={`retention:cosign:${proposal.proposal_id}`}
        store={store}
        label="Hold to co-sign proposal"
        small={`co-signed by ${by(seat)} · establishes schedule · sealed`}
        weight={WEIGHT.coSign}
        named={{ act: `${idPrefix}-cosign-${proposal.proposal_id}`, name: nameId, description: metaId }}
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
  seatEpoch,
  store,
  act,
  onEdit,
  idPrefix,
  nameId,
  metaId,
}: {
  proposal: RetentionPolicyProposal
  seat: Seat
  seatEpoch: number
  store: HoldToSignStore
  act: ActFn
  onEdit: () => void
  idPrefix: string
  nameId: string
  metaId: string
}) {
  const inputId = useId()
  const [reason, setReason] = useDraft(`retention:refuse:${proposal.proposal_id}`)
  const answer = useAct(setReason)
  const url = `/api/console/retention/policies/proposals/${encodeURIComponent(proposal.proposal_id)}/refuse`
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
        draftKey={JSON.stringify([proposal.proposal_id, proposal.policy_ref, reason])}
        seatEpoch={seatEpoch}
        ceremonyKey={`retention:refuse:${proposal.proposal_id}`}
        store={store}
        label="Hold to refuse proposal"
        small={`refused by ${by(seat)} · terminal · sealed`}
        weight={WEIGHT.refuse}
        named={{ act: `${idPrefix}-refuse-${proposal.proposal_id}`, name: nameId, description: metaId }}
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
  seatEpoch,
  store,
  act,
  onEdit,
  idPrefix,
  nameId,
  metaId,
}: {
  proposal: RetentionPolicyProposal
  seat: Seat
  seatEpoch: number
  store: HoldToSignStore
  act: ActFn
  onEdit: () => void
  idPrefix: string
  nameId: string
  metaId: string
}) {
  const inputId = useId()
  const [reason, setReason] = useDraft(`retention:revoke:${proposal.proposal_id}`)
  const answer = useAct(setReason)
  const url = `/api/console/retention/policies/proposals/${encodeURIComponent(proposal.proposal_id)}/revoke`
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
        draftKey={JSON.stringify([proposal.proposal_id, proposal.policy_ref, reason])}
        seatEpoch={seatEpoch}
        ceremonyKey={`retention:revoke:${proposal.proposal_id}`}
        store={store}
        label="Hold to revoke proposal"
        small={`revoked by ${by(seat)} · withdrawn · sealed`}
        weight={WEIGHT.revoke}
        named={{ act: `${idPrefix}-revoke-${proposal.proposal_id}`, name: nameId, description: metaId }}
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
  seatEpoch,
  store,
  act,
  onEdit,
}: {
  seat: Seat
  seatEpoch: number
  store: HoldToSignStore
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
        draftKey={JSON.stringify([kind, targetVal, reason])}
        seatEpoch={seatEpoch}
        ceremonyKey="retention:hold:place"
        store={store}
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
  seatEpoch,
  store,
  act,
  onEdit,
  idPrefix,
  nameId,
  metaId,
}: {
  hold: LegalHoldItem
  seat: Seat
  seatEpoch: number
  store: HoldToSignStore
  act: ActFn
  onEdit: () => void
  idPrefix: string
  nameId: string
  metaId: string
}) {
  const inputId = useId()
  const [reason, setReason] = useDraft(`retention:lift:${hold.hold_id}`)
  const answer = useAct(setReason)
  const url = `/api/console/retention/legal-holds/${encodeURIComponent(hold.hold_id)}/lift`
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
        draftKey={JSON.stringify([hold.hold_id, reason])}
        seatEpoch={seatEpoch}
        ceremonyKey={`retention:hold:lift:${hold.hold_id}`}
        store={store}
        label="Hold to lift legal hold"
        small={`lifted by ${by(seat)} · sealed`}
        weight={WEIGHT.liftHold}
        named={{ act: `${idPrefix}-lift-${hold.hold_id}`, name: nameId, description: metaId }}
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
  seatEpoch,
  store,
  act,
  onEdit,
  idPrefix,
  nameId,
  metaId,
}: {
  clock: RetentionClockItem
  seat: Seat
  seatEpoch: number
  store: HoldToSignStore
  act: ActFn
  onEdit: () => void
  idPrefix: string
  nameId: string
  metaId: string
}) {
  const baseId = useId()
  const [cause, setCause] = useDraft(`retention:pause:cause:${clock.clock_id}`)
  const [reason, setReason] = useDraft(`retention:pause:reason:${clock.clock_id}`)
  const answer = useAct(setCause, setReason)
  const url = `/api/console/retention/clocks/${encodeURIComponent(clock.clock_id)}/pause`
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
        draftKey={JSON.stringify([clock.clock_id, selectedCause, reason])}
        seatEpoch={seatEpoch}
        ceremonyKey={`retention:clock:pause:${clock.clock_id}`}
        store={store}
        label="Hold to pause clock"
        small={`paused by ${by(seat)} · manual hold · sealed`}
        weight={WEIGHT.pauseClock}
        named={{ act: `${idPrefix}-pause-${clock.clock_id}`, name: nameId, description: metaId }}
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
  seatEpoch,
  store,
  act,
  onEdit,
  idPrefix,
  nameId,
  metaId,
}: {
  clock: RetentionClockItem
  pause: OpenRetentionPause
  seat: Seat
  seatEpoch: number
  store: HoldToSignStore
  act: ActFn
  onEdit: () => void
  idPrefix: string
  nameId: string
  metaId: string
}) {
  const inputId = useId()
  const [reason, setReason] = useDraft(`retention:resume:${pause.pause_id}`)
  const answer = useAct(setReason)
  const url = `/api/console/retention/clocks/${encodeURIComponent(clock.clock_id)}/resume`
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
        draftKey={JSON.stringify([clock.clock_id, pause.pause_id, reason])}
        seatEpoch={seatEpoch}
        ceremonyKey={`retention:clock:resume:${clock.clock_id}:${pause.pause_id}`}
        store={store}
        label="Hold to resume clock"
        small={`resumed by ${by(seat)} · extends expiry · sealed`}
        weight={WEIGHT.resumeClock}
        named={{ act: `${idPrefix}-resume-${pause.pause_id}`, name: nameId, description: metaId }}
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
  epoch: number
  acted: number
  state: RetentionListing | 'hidden' | 'failed'
}

export function Retention({ seat }: { seat: Seat | null }) {
  const panelId = useId()
  const seatHandle = seat ? seat.handle : null
  const drafts = useContext(Drafts)
  const [read, setRead] = useState<ReadSnapshot | null>(null)
  const [saidState, setSaid] = useRefusal('retention:said')
  const [actedState, markActed] = useActed('retention')
  const [lastSeat, setLastSeat] = useState<string | null>(seatHandle)
  const [lastDrafts, setLastDrafts] = useState(drafts)
  const [seatEpoch, setSeatEpoch] = useState(0)
  const seatEpochRef = useRef(0)
  const [ceremonyStore, setCeremonyStore] = useState<HoldToSignStore>(() => createHoldToSignStore())
  const ceremonyStoreDisposedRef = useRef(false)
  const statusRef = useRef<HTMLParagraphElement | null>(null)
  const failedRef = useRef<HTMLParagraphElement | null>(null)
  const refreshBtnRef = useRef<HTMLButtonElement | null>(null)
  const landAfterSuccessEpochRef = useRef<number | null>(null)
  const landOnRefreshEpochRef = useRef<number | null>(null)
  const presentedSaidRef = useRef<string | null>(null)
  const unmountedRef = useRef(false)
  const consoleRead = useConsoleRead()

  // Synchronous render-phase seat & DraftStore reset: zero 1-frame stale read or cross-seat leak
  let activeSeatEpoch = seatEpoch
  if (lastSeat !== seatHandle || lastDrafts !== drafts) {
    activeSeatEpoch = seatEpoch + 1
    setLastSeat(seatHandle)
    setLastDrafts(drafts)
    setSeatEpoch(activeSeatEpoch)
    if (read !== null) setRead(null)
    if (!drafts && saidState !== null) setSaid(null)
    landAfterSuccessEpochRef.current = null
    landOnRefreshEpochRef.current = null
    presentedSaidRef.current = null
  } else if (read !== null && (read.seat !== seatHandle || read.epoch !== activeSeatEpoch)) {
    setRead(null)
  }
  seatEpochRef.current = activeSeatEpoch

  useEffect(() => {
    if (ceremonyStoreDisposedRef.current) {
      ceremonyStoreDisposedRef.current = false
      setCeremonyStore(createHoldToSignStore())
      return
    }
    return () => {
      ceremonyStoreDisposedRef.current = true
      ceremonyStore.dispose()
    }
  }, [ceremonyStore])
  const said = drafts
    ? drafts.refusal('retention:said')
    : (lastSeat === seatHandle ? saidState : null)
  const acted = drafts ? drafts.acted('retention') : actedState
  const currentRead = read !== null
    && read.seat === seatHandle
    && read.epoch === activeSeatEpoch
    ? read.state
    : null
  // F1 / P0-6: synchronously true while initial read is in flight or after markActed() until the follow-up GET settles
  const reReadPending = read === null
    || read.seat !== seatHandle
    || read.epoch !== activeSeatEpoch
    || read.acted !== acted

  useEffect(() => {
    unmountedRef.current = false
    return () => {
      unmountedRef.current = true
    }
  }, [])

  useEffect(() => {
    if (!drafts || !seatHandle || !said) {
      presentedSaidRef.current = null
      return
    }
    const healthySettled = !reReadPending
      && currentRead !== null
      && currentRead !== 'failed'
      && currentRead !== 'hidden'
    if (healthySettled) {
      presentedSaidRef.current = said
    }
  }, [drafts, seatHandle, said, reReadPending, currentRead])

  useEffect(() => {
    if (!drafts || !seatHandle) return
    return () => {
      const presented = presentedSaidRef.current
      presentedSaidRef.current = null
      if (presented !== null && drafts.refusal('retention:said') === presented) {
        drafts.setRefusal('retention:said', null)
      }
    }
  }, [drafts, seatHandle])

  useEffect(() => {
    if (!seatHandle) return
    let live = true
    const fetchEpoch = activeSeatEpoch
    consoleRead('/api/console/retention')
      .then(async (r) => {
        if (r.status === 401 || r.status === 403) {
          if (live) setRead({ seat: seatHandle, epoch: fetchEpoch, acted, state: 'hidden' })
          return
        }
        if (!r.ok) throw new Error(String(r.status))
        const body: unknown = await r.json()
        if (!validListing(body)) throw new Error('incomplete')
        if (live) setRead({ seat: seatHandle, epoch: fetchEpoch, acted, state: body })
      })
      .catch(() => {
        if (live) setRead({ seat: seatHandle, epoch: fetchEpoch, acted, state: 'failed' })
      })
    return () => {
      live = false
    }
  }, [seatHandle, activeSeatEpoch, acted, consoleRead])

  useEffect(() => {
    if (reReadPending) return
    const at = document.activeElement
    const lost = !at || at === document.body
    const successTarget = landAfterSuccessEpochRef.current
    if (successTarget !== null && acted >= successTarget) {
      landAfterSuccessEpochRef.current = null
      if (lost) {
        if (statusRef.current) statusRef.current.focus()
        else if (failedRef.current) failedRef.current.focus()
        else refreshBtnRef.current?.focus()
      }
      return
    }
    const refreshTarget = landOnRefreshEpochRef.current
    if (refreshTarget !== null && acted >= refreshTarget) {
      landOnRefreshEpochRef.current = null
      if (currentRead === 'failed' || currentRead === 'hidden' || currentRead === null) {
        if (lost || at === refreshBtnRef.current) {
          failedRef.current?.focus()
        }
      } else if (lost) {
        refreshBtnRef.current?.focus()
      }
    }
  }, [currentRead, reReadPending, acted, said])

  const clearSaid = useCallback(() => {
    presentedSaidRef.current = null
    setSaid(null)
  }, [setSaid])

  const act: ActFn = async (url, body, done, answer) => {
    const startEpoch = seatEpochRef.current
    const startActed = acted
    presentedSaidRef.current = null
    setSaid(null)
    let r: Response
    try {
      r = answer(await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      }))
    } catch {
      if (seatEpochRef.current !== startEpoch) return false
      // P1-6: persist refusal into SeatMemoryScope even if unmounted while in flight
      setSaid('The retention act could not be sent.')
      return false
    }
    if (seatEpochRef.current !== startEpoch) {
      return r.ok
    }
    if (!r.ok) {
      // P1-6 & R3 P1-R2-3: persist refusal BEFORE unmount check, refresh on
      // 403/404/409, and land focus on statusRef once re-read settles.
      setSaid(
        REFUSED[r.status] || `The retention act was refused (${r.status}).`,
        authEpochOf(r),
      )
      if (r.status === 403 || r.status === 404 || r.status === 409) {
        if (!unmountedRef.current) landAfterSuccessEpochRef.current = startActed + 1
        markActed()
      }
      return false
    }
    // Notify SeatMemoryScope BEFORE checking unmount so remounting re-fetches!
    markActed()
    setSaid(done)
    if (unmountedRef.current) return true
    landAfterSuccessEpochRef.current = startActed + 1
    return true
  }

  // F2: silently hide for unauthorized seats with no active notice, but never
  // erase an active confirmed 200 OK confirmation or 409 refusal on a failed/403 re-read.
  if (!seat || (!said && (currentRead === null || currentRead === 'hidden'))) return null

  return (
    <section className="holds" aria-label="Retention and legal holds">
      <div className="escwhat">
        <p className="esckick">
          Retention &amp; legal holds{' '}
          <span className="draft-mark">{DRAFT_MARK}</span>
        </p>
        <div className="actrow">
          <button
            type="button"
            className="quiet"
            ref={refreshBtnRef}
            aria-disabled={reReadPending || undefined}
            onClick={() => {
              if (reReadPending) return
              landOnRefreshEpochRef.current = acted + 1
              clearSaid()
              markActed()
            }}
          >
            Refresh
          </button>
        </div>
      </div>
      {said && (
        <p className="exportnote" role="status" tabIndex={-1} ref={statusRef}>
          {said}
        </p>
      )}
      {reReadPending ? (
        <p className="exportnote" role="status">
          Refreshing institutional retention schedules, legal holds, and clocks…
        </p>
      ) : currentRead === 'failed' || currentRead === 'hidden' || currentRead === null ? (
        <p className="escrefused" role="status" tabIndex={-1} ref={failedRef}>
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
              <ProposePolicyAct
                seat={seat}
                seatEpoch={activeSeatEpoch}
                store={ceremonyStore}
                act={act}
                onEdit={clearSaid}
              />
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
                const nameId = `${panelId}-proposal-ref-${p.proposal_id}`
                const metaId = `${panelId}-proposal-meta-${p.proposal_id}`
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
                          seatEpoch={activeSeatEpoch}
                          store={ceremonyStore}
                          act={act}
                          onEdit={clearSaid}
                          idPrefix={panelId}
                          nameId={nameId}
                          metaId={metaId}
                        />
                        <RefuseProposalAct
                          proposal={p}
                          seat={seat}
                          seatEpoch={activeSeatEpoch}
                          store={ceremonyStore}
                          act={act}
                          onEdit={clearSaid}
                          idPrefix={panelId}
                          nameId={nameId}
                          metaId={metaId}
                        />
                      </>
                    )}
                    {currentRead.can_manage_policy && (
                      <RevokeProposalAct
                        proposal={p}
                        seat={seat}
                        seatEpoch={activeSeatEpoch}
                        store={ceremonyStore}
                        act={act}
                        onEdit={clearSaid}
                        idPrefix={panelId}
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
              <PlaceLegalHoldAct
                seat={seat}
                seatEpoch={activeSeatEpoch}
                store={ceremonyStore}
                act={act}
                onEdit={clearSaid}
              />
            )}
            {currentRead.legal_holds.length === 0 ? (
              <p className="esccalm">No active legal holds visible to this seat.</p>
            ) : (
              currentRead.legal_holds.map((h) => {
                const nameId = `${panelId}-hold-ref-${h.hold_id}`
                const metaId = `${panelId}-hold-meta-${h.hold_id}`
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
                        seatEpoch={activeSeatEpoch}
                        store={ceremonyStore}
                        act={act}
                        onEdit={clearSaid}
                        idPrefix={panelId}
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
                const nameId = `${panelId}-clock-ref-${c.clock_id}`
                const metaId = `${panelId}-clock-meta-${c.clock_id}`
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
                            seatEpoch={activeSeatEpoch}
                            store={ceremonyStore}
                            act={act}
                            onEdit={clearSaid}
                            idPrefix={panelId}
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
                        seatEpoch={activeSeatEpoch}
                        store={ceremonyStore}
                        act={act}
                        onEdit={clearSaid}
                        idPrefix={panelId}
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
