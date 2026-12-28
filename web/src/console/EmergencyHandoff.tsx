import { useCallback, useContext, useEffect, useId, useLayoutEffect, useRef, useState } from 'react'

import { createHoldToSignStore, HOLD_MS, useHoldToSignCeremony } from './holdToSign'
import type { HoldToSignStore } from './holdToSign'
import { hasVisibleCharacter } from './reason'
import {
  authEpochOf, Drafts, tagAuthError, useAct, useActed, useConsoleRead, useDraft,
  useInFlight, useRefusal,
} from './session'
import { hasGenuinelyVisibleGlyph, visibleOrFallback } from './visibleText'

// Wave O (issue 3748 Group 3, Founder Ruling B2 + Standing F5): Governed emergency
// handoff controls — a clean sibling panel covering the six routes in
// `packages/spine/api/console_api.py` and `packages/spine/triage/handoff.py`:
//   1. POST /api/console/emergency-handoff/artifacts (ratify / replace artifact)
//   2. GET  /api/console/emergency-handoff/artifacts/{artifact_id} (inspect)
//   3. POST /api/console/emergency-handoff/artifacts/{artifact_id}/revoke
//   4. GET  /api/console/emergency-handoffs?scope=open|all&limit=50[&cursor=...]
//   5. GET  /api/console/cards/{card_id}/emergency-handoff
//   6. POST /api/console/emergency-handoffs/{episode_id}/claim
//
// Routine operator labels only under Founder Ruling F5 (`DRAFT, not locked`).
// Every committing act delegates to the shared house `useHoldToSignCeremony`
// + `createHoldToSignStore` (`./holdToSign`, `HOLD_MS = 900`, ink ring with
// `data-safety-motion`, Issue 961 accessible `.confirmstep`),
// `hasVisibleCharacter(reason)`, `useDraft` wired to `useAct` (including
// seat-memory `request_id` replay slots), `useInFlight`, `useRefusal`, and
// issue 1090 multi-row naming.

export { HOLD_MS } from './holdToSign'
export const HANDOFF_TEMPLATE_ID = 'fictional_referral_v1'
export const HANDOFF_PAGE_LIMIT = 50

const MAX_REASON_LENGTH = 512
const MAX_CONTACTS = 4
const MAX_BODY_BYTES = 16384
const STALE_REFUSAL_KEY = 'emergency-handoff:stale-refusal'

const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/
const REF_RE = /^[!-~]{1,64}$/
const ENDPOINT_RE = /^555-01[0-9]{2}$/

type StaleRefusalEntry = {
  kind: 'claim' | 'revoke'
  targetId: string
  source: string
  message: string
  seq: number
}

type StaleRefusalMap = {
  nextSeq: number
  entries: Record<string, StaleRefusalEntry>
}

function staleMapKey(source: string, kind: 'claim' | 'revoke', targetId: string): string {
  return `${source}|${kind}:${targetId}`
}

function emptyStaleRefusalMap(): StaleRefusalMap {
  return { nextSeq: 0, entries: {} }
}

function decodeStaleRefusalMap(raw: string | null): StaleRefusalMap {
  if (!raw) return emptyStaleRefusalMap()
  try {
    const parsed: unknown = JSON.parse(raw)
    if (parsed === null || typeof parsed !== 'object' || Array.isArray(parsed)) {
      return emptyStaleRefusalMap()
    }
    const o = parsed as Record<string, unknown>
    const nextSeq = typeof o.nextSeq === 'number' && Number.isFinite(o.nextSeq) && o.nextSeq >= 0
      ? Math.floor(o.nextSeq)
      : 0
    const entries: Record<string, StaleRefusalEntry> = {}
    if (o.entries !== null && typeof o.entries === 'object' && !Array.isArray(o.entries)) {
      for (const [k, v] of Object.entries(o.entries as Record<string, unknown>)) {
        if (v === null || typeof v !== 'object' || Array.isArray(v)) continue
        const e = v as Record<string, unknown>
        if (
          (e.kind === 'claim' || e.kind === 'revoke')
          && typeof e.targetId === 'string'
          && e.targetId.length > 0
          && typeof e.source === 'string'
          && e.source.length > 0
          && typeof e.message === 'string'
          && hasGenuinelyVisibleGlyph(e.message)
          && typeof e.seq === 'number'
          && Number.isFinite(e.seq)
          && k === staleMapKey(e.source, e.kind, e.targetId)
        ) {
          entries[k] = {
            kind: e.kind,
            targetId: e.targetId,
            source: e.source,
            message: e.message,
            seq: e.seq,
          }
        }
      }
    }
    return { nextSeq, entries }
  } catch {
    // Ignore malformed stale refusal slot.
  }
  return emptyStaleRefusalMap()
}

function serializeStaleRefusalMap(map: StaleRefusalMap): string | null {
  if (Object.keys(map.entries).length === 0) return null
  return JSON.stringify(map)
}

function upsertStaleRefusal(
  currentRaw: string | null,
  entry: Omit<StaleRefusalEntry, 'seq'>,
): string {
  const map = decodeStaleRefusalMap(currentRaw)
  const seq = map.nextSeq + 1
  const key = staleMapKey(entry.source, entry.kind, entry.targetId)
  const nextEntries: Record<string, StaleRefusalEntry> = { ...map.entries }
  nextEntries[key] = { ...entry, seq }
  return JSON.stringify({ nextSeq: seq, entries: nextEntries })
}

function removeStaleRefusal(
  currentRaw: string | null,
  source: string,
  kind: 'claim' | 'revoke',
  targetId: string,
): string | null {
  const map = decodeStaleRefusalMap(currentRaw)
  const key = staleMapKey(source, kind, targetId)
  if (!Object.prototype.hasOwnProperty.call(map.entries, key)) return currentRaw
  const nextEntries = { ...map.entries }
  delete nextEntries[key]
  return serializeStaleRefusalMap({ nextSeq: map.nextSeq, entries: nextEntries })
}

function removePresentedStaleRefusals(
  currentRaw: string | null,
  presented: Map<string, number>,
  sourceFilter?: string,
): string | null {
  if (presented.size === 0) return currentRaw
  const map = decodeStaleRefusalMap(currentRaw)
  let changed = false
  const nextEntries = { ...map.entries }
  for (const [key, seq] of presented.entries()) {
    const existing = nextEntries[key]
    if (!existing || existing.seq !== seq) continue
    if (
      sourceFilter !== undefined
      && (sourceFilter.endsWith(':')
        ? !existing.source.startsWith(sourceFilter)
        : existing.source !== sourceFilter)
    ) {
      continue
    }
    delete nextEntries[key]
    changed = true
  }
  if (!changed) return currentRaw
  return serializeStaleRefusalMap({ nextSeq: map.nextSeq, entries: nextEntries })
}

export type Seat = {
  handle: string
  display_name?: string
}

export type HandoffMode = 'fake_auto' | 'human_relay'

export type HandoffContact = {
  contact_ref: string
  endpoint: string
}

export type ArtifactRevocation = {
  by: string
  reason: string
  at: string
  replacement_artifact_id: string | null
}

export type RatifiedArtifact = {
  artifact_id: string
  request_id: string
  mode: HandoffMode
  revision: number
  artifact_sha256: string
  ratified_by: string
  owner_handle: string
  valid_from: string
  expires_at: string
  settings_version: number
  replaces_artifact_id: string | null
  graph_release_ref: string
  class: string
  simulation: boolean
}

export type InspectedArtifact = RatifiedArtifact & {
  contacts: HandoffContact[]
  template_text: string
  slot_types: Record<string, string>
  revocation: ArtifactRevocation | null
  effective_status: string
  proof_status: string
  runtime_reason: string | null
}

export type RevocationReply = {
  artifact_id: string
  request_id: string
  revoked_at: string
  revoked_by: string
  already_recorded: boolean
}

export type HandoffAttempt = {
  attempt_id: string
  contact_index: number
  status: string
  entry_at: string | null
  observed_at: string | null
  outcome: string | null
  receipt_sha256: string | null
  outbox_state: string
  contact_ref: string
}

export type HandoffEpisode = {
  episode_id: string
  card_id: string
  origin_at: string
  origin_basis: string
  first_due_at: string | null
  predecessor: unknown
  phase: string
  manual_reason: string | null
  artifact_id: string | null
  artifact_sha256: string | null
  contact_index: number
  next_due_at: string | null
  owner_operator_id: string | null
  owner_handle: string | null
  owner_status: string
  page_id: string | null
  page_status: string
  first_attempt_at: string | null
  first_deadline_missed_at: string | null
  last_observed_at: string | null
  recovery_pending: boolean
  attempts: HandoffAttempt[]
}

export type HandoffListing = {
  items: HandoffEpisode[]
  next_cursor: string | null
}

export type CardHandoffRead = {
  card_id: string
  overlay: string
  episode: HandoffEpisode | null
  eligibility: string
  reason_code: string
}

type HandoffScope = 'open' | 'all'
type HoldNamed = { act: string; name: string; description?: string }

const CONFIRM = (label: string) => `Confirm: ${label.replace(/^Hold to /, '')}`

const errorHttpStatus = new WeakMap<Error, number>()

function httpStatusOf(err: unknown): number | undefined {
  return err instanceof Error ? errorHttpStatus.get(err) : undefined
}

function signerName(seat: Seat): string {
  return seat.display_name || seat.handle
}

