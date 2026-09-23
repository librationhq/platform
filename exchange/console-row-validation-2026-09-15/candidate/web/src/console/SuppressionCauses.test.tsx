import {cleanup, render, waitFor} from '@testing-library/react'
import {afterEach, describe, expect, it, vi} from 'vitest'
import {CaseRoom} from './CaseRoom'
import type {DeliveryRung} from './CaseRoom'
import {parseNotices} from './noticeReview'
import {CARD, json, notice, notices} from './noticeReview.fixtures'

afterEach(() => { cleanup(); vi.restoreAllMocks() })
const labels = {
  no_endpoint: 'withheld: no endpoint was available',
  opted_out: 'withheld under a recorded channel suppression',
  audience_withdrawal: 'withheld after withdrawal from this notice’s audience',
  notice_resolved: 'cancelled while queued because this notice was resolved',
  notice_expired: 'cancelled while queued because this notice expired',
  sibling_delivered: 'fallback cancelled while queued after the primary channel reported delivery',
  unavailable: 'suppressed: the cause is not available in this view',
}
const rung = (over: Partial<DeliveryRung> = {}): DeliveryRung => ({channel:'sms', state:'endpoint_suppressed',
  count:1, honesty:'did_not_go', claims_read:false, ...over})
const payload = (d = rung()) => notices([notice({state:'notice_active', deliveries:[d]})])
async function show(d: DeliveryRung) {
  vi.spyOn(globalThis,'fetch').mockResolvedValue(json(payload(d)))
  const result=render(<CaseRoom cardId={CARD}/>)
  await waitFor(() => expect(result.container.querySelector('.fate')).not.toBeNull())
  return result
}

describe('causal suppression counts', () => {
  it('does not attribute a legacy bare suppression to a texted STOP', async () => {
    const {container}=await show(rung())
    expect(container.querySelector('.fate.held')?.textContent).toBe(`◦ 1 SMS · ${labels.unavailable}`)
    expect(container.textContent).not.toContain('they texted STOP')
  })
  it('does not attribute the failed state to carrier fault or non-receipt', async () => {
    const {container}=await show(rung({state:'failed'}))
    expect(container.querySelector('.fate.gone')?.textContent).toBe('✕ 1 SMS · failed — this status alone does not establish whether it reached the person')
    expect(container.textContent).not.toContain('nothing reached them')
  })
  it.each(Object.entries(labels))('renders only the established %s cause count',async(cause,label)=>{
    const {container}=await show(rung({count:3,suppression_causes:[{cause,count:3}]}))
    expect(container.querySelector('.fate.held')?.textContent).toBe(`◦ 3 SMS · ${label}`)
    expect(container.textContent).not.toContain('they texted STOP')
  })
  it('keeps mixed cause counts distinct and coalesces unrecognized codes without exposing them',async()=>{
    const error=vi.spyOn(console,'error').mockImplementation(()=>{})
    const {container}=await show(rung({count:10,suppression_causes:[
      {cause:'notice_resolved',count:2},{cause:'opted_out',count:3},
      {cause:'FUTURE_PRIVATE_MARKER_A',count:1},{cause:'FUTURE_PRIVATE_MARKER_B',count:4}]}))
    expect([...container.querySelectorAll('.fate')].map(e=>e.textContent)).toEqual([
      `◦ 2 SMS · ${labels.notice_resolved}`,`◦ 3 SMS · ${labels.opted_out}`,`◦ 5 SMS · ${labels.unavailable}`])
    expect(container.textContent).not.toContain('FUTURE_PRIVATE_MARKER')
    expect(error).not.toHaveBeenCalled()
  })
  it('null legacy evidence preserves the complete unavailable count',async()=>{
    const {container}=await show(rung({count:4,suppression_causes:null}))
    expect(container.querySelector('.fate')?.textContent).toBe(`◦ 4 SMS · ${labels.unavailable}`)
  })
  it.each([
    [{cause:'opted_out',count:0}], [{cause:'opted_out',count:-1}], [{cause:'opted_out',count:1.5}],
    [{cause:'opted_out',count:'1'}], [{cause:'opted_out',count:true}], [{cause:['opted_out'],count:1}],
    [{cause:'',count:1}], [{cause:'opted_out',count:1,recipient_ref:'PRIVATE'}],
    [{cause:'opted_out',count:1},{cause:'opted_out',count:1}], [],
    [{cause:'opted_out',count:Number.MAX_SAFE_INTEGER},{cause:'unavailable',count:1}],
    [{cause:'notice_resolved',count:2}], 'not-an-array', {},
  ])('refuses malformed or nonconserving breakdown %j',values=>{
    const body=payload()
    ;(body.notices[0].deliveries[0] as unknown as Record<string,unknown>).suppression_causes=values
    expect(parseNotices(body,CARD)).toBeNull()
  })
  it('rejects a cause on a nonsuppressed state and extra private rung keys',()=>{
    expect(parseNotices(payload(rung({state:'failed',suppression_causes:[{cause:'opted_out',count:1}]})),CARD)).toBeNull()
    const body=payload();Object.assign(body.notices[0].deliveries[0],{detail:'PRIVATE'})
    expect(parseNotices(body,CARD)).toBeNull()
  })
  it('accepts empty nonsuppressed cause lists without changing the read ceiling',()=>{
    const body=payload(rung({state:'gateway_accepted',honesty:'presumed',suppression_causes:[]}))
    expect(parseNotices(body,CARD)?.notices[0].deliveries[0].claims_read).toBe(false)
  })
})
