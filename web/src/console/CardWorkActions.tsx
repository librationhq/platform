import { useCallback, useContext, useEffect, useId, useRef, useState } from 'react'

import {
  createHoldToSignStore,
  HOLD_MS,
  useHoldToSignCeremony,
  type HoldToSignStore,
} from './holdToSign'
import { hasVisibleCharacter } from './reason'
import {
  authEpochOf, Drafts, tagAuthError, useAct, useActed, useConsoleRead, useDraft,
  useInFlight, useRefusal, useSeatMemory,
} from './session'
import type { DraftStore } from './session'
import { hasGenuinelyVisibleGlyph, visibleOrFallback } from './visibleText'

// Wave K (issue 3748 Group 1): Quiet Cockpit card-scoped triage, routing,
// disposition, verification, ride-back, and work-order close controls.
//
// Routine operator labels under Founder Ruling B2 + Standing F5 carrying a
// single `DRAFT, not locked` mark. Every committing control delegates its
// hold-to-sign ceremony (`HOLD_MS = 900`, ink ring with `data-safety-motion`)
// and issue 961 accessible confirm step (`Enter` or short click ->
// Confirm/Cancel) to shared `web/src/console/holdToSign.ts`, paired with
// `useDraft` emptied by `useAct` on 2xx only, `useInFlight` single-flight
// disarming, and `hasVisibleCharacter` from `./reason`.

export { HOLD_MS }

const DRAFT_MARK = 'DRAFT, not locked'

/** All 36 routing taxonomy leaves from `db/migrations/0005_releases.sql` (D-058). */
export const TAXONOMY_LEAVES: ReadonlyArray<string> = [
  'access.vertical_transport',
  'access.entrance',
  'access.route',
  'access.parking',
  'access.transit_boarding',
  'access.wayfinding',
  'utility.electric_power',
  'utility.lighting',
  'utility.domestic_water',
  'utility.hot_water',
  'utility.sanitary',
  'utility.thermal',
  'utility.ventilation_air',
  'utility.fuel_gas',
  'utility.network_communications',
  'utility.building_controls',
  'utility.central_distribution',
  'condition.water_intrusion',
  'condition.structural_envelope',
  'condition.surface_obstruction',
  'condition.environmental',
  'condition.security_hardware',
  'condition.life_safety_system',
  'condition.information',
  'condition.pest',
  'condition.hazardous_material',
  'service.transit',
  'service.parking',
  'service.space_availability',
  'service.residential',
  'service.research_critical',
  'service.event',
  'service.custodial',
  'service.waste',
  'service.grounds',
  'service.food_operations',
]

/** U4 urgency bands accepted by `RatifyIn` (`console_api.py:1263`). */
export const URGENCY_BANDS = ['routine', 'elevated', 'urgent', 'critical'] as const
export type UrgencyBand = (typeof URGENCY_BANDS)[number]

/** All 6 ratified attestation reason codes from `db/migrations/0005_releases.sql:256-261`. */
export const ATTESTATION_REASON_CODES: ReadonlyArray<readonly [string, string]> = [
  ['no_affected_person_identified', 'No affected person identified'],
  ['affected_people_unreachable', 'Affected people unreachable'],
  ['contact_would_create_safety_or_privacy_risk', 'Contact would create safety or privacy risk'],
  ['effect_requires_instrumented_or_regulated_test', 'Effect requires instrumented or regulated test'],
  ['pre_service_no_person_yet', 'Pre-service (no person yet)'],
  ['reporter_declined_and_no_sample_population', 'Reporter declined and no sample population'],
]

/** Closed work-order close causes from `packages/spine/workorder/store.py` (`CLOSE_CAUSES`). */
export const CLOSE_CAUSES: ReadonlyArray<readonly [string, string]> = [
  ['done', 'done — work finished (walks resolve_work_done)'],
  ['released', 'released — lease released only (does not walk resolve_work_done)'],
  ['cancelled', 'cancelled — work will not be done (does not walk resolve_work_done)'],
]

/** Orders that never crossed: `workorder/store.py::close_work_order` takes only `released` for these. */
const NEVER_CROSSED_WO_STATES: ReadonlySet<string> = new Set(['draft', 'pushed', 'push_failed'])
export const CLOSABLE_WO_STATES: ReadonlySet<string> = new Set(['linked', 'status_synced', ...NEVER_CROSSED_WO_STATES])

const TAXONOMY_SET = new Set<string>(TAXONOMY_LEAVES)
const URGENCY_SET = new Set<string>(URGENCY_BANDS)
const ATTESTATION_CODE_SET = new Set<string>(ATTESTATION_REASON_CODES.map(([code]) => code))

const isUrgencyBand = (v: string): v is UrgencyBand => URGENCY_SET.has(v)
const isAttestationReasonCode = (v: string): boolean => ATTESTATION_CODE_SET.has(v)
const isClosableWorkOrder = (w: WorkOrderItem): boolean => CLOSABLE_WO_STATES.has(w.state)

export type Seat = { handle: string; display_name?: string }

export type WorkOrderItem = {
  wo_id: string
  state: string
  created_at: string
  local_close_causes: string[]
  abandoned: boolean
}

type Named = { act: string; name: string; description: string }

const CONFIRM = (label: string) => `Confirm: ${label.replace(/^Hold to /, '')}`
const CANCEL = 'Cancel'
const by = (seat: Seat) => {
  const display = typeof seat.display_name === 'string' ? seat.display_name : ''
  const handle = typeof seat.handle === 'string' ? seat.handle : ''
  return visibleOrFallback(display, visibleOrFallback(handle, 'operator'))
}

const isObject = (v: unknown): v is Record<string, unknown> =>
  v !== null && typeof v === 'object' && !Array.isArray(v)
const isText = (v: unknown): v is string => typeof v === 'string'

type WorkActionBanner = { kind: 'acted'; seq: number; message: string }

function bannerKey(cardId: string): string {
  return `cwa:banner:${cardId}`
}

function parseBanner(raw: string | null): WorkActionBanner | null {
  if (!raw) return null
  try {
    const parsed: unknown = JSON.parse(raw)
    if (!isObject(parsed)) return null
    if (
      parsed.kind === 'acted'
      && typeof parsed.seq === 'number'
      && Number.isInteger(parsed.seq)
      && parsed.seq >= 1
      && typeof parsed.message === 'string'
      && parsed.message.length > 0
    ) {
      return { kind: 'acted', seq: parsed.seq, message: parsed.message }
    }
    return null
  } catch {
    return null
  }
}

function serializeBanner(banner: WorkActionBanner | null): string | null {
  return banner ? JSON.stringify(banner) : null
}

export function safeId(v: unknown): v is string {
  if (!isText(v) || !hasGenuinelyVisibleGlyph(v)) return false
  const trimmed = v.trim()
  return (
    trimmed.length > 0
    && !/\s/.test(v)
    && trimmed !== '.'
    && trimmed !== '..'
    && !trimmed.includes('/')
    && !trimmed.includes('\\')
  )
}

