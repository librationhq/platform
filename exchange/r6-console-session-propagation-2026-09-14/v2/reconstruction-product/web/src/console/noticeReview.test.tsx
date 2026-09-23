import { describe, expect, it } from 'vitest'
import { parseReview, parseNotices, validSeat, validReason, completion, finalBody } from './noticeReview'
import type { Proposal } from './noticeReview'
import { CARD, CARD2, N1, N2, SEAT, OTHER, approval, refusal, notices, PYTHON_REASON_CASES, PYTHON_REASON_BASIS } from './noticeReview.fixtures'
const p: Proposal = { act: 'approve', cardId: CARD, noticeId: N1, actor: SEAT, reason: 'An approval reason.' }
const clone = <T,>(v: T): T => JSON.parse(JSON.stringify(v))

describe('Python3.12 recorded reason relation', () => {
  it('agrees with all 115 Python-derived edge/internal/control/BOM fixture outcomes without rewriting raw submission', () => {
    expect(PYTHON_REASON_BASIS.unicode_version).toBe('15.0.0')
    expect(PYTHON_REASON_BASIS.admitted_strip_codepoints).toHaveLength(17)
    expect(PYTHON_REASON_CASES).toHaveLength(115)
    for (const c of PYTHON_REASON_CASES) {
      const review = { ...refusal(c.raw), recorded_reason: c.recorded }
      const proposal: Proposal = { ...p, act: 'reject', reason: c.raw }
      if (!c.admitted) expect(() => parseReview(review, proposal), c.name).toThrow()
      else expect(finalBody(parseReview(review, proposal)), c.name).toEqual({ reason: c.raw, review_commitment: 'c'.repeat(64) })
    }
  })
  it.each([
    ['unrelated', '  Keep this original reason.  ', 'An unrelated reason.'],
    ['subsequence', '  Keep this original reason.  ', 'this original'],
    ['truncated', '  Keep this original reason.  ', 'Keep this original reason'],
    ['collapsed internal space', '  Keep  this original reason.  ', 'Keep this original reason.'],
    ['BOM stripped', '\ufeffKeep this reason.\ufeff', 'Keep this reason.'],
    ['internal NBSP changed', '  Keep\u00a0this reason.  ', 'Keep this reason.'],
  ])('rejects %s recorded words contrary to the raw reason', (_name, raw, recorded_reason) => {
    expect(() => parseReview({ ...refusal(raw), recorded_reason }, { ...p, act: 'reject', reason: raw })).toThrow()
  })
})
describe('strict finite notice review contract', () => {
  it('rejects array-shaped urgency instead of coercing it into an enum string', () => {
    const b = approval()
    ;(b.approval as unknown as Record<string, unknown>).urgency = ['urgent']
    expect(() => parseReview(b, p)).toThrow()
  })
  it('rejects array-shaped delivery honesty instead of coercing it into an enum string', () => {
    const b = notices()
    b.notices[0].deliveries = [{ channel: 'sms', state: 'gateway_accepted', count: 1, honesty: 'presumed', claims_read: false }]
    ;(b.notices[0].deliveries[0] as unknown as Record<string, unknown>).honesty = ['confirmed']
    expect(parseNotices(b, CARD)).toBeNull()
  })
  it('freezes one complete safe response and preserves the two distinct approval layers', () => {
    const body = approval()
    const parsed = parseReview(body, p)
    body.approval.view.template_slots.instruction = 'Changed outside the accepted copy.'
    expect(Object.isFrozen(parsed)).toBe(true)
    if (parsed.format !== 'notice-approval-action-review/v1') throw new Error('wrong fixture')
    expect(parsed.approval.view.template_slots.instruction).toBe('Use the north entrance.')
    expect(Object.isFrozen(parsed.approval.view.template_slots)).toBe(true)
    expect(finalBody(parsed)).toEqual({ reason: p.reason, review_commitment: 'a'.repeat(64), action_commitment: 'b'.repeat(64) })
  })
  it.each([
    ['operator_id', OTHER.operator_id], ['handle', OTHER.handle], ['display_name', OTHER.display_name],
    ['tenant_id', 'cccccccc-0000-4000-8000-000000000099'], ['seat', 'another-seat'],
  ])('rejects an actor %s mismatch', (key, value) => {
    const b = approval(); (b.actor as unknown as Record<string, unknown>)[key] = value
    expect(() => parseReview(b, p)).toThrow('The review could not be verified.')
  })
  it.each([
    ['card_id', CARD2], ['notice_id', N2], ['tenant_id', OTHER.operator_id],
    ['state', 'approved'], ['audience_idx', -1], ['audience_idx', 1.5],
    ['urgency', 'unknown'], ['expiry', '2026-02-30T10:00:00Z'], ['safety_adjacent', 'false'],
    ['harm_correction', 0], ['correction_event_id', 'not-an-id'], ['approver_ref', OTHER.handle],
  ])('rejects malformed or foreign approval %s=%s', (key, value) => {
    const b = approval(); (b.approval as unknown as Record<string, unknown>)[key] = value
    expect(() => parseReview(b, p)).toThrow()
  })
  it.each(['reason', 'commitment', 'format'])('rejects a mismatched outer %s', key => {
    const b = approval(); (b as unknown as Record<string, unknown>)[key] = 'changed'
    expect(() => parseReview(b, p)).toThrow()
  })
  it.each(['opening', 'suppression_flag', 'dependency_sample', 'snapshot_digest'])('rejects private view addition %s', key => {
    const b = approval(); (b.approval.view as unknown as Record<string, unknown>)[key] = 'private marker'
    expect(() => parseReview(b, p)).toThrow()
  })
  it.each([null, [], { instruction: ['nested'] }, { instruction: 123 }])('rejects invalid slot map %j', slots => {
    const b = approval(); (b.approval.view as unknown as Record<string, unknown>).template_slots = slots
    expect(() => parseReview(b, p)).toThrow()
  })
  it('accepts server-owned recorded reason without a client strip approximation', () => {
    const raw = '  \ufeffA reason.\u00a0', b = refusal(raw)
    b.recorded_reason = '\ufeffA reason.'
    const parsed = parseReview(b, { ...p, act: 'reject', reason: raw })
    expect(finalBody(parsed)).toEqual({ reason: raw, review_commitment: 'c'.repeat(64) })
    expect(() => parseReview({ ...b, reason: raw.trim() }, { ...p, act: 'reject', reason: raw })).toThrow()
  })
  it.each([null, '', '\u200b', 'line\nbreak'])('refuses invalid recorded_reason %j', value => {
    const b = refusal(); (b as unknown as Record<string, unknown>).recorded_reason = value
    expect(() => parseReview(b, { ...p, act: 'reject', reason: b.reason })).toThrow()
  })
  it('refusal requires exclusive words and excludes audience data, even if assessment is absent', () => {
    const b = refusal(); b.words = { source: 'notice_columns', body: null, refusal: 'No available rendered words.', instruction: null }
    expect(parseReview(b, { ...p, act: 'reject', reason: b.reason }).format).toBe('notice-refusal-review/v1')
    expect(() => parseReview({ ...b, recipient_count: 0 }, { ...p, act: 'reject', reason: b.reason })).toThrow()
    b.words.body = 'Both cannot be true.'
    expect(() => parseReview(b, { ...p, act: 'reject', reason: b.reason })).toThrow()
  })
  it('success must match the exact narrow receipt and acting handle', () => {
    const r = refusal()
    expect(completion({ notice_id: N1, state: 'rejected', held_rows_withdrawn: 0, rejected_by: SEAT.handle }, r)).toContain('Notice refusal recorded')
    for (const changes of [{ notice_id: N2 }, { rejected_by: OTHER.handle }, { held_rows_withdrawn: 1 }, { extra: true }]) {
      expect(completion({ notice_id: N1, state: 'rejected', held_rows_withdrawn: 0, rejected_by: SEAT.handle, ...changes }, r)).toBeNull()
    }
  })
})
describe('public context and preconditions', () => {
  it.each([null, { handle: SEAT.handle, display_name: SEAT.display_name }, { ...SEAT, operator_id: null }, { ...SEAT, extraneous: true }])('does not accept incomplete or enlarged identity %j', value => expect(validSeat(value)).toBe(false))
  it('matches the existing visible one-line reason bounds without trimming', () => {
    for (const bad of ['', ' \u200b ', 'x\ny', 'x\u2028y', 'x'.repeat(2001)]) expect(validReason(bad)).toBe(false)
    for (const good of [' reason ', '\ufeffreason\u00a0', '😀'.repeat(2000)]) expect(validReason(good)).toBe(true)
  })
  it.each([null, { card_id: CARD, notices: null }, { card_id: CARD, notices: [null] }, { card_id: CARD, notices: {} }])('refuses invalid public envelope %j', v => expect(parseNotices(v, CARD)).toBeNull())
  it('does not silently admit foreign IDs, duplicate rows, extra private fields, or ambiguous words', () => {
    const valid = notices()
    expect(parseNotices(valid, CARD)).toEqual(valid)
    expect(parseNotices(valid, CARD2)).toBeNull()
    expect(parseNotices({ ...valid, notices: [...valid.notices, ...valid.notices] }, CARD)).toBeNull()
    const bad = clone(valid); (bad.notices[0] as unknown as Record<string, unknown>).member = 'private marker'
    expect(parseNotices(bad, CARD)).toBeNull()
    bad.notices[0] = clone(valid.notices[0]); bad.notices[0].words.refusal = 'simultaneous refusal'
    expect(parseNotices(bad, CARD)).toBeNull()
  })
})