function makeClientUuid(): string {
  const c = globalThis.crypto
  if (c && typeof c.randomUUID === 'function') {
    return c.randomUUID().toLowerCase()
  }
  const bytes = new Uint8Array(16)
  if (c && typeof c.getRandomValues === 'function') {
    c.getRandomValues(bytes)
  } else {
    for (let i = 0; i < 16; i += 1) {
      bytes[i] = Math.floor(Math.random() * 256)
    }
  }
  bytes[6] = (bytes[6] & 0x0f) | 0x40
  bytes[8] = (bytes[8] & 0x3f) | 0x80
  const hex = Array.from(bytes, (b) => b.toString(16).padStart(2, '0')).join('')
  return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}`
}

function parseRequestSlot(raw: string): { key: string; id: string } | null {
  if (!raw) return null
  try {
    const parsed: unknown = JSON.parse(raw)
    if (
      Array.isArray(parsed)
      && parsed.length === 2
      && typeof parsed[0] === 'string'
      && typeof parsed[1] === 'string'
      && UUID_RE.test(parsed[1])
    ) {
      return { key: parsed[0], id: parsed[1] }
    }
  } catch {
    // Ignore malformed request-id draft slot.
  }
  return null
}

/** Keeps one canonical lowercase client UUID per logical draft inside the seat's
 *  `useDraft` slot (wired to `useAct`) so retries after 503/network/401
 *  ambiguity replay idempotently across unmount/remount and dual mounts, and
 *  rotate automatically when the operator edits any field or after a 2xx commit. */
function useSeatRequestId(
  draftKey: string,
  reqSlot: string,
  setReqSlot: (value: string) => void,
): () => string {
  useEffect(() => {
    const parsed = parseRequestSlot(reqSlot)
    if (parsed && parsed.key !== draftKey) {
      setReqSlot('')
    }
  }, [draftKey, reqSlot, setReqSlot])

  return useCallback(() => {
    const parsed = parseRequestSlot(reqSlot)
    if (parsed && parsed.key === draftKey) {
      return parsed.id
    }
    const nextId = makeClientUuid()
    setReqSlot(JSON.stringify([draftKey, nextId]))
    return nextId
  }, [draftKey, reqSlot, setReqSlot])
}

function reasonProblem(text: string): string | null {
  if (text.length === 0) return 'Enter a visible reason before holding.'
  if (text.length > MAX_REASON_LENGTH) {
    return `Reason must be at most ${MAX_REASON_LENGTH} characters.`
  }
  if (text.includes('\x00')) {
    return 'Reason must not contain a NUL character.'
  }
  if (!hasVisibleCharacter(text) || !hasGenuinelyVisibleGlyph(text)) {
    return 'Reason must contain at least one visible character.'
  }
  return null
}

function isObject(v: unknown): v is Record<string, unknown> {
  return v !== null && typeof v === 'object' && !Array.isArray(v)
}

function isNullableString(v: unknown): v is string | null {
  return v === null || typeof v === 'string'
}

function safeId(v: unknown): v is string {
  return typeof v === 'string'
    && v.length > 0
    && !/\s/.test(v)
    && v !== '.'
    && v !== '..'
    && hasGenuinelyVisibleGlyph(v)
}

function isNullableSafeId(v: unknown): v is string | null {
  return v === null || safeId(v)
}

function isValidContact(v: unknown): v is HandoffContact {
  return isObject(v) && typeof v.contact_ref === 'string' && typeof v.endpoint === 'string'
}

function isValidAttempt(v: unknown): v is HandoffAttempt {
  if (!isObject(v)) return false
  return safeId(v.attempt_id)
    && typeof v.contact_index === 'number'
    && Number.isInteger(v.contact_index)
    && typeof v.status === 'string'
    && isNullableString(v.entry_at)
    && isNullableString(v.observed_at)
    && isNullableString(v.outcome)
    && isNullableString(v.receipt_sha256)
    && typeof v.outbox_state === 'string'
    && typeof v.contact_ref === 'string'
}

function isValidEpisode(v: unknown): v is HandoffEpisode {
  if (!isObject(v)) return false
  return safeId(v.episode_id)
    && safeId(v.card_id)
    && typeof v.origin_at === 'string'
    && typeof v.origin_basis === 'string'
    && isNullableString(v.first_due_at)
    && typeof v.phase === 'string'
    && isNullableString(v.manual_reason)
    && isNullableSafeId(v.artifact_id)
    && isNullableString(v.artifact_sha256)
    && typeof v.contact_index === 'number'
    && Number.isInteger(v.contact_index)
    && isNullableString(v.next_due_at)
    && isNullableString(v.owner_operator_id)
    && isNullableString(v.owner_handle)
    && typeof v.owner_status === 'string'
    && isNullableString(v.page_id)
    && typeof v.page_status === 'string'
    && isNullableString(v.first_attempt_at)
    && isNullableString(v.first_deadline_missed_at)
    && isNullableString(v.last_observed_at)
    && typeof v.recovery_pending === 'boolean'
    && Array.isArray(v.attempts)
    && v.attempts.every(isValidAttempt)
}

function isValidListing(v: unknown): v is HandoffListing {
  if (!isObject(v)) return false
  return Array.isArray(v.items)
    && v.items.every(isValidEpisode)
    && isNullableString(v.next_cursor)
}

function isValidCardHandoff(v: unknown): v is CardHandoffRead {
  if (!isObject(v)) return false
  return safeId(v.card_id)
    && typeof v.overlay === 'string'
    && (v.episode === null || isValidEpisode(v.episode))
    && typeof v.eligibility === 'string'
    && typeof v.reason_code === 'string'
}

function isValidRevocation(v: unknown): v is ArtifactRevocation {
  if (!isObject(v)) return false
  return typeof v.by === 'string'
    && typeof v.reason === 'string'
    && typeof v.at === 'string'
    && isNullableSafeId(v.replacement_artifact_id)
}

function isValidRatifiedArtifact(v: unknown): v is RatifiedArtifact {
  if (!isObject(v)) return false
  return safeId(v.artifact_id)
    && safeId(v.request_id)
    && (v.mode === 'fake_auto' || v.mode === 'human_relay')
    && typeof v.revision === 'number'
    && Number.isInteger(v.revision)
    && typeof v.artifact_sha256 === 'string'
    && typeof v.ratified_by === 'string'
    && typeof v.owner_handle === 'string'
    && typeof v.valid_from === 'string'
    && typeof v.expires_at === 'string'
    && typeof v.settings_version === 'number'
    && isNullableSafeId(v.replaces_artifact_id)
    && typeof v.graph_release_ref === 'string'
    && typeof v.class === 'string'
    && typeof v.simulation === 'boolean'
}

function isValidInspectedArtifact(v: unknown): v is InspectedArtifact {
  if (!isValidRatifiedArtifact(v)) return false
  const o = v as Record<string, unknown>
  return Array.isArray(o.contacts)
    && o.contacts.every(isValidContact)
    && typeof o.template_text === 'string'
    && isObject(o.slot_types)
    && (o.revocation === null || isValidRevocation(o.revocation))
    && typeof o.effective_status === 'string'
    && typeof o.proof_status === 'string'
    && isNullableString(o.runtime_reason)
}

function isValidRevocationReply(v: unknown): v is RevocationReply {
  if (!isObject(v)) return false
  return safeId(v.artifact_id)
    && safeId(v.request_id)
    && typeof v.revoked_at === 'string'
    && typeof v.revoked_by === 'string'
    && typeof v.already_recorded === 'boolean'
}

function canClaimEpisode(ep: HandoffEpisode): boolean {
  if (ep.phase === 'human_confirmed' && !ep.recovery_pending) return false
  if (ep.owner_operator_id !== null && ep.owner_status === 'active') return false
  return true
}

function decodeContactsDraft(raw: string): HandoffContact[] {
  if (!raw) return [{ contact_ref: '', endpoint: '' }]
  try {
    const parsed: unknown = JSON.parse(raw)
    if (Array.isArray(parsed) && parsed.length >= 1 && parsed.length <= MAX_CONTACTS && parsed.every(isValidContact)) {
      return parsed
    }
  } catch {
    // Fall back to one blank contact row if draft text is malformed.
  }
  return [{ contact_ref: '', endpoint: '' }]
}

function encodeContactsDraft(rows: HandoffContact[]): string {
  return JSON.stringify(rows)
}

function decodeModeDraft(raw: string): HandoffMode {
  return raw === 'fake_auto' ? 'fake_auto' : 'human_relay'
}

async function throwHandoffRefusal(r: Response, fallback: string): Promise<never> {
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

async function readRefusalMessage(r: Response, fallback: string): Promise<string> {
  try {
    await throwHandoffRefusal(r, fallback)
  } catch (err) {
    const msg = err instanceof Error ? err.message : ''
    return visibleOrFallback(msg, `${fallback} (${r.status})`)
  }
  return `${fallback} (${r.status})`
}

async function parseHandoffResponse(
  r: Response,
  fallback: string,
): Promise<unknown> {
  if (!r.ok) {
    const spoken = await readRefusalMessage(r, fallback)
    const next = new Error(spoken)
    errorHttpStatus.set(next, r.status)
    tagAuthError(next, r)
    throw next
  }
  return r.json().catch(() => null)
}

/** Thin presentation wrapper around the shared house `useHoldToSignCeremony`
 *  (`./holdToSign`), keeping all operator prose and a11y naming declarative in
 *  panel JSX. */
function HoldToSign({
  ready,
  sending,
  seatEpoch,
  slotKey,
  ceremonyStore,
  draftKey,
  label,
  small,
  weight,
  named,
  onCommit,
}: {
  ready: boolean
  sending: boolean
  seatEpoch: number
  slotKey: string
  ceremonyStore: HoldToSignStore
  draftKey: string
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
    ceremonyKey: slotKey,
    store: ceremonyStore,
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
      <p className="wnote" id={weightId}>{weight}</p>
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
            Cancel
          </button>
        </div>
      )}
    </div>
  )
}

function RatifyContactRow({
  idx,
  baseId,
  row,
  errs,
  contactsProblem,
  contactsErrId,
  canRemove,
  sending,
  focusSeq,
  onUpdate,
  onRemove,
}: {
  idx: number
  baseId: string
  row: HandoffContact
  errs: { refInvalid: boolean; endpointInvalid: boolean; dupRef: boolean; dupEndpoint: boolean }
  contactsProblem: string | null
  contactsErrId: string
  canRemove: boolean
  sending: boolean
  focusSeq: number
  onUpdate: (index: number, field: 'contact_ref' | 'endpoint', value: string) => void
  onRemove: (index: number) => void
}) {
  const refInput = useRef<HTMLInputElement | null>(null)
  useEffect(() => {
    if (focusSeq > 0) refInput.current?.focus()
  }, [focusSeq])

  const refInputId = `${baseId}-contact-ref-${idx}`
  const refHintId = `${baseId}-contact-ref-err-${idx}`
  const epInputId = `${baseId}-contact-endpoint-${idx}`
  const epHintId = `${baseId}-contact-endpoint-err-${idx}`

  return (
    <div className="seform">
      <label className="reasonlabel" htmlFor={refInputId}>
        {`Contact ${idx + 1} ref`}
      </label>
      <input
        ref={refInput}
        id={refInputId}
        className="reasonin mono"
        value={row.contact_ref}
        disabled={sending}
        aria-invalid={errs.refInvalid || errs.dupRef ? true : undefined}
        aria-describedby={
          errs.refInvalid ? refHintId : errs.dupRef && contactsProblem ? contactsErrId : undefined
        }
        onChange={(ev) => onUpdate(idx, 'contact_ref', ev.target.value)}
      />
      {errs.refInvalid && (
        <p className="sehint" id={refHintId}>
          Contact ref must be 1 to 64 visible ASCII characters without spaces.
        </p>
      )}

      <label className="reasonlabel" htmlFor={epInputId}>
        {`Contact ${idx + 1} endpoint (555-01xx)`}
      </label>
      <input
        id={epInputId}
        className="reasonin mono"
        value={row.endpoint}
        disabled={sending}
        aria-invalid={errs.endpointInvalid || errs.dupEndpoint ? true : undefined}
        aria-describedby={
          errs.endpointInvalid ? epHintId : errs.dupEndpoint && contactsProblem ? contactsErrId : undefined
        }
        onChange={(ev) => onUpdate(idx, 'endpoint', ev.target.value)}
      />
      {errs.endpointInvalid && (
        <p className="sehint" id={epHintId}>
          Endpoint must match fictional reserved format 555-01xx.
        </p>
      )}

      {canRemove && (
        <button
          type="button"
          className="quiet"
          disabled={sending}
          onClick={() => onRemove(idx)}
        >
          {`Remove contact ${idx + 1}`}
        </button>
      )}
    </div>
  )
}

function RatifyArtifactForm({
  seat,
  sending,
  seatEpoch,
  ceremonyStore,
  once,
  prefillReplacesId,
  onConsumedPrefill,
  onRatified,
  onRatifyForbidden,
}: {
  seat: Seat
  sending: boolean
  seatEpoch: number
  ceremonyStore: HoldToSignStore
  once: (send: () => Promise<void>) => Promise<void>
  prefillReplacesId: string | null
  onConsumedPrefill: () => void
  onRatified: (artifact: RatifiedArtifact | null, message: string, originSeat: string, originEpoch: number) => void
  onRatifyForbidden: (originSeat: string, originEpoch: number) => void
}) {
  const baseId = useId()
  const ownerId = `${baseId}-owner`
  const ownerErrId = `${baseId}-owner-err`
  const replacesId = `${baseId}-replaces`
  const replacesErrId = `${baseId}-replaces-err`
  const modeId = `${baseId}-mode`
  const contactsErrId = `${baseId}-contacts-err`
  const reasonId = `${baseId}-reason`
  const reasonErrId = `${baseId}-reason-err`

  const [ownerHandle, setOwnerHandle] = useDraft('eh:ratify:owner')
  const [replacesArtifactId, setReplacesArtifactId] = useDraft('eh:ratify:replaces')
  const [modeDraft, setModeDraft] = useDraft('eh:ratify:mode')
  const [contactsDraft, setContactsDraft] = useDraft('eh:ratify:contacts')
  const [reason, setReason] = useDraft('eh:ratify:reason')
  const [reqSlot, setReqSlot] = useDraft('eh:ratify:req')
  const answer = useAct(
    setReason, setOwnerHandle, setReplacesArtifactId, setModeDraft, setContactsDraft, setReqSlot,
  )
  const route = '/api/console/emergency-handoff/artifacts'
  const [refused, setRefused] = useRefusal(route)
  const [touched, setTouched] = useState(false)
  const [focusTarget, setFocusTarget] = useState<{ idx: number; seq: number }>({ idx: -1, seq: 0 })

  useEffect(() => {
    if (!prefillReplacesId) return
    if (sending) {
      onConsumedPrefill()
      return
    }
    setReplacesArtifactId(prefillReplacesId)
    setRefused(null)
    onConsumedPrefill()
  }, [prefillReplacesId, sending, setReplacesArtifactId, setRefused, onConsumedPrefill])

  const mode = decodeModeDraft(modeDraft)
  const contacts = decodeContactsDraft(contactsDraft)

  const ownerValid = REF_RE.test(ownerHandle)
  const replacesValid = replacesArtifactId === '' || UUID_RE.test(replacesArtifactId)

  const refCounts = new Map<string, number>()
  const endpointCounts = new Map<string, number>()
  for (const c of contacts) {
    if (REF_RE.test(c.contact_ref)) {
      refCounts.set(c.contact_ref, (refCounts.get(c.contact_ref) || 0) + 1)
    }
    if (ENDPOINT_RE.test(c.endpoint)) {
      endpointCounts.set(c.endpoint, (endpointCounts.get(c.endpoint) || 0) + 1)
    }
  }
  const contactRowErrors = contacts.map((c) => ({
    refInvalid: c.contact_ref !== '' && !REF_RE.test(c.contact_ref),
    endpointInvalid: c.endpoint !== '' && !ENDPOINT_RE.test(c.endpoint),
    dupRef: REF_RE.test(c.contact_ref) && (refCounts.get(c.contact_ref) || 0) > 1,
    dupEndpoint: ENDPOINT_RE.test(c.endpoint) && (endpointCounts.get(c.endpoint) || 0) > 1,
  }))

  let contactsProblem: string | null = null
  let allContactsFilled = contacts.length >= 1 && contacts.length <= MAX_CONTACTS
  for (let i = 0; i < contacts.length; i += 1) {
    const c = contacts[i]
    const errs = contactRowErrors[i]
    if (!REF_RE.test(c.contact_ref) || !ENDPOINT_RE.test(c.endpoint)) {
      allContactsFilled = false
    }
    if (errs.dupRef || errs.dupEndpoint) {
      contactsProblem = 'Ladder contact refs and endpoints must be unique.'
      allContactsFilled = false
    }
  }

  const rProblem = reasonProblem(reason)
  const draftKey = `${ownerHandle}\u0000${replacesArtifactId}\u0000${mode}\u0000${contactsDraft}\u0000${reason}`
  const resolveRequestId = useSeatRequestId(draftKey, reqSlot, setReqSlot)

  const payloadValid = ownerValid && replacesValid && allContactsFilled && contactsProblem === null
  const ready = hasVisibleCharacter(reason) && rProblem === null && payloadValid

  function updateContact(index: number, field: 'contact_ref' | 'endpoint', value: string) {
    setRefused(null)
    const next = contacts.map((row, idx) => (idx === index ? { ...row, [field]: value } : row))
    setContactsDraft(encodeContactsDraft(next))
  }

  function addContact() {
    if (contacts.length >= MAX_CONTACTS) return
    setRefused(null)
    const nextLen = contacts.length + 1
    if (nextLen >= MAX_CONTACTS) {
      setFocusTarget((prev) => ({ idx: nextLen - 1, seq: prev.seq + 1 }))
    }
    setContactsDraft(encodeContactsDraft([...contacts, { contact_ref: '', endpoint: '' }]))
  }

  function removeContact(index: number) {
    if (contacts.length <= 1) return
    setRefused(null)
    const nextLen = contacts.length - 1
    setFocusTarget((prev) => ({ idx: Math.min(index, nextLen - 1), seq: prev.seq + 1 }))
    setContactsDraft(encodeContactsDraft(contacts.filter((_, idx) => idx !== index)))
  }

  async function submit(): Promise<boolean> {
    if (!payloadValid) return false
    const originSeat = seat.handle
    const originEpoch = seatEpoch
    const reqId = resolveRequestId()
    const replacesIdOrNull = replacesArtifactId === '' ? null : replacesArtifactId
    const contactList = contacts.map((c) => ({ contact_ref: c.contact_ref, endpoint: c.endpoint }))
    const sizeBytes = new TextEncoder().encode(JSON.stringify({
      request_id: reqId,
      replaces_artifact_id: replacesIdOrNull,
      reason,
      owner_handle: ownerHandle,
      contacts: contactList,
      template_id: HANDOFF_TEMPLATE_ID,
      mode,
    })).length
    if (sizeBytes > MAX_BODY_BYTES) {
      setRefused('The handoff request exceeds the 16 KiB limit.')
      return false
    }
    let accepted = false
    await once(async () => {
      setRefused(null)
      try {
        const r = answer(await fetch('/api/console/emergency-handoff/artifacts', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            request_id: reqId,
            replaces_artifact_id: replacesIdOrNull,
            reason,
            owner_handle: ownerHandle,
            contacts: contactList,
            template_id: HANDOFF_TEMPLATE_ID,
            mode,
          }),
        }))
        const res = await parseHandoffResponse(
          r,
          'ratifying the handoff artifact was refused',
        )
        accepted = true
        setTouched(false)
        if (isValidRatifiedArtifact(res)) {
          onRatified(
            res,
            `Ratified emergency handoff artifact ${res.artifact_id} (revision ${res.revision}).`,
            originSeat,
            originEpoch,
          )
        } else {
          onRatified(null, 'Emergency handoff artifact ratified.', originSeat, originEpoch)
        }
      } catch (err) {
        const raw = err instanceof Error ? err.message : ''
        const spoken = visibleOrFallback(raw, 'ratifying the handoff artifact failed')
        setRefused(spoken, authEpochOf(err))
        if (httpStatusOf(err) === 403) {
          onRatifyForbidden(originSeat, originEpoch)
        }
      }
    })
    return accepted
  }

  return (
    <div className="card esccard">
      <div className="escwhat">Ratify handoff artifact</div>
      <p className="escmeta">
        Template <span className="mono">{HANDOFF_TEMPLATE_ID}</span> · fictional reserved endpoints{' '}
        <span className="mono">555-0100</span> to <span className="mono">555-0199</span> only.
      </p>
      <div className="escact">
        <label className="reasonlabel" htmlFor={ownerId}>
          Owner handle
        </label>
        <input
          id={ownerId}
          className="reasonin mono"
          value={ownerHandle}
          disabled={sending}
          aria-invalid={ownerHandle !== '' && !ownerValid ? true : undefined}
          aria-describedby={ownerHandle !== '' && !ownerValid ? ownerErrId : undefined}
          onChange={(ev) => { setRefused(null); setOwnerHandle(ev.target.value) }}
        />
        {ownerHandle !== '' && !ownerValid && (
          <p className="sehint" id={ownerErrId}>
            Owner handle must be 1 to 64 visible ASCII characters without spaces.
          </p>
        )}

        <label className="reasonlabel" htmlFor={replacesId}>
          Replaces artifact ID (optional canonical UUID)
        </label>
        <input
          id={replacesId}
          className="reasonin mono"
          value={replacesArtifactId}
          disabled={sending}
          aria-invalid={!replacesValid ? true : undefined}
          aria-describedby={!replacesValid ? replacesErrId : undefined}
          onChange={(ev) => { setRefused(null); setReplacesArtifactId(ev.target.value) }}
        />
        {!replacesValid && (
          <p className="sehint" id={replacesErrId}>
            Leave blank for an initial artifact, or enter a lowercase canonical UUID.
          </p>
        )}

        <label className="reasonlabel" htmlFor={modeId}>
          Handoff mode
        </label>
        <select
          id={modeId}
          className="reasonin mono"
          value={mode}
          disabled={sending}
          onChange={(ev) => { setRefused(null); setModeDraft(ev.target.value) }}
        >
          <option value="human_relay">human_relay</option>
          <option value="fake_auto">fake_auto</option>
        </select>

        {contacts.map((row, idx) => (
          <RatifyContactRow
            key={idx}
            idx={idx}
            baseId={baseId}
            row={row}
            errs={contactRowErrors[idx]}
            contactsProblem={contactsProblem}
            contactsErrId={contactsErrId}
            canRemove={contacts.length > 1}
            sending={sending}
            focusSeq={focusTarget.idx === idx ? focusTarget.seq : 0}
            onUpdate={updateContact}
            onRemove={removeContact}
          />
        ))}

        {contactsProblem && (
          <p className="sehint" id={contactsErrId}>{contactsProblem}</p>
        )}

        {contacts.length < MAX_CONTACTS && (
          <div className="actrow">
            <button
              type="button"
              className="quiet"
              disabled={sending}
              onClick={addContact}
            >
              Add contact
            </button>
          </div>
        )}

        <label className="reasonlabel" htmlFor={reasonId}>
          Why you are ratifying this handoff artifact, in your words
        </label>
        <input
          id={reasonId}
          className="reasonin"
          value={reason}
          disabled={sending}
          aria-invalid={touched && rProblem !== null ? true : undefined}
          aria-describedby={touched && rProblem !== null ? reasonErrId : undefined}
          onChange={(ev) => { setTouched(true); setRefused(null); setReason(ev.target.value) }}
          onBlur={() => setTouched(true)}
        />
        {touched && rProblem !== null && (
          <p className="sehint" id={reasonErrId}>{rProblem}</p>
        )}

        <HoldToSign
          ready={ready}
          sending={sending}
          seatEpoch={seatEpoch}
          slotKey="ratify"
          ceremonyStore={ceremonyStore}
          draftKey={draftKey}
          label="Hold to ratify handoff artifact"
          small={`ratified by ${signerName(seat)} · reason required · sealed`}
          weight="Seals this fictional standing handoff artifact under your seat."
          onCommit={submit}
        />

        {refused && (
          <p className="refused" role="status">{refused}</p>
        )}
      </div>
    </div>
  )
}

function RevokeArtifactForm({
  artifact,
  seat,
  seatEpoch,
  ceremonyStore,
  onRevoked,
  onStaleRevoke,
}: {
  artifact: InspectedArtifact
  seat: Seat
  seatEpoch: number
  ceremonyStore: HoldToSignStore
  onRevoked: (artifactId: string, message: string, originSeat: string, originEpoch: number) => void
  onStaleRevoke: (artifactId: string, originSeat: string, originEpoch: number) => void
}) {
  const baseId = useId()
  const reasonId = `${baseId}-revoke-reason`
  const reasonErrId = `${baseId}-revoke-reason-err`

  const [reason, setReason] = useDraft(`eh:revoke:reason:${artifact.artifact_id}`)
  const [reqSlot, setReqSlot] = useDraft(`eh:revoke:req:${artifact.artifact_id}`)
  const answer = useAct(setReason, setReqSlot)
  const route = `/api/console/emergency-handoff/artifacts/${encodeURIComponent(artifact.artifact_id)}/revoke`
  const [sending, once] = useInFlight(route)
  const [refused, setRefused] = useRefusal(route)
  const store = useContext(Drafts)
  const [staleRefusalRaw, setStaleRefusalRaw] = useRefusal(STALE_REFUSAL_KEY)
  const [touched, setTouched] = useState(false)
  const staleSource = `artifact:${artifact.artifact_id}`

  const clearOwnStaleRefusal = useCallback(() => {
    const cur = store ? store.refusal(STALE_REFUSAL_KEY) : staleRefusalRaw
    const next = removeStaleRefusal(cur, staleSource, 'revoke', artifact.artifact_id)
    if (next !== cur) setStaleRefusalRaw(next)
  }, [artifact.artifact_id, setStaleRefusalRaw, staleRefusalRaw, staleSource, store])

  const rProblem = reasonProblem(reason)
  const draftKey = `${artifact.artifact_id}\u0000${reason}`
  const resolveRequestId = useSeatRequestId(draftKey, reqSlot, setReqSlot)
  const ready = hasVisibleCharacter(reason) && rProblem === null

  async function submit(): Promise<boolean> {
    const originSeat = seat.handle
    const originEpoch = seatEpoch
    const reqId = resolveRequestId()
    let accepted = false
    await once(async () => {
      setRefused(null)
      clearOwnStaleRefusal()
      try {
        const r = answer(await fetch(
          `/api/console/emergency-handoff/artifacts/${encodeURIComponent(artifact.artifact_id)}/revoke`,
          {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ request_id: reqId, reason }),
          },
        ))
        const res = await parseHandoffResponse(
          r,
          'revoking the handoff artifact was refused',
        )
        accepted = true
        setTouched(false)
        clearOwnStaleRefusal()
        const already = isValidRevocationReply(res) && res.already_recorded
        onRevoked(
          artifact.artifact_id,
          already
            ? `Revocation for artifact ${artifact.artifact_id} was already recorded.`
            : `Revoked emergency handoff artifact ${artifact.artifact_id}.`,
          originSeat,
          originEpoch,
        )
      } catch (err) {
        const raw = err instanceof Error ? err.message : ''
        const spoken = visibleOrFallback(raw, 'revoking the handoff artifact failed')
        const epoch = authEpochOf(err)
        setRefused(spoken, epoch)
        const status = httpStatusOf(err)
        if (status === 409 || status === 404 || status === 403) {
          setStaleRefusalRaw(
            upsertStaleRefusal(store ? store.refusal(STALE_REFUSAL_KEY) : staleRefusalRaw, {
              kind: 'revoke',
              targetId: artifact.artifact_id,
              source: staleSource,
              message: spoken,
            }),
            epoch,
          )
          onStaleRevoke(artifact.artifact_id, originSeat, originEpoch)
        }
      }
    })
    return accepted
  }

  return (
    <div className="escact">
      <label className="reasonlabel" htmlFor={reasonId}>
        Why you are revoking this artifact, in your words
      </label>
      <input
        id={reasonId}
        className="reasonin"
        value={reason}
        disabled={sending}
        aria-invalid={touched && rProblem !== null ? true : undefined}
        aria-describedby={touched && rProblem !== null ? reasonErrId : undefined}
        onChange={(ev) => {
          setTouched(true)
          setRefused(null)
          clearOwnStaleRefusal()
          setReason(ev.target.value)
        }}
        onBlur={() => setTouched(true)}
      />
      {touched && rProblem !== null && (
        <p className="sehint" id={reasonErrId}>{rProblem}</p>
      )}

      <HoldToSign
        ready={ready}
        sending={sending}
        seatEpoch={seatEpoch}
        slotKey={`revoke:${artifact.artifact_id}`}
        ceremonyStore={ceremonyStore}
        draftKey={draftKey}
        label="Hold to revoke artifact"
        small={`revoked by ${signerName(seat)} · reason required · sealed`}
        weight="Records an immutable revocation for this standing handoff artifact."
        onCommit={submit}
      />

      {refused && (
        <p className="refused" role="status">{refused}</p>
      )}
    </div>
  )
}

function ClaimEpisodeForm({
  episode,
  seat,
  seatEpoch,
  ceremonyStore,
  prefix,
  source,
  whoId,
  metaId,
  onClaimed,
  onStaleClaim,
}: {
  episode: HandoffEpisode
  seat: Seat
  seatEpoch: number
  ceremonyStore: HoldToSignStore
  prefix: string
  source: string
  whoId: string
  metaId: string
  onClaimed: (episodeId: string, message: string, originSeat: string, originEpoch: number) => void
  onStaleClaim: (originSeat: string, originEpoch: number) => void
}) {
  const formBaseId = useId()
  const reasonId = `${formBaseId}-reason`
  const reasonLabelId = `${formBaseId}-reason-label`
  const reasonErrId = `${formBaseId}-reason-err`
  const actId = `${formBaseId}-act`

  const [reason, setReason] = useDraft(`eh:claim:reason:${episode.episode_id}`)
  const [reqSlot, setReqSlot] = useDraft(`eh:claim:req:${episode.episode_id}`)
  const answer = useAct(setReason, setReqSlot)
  const route = `/api/console/emergency-handoffs/${encodeURIComponent(episode.episode_id)}/claim`
  const [sending, once] = useInFlight(route)
  const [refused, setRefused] = useRefusal(route)
  const store = useContext(Drafts)
  const [staleRefusalRaw, setStaleRefusalRaw] = useRefusal(STALE_REFUSAL_KEY)
  const [touched, setTouched] = useState(false)

  const clearOwnStaleRefusal = useCallback(() => {
    const cur = store ? store.refusal(STALE_REFUSAL_KEY) : staleRefusalRaw
    const next = removeStaleRefusal(cur, source, 'claim', episode.episode_id)
    if (next !== cur) setStaleRefusalRaw(next)
  }, [episode.episode_id, setStaleRefusalRaw, source, staleRefusalRaw, store])

  const rProblem = reasonProblem(reason)
  const draftKey = `${episode.card_id}\u0000${episode.episode_id}\u0000${reason}`
  const resolveRequestId = useSeatRequestId(draftKey, reqSlot, setReqSlot)
  const ready = hasVisibleCharacter(reason) && rProblem === null

  async function submit(): Promise<boolean> {
    const originSeat = seat.handle
    const originEpoch = seatEpoch
    const reqId = resolveRequestId()
    let accepted = false
    await once(async () => {
      setRefused(null)
      clearOwnStaleRefusal()
      try {
        const r = answer(await fetch(
          `/api/console/emergency-handoffs/${encodeURIComponent(episode.episode_id)}/claim`,
          {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ request_id: reqId, reason }),
          },
        ))
        await parseHandoffResponse(
          r,
          'claiming this emergency handoff episode was refused',
        )
        accepted = true
        setTouched(false)
        clearOwnStaleRefusal()
        onClaimed(
          episode.episode_id,
          `Claimed emergency handoff episode ${episode.episode_id}.`,
          originSeat,
          originEpoch,
        )
      } catch (err) {
        const raw = err instanceof Error ? err.message : ''
        const spoken = visibleOrFallback(raw, 'claiming this emergency handoff episode failed')
        const epoch = authEpochOf(err)
        setRefused(spoken, epoch)
        const status = httpStatusOf(err)
        if (status === 409 || status === 404 || status === 403) {
          setStaleRefusalRaw(
            upsertStaleRefusal(store ? store.refusal(STALE_REFUSAL_KEY) : staleRefusalRaw, {
              kind: 'claim',
              targetId: episode.episode_id,
              source,
              message: spoken,
            }),
            epoch,
          )
          onStaleClaim(originSeat, originEpoch)
        }
      }
    })
    return accepted
  }

  const showHint = touched && rProblem !== null

  return (
    <div className="escact">
      <label className="reasonlabel" htmlFor={reasonId} id={reasonLabelId}>
        Why you are claiming this handoff episode, in your words
      </label>
      <input
        id={reasonId}
        className="reasonin"
        value={reason}
        disabled={sending}
        aria-labelledby={`${whoId} ${reasonLabelId}`}
        aria-describedby={showHint ? `${metaId} ${reasonErrId}` : metaId}
        aria-invalid={showHint ? true : undefined}
        onChange={(ev) => {
          setTouched(true)
          setRefused(null)
          clearOwnStaleRefusal()
          setReason(ev.target.value)
        }}
        onBlur={() => setTouched(true)}
      />
      {showHint && (
        <p className="sehint" id={reasonErrId}>{rProblem}</p>
      )}

      <HoldToSign
        ready={ready}
        sending={sending}
        seatEpoch={seatEpoch}
        slotKey={`claim:${prefix}:${episode.episode_id}`}
        ceremonyStore={ceremonyStore}
        draftKey={draftKey}
        label="Hold to claim handoff episode"
        small={`claimed by ${signerName(seat)} · reason required · sealed`}
        weight="Assigns ownership of this open emergency handoff episode to your seat."
        named={{ act: actId, name: whoId, description: metaId }}
        onCommit={submit}
      />

      {refused && (
        <p className="refused" role="status">{refused}</p>
      )}
    </div>
  )
}

function EpisodeRow({
  episode,
  seat,
  seatEpoch,
  ceremonyStore,
  prefix,
  whoRef,
  onInspectArtifact,
  onClaimed,
  onStaleClaim,
}: {
  episode: HandoffEpisode
  seat: Seat
  seatEpoch: number
  ceremonyStore: HoldToSignStore
  prefix: string
  whoRef?: (el: HTMLDivElement | null) => void
  onInspectArtifact: (artifactId: string) => void
  onClaimed: (episodeId: string, message: string, originSeat: string, originEpoch: number) => void
  onStaleClaim: (originSeat: string, originEpoch: number) => void
}) {
  const rowBaseId = useId()
  const whoId = `${rowBaseId}-who`
  const metaId = `${rowBaseId}-meta`
  const loud = episode.phase === 'manual_required' || episode.recovery_pending
  const claimable = canClaimEpisode(episode)

  return (
    <article className={`esc${loud ? ' high' : ''}`}>
      <div className="esckick">
        {episode.phase}
        {episode.manual_reason ? ` · ${episode.manual_reason}` : ''}
        {episode.recovery_pending ? ' · recovery pending' : ''}
      </div>
      <div className="escwho" id={whoId} tabIndex={-1} ref={whoRef}>{episode.episode_id}</div>
      <div className="escmeta" id={metaId}>
        card <span className="mono">{episode.card_id}</span>
        {' · '}
        owner{' '}
        <span className="mono">
          {episode.owner_handle ? `${episode.owner_handle} (${episode.owner_status})` : episode.owner_status}
        </span>
        {' · '}
        page <span className="mono">{episode.page_status}</span>
        {episode.artifact_id && (
          <>
            {' · '}artifact <span className="mono">{episode.artifact_id}</span>
          </>
        )}
        {episode.attempts.length > 0 && (
          <>
            {' · '}
            {`${episode.attempts.length} ${episode.attempts.length === 1 ? 'attempt' : 'attempts'}`}
          </>
        )}
      </div>

      {episode.artifact_id && (
        <div className="actrow">
          <button
            type="button"
            className="quiet"
            onClick={() => onInspectArtifact(episode.artifact_id!)}
          >
            {`Inspect artifact ${episode.artifact_id}`}
          </button>
        </div>
      )}

      {episode.attempts.length > 0 && (
        <ul>
          {episode.attempts.map((a) => (
            <li key={a.attempt_id} className="escmeta">
              <span className="mono">
                {`#${a.contact_index} ${a.contact_ref} · ${a.status} · outbox ${a.outbox_state}`}
                {a.outcome ? ` · ${a.outcome}` : ''}
              </span>
            </li>
          ))}
        </ul>
      )}

      {claimable ? (
        <ClaimEpisodeForm
          episode={episode}
          seat={seat}
          seatEpoch={seatEpoch}
          ceremonyStore={ceremonyStore}
          prefix={prefix}
          source={prefix === 'card' ? `card:${episode.card_id}` : 'list'}
          whoId={whoId}
          metaId={metaId}
          onClaimed={onClaimed}
          onStaleClaim={onStaleClaim}
        />
      ) : (
        <p className="unsigned">
          {episode.owner_handle && episode.owner_status === 'active'
            ? `Owned by ${episode.owner_handle}.`
            : 'No open claim task on this episode.'}
        </p>
      )}
    </article>
  )
}

