import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {ConsoleShell} from './ConsoleShell'
import {ACTOR,deferred,posture,response} from './freezeFixtures'
import {notice,notices,approval,refusal,CARD,N1} from './noticeReview.fixtures'
import {review as holdsReviewFixture,receipt as holdsReceipt} from './holdsReview.fixtures'
import type {Act,HoldsReview} from './holdsReview'
const RAW='A fictional reviewed account.'
const PAGE='00000000-0000-4000-8000-000000000021', TASK='00000000-0000-4000-8000-000000000022', QID='00000000-0000-4000-8000-000000000023'
const page={page_id:PAGE,subject_kind:'escalation_task',subject_id:TASK,card_id:CARD,contact_ref:'private-dispatch-person',channel:'sms',sent_at:'2026-09-14T12:00:00Z',ack_deadline:'2026-09-14T12:10:00Z',stale_sealed_at:null}
const task={task_id:TASK,notice_id:N1,member_ref:'private-contact-person',reason:'unreached_timeout',high_need:false,opened_at:'2026-09-14T12:00:00Z',notice_owner_ref:'owner-example',notice_urgency:'urgent',notice_harm_correction:false,notice_state:'notice_active'}
const quarantine={quarantine_id:QID,reason:'private-quarantine-reason',quarantined_at:'2026-09-14T12:00:00Z',source:'worker',readmittable:true,claimed_channel:null,claimed_tier:null,claimed_lane:null}
const holds={card_id:CARD,overlay:'contact_attempted',live_overlays:['contact_attempted'],unserved:[{audience_idx:0,status:'unserved'}],in_flight:[{notice_id:N1,audience_idx:1,state:'notice_active'}],open_tasks:[{task_id:TASK,kind:'private-hold-kind',opened_at:'2026-09-14T12:00:00Z'}]}
const ledger={card_id:CARD,entries:[{event_id:TASK,seq:1,literal:'report_received',actor_type:'human',actor_ref:'private-ledger-actor',recorded_at:'2026-09-14T12:00:00Z'}],chain:{entries:1,breaks:0,first_break:null,at:'2026-09-14T12:01:00Z',checked:['bytes'],unchecked:['anchor']}}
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

it.each(['read','prepare','final'] as const)('full frozen Shell current Holds %s401 owns removed descendant focus recovery',async phase=>{
 const w=wire(),pending=deferred<Response>(),body=deferred<unknown>();await mountShell()
 const reason=screen.getByLabelText(labels.discharge[2]!)
 const target=phase==='read'?`/api/console/cards/${CARD}/holds`:phase==='prepare'?reviewPath('discharge'):path.discharge
 w.control.hook=url=>url===target?pending.promise:undefined
 if(phase==='read'){fireEvent.click(screen.getByRole('button',{name:'Reload holds'}));reason.focus()}
 if(phase==='prepare'){fireEvent.change(reason,{target:{value:RAW}});fireEvent.click(screen.getByRole('button',{name:labels.discharge[0]}));const status=await screen.findByText('The action review is being read.');expect(document.activeElement).toBe(status)}
 if(phase==='final'){const button=await open('discharge');button.focus();fireEvent.click(button);const status=(await screen.findByText('This request is awaiting a result.')).closest('[role=status]');expect(document.activeElement).toBe(status)}
 const prior=document.activeElement
 await act(async()=>pending.resolve({status:401,ok:false,json:()=>body.promise} as Response));redacted()
 expect(prior?.isConnected).toBe(false);const recovery=screen.getByRole('button',{name:'Reload operator session'});expect(document.activeElement).toBe(recovery)
 await act(async()=>body.resolve({detail:'expired'}));expect(document.activeElement).toBe(recovery)
 expect(w.calls.filter(c=>c.url.endsWith('/whoami'))).toHaveLength(1)
})
