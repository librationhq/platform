import { hasVisibleCharacter } from './reason'

export type Seat = { operator_id: string; handle: string; display_name: string; tenant_id: string; seat: string }
export type Posture = {
  sends_open: boolean; frozen_globally: boolean; frozen_for_campus: boolean;
  thrown_by: string | null; reason: string | null; at: string | null;
  scope: 'global' | 'tenant' | null; last_beat_at: string | null;
  attribution_source: 'episode' | 'campus_record' | 'unavailable' | null
}
export type CampusStop = { actor_ref: string; reason: string; at: string }
export type Proposal = { act: 'freeze' | 'lift'; actor: Seat; reason: string; current: Posture }
export type SendReview = {
  format: 'campus-send-review/v1'; act: 'freeze' | 'lift';
  target: { tenant_id: string; campus_name: string };
  current: { frozen_globally: boolean; frozen_for_campus: boolean; sends_open: boolean; campus_stop: CampusStop | null };
  proposal: { reason: string; frozen_for_campus: boolean; sends_open: boolean };
  actor: Seat; commitment: string
}
export type SendResult = {
  format: 'campus-send-result/v1'; act: 'freeze' | 'lift'; target: SendReview['target'];
  episode: { episode_id: string; scope: 'tenant'; tenant_id: string; action: 'frozen' | 'unfrozen'; actor_ref: string; reason: string; at: string };
  posture: Posture
}
export const INVALID_REVIEW = 'The campus send review could not be verified. Review it again before confirming.'
export const UNAVAILABLE = 'The campus send review is unavailable.'
export const CHANGED = 'The proposal changed. Return to editing and review it again.'
export const UNKNOWN = 'The campus send result could not be verified. This attempt will not be repeated here.'
export const SESSION_REQUIRED = 'The operator session could not be verified. Reload the operator session before acting.'
export const PRIOR = 'A previous request for this campus still needs its recorded outcome checked.'
export const PENDING = 'The campus send change is awaiting a result.'
export const REFUSAL_STATUSES = [401, 409, 422]
// CONSEQUENCE CANDIDATES, UNRATIFIED. See this packet's copy classification.
export const STOP_CONSEQUENCE = 'Stops new sends and release of held sends for this campus. Messages already being sent may still arrive.'
export const RESUME_CONSEQUENCE = 'Removes this campus’s send stop. Eligible queued and held sends may resume automatically. It does not resend messages already sent.'
export const GLOBAL_RESUME_CONSEQUENCE = 'Removes this campus’s stop, but the platform-wide stop still blocks sends. It does not resend messages already sent.'
export function consequence(act: 'freeze' | 'lift', global: boolean) {
  return act === 'freeze' ? STOP_CONSEQUENCE : global ? GLOBAL_RESUME_CONSEQUENCE : RESUME_CONSEQUENCE
}
type Obj = Record<string, unknown>
const obj = (v: unknown): v is Obj => v !== null && typeof v === 'object' && !Array.isArray(v)
const keys = (v: unknown, names: readonly string[]): v is Obj => obj(v)
  && Object.keys(v).length === names.length && names.every(n => Object.hasOwn(v, n))
const text = (v: unknown): v is string => typeof v === 'string' && hasVisibleCharacter(v)
export const isId = (v: unknown): v is string => typeof v === 'string' && v.length === 36
  && /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(v)