type CardReadState =
  | { kind: 'loading' }
  | { kind: 'ok'; epoch: number; data: CardHandoffRead }
  | { kind: 'not_found'; message: string }
  | { kind: 'error'; message: string }

function CardHandoffSection({
  cardId,
  seat,
  seatEpoch,
  ceremonyStore,
  refreshEpoch,
  staleRefreshEpoch,
  onShieldForbidden,
  onInspectArtifact,
  onClaimed,
  onStaleClaim,
  onCardClaimableChange,
  onClearCardStale,
}: {
  cardId: string
  seat: Seat
  seatEpoch: number
  ceremonyStore: HoldToSignStore
  refreshEpoch: number
  staleRefreshEpoch: number
  onShieldForbidden: (originSeat: string, originEpoch: number) => void
  onInspectArtifact: (artifactId: string) => void
  onClaimed: (episodeId: string, message: string, originSeat: string, originEpoch: number) => void
  onStaleClaim: (originSeat: string, originEpoch: number) => void
  onCardClaimableChange: (episodeId: string | null) => void
  onClearCardStale: (cardId: string) => void
}) {
  const read = useConsoleRead()
  const [state, setState] = useState<CardReadState>(() => (
    safeId(cardId)
      ? { kind: 'loading' }
      : { kind: 'error', message: 'Per-card emergency handoff could not be read: invalid card ID.' }
  ))
  const [localRefresh, setLocalRefresh] = useState(0)
  const seqRef = useRef(0)
  const prevHardRefreshRef = useRef({
    cardId,
    seatHandle: seat.handle,
    refreshEpoch,
    localRefresh,
  })

  const renderedClaimableEpisodeId = state.kind === 'ok'
    && state.epoch === refreshEpoch
    && state.data.episode !== null
    && canClaimEpisode(state.data.episode)
    ? state.data.episode.episode_id
    : null

  useLayoutEffect(() => {
    onCardClaimableChange(renderedClaimableEpisodeId)
    return () => { onCardClaimableChange(null) }
  }, [onCardClaimableChange, renderedClaimableEpisodeId])

  useEffect(() => {
    const seq = ++seqRef.current
    const originSeat = seat.handle
    const originEpoch = seatEpoch
    const forEpoch = refreshEpoch
    let live = true
    const hardReset = prevHardRefreshRef.current.cardId !== cardId
      || prevHardRefreshRef.current.seatHandle !== originSeat
      || prevHardRefreshRef.current.refreshEpoch !== refreshEpoch
      || prevHardRefreshRef.current.localRefresh !== localRefresh
    prevHardRefreshRef.current = {
      cardId,
      seatHandle: originSeat,
      refreshEpoch,
      localRefresh,
    }
    if (!safeId(cardId)) {
      setState({ kind: 'error', message: 'Per-card emergency handoff could not be read: invalid card ID.' })
      return () => { live = false }
    }
    if (hardReset) {
      setState({ kind: 'loading' })
    }
    read(`/api/console/cards/${encodeURIComponent(cardId)}/emergency-handoff`)
      .then(async (r) => {
        if (!live || seq !== seqRef.current) return
        if (r.status === 403) {
          onShieldForbidden(originSeat, originEpoch)
          return
        }
        if (r.status === 404) {
          const msg = await readRefusalMessage(r, 'No handoff record is available for this card.')
          if (live && seq === seqRef.current) {
            setState({
              kind: 'not_found',
              message: visibleOrFallback(msg, 'No handoff record is available for this card.'),
            })
          }
          return
        }
        if (!r.ok) {
          const msg = await readRefusalMessage(r, 'Per-card emergency handoff could not be read')
          if (live && seq === seqRef.current) {
            setState({ kind: 'error', message: msg })
          }
          return
        }
        const body: unknown = await r.json().catch(() => null)
        if (!live || seq !== seqRef.current) return
        if (!isValidCardHandoff(body)) {
          setState({ kind: 'error', message: 'Per-card emergency handoff answered with an incomplete record.' })
          return
        }
        setState({ kind: 'ok', epoch: forEpoch, data: body })
      })
      .catch((err: unknown) => {
        if (!live || seq !== seqRef.current) return
        const raw = err instanceof Error ? err.message : ''
        setState({
          kind: 'error',
          message: visibleOrFallback(raw, 'Per-card emergency handoff could not be read.'),
        })
      })
    return () => { live = false }
  }, [cardId, seat.handle, seatEpoch, read, refreshEpoch, staleRefreshEpoch, localRefresh, onShieldForbidden])

  return (
    <div className="card esccard">
      <div className="lhead">
        <h3>This card</h3>
        <button
          type="button"
          className="quiet"
          aria-label="Refresh card handoff"
          onClick={() => {
            onClearCardStale(cardId)
            setLocalRefresh((n) => n + 1)
          }}
        >
          Refresh
        </button>
      </div>
      <p className="escmeta">
        Card <span className="mono">{cardId}</span>
      </p>

      {state.kind === 'not_found' && (
        <p className="esccalm">
          {visibleOrFallback(state.message, 'No handoff record is available for this card.')}
        </p>
      )}

      {state.kind === 'error' && (
        <p className="escrefused" role="status">{state.message}</p>
      )}

      {state.kind === 'ok' && state.epoch === refreshEpoch && (
        <>
          <div className="kv">
            <span className="k">Overlay</span>
            <span className="v mono">{state.data.overlay}</span>
          </div>
          <div className="kv">
            <span className="k">Eligibility</span>
            <span className="v mono">{state.data.eligibility}</span>
          </div>
          {state.data.episode ? (
            <EpisodeRow
              key={state.data.episode.episode_id}
              episode={state.data.episode}
              seat={seat}
              seatEpoch={seatEpoch}
              ceremonyStore={ceremonyStore}
              prefix="card"
              onInspectArtifact={onInspectArtifact}
              onClaimed={onClaimed}
              onStaleClaim={onStaleClaim}
            />
          ) : (
            <p className="esccalm">No emergency handoff episode on this card.</p>
          )}
        </>
      )}
    </div>
  )
}

