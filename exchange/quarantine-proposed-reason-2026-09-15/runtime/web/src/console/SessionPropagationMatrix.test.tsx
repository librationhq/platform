import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {ConsoleShell} from './ConsoleShell'
import {Dispatch} from './Dispatch'
import {Escalations} from './Escalations'
import {Quarantine} from './Quarantine'
import {review as quarantineReview} from './quarantineFixtures'
import {Holds} from './Holds'
import {Ledger} from './Ledger'
import {ACTOR,deferred,posture,response} from './freezeFixtures'
import {notice,notices,approval,refusal,CARD,N1} from './noticeReview.fixtures'
import {review as holdsReviewFixture,receipt as holdsReceipt} from './holdsReview.fixtures'
import type {Act,HoldsReview} from './holdsReview'
const RAW='A fictional reviewed account.'
const PAGE='00000000-0000-4000-8000-000000000021', TASK='00000000-0000-4000-8000-000000000022', QID='00000000-0000-4000-8000-000000000023'
const page={page_id:PAGE,subject_kind:'escalation_task',subject_id:TASK,card_id:CARD,contact_ref:'private-dispatch-person',channel:'sms',sent_at:'2026-09-14T12:00:00Z',ack_deadline:'2026-09-14T12:10:00Z',stale_sealed_at:null}
const task={task_id:TASK,notice_id:N1,member_ref:'private-contact-person',reason:'unreached_timeout',high_need:false,opened_at:'2026-09-14T12:00:00Z',notice_owner_ref:'owner-example',notice_urgency:'urgent',notice_harm_correction:false,notice_state:'notice_active'}
const quarantine={quarantine_id:QID,reason:'private-quarantine-reason',quarantined_at:'2026-09-14T12:00:00Z',source:'spine.intake_overflow',readmittable:true,claimed_channel:null,claimed_tier:null,claimed_lane:null}
const holds={card_id:CARD,overlay:'contact_attempted',live_overlays:['contact_attempted'],unserved:[{audience_idx:0,status:'unserved'}],in_flight:[{notice_id:N1,audience_idx:1,state:'notice_active'}],open_tasks:[{task_id:TASK,kind:'private-hold-kind',opened_at:'2026-09-14T12:00:00Z'}]}
const ledger={card_id:CARD,entries:[{event_id:TASK,seq:1,literal:'report_received',actor_type:'human',actor_ref:'private-ledger-actor',recorded_at:'2026-09-14T12:00:00Z'}],chain:{entries:1,breaks:0,first_break:null,at:'2026-09-14T12:01:00Z',checked:['bytes'],unchecked:['anchor']}}
const guardedReads=['dispatch','escalations','quarantine','holds','ledger'] as const
const modern=['page','contact','approve','reject','discharge','ending','stale'] as const
type Modern=typeof modern[number]
const labels:Record<Modern,[string,string,string|null]>={page:['Review page acknowledgment','Acknowledge this page',null],contact:['Review contact claim','Close this contact task','How you reached them, in your words'],approve:['Review notice approval','Approve this notice','Why this notice, in your words'],reject:['Review notice refusal','Refuse this notice','Why you are refusing, in your words'],discharge:['Review obligation discharge','Discharge this obligation','Why this obligation is being discharged, in your words'],ending:['Review notice ending','End this notice','Why this notice is ending, in your words'],stale:['Review escalation resolution','Resolve this escalation','Why this escalation task is being resolved, in your words']}
const path:Record<Modern,string>={page:`/api/console/pages/${PAGE}/acknowledge`,contact:`/api/console/escalations/${TASK}/resolve`,approve:`/api/console/notices/${N1}/approve`,reject:`/api/console/notices/${N1}/reject`,discharge:`/api/console/cards/${CARD}/audiences/0/discharge`,ending:`/api/console/notices/${N1}/resolve`,stale:`/api/console/stale/${TASK}/resolve`}
const reviewPath=(kind:Modern)=>kind==='approve'?`/api/console/notices/${N1}/approval-review`:`${path[kind]}-review`
function wire(){
 const control:{hook?:(url:string,init?:RequestInit)=>Response|Promise<Response>|undefined;actor:typeof ACTOR}={actor:ACTOR}
 const calls:Array<{url:string;init?:RequestInit}>=[]
 const holdsSnapshots=new Map<string,HoldsReview>()
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  const url=String(input);calls.push({url,init});const custom=control.hook?.(url,init);if(custom)return custom
  if(url.endsWith('/whoami'))return response(control.actor)
  if(url.endsWith('/send-posture'))return response(posture())
  if(!init?.method){
   if(url.endsWith('/dispatch'))return response({pages:[page],assignments:[]})
   if(url.endsWith('/escalations'))return response({escalations:[task]})
   if(url.endsWith('/quarantine'))return response({quarantined:[quarantine]})
   if(url.endsWith('/holds'))return response(holds)
   if(url.endsWith('/ledger'))return response(ledger)
   if(url.endsWith('/notices'))return response(notices())
   if(url.endsWith('/queue'))return response({rows:[],total:0})
  }
  const reason=JSON.parse(String(init?.body??'{}')).reason
  if(url===`/api/console/quarantine/${QID}/readmit-review`)return response(quarantineReview(quarantine,reason,control.actor))
  for(const [kind,act] of [['discharge','audience_discharge'],['ending','notice_resolve'],['stale','stale_resolve']] as const){
   if(url===reviewPath(kind)){
    const r=holdsReviewFixture({act:act as Act,actor:control.actor,reason,cardId:CARD,targetId:kind==='discharge'?CARD:kind==='ending'?N1:TASK,audienceIdx:kind==='discharge'?0:undefined,current:holds})
    if(r.act==='notice_resolve'){r.target.notice.audience_idx=1;r.target.audience.audience_idx=1}
    holdsSnapshots.set(path[kind],r);return response(r)
   }
   if(url===path[kind])return response(holdsReceipt(holdsSnapshots.get(url)!))
  }
  if(url===reviewPath('page'))return response({act:'page_ack',actor:control.actor,proposal:{},commitment:'a'.repeat(64),target:{page:{...page,acked_at:null,acked_by:null},card:null,assignment:null,assignee:null,resolve_after:null}})
  if(url===reviewPath('contact'))return response({task,actor:control.actor,reason,commitment:'b'.repeat(64)})
  if(url===reviewPath('approve'))return response(approval(reason,notice(),control.actor))
  if(url===reviewPath('reject'))return response(refusal(reason,notice(),control.actor))
  if(url===path.page)return response({page_id:PAGE,acknowledged_by:control.actor.handle})
  if(url===path.contact)return response({task_id:TASK,notice_id:N1,member_ref:task.member_ref,reason:task.reason,high_need:false,resolved_by:control.actor.handle,resolved_at:'2026-09-14T12:02:00Z'})
  if(url===path.approve)return response({approval_id:TASK,state:'approved',approved_by:control.actor.handle})
  if(url===path.reject)return response({notice_id:N1,state:'rejected',held_rows_withdrawn:0,rejected_by:control.actor.handle})
  throw Error(`Unexpected fixture ${url}`)
 });return {control,calls}
}
async function mountShell(){window.history.replaceState({},'',`/?card=${CARD}`);render(<><input aria-label="Outside draft"/><ConsoleShell/></>);await screen.findByText('private-quarantine-reason');await screen.findByText('private-ledger-actor');await screen.findByLabelText('Why this campus stops, in your words')}
async function open(kind:Modern){if(labels[kind][2])fireEvent.change(await screen.findByLabelText(labels[kind][2]!),{target:{value:RAW}});fireEvent.click(await screen.findByRole('button',{name:labels[kind][0]}));return await screen.findByRole('button',{name:labels[kind][1]})}
function redacted(){expect(document.querySelector('.mast .meta')?.textContent).toBe('the seat could not be read');for(const name of ['private-quarantine-reason','private-ledger-actor','private-contact-person','private-dispatch-person','private-hold-kind'])expect(screen.queryByText(name)).toBeNull();expect(screen.queryByRole('link',{name:/Export sealed proof/})).toBeNull();expect(screen.queryByRole('button',{name:'Review campus send stop'})).toBeNull();expect(screen.queryByRole('button',{name:'Review notice approval'})).toBeNull()}
afterEach(()=>{cleanup();vi.restoreAllMocks();window.history.replaceState({},'', '/')})
it.each(guardedReads)('current %s GET401 revokes Shell before JSON and recovers only removed sibling focus',async lane=>{
 const w=wire(),pending=deferred<Response>(),body=deferred<unknown>();const json=vi.fn(()=>body.promise)
 w.control.hook=(url,init)=>!init?.method&&url.endsWith('/'+lane)?pending.promise:undefined
 window.history.replaceState({},'',`/?card=${CARD}`);render(<ConsoleShell/>);
 const field=await screen.findByLabelText('Why this campus stops, in your words');field.focus();fireEvent.change(field,{target:{value:RAW}})
 await act(async()=>pending.resolve({status:401,ok:false,json} as unknown as Response))
 redacted();expect(json).not.toHaveBeenCalled();expect(document.activeElement).toBe(screen.getByRole('button',{name:'Reload operator session'}));expect(w.calls.filter(c=>c.url.endsWith('/whoami'))).toHaveLength(1)
})
it.each(modern.flatMap(kind=>['prepare','final'].map(stage=>({kind,stage}))))('$kind / $stage response 401 globally redacts before body and preserves unrelated focus',async({kind,stage})=>{
 const w=wire();await mountShell();const pending=deferred<Response>(),body=deferred<unknown>()
 const target=stage==='prepare'?reviewPath(kind):path[kind]
 w.control.hook=url=>url===target?pending.promise:undefined
 if(stage==='final')fireEvent.click(await open(kind));else {if(labels[kind][2])fireEvent.change(screen.getByLabelText(labels[kind][2]!),{target:{value:RAW}});fireEvent.click(screen.getByRole('button',{name:labels[kind][0]}))}
 await waitFor(()=>expect(w.calls.some(c=>c.url===target)).toBe(true))
 const outside=screen.getByLabelText('Outside draft');outside.focus();fireEvent.change(outside,{target:{value:'untouched draft'}})
 await act(async()=>pending.resolve({status:401,ok:false,json:()=>body.promise} as Response))
 redacted();expect(document.activeElement).toBe(outside)
 await act(async()=>body.resolve(null));expect(document.activeElement).toBe(outside)
})
const legacy=[{name:'quarantine',label:'Why this should not have been destroyed, in your words',button:/Review re-admission/,path:`/api/console/quarantine/${QID}/readmit`},
 {name:'handoff',label:'How you know the person was handed off, in your words',button:/Hold to confirm the handoff/,path:`/api/console/cards/${CARD}/handoff-confirmed`}
]
it.each(legacy)('legacy $name final401 propagates before body without claiming cancellation',async test=>{
 const w=wire();await mountShell();const pending=deferred<Response>(),body=deferred<unknown>();w.control.hook=url=>url===test.path?pending.promise:undefined
 fireEvent.change(screen.getByLabelText(test.label),{target:{value:RAW}});let button=screen.getByRole('button',{name:test.button});button.focus();if(test.name==='quarantine'){fireEvent.click(button);button=await screen.findByRole('button',{name:'Re-admit this report'});button.focus();fireEvent.click(button)}else{fireEvent.pointerDown(button);await act(async()=>{await new Promise(resolve=>setTimeout(resolve,920))})}expect(w.calls.filter(c=>c.url===test.path)).toHaveLength(1)
 await act(async()=>pending.resolve({status:401,ok:false,json:()=>body.promise} as Response));redacted();expect(document.activeElement).toBe(screen.getByRole('button',{name:'Reload operator session'}))
 await act(async()=>body.resolve({detail:'expired'}));expect(w.calls.filter(c=>c.url===test.path)).toHaveLength(1)
})
const readers={Dispatch,Escalations,Quarantine,Holds,Ledger}
it.each(Object.entries(readers))('%s never fetches guarded data with null/incomplete identity',async(_name,Component)=>{
 const w=wire();const props={cardId:CARD,seat:null};const view=render(<Component {...props}/>);expect(w.calls).toHaveLength(0)
 view.rerender(<Component {...props} seat={{handle:ACTOR.handle,display_name:ACTOR.display_name} as typeof ACTOR}/>);expect(w.calls).toHaveLength(0);expect(view.container.textContent).toContain('a verified operator identity is required')
})
it.each(Object.entries(readers))('%s old GET401 cannot revoke same full actor in a fresh session generation',async(_name,Component)=>{
 const w=wire(),pending=deferred<Response>();let reads=0;w.control.hook=(_url,init)=>!init?.method&&++reads===1?pending.promise:undefined
 const revoked=vi.fn(),view=render(<Component cardId={CARD} seat={ACTOR} sessionVersion={1} onUnauthorized={revoked}/>)
 view.rerender(<Component cardId={CARD} seat={ACTOR} sessionVersion={2} onUnauthorized={revoked}/>);await waitFor(()=>expect(reads).toBe(2))
 await act(async()=>pending.resolve(response(null,401)));expect(revoked).not.toHaveBeenCalled();expect(view.container.textContent).not.toContain('a verified operator identity is required')
})
it('the public notice read after global revocation cannot restore any action authority',async()=>{
 const w=wire();await mountShell();w.control.hook=url=>url===reviewPath('page')?response(null,401):undefined
 fireEvent.click(screen.getByRole('button',{name:'Review page acknowledgment'}));await screen.findByText('the seat could not be read');redacted()
 fireEvent.click(await screen.findByRole('button',{name:'Reload case'}));await screen.findByText(/Sign in to approve this notice/);redacted();expect(w.calls.filter(c=>c.url.endsWith('/whoami'))).toHaveLength(1)
})
it.each(modern)('%s late final401 after same-actor fresh session cannot revoke, refresh, or focus that visit',async kind=>{
 const w=wire(),pending=deferred<Response>();await mountShell();w.control.hook=url=>url===path[kind]?pending.promise:undefined
 fireEvent.click(await open(kind));await waitFor(()=>expect(w.calls.filter(c=>c.url===path[kind])).toHaveLength(1))
 // A different current authenticated consumer revokes, then the same exact actor reloads.
 w.control.hook=url=>url===path[kind]?pending.promise:url.endsWith('/quarantine')?undefined:url===reviewPath(kind==='page'?'contact':'page')?response(null,401):undefined
 const other:Modern=kind==='page'?'contact':'page';if(labels[other][2])fireEvent.change(screen.getByLabelText(labels[other][2]!),{target:{value:RAW}});fireEvent.click(screen.getByRole('button',{name:labels[other][0]}))
 await screen.findByText('the seat could not be read');w.control.hook=url=>url===path[kind]?pending.promise:undefined
 fireEvent.click(screen.getByRole('button',{name:'Reload operator session'}));await screen.findByText(ACTOR.seat);await screen.findByText('private-quarantine-reason')
 const outside=screen.getByLabelText('Outside draft');outside.focus();const before=w.calls.length
 await act(async()=>pending.resolve(response(null,401)));expect(screen.getByText(ACTOR.seat)).toBeTruthy();expect(document.activeElement).toBe(outside);expect(w.calls).toHaveLength(before)
 const control=screen.queryByRole('button',{name:labels[kind][0]});expect(control===null||(control as HTMLButtonElement).disabled).toBe(true)
 expect(w.calls.filter(c=>c.url===path[kind])).toHaveLength(1)
})

