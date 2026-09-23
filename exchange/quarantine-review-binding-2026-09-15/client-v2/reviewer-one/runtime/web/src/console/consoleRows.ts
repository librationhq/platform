import {isId, isRecordedTime} from './dispatchReview'
import type {DispatchAssignment, DispatchPage} from './dispatchReview'
import type {Escalation, OpenEscalations} from './Escalations'

type Row = Record<string, unknown>
const keys = (v: unknown, names: readonly string[]): v is Row => v !== null
  && typeof v === 'object' && !Array.isArray(v)
  && Object.keys(v).length === names.length && names.every(k => Object.hasOwn(v, k))
const text = (v: unknown): v is string => typeof v === 'string'
const id = (v: unknown): v is string => isId(v) && v.length === 36
const nullable = (v: unknown, check: (v: unknown) => boolean) => v === null || check(v)
const unique = (ids: string[]) => new Set(ids.map(value => value.toLowerCase())).size === ids.length
const pageKeys = ['page_id','subject_kind','subject_id','card_id','contact_ref','channel','sent_at','ack_deadline','stale_sealed_at']
const assignmentKeys = ['assignment_id','card_id','assignee_ref','assigned_at','ack_deadline']
const taskKeys = ['task_id','member_ref','notice_id','reason','high_need','opened_at','notice_owner_ref','notice_urgency','notice_harm_correction','notice_state']
function page(v: unknown): v is DispatchPage {
  return keys(v,pageKeys) && id(v.page_id) && id(v.subject_id) && nullable(v.card_id,id)
    && text(v.subject_kind) && text(v.contact_ref) && text(v.channel)
    && isRecordedTime(v.sent_at) && isRecordedTime(v.ack_deadline) && nullable(v.stale_sealed_at,isRecordedTime)
}
function assignment(v: unknown): v is DispatchAssignment {
  return keys(v,assignmentKeys) && id(v.assignment_id) && id(v.card_id) && text(v.assignee_ref)
    && isRecordedTime(v.assigned_at) && isRecordedTime(v.ack_deadline)
}
function task(v: unknown): v is Escalation {
  return keys(v,taskKeys) && id(v.task_id) && id(v.notice_id) && text(v.member_ref) && text(v.reason)
    && typeof v.high_need === 'boolean' && isRecordedTime(v.opened_at)
    && ['notice_owner_ref','notice_urgency','notice_state'].every(k=>nullable(v[k],text))
    && nullable(v.notice_harm_correction,v=>typeof v === 'boolean')
}

// Mirror the read producers' complete row/container types. Refuse the whole
// read on any malformed or duplicate identity; never drop a record and imply
// a smaller queue. Normalize only UUID spelling, leaving evidence text intact.
export function parseDispatchRows(v: unknown): {pages:DispatchPage[];assignments:DispatchAssignment[]} | null {
  if (!keys(v,['pages','assignments']) || !Array.isArray(v.pages) || !Array.isArray(v.assignments)
    || !v.pages.every(page) || !v.assignments.every(assignment)
    || !unique(v.pages.map(p=>p.page_id)) || !unique(v.assignments.map(a=>a.assignment_id))) return null
  return {
    pages:v.pages.map(p=>({...p,page_id:p.page_id.toLowerCase(),subject_id:p.subject_id.toLowerCase(),card_id:p.card_id?.toLowerCase()??null})),
    assignments:v.assignments.map(a=>({...a,assignment_id:a.assignment_id.toLowerCase(),card_id:a.card_id.toLowerCase()})),
  }
}
export function parseEscalationRows(v: unknown): OpenEscalations | null {
  if (!keys(v,['escalations']) || !Array.isArray(v.escalations) || !v.escalations.every(task)
    || !unique(v.escalations.map(t=>t.task_id))) return null
  return {escalations:v.escalations.map(t=>({...t,task_id:t.task_id.toLowerCase(),notice_id:t.notice_id.toLowerCase()}))}
}