function parseWorkOrders(v: unknown, cardId: string): WorkOrderItem[] | null {
  if (!safeId(cardId) || !isObject(v) || v.card_id !== cardId.toLowerCase() || !Array.isArray(v.work_orders)) {
    return null
  }
  const out: WorkOrderItem[] = []
  const seen = new Set<string>()
  for (const item of v.work_orders) {
    if (
      !isObject(item)
      || !safeId(item.wo_id)
      || seen.has(item.wo_id)
      || !isText(item.state)
      || !isText(item.created_at)
      || !Array.isArray(item.local_close_causes)
      || !item.local_close_causes.every(isText)
      || typeof item.abandoned !== 'boolean'
    ) {
      return null
    }
    seen.add(item.wo_id)
    out.push({
      wo_id: item.wo_id,
      state: item.state,
      created_at: item.created_at,
      local_close_causes: item.local_close_causes,
      abandoned: item.abandoned,
    })
  }
  return out
}

/** One act's POST: surfaces string `detail` or structured `detail.message`
 *  verbatim, falling back safely on validation lists, blank text, or blank
 *  transport rejections (DON'T 6). */
const errorHttpStatus = new WeakMap<Error, number>()

async function post(
  endpoint: string,
  body: unknown,
  fallback: string,
  answer: (r: Response) => Response,
): Promise<void> {
  let raw: Response
  try {
    raw = await fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    })
  } catch (err) {
    const rawMsg = err instanceof Error ? err.message : ''
    throw new Error(visibleOrFallback(rawMsg, fallback))
  }
  const r = answer(raw)
  if (!r.ok) {
    const parsed = await r.json().catch(() => null)
    try {
      const detail = typeof parsed?.detail === 'string'
        ? parsed.detail
        : parsed?.detail !== null
          && typeof parsed?.detail === 'object'
          && !Array.isArray(parsed.detail)
          && typeof (parsed.detail as { message?: unknown }).message === 'string'
          ? (parsed.detail as { message: string }).message
          : null
      throw new Error(detail || `${fallback} (${r.status})`)
    } catch (err) {
      const next = new Error(visibleOrFallback((err as Error).message, `${fallback} (${r.status})`))
      errorHttpStatus.set(next, r.status)
      tagAuthError(next, r)
      throw next
    }
  }
}

/** Shared hold-to-sign + accessible two-step confirm ceremony delegating 100%
 *  to `web/src/console/holdToSign.ts` (`HOLD_MS = 900`). */
function HoldToSign({
  ready,
  sending,
  draftKey,
  ceremonyKey,
  seatEpoch,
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
  ceremonyKey: string
  seatEpoch: number
  store: HoldToSignStore
  label: string
  small: string
  weight: string
  named: Named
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
    onCommit,
  })

  const confirmId = `${named.act}-confirm`
  return (
    <div className="actrow">
      <button
        type="button"
        id={named.act}
        className={`fill signhold${ceremony.holding ? ' holding' : ''}`}
        aria-labelledby={`${named.name} ${named.act}`}
        aria-describedby={`${named.description} ${weightId}`}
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
          aria-labelledby={`${named.name} ${confirmId}`}
          aria-describedby={named.description}
          className="confirmstep"
          {...ceremony.confirmStepProps}
        >
          <small>{small}</small>{' '}
          <button
            type="button"
            className="fill"
            id={confirmId}
            aria-labelledby={`${named.name} ${confirmId}`}
            aria-describedby={named.description}
            {...ceremony.confirmButtonProps}
          >
            {CONFIRM(label)}
          </button>{' '}
          <button
            type="button"
            className="quiet"
            {...ceremony.cancelButtonProps}
          >
            {CANCEL}
          </button>
        </div>
      )}
    </div>
  )
}

