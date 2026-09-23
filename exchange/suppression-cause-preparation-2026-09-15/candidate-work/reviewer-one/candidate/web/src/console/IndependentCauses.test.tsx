import {cleanup,render,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {CaseRoom} from './CaseRoom'
import {parseNotices} from './noticeReview'
import {CARD,json,notice,notices} from './noticeReview.fixtures'
afterEach(()=>{cleanup();vi.restoreAllMocks()})
const rung=(cause:string,count:number)=>({channel:'sms',state:'endpoint_suppressed',count,honesty:'did_not_go' as const,claims_read:false,suppression_causes:[{cause,count}]})
it('keeps two notices sharing the same delivery grain visually separate',async()=>{
 const a=notice({state:'notice_active',deliveries:[rung('no_endpoint',2)]})
 const b=notice({notice_id:'22222222-3333-4444-5555-666666666666',state:'notice_active',deliveries:[rung('notice_resolved',3)]})
 vi.spyOn(globalThis,'fetch').mockResolvedValue(json(notices([a,b])))
 const error=vi.spyOn(console,'error').mockImplementation(()=>{})
 const {container}=render(<CaseRoom cardId={CARD}/>);await waitFor(()=>expect(container.querySelectorAll('.fate')).toHaveLength(2))
 expect([...container.querySelectorAll('.fate')].map(e=>e.textContent)).toEqual(['◦ 2 SMS · withheld: no endpoint was available','◦ 3 SMS · cancelled while queued because this notice was resolved'])
 expect(error).not.toHaveBeenCalled()
})
it('unknown private-looking codes combine with explicit unavailable and never become raw prose',async()=>{
 const d={...rung('unavailable',6),suppression_causes:[{cause:'unavailable',count:1},{cause:'PRIVATE\nnotice_resolved',count:2},{cause:'delivery-cause:opted_out',count:3}]}
 const body=notices([notice({state:'notice_active',deliveries:[d]})]);expect(parseNotices(body,CARD)).not.toBeNull()
 vi.spyOn(globalThis,'fetch').mockResolvedValue(json(body))
 const {container}=render(<CaseRoom cardId={CARD}/>);await waitFor(()=>expect(container.querySelector('.fate')).not.toBeNull())
 expect(container.querySelector('.fate')?.textContent).toBe('◦ 6 SMS · suppressed: the cause is not available in this view')
 expect(container.textContent).not.toContain('PRIVATE');expect(container.textContent).not.toContain('delivery-cause:')
})
it('zero and maximum-safe totals preserve the parser boundary without inventing positive causes',()=>{
 const body=notices([notice({deliveries:[{...rung('unavailable',0),suppression_causes:[]}]})])
 expect(parseNotices(body,CARD)).not.toBeNull()
 body.notices[0].deliveries=[rung('unknown',Number.MAX_SAFE_INTEGER)]
 expect(parseNotices(body,CARD)).not.toBeNull()
 body.notices[0].deliveries[0].suppression_causes!.push({cause:'unavailable',count:1})
 expect(parseNotices(body,CARD)).toBeNull()
})
it('new causal payload cannot relax wrong-card or extra-private-field rejection',()=>{
 const body=notices([notice({deliveries:[rung('opted_out',1)]})])
 expect(parseNotices(body,'22222222-3333-4444-5555-666666666666')).toBeNull()
 Object.assign(body.notices[0].deliveries[0].suppression_causes![0],{member_ref:'fictional-private@example.edu'})
 expect(parseNotices(body,CARD)).toBeNull()
})
