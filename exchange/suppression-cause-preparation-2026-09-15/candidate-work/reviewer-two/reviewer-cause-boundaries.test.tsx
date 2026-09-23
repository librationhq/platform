import {cleanup,render,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {CaseRoom} from './CaseRoom'
import {parseNotices} from './noticeReview'
import type {DeliveryRung} from './CaseRoom'
import {CARD,json,notice,notices} from './noticeReview.fixtures'
afterEach(()=>{cleanup();vi.restoreAllMocks()})
function rung(count=1,causes:DeliveryRung['suppression_causes']=null):DeliveryRung{return {channel:'sms',state:'endpoint_suppressed',count,honesty:'did_not_go',claims_read:false,suppression_causes:causes}}
function body(d:DeliveryRung){return notices([notice({state:'notice_active',deliveries:[d]})])}
async function display(d:DeliveryRung){vi.spyOn(globalThis,'fetch').mockResolvedValue(json(body(d)));const view=render(<CaseRoom cardId={CARD}/>);await waitFor(()=>expect(view.container.querySelector('.fate')).not.toBeNull());return view.container}
it('unknown prototype/markup/bidi codes coalesce with explicit unavailable without exposing their values',async()=>{
 const codes=['__proto__','<img src=x onerror=fictional()>','\u202ePRIVATE_CAUSE'];const d=rung(7,[{cause:'unavailable',count:1},...codes.map(cause=>({cause,count:2}))]);expect(parseNotices(body(d),CARD)).not.toBeNull();const c=await display(d);expect([...c.querySelectorAll('.fate')].map(x=>x.textContent)).toEqual(['◦ 7 SMS · suppressed: the cause is not available in this view']);for(const code of codes)expect(c.textContent).not.toContain(code);expect(c.querySelector('img')).toBeNull()
})
for(const code of ['opted_out','FUTURE_PRIVATE_CODE'])it(`duplicate ${code} is refused even when its positive counts exactly conserve the rung`,()=>{
 expect(parseNotices(body(rung(2,[{cause:code,count:1},{cause:code,count:1}])),CARD)).toBeNull()
})
it('unknown and explicit unavailable preserve an exactly safe maximum total without arithmetic rounding',async()=>{
 const max=Number.MAX_SAFE_INTEGER;const c=await display(rung(max,[{cause:'unknown-future-code',count:max-1},{cause:'unavailable',count:1}]));expect(c.querySelector('.fate')?.textContent).toBe(`◦ ${max} SMS · suppressed: the cause is not available in this view`)
})
it('cause counts are channel counts and remain distinct across SMS and email',async()=>{
 const payload=notices([notice({state:'notice_active',deliveries:[rung(2,[{cause:'notice_resolved',count:2}]),{...rung(3,[{cause:'notice_expired',count:3}]),channel:'email'}]})]);vi.spyOn(globalThis,'fetch').mockResolvedValue(json(payload));const c=render(<CaseRoom cardId={CARD}/>).container;await waitFor(()=>expect(c.querySelectorAll('.fate')).toHaveLength(2));expect([...c.querySelectorAll('.fate')].map(e=>e.textContent)).toEqual(['◦ 2 SMS · cancelled while queued because this notice was resolved','◦ 3 email · cancelled while queued because this notice expired'])
})
it('a nonempty cause cannot cross to a non-suppressed fate even with matching count',()=>{
 const d={...rung(3,[{cause:'notice_resolved',count:3}]),state:'failed'};expect(parseNotices(body(d),CARD)).toBeNull();expect(parseNotices(body({...d,suppression_causes:null}),CARD)).not.toBeNull();expect(parseNotices(body({...d,suppression_causes:[]}),CARD)).not.toBeNull()
})
it('a private field in any later breakdown item invalidates the whole read rather than leaking a partial rendering',()=>{
 const d=rung(2,[{cause:'no_endpoint',count:1},{cause:'unavailable',count:1}]);Object.assign(d.suppression_causes![1],{member_ref:'PRIVATE-RECIPIENT'});expect(parseNotices(body(d),CARD)).toBeNull()
})
