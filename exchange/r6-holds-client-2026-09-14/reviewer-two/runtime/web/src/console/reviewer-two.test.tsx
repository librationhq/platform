import {useState} from 'react'
import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Holds} from './Holds'
import {GUARDED_ADMISSION} from './consoleSession'
import {card,holds,seat,proposal,review,receipt,task,otherTask,at} from './holdsReview.fixtures'
import {labels,UNKNOWN,parseReview,parseResult,parseHolds,PRIOR} from './holdsReview'
import type {Act,HoldsReview,Seat,StaleReview} from './holdsReview'
const response=(body:unknown,status=200)=>new Response(JSON.stringify(body),{status})
function deferred<T>(){let resolve!:(v:T)=>void;const promise=new Promise<T>(r=>{resolve=r});return{promise,resolve}}
afterEach(()=>{cleanup();vi.restoreAllMocks()})
function transport(){
 const s={reads:0,finals:0,preps:0,prepared:null as HoldsReview|null,actor:seat,data:structuredClone(holds),
 read:null as null|(()=>Response|Promise<Response>),prep:null as null|(()=>Response|Promise<Response>),final:null as null|(()=>Response|Promise<Response>)}
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  if(!init?.method){s.reads++;return s.read?s.read():response(s.data)}
  const url=String(input),a:Act=url.includes('/audiences/')?'audience_discharge':url.includes('/notices/')?'notice_resolve':'stale_resolve'
  if(url.endsWith('-review')){s.preps++;s.prepared=review(proposal(a,JSON.parse(String(init.body)).reason,s.actor,s.data));return s.prep?s.prep():response(s.prepared)}
  s.finals++;if(!s.prepared)throw Error('No fixture review');return s.final?s.final():response(receipt(s.prepared))
 });return s
}
async function open(a:Act){const field=await screen.findByLabelText(labels[a][2]);fireEvent.change(field,{target:{value:'Current fictional raw reason'}});fireEvent.click(screen.getByRole('button',{name:labels[a][0]}));return screen.findByRole('button',{name:labels[a][1]})}
function Parent(){const [identity,setIdentity]=useState<Seat|null>(seat),[version,setVersion]=useState(1);return <Holds cardId={card} seat={identity} sessionVersion={version} onUnauthorized={()=>{setIdentity(null);setVersion(v=>v+1)}}/>}
it.each(['read','prepare','final'] as const)('current %s401 preserves removed owner recovery when parent revokes the supplied identity immediately',async phase=>{
 const s=transport(),pending=deferred<Response>(),body=deferred<unknown>();render(<Parent/>);const input=await screen.findByLabelText(labels.audience_discharge[2])
 if(phase==='read'){s.read=()=>pending.promise;fireEvent.click(screen.getByRole('button',{name:'Reload holds'}));input.focus()}
 if(phase==='prepare'){s.prep=()=>pending.promise;fireEvent.change(input,{target:{value:'Private raw draft'}});fireEvent.click(screen.getByRole('button',{name:labels.audience_discharge[0]}));const status=await screen.findByText('The action review is being read.');expect(document.activeElement).toBe(status)}
 if(phase==='final'){s.final=()=>pending.promise;const button=await open('audience_discharge');button.focus();fireEvent.click(button);const status=(await screen.findByText('This request is awaiting a result.')).closest('[role=status]');expect(document.activeElement).toBe(status)}
 const old=document.activeElement
 await act(async()=>pending.resolve(Object.assign(response(null,401),{json:()=>body.promise})))
 const admission=screen.getByText((_c,e)=>e?.tagName==='P'&&e.textContent?.includes(GUARDED_ADMISSION)===true)
 expect(old?.isConnected).toBe(false);expect(screen.queryByText('no_update')).toBeNull();expect(screen.queryByRole('button',{name:'Reload holds'})).toBeNull()
 expect(document.activeElement).toBe(admission)
 await act(async()=>body.resolve({detail:'Session expired'}));expect(document.activeElement).toBe(admission)
})
it('standalone current preparation401 recovers its own removed focus without parent identity replacement',async()=>{
 const s=transport(),pending=deferred<Response>();s.prep=()=>pending.promise;const denied=vi.fn();render(<Holds cardId={card} seat={seat} onUnauthorized={denied}/>);
 const input=await screen.findByLabelText(labels.audience_discharge[2]);fireEvent.change(input,{target:{value:'Private raw draft'}});fireEvent.click(screen.getByRole('button',{name:labels.audience_discharge[0]}));await screen.findByText('The action review is being read.')
 await act(async()=>pending.resolve(response(null,401)));const admission=screen.getByText((_c,e)=>e?.tagName==='P'&&e.textContent?.includes(GUARDED_ADMISSION)===true);expect(document.activeElement).toBe(admission);expect(denied).toHaveBeenCalledTimes(1)
})
it.each(['audience_discharge','notice_resolve','stale_resolve'] as Act[])('%s malformed422 remains unknown after a sibling current read and has no second final',async action=>{
 const s=transport();s.final=()=>response({detail:[{loc:['body','reason'],msg:17,type:'invalid'}]},422);render(<Holds cardId={card} seat={seat}/>);const button=await open(action);button.focus();fireEvent.click(button);await screen.findByText(UNKNOWN)
 fireEvent.click(screen.getByRole('button',{name:'Reload holds'}));await waitFor(()=>expect(s.reads).toBe(2));fireEvent.click(button)
 expect(s.finals).toBe(1);expect(screen.queryByRole('button',{name:labels[action][0]})).toBeNull();expect(screen.getByText(UNKNOWN)).toBeTruthy()
})
it('a valid final header with delayed body cannot attribute or focus old actor result after A-B-A',async()=>{
 const s=transport(),body=deferred<unknown>();s.final=()=>Object.assign(response(null),{json:()=>body.promise});const denied=vi.fn();const v=render(<><Holds cardId={card} seat={seat} onUnauthorized={denied}/><input aria-label="Outside current draft"/></>);
 const button=await open('notice_resolve');button.focus();fireEvent.click(button);await screen.findByText('This request is awaiting a result.');const old=s.prepared!
 const next={...seat,display_name:'Other fictional display'};s.actor=next;v.rerender(<><Holds cardId={card} seat={next} onUnauthorized={denied}/><input aria-label="Outside current draft"/></>);await screen.findByLabelText(labels.stale_resolve[2])
 s.actor=seat;v.rerender(<><Holds cardId={card} seat={seat} onUnauthorized={denied}/><input aria-label="Outside current draft"/></>);await screen.findByLabelText(labels.stale_resolve[2]);const outside=screen.getByLabelText('Outside current draft');outside.focus()
 await act(async()=>body.resolve(receipt(old)));expect(document.activeElement).toBe(outside);expect(screen.queryByText('The notice ending was recorded.')).toBeNull();expect(screen.getByText(PRIOR)).toBeTruthy();expect(denied).not.toHaveBeenCalled();expect(s.finals).toBe(1)
})
it('task parser refuses case-insensitive duplicate membership and one-microsecond kind-row substitutions but allows exact offset equivalence',()=>{
 const current=structuredClone(holds);current.open_tasks.push({task_id:otherTask,kind:'second',opened_at:at});const p=proposal('stale_resolve','\u0085Raw\nreason\u001c',seat,current),r=review(p) as StaleReview
 const equal=structuredClone(r);equal.target.open_tasks[1].opened_at='2026-09-14T03:00:00.123456-07:00';expect(parseReview(equal,p)).toBeTruthy()
 const changed=structuredClone(r);changed.target.open_tasks[1].opened_at='2026-09-14T10:00:00.123457Z';expect(()=>parseReview(changed,p)).toThrow()
 const duplicate=structuredClone(current);duplicate.open_tasks[1]={...duplicate.open_tasks[0],task_id:task.toUpperCase()};expect(parseHolds(duplicate,card)).toBeNull()
 const value=receipt(r);expect(parseResult(value,r)).toBeTruthy();expect(parseResult({...value,resolved_by:r.actor.handle+' '},r)).toBeNull()
})
it('notice unavailable words and discharge raw-vs-recorded mismatch are independent of actor strip validation',()=>{
 const p=proposal('notice_resolve','\ufeff  Fictional reason\u3000'),r=review(p);if(r.act!=='notice_resolve')throw Error();r.proposal.recorded_reason='\ufeff  Fictional reason';r.target.words={source:'notice_columns',body:null,refusal:'No rendered content',instruction:null}
 expect(parseReview(r,p)).toBeTruthy();expect(parseResult(receipt(r),r)).toBeTruthy()
 expect(()=>parseReview({...r,proposal:{...r.proposal,recorded_reason:'Fictional reason'}},p)).toThrow()
 const invalid={...receipt(r),held_rows_withdrawn:[2]};expect(parseResult(invalid,r)).toBeNull()
})
