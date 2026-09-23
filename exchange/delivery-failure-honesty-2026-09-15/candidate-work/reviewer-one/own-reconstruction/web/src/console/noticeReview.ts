import { hasVisibleCharacter } from './reason'
import type { CardNotice, CardNotices, NoticeWords } from './CaseRoom'

/** Finite notice adapter. A review commitment is an opaque server
 * precondition; this module never derives authority from the public read. */
export type Seat = { operator_id: string; handle: string; display_name: string; tenant_id: string; seat: string }
export type NoticeAct = 'approve' | 'reject'
export type NoticeTerms = {
  tenant_id: string; notice_id: string; card_id: string; harm_correction: boolean;
  audience_idx: number; state: string; owner_ref: string; urgency: string | null;
  expiry: string | null; correction_event_id: string | null; safety_adjacent: boolean
}
export type ApprovalReview = NoticeTerms & {
  format: 'notice-approval-review/v1'; approver_ref: string; commitment: string;
  view: { snapshot_id: string; recipient_count: number; criteria_version: string;
    template_release: string; template_id: string; template_slots: Record<string, string>;
    instruction: string | null; rendered_body: string; link_rule: string }
}
export type ApprovalActionReview = {
  format: 'notice-approval-action-review/v1'; approval: ApprovalReview;
  actor: Seat; reason: string; commitment: string
}
export type RefusalReview = {
  format: 'notice-refusal-review/v1'; notice: NoticeTerms; words: NoticeWords;
  actor: Seat; reason: string; recorded_reason: string; commitment: string
}
export type NoticeReview = ApprovalActionReview | RefusalReview
export type Proposal = { act: NoticeAct; cardId: string; noticeId: string; actor: Seat; reason: string }
export const REFUSAL_STATUSES = [401, 404, 409, 422]
// COPY review:invalid / review:unavailable · D10-RAT 2026-09-14
export const INVALID_APPROVAL = 'The review could not be verified. Reload it before approving.'
export const UNAVAILABLE = 'The review is unavailable.'
// Routine factual refusal/status copy; classification is recorded in this packet.
export const INVALID_REFUSAL = 'The refusal review could not be verified. Review it again before confirming.'
export const CHANGED = 'The proposal changed. Return to editing and review it again.'
export const UNKNOWN = 'The notice action result could not be verified. This attempt will not be repeated here.'
export const SESSION_REQUIRED = 'The operator session could not be verified. Sign in again before acting.'
export const PRIOR_ATTEMPT = 'A previous request for this notice still needs its recorded outcome checked.'

type Obj = Record<string, unknown>
const object = (v: unknown): v is Obj => v !== null && typeof v === 'object' && !Array.isArray(v)
const keys = (v: unknown, names: readonly string[]): v is Obj => object(v)
  && Object.keys(v).length === names.length && names.every(name => Object.hasOwn(v, name))
const string = (v: unknown): v is string => typeof v === 'string'
const text = (v: unknown): v is string => string(v) && hasVisibleCharacter(v)
const nullable = (v: unknown, predicate: (v: unknown) => boolean) => v === null || predicate(v)
const integer = (v: unknown): v is number => Number.isSafeInteger(v) && Number(v) >= 0
export const isId = (v: unknown): v is string => string(v)
  && /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(v)
const commitment = (v: unknown): v is string => string(v) && /^[0-9a-f]{64}$/.test(v)
// Same finite Gregorian predicate as frozen Dispatch v3; Date.parse alone
// normalizes impossible dates. No shared-source change is required here.
export function recordedTime(value: unknown): value is string {
  if (!string(value)) return false
  const parts = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:\.(\d{1,6}))?(Z|[+-](\d{2}):(\d{2}))$/.exec(value)
  if (!parts || parts[0].length !== value.length) return false
  const [year, month, day, hour, minute, second] = [1, 2, 3, 4, 5, 6].map(i => Number(parts[i]))
  if (year < 1 || month < 1 || month > 12 || day < 1 || hour > 23 || minute > 59 || second > 59) return false
  const leap = year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0)
  const days = [31, leap ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
  return day <= days[month - 1] && (parts[8] === 'Z' || Number(parts[9]) < 24 && Number(parts[10]) < 60)
}
const actorKeys = ['operator_id', 'handle', 'display_name', 'tenant_id', 'seat']
export function validSeat(v: unknown): v is Seat {
  return keys(v, actorKeys) && isId(v.operator_id) && isId(v.tenant_id)
    && text(v.handle) && text(v.display_name) && text(v.seat)
}
export function actorValues(s: Seat) { return [s.operator_id, s.handle, s.display_name, s.tenant_id, s.seat] }
export function copyActor(s: Seat): Seat {
  return Object.freeze({ operator_id: s.operator_id, handle: s.handle,
    display_name: s.display_name, tenant_id: s.tenant_id, seat: s.seat })
}
export function validReason(v: string) {
  return Array.from(v).length <= 2000 && hasVisibleCharacter(v)
    && !/[\x00-\x1f\x7f-\x9f\u2028\u2029\u202a-\u202e\u2066-\u2069]/.test(v)
}
// Exact Python3.12 str.strip edge set within the existing plain-line
// reason alphabet. Derived using Unicode15.0.0 and the public server
// _CONTROL predicate; all 17 admitted spaces and forbidden boundaries are
// witnessed by the Python-generated fixtures. BOM is intentionally retained.
const STRIP_EDGES = /^[\u0020\u00a0\u1680\u2000-\u200a\u202f\u205f\u3000]+|[\u0020\u00a0\u1680\u2000-\u200a\u202f\u205f\u3000]+$/g
export function recordedReasonMatches(raw: string, recorded: string): boolean {
  return validReason(raw) && validReason(recorded) && raw.replace(STRIP_EDGES, '') === recorded
}
const termKeys = ['tenant_id', 'notice_id', 'card_id', 'harm_correction', 'audience_idx',
  'state', 'owner_ref', 'urgency', 'expiry', 'correction_event_id', 'safety_adjacent']