/** Control 1: Ratify triage — `POST /api/console/cards/{card_id}/ratify`. */
function RatifyTriageAct({
  cardId,
  seat,
  seatEpoch,
  ceremonyStore,
  onClearStatus,
  onActed,
}: {
  cardId: string
  seat: Seat
  seatEpoch: number
  ceremonyStore: HoldToSignStore
  onClearStatus: (forCardId: string, forSeatHandle: string) => void
  onActed: (forCardId: string, forSeatHandle: string, message: string) => void
}) {
  const endpoint = `/api/console/cards/${encodeURIComponent(cardId)}/ratify`
  const [issueClass, setIssueClass] = useDraft(`cwa:ratify:class:${cardId}`)
  const [entityRef, setEntityRef] = useDraft(`cwa:ratify:entity:${cardId}`)
  const [urgency, setUrgency] = useDraft(`cwa:ratify:urgency:${cardId}`)
  const [safetyAdjacent, setSafetyAdjacent] = useDraft(`cwa:ratify:safety:${cardId}`)
  const [reason, setReason] = useDraft(`cwa:ratify:reason:${cardId}`)
  const answer = useAct(setIssueClass, setEntityRef, setUrgency, setSafetyAdjacent, setReason)
  const [sending, once] = useInFlight(endpoint)
  const [refused, setRefused] = useRefusal(endpoint)

  const ready = hasVisibleCharacter(reason)
    && hasVisibleCharacter(issueClass)
    && TAXONOMY_SET.has(issueClass)
    && hasVisibleCharacter(entityRef)
    && isUrgencyBand(urgency)
    && (safetyAdjacent === 'yes' || safetyAdjacent === 'no')

  async function submit(): Promise<boolean> {
    const targetCardId = cardId
    const targetSeatHandle = seat.handle
    setRefused(null)
    onClearStatus(targetCardId, targetSeatHandle)
    try {
      await post(
        endpoint,
        {
          issue_class: issueClass,
          entity_ref: entityRef,
          urgency,
          safety_adjacent: safetyAdjacent === 'yes',
          reason,
        },
        'triage ratification was refused',
        answer,
      )
      onActed(targetCardId, targetSeatHandle, `Triage ratified on card ${targetCardId}.`)
      return true
    } catch (err) {
      const rawMsg = err instanceof Error ? err.message : ''
      setRefused(visibleOrFallback(rawMsg, 'triage ratification was refused'), authEpochOf(err))
      return false
    }
  }

  async function commit(): Promise<boolean> {
    let ok = false
    await once(async () => { ok = await submit() })
    return ok
  }

  const baseId = useId()
  const whoId = `${baseId}-cwa-ratify-who`
  const metaId = `${baseId}-cwa-ratify-meta`
  const classLabelId = `${baseId}-cwa-ratify-class-label`
  const classId = `${baseId}-cwa-ratify-class`
  const entityLabelId = `${baseId}-cwa-ratify-entity-label`
  const entityId = `${baseId}-cwa-ratify-entity`
  const urgencyLabelId = `${baseId}-cwa-ratify-urgency-label`
  const urgencyId = `${baseId}-cwa-ratify-urgency`
  const safetyLabelId = `${baseId}-cwa-ratify-safety-label`
  const safetyId = `${baseId}-cwa-ratify-safety`
  const reasonLabelId = `${baseId}-cwa-ratify-reason-label`
  const reasonId = `${baseId}-cwa-ratify-reason`
  const actId = `${baseId}-cwa-ratify-act`

  return (
    <div className="esc">
      <div className="esckick">triage</div>
      <div className="escwho" id={whoId}>Ratify triage</div>
      <div className="escmeta" id={metaId}>
        Confirms issue class, resolved entity, urgency band, and safety-adjacent flag so routing can proceed.
      </div>
      <div className="escact">
        <label className="reasonlabel" htmlFor={classId} id={classLabelId}>
          Issue class (taxonomy leaf)
        </label>
        <select
          id={classId}
          className="reasonin"
          value={issueClass}
          disabled={sending}
          aria-labelledby={`${whoId} ${classLabelId}`}
          aria-describedby={metaId}
          onChange={(ev) => { setRefused(null); onClearStatus(cardId, seat.handle); setIssueClass(ev.target.value) }}
        >
          <option value="">Choose an issue class</option>
          {TAXONOMY_LEAVES.map((leaf) => <option key={leaf} value={leaf}>{leaf}</option>)}
        </select>

        <label className="reasonlabel" htmlFor={entityId} id={entityLabelId}>
          Entity reference
        </label>
        <input
          id={entityId}
          className="reasonin"
          value={entityRef}
          disabled={sending}
          aria-labelledby={`${whoId} ${entityLabelId}`}
          aria-describedby={metaId}
          onChange={(ev) => { setRefused(null); onClearStatus(cardId, seat.handle); setEntityRef(ev.target.value) }}
        />

        <label className="reasonlabel" htmlFor={urgencyId} id={urgencyLabelId}>
          Urgency
        </label>
        <select
          id={urgencyId}
          className="reasonin"
          value={urgency}
          disabled={sending}
          aria-labelledby={`${whoId} ${urgencyLabelId}`}
          aria-describedby={metaId}
          onChange={(ev) => { setRefused(null); onClearStatus(cardId, seat.handle); setUrgency(ev.target.value) }}
        >
          <option value="">Choose urgency</option>
          {URGENCY_BANDS.map((band) => <option key={band} value={band}>{band}</option>)}
        </select>

        <label className="reasonlabel" htmlFor={safetyId} id={safetyLabelId}>
          Safety-adjacent (overrides routine opt-out)
        </label>
        <select
          id={safetyId}
          className="reasonin"
          value={safetyAdjacent}
          disabled={sending}
          aria-labelledby={`${whoId} ${safetyLabelId}`}
          aria-describedby={metaId}
          onChange={(ev) => { setRefused(null); onClearStatus(cardId, seat.handle); setSafetyAdjacent(ev.target.value) }}
        >
          <option value="">Choose safety-adjacent status</option>
          <option value="yes">Yes — safety-adjacent</option>
          <option value="no">No — not safety-adjacent</option>
        </select>

        <label className="reasonlabel" htmlFor={reasonId} id={reasonLabelId}>
          Reason for ratification
        </label>
        <input
          id={reasonId}
          className="reasonin"
          value={reason}
          disabled={sending}
          aria-labelledby={`${whoId} ${reasonLabelId}`}
          aria-describedby={metaId}
          onChange={(ev) => { setRefused(null); onClearStatus(cardId, seat.handle); setReason(ev.target.value) }}
        />

        <HoldToSign
          ready={ready}
          sending={sending}
          draftKey={`${cardId}\u0000${issueClass}\u0000${entityRef}\u0000${urgency}\u0000${safetyAdjacent}\u0000${reason}`}
          ceremonyKey={`cwa:ratify:${cardId}`}
          seatEpoch={seatEpoch}
          store={ceremonyStore}
          label="Hold to ratify triage"
          small={`ratified by ${by(seat)} · reason required · sealed`}
          weight="Seals your ratified claims on this card in your name; a later ratification records a supersession."
          named={{ act: actId, name: whoId, description: metaId }}
          onCommit={commit}
        />

        {refused && <p className="refused" role="status">{refused}</p>}
      </div>
    </div>
  )
}

/** Control 2: Manual route override — `POST /api/console/cards/{card_id}/route`. */
function ManualRouteAct({
  cardId,
  seat,
  seatEpoch,
  ceremonyStore,
  onClearStatus,
  onActed,
}: {
  cardId: string
  seat: Seat
  seatEpoch: number
  ceremonyStore: HoldToSignStore
  onClearStatus: (forCardId: string, forSeatHandle: string) => void
  onActed: (forCardId: string, forSeatHandle: string, message: string) => void
}) {
  const endpoint = `/api/console/cards/${encodeURIComponent(cardId)}/route`
  const [ownerRef, setOwnerRef] = useDraft(`cwa:route:owner:${cardId}`)
  const [reason, setReason] = useDraft(`cwa:route:reason:${cardId}`)
  const answer = useAct(setOwnerRef, setReason)
  const [sending, once] = useInFlight(endpoint)
  const [refused, setRefused] = useRefusal(endpoint)

  const ready = hasVisibleCharacter(reason) && hasVisibleCharacter(ownerRef)

  async function submit(): Promise<boolean> {
    const targetCardId = cardId
    const targetSeatHandle = seat.handle
    setRefused(null)
    onClearStatus(targetCardId, targetSeatHandle)
    try {
      await post(
        endpoint,
        { owner_ref: ownerRef, reason },
        'manual route override was refused',
        answer,
      )
      onActed(targetCardId, targetSeatHandle, `Manual route override recorded for card ${targetCardId}.`)
      return true
    } catch (err) {
      const rawMsg = err instanceof Error ? err.message : ''
      setRefused(visibleOrFallback(rawMsg, 'manual route override was refused'), authEpochOf(err))
      return false
    }
  }

  async function commit(): Promise<boolean> {
    let ok = false
    await once(async () => { ok = await submit() })
    return ok
  }

  const baseId = useId()
  const whoId = `${baseId}-cwa-route-who`
  const metaId = `${baseId}-cwa-route-meta`
  const ownerLabelId = `${baseId}-cwa-route-owner-label`
  const ownerId = `${baseId}-cwa-route-owner`
  const reasonLabelId = `${baseId}-cwa-route-reason-label`
  const reasonId = `${baseId}-cwa-route-reason`
  const actId = `${baseId}-cwa-route-act`

  return (
    <div className="esc">
      <div className="esckick">routing</div>
      <div className="escwho" id={whoId}>Manual route override</div>
      <div className="escmeta" id={metaId}>
        Choose the desk responsible for this routing exception. Anyone who has already accepted the work keeps it.
      </div>
      <div className="escact">
        <label className="reasonlabel" htmlFor={ownerId} id={ownerLabelId}>
          Owning desk reference
        </label>
        <input
          id={ownerId}
          className="reasonin"
          value={ownerRef}
          disabled={sending}
          aria-labelledby={`${whoId} ${ownerLabelId}`}
          aria-describedby={metaId}
          onChange={(ev) => { setRefused(null); onClearStatus(cardId, seat.handle); setOwnerRef(ev.target.value) }}
        />

        <label className="reasonlabel" htmlFor={reasonId} id={reasonLabelId}>
          Reason for manual route
        </label>
        <input
          id={reasonId}
          className="reasonin"
          value={reason}
          disabled={sending}
          aria-labelledby={`${whoId} ${reasonLabelId}`}
          aria-describedby={metaId}
          onChange={(ev) => { setRefused(null); onClearStatus(cardId, seat.handle); setReason(ev.target.value) }}
        />

        <HoldToSign
          ready={ready}
          sending={sending}
          draftKey={`${cardId}\u0000${ownerRef}\u0000${reason}`}
          ceremonyKey={`cwa:route:${cardId}`}
          seatEpoch={seatEpoch}
          store={ceremonyStore}
          label="Hold to override route"
          small={`routed by ${by(seat)} · reason required · sealed`}
          weight="Records a human routing override onto the named desk and seals your reason."
          named={{ act: actId, name: whoId, description: metaId }}
          onCommit={commit}
        />

        {refused && <p className="refused" role="status">{refused}</p>}
      </div>
    </div>
  )
}