type InspectState =
  | { kind: 'idle' }
  | { kind: 'loading'; id: string }
  | { kind: 'ok'; acted: number; artifact: InspectedArtifact }
  | { kind: 'error'; id: string; message: string }

type ListState =
  | { kind: 'loading' }
  | { kind: 'ok'; acted: number; items: HandoffEpisode[]; nextCursor: string | null; pageError: string | null }
  | { kind: 'error'; message: string; retrying?: boolean }

export function EmergencyHandoff({
  seat,
  cardId = null,
  defaultOpen = false,
}: {
  seat: Seat | null
  cardId?: string | null
  defaultOpen?: boolean
}) {
  const store = useContext(Drafts)
  const read = useConsoleRead()
  const [acted, markActed] = useActed('emergency-handoff')
  const [artifactActed, markArtifactActed] = useActed('emergency-handoff-artifacts')
  const [ratifySending, ratifyOnce] = useInFlight('/api/console/emergency-handoff/artifacts')
  const [staleRefusalRaw] = useRefusal(STALE_REFUSAL_KEY)
  const [expanded, setExpanded] = useState(defaultOpen)
  const [shieldHidden, setShieldHidden] = useState(false)
  const [authorized, setAuthorized] = useState(false)
  const [scope, setScope] = useState<HandoffScope>('open')
  const [listState, setListState] = useState<ListState>({ kind: 'loading' })
  const [loadingMore, setLoadingMore] = useState(false)
  const [staleRefreshEpoch, setStaleRefreshEpoch] = useState(0)
  const [inspectInput, setInspectInput] = useState('')
  const [inspectState, setInspectState] = useState<InspectState>({ kind: 'idle' })
  const [prefillReplacesId, setPrefillReplacesId] = useState<string | null>(null)
  const [statusMessage, setStatusMessage] = useState('')
  const [focusStatusSeq, setFocusStatusSeq] = useState(0)
  const [cardClaimableEpisodeId, setCardClaimableEpisodeId] = useState<string | null>(null)

  const inspectId = useId()
  const inspectErrId = `${inspectId}-err`
  const sectionRef = useRef<HTMLElement | null>(null)
  const focusInsideSectionRef = useRef(false)
  const statusRef = useRef<HTMLParagraphElement | null>(null)
  const staleStatusRef = useRef<HTMLParagraphElement | null>(null)
  const presentedStaleRef = useRef<Map<string, number>>(new Map())
  const lastFocusedStaleRef = useRef<string>('')
  const prevCardIdRef = useRef<string | null>(cardId)
  const prevInspectTargetRef = useRef<string>('')
  const campusHeadingRef = useRef<HTMLHeadingElement | null>(null)
  const errorRefreshBtnRef = useRef<HTMLButtonElement | null>(null)
  const errorRefreshFocusPendingRef = useRef(false)
  const loadMoreBtnRef = useRef<HTMLButtonElement | null>(null)
  const loadMoreFocusPendingRef = useRef(false)
  const prevItemCountRef = useRef(0)
  const loadingMoreRef = useRef(false)
  const listSeqRef = useRef(0)
  const inspectSeqRef = useRef(0)
  const unmountedRef = useRef(false)
  const [ceremonyStore, setCeremonyStore] = useState<HoldToSignStore>(() => createHoldToSignStore())
  const ceremonyStoreDisposedRef = useRef(false)
  const listWhoRefs = useRef<Map<string, HTMLDivElement>>(new Map())

  const seatHandle = seat ? seat.handle : null
  const [shownSeat, setShownSeat] = useState<string | null>(seatHandle)
  const [seatEpoch, setSeatEpoch] = useState(0)
  const seatChangedInRender = shownSeat !== seatHandle
  if (seatChangedInRender) {
    setShownSeat(seatHandle)
    setSeatEpoch((n) => n + 1)
    setShieldHidden(false)
    setAuthorized(false)
    setScope('open')
    setListState({ kind: 'loading' })
    setInspectInput('')
    setInspectState({ kind: 'idle' })
    setPrefillReplacesId(null)
    setStatusMessage('')
    setCardClaimableEpisodeId(null)
    setLoadingMore(false)
  }

  const effectiveSeatEpoch = seatChangedInRender ? seatEpoch + 1 : seatEpoch
  const activeSeatRef = useRef<string | null>(seatHandle)
  activeSeatRef.current = seatHandle
  const seatEpochRef = useRef(effectiveSeatEpoch)
  seatEpochRef.current = effectiveSeatEpoch
  const expandedRef = useRef(expanded)
  expandedRef.current = expanded
  const scopeRef = useRef<HandoffScope>(scope)
  scopeRef.current = scope
  const actedRef = useRef(acted)
  actedRef.current = acted
  const artifactActedRef = useRef(artifactActed)
  artifactActedRef.current = artifactActed

  useEffect(() => {
    unmountedRef.current = false
    return () => {
      unmountedRef.current = true
      loadingMoreRef.current = false
      listSeqRef.current += 1
      inspectSeqRef.current += 1
    }
  }, [])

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

  const prevSeatRef = useRef<string | null>(seatHandle)
  useEffect(() => {
    if (prevSeatRef.current !== seatHandle) {
      prevSeatRef.current = seatHandle
      listSeqRef.current += 1
      inspectSeqRef.current += 1
      loadingMoreRef.current = false
      loadMoreFocusPendingRef.current = false
      errorRefreshFocusPendingRef.current = false
    }
  }, [seatHandle])

  useEffect(() => {
    if (focusStatusSeq === 0) return
    statusRef.current?.focus()
  }, [focusStatusSeq])

  // In the commit itself: run later, it could take the mark of a Refresh pressed
  // on this answer for its own, and that press would then lose its focus.
  useLayoutEffect(() => {
    if (errorRefreshFocusPendingRef.current) {
      if (listState.kind === 'ok') {
        errorRefreshFocusPendingRef.current = false
        const at = document.activeElement
        if (!at || at === document.body) {
          campusHeadingRef.current?.focus()
        }
      } else if (listState.kind === 'error' && listState.retrying !== true) {
        errorRefreshFocusPendingRef.current = false
        const at = document.activeElement
        if (!at || at === document.body) {
          errorRefreshBtnRef.current?.focus()
        }
      }
    }
    if (!loadMoreFocusPendingRef.current) return
    if (listState.kind !== 'ok') {
      loadMoreFocusPendingRef.current = false
      return
    }
    if (listState.nextCursor !== null || listState.pageError !== null) {
      if (!loadingMoreRef.current) loadMoreFocusPendingRef.current = false
      return
    }
    loadMoreFocusPendingRef.current = false
    const at = document.activeElement
    if (at && at !== document.body) return
    const newlyAdded = listState.items[prevItemCountRef.current]
    if (newlyAdded) {
      const target = listWhoRefs.current.get(newlyAdded.episode_id)
      if (target) {
        target.focus()
        return
      }
    }
    campusHeadingRef.current?.focus()
  }, [listState])

  const moveFocusOutOfSection = useCallback(() => {
    const sec = sectionRef.current
    const active = document.activeElement
    const insideOrDropped = Boolean(sec && active instanceof Node && sec.contains(active))
      || (focusInsideSectionRef.current && (!active || active === document.body))
    if (!sec || !insideOrDropped) return
    focusInsideSectionRef.current = false
    const root = sec.closest('main') || document.body
    const preferred: Array<HTMLElement | null> = [
      root.querySelector<HTMLElement>('.mast .meta[tabindex]'),
      root.querySelector<HTMLElement>('h1, [tabindex="-1"]'),
    ]
    for (const candidate of preferred) {
      if (candidate instanceof Node && !sec.contains(candidate)) {
        candidate.focus()
        if (document.activeElement === candidate) return
      }
    }
    const focusables = root.querySelectorAll<HTMLElement>(
      'a[href], button:not([disabled]), summary, input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])',
    )
    for (const el of focusables) {
      if (el instanceof Node && !sec.contains(el)) {
        el.focus()
        if (document.activeElement === el) return
      }
    }
    if (root instanceof HTMLElement && root !== document.body && !sec.contains(root)) {
      if (!root.hasAttribute('tabindex')) root.tabIndex = -1
      root.focus()
    }
  }, [])

  const clearPresentedStale = useCallback((sourceFilter?: string) => {
    if (!store) {
      if (sourceFilter === undefined) presentedStaleRef.current.clear()
      return
    }
    const cur = store.refusal(STALE_REFUSAL_KEY)
    const next = removePresentedStaleRefusals(cur, presentedStaleRef.current, sourceFilter)
    if (next !== cur) {
      store.setRefusal(STALE_REFUSAL_KEY, next)
    }
    if (sourceFilter === undefined) {
      presentedStaleRef.current.clear()
    } else {
      const prefix = sourceFilter.endsWith(':') ? sourceFilter : `${sourceFilter}|`
      for (const k of [...presentedStaleRef.current.keys()]) {
        if (k.startsWith(prefix)) presentedStaleRef.current.delete(k)
      }
    }
  }, [store])

  const announce = useCallback((message: string) => {
    setStatusMessage(message)
    setFocusStatusSeq((n) => n + 1)
  }, [])

  const hideForShield = useCallback((originSeat?: string, originEpoch?: number) => {
    if (unmountedRef.current) return
    if (originSeat !== undefined && activeSeatRef.current !== originSeat) return
    if (originEpoch !== undefined && seatEpochRef.current !== originEpoch) return
    moveFocusOutOfSection()
    setAuthorized(false)
    setShieldHidden(true)
  }, [moveFocusOutOfSection])

  const fetchListPage = useCallback((
    targetScope: HandoffScope,
    cursor: string | null,
    options?: { preserveCurrent?: boolean; forActed?: number },
  ) => {
    const forActed = options && options.forActed !== undefined ? options.forActed : actedRef.current
    if (cursor !== null) {
      if (loadingMoreRef.current) return
      loadingMoreRef.current = true
      setLoadingMore(true)
    } else {
      loadingMoreRef.current = false
      setLoadingMore(false)
      if (!options?.preserveCurrent) {
        setListState((prev) => (prev.kind === 'error' ? { ...prev, retrying: true } : { kind: 'loading' }))
      }
    }
    const originSeat = activeSeatRef.current
    const originEpoch = seatEpochRef.current
    const seq = ++listSeqRef.current
    const cursorPart = cursor ? `&cursor=${encodeURIComponent(cursor)}` : ''
    read(`/api/console/emergency-handoffs?scope=${targetScope}&limit=${HANDOFF_PAGE_LIMIT}${cursorPart}`)
      .then(async (r) => {
        if (unmountedRef.current || seq !== listSeqRef.current || activeSeatRef.current !== originSeat || seatEpochRef.current !== originEpoch) {
          return
        }
        if (r.status === 403) {
          loadingMoreRef.current = false
          hideForShield(originSeat || undefined, originEpoch)
          return
        }
        if (!r.ok) {
          const msg = await readRefusalMessage(r, 'Emergency handoffs could not be read from this seat')
          if (unmountedRef.current || seq !== listSeqRef.current || activeSeatRef.current !== originSeat || seatEpochRef.current !== originEpoch) {
            return
          }
          if (cursor === null) {
            setListState({ kind: 'error', message: msg })
          } else {
            loadingMoreRef.current = false
            setLoadingMore(false)
            setListState((prev) => (prev.kind === 'ok' ? { ...prev, pageError: msg } : prev))
          }
          return
        }
        const body: unknown = await r.json().catch(() => null)
        if (unmountedRef.current || seq !== listSeqRef.current || activeSeatRef.current !== originSeat || seatEpochRef.current !== originEpoch) {
          return
        }
        if (!isValidListing(body)) {
          const msg = 'Emergency handoffs could not be read: incomplete record.'
          if (cursor === null) {
            setListState({ kind: 'error', message: msg })
          } else {
            loadingMoreRef.current = false
            setLoadingMore(false)
            setListState((prev) => (prev.kind === 'ok' ? { ...prev, pageError: msg } : prev))
          }
          return
        }
        setAuthorized(true)
        if (cursor === null) {
          setListState({ kind: 'ok', acted: forActed, items: body.items, nextCursor: body.next_cursor, pageError: null })
        } else {
          loadingMoreRef.current = false
          setLoadingMore(false)
          setListState((prev) => {
            if (prev.kind !== 'ok') {
              return { kind: 'ok', acted: forActed, items: body.items, nextCursor: body.next_cursor, pageError: null }
            }
            const seen = new Set(prev.items.map((item) => item.episode_id))
            const merged = [...prev.items]
            for (const item of body.items) {
              if (!seen.has(item.episode_id)) {
                seen.add(item.episode_id)
                merged.push(item)
              }
            }
            return { kind: 'ok', acted: prev.acted, items: merged, nextCursor: body.next_cursor, pageError: null }
          })
        }
      })
      .catch((err: unknown) => {
        if (unmountedRef.current || seq !== listSeqRef.current || activeSeatRef.current !== originSeat || seatEpochRef.current !== originEpoch) {
          return
        }
        const raw = err instanceof Error ? err.message : ''
        const msg = visibleOrFallback(raw, 'Emergency handoffs could not be read from this seat.')
        if (cursor === null) {
          setListState({ kind: 'error', message: msg })
        } else {
          loadingMoreRef.current = false
          setLoadingMore(false)
          setListState((prev) => (prev.kind === 'ok' ? { ...prev, pageError: msg } : prev))
        }
      })
  }, [read, hideForShield])

  useEffect(() => {
    if (!expanded || !seatHandle || shieldHidden) return
    fetchListPage(scope, null, { forActed: acted })
  }, [expanded, seatHandle, shieldHidden, scope, acted, fetchListPage])

  const inspectArtifactById = useCallback((
    rawId: string,
    options?: { preserveCurrent?: boolean; forActed?: number },
  ) => {
    const targetId = rawId.trim()
    const originSeat = activeSeatRef.current
    const originEpoch = seatEpochRef.current
    const forActed = options && options.forActed !== undefined ? options.forActed : artifactActedRef.current
    setInspectInput(targetId)
    const seq = ++inspectSeqRef.current
    if (!UUID_RE.test(targetId)) {
      setInspectState({
        kind: 'error',
        id: targetId,
        message: 'Enter a canonical lowercase artifact UUID to inspect.',
      })
      return
    }
    if (!options?.preserveCurrent) {
      setInspectState({ kind: 'loading', id: targetId })
    }
    read(`/api/console/emergency-handoff/artifacts/${encodeURIComponent(targetId)}`)
      .then(async (r) => {
        if (unmountedRef.current || seq !== inspectSeqRef.current || activeSeatRef.current !== originSeat || seatEpochRef.current !== originEpoch) return
        if (r.status === 403) {
          hideForShield(originSeat || undefined, originEpoch)
          return
        }
        if (!r.ok) {
          const msg = await readRefusalMessage(r, 'Handoff artifact could not be read')
          if (unmountedRef.current || seq !== inspectSeqRef.current || activeSeatRef.current !== originSeat || seatEpochRef.current !== originEpoch) return
          setInspectState({ kind: 'error', id: targetId, message: msg })
          return
        }
        const body: unknown = await r.json().catch(() => null)
        if (unmountedRef.current || seq !== inspectSeqRef.current || activeSeatRef.current !== originSeat || seatEpochRef.current !== originEpoch) return
        if (!isValidInspectedArtifact(body)) {
          setInspectState({
            kind: 'error',
            id: targetId,
            message: 'Handoff artifact could not be read: incomplete record.',
          })
          return
        }
        setInspectState({ kind: 'ok', acted: forActed, artifact: body })
      })
      .catch((err: unknown) => {
        if (unmountedRef.current || seq !== inspectSeqRef.current || activeSeatRef.current !== originSeat || seatEpochRef.current !== originEpoch) return
        const raw = err instanceof Error ? err.message : ''
        setInspectState({
          kind: 'error',
          id: targetId,
          message: visibleOrFallback(raw, 'Handoff artifact could not be read.'),
        })
      })
  }, [read, hideForShield])

  const inspectedIdForRefresh = inspectState.kind === 'ok' && inspectState.acted !== artifactActed
    ? inspectState.artifact.artifact_id
    : null
  useEffect(() => {
    if (!inspectedIdForRefresh || !expanded || !seatHandle || shieldHidden) return
    inspectArtifactById(inspectedIdForRefresh, { forActed: artifactActed })
  }, [inspectedIdForRefresh, artifactActed, expanded, seatHandle, shieldHidden, inspectArtifactById])

  const handleRatified = useCallback((
    artifact: RatifiedArtifact | null,
    message: string,
    originSeat: string,
    originEpoch: number,
  ) => {
    if (activeSeatRef.current !== originSeat || seatEpochRef.current !== originEpoch) return
    const nextArtifactActed = artifactActedRef.current + 1
    markActed()
    markArtifactActed()
    if (unmountedRef.current) return
    announce(message)
    if (artifact) {
      setInspectInput(artifact.artifact_id)
      if (expandedRef.current) {
        inspectArtifactById(artifact.artifact_id, { forActed: nextArtifactActed })
      } else {
        inspectSeqRef.current += 1
        setInspectState({ kind: 'idle' })
      }
    } else if (!expandedRef.current) {
      inspectSeqRef.current += 1
      setInspectState({ kind: 'idle' })
    }
  }, [announce, inspectArtifactById, markActed, markArtifactActed])

  const handleRatifyForbidden = useCallback((originSeat: string, originEpoch: number) => {
    if (activeSeatRef.current !== originSeat || seatEpochRef.current !== originEpoch) return
    if (unmountedRef.current) {
      markActed()
      return
    }
    if (expandedRef.current) {
      fetchListPage(scopeRef.current, null, { preserveCurrent: true })
    }
  }, [fetchListPage, markActed])

  const handleRevoked = useCallback((
    artifactId: string,
    message: string,
    originSeat: string,
    originEpoch: number,
  ) => {
    if (activeSeatRef.current !== originSeat || seatEpochRef.current !== originEpoch) return
    const nextArtifactActed = artifactActedRef.current + 1
    markActed()
    markArtifactActed()
    if (unmountedRef.current) return
    announce(message)
    if (expandedRef.current) {
      inspectArtifactById(artifactId, { forActed: nextArtifactActed })
    } else {
      inspectSeqRef.current += 1
      setInspectState({ kind: 'idle' })
    }
  }, [announce, inspectArtifactById, markActed, markArtifactActed])

  const handleStaleRevoke = useCallback((artifactId: string, originSeat: string, originEpoch: number) => {
    if (activeSeatRef.current !== originSeat || seatEpochRef.current !== originEpoch) return
    const nextArtifactActed = artifactActedRef.current + 1
    markActed()
    markArtifactActed()
    if (unmountedRef.current) return
    setStatusMessage('')
    if (expandedRef.current) {
      inspectArtifactById(artifactId, { forActed: nextArtifactActed })
    } else {
      inspectSeqRef.current += 1
      setInspectState({ kind: 'idle' })
    }
  }, [inspectArtifactById, markActed, markArtifactActed])

  const handleClaimed = useCallback((
    _episodeId: string,
    message: string,
    originSeat: string,
    originEpoch: number,
  ) => {
    if (activeSeatRef.current !== originSeat || seatEpochRef.current !== originEpoch) return
    markActed()
    if (unmountedRef.current) return
    announce(message)
  }, [announce, markActed])

  const handleStaleClaim = useCallback((originSeat: string, originEpoch: number) => {
    if (activeSeatRef.current !== originSeat || seatEpochRef.current !== originEpoch) return
    if (!unmountedRef.current) setStatusMessage('')
    if (unmountedRef.current || !expandedRef.current) {
      markActed()
      return
    }
    fetchListPage(scopeRef.current, null, { preserveCurrent: true })
    setStaleRefreshEpoch((n) => n + 1)
  }, [fetchListPage, markActed])

  const consumePrefill = useCallback(() => {
    setPrefillReplacesId(null)
  }, [])

  const inspectedTargetId = inspectState.kind === 'ok'
    ? inspectState.artifact.artifact_id
    : inspectState.kind === 'error'
      ? inspectState.id
      : (UUID_RE.test(inspectInput.trim()) ? inspectInput.trim() : '')

  useEffect(() => {
    if (prevCardIdRef.current !== cardId) {
      const prev = prevCardIdRef.current
      prevCardIdRef.current = cardId
      if (prev !== null) clearPresentedStale(`card:${prev}`)
    }
  }, [cardId, clearPresentedStale])

  useEffect(() => {
    if (prevInspectTargetRef.current !== inspectedTargetId) {
      const prev = prevInspectTargetRef.current
      prevInspectTargetRef.current = inspectedTargetId
      if (prev === '') clearPresentedStale('artifact:')
      else clearPresentedStale(`artifact:${prev}`)
    }
  }, [inspectedTargetId, clearPresentedStale])

  const showOperational = !seatChangedInRender && authorized && listState.kind !== 'error'
  const listSettledOk = !seatChangedInRender && listState.kind === 'ok' && listState.acted === acted
  const staleMap = decodeStaleRefusalMap(staleRefusalRaw)
  const inScopeStaleEntries = Object.entries(staleMap.entries).filter(([, entry]) => (
    entry.source === 'list'
    || (cardId !== null && entry.source === `card:${cardId}`)
    || (inspectedTargetId !== ''
      ? entry.source === `artifact:${inspectedTargetId}`
      : entry.source.startsWith('artifact:'))
  ))
  const unmountedStaleEntries = expanded && !seatChangedInRender
    ? inScopeStaleEntries.filter(([, entry]) => {
      const owningFormPresent = showOperational && (
        (entry.kind === 'claim' && (
          (listSettledOk && listState.items.some((ep) => ep.episode_id === entry.targetId && canClaimEpisode(ep)))
          || (cardId !== null && cardClaimableEpisodeId === entry.targetId)
        ))
        || (entry.kind === 'revoke'
          && inspectState.kind === 'ok'
          && inspectState.acted === artifactActed
          && inspectState.artifact.artifact_id === entry.targetId
          && inspectState.artifact.revocation === null)
      )
      return !owningFormPresent
    })
    : []
  const panelStaleMessage = unmountedStaleEntries.map(([, entry]) => entry.message).join(' · ')

  useLayoutEffect(() => {
    if (!expanded || seatChangedInRender || !listSettledOk || unmountedStaleEntries.length === 0) {
      return
    }
    const next = new Map<string, number>(presentedStaleRef.current)
    for (const [key, entry] of unmountedStaleEntries) {
      next.set(key, entry.seq)
    }
    presentedStaleRef.current = next
  }, [expanded, seatChangedInRender, listSettledOk, unmountedStaleEntries])

  useEffect(() => {
    if (!store) return
    return () => {
      const shown = presentedStaleRef.current
      presentedStaleRef.current = new Map()
      const cur = store.refusal(STALE_REFUSAL_KEY)
      const next = removePresentedStaleRefusals(cur, shown)
      if (next !== cur) {
        store.setRefusal(STALE_REFUSAL_KEY, next)
      }
    }
  }, [store])

  useEffect(() => {
    if (!panelStaleMessage) {
      lastFocusedStaleRef.current = ''
      return
    }
    if (lastFocusedStaleRef.current === panelStaleMessage) return
    lastFocusedStaleRef.current = panelStaleMessage
    const at = document.activeElement
    if (!at || at === document.body || at.tagName === 'HTML') {
      staleStatusRef.current?.focus()
    }
  }, [panelStaleMessage])

  if (!seat || !seatHandle || shieldHidden) return null

  const inspectInputInvalid = inspectInput.trim() !== '' && !UUID_RE.test(inspectInput.trim())
  const refreshInspectId = inspectState.kind === 'ok'
    ? inspectState.artifact.artifact_id
    : inspectState.kind === 'error'
      ? inspectState.id
      : inspectInput.trim()

  return (
    <section
      className="holds"
      aria-label="Emergency handoff"
      ref={sectionRef}
      onFocusCapture={() => { focusInsideSectionRef.current = true }}
      onBlurCapture={(ev) => {
        const next = ev.relatedTarget
        if (next instanceof Node && !sectionRef.current?.contains(next)) {
          focusInsideSectionRef.current = false
        }
      }}
    >
      <details className="card esccard" open={expanded}>
        <summary
          onClick={(ev) => {
            ev.preventDefault()
            if (expandedRef.current) clearPresentedStale()
            setExpanded((prev) => !prev)
          }}
        >
          Emergency handoff
        </summary>

        {expanded && (
          <div>
            <p className="exportnote">DRAFT, not locked</p>
            <p role="status" aria-live="polite" tabIndex={-1} ref={statusRef}>
              {statusMessage}
            </p>
            {panelStaleMessage && (
              <p className="escrefused" role="status" tabIndex={-1} ref={staleStatusRef}>
                {panelStaleMessage}
              </p>
            )}

            {listState.kind === 'error' && (
              <div className="card esccard">
                <div className="lhead">
                  <h3 tabIndex={-1} ref={campusHeadingRef}>Campus handoffs</h3>
                  <div className="actrow">
                    <button
                      ref={errorRefreshBtnRef}
                      type="button"
                      className="quiet"
                      disabled={listState.retrying === true}
                      onClick={() => {
                        errorRefreshFocusPendingRef.current = document.activeElement === errorRefreshBtnRef.current
                        fetchListPage(scope, null)
                      }}
                    >
                      Refresh
                    </button>
                  </div>
                </div>
                <p className="escrefused" role="status">{listState.message}</p>
              </div>
            )}

            {showOperational && (
              <>
                {cardId && (
                  <CardHandoffSection
                    key={`${seatHandle}:${cardId}`}
                    cardId={cardId}
                    seat={seat}
                    seatEpoch={seatEpoch}
                    ceremonyStore={ceremonyStore}
                    refreshEpoch={acted}
                    staleRefreshEpoch={staleRefreshEpoch}
                    onShieldForbidden={hideForShield}
                    onInspectArtifact={inspectArtifactById}
                    onClaimed={handleClaimed}
                    onStaleClaim={handleStaleClaim}
                    onCardClaimableChange={setCardClaimableEpisodeId}
                    onClearCardStale={(forCard) => clearPresentedStale(`card:${forCard}`)}
                  />
                )}

                <div className="card esccard">
                  <div className="lhead">
                    <h3 tabIndex={-1} ref={campusHeadingRef}>Campus handoffs</h3>
                    <div className="actrow">
                      <button
                        type="button"
                        className={scope === 'open' ? 'fill' : 'quiet'}
                        aria-pressed={scope === 'open'}
                        onClick={() => {
                          clearPresentedStale('list')
                          setScope('open')
                        }}
                      >
                        Open handoffs
                      </button>
                      <button
                        type="button"
                        className={scope === 'all' ? 'fill' : 'quiet'}
                        aria-pressed={scope === 'all'}
                        onClick={() => {
                          clearPresentedStale('list')
                          setScope('all')
                        }}
                      >
                        All handoffs
                      </button>
                      <button
                        type="button"
                        className="quiet"
                        aria-label="Refresh campus handoffs"
                        onClick={(ev) => {
                          clearPresentedStale('list')
                          errorRefreshFocusPendingRef.current = document.activeElement === ev.currentTarget
                          fetchListPage(scope, null)
                        }}
                      >
                        Refresh
                      </button>
                    </div>
                  </div>

                  {listState.kind === 'ok' && listState.acted === acted && listState.items.length === 0 && (
                    <p className="esccalm">
                      {scope === 'open'
                        ? 'No open emergency handoff episodes.'
                        : 'No emergency handoff episodes recorded.'}
                    </p>
                  )}

                  {listState.kind === 'ok' && listState.acted === acted && listState.items.length > 0 && (
                    <>
                      {listState.items.map((ep) => (
                        <EpisodeRow
                          key={ep.episode_id}
                          episode={ep}
                          seat={seat}
                          seatEpoch={seatEpoch}
                          ceremonyStore={ceremonyStore}
                          prefix="list"
                          whoRef={(el) => {
                            if (el) listWhoRefs.current.set(ep.episode_id, el)
                            else listWhoRefs.current.delete(ep.episode_id)
                          }}
                          onInspectArtifact={inspectArtifactById}
                          onClaimed={handleClaimed}
                          onStaleClaim={handleStaleClaim}
                        />
                      ))}
                      {listState.pageError && (
                        <p className="escrefused" role="status">{listState.pageError}</p>
                      )}
                      {listState.nextCursor && (
                        <div className="actrow">
                          <button
                            ref={loadMoreBtnRef}
                            type="button"
                            className="quiet"
                            disabled={loadingMore}
                            onClick={() => {
                              if (loadingMoreRef.current) return
                              loadMoreFocusPendingRef.current = document.activeElement === loadMoreBtnRef.current
                              prevItemCountRef.current = listState.items.length
                              fetchListPage(scope, listState.nextCursor)
                            }}
                          >
                            Load next page
                          </button>
                        </div>
                      )}
                    </>
                  )}
                </div>

                <div className="card esccard">
                  <div className="lhead">
                    <h3>Artifact inspector</h3>
                    {refreshInspectId !== '' && (
                      <button
                        type="button"
                        className="quiet"
                        aria-label="Refresh artifact"
                        onClick={() => {
                          clearPresentedStale(`artifact:${refreshInspectId}`)
                          inspectArtifactById(refreshInspectId)
                        }}
                      >
                        Refresh
                      </button>
                    )}
                  </div>
                  <form
                    onSubmit={(ev) => {
                      ev.preventDefault()
                      inspectArtifactById(inspectInput)
                    }}
                  >
                    <label className="reasonlabel" htmlFor={inspectId}>
                      Artifact ID (UUID)
                    </label>
                    <input
                      id={inspectId}
                      className="reasonin mono"
                      value={inspectInput}
                      aria-invalid={inspectInputInvalid ? true : undefined}
                      aria-describedby={inspectInputInvalid ? inspectErrId : undefined}
                      onChange={(ev) => setInspectInput(ev.target.value)}
                    />
                    {inspectInputInvalid && (
                      <p className="sehint" id={inspectErrId}>
                        Enter a lowercase canonical UUID.
                      </p>
                    )}
                    <div className="actrow">
                      <button
                        type="submit"
                        className="quiet"
                        disabled={inspectInput.trim() === '' || inspectInputInvalid}
                      >
                        Inspect artifact
                      </button>
                    </div>
                  </form>

                  {inspectState.kind === 'error' && (
                    <p className="escrefused" role="status">{inspectState.message}</p>
                  )}

                  {inspectState.kind === 'ok' && inspectState.acted === artifactActed && (
                    <div className="seform">
                      <div className="kv">
                        <span className="k">Artifact ID</span>
                        <span className="v mono">{inspectState.artifact.artifact_id}</span>
                      </div>
                      <div className="kv">
                        <span className="k">Effective status</span>
                        <span className={inspectState.artifact.effective_status === 'valid' ? 'v seal mono' : 'v warn mono'}>
                          {inspectState.artifact.effective_status}
                        </span>
                      </div>
                      <div className="kv">
                        <span className="k">Proof status</span>
                        <span className="v mono">{inspectState.artifact.proof_status}</span>
                      </div>
                      {inspectState.artifact.runtime_reason && (
                        <div className="kv">
                          <span className="k">Runtime reason</span>
                          <span className="v warn mono">{inspectState.artifact.runtime_reason}</span>
                        </div>
                      )}
                      <div className="kv">
                        <span className="k">Mode</span>
                        <span className="v mono">{inspectState.artifact.mode}</span>
                      </div>
                      <div className="kv">
                        <span className="k">Revision</span>
                        <span className="v mono">{inspectState.artifact.revision}</span>
                      </div>
                      <div className="kv">
                        <span className="k">Owner</span>
                        <span className="v mono">{inspectState.artifact.owner_handle}</span>
                      </div>
                      <div className="kv">
                        <span className="k">Ratified by</span>
                        <span className="v mono">{inspectState.artifact.ratified_by}</span>
                      </div>
                      <div className="kv">
                        <span className="k">Expires</span>
                        <span className="v mono">{inspectState.artifact.expires_at}</span>
                      </div>
                      <div className="kv">
                        <span className="k">Graph release</span>
                        <span className="v mono">{inspectState.artifact.graph_release_ref}</span>
                      </div>
                      {inspectState.artifact.replaces_artifact_id && (
                        <div className="kv">
                          <span className="k">Replaces</span>
                          <span className="v mono">{inspectState.artifact.replaces_artifact_id}</span>
                        </div>
                      )}
                      <p className="escmeta">{inspectState.artifact.template_text}</p>
                      <ul>
                        {inspectState.artifact.contacts.map((c) => (
                          <li key={c.contact_ref} className="escmeta">
                            <span className="mono">{`${c.contact_ref} · ${c.endpoint}`}</span>
                          </li>
                        ))}
                      </ul>
                      <div className="actrow">
                        <button
                          type="button"
                          className="quiet"
                          disabled={ratifySending}
                          onClick={() => {
                            if (!ratifySending && UUID_RE.test(inspectState.artifact.artifact_id)) {
                              setPrefillReplacesId(inspectState.artifact.artifact_id)
                            }
                          }}
                        >
                          Replace this artifact
                        </button>
                      </div>

                      {inspectState.artifact.revocation ? (
                        <div className="seform">
                          <div className="kv">
                            <span className="k">Revoked by</span>
                            <span className="v mono">{inspectState.artifact.revocation.by}</span>
                          </div>
                          <div className="kv">
                            <span className="k">Revoked at</span>
                            <span className="v mono">{inspectState.artifact.revocation.at}</span>
                          </div>
                          <div className="kv">
                            <span className="k">Revocation reason</span>
                            <span className="v">{inspectState.artifact.revocation.reason}</span>
                          </div>
                          {inspectState.artifact.revocation.replacement_artifact_id && (
                            <>
                              <div className="kv">
                                <span className="k">Replaced by</span>
                                <span className="v mono">
                                  {inspectState.artifact.revocation.replacement_artifact_id}
                                </span>
                              </div>
                              <div className="actrow">
                                <button
                                  type="button"
                                  className="quiet"
                                  onClick={() => inspectArtifactById(
                                    inspectState.artifact.revocation!.replacement_artifact_id!,
                                  )}
                                >
                                  {`Inspect replacement ${inspectState.artifact.revocation.replacement_artifact_id}`}
                                </button>
                              </div>
                            </>
                          )}
                        </div>
                      ) : (
                        <RevokeArtifactForm
                          key={`${seatHandle}:${inspectState.artifact.artifact_id}`}
                          artifact={inspectState.artifact}
                          seat={seat}
                          seatEpoch={seatEpoch}
                          ceremonyStore={ceremonyStore}
                          onRevoked={handleRevoked}
                          onStaleRevoke={handleStaleRevoke}
                        />
                      )}
                    </div>
                  )}
                </div>

                <RatifyArtifactForm
                  key={seatHandle}
                  seat={seat}
                  sending={ratifySending}
                  seatEpoch={seatEpoch}
                  ceremonyStore={ceremonyStore}
                  once={ratifyOnce}
                  prefillReplacesId={prefillReplacesId}
                  onConsumedPrefill={consumePrefill}
                  onRatified={handleRatified}
                  onRatifyForbidden={handleRatifyForbidden}
                />
              </>
            )}
          </div>
        )}
      </details>
    </section>
  )
}