const bool = (v: unknown): v is boolean => typeof v === 'boolean'
// Explicit Gregorian validation. Date.parse normalizes impossible dates;
// Python's wire permits microseconds and numeric offsets, including UTC Z.
export function recordedTime(v: unknown): v is string {
  if (typeof v !== 'string') return false
  const p = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:\.(\d{1,6}))?(Z|[+-](\d{2}):(\d{2}))$/.exec(v)
  if (!p || p[0].length !== v.length) return false
  const [y, m, d, h, min, s] = [1, 2, 3, 4, 5, 6].map(i => Number(p[i]))
  const days = [31, y % 4 === 0 && (y % 100 !== 0 || y % 400 === 0) ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
  return y > 0 && m > 0 && m <= 12 && d > 0 && d <= days[m - 1]
    && h <= 23 && min <= 59 && s <= 59
    && (p[8] === 'Z' || Number(p[9]) < 24 && Number(p[10]) < 60)
}
function recordedReason(v: unknown): v is string {
  return text(v)
    && !/[\x00-\x1f\x7f-\x9f\u2028\u2029\u202a-\u202e\u2066-\u2069]/.test(v)
}
export function validReason(v: unknown): v is string { return recordedReason(v) && Array.from(v).length <= 512 }
export function sameTime(a: string, b: string): boolean {
  const micros = (v: string) => BigInt(Date.parse(v)) * 1000n + BigInt(((/\.(\d+)/.exec(v)?.[1] ?? '') + '000000').slice(3, 6))
  return recordedTime(a) && recordedTime(b) && micros(a) === micros(b)
}
export function validSeat(v: unknown): v is Seat {
  return keys(v, ['operator_id', 'handle', 'display_name', 'tenant_id', 'seat'])
    && isId(v.operator_id) && isId(v.tenant_id) && text(v.handle) && text(v.display_name) && text(v.seat)
}
export function actorKey(v: Seat | null) {
  return v ? JSON.stringify([v.operator_id, v.handle, v.display_name, v.tenant_id, v.seat]) : 'none'
}
export function copyActor(v: Seat): Seat {
  return Object.freeze({ operator_id: v.operator_id, handle: v.handle, display_name: v.display_name, tenant_id: v.tenant_id, seat: v.seat })
}
function fence(v: Obj): boolean {
  return bool(v.frozen_globally) && bool(v.frozen_for_campus) && bool(v.sends_open)
    && v.sends_open === (!v.frozen_globally && !v.frozen_for_campus)
}
function campusStop(v: unknown): v is CampusStop {
  return keys(v, ['actor_ref', 'reason', 'at']) && text(v.actor_ref) && recordedReason(v.reason) && recordedTime(v.at)
}
export function parsePosture(v: unknown): Posture | null {
  if (!keys(v, ['sends_open', 'frozen_globally', 'frozen_for_campus', 'thrown_by', 'reason', 'at', 'scope', 'last_beat_at', 'attribution_source'])
    || !fence(v) || !(v.last_beat_at === null || recordedTime(v.last_beat_at))) return null
  if (v.sends_open) {
    if ([v.scope, v.attribution_source, v.thrown_by, v.reason, v.at].some(x => x !== null)) return null
  } else {
    if (v.scope !== (v.frozen_globally ? 'global' : 'tenant')) return null
    if (v.attribution_source === 'unavailable') {
      if (v.scope !== 'global' || [v.thrown_by, v.reason, v.at].some(x => x !== null)) return null
    } else if (v.attribution_source === 'episode' || v.attribution_source === 'campus_record') {
      if (v.attribution_source === 'campus_record' && v.scope !== 'tenant') return null
      if (!text(v.thrown_by) || !recordedReason(v.reason) || !recordedTime(v.at)) return null
    } else return null
  }
  return Object.freeze({ sends_open: v.sends_open as boolean, frozen_globally: v.frozen_globally as boolean,
    frozen_for_campus: v.frozen_for_campus as boolean, thrown_by: v.thrown_by as string | null,
    reason: v.reason as string | null, at: v.at as string | null, scope: v.scope as Posture['scope'],
    last_beat_at: v.last_beat_at as string | null, attribution_source: v.attribution_source as Posture['attribution_source'] })
}
export function postureKey(p: Posture) {
  // A heartbeat changes no permission or reviewed send-control fact.
  return JSON.stringify([p.sends_open, p.frozen_globally, p.frozen_for_campus, p.thrown_by, p.reason, p.at, p.scope, p.attribution_source])
}
export function parseReview(v: unknown, p: Proposal): SendReview {
  const fail = (): never => { throw new Error(INVALID_REVIEW) }
  if (!validSeat(p.actor) || !validReason(p.reason)
    || !keys(v, ['format', 'act', 'target', 'current', 'proposal', 'actor', 'commitment'])
    || v.format !== 'campus-send-review/v1' || v.act !== p.act
    || !keys(v.target, ['tenant_id', 'campus_name']) || !isId(v.target.tenant_id) || !text(v.target.campus_name)
    || v.target.tenant_id !== p.actor.tenant_id
    // This is the server's existing WhoAmI format, never a split/guess of a campus name.
    || `${v.target.campus_name} · ${p.actor.display_name}` !== p.actor.seat
    || !validSeat(v.actor) || actorKey(v.actor) !== actorKey(p.actor)
    || typeof v.commitment !== 'string' || v.commitment.length !== 64 || !/^[0-9a-f]{64}$/.test(v.commitment)
    || !keys(v.current, ['frozen_globally', 'frozen_for_campus', 'sends_open', 'campus_stop']) || !fence(v.current)
    || !keys(v.proposal, ['reason', 'frozen_for_campus', 'sends_open'])) return fail()
  const c = v.current, next = v.proposal, frozen = p.act === 'freeze'
  if (c.frozen_globally !== p.current.frozen_globally || c.frozen_for_campus !== p.current.frozen_for_campus
    || c.sends_open !== p.current.sends_open || c.frozen_for_campus === frozen
    || (c.frozen_for_campus ? !campusStop(c.campus_stop) : c.campus_stop !== null)
    || next.reason !== p.reason || next.frozen_for_campus !== frozen
    || next.sends_open !== (!c.frozen_globally && !frozen)) return fail()
  // A known campus attribution must agree in actor/reason; episode time is
  // not necessarily the current-row timestamp returned by campus_stop.
  if (p.current.scope === 'tenant' && campusStop(c.campus_stop)
    && (c.campus_stop.actor_ref !== p.current.thrown_by || c.campus_stop.reason !== p.current.reason)) return fail()
  return Object.freeze({ format: 'campus-send-review/v1', act: p.act,
    target: Object.freeze({ tenant_id: v.target.tenant_id, campus_name: v.target.campus_name }),
    current: Object.freeze({ frozen_globally: c.frozen_globally as boolean, frozen_for_campus: c.frozen_for_campus as boolean,
      sends_open: c.sends_open as boolean, campus_stop: campusStop(c.campus_stop) ? Object.freeze({ actor_ref: c.campus_stop.actor_ref, reason: c.campus_stop.reason, at: c.campus_stop.at }) : null }),
    proposal: Object.freeze({ reason: p.reason, frozen_for_campus: frozen, sends_open: next.sends_open as boolean }),
    actor: copyActor(v.actor), commitment: v.commitment })
}
export function parseResult(v: unknown, r: SendReview): SendResult | null {
  if (!keys(v, ['format', 'act', 'target', 'episode', 'posture']) || v.format !== 'campus-send-result/v1'
    || v.act !== r.act || !keys(v.target, ['tenant_id', 'campus_name'])
    || v.target.tenant_id !== r.target.tenant_id || v.target.campus_name !== r.target.campus_name
    || !keys(v.episode, ['episode_id', 'scope', 'tenant_id', 'action', 'actor_ref', 'reason', 'at'])) return null
  const e = v.episode, posture = parsePosture(v.posture)
  if (!isId(e.episode_id) || e.scope !== 'tenant' || e.tenant_id !== r.target.tenant_id
    || e.action !== (r.act === 'freeze' ? 'frozen' : 'unfrozen') || e.actor_ref !== r.actor.handle
    || e.reason !== r.proposal.reason || !recordedTime(e.at) || !posture
    || posture.frozen_for_campus !== r.proposal.frozen_for_campus
    || posture.frozen_globally !== r.current.frozen_globally || posture.sends_open !== r.proposal.sends_open) return null
  // A freshly stopped campus under no global stop must be attributed to this
  // actual episode. A controlling global stop has its own independent actor.
  if (r.act === 'freeze' && !r.current.frozen_globally
    && (posture.attribution_source !== 'episode' || posture.thrown_by !== e.actor_ref
      || posture.reason !== e.reason || !sameTime(posture.at!, e.at))) return null
  return Object.freeze({ format: 'campus-send-result/v1', act: r.act, target: r.target,
    episode: Object.freeze({ episode_id: e.episode_id, scope: 'tenant', tenant_id: r.target.tenant_id,
      action: e.action as 'frozen' | 'unfrozen', actor_ref: e.actor_ref as string, reason: r.proposal.reason, at: e.at }), posture })
}
export const reviewUrl = (act: 'freeze' | 'lift') => `/api/console/send-posture/freeze${act === 'lift' ? '/lift' : ''}-review`
export const finalUrl = (act: 'freeze' | 'lift') => `/api/console/send-posture/freeze${act === 'lift' ? '/lift' : ''}`