/** Control 3: Close as not-campus — `POST /api/console/cards/{card_id}/not-campus`. */
function NotCampusAct({
  cardId,
  seat,
  seatEpoch,
  ceremonyStore,
  onClearStatus,
  onActed,
}: {
  cardId: string
  seat: Seat
  seatEpoch: number
  ceremonyStore: HoldToSignStore
  onClearStatus: (forCardId: string, forSeatHandle: string) => void
  onActed: (forCardId: string, forSeatHandle: string, message: string, mutatesWorkOrders?: boolean) => void
}) {
  const endpoint = `/api/console/cards/${encodeURIComponent(cardId)}/not-campus`
  const [reason, setReason] = useDraft(`cwa:not-campus:reason:${cardId}`)
  const answer = useAct(setReason)
  const [sending, once] = useInFlight(endpoint)
  const [refused, setRefused] = useRefusal(endpoint)

  const ready = hasVisibleCharacter(reason)

  async function submit(): Promise<boolean> {
    const targetCardId = cardId
    const targetSeatHandle = seat.handle
    setRefused(null)
    onClearStatus(targetCardId, targetSeatHandle)
    try {
      await post(
        endpoint,
        { reason },
        'closing as not-campus was refused',
        answer,
      )
      onActed(targetCardId, targetSeatHandle, `Card ${targetCardId} closed as not campus.`, true)
      return true
    } catch (err) {
      const rawMsg = err instanceof Error ? err.message : ''
      setRefused(visibleOrFallback(rawMsg, 'closing as not-campus was refused'), authEpochOf(err))
      return false
    }
  }

  async function commit(): Promise<boolean> {
    let ok = false
    await once(async () => { ok = await submit() })
    return ok
  }

  const baseId = useId()
  const whoId = `${baseId}-cwa-not-campus-who`
  const metaId = `${baseId}-cwa-not-campus-meta`
  const reasonLabelId = `${baseId}-cwa-not-campus-reason-label`
  const reasonId = `${baseId}-cwa-not-campus-reason`
  const actId = `${baseId}-cwa-not-campus-act`

  return (
    <div className="esc">
      <div className="esckick">disposition</div>
      <div className="escwho" id={whoId}>Close as not-campus</div>
      <div className="escmeta" id={metaId}>
        Records that this report is outside campus scope; refused when blocked by live holds, open tasks, unserved audiences, or an active overlay.
      </div>
      <div className="escact">
        <label className="reasonlabel" htmlFor={reasonId} id={reasonLabelId}>
          Reason this card is not campus
        </label>
        <input
          id={reasonId}
          className="reasonin"
          value={reason}
          disabled={sending}
          aria-labelledby={`${whoId} ${reasonLabelId}`}
          aria-describedby={metaId}
          onChange={(ev) => { setRefused(null); onClearStatus(cardId, seat.handle); setReason(ev.target.value) }}
        />

        <HoldToSign
          ready={ready}
          sending={sending}
          draftKey={`${cardId}\u0000${reason}`}
          ceremonyKey={`cwa:not-campus:${cardId}`}
          seatEpoch={seatEpoch}
          store={ceremonyStore}
          label="Hold to close as not-campus"
          small={`disposed by ${by(seat)} · reason required · sealed`}
          weight="Ends this card as not-campus when no hold blocks terminal disposition and seals your reason."
          named={{ act: actId, name: whoId, description: metaId }}
          onCommit={commit}
        />

        {refused && <p className="refused" role="status">{refused}</p>}
      </div>
    </div>
  )
}

