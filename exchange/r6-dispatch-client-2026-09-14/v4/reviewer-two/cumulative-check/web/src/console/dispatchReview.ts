/** Finite Dispatch wire adapter. The server commitment supplies authority;
 * these checks keep the human review and the result claim faithful to it. */
export type Seat = { operator_id: string; handle: string; display_name: string; tenant_id: string; seat: string }
export type DispatchPage = { page_id: string; subject_kind: string; subject_id: string; card_id: string | null; contact_ref: string; channel: string; sent_at: string; ack_deadline: string; stale_sealed_at: string | null }
export type DispatchAssignment = { assignment_id: string; card_id: string; assignee_ref: string; assigned_at: string; ack_deadline: string }
export type Act = 'page_ack' | 'assignment_ack' | 'on_behalf' | 'assign' | 'reassign'
export type Proposal = { reason?: string; assignee_ref?: string; ack_minutes?: number }
export type Intent = { act: Act; id: string; actor: Seat; page: DispatchPage | null; assignment: DispatchAssignment | null; proposal: Proposal }
type PageState = DispatchPage & { acked_at: string | null; acked_by: string | null }
type CardState = { card_id: string; base: string; resolve: string; protect: string; overlay: string; prior_terminal: string | null; stale_pending: boolean }
type AssignmentState = { assignment_id: string; card_id: string; state: string; assignee_ref: string | null; assigned_at: string | null; ack_deadline: string | null }
export type Review = { act: Act; actor: Seat; proposal: Proposal; commitment: string; target: { page: PageState | null; card: CardState | null; assignment: AssignmentState | null; assignee: { handle: string; active: boolean } | null; resolve_after: string | null } }

