import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {CampusSends} from '../candidate/web/src/console/CampusSends'
import {ConsoleShell} from '../candidate/web/src/console/ConsoleShell'
import {ACTOR,deferred,posture,response} from '../candidate/web/src/console/freezeFixtures'
import {notice,notices,approval,refusal,CARD,N1} from '../candidate/web/src/console/noticeReview.fixtures'
const RAW='A fictional reviewed account.'
const PAGE='00000000-0000-4000-8000-000000000021', TASK='00000000-0000-4000-8000-000000000022', QID='00000000-0000-4000-8000-000000000023'
const page={page_id:PAGE,subject_kind:'escalation_task',subject_id:TASK,card_id:CARD,contact_ref:'private-dispatch-person',channel:'sms',sent_at:'2026-09-14T12:00:00Z',ack_deadline:'2026-09-14T12:10:00Z',stale_sealed_at:null}
const task={task_id:TASK,notice_id:N1,member_ref:'private-contact-person',reason:'unreached_timeout',high_need:false,opened_at:'2026-09-14T12:00:00Z',notice_owner_ref:'owner-example',notice_urgency:'urgent',notice_harm_correction:false,notice_state:'notice_active'}
const quarantine={quarantine_id:QID,reason:'private-quarantine-reason',quarantined_at:'2026-09-14T12:00:00Z',source:'worker',readmittable:true,claimed_channel:null,claimed_tier:null,claimed_lane:null}
const holds={card_id:CARD,overlay:'contact_attempted',live_overlays:['contact_attempted'],unserved:[{audience_idx:0,status:'unserved'}],in_flight:[{notice_id:N1,audience_idx:1,state:'notice_active'}],open_tasks:[{task_id:TASK,kind:'private-hold-kind',opened_at:'2026-09-14T12:00:00Z'}]}
const ledger={card_id:CARD,entries:[{event_id:TASK,seq:1,literal:'report_received',actor_type:'human',actor_ref:'private-ledger-actor',recorded_at:'2026-09-14T12:00:00Z'}],chain:{entries:1,breaks:0,first_break:null,at:'2026-09-14T12:01:00Z',checked:['bytes'],unchecked:['anchor']}}
const modern=['page','contact','approve','reject'] as const
type Modern=typeof modern[number]
const labels:Record<Modern,[string,string,string|null]>={page:['Review page acknowledgment','Acknowledge this page',null],contact:['Review contact claim','Close this contact task','How you reached them, in your words'],approve:['Review notice approval','Approve this notice','Why this notice, in your words'],reject:['Review notice refusal','Refuse this notice','Why you are refusing, in your words']}
const path:Record<Modern,string>={page:`/api/console/pages/${PAGE}/acknowledge`,contact:`/api/console/escalations/${TASK}/resolve`,approve:`/api/console/notices/${N1}/approve`,reject:`/api/console/notices/${N1}/reject`}
const reviewPath=(kind:Modern)=>kind==='approve'?`/api/console/notices/${N1}/approval-review`:`${path[kind]}-review`
function wire(){
 const control:{hook?:(url:string,init?:RequestInit)=>Response|Promise<Response>|undefined;actor:typeof ACTOR}={actor:ACTOR}
 const calls:Array<{url:string;init?:RequestInit}>=[]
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

const turns=async()=>{for(let i=0;i<5;i++)await act(async()=>{await new Promise(resolve=>setTimeout(resolve,0))})}
it('a startup public refusal cannot discard a WhoAmI200 whose body is still decoding',async()=>{
 const w=wire(),body=deferred<unknown>(),publicGate=deferred<Response>();let armed=false,noticeReads=0
 w.control.hook=url=>url.endsWith('/whoami')?{status:200,ok:true,json:()=>body.promise} as Response:url.endsWith('/notices')?(noticeReads++,armed?response(null,401):publicGate.promise):undefined
 window.history.replaceState({},'',`/?card=${CARD}`);render(<><input aria-label="Outside draft"/><ConsoleShell/></>)
 await waitFor(()=>expect(w.calls.filter(c=>c.url.endsWith('/whoami'))).toHaveLength(1));const outside=screen.getByLabelText('Outside draft');outside.focus();armed=true
 await act(async()=>publicGate.resolve(response(null,401)));await turns();expect(document.querySelector('.mast .meta')?.textContent).toBe('');expect(noticeReads).toBeLessThanOrEqual(3)
 w.control.hook=url=>url.endsWith('/whoami')?{status:200,ok:true,json:()=>body.promise} as Response:undefined
 await act(async()=>body.resolve(ACTOR));await screen.findByText(ACTOR.seat);await screen.findByText('private-quarantine-reason');expect(document.activeElement).toBe(outside);expect(w.calls.filter(c=>c.url.endsWith('/whoami'))).toHaveLength(1)
})
it('two current guarded401 responses in the same turn cause one recovery and no automatic admission',async()=>{
 const w=wire(),contact=deferred<Response>(),dispatch=deferred<Response>();w.control.hook=url=>url.endsWith('/escalations')?contact.promise:url.endsWith('/dispatch')?dispatch.promise:undefined
 await mountShell();const owner=screen.getByLabelText('Why this campus stops, in your words');owner.focus()
 await act(async()=>{contact.resolve(response(null,401));dispatch.resolve(response(null,401))});redacted();expect(document.activeElement).toBe(screen.getByRole('button',{name:'Reload operator session'}));const count=w.calls.length;await turns();expect(w.calls).toHaveLength(count);expect(w.calls.filter(c=>c.url.endsWith('/whoami'))).toHaveLength(1)
 w.control.hook=undefined;fireEvent.click(screen.getByRole('button',{name:'Reload operator session'}));await screen.findByText(ACTOR.seat);await screen.findByText('private-contact-person');expect(w.calls.filter(c=>c.url.endsWith('/whoami'))).toHaveLength(2)
})
it('an older preparation401 cannot defeat explicit same-actor recovery while WhoAmI JSON is pending',async()=>{
 const w=wire(),old=deferred<Response>(),body=deferred<unknown>();await mountShell();w.control.hook=url=>url===reviewPath('page')?old.promise:undefined
 fireEvent.click(screen.getByRole('button',{name:labels.page[0]}));await waitFor(()=>expect(w.calls.some(c=>c.url===reviewPath('page'))).toBe(true))
 w.control.hook=url=>url===reviewPath('page')?old.promise:url===reviewPath('contact')?response(null,401):undefined
 fireEvent.change(screen.getByLabelText(labels.contact[2]!),{target:{value:RAW}});fireEvent.click(screen.getByRole('button',{name:labels.contact[0]}));await screen.findByText('the seat could not be read')
 w.control.hook=url=>url.endsWith('/whoami')?{status:200,ok:true,json:()=>body.promise} as Response:undefined
 fireEvent.click(screen.getByRole('button',{name:'Reload operator session'}));await waitFor(()=>expect(w.calls.filter(c=>c.url.endsWith('/whoami'))).toHaveLength(2));const outside=screen.getByLabelText('Outside draft');outside.focus();await act(async()=>old.resolve(response(null,401)))
 expect(screen.queryByText('the seat could not be read')).toBeNull();await act(async()=>body.resolve(ACTOR));await screen.findByText(ACTOR.seat);await screen.findByText('private-dispatch-person');expect(document.activeElement).toBe(outside);expect(w.calls.filter(c=>c.url===path.page)).toHaveLength(0)
})
it('old successful action JSON after global refusal and same-actor recovery cannot clear its no-repeat latch or steal focus',async()=>{
 const w=wire(),body=deferred<unknown>();await mountShell();w.control.hook=url=>url===path.page?{status:200,ok:true,json:()=>body.promise} as Response:undefined
 const final=await open('page');final.focus();fireEvent.click(final);await waitFor(()=>expect(w.calls.filter(c=>c.url===path.page)).toHaveLength(1))
 w.control.hook=url=>url===reviewPath('contact')?response(null,401):undefined;fireEvent.change(screen.getByLabelText(labels.contact[2]!),{target:{value:RAW}});fireEvent.click(screen.getByRole('button',{name:labels.contact[0]}));await screen.findByText('the seat could not be read')
 w.control.hook=undefined;fireEvent.click(screen.getByRole('button',{name:'Reload operator session'}));await screen.findByText(ACTOR.seat);await screen.findByText('private-contact-person');const outside=screen.getByLabelText('Outside draft');outside.focus();const count=w.calls.length
 await act(async()=>body.resolve({page_id:PAGE,acknowledged_by:ACTOR.handle}));expect(w.calls).toHaveLength(count);expect(document.activeElement).toBe(outside);expect(w.calls.filter(c=>c.url===path.page)).toHaveLength(1)
 const button=screen.queryByRole('button',{name:labels.page[0]});expect(button===null||(button as HTMLButtonElement).disabled).toBe(true)
})
it('a revoked campus visit permits newest public posture only and ignores a superseded explicit-reread401',async()=>{
 const late=deferred<Response>();let reads=0;const denied=vi.fn()
 vi.spyOn(globalThis,'fetch').mockImplementation(async()=>{reads++;return reads===1?response(posture()):reads===2?response(null,401):reads===3?late.promise:response(posture(true))})
 render(<><input aria-label="Outside draft"/><CampusSends seat={ACTOR} onUnauthorized={denied}/></>);const editor=await screen.findByLabelText('Why this campus stops, in your words');fireEvent.click(screen.getByRole('button',{name:'Reload send posture'}));editor.focus();await screen.findByText('The operator session could not be verified. Reload the operator session before acting.');expect(denied).toHaveBeenCalledTimes(1)
 const reload=screen.getByRole('button',{name:'Reload send posture'});reload.focus();fireEvent.click(reload);await waitFor(()=>expect(reads).toBe(3));fireEvent.click(reload);await waitFor(()=>expect(reads).toBe(4));await screen.findByText('Platform sends are stopped. Attribution is unavailable in this record.')
 const outside=screen.getByLabelText('Outside draft');outside.focus();await act(async()=>late.resolve(response(null,401)));expect(denied).toHaveBeenCalledTimes(1);expect(reads).toBe(4);expect(document.activeElement).toBe(outside);expect(screen.queryByRole('textbox',{name:'Why this campus stops, in your words'})).toBeNull();expect(screen.getByText('Platform sends are stopped. Attribution is unavailable in this record.')).toBeTruthy()
})
