import { vi } from 'vitest'
import type { CardNotice, CardNotices } from './CaseRoom'
import type { Seat, ApprovalActionReview, RefusalReview, NoticeTerms } from './noticeReview'

export const CARD = '11111111-2222-4333-8444-555555555555'
export const CARD2 = '11111111-2222-4333-8444-555555555556'
export const N1 = 'aaaaaaaa-0000-4000-8000-000000000001'
export const N2 = 'aaaaaaaa-0000-4000-8000-000000000002'
export const SEAT: Seat = { operator_id: 'bbbbbbbb-0000-4000-8000-000000000001',
  tenant_id: 'cccccccc-0000-4000-8000-000000000001', handle: 'operator-example',
  display_name: 'Example Operator', seat: 'approver' }
export const OTHER: Seat = { ...SEAT, operator_id: 'bbbbbbbb-0000-4000-8000-000000000002',
  handle: 'alternate-example', display_name: 'Alternate Example' }
export function notice(over: Partial<CardNotice> = {}): CardNotice {
  return { notice_id: N1, state: 'draft', owner_ref: 'facilities-example', urgency: 'urgent',
    harm_correction: false, expiry: '2026-09-15T10:00:00Z', approval: null,
    recipient_count: 3, deliveries: [], confession: null,
    words: { source: 'notice_columns', body: 'Public draft words.', refusal: null, instruction: 'Use the north entrance.' }, ...over }
}
export const notices = (list = [notice()], card_id = CARD): CardNotices => ({ card_id, notices: list })
export function terms(n = notice(), actor = SEAT, card = CARD): NoticeTerms {
  return { tenant_id: actor.tenant_id, notice_id: n.notice_id, card_id: card,
    harm_correction: n.harm_correction, audience_idx: 2, state: n.state,
    owner_ref: n.owner_ref, urgency: n.urgency, expiry: n.expiry,
    correction_event_id: null, safety_adjacent: false }
}
export function approval(reason = 'An approval reason.', n = notice(), actor = SEAT, card = CARD): ApprovalActionReview {
  return { format: 'notice-approval-action-review/v1', actor: { ...actor }, reason,
    commitment: 'b'.repeat(64), approval: { format: 'notice-approval-review/v1',
      ...terms(n, actor, card), approver_ref: actor.handle, commitment: 'a'.repeat(64),
      view: { snapshot_id: 'dddddddd-0000-4000-8000-000000000001', recipient_count: 7,
        criteria_version: 'fixture-criteria/v1', template_release: 'fixture-templates/v1',
        template_id: 'ordinary.urgent', template_slots: { instruction: 'Use the north entrance.' },
        instruction: 'Use the north entrance.', rendered_body: 'Reviewed notice words.', link_rule: 'fixture-link/v1' } } }
}
export function refusal(reason = 'A refusal reason.', n = notice(), actor = SEAT, card = CARD): RefusalReview {
  return { format: 'notice-refusal-review/v1', actor: { ...actor }, reason,
    // Default fixtures use ordinary ASCII spaces only; specific Unicode tests
    // supply recorded_reason independently. This is not a Python-strip clone.
    recorded_reason: reason.replace(/^ +| +$/g, ''), commitment: 'c'.repeat(64),
    notice: terms(n, actor, card), words: { ...n.words, source: 'notice_columns' } }
}
export function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })
}
export function deferred<T>() {
  let resolve!: (value: T) => void, reject!: (reason?: unknown) => void
  const promise = new Promise<T>((a, b) => { resolve = a; reject = b })
  return { promise, resolve, reject }
}
type Call = { url: string; init?: RequestInit }
export function wire(initial = notices()) {
  const state = { read: initial, actor: { ...SEAT } }
  const calls: Call[] = []
  const control: { hook?: (url: string, init?: RequestInit) => Response | Promise<Response> | undefined } = {}
  vi.spyOn(globalThis, 'fetch').mockImplementation((async (input, init) => {
    const url = String(input)
    calls.push({ url, init })
    const custom = control.hook?.(url, init)
    if (custom) return await custom
    if (!init?.method) return json(state.read)
    const reason = JSON.parse(String(init.body)).reason
    const id = url.split('/')[4]
    const n = state.read.notices.find(n => n.notice_id === id) ?? notice({ notice_id: id })
    if (url.endsWith('/approval-review')) return json(approval(reason, n, state.actor, state.read.card_id))
    if (url.endsWith('/reject-review')) return json(refusal(reason, n, state.actor, state.read.card_id))
    if (url.endsWith('/approve')) return json({ approval_id: 'ffffffff-0000-4000-8000-000000000001', state: 'approved', approved_by: state.actor.handle })
    if (url.endsWith('/reject')) return json({ notice_id: id, state: 'rejected', held_rows_withdrawn: 0, rejected_by: state.actor.handle })
    throw new Error(`Unexpected fictional route ${url}`)
  }) as typeof fetch)
  return { state, calls, control, finals: () => calls.filter(c => /\/(approve|reject)$/.test(c.url)),
    preparations: () => calls.filter(c => /\/(approval-review|reject-review)$/.test(c.url)) }
}