/** Control 4: Attest verification — `POST /api/console/cards/{card_id}/attest-verification`. */
function AttestVerificationAct({
  cardId,
  seat,
  seatEpoch,
  ceremonyStore,
  onClearStatus,
  onActed,
}: {
  cardId: string
  seat: Seat
  seatEpoch: number
  ceremonyStore: HoldToSignStore
  onClearStatus: (forCardId: string, forSeatHandle: string) => void
  onActed: (forCardId: string, forSeatHandle: string, message: string) => void
}) {
  const endpoint = `/api/console/cards/${encodeURIComponent(cardId)}/attest-verification`
  const [reasonCode, setReasonCode] = useDraft(`cwa:attest:code:${cardId}`)
  const [evidence, setEvidence] = useDraft(`cwa:attest:evidence:${cardId}`)
  const [overrideReason, setOverrideReason] = useDraft(`cwa:attest:override:${cardId}`)
  const answer = useAct(setReasonCode, setEvidence, setOverrideReason)
  const [sending, once] = useInFlight(endpoint)
  const [refused, setRefused] = useRefusal(endpoint)

  const overrideValid = overrideReason === '' || hasVisibleCharacter(overrideReason)
  const ready = isAttestationReasonCode(reasonCode)
    && hasVisibleCharacter(evidence)
    && overrideValid

  async function submit(): Promise<boolean> {
    const targetCardId = cardId
    const targetSeatHandle = seat.handle
    setRefused(null)
    onClearStatus(targetCardId, targetSeatHandle)
    const body: Record<string, unknown> = {
      reason_code: reasonCode,
      evidence,
    }
    if (overrideReason !== '') {
      body.override_reason = overrideReason
    }
    try {
      await post(
        endpoint,
        body,
        'verification attestation was refused',
        answer,
      )
      onActed(targetCardId, targetSeatHandle, `Verification attested for card ${targetCardId}.`)
      return true
    } catch (err) {
      const rawMsg = err instanceof Error ? err.message : ''
      setRefused(visibleOrFallback(rawMsg, 'verification attestation was refused'), authEpochOf(err))
      return false
    }
  }

  async function commit(): Promise<boolean> {
    let ok = false
    await once(async () => { ok = await submit() })
    return ok
  }

  const baseId = useId()
  const whoId = `${baseId}-cwa-attest-who`
  const metaId = `${baseId}-cwa-attest-meta`
  const codeLabelId = `${baseId}-cwa-attest-code-label`
  const codeId = `${baseId}-cwa-attest-code`
  const evidenceLabelId = `${baseId}-cwa-attest-evidence-label`
  const evidenceId = `${baseId}-cwa-attest-evidence`
  const overrideLabelId = `${baseId}-cwa-attest-override-label`
  const overrideId = `${baseId}-cwa-attest-override`
  const actId = `${baseId}-cwa-attest-act`

  return (
    <div className="esc">
      <div className="esckick">verification</div>
      <div className="escwho" id={whoId}>Attest verification</div>
      <div className="escmeta" id={metaId}>
        Attests finished work under a ratified reason code and observed evidence; include override reason only when weakening a person-facing verification class.
      </div>
      <div className="escact">
        <label className="reasonlabel" htmlFor={codeId} id={codeLabelId}>
          Attestation reason code
        </label>
        <select
          id={codeId}
          className="reasonin"
          value={reasonCode}
          disabled={sending}
          aria-labelledby={`${whoId} ${codeLabelId}`}
          aria-describedby={metaId}
          onChange={(ev) => { setRefused(null); onClearStatus(cardId, seat.handle); setReasonCode(ev.target.value) }}
        >
          <option value="">Choose a reason code</option>
          {ATTESTATION_REASON_CODES.map(([code, label]) => (
            <option key={code} value={code}>{label} ({code})</option>
          ))}
        </select>

        <label className="reasonlabel" htmlFor={evidenceId} id={evidenceLabelId}>
          Verification evidence (what was tested and observed)
        </label>
        <input
          id={evidenceId}
          className="reasonin"
          value={evidence}
          disabled={sending}
          aria-labelledby={`${whoId} ${evidenceLabelId}`}
          aria-describedby={metaId}
          onChange={(ev) => { setRefused(null); onClearStatus(cardId, seat.handle); setEvidence(ev.target.value) }}
        />

        <label className="reasonlabel" htmlFor={overrideId} id={overrideLabelId}>
          Override reason (optional; required only when weakening a person-facing class)
        </label>
        <input
          id={overrideId}
          className="reasonin"
          value={overrideReason}
          disabled={sending}
          aria-labelledby={`${whoId} ${overrideLabelId}`}
          aria-describedby={metaId}
          onChange={(ev) => { setRefused(null); onClearStatus(cardId, seat.handle); setOverrideReason(ev.target.value) }}
        />

        <HoldToSign
          ready={ready}
          sending={sending}
          draftKey={`${cardId}\u0000${reasonCode}\u0000${evidence}\u0000${overrideReason}`}
          ceremonyKey={`cwa:attest:${cardId}`}
          seatEpoch={seatEpoch}
          store={ceremonyStore}
          label="Hold to attest verification"
          small={`attested by ${by(seat)} · evidence required · sealed`}
          weight="Advances finished work to verified_resolved and seals your evidence under the selected reason code."
          named={{ act: actId, name: whoId, description: metaId }}
          onCommit={commit}
        />

        {refused && <p className="refused" role="status">{refused}</p>}
      </div>
    </div>
  )
}

/** Control 5: Approve reporter ride-back — `POST /api/console/cards/{card_id}/ride-back`. */
function RideBackAct({
  cardId,
  seat,
  seatEpoch,
  ceremonyStore,
  onClearStatus,
  onActed,
}: {
  cardId: string
  seat: Seat
  seatEpoch: number
  ceremonyStore: HoldToSignStore
  onClearStatus: (forCardId: string, forSeatHandle: string) => void
  onActed: (forCardId: string, forSeatHandle: string, message: string) => void
}) {
  const endpoint = `/api/console/cards/${encodeURIComponent(cardId)}/ride-back`
  const [reason, setReason] = useDraft(`cwa:ride-back:reason:${cardId}`)
  const answer = useAct(setReason)
  const [sending, once] = useInFlight(endpoint)
  const [refused, setRefused] = useRefusal(endpoint)

  const ready = hasVisibleCharacter(reason)

  async function submit(): Promise<boolean> {
    const targetCardId = cardId
    const targetSeatHandle = seat.handle
    setRefused(null)
    onClearStatus(targetCardId, targetSeatHandle)
    try {
      await post(
        endpoint,
        { reason },
        'reporter ride-back approval was refused',
        answer,
      )
      onActed(targetCardId, targetSeatHandle, `Reporter ride-back ask approved for card ${targetCardId}.`)
      return true
    } catch (err) {
      const rawMsg = err instanceof Error ? err.message : ''
      setRefused(visibleOrFallback(rawMsg, 'reporter ride-back approval was refused'), authEpochOf(err))
      return false
    }
  }

  async function commit(): Promise<boolean> {
    let ok = false
    await once(async () => { ok = await submit() })
    return ok
  }

  const baseId = useId()
  const whoId = `${baseId}-cwa-ride-back-who`
  const metaId = `${baseId}-cwa-ride-back-meta`
  const reasonLabelId = `${baseId}-cwa-ride-back-reason-label`
  const reasonId = `${baseId}-cwa-ride-back-reason`
  const actId = `${baseId}-cwa-ride-back-act`

  return (
    <div className="esc">
      <div className="esckick">ride-back</div>
      <div className="escwho" id={whoId}>Approve reporter ride-back</div>
      <div className="escmeta" id={metaId}>
        Approves one follow-up ask to the reporter once work is done on a reporter_ride_back leaf; refused for shield seats.
      </div>
      <div className="escact">
        <label className="reasonlabel" htmlFor={reasonId} id={reasonLabelId}>
          Reason to ask the reporter
        </label>
        <input
          id={reasonId}
          className="reasonin"
          value={reason}
          disabled={sending}
          aria-labelledby={`${whoId} ${reasonLabelId}`}
          aria-describedby={metaId}
          onChange={(ev) => { setRefused(null); onClearStatus(cardId, seat.handle); setReason(ev.target.value) }}
        />

        <HoldToSign
          ready={ready}
          sending={sending}
          draftKey={`${cardId}\u0000${reason}`}
          ceremonyKey={`cwa:ride-back:${cardId}`}
          seatEpoch={seatEpoch}
          store={ceremonyStore}
          label="Hold to approve ride-back"
          small={`approved by ${by(seat)} · reason required · sealed`}
          weight="Stages an approved ride-back ask for dispatch in your name and seals your reason."
          named={{ act: actId, name: whoId, description: metaId }}
          onCommit={commit}
        />

        {refused && <p className="refused" role="status">{refused}</p>}
      </div>
    </div>
  )
}