export const CHANGED = 'The review could not be verified. Reload it before approving.'
export const UNKNOWN = 'The action result could not be verified. This attempt will not be repeated here.'
export const REFUSAL_STATUSES = [401, 403, 404, 409, 422]
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i
export const isId = (v: unknown): v is string => typeof v === 'string' && UUID.test(v)
export const isHandle = (v: string) => /^[!-~]{1,64}$/.test(v)
export function minutesValue(v: string): number | null {
  if (!/^[0-9]+$/.test(v)) return null
  const n = Number(v)
  return Number.isSafeInteger(n) && n >= 1 && n <= 525600 ? n : null
}
// Copied unchanged from the reviewed R6 v6 Gregorian wire validator. Do not
// use Date.parse as validation: it normalizes impossible calendar dates.
export function isRecordedTime(value: unknown): value is string {
  if (typeof value !== 'string') return false
  const parts = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:\.(\d{1,6}))?(Z|[+-](\d{2}):(\d{2}))$/.exec(value)
  if (!parts || parts[0].length !== value.length) return false
  const [year, month, day, hour, minute, second] = [1, 2, 3, 4, 5, 6]
    .map((index) => Number(parts[index]))
  if (year < 1 || month < 1 || month > 12 || day < 1
    || hour > 23 || minute > 59 || second > 59) return false
  const leap = year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0)
  const days = [31, leap ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
  if (day > days[month - 1]) return false
  return parts[8] === 'Z' || (Number(parts[9]) < 24 && Number(parts[10]) < 60)
}
function instant(value: string): bigint | null {
  if (!isRecordedTime(value)) return null
  const parts = /^(.*T\d{2}:\d{2}:\d{2})(?:\.(\d{1,6}))?(Z|([+-])(\d{2}):(\d{2}))$/.exec(value)!
  const offset = parts[3] === 'Z' ? 0 : (parts[4] === '-' ? -1 : 1) * (Number(parts[5]) * 60 + Number(parts[6]))
  return BigInt(Date.parse(`${parts[1]}Z`)) * 1000n + BigInt((parts[2] ?? '').padEnd(6, '0')) - BigInt(offset) * 60000000n
}
function sameTime(a: unknown, b: unknown) {
  if (a === null || b === null) return a === b
  return typeof a === 'string' && typeof b === 'string' && instant(a) !== null && instant(a) === instant(b)
}
type Obj = Record<string, unknown>
const obj = (v: unknown): v is Obj => !!v && typeof v === 'object' && !Array.isArray(v)
function keys(v: unknown, expected: string[]): v is Obj {
  return obj(v) && Object.keys(v).length === expected.length && expected.every(k => Object.hasOwn(v, k))
}
const str = (v: unknown): v is string => typeof v === 'string' && v.length > 0
const nullable = (v: unknown, test: (v: unknown) => boolean) => v === null || test(v)
export function isRefusalBody(v: unknown): v is { detail: string | unknown[] } {
  return obj(v) && (typeof v.detail === 'string' || Array.isArray(v.detail))
}
const actorKeys = ['operator_id', 'handle', 'display_name', 'tenant_id', 'seat']
export function sameActor(a: Seat, b: Seat) {
  return a.operator_id === b.operator_id && a.handle === b.handle && a.display_name === b.display_name
    && a.tenant_id === b.tenant_id && a.seat === b.seat
}
export function copyActor(a: Seat): Seat {
  return { operator_id: a.operator_id, handle: a.handle, display_name: a.display_name, tenant_id: a.tenant_id, seat: a.seat }
}
const pageKeys = ['page_id', 'subject_kind', 'subject_id', 'card_id', 'contact_ref', 'channel', 'sent_at', 'ack_deadline', 'stale_sealed_at']
function pageState(v: unknown): v is PageState {
  return keys(v, [...pageKeys, 'acked_at', 'acked_by']) && isId(v.page_id) && str(v.subject_kind)
    && isId(v.subject_id) && nullable(v.card_id, isId) && str(v.contact_ref) && str(v.channel)
    && isRecordedTime(v.sent_at) && isRecordedTime(v.ack_deadline) && nullable(v.stale_sealed_at, isRecordedTime)
    && v.acked_at === null && v.acked_by === null
}
const assignmentKeys = ['assignment_id', 'card_id', 'state', 'assignee_ref', 'assigned_at', 'ack_deadline']
function assignmentState(v: unknown): v is AssignmentState {
  if (!keys(v, assignmentKeys) || !isId(v.assignment_id) || !isId(v.card_id)
    || !['unassigned', 'assigned', 'assignee_acknowledged', 'reassigned'].includes(String(v.state))) return false
  if (v.state === 'unassigned') return v.assignee_ref === null && v.assigned_at === null && v.ack_deadline === null
  return str(v.assignee_ref) && isRecordedTime(v.assigned_at) && isRecordedTime(v.ack_deadline)
}
// Existing StateSpec vocabulary. An unexpected value is an unreadable review,
// not new policy inferred from an arbitrary string in a successful response.
const bases = ['received', 'understanding', 'triage_review', 'triaged', 'routing_exception', 'active', 'resolved_pending_proof', 'resolved', 'closed_unverified', 'closed_not_campus', 'merged', 'reopened_for_correction']
const resolves = ['none', 'owner_assigned', 'acknowledged', 'in_progress', 'work_done', 'verified_resolved', 'closed_unverified']
function cardState(v: unknown): v is CardState {
  return keys(v, ['card_id', 'base', 'resolve', 'protect', 'overlay', 'prior_terminal', 'stale_pending'])
    && isId(v.card_id) && typeof v.base === 'string' && bases.includes(v.base)
    && typeof v.resolve === 'string' && resolves.includes(v.resolve)
    && typeof v.protect === 'string' && ['none', 'impact_assessing', 'impact_estimated', 'guiding', 'protect_complete'].includes(v.protect)
    && typeof v.overlay === 'string' && ['none', 'engaged', 'contact_attempted', 'handoff_confirmed'].includes(v.overlay)
    && (v.prior_terminal === null || typeof v.prior_terminal === 'string' && ['resolved', 'resolved_pending_proof', 'closed_unverified', 'closed_not_campus'].includes(v.prior_terminal))
    && typeof v.stale_pending === 'boolean'
}
const proposalKeys = (act: Act) => act === 'on_behalf' ? ['reason']
  : act === 'reassign' ? ['assignee_ref', 'ack_minutes', 'reason']
    : act === 'assign' ? ['assignee_ref', 'ack_minutes'] : []
