import {act,cleanup,fireEvent,render,waitFor,within} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Quarantine} from './Quarantine'
import {ACTOR,RAW,qrow,review,result,response,deferred,QID} from './quarantineFixtures'
import {parseQuarantine,parseReview,parseResult} from './quarantineReview'
afterEach(()=>{cleanup();vi.restoreAllMocks()})
async function open(ui:ReturnType<typeof render>){fireEvent.change(ui.getByRole('textbox'),{target:{value:RAW}});fireEvent.click(ui.getByRole('button',{name:'Review re-admission'}));await ui.findByRole('button',{name:'Re-admit this report'})}
it('does not describe retained reviewed lane as current after a changed-lane reread and unknown result',async()=>{
 const original=qrow();let rows=[original];const final=deferred<Response>();const calls:Record<string,unknown>[]=[]
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{const url=String(input);calls.push({url,method:init?.method??'GET'});if(url.endsWith('/readmit-review'))return response(review(original));if(url.endsWith('/readmit'))return final.promise;return response({quarantined:rows})})
 const ui=render(<Quarantine seat={ACTOR}/>);await ui.findByRole('textbox');await open(ui);fireEvent.click(ui.getByRole('button',{name:'Re-admit this report'}))
 await ui.findByText(/The re-admission is awaiting a result/)
 rows=[{...original,claimed_lane:'normal'}];fireEvent.click(ui.getByRole('button',{name:'Reload quarantine'}));await waitFor(()=>expect(ui.container.querySelector('.escmeta')?.textContent).toContain('normal'))
 await act(async()=>final.resolve(response({detail:'Fictional upstream failure'},502)))
 await ui.findByText(/The re-admission result could not be verified/)
 expect(calls.filter(c=>String(c.url).endsWith('/readmit')).length).toBe(1)
 const fields=[...ui.container.querySelectorAll('dl.contactreview dt')].map(dt=>({label:dt.textContent,value:dt.nextElementSibling?.textContent}))
 console.log('Retained reviewed fields while actual row shows normal:',JSON.stringify(fields))
 expect(fields.find(f=>f.label==='Current lane')).toBeUndefined()
})
it('keeps a completed overflow receipt historical and locked after the row disappears and reappears with UUID casing changed',async()=>{
 let rows=[qrow()];const r=review();let finals=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input)=>{const url=String(input);if(url.endsWith('/readmit-review'))return response(r);if(url.endsWith('/readmit')){finals++;rows=[];return response(result(r,true))}return response({quarantined:rows})})
 const ui=render(<Quarantine seat={ACTOR}/>);await ui.findByRole('textbox');await open(ui);fireEvent.click(ui.getByRole('button',{name:'Re-admit this report'}))
 await ui.findByText(/Queued at re-admission; current processing status has not been checked/)
 rows=[{...qrow(),quarantine_id:QID.toUpperCase()}];fireEvent.click(ui.getByRole('button',{name:'Reload quarantine'}));await waitFor(()=>expect(ui.container.querySelector('.escmeta')).not.toBeNull())
 expect(ui.queryByRole('button',{name:'Re-admit this report'})).toBeNull();expect(ui.queryByRole('button',{name:'Review re-admission'})).toBeNull();expect(finals).toBe(1)
 expect(ui.container.textContent).not.toContain('sealed')
})
it('rejects an otherwise valid complete queue containing a second malformed row without filtering',()=>{
 const first=qrow();const second={...qrow('dddddddd-0000-4000-8000-000000000002'),claimed_tier:{private:'fictional'}}
 expect(parseQuarantine({quarantined:[first,second]})).toBeNull();expect(parseQuarantine({quarantined:[first,{...first,quarantine_id:first.quarantine_id.toUpperCase()}]})).toBeNull()
})
it('keeps microseconds in review identity and binds exact recorded reason and actual result branch',()=>{
 const q=qrow();const r=review(q);expect(parseReview(r,{target:q,actor:ACTOR,reason:RAW})).toEqual(r)
 expect(()=>parseReview({...r,target:{...q,quarantined_at:'2026-09-14T12:00:00.123457Z'}},{target:q,actor:ACTOR,reason:RAW})).toThrow()
 expect(()=>parseReview({...r,proposal:{reason:RAW,recorded_reason:'invented'}},{target:q,actor:ACTOR,reason:RAW})).toThrow()
 expect(parseResult({...result(r),overflow_id:'dddddddd-0000-4000-8000-000000000001'},r)).toBeNull()
 expect(parseResult({...result(r),actor:{...ACTOR,display_name:'Another example'}},r)).toBeNull()
 expect(parseResult(result(r),r)).toEqual(result(r))
})
it('current preparation401 redacts before its body can decode and never confirms',async()=>{
 const denied=response({},401);const decoder=vi.spyOn(denied,'json').mockImplementation(()=>new Promise(()=>{}));const revoke=vi.fn();let finals=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input)=>{const url=String(input);if(url.endsWith('/readmit-review'))return denied;if(url.endsWith('/readmit'))finals++;return response({quarantined:[qrow()]})})
 const ui=render(<Quarantine seat={ACTOR} onUnauthorized={revoke}/>);await ui.findByRole('textbox');fireEvent.change(ui.getByRole('textbox'),{target:{value:RAW}});fireEvent.click(ui.getByRole('button',{name:'Review re-admission'}));await waitFor(()=>expect(revoke).toHaveBeenCalledTimes(1))
 expect(ui.queryByRole('textbox')).toBeNull();expect(ui.container.textContent).not.toContain(RAW);expect(decoder).not.toHaveBeenCalled();expect(finals).toBe(0)
})