/** Control 6: Close work order — `POST /api/console/work-orders/{wo_id}/close`. */
function CloseWorkOrderAct({
  cardId,
  seat,
  seatEpoch,
  ceremonyStore,
  workOrders,
  refused,
  setRefused,
  onClearStatus,
  onActed,
  onStaleConflict,
}: {
  cardId: string
  seat: Seat
  seatEpoch: number
  ceremonyStore: HoldToSignStore
  workOrders: WorkOrderItem[]
  refused: string | null
  setRefused: (message: string | null, authAtEpoch?: number) => void
  onClearStatus: (forCardId: string, forSeatHandle: string) => void
  onActed: (forCardId: string, forSeatHandle: string, message: string, mutatesWorkOrders?: boolean) => void
  onStaleConflict: (forCardId: string) => void
}) {
  const closable = workOrders.filter(isClosableWorkOrder)
  const [woId, setWoId] = useDraft(`cwa:wo-close:id:${cardId}`)
  const [cause, setCause] = useDraft(`cwa:wo-close:cause:${cardId}`)
  const [note, setNote] = useDraft(`cwa:wo-close:note:${cardId}`)
  const answer = useAct(setWoId, setCause, setNote)
  const selected = closable.find((w) => w.wo_id === woId)
  const selectedListed = selected !== undefined
  const causes = selected && NEVER_CROSSED_WO_STATES.has(selected.state)
    ? CLOSE_CAUSES.filter(([value]) => value === 'released')
    : CLOSE_CAUSES
  const causeListed = causes.some(([value]) => value === cause)
  const endpoint = `/api/console/work-orders/${encodeURIComponent(woId)}/close`
  const flightKey = selectedListed ? endpoint : `cwa:wo-close:unselected:${cardId}`
  const [sending, once] = useInFlight(flightKey)

  const noteValid = note === '' || hasVisibleCharacter(note)
  const ready = selectedListed && causeListed && noteValid

  async function submit(): Promise<boolean> {
    const targetCardId = cardId
    const targetSeatHandle = seat.handle
    setRefused(null)
    onClearStatus(targetCardId, targetSeatHandle)
    const body: Record<string, unknown> = { cause }
    if (note !== '') {
      body.note = note
    }
    const closingId = woId
    const closingCause = cause
    try {
      await post(
        endpoint,
        body,
        'closing the work order was refused',
        answer,
      )
      onActed(targetCardId, targetSeatHandle, `Work order ${closingId} closed (${closingCause}).`, true)
      return true
    } catch (err) {
      const rawMsg = err instanceof Error ? err.message : ''
      setRefused(visibleOrFallback(rawMsg, 'closing the work order was refused'), authEpochOf(err))
      const status = err instanceof Error ? errorHttpStatus.get(err) : undefined
      if (status === 409 || status === 404) {
        onStaleConflict(targetCardId)
      }
      return false
    }
  }

  async function commit(): Promise<boolean> {
    let ok = false
    await once(async () => { ok = await submit() })
    return ok
  }

  const baseId = useId()
  const whoId = `${baseId}-cwa-wo-who`
  const metaId = `${baseId}-cwa-wo-meta`
  const woLabelId = `${baseId}-cwa-wo-select-label`
  const woSelectId = `${baseId}-cwa-wo-select`
  const causeLabelId = `${baseId}-cwa-wo-cause-label`
  const causeId = `${baseId}-cwa-wo-cause`
  const noteLabelId = `${baseId}-cwa-wo-note-label`
  const noteId = `${baseId}-cwa-wo-note`
  const actId = `${baseId}-cwa-wo-act`

  return (
    <div className="esc">
      <div className="esckick">work order</div>
      <div className="escwho" id={whoId}>Close work order</div>
      <div className="escmeta" id={metaId}>
        Closes a listed work order with a typed cause. Only done walks resolve_work_done; released and cancelled close the work order without advancing the resolve track. A work order that was never linked can only be released, so that a new one can be drafted.
      </div>
      <div className="escact">
        <label className="reasonlabel" htmlFor={woSelectId} id={woLabelId}>
          Work order
        </label>
        <select
          id={woSelectId}
          className="reasonin"
          value={selectedListed ? woId : ''}
          disabled={sending}
          aria-labelledby={`${whoId} ${woLabelId}`}
          aria-describedby={metaId}
          onChange={(ev) => { setRefused(null); onClearStatus(cardId, seat.handle); setWoId(ev.target.value) }}
        >
          <option value="">Choose a work order</option>
          {closable.map((w) => (
            <option key={w.wo_id} value={w.wo_id}>
              {w.wo_id} ({w.state})
            </option>
          ))}
        </select>

        <label className="reasonlabel" htmlFor={causeId} id={causeLabelId}>
          Close cause (only done walks resolve_work_done)
        </label>
        <select
          id={causeId}
          className="reasonin"
          value={causeListed ? cause : ''}
          disabled={sending}
          aria-labelledby={`${whoId} ${causeLabelId}`}
          aria-describedby={metaId}
          onChange={(ev) => { setRefused(null); onClearStatus(cardId, seat.handle); setCause(ev.target.value) }}
        >
          <option value="">Choose close cause</option>
          {causes.map(([value, label]) => (
            <option key={value} value={value}>{label}</option>
          ))}
        </select>

        <label className="reasonlabel" htmlFor={noteId} id={noteLabelId}>
          Optional note
        </label>
        <input
          id={noteId}
          className="reasonin"
          value={note}
          disabled={sending}
          aria-labelledby={`${whoId} ${noteLabelId}`}
          aria-describedby={metaId}
          onChange={(ev) => { setRefused(null); onClearStatus(cardId, seat.handle); setNote(ev.target.value) }}
        />

        <HoldToSign
          ready={ready}
          sending={sending}
          draftKey={`${cardId}\u0000${woId}\u0000${cause}\u0000${note}`}
          ceremonyKey={`cwa:wo-close:${cardId}`}
          seatEpoch={seatEpoch}
          store={ceremonyStore}
          label="Hold to close work order"
          small={`closed by ${by(seat)} · cause required · sealed`}
          weight="Releases this work order's lease in our store. Only cause done walks resolve_work_done; verification remains separate."
          named={{ act: actId, name: whoId, description: metaId }}
          onCommit={commit}
        />

        {refused && <p className="refused" role="status">{refused}</p>}
      </div>
    </div>
  )
}