function terms(v: Obj) {
  return isId(v.tenant_id) && isId(v.notice_id) && isId(v.card_id)
    && typeof v.harm_correction === 'boolean' && integer(v.audience_idx)
    && (v.state === 'draft' || v.state === 'pending_approval') && text(v.owner_ref)
    && nullable(v.urgency, value => string(value) && ['routine', 'elevated', 'urgent', 'critical'].includes(value)) && nullable(v.expiry, recordedTime)
    && nullable(v.correction_event_id, isId) && typeof v.safety_adjacent === 'boolean'
}
export function noticeTerms(r: NoticeReview): NoticeTerms {
  return r.format === 'notice-approval-action-review/v1' ? r.approval : r.notice
}
export function words(v: unknown): v is NoticeWords {
  return keys(v, ['source', 'body', 'refusal', 'instruction'])
    && (v.source === 'signed_artifact' || v.source === 'notice_columns')
    && nullable(v.instruction, string)
    && ((string(v.body) && v.refusal === null) || (v.body === null && text(v.refusal)))
}
const viewKeys = ['snapshot_id', 'recipient_count', 'criteria_version', 'template_release',
  'template_id', 'template_slots', 'instruction', 'rendered_body', 'link_rule']
function approval(v: unknown): v is ApprovalReview {
  if (!keys(v, ['format', ...termKeys, 'approver_ref', 'view', 'commitment'])
    || v.format !== 'notice-approval-review/v1' || !terms(v) || !text(v.approver_ref)
    || !commitment(v.commitment) || !keys(v.view, viewKeys)) return false
  const w = v.view
  return isId(w.snapshot_id) && integer(w.recipient_count) && text(w.criteria_version)
    && text(w.template_release) && text(w.template_id) && object(w.template_slots)
    && Object.values(w.template_slots).every(string) && nullable(w.instruction, string)
    && string(w.rendered_body) && text(w.link_rule)
}
export function parseReview(v: unknown, p: Proposal): NoticeReview {
  const invalid = p.act === 'approve' ? INVALID_APPROVAL : INVALID_REFUSAL
  const fail = () => { throw new Error(invalid) }
  if (!keys(v, p.act === 'approve' ? ['format', 'approval', 'actor', 'reason', 'commitment']
    : ['format', 'notice', 'words', 'actor', 'reason', 'recorded_reason', 'commitment'])
    || !validSeat(v.actor) || !actorValues(v.actor).every((x, i) => x === actorValues(p.actor)[i])
    || v.reason !== p.reason || !commitment(v.commitment)) return fail()
  if (p.act === 'approve') {
    if (v.format !== 'notice-approval-action-review/v1' || !approval(v.approval)
      || v.approval.approver_ref !== p.actor.handle) return fail()
  } else if (v.format !== 'notice-refusal-review/v1' || !keys(v.notice, termKeys)
    || !terms(v.notice) || !words(v.words) || v.words.source !== 'notice_columns'
    || !string(v.recorded_reason) || !recordedReasonMatches(p.reason, v.recorded_reason)) return fail()
  const t = p.act === 'approve' ? v.approval as ApprovalReview : v.notice as NoticeTerms
  if (t.notice_id !== p.noticeId || t.card_id !== p.cardId || t.tenant_id !== p.actor.tenant_id) return fail()
  // All returned keys were admitted above. JSON data is copied before use;
  // recursively freeze the finite maps so later mutation cannot change review.
  const copied = JSON.parse(JSON.stringify(v)) as NoticeReview
  function freeze(value: unknown) {
    if (object(value)) { Object.values(value).forEach(freeze); Object.freeze(value) }
  }
  freeze(copied)
  return copied
}
// Explanation only for public-read/preparation failures. Final outcomes use
// the shared status-aware actionResponse predicate, never this read helper.
export function refusalBody(v: unknown): v is { detail: string } {
  return object(v) && text(v.detail)
}
export async function prepare(p: Proposal, unauthorized: () => void): Promise<NoticeReview> {
  const endpoint = p.act === 'approve' ? 'approval-review' : 'reject-review'
  let response: Response
  try {
    response = await fetch(`/api/console/notices/${p.noticeId}/${endpoint}`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ reason: p.reason }),
    })
  } catch { throw new Error(UNAVAILABLE) }
  if (response.status === 401) unauthorized()
  const body: unknown = await response.json().catch(() => null)
  if (!response.ok) throw new Error(REFUSAL_STATUSES.includes(response.status)
    && refusalBody(body) && typeof body.detail === 'string' ? body.detail : UNAVAILABLE)
  return parseReview(body, p)
}
export function finalBody(r: NoticeReview) {
  return r.format === 'notice-approval-action-review/v1'
    ? { reason: r.reason, review_commitment: r.approval.commitment, action_commitment: r.commitment }
    : { reason: r.reason, review_commitment: r.commitment }
}
export function completion(v: unknown, r: NoticeReview): string | null {
  const actor = `${r.actor.display_name} (${r.actor.handle})`
  if (r.format === 'notice-approval-action-review/v1') {
    return keys(v, ['approval_id', 'state', 'approved_by']) && isId(v.approval_id)
      && v.state === 'approved' && v.approved_by === r.actor.handle
      ? `Notice approval recorded by ${actor}. Approval does not establish delivery.` : null
  }
  return keys(v, ['notice_id', 'state', 'held_rows_withdrawn', 'rejected_by'])
    && v.notice_id === r.notice.notice_id && v.state === 'rejected'
    && v.held_rows_withdrawn === 0 && v.rejected_by === r.actor.handle
    ? `Notice refusal recorded by ${actor}.` : null
}

