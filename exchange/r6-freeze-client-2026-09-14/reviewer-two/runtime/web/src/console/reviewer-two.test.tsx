import {StrictMode} from 'react'
import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {CampusSends} from './CampusSends'
import {ConsoleShell} from './ConsoleShell'
import {ACTOR,RAW,deferred,posture,proposal,response,result,review} from './freezeFixtures'
import {PENDING,PRIOR,SESSION_REQUIRED,UNKNOWN,parseResult,sameTime} from './freezeReview'
import type {SendReview,Posture,Seat} from './freezeReview'
import times from './python-times.json'
vi.mock('./CaseRoom',()=>({CaseRoom:()=>null}))
vi.mock('./Dispatch',()=>({Dispatch:()=>null}))
vi.mock('./Escalations',()=>({Escalations:({seat}:{seat:Seat|null})=><div data-testid="sibling">{seat?.handle??'no actor'}</div>}))
vi.mock('./Holds',()=>({Holds:()=>null}))
vi.mock('./Ledger',()=>({Ledger:()=>null}))
vi.mock('./Quarantine',()=>({Quarantine:()=>null}))
vi.mock('./Storm',()=>({Storm:()=>null}))
afterEach(()=>{cleanup();vi.restoreAllMocks()})
const input=()=>screen.getByRole('textbox',{name:/^Why this campus/})
async function open(reason=RAW){fireEvent.change(input(),{target:{value:reason}});fireEvent.click(screen.getByRole('button',{name:/^Review campus send/}));await screen.findByRole('heading',{name:/^Review campus send/})}
const final=()=>screen.getByRole('button',{name:/^(Stop campus sends|Resume campus sends)$/})
function harness(start=posture(),send?:(r:SendReview)=>Promise<Response>){
 let p=start;let actor=ACTOR;let prepared=review(proposal(p));const calls:{url:string;body:unknown}[]=[]
 vi.spyOn(globalThis,'fetch').mockImplementation(async (url,init)=>{
  const path=String(url);const body=init?.body?JSON.parse(String(init.body)):null;calls.push({url:path,body})
  if(!init?.method)return response(p)
  if(path.endsWith('-review')){prepared=review(proposal(p,actor,body.reason));return response(prepared)}
  return send?send(prepared):response(result(prepared))
 })
 return {calls,change:(next:Posture,a=actor)=>{p=next;actor=a},finals:()=>calls.filter(c=>c.body&&!c.url.endsWith('-review'))}
}
it('matches independently derived Python instants across pre-epoch, small years, offsets and all microsecond tails',()=>{
 expect(times).toHaveLength(180)
 for(const t of times)expect(sameTime(t.a,t.b),`${t.a} versus ${t.b}`).toBe(t.expected)
})
it.each(['one-microsecond mismatch','legacy-source downgrade','canonicalized receipt spelling'])('%s cannot turn a 200 into a recorded stop or free the same-campus latch',async(kind)=>{
 const wire=harness(posture(),async r=>{const body=result(r)
  if(kind==='one-microsecond mismatch')body.posture.at='2026-09-14T12:00:00.123457+00:00'
  if(kind==='legacy-source downgrade')body.posture.attribution_source='campus_record'
  if(kind==='canonicalized receipt spelling')body.episode.tenant_id=r.target.tenant_id.toLowerCase()
  return response(body)
 })
 const view=render(<><input aria-label="Other work"/><CampusSends seat={ACTOR} sessionVersion={1}/></>);await screen.findByRole('textbox',{name:/^Why/});await open();fireEvent.click(final())
 await screen.findByText(UNKNOWN);expect(screen.queryByText('Recorded episode')).toBeNull()
 wire.change(result().posture);fireEvent.click(screen.getByRole('button',{name:'Reload send posture'}));await screen.findByText('frozen')
 view.rerender(<><input aria-label="Other work"/><CampusSends seat={{...ACTOR,tenant_id:ACTOR.tenant_id.toLowerCase()}} sessionVersion={2}/></>)
 await screen.findByText(PRIOR);screen.getByRole('textbox',{name:'Other work'}).focus();fireEvent.click(screen.getByRole('button',{name:'Reload send posture'}))
 await act(async()=>{});expect(document.activeElement).toBe(screen.getByRole('textbox',{name:'Other work'}))
 expect(screen.queryByRole('button',{name:/^Review campus send/})).toBeNull();expect(screen.queryByRole('textbox',{name:/^Why/})).toBeNull();expect(wire.finals()).toHaveLength(1)
})
it('a campus episode remains verified under a legacy global stop with explicitly unavailable global attribution',async()=>{
 harness(posture(true,true),async r=>{const body=result(r);body.posture=posture(true,false,'unavailable');expect(parseResult(body,r)).not.toBeNull();return response(body)})
 render(<CampusSends seat={ACTOR}/>);await screen.findByRole('textbox');await open();fireEvent.click(final())
 const message=await screen.findByText('The campus send resumption was recorded as an episode.')
 expect(screen.getByText('Platform sends are stopped. Attribution is unavailable in this record.')).toBeTruthy()
 expect(screen.getByText('Recorded episode')).toBeTruthy();expect(screen.queryByText('global-operator')).toBeNull();expect(document.activeElement).toBe(message.closest('[role=status]'))
 expect(screen.getByText('Sends').parentElement?.textContent).toContain('frozen')
})
it('an old final401 and delayed error body cannot revoke another current visit or steal its draft focus',async()=>{
 const old=deferred<Response>(),body=deferred<unknown>();let finalCount=0
 const wire=harness(posture(),async()=>{finalCount++;return old.promise})
 const denied=vi.fn();const view=render(<CampusSends seat={ACTOR} sessionVersion={1} onUnauthorized={denied}/>);await screen.findByRole('textbox');await open();fireEvent.click(final());await screen.findByText(PENDING)
 const next={...ACTOR,tenant_id:'00000000-0000-4000-8000-0000000000DD',operator_id:'00000000-0000-4000-8000-0000000000EE',handle:'other-fiction',display_name:'Another Operator',seat:'Example Campus · Another Operator'}
 wire.change(posture(),next);view.rerender(<CampusSends seat={next} sessionVersion={2} onUnauthorized={denied}/>);await screen.findByRole('textbox');fireEvent.change(input(),{target:{value:'Current private draft'}});input().focus()
 await act(async()=>old.resolve({status:401,json:()=>body.promise} as Response));expect(denied).not.toHaveBeenCalled();expect(screen.queryByText(SESSION_REQUIRED)).toBeNull()
 await act(async()=>body.resolve({detail:'Former visit refused.'}));expect(denied).not.toHaveBeenCalled();expect(document.activeElement).toBe(input());expect((input() as HTMLInputElement).value).toBe('Current private draft')
 expect(screen.queryByText('Former visit refused.')).toBeNull();expect(screen.queryByText(ACTOR.handle,{exact:false})).toBeNull();expect(finalCount).toBe(1)
})
it('Shell suppresses a stale already-returned200 whoami body after a current final401 and preserves recovery focus',async()=>{
 const olderBody=deferred<unknown>();let whoCount=0;let finalCount=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async(url,init)=>{
  const path=String(url)
  if(path.endsWith('/whoami'))return ++whoCount===1?{status:200,json:()=>olderBody.promise} as Response:response(ACTOR)
  if(path.endsWith('-review'))return response(review())
  if(init?.method){finalCount++;return response(null,401)}
  return response(posture())
 })
 render(<StrictMode><ConsoleShell/></StrictMode>);await screen.findByRole('textbox',{name:/^Why/});await open();fireEvent.click(final());await screen.findByText('the seat could not be read')
 const recovery=screen.getByRole('button',{name:'Reload operator session'});recovery.focus()
 await act(async()=>olderBody.resolve(ACTOR));expect(screen.getByTestId('sibling').textContent).toBe('no actor');expect(document.activeElement).toBe(recovery)
 expect(screen.queryByRole('textbox',{name:/^Why/})).toBeNull();expect(screen.queryByText('Recorded episode')).toBeNull();expect(finalCount).toBe(1)
})
it('a structurally valid validation array at409 remains uncertain and cannot authorize a second intent',async()=>{
 const wire=harness(posture(),async()=>response({detail:[{loc:['body','reason'],msg:'Missing reason',type:'missing'}]},409))
 render(<CampusSends seat={ACTOR}/>);await screen.findByRole('textbox');await open();fireEvent.click(final());await screen.findByText(UNKNOWN)
 wire.change(posture(false,true));fireEvent.click(screen.getByRole('button',{name:'Reload send posture'}));await screen.findByText('frozen')
 expect(screen.queryByRole('button',{name:/Review campus send/})).toBeNull();expect(screen.queryByText(/change was refused/)).toBeNull();expect(wire.finals()).toHaveLength(1)
})