function CardWorkActionsInner({
  cardId,
  seat,
}: {
  cardId: string
  seat: Seat | null
}) {
  const consoleRead = useConsoleRead()
  const seatHandle = seat ? seat.handle : null
  const store = useContext(Drafts)
  const cardValid = safeId(cardId)
  const [ceremonyStore, setCeremonyStore] = useState<HoldToSignStore>(() => createHoldToSignStore())
  const ceremonyDisposedRef = useRef(false)
  useEffect(() => {
    if (ceremonyDisposedRef.current) {
      ceremonyDisposedRef.current = false
      setCeremonyStore(createHoldToSignStore())
      return
    }
    const active = ceremonyStore
    return () => {
      ceremonyDisposedRef.current = true
      active.dispose()
    }
  }, [ceremonyStore])
  useEffect(() => {
    const activeCard = cardId
    const activeStore = ceremonyStore
    return () => {
      activeStore.abandon(`cwa:ratify:${activeCard}`)
      activeStore.abandon(`cwa:route:${activeCard}`)
      activeStore.abandon(`cwa:not-campus:${activeCard}`)
      activeStore.abandon(`cwa:attest:${activeCard}`)
      activeStore.abandon(`cwa:ride-back:${activeCard}`)
      activeStore.abandon(`cwa:wo-close:${activeCard}`)
    }
  }, [cardId, ceremonyStore])
  const seatIdentity = seatHandle ? seatHandle : ''
  const [seatEpochState, setSeatEpochState] = useState<{
    identity: string
    store: DraftStore | null
    epoch: number
  }>(() => ({ identity: seatIdentity, store, epoch: 1 }))
  if (seatEpochState.identity !== seatIdentity || seatEpochState.store !== store) {
    setSeatEpochState({
      identity: seatIdentity,
      store,
      epoch: seatEpochState.epoch + 1,
    })
  }
  const seatEpoch = seatEpochState.epoch
  const [acted, markActed] = useActed(`card-work-actions:${cardId}`)
  const [woActed, markWoActed] = useActed(`card-work-actions-wo:${cardId}`)
  const [holdsActed] = useActed(`holds:${cardId}`)
  const [caseroomActed] = useActed(`caseroom:${cardId}`)
  const woRefusalKey = `cwa:wo-close:refusal:${cardId}`
  const [woRefusedState, setWoRefused] = useRefusal(woRefusalKey)
  const woRefused = store ? store.refusal(woRefusalKey) : woRefusedState
  const [bannerState, setBannerState] = useState<{
    cardId: string
    seatHandle: string
    seatEpoch: number
    raw: string | null
  }>(() => ({
    cardId,
    seatHandle: seatHandle || '',
    seatEpoch,
    raw: store && seatHandle ? store.refusal(bannerKey(cardId)) : null,
  }))
  const statusRef = useRef<HTMLParagraphElement | null>(null)
  const woCardRef = useRef<HTMLDivElement | null>(null)
  const woRefusalRef = useRef<HTMLParagraphElement | null>(null)
  const pendingFocusStatusRef = useRef(false)
  const pendingFocusWoRefusalRef = useRef(false)
  const announceSeqRef = useRef(0)
  const presentedRef = useRef<{ key: string; raw: string } | null>(null)
  const presentedWoRefusalRef = useRef<{ key: string; raw: string } | null>(null)
  const unmounted = useRef(false)
  const activeRef = useRef({ cardId, seatHandle, seatEpoch })
  activeRef.current = { cardId, seatHandle, seatEpoch }
  const prevWoScopeRef = useRef(`${cardId}|${seatHandle || ''}|${seatEpoch}`)
  const [woRead, setWoRead] = useState<{
    card: string
    seat: string
    seatEpoch: number
    woActed: number
    orders?: WorkOrderItem[]
    error?: string
  } | null>(null)

  useEffect(() => {
    unmounted.current = false
    return () => {
      unmounted.current = true
    }
  }, [])

  useEffect(() => {
    const key = bannerKey(cardId)
    pendingFocusStatusRef.current = false
    const nextScope = `${cardId}|${seatHandle || ''}|${seatEpoch}`
    if (prevWoScopeRef.current !== nextScope) {
      prevWoScopeRef.current = nextScope
      announceSeqRef.current = 0
      if (!store) setWoRefused(null)
    }
    if (!store || !seatHandle) {
      setBannerState({ cardId, seatHandle: seatHandle || '', seatEpoch, raw: null })
      return
    }
    const follow = () => {
      const nextRaw = store.refusal(key)
      const parsed = parseBanner(nextRaw)
      if (parsed && parsed.seq > announceSeqRef.current) {
        announceSeqRef.current = parsed.seq
      }
      setBannerState({ cardId, seatHandle, seatEpoch, raw: nextRaw })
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
      const woKey = `cwa:wo-close:refusal:${cardId}`
      const presentedWo = presentedWoRefusalRef.current
      presentedWoRefusalRef.current = null
      if (presentedWo !== null && presentedWo.key === woKey && store.refusal(woKey) === presentedWo.raw) {
        store.setRefusal(woKey, null)
      }
    }
  }, [store, cardId, seatHandle, seatEpoch, setWoRefused])

  const activeBannerRaw = seatHandle !== null
    && bannerState.cardId === cardId
    && bannerState.seatHandle === seatHandle
    && bannerState.seatEpoch === seatEpoch
    ? bannerState.raw
    : null
  const activeBanner = parseBanner(activeBannerRaw)
  const statusSeq = activeBanner ? activeBanner.seq : 0
  const statusMessage = activeBanner ? activeBanner.message : ''

  useEffect(() => {
    if (!pendingFocusStatusRef.current || statusMessage === '') return
    pendingFocusStatusRef.current = false
    statusRef.current?.focus()
  }, [statusSeq, statusMessage])

  useEffect(() => {
    let live = true
    setWoRead((prev) => (
      prev && prev.card === cardId && prev.seat === seatHandle && prev.seatEpoch === seatEpoch
        ? prev
        : null
    ))
    if (!seatHandle || !cardValid) return () => { live = false }
    consoleRead(`/api/console/cards/${encodeURIComponent(cardId)}/late-disposition`)
      .then(async (r) => {
        if (!r.ok) {
          throw new Error(
            r.status === 401
              ? 'Sign in to read work orders for this card.'
              : `Work-order list unavailable (${r.status}).`,
          )
        }
        const raw: unknown = await r.json().catch(() => null)
        const orders = parseWorkOrders(raw, cardId)
        if (orders === null) {
          throw new Error('Work-order list was incomplete; status is unknown.')
        }
        if (live) setWoRead({ card: cardId, seat: seatHandle, seatEpoch, woActed, orders })
      })
      .catch((err: unknown) => {
        if (live) {
          const msg = visibleOrFallback(
            err instanceof Error ? err.message : '',
            'Work-order list unavailable; status is unknown.',
          )
          setWoRead({ card: cardId, seat: seatHandle, seatEpoch, woActed, error: msg })
        }
      })
    return () => { live = false }
  }, [cardId, cardValid, seatHandle, seatEpoch, acted, woActed, holdsActed, caseroomActed, consoleRead])

  const handleClearStatus = useCallback((forCardId: string, forSeatHandle: string) => {
    const key = bannerKey(forCardId)
    if (presentedRef.current && presentedRef.current.key === key) {
      presentedRef.current = null
    }
    if (
      activeRef.current.cardId === forCardId
      && activeRef.current.seatHandle === forSeatHandle
      && activeRef.current.seatEpoch === seatEpoch
    ) {
      pendingFocusStatusRef.current = false
    }
    if (store) {
      store.setRefusal(key, null)
    } else if (
      !unmounted.current
      && activeRef.current.cardId === forCardId
      && activeRef.current.seatHandle === forSeatHandle
      && activeRef.current.seatEpoch === seatEpoch
    ) {
      setBannerState({ cardId: forCardId, seatHandle: forSeatHandle, seatEpoch, raw: null })
    }
  }, [store, seatEpoch])

  const handleActed = useCallback((
    forCardId: string,
    forSeatHandle: string,
    message: string,
    mutatesWorkOrders = false,
  ) => {
    const key = bannerKey(forCardId)
    const prevParsed = store ? parseBanner(store.refusal(key)) : null
    const nextSeq = Math.max(announceSeqRef.current, prevParsed ? prevParsed.seq : 0) + 1
    announceSeqRef.current = nextSeq
    const nextMessage = prevParsed && prevParsed.message === message
      ? `${message} (${nextSeq})`
      : message
    const raw = serializeBanner({ kind: 'acted', seq: nextSeq, message: nextMessage })
    if (
      !unmounted.current
      && activeRef.current.cardId === forCardId
      && activeRef.current.seatHandle === forSeatHandle
      && activeRef.current.seatEpoch === seatEpoch
    ) {
      pendingFocusStatusRef.current = true
    }
    if (store) {
      presentedRef.current = null
      store.setRefusal(key, raw)
      store.markActed(`card-work-actions:${forCardId}`)
      if (mutatesWorkOrders) store.markActed(`card-work-actions-wo:${forCardId}`)
      store.markActed(`holds:${forCardId}`)
      store.markActed(`caseroom:${forCardId}`)
    } else if (
      !unmounted.current
      && activeRef.current.cardId === forCardId
      && activeRef.current.seatHandle === forSeatHandle
      && activeRef.current.seatEpoch === seatEpoch
    ) {
      setBannerState({ cardId: forCardId, seatHandle: forSeatHandle, seatEpoch, raw })
      markActed()
      if (mutatesWorkOrders) markWoActed()
    }
  }, [store, seatEpoch, markActed, markWoActed])

  const handleWoConflict = useCallback((forCardId: string) => {
    const active = document.activeElement
    if (
      !unmounted.current
      && activeRef.current.cardId === forCardId
      && (!active || active === document.body || active.tagName === 'HTML' || Boolean(woCardRef.current?.contains(active)))
    ) {
      pendingFocusWoRefusalRef.current = true
    }
    if (store) {
      store.markActed(`card-work-actions-wo:${forCardId}`)
    } else {
      markWoActed()
    }
  }, [store, markWoActed])

  const currentWo = woRead
    && woRead.card === cardId
    && woRead.seat === seatHandle
    && woRead.seatEpoch === seatEpoch
    ? woRead
    : null
  const woFresh = currentWo !== null && currentWo.woActed === woActed
  const closableOrders = woFresh && currentWo.orders ? currentWo.orders.filter(isClosableWorkOrder) : []
  const showWoAct = closableOrders.length > 0

  useEffect(() => {
    if (!seatHandle || !cardValid || !woFresh || currentWo === null || currentWo.error) {
      return
    }
    if (activeBannerRaw !== null) {
      presentedRef.current = { key: bannerKey(cardId), raw: activeBannerRaw }
    }
    if (!showWoAct && woRefused !== null) {
      presentedWoRefusalRef.current = { key: `cwa:wo-close:refusal:${cardId}`, raw: woRefused }
    } else {
      presentedWoRefusalRef.current = null
    }
    if (pendingFocusWoRefusalRef.current && !showWoAct && woRefused !== null) {
      pendingFocusWoRefusalRef.current = false
      const active = document.activeElement
      if (!active || active === document.body || active.tagName === 'HTML' || Boolean(woCardRef.current?.contains(active))) {
        woRefusalRef.current?.focus()
      }
    }
  }, [seatHandle, cardId, cardValid, seatEpoch, activeBannerRaw, woFresh, currentWo, showWoAct, woRefused])

  return (
    <section className="holds" aria-label="Card work actions">
      <p className="exportnote">{DRAFT_MARK}</p>
      <p
        role="status"
        aria-live="polite"
        tabIndex={-1}
        ref={statusRef}
        data-announce-seq={statusSeq > 0 ? String(statusSeq) : undefined}
      >
        {statusMessage ? <span key={statusSeq}>{statusMessage}</span> : ''}
      </p>
      {!cardValid ? (
        <p className="escrefused" role="status">
          Invalid card reference; card work actions are unavailable.
        </p>
      ) : !seat ? (
        <p className="unsigned">
          Asking is free; acting signs your name. Sign in to run card work actions.
        </p>
      ) : (
        <>
          <div className="card esccard">
            <div className="escwhat">Card work actions</div>
            <RatifyTriageAct key={`ratify:${cardId}`} cardId={cardId} seat={seat} seatEpoch={seatEpoch} ceremonyStore={ceremonyStore} onClearStatus={handleClearStatus} onActed={handleActed} />
            <ManualRouteAct key={`route:${cardId}`} cardId={cardId} seat={seat} seatEpoch={seatEpoch} ceremonyStore={ceremonyStore} onClearStatus={handleClearStatus} onActed={handleActed} />
            <NotCampusAct key={`not-campus:${cardId}`} cardId={cardId} seat={seat} seatEpoch={seatEpoch} ceremonyStore={ceremonyStore} onClearStatus={handleClearStatus} onActed={handleActed} />
            <AttestVerificationAct key={`attest:${cardId}`} cardId={cardId} seat={seat} seatEpoch={seatEpoch} ceremonyStore={ceremonyStore} onClearStatus={handleClearStatus} onActed={handleActed} />
            <RideBackAct key={`ride-back:${cardId}`} cardId={cardId} seat={seat} seatEpoch={seatEpoch} ceremonyStore={ceremonyStore} onClearStatus={handleClearStatus} onActed={handleActed} />
          </div>
          <div className="card esccard" ref={woCardRef}>
            <div className="escwhat">Work-order closure</div>
            {!woFresh && currentWo !== null && (
              <p className="escmeta">Refreshing work-order status…</p>
            )}
            {woFresh && currentWo.error && (
              <p className="escrefused" role="status">{currentWo.error}</p>
            )}
            {woFresh && currentWo.orders && currentWo.orders.length === 0 && (
              <p className="escmeta">No work orders recorded on this card.</p>
            )}
            {woFresh && currentWo.orders && currentWo.orders.length > 0 && closableOrders.length === 0 && (
              <p className="escmeta">No closable work orders on this card.</p>
            )}
            {showWoAct && (
              <CloseWorkOrderAct
                key={`wo-close:${cardId}`}
                cardId={cardId}
                seat={seat}
                seatEpoch={seatEpoch}
                ceremonyStore={ceremonyStore}
                workOrders={closableOrders}
                refused={woRefused}
                setRefused={setWoRefused}
                onClearStatus={handleClearStatus}
                onActed={handleActed}
                onStaleConflict={handleWoConflict}
              />
            )}
            {!showWoAct && woRefused && (
              <p ref={woRefusalRef} tabIndex={-1} className="escrefused" role="status">{woRefused}</p>
            )}
          </div>
        </>
      )}
    </section>
  )
}

export function CardWorkActions({
  cardId,
  seat,
}: {
  cardId: string
  seat: Seat | null
}) {
  const outerDrafts = useContext(Drafts)
  const seatHandle = seat ? seat.handle : null
  const fallbackDrafts = useSeatMemory(outerDrafts ? null : seatHandle)
  if (outerDrafts) {
    return <CardWorkActionsInner cardId={cardId} seat={seat} />
  }
  return (
    <Drafts.Provider value={fallbackDrafts}>
      <CardWorkActionsInner cardId={cardId} seat={seat} />
    </Drafts.Provider>
  )
}
