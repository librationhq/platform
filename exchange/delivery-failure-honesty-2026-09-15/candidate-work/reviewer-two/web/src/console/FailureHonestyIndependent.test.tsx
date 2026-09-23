import {cleanup, fireEvent, render, waitFor} from '@testing-library/react'
import {afterEach, expect, it, vi} from 'vitest'
import {CaseRoom, type DeliveryRung} from './CaseRoom'
import {parseNotices} from './noticeReview'
import {CARD, N2, json, notice, notices} from './noticeReview.fixtures'
const meaning='failed — this status alone does not establish whether it reached the person'
const failed=(over:Partial<DeliveryRung>={}):DeliveryRung=>({channel:'email',state:'failed',count:2,honesty:'presumed',claims_read:false,...over})
const payload=(rows:DeliveryRung[])=>notices([notice({state:'notice_active',deliveries:rows})])
function freeze<T>(value:T):T {if(value&&typeof value==='object'){Object.freeze(value);for(const item of Object.values(value))freeze(item)}return value}
afterEach(()=>{cleanup();vi.restoreAllMocks()})
it('accepts exact deep-frozen legacy and corrected objects without changing evidence',()=>{
 for(const honesty of ['did_not_go','presumed'] as const){const body=freeze(payload([failed({honesty,suppression_causes:[]})]));const before=JSON.stringify(body);expect(parseNotices(body,CARD)).toBe(body);expect(JSON.stringify(body)).toBe(before);expect(body.notices[0].deliveries[0].honesty).toBe(honesty)}
})
it('conserves all five channel counts and separates failure from a same-channel receipt',async()=>{
 const rows=['email','sms','voice','in_app','push'].map((channel,i)=>failed({channel,count:i===4?Number.MAX_SAFE_INTEGER:i+1,honesty:i%2?'did_not_go':'presumed'}))
 rows.push({channel:'email',state:'confirmed_read',count:3,honesty:'confirmed',claims_read:true})
 const calls=vi.spyOn(globalThis,'fetch').mockImplementation(async()=>json(payload(rows)))
 const view=render(<CaseRoom cardId={CARD}/>);await waitFor(()=>expect(view.container.querySelectorAll('.fate.gone').length).toBe(5))
 expect([...view.container.querySelectorAll('.fate.gone')].map(n=>n.textContent)).toEqual([`✕ 1 email · ${meaning}`,`✕ 2 SMS · ${meaning}`,`✕ 3 voice · ${meaning}`,`✕ 4 in_app · ${meaning}`,`✕ ${Number.MAX_SAFE_INTEGER} push · ${meaning}`])
 expect(view.container.querySelectorAll('.entry.confirmed').length).toBe(1);expect(view.container.querySelector('.entry.presumed')).toBeNull()
 expect(view.container.textContent).not.toMatch(/nothing reached them|the carrier failed it|the wire proves failed|no human has confirmed it/)
 expect(calls.mock.calls.every(([,init])=>!init?.method||init.method==='GET')).toBe(true)
})
it('replaces legacy with corrected reread without duplicates or new claims',async()=>{
 let body=payload([failed({honesty:'did_not_go',count:7,suppression_causes:null})]);const calls=vi.spyOn(globalThis,'fetch').mockImplementation(async()=>json(body))
 const view=render(<CaseRoom cardId={CARD}/>);await waitFor(()=>expect(view.container.querySelector('.fate.gone')?.textContent).toBe(`✕ 7 email · ${meaning}`))
 body=payload([failed({honesty:'presumed',count:8,suppression_causes:[]})]);fireEvent.click(view.getByRole('button',{name:'Reload case'}))
 await waitFor(()=>expect(view.container.querySelector('.fate.gone')?.textContent).toBe(`✕ 8 email · ${meaning}`))
 expect(view.container.querySelectorAll('.fate.gone').length).toBe(1);expect(view.container.querySelector('.entry.presumed')).toBeNull();expect(calls.mock.calls.length).toBe(2)
})
it('rejects malformed failure late in multi-notice response without partial display',async()=>{
 const bad=notices([notice({state:'notice_active',deliveries:[failed()]}),notice({notice_id:N2,state:'notice_active',deliveries:[failed({honesty:'confirmed'})]})]);expect(parseNotices(bad,CARD)).toBeNull()
 vi.spyOn(globalThis,'fetch').mockImplementation(async()=>json(bad));const view=render(<CaseRoom cardId={CARD}/>);await waitFor(()=>expect(view.queryByRole('status')).not.toBeNull())
 expect(view.container.querySelector('.deliverypanel')).toBeNull();expect(view.container.textContent).not.toContain(meaning)
})
it('removes stale evidence on invalid next read and recovers only after valid reread',async()=>{
 let body=payload([failed({count:6})]);const calls=vi.spyOn(globalThis,'fetch').mockImplementation(async()=>json(body));const view=render(<CaseRoom cardId={CARD}/>)
 await waitFor(()=>expect(view.container.querySelector('.fate.gone')?.textContent).toBe(`✕ 6 email · ${meaning}`))
 body=payload([failed({honesty:'confirmed',claims_read:true})]);fireEvent.click(view.getByRole('button',{name:'Reload case'}));await waitFor(()=>expect(view.queryByRole('status')).not.toBeNull());expect(view.container.querySelector('.deliverypanel')).toBeNull()
 body=payload([failed({honesty:'did_not_go',count:9})]);fireEvent.click(view.getByRole('button',{name:'Reload case'}));await waitFor(()=>expect(view.container.querySelector('.fate.gone')?.textContent).toBe(`✕ 9 email · ${meaning}`))
 expect(view.container.querySelector('.entry.presumed')).toBeNull();expect(calls.mock.calls.length).toBe(3)
})
it('refuses malformed causes, invented private detail, wrong booleans and unsafe counts as a complete response',()=>{
 const corruptions:Record<string,unknown>[]=[{suppression_causes:{}},{suppression_causes:''},{suppression_causes:[{cause:'future_failure',count:2}]},{suppression_causes:[{cause:'unavailable',count:0}]},{suppression_causes:[null]},{claims_read:'false'},{private_receipt:'fictional-private-evidence'},{count:Number.MAX_SAFE_INTEGER+1},{count:-1},{count:1.5}]
 for(const corruption of corruptions)expect(parseNotices(payload([failed(),{...failed({channel:'sms'}),...corruption} as DeliveryRung]),CARD),JSON.stringify(corruption)).toBeNull()
})
it('keeps unrecognized channels inert and the raw failed status explicit',async()=>{
 const channel='<img src=x onerror=alert(1)>';vi.spyOn(globalThis,'fetch').mockImplementation(async()=>json(payload([failed({channel})])));const view=render(<CaseRoom cardId={CARD}/>)
 await waitFor(()=>expect(view.container.querySelector('.fate.gone')?.textContent).toBe(`✕ 2 ${channel} · ${meaning}`));expect(view.container.querySelector('img')).toBeNull();expect(view.container.querySelector('.entry.presumed')).toBeNull()
})
it('keeps unrelated machine rungs and the no-read boundary unchanged beside failure',async()=>{
 const rows:DeliveryRung[]=[failed(),...['queued','outcome_ambiguous','future_rung'].map(state=>({channel:'sms',state,count:1,honesty:'presumed' as const,claims_read:false}))];vi.spyOn(globalThis,'fetch').mockImplementation(async()=>json(payload(rows)));const view=render(<CaseRoom cardId={CARD}/>)
 await waitFor(()=>expect(view.container.querySelectorAll('.entry.presumed').length).toBe(3));expect(view.container.querySelectorAll('.fate.gone').length).toBe(1)
 for(const state of ['queued','outcome_ambiguous','future_rung'])expect(view.container.textContent).toContain(`the wire proves ${state}, no more — never a read`)
 expect(view.container.querySelector('.entry.confirmed')).toBeNull()
})