it.each([['Holds',Holds],['Ledger',Ledger]] as const)('%s card visit hides prior data before a new read and ignores old401',async(_name,Component)=>{
 const w=wire(),pending=deferred<Response>();let read=0;w.control.hook=(_url,init)=>!init?.method&&++read===1?pending.promise:undefined
 const revoke=vi.fn(),view=render(<Component cardId={CARD} seat={ACTOR} onUnauthorized={revoke}/>);
 view.rerender(<Component cardId="00000000-0000-4000-8000-000000000099" seat={ACTOR} onUnauthorized={revoke}/>);
 await waitFor(()=>expect(read).toBe(2));await act(async()=>pending.resolve(response(null,401)));expect(revoke).not.toHaveBeenCalled()
})
it.each(modern)('%s old preparation401 cannot revoke or disturb the same actor after session recovery',async kind=>{
 const w=wire(),pending=deferred<Response>();await mountShell();w.control.hook=url=>url===reviewPath(kind)?pending.promise:undefined
 if(labels[kind][2])fireEvent.change(screen.getByLabelText(labels[kind][2]!),{target:{value:RAW}});fireEvent.click(screen.getByRole('button',{name:labels[kind][0]}))
 await waitFor(()=>expect(w.calls.some(c=>c.url===reviewPath(kind))).toBe(true))
 const other:Modern=kind==='page'?'contact':'page';w.control.hook=url=>url===reviewPath(kind)?pending.promise:url===reviewPath(other)?response(null,401):undefined
 if(labels[other][2])fireEvent.change(screen.getByLabelText(labels[other][2]!),{target:{value:RAW}});fireEvent.click(screen.getByRole('button',{name:labels[other][0]}))
 await screen.findByText('the seat could not be read');w.control.hook=undefined
 fireEvent.click(screen.getByRole('button',{name:'Reload operator session'}));await screen.findByText(ACTOR.seat)
 const field=await screen.findByLabelText('Why this campus stops, in your words');field.focus();fireEvent.change(field,{target:{value:RAW}});const count=w.calls.length
 await act(async()=>pending.resolve(response(null,401)));expect(screen.getByText(ACTOR.seat)).toBeTruthy();expect(document.activeElement).toBe(field);expect(w.calls).toHaveLength(count)
 expect(screen.getByRole('button',{name:labels[kind][0]})).toBeTruthy();expect(w.calls.filter(c=>c.url===path[kind])).toHaveLength(0)
})
it.each(Object.entries(readers))('%s A→B→A rejects first-visit401 while retaining the current read and outside focus',async(_name,Component)=>{
 const w=wire(),old=deferred<Response>();let reads=0;w.control.hook=(_url,init)=>!init?.method&&++reads===1?old.promise:undefined
 const onUnauthorized=vi.fn(),view=render(<><input aria-label="Outside draft"/><Component cardId={CARD} seat={ACTOR} onUnauthorized={onUnauthorized}/></>)
 view.rerender(<><input aria-label="Outside draft"/><Component cardId={CARD} seat={{...ACTOR,tenant_id:'00000000-0000-4000-8000-0000000000cc'}} onUnauthorized={onUnauthorized}/></>);await waitFor(()=>expect(reads).toBe(2))
 view.rerender(<><input aria-label="Outside draft"/><Component cardId={CARD} seat={ACTOR} onUnauthorized={onUnauthorized}/></>);await waitFor(()=>expect(reads).toBe(3))
 const field=screen.getByLabelText('Outside draft');field.focus();await act(async()=>old.resolve(response(null,401)))
 expect(onUnauthorized).not.toHaveBeenCalled();expect(document.activeElement).toBe(field);expect(reads).toBe(3)
})
it.each(modern)('%s current preparation401 recovers lost focus without subsequent public reads stealing it',async kind=>{
 const w=wire();await mountShell();w.control.hook=url=>url===reviewPath(kind)?response(null,401):undefined
 if(labels[kind][2])fireEvent.change(screen.getByLabelText(labels[kind][2]!),{target:{value:RAW}});fireEvent.click(screen.getByRole('button',{name:labels[kind][0]}))
 await screen.findByText('the seat could not be read');const recovery=screen.getByRole('button',{name:'Reload operator session'});expect(document.activeElement).toBe(recovery)
 const outside=screen.getByLabelText('Outside draft');outside.focus();fireEvent.click(await screen.findByRole('button',{name:'Reload case'}));await screen.findByText(/Sign in to approve this notice/);expect(document.activeElement).toBe(outside)
})