/** A public read is display context, never authentication. Reject malformed
 * members before map/filter/render and admit no extra private payload keys. */
export function parseNotices(v: unknown, cardId: string): CardNotices | null {
  if (!keys(v, ['card_id', 'notices']) || v.card_id !== cardId || !isId(v.card_id)
    || !Array.isArray(v.notices)) return null
  const ids = new Set<string>()
  const noticeKeys = ['notice_id', 'state', 'owner_ref', 'urgency', 'harm_correction',
    'expiry', 'approval', 'recipient_count', 'deliveries', 'confession', 'words']
  for (const n of v.notices) {
    if (!keys(n, noticeKeys) || !isId(n.notice_id) || ids.has(n.notice_id)
      || !text(n.state) || !text(n.owner_ref) || !nullable(n.urgency, text)
      || typeof n.harm_correction !== 'boolean' || !nullable(n.expiry, recordedTime)
      || !nullable(n.recipient_count, integer) || !Array.isArray(n.deliveries) || !words(n.words)) return null
    ids.add(n.notice_id)
    if (n.approval !== null && (!keys(n.approval, ['approver_ref', 'reason', 'approved_at'])
      || !text(n.approval.approver_ref) || !text(n.approval.reason) || !recordedTime(n.approval.approved_at))) return null
    if (n.confession !== null && (!keys(n.confession, ['correction_event_id', 'corrected_literal', 'corrected_at'])
      || !isId(n.confession.correction_event_id) || !nullable(n.confession.corrected_literal, text)
      || !nullable(n.confession.corrected_at, recordedTime))) return null
    for (const d of n.deliveries) {
      const rungKeys = ['channel', 'state', 'count', 'honesty', 'claims_read']
      if ((!keys(d, rungKeys) && !keys(d, [...rungKeys, 'suppression_causes'])) || !text(d.channel)
        || !text(d.state) || !integer(d.count) || !string(d.honesty) || !['confirmed', 'presumed', 'did_not_go'].includes(d.honesty)
        || typeof d.claims_read !== 'boolean' || d.claims_read !== (d.state === 'confirmed_read')
        || (d.claims_read && d.honesty !== 'confirmed')) return null
      // Failed conveys no receipt/read claim. Accept the old and corrected
      // non-read categories without rewriting the received object.
      if (d.state === 'failed' && d.honesty === 'confirmed') return null
      // Legacy absence/null leaves cause unavailable, never a zero count.
      // Future string codes can be displayed generically; their raw text is
      // never rendered. Present breakdowns must conserve the whole rung.
      if (d.suppression_causes !== undefined && d.suppression_causes !== null) {
        if (!Array.isArray(d.suppression_causes)) return null
        if (d.state !== 'endpoint_suppressed') {
          if (d.suppression_causes.length !== 0) return null
        } else {
          let total = 0
          const causes = new Set<string>()
          for (const c of d.suppression_causes) {
            if (!keys(c, ['cause', 'count']) || !text(c.cause) || causes.has(c.cause)
              || !integer(c.count) || c.count === 0) return null
            causes.add(c.cause)
            total += c.count
            if (!Number.isSafeInteger(total)) return null
          }
          if (total !== d.count) return null
        }
      }
    }
  }
  return v as CardNotices
}
export function noticeRevision(n: CardNotice) {
  return [n.notice_id, n.state, n.owner_ref, n.urgency, n.harm_correction, n.expiry,
    n.recipient_count, n.words.source, n.words.body, n.words.refusal, n.words.instruction,
    n.approval?.approver_ref, n.approval?.reason, n.approval?.approved_at,
    n.confession?.correction_event_id, n.confession?.corrected_literal, n.confession?.corrected_at]
}