export function proposalBody(act: Act, p: Proposal): Proposal {
  if (act === 'on_behalf') return { reason: p.reason }
  if (act === 'reassign') return { assignee_ref: p.assignee_ref, ack_minutes: p.ack_minutes, reason: p.reason }
  if (act === 'assign') return { assignee_ref: p.assignee_ref, ack_minutes: p.ack_minutes }
  return {}
}
export function endpoint(act: Act, id: string): string {
  if (act === 'page_ack') return `/api/console/pages/${id}/acknowledge`
  if (act === 'assign') return `/api/console/cards/${id}/assign`
  return `/api/console/assignments/${id}/${act === 'assignment_ack' ? 'acknowledge' : act === 'on_behalf' ? 'acknowledge-on-behalf' : 'reassign'}`
}
/** Only explicitly enumerated immutable scalars contribute to the revision. */
export function intentRevision(i: Intent): string {
  const p = i.page, a = i.assignment
  return JSON.stringify([i.act, i.id, i.actor.operator_id, i.actor.handle, i.actor.display_name,
    i.actor.tenant_id, i.actor.seat, p?.page_id, p?.subject_kind, p?.subject_id, p?.card_id,
    p?.contact_ref, p?.channel, p?.sent_at, p?.ack_deadline, p?.stale_sealed_at,
    a?.assignment_id, a?.card_id, a?.assignee_ref, a?.assigned_at, a?.ack_deadline,
    i.proposal.reason, i.proposal.assignee_ref, i.proposal.ack_minutes])
}
export function parseReview(v: unknown, i: Intent): Review {
  if (!keys(v, ['act', 'target', 'actor', 'proposal', 'commitment']) || v.act !== i.act
    || !keys(v.actor, actorKeys) || !actorKeys.every(k => str((v.actor as Obj)[k]))
    || !isId(v.actor.operator_id) || !isId(v.actor.tenant_id) || !sameActor(v.actor as Seat, i.actor)
    || typeof v.commitment !== 'string' || !/^[a-f0-9]{64}$/.test(v.commitment)
    || !keys(v.proposal, proposalKeys(i.act))
    || !proposalKeys(i.act).every(k => (v.proposal as Obj)[k] === i.proposal[k as keyof Proposal])
    || !keys(v.target, ['page', 'card', 'assignment', 'assignee', 'resolve_after'])) throw new Error(CHANGED)
  const t = v.target
  if (!nullable(t.card, cardState) || !nullable(t.assignment, assignmentState)
    || !nullable(t.resolve_after, str)) throw new Error(CHANGED)
  if (i.act === 'page_ack') {
    if (!pageState(t.page) || !i.page || !pageKeys.every(k => ['sent_at', 'ack_deadline', 'stale_sealed_at'].includes(k)
      ? sameTime((t.page as PageState)[k as keyof PageState], i.page![k as keyof DispatchPage])
      : (t.page as PageState)[k as keyof PageState] === i.page![k as keyof DispatchPage])
      || t.assignment !== null || t.assignee !== null || t.resolve_after !== null
      || t.card !== null) throw new Error(CHANGED)
  } else {
    if (t.page !== null || !cardState(t.card) || typeof t.resolve_after !== 'string' || !resolves.includes(t.resolve_after)) throw new Error(CHANGED)
    if (i.act === 'assign') {
      if (t.card.card_id !== i.id || (t.assignment !== null && (!assignmentState(t.assignment)
        || t.assignment.state !== 'unassigned' || t.assignment.card_id !== i.id))) throw new Error(CHANGED)
    } else {
      if (!assignmentState(t.assignment) || !i.assignment || t.assignment.state !== 'assigned'
        || !['assignment_id', 'card_id', 'assignee_ref', 'assigned_at', 'ack_deadline'].every(k => ['assigned_at', 'ack_deadline'].includes(k)
          ? sameTime((t.assignment as AssignmentState)[k as keyof AssignmentState], i.assignment![k as keyof DispatchAssignment])
          : (t.assignment as AssignmentState)[k as keyof AssignmentState] === i.assignment![k as keyof DispatchAssignment])
        || t.card.card_id !== i.assignment.card_id) throw new Error(CHANGED)
      if (i.act === 'assignment_ack' && t.assignment.assignee_ref !== i.actor.handle) throw new Error(CHANGED)
      if (i.act === 'on_behalf' && t.assignment.assignee_ref === i.actor.handle) throw new Error(CHANGED)
    }
    if (i.act !== 'assignment_ack' && t.resolve_after !== t.card.resolve) throw new Error(CHANGED)
    if (i.act === 'assign' || i.act === 'reassign') {
      if (!keys(t.assignee, ['handle', 'active']) || t.assignee.handle !== i.proposal.assignee_ref || t.assignee.active !== true) throw new Error(CHANGED)
    } else if (t.assignee !== null) throw new Error(CHANGED)
  }
  return v as unknown as Review
}
export async function prepare(i: Intent, onUnauthorized?: () => void): Promise<Review> {
  let response: Response
  try {
    response = await fetch(`${endpoint(i.act, i.id)}-review`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(proposalBody(i.act, i.proposal)) })
  } catch { throw new Error(CHANGED) }
  if (response.status === 401) onUnauthorized?.()
  const body: unknown = await response.json().catch(() => null)
  // The existing application detail explains an ineligible seat, card or
  // transition. Preserve that useful refusal; never display a JSON parser
  // exception or infer a successful action from a preparation response.
  if (!response.ok) throw new Error(REFUSAL_STATUSES.includes(response.status) && isRefusalBody(body) && typeof body.detail === 'string'
    ? `The review is unavailable. ${body.detail}` : CHANGED)
  return parseReview(body, i)
}
/** An accepted HTTP status alone establishes no action result. */
export function completion(v: unknown, r: Review): string | null {
  const by = `${r.actor.display_name} (${r.actor.handle})`
  if (r.act === 'page_ack') return keys(v, ['page_id', 'acknowledged_by']) && v.page_id === r.target.page?.page_id && v.acknowledged_by === r.actor.handle
    ? `Page ${v.page_id} acknowledged by ${by}.` : null
  if (r.act === 'assignment_ack') return keys(v, ['assignment_id', 'state', 'acknowledged_by']) && v.assignment_id === r.target.assignment?.assignment_id && v.state === 'assignee_acknowledged' && v.acknowledged_by === r.actor.handle
    ? `Assignment ${v.assignment_id} acknowledged by ${by}.` : null
  if (r.act === 'on_behalf') return keys(v, ['assignment_id', 'state', 'acknowledged_by', 'on_behalf_of']) && v.assignment_id === r.target.assignment?.assignment_id && v.state === 'assignee_acknowledged' && v.acknowledged_by === r.actor.handle && v.on_behalf_of === r.target.assignment?.assignee_ref
    ? `Assignment ${v.assignment_id} acknowledged on behalf of ${v.on_behalf_of} by ${by}.` : null
  if (r.act === 'assign') return keys(v, ['assignment_id', 'assigned_by']) && isId(v.assignment_id) && v.assigned_by === r.actor.handle
    && (!r.target.assignment || v.assignment_id === r.target.assignment.assignment_id)
    ? `Assignment ${v.assignment_id} recorded by ${by}.` : null
  return keys(v, ['assignment_id', 'reassigned_by']) && isId(v.assignment_id) && v.assignment_id !== r.target.assignment?.assignment_id && v.reassigned_by === r.actor.handle
    ? `Case ${r.target.card?.card_id} reassigned by ${by}. New assignment: ${v.assignment_id}.` : null
}
