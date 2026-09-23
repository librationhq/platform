import {actorKey, copyActor, isId, recordedTime, sameTime, validSeat} from './freezeReview'
import {recordedReasonMatches, validReason} from './noticeReview'
import type {Seat} from './consoleSession'
export {actorKey, copyActor, isId, validReason}
export type {Seat}

export type Quarantined = {
  quarantine_id: string; reason: string; quarantined_at: string;
  source: string | null; readmittable: boolean; claimed_channel: string | null;
  claimed_tier: string | null; claimed_lane: string | null
}
export type Proposal = {target: Quarantined; actor: Seat; reason: string}
export type Review = {
  format: 'quarantine-readmit-review/v1'; target: Quarantined; actor: Seat;
  proposal: {reason: string; recorded_reason: string}; commitment: string
}
type ResultBase = {
  format: 'quarantine-readmit-result/v1'; quarantine_id: string; actor: Seat;
  reason: string; recorded_reason: string; readmitted_by: string; readmitted_at: string
}
export type Result = ResultBase & ({disposition: 'admitted'; card_id: string; report_id: string}
  | {disposition: 'overflowed'; overflow_id: string})
export const CHANGED = 'The proposal changed. Return to editing and review it again.'
export const INVALID = 'The re-admission review could not be verified. Review it again before confirming.'
export const UNAVAILABLE = 'The re-admission review is unavailable.'
export const UNKNOWN = 'The re-admission result could not be verified. This attempt will not be repeated here.'
export const PRIOR = 'A previous request for this report still needs its recorded outcome checked.'
export const PENDING = 'The re-admission is awaiting a result.'
export const REFUSAL_STATUSES = [401, 404, 409, 422]
type Obj = Record<string, unknown>
const object = (v: unknown): v is Obj => v !== null && typeof v === 'object' && !Array.isArray(v)
const keys = (v: unknown, names: readonly string[]): v is Obj => object(v)
  && Object.keys(v).length === names.length && names.every(n => Object.hasOwn(v, n))
const string = (v: unknown): v is string => typeof v === 'string'
const nullable = (v: unknown) => v === null || string(v)
const qKeys = ['quarantine_id', 'reason', 'quarantined_at', 'source', 'readmittable', 'claimed_channel', 'claimed_tier', 'claimed_lane']
function row(v: unknown): v is Quarantined {
  return keys(v, qKeys) && isId(v.quarantine_id) && string(v.reason) && recordedTime(v.quarantined_at)
    && nullable(v.source) && typeof v.readmittable === 'boolean'
    && nullable(v.claimed_channel) && nullable(v.claimed_tier) && nullable(v.claimed_lane)
}
export function parseQuarantine(v: unknown): {quarantined:Quarantined[]} | null {
  if(!keys(v,['quarantined']) || !Array.isArray(v.quarantined))return null
  const ids=new Set<string>()
  for(const q of v.quarantined){
    if(!row(q)||ids.has(q.quarantine_id.toLowerCase()))return null
    ids.add(q.quarantine_id.toLowerCase())
  }
  return {quarantined:v.quarantined.map(copyRow)}
}
export function copyRow(q: Quarantined): Quarantined {
  return Object.freeze({quarantine_id:q.quarantine_id, reason:q.reason, quarantined_at:q.quarantined_at,
    source:q.source, readmittable:q.readmittable, claimed_channel:q.claimed_channel,
    claimed_tier:q.claimed_tier, claimed_lane:q.claimed_lane})
}
export function rowRevision(q: Quarantined) {
  return JSON.stringify([q.quarantine_id, q.reason, q.quarantined_at, q.source, q.readmittable,
    q.claimed_channel, q.claimed_tier, q.claimed_lane])
}
const idEqual = (a: string, b: string) => a.toLowerCase() === b.toLowerCase()
export function attemptKey(tenant: string, qid: string) { return `${tenant.toLowerCase()}:${qid.toLowerCase()}` }
function sameRow(a: Quarantined, b: Quarantined) {
  return idEqual(a.quarantine_id,b.quarantine_id) && sameTime(a.quarantined_at,b.quarantined_at)
    && a.reason===b.reason && a.source===b.source && a.readmittable===b.readmittable
    && a.claimed_channel===b.claimed_channel && a.claimed_tier===b.claimed_tier && a.claimed_lane===b.claimed_lane
}
export function parseReview(v: unknown, p: Proposal): Review {
  if (!keys(v,['format','target','actor','proposal','commitment']) || v.format!=='quarantine-readmit-review/v1'
    || !row(p.target) || !row(v.target) || !v.target.readmittable || v.target.source!=='spine.intake_overflow'
    || !sameRow(v.target,p.target) || !validSeat(v.actor) || actorKey(v.actor)!==actorKey(p.actor)
    || !keys(v.proposal,['reason','recorded_reason']) || v.proposal.reason!==p.reason
    || !string(v.proposal.recorded_reason) || !recordedReasonMatches(p.reason,v.proposal.recorded_reason)
    || !string(v.commitment) || !/^[0-9a-f]{64}$/.test(v.commitment) || v.commitment.length!==64) throw new Error(INVALID)
  return Object.freeze({format:'quarantine-readmit-review/v1', target:copyRow(v.target), actor:copyActor(v.actor),
    proposal:Object.freeze({reason:p.reason,recorded_reason:v.proposal.recorded_reason}),commitment:v.commitment})
}
export function parseResult(v: unknown, r: Review): Result | null {
  const common=['format','quarantine_id','actor','reason','recorded_reason','readmitted_by','readmitted_at','disposition']
  if (!object(v) || !(v.disposition==='admitted' ? keys(v,[...common,'card_id','report_id'])
      : v.disposition==='overflowed' && keys(v,[...common,'overflow_id']))
    || v.format!=='quarantine-readmit-result/v1' || !isId(v.quarantine_id) || !idEqual(v.quarantine_id,r.target.quarantine_id)
    || !validSeat(v.actor) || actorKey(v.actor)!==actorKey(r.actor)
    || v.reason!==r.proposal.reason || v.recorded_reason!==r.proposal.recorded_reason
    || !string(v.readmitted_by) || !recordedReasonMatches(r.actor.handle,v.readmitted_by)
    || !recordedTime(v.readmitted_at)) return null
  if (v.disposition==='admitted' ? !isId(v.card_id) || !isId(v.report_id) : !isId(v.overflow_id)) return null
  // Every field has been checked above; no opaque producer object is rendered.
  return v as Result
}
export const endpoint = (id: string) => `/api/console/quarantine/${encodeURIComponent(id)}/readmit`
