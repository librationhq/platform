import {act,cleanup,fireEvent,render,screen,waitFor,within} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Holds} from './Holds'
import {card,holds,seat,proposal,review,receipt,otherTask,at} from './holdsReview.fixtures'
import {labels,UNKNOWN,PENDING} from './holdsReview'
import type {Act,HoldsReview} from './holdsReview'
const json=(body:unknown,status=200)=>new Response(JSON.stringify(body),{status})
function deferred<T>(){let resolve!:(v:T)=>void;const promise=new Promise<T>(r=>{resolve=r});return{resolve,promise}}
afterEach(()=>{cleanup();vi.restoreAllMocks()})
function wire(){
 const s={actor:seat,data:structuredClone(holds),reads:0,finals:0,preps:0,last:null as HoldsReview|null,read:null as null|(()=>Response|Promise<Response>),final:null as null|(()=>Response|Promise<Response>)}
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  if(!init?.method){s.reads++;return s.read?s.read():json(s.data)}
  const url=String(input),operation:Act=url.includes('/audiences/')?'audience_discharge':url.includes('/notices/')?'notice_resolve':'stale_resolve'
  if(url.endsWith('-review')){s.preps++;s.last=review(proposal(operation,JSON.parse(String(init.body)).reason,s.actor,s.data));if(s.last.act!=='stale_resolve'&&s.last.proposal.reason==='\u00a0 Fictional reason\u3000')s.last.proposal.recorded_reason='Fictional reason';return json(s.last)}
  s.finals++;return s.final?s.final():json(receipt(s.last!))
 });return s
}
async function open(operation:Act,reason=' Fictional reason '){const field=(await screen.findAllByLabelText(labels[operation][2]))[0];fireEvent.change(field,{target:{value:reason}});fireEvent.click(screen.getAllByRole('button',{name:labels[operation][0]})[0]);return screen.findByRole('button',{name:labels[operation][1]})}
it.each(['audience_discharge','notice_resolve'] as Act[])('%s raw/proposed stored values never become an actual record when the returned actor mismatches',async operation=>{
 const s=wire(),pending=deferred<Response>();s.actor={...seat,handle:' \u0085fiction-operator\u00a0 '};s.final=()=>pending.promise;render(<Holds cardId={card} seat={s.actor}/>)
 const final=await open(operation,'\u00a0 Fictional reason\u3000');const proposed=screen.getByText('Proposed recorded reason').closest('dl')!;expect(proposed.textContent).toContain('Fictional reason');expect(screen.getByText('Proposed recorded operator handle').closest('dl')?.textContent).toContain('fiction-operator');expect(screen.queryByText('Recorded by')).toBeNull()
 final.focus();fireEvent.click(final);const record=(await screen.findByText(PENDING)).closest('[role=status]') as HTMLElement
 expect(within(record).getByRole('heading',{name:'Facts and proposal reviewed before this request'})).toBeTruthy();expect(within(record).queryByRole('heading',{name:'Record returned for this request'})).toBeNull();expect(within(record).getByText('Proposed recorded reason')).toBeTruthy()
 await act(async()=>pending.resolve(json({...receipt(s.last!),[operation==='audience_discharge'?'discharged_by':'resolved_by']:'different-fictional-actor'})))
 await screen.findByText(UNKNOWN);expect(within(record).queryByRole('heading',{name:'Record returned for this request'})).toBeNull();expect(within(record).queryByText('Recorded by')).toBeNull();expect(s.finals).toBe(1);expect(s.reads).toBe(1);expect(screen.queryByRole('button',{name:labels[operation][0]})).toBeNull()
})
it('a recovery read from a departed identity cannot revoke the new identity or restore the old recovery draft',async()=>{
 const s=wire(),old=deferred<Response>(),denied=vi.fn();s.data.open_tasks.push({task_id:otherTask,kind:'Another task',opened_at:at});const view=render(<Holds cardId={card} seat={seat} onUnauthorized={denied}/>);const field=(await screen.findAllByLabelText(labels.stale_resolve[2]))[0];fireEvent.change(field,{target:{value:'Old private recovery draft'}})
 s.data=structuredClone(holds);fireEvent.click(screen.getAllByRole('button',{name:labels.stale_resolve[0]})[0]);const recovery=await screen.findByRole('button',{name:'Reload holds for a new review'});expect((screen.getAllByRole('button',{name:labels.stale_resolve[0]})[0] as HTMLButtonElement).disabled).toBe(true)
 s.read=()=>old.promise;recovery.focus();fireEvent.click(recovery);await waitFor(()=>expect(s.reads).toBe(2));s.read=null;s.actor={...seat,display_name:'New Fictional Display'};view.rerender(<Holds cardId={card} seat={s.actor} onUnauthorized={denied}/>);const next=await screen.findByLabelText(labels.stale_resolve[2]);expect((next as HTMLTextAreaElement).value).toBe('');next.focus()
 await act(async()=>old.resolve(json(null,401)));expect(denied).not.toHaveBeenCalled();expect(document.activeElement).toBe(next);expect(screen.queryByText('Old private recovery draft')).toBeNull();expect(screen.queryByRole('button',{name:'Reload holds for a new review'})).toBeNull();expect(s.finals).toBe(0)
})
it('a superseded failed recovery read cannot replace a newer one-task read or repeat the refused final',async()=>{
 const s=wire(),old=deferred<Response>();s.data.open_tasks.push({task_id:otherTask,kind:'Another task',opened_at:at});s.final=()=>json({detail:'The task set changed.'},409);render(<Holds cardId={card} seat={seat}/>);const final=await open('stale_resolve','  Preserve this raw draft  ');s.data=structuredClone(holds);fireEvent.click(final)
 const recovery=await screen.findByRole('button',{name:'Reload holds for a new review'});expect(s.reads).toBe(1);expect(s.preps).toBe(1);s.read=()=>old.promise;fireEvent.click(recovery);await waitFor(()=>expect(s.reads).toBe(2));s.read=null;fireEvent.click(screen.getByRole('button',{name:'Reload holds'}));await waitFor(()=>expect(s.reads).toBe(3));await waitFor(()=>expect((screen.getByRole('button',{name:labels.stale_resolve[0]}) as HTMLButtonElement).disabled).toBe(false))
 const field=screen.getByLabelText(labels.stale_resolve[2]);expect((field as HTMLTextAreaElement).value).toBe('  Preserve this raw draft  ');field.focus();await act(async()=>old.resolve(json(null,503)));expect(document.activeElement).toBe(field);expect(screen.queryByText('what holds this card open could not be read')).toBeNull();expect(s.finals).toBe(1)
 fireEvent.click(screen.getByRole('button',{name:labels.stale_resolve[0]}));await screen.findByRole('button',{name:labels.stale_resolve[1]});if(s.last?.act!=='stale_resolve')throw Error('wrong fixture act');expect(s.last.target.open_tasks).toHaveLength(1);expect(s.last.proposal.reason).toBe('  Preserve this raw draft  ');expect(s.finals).toBe(1)
})
