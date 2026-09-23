import {act,cleanup,fireEvent,render,screen,waitFor,within} from '@testing-library/react'
import {afterEach,describe,expect,it,vi} from 'vitest'
import css from './campus-sends.css?raw'
import {CampusSends} from './CampusSends'
import {ACTOR,RAW,TIME,deferred,posture,proposal,response,result,review} from './freezeFixtures'
import {GLOBAL_RESUME_CONSEQUENCE,PENDING,PRIOR,SESSION_REQUIRED,STOP_CONSEQUENCE,UNKNOWN} from './freezeReview'
import type {Posture,Seat,SendReview} from './freezeReview'
afterEach(()=>{cleanup();vi.restoreAllMocks()})
function transport(initial=posture(),final?:()=>Promise<Response>) {
 let p=initial
 const requests:{url:string;body:any}[]=[]
 let prepared:SendReview=review(proposal(p))
 const fetch=vi.spyOn(globalThis,'fetch').mockImplementation(async (input,init)=>{
  const url=String(input);const body=init?.body?JSON.parse(String(init.body)):null
  requests.push({url,body})
  if(!init?.method)return response(p)
  if(url.endsWith('-review')) {prepared=review(proposal(p,ACTOR,body.reason));return response(prepared)}
  return final?final():response(result(prepared))
 })
 return {requests,fetch,setPosture:(next:Posture)=>{p=next},getPrepared:()=>prepared,finals:()=>requests.filter(x=>x.body&&!x.url.endsWith('-review'))}
}
const reasonField=()=>screen.getByRole('textbox',{name:/^Why/})
async function open(reason=RAW) {
 fireEvent.change(reasonField(),{target:{value:reason}})
 const opener=screen.getByRole('button',{name:/^Review campus send/})
 fireEvent.click(opener)
 await screen.findByRole('heading',{name:/^Review campus send/})
 return opener
}
const finalButton=()=>screen.getByRole('button',{name:/^(Stop campus sends|Resume campus sends)$/})
async function ready(seat:Seat|null=ACTOR,sessionVersion=1) {
 const view=render(<CampusSends seat={seat} sessionVersion={sessionVersion}/>);
 if(seat)await screen.findByRole('textbox');else await screen.findByText('Sends')
 return view
}
function statusText(text:string) {return screen.getByText(text).closest('[role=status]')!}
describe('native review and exact final',()=>{
 it.each([[false,false],[false,true],[true,false],[true,true]] as const)('records reviewed campus act with global=%s campus=%s',async(g,c)=>{
  const wire=transport(posture(g,c));await ready();const opener=await open()
  expect(document.activeElement).toBe(screen.getByRole('heading',{name:/^Review campus send/}))
  expect(wire.finals()).toHaveLength(0);expect(finalButton()).not.toBe(opener)
  const panel=screen.getByRole('heading',{name:/^Review campus send/}).closest('section')!
  expect(panel.textContent).toContain(ACTOR.tenant_id);expect(panel.textContent).toContain(ACTOR.handle)
  expect(within(panel).getByText(RAW,{exact:true,normalizer:v=>v}).textContent).toBe(RAW)
  if(g&&c)expect(within(panel).getByText(GLOBAL_RESUME_CONSEQUENCE)).toBeTruthy()
  fireEvent.click(finalButton())
  const completed=await screen.findByText(c?'The campus send resumption was recorded as an episode.':'The campus send stop was recorded as an episode.')
  expect(wire.finals()).toHaveLength(1)
  expect(wire.finals()[0].body).toEqual({reason:RAW,review_commitment:'a'.repeat(64)})
  expect(document.activeElement).toBe(completed.closest('[role=status]'))
  expect(screen.getByText('Recorded episode')).toBeTruthy()
  if(g) {expect(screen.getByText('global-operator')).toBeTruthy();expect(screen.getByText('Sends').parentElement?.textContent).toContain('frozen')}
 })
 it('Enter on the reason and pointer press/release alone do not post; native click opens only',async()=>{
  const wire=transport();await ready();fireEvent.change(reasonField(),{target:{value:RAW}})
  fireEvent.keyDown(reasonField(),{key:'Enter'});expect(wire.requests.filter(x=>x.body)).toHaveLength(0)
  const opener=screen.getByRole('button',{name:'Review campus send stop'})
  fireEvent.pointerDown(opener);fireEvent.pointerUp(opener);expect(wire.requests.filter(x=>x.body)).toHaveLength(0)
  await act(async()=>opener.click());await screen.findByRole('button',{name:'Stop campus sends'})
  expect(wire.finals()).toHaveLength(0)
  fireEvent.pointerDown(finalButton());fireEvent.pointerCancel(finalButton());expect(wire.finals()).toHaveLength(0)
 })
 it.each(['Back to edit','Cancel review'])('%s returns usable focus without a final request',async(label)=>{
  const wire=transport();await ready();await open();fireEvent.click(screen.getByRole('button',{name:label}))
  expect(document.activeElement).toBe(screen.getByRole('button',{name:'Review campus send stop'}));expect(wire.finals()).toHaveLength(0)
 })
 it('cancels a pending review and ignores its later result',async()=>{
  const wait=deferred<Response>(),wire=transport();wire.fetch.mockImplementation(async(_input,init)=>init?.method?wait.promise:response(posture()))
  await ready();fireEvent.change(reasonField(),{target:{value:RAW}});fireEvent.click(screen.getByRole('button',{name:'Review campus send stop'}))
  expect(document.activeElement?.textContent).toContain('review is being read')
  fireEvent.click(screen.getByRole('button',{name:'Cancel review'}))
  expect(document.activeElement).toBe(screen.getByRole('button',{name:'Review campus send stop'}))
  await act(async()=>wait.resolve(response(review())))
  expect(screen.queryByRole('button',{name:'Stop campus sends'})).toBeNull()
 })
 it('refuses a replaced reason while its review is being read',async()=>{
  const wait=deferred<Response>(),wire=transport();wire.fetch.mockImplementation(async(_input,init)=>init?.method?wait.promise:response(posture()))
  await ready();fireEvent.change(reasonField(),{target:{value:RAW}});fireEvent.click(screen.getByRole('button',{name:'Review campus send stop'}))
  fireEvent.change(reasonField(),{target:{value:'Changed reason'}});await act(async()=>wait.resolve(response(review())))
  expect(screen.queryByRole('button',{name:'Stop campus sends'})).toBeNull();expect(screen.getByText(/proposal changed/)).toBeTruthy()
 })
 it('ignores heartbeat-only refresh while invalidating a material stop change',async()=>{
  const wire=transport();await ready();await open();const initialFinal=finalButton()
  wire.setPosture({...posture(),last_beat_at:TIME});fireEvent.click(screen.getByRole('button',{name:'Reload send posture'}))
  await waitFor(()=>expect(screen.getByText('Last beat').parentElement?.textContent).not.toContain('no heartbeat'))
  expect(finalButton()).toBe(initialFinal);expect((finalButton() as HTMLButtonElement).disabled).toBe(false)
  wire.setPosture(posture(true));fireEvent.click(screen.getByRole('button',{name:'Reload send posture'}))
  await screen.findByText('Platform sends are stopped. Attribution is unavailable in this record.')
  expect((finalButton() as HTMLButtonElement).disabled).toBe(true);fireEvent.click(finalButton());expect(wire.finals()).toHaveLength(0)
 })
 it('a double native final event cannot outrun the parent latch',async()=>{
  const wait=deferred<Response>(),wire=transport(posture(),()=>wait.promise);await ready();await open();const final=finalButton()
  act(()=>{final.click();final.click()});expect(wire.finals()).toHaveLength(1);expect(screen.getAllByText(PENDING)).toHaveLength(1)
  expect(document.activeElement).toBe(statusText(PENDING));await act(async()=>wait.resolve(response(result())))
 })
 it('a successful episode permits a distinct freshly reviewed opposite act and keeps both receipts',async()=>{
  const wire=transport();await ready();await open();fireEvent.click(finalButton());await screen.findByText('The campus send stop was recorded as an episode.')
  wire.setPosture({...posture(false,true),thrown_by:ACTOR.handle,reason:RAW})
  await open('Resume after the inspection');fireEvent.click(finalButton());await screen.findByText('The campus send resumption was recorded as an episode.')
  expect(wire.finals()).toHaveLength(2);expect(screen.getAllByText('Recorded episode')).toHaveLength(2)
 })
})
describe('outcome integrity and retention',()=>{
 const malformed=[['empty200',200,null],['unexpected201',201,result()],['wrong-target200',200,{...result(),target:{tenant_id:'wrong',campus_name:'Example Campus'}}],['bad422',422,{detail:[{}]}],['empty422',422,{detail:[]}],['wrong-status403',403,{detail:'refused'}],['bad409',409,{detail:null}],['server500',500,{detail:'unavailable'}]] as const
 it.each(malformed)('%s remains unknown across read failure, refresh and opposite direction',async(_label,status,body)=>{
  const wire=transport(posture(),async()=>response(body,status));await ready();await open();fireEvent.click(finalButton());await screen.findByText(UNKNOWN)
  expect(document.activeElement).toBe(statusText(UNKNOWN));expect(screen.queryByRole('textbox')).toBeNull()
  wire.fetch.mockResolvedValueOnce(response(null,500));fireEvent.click(screen.getByRole('button',{name:'Reload send posture'}));await screen.findByText('could not read')
  expect(screen.getByText(UNKNOWN)).toBeTruthy();wire.setPosture(posture(false,true));fireEvent.click(screen.getByRole('button',{name:'Reload send posture'}));await screen.findByText('frozen')
  expect(screen.queryByRole('button',{name:/Review campus send/})).toBeNull();expect(wire.finals()).toHaveLength(1)
 })
 it('transport loss remains unknown even if a later aggregate exactly resembles the attempted act',async()=>{
  const wire=transport(posture(),async()=>{throw new Error('response lost')});await ready();await open();fireEvent.click(finalButton());await screen.findByText(UNKNOWN)
  wire.setPosture(result().posture);fireEvent.click(screen.getByRole('button',{name:'Reload send posture'}));await screen.findByText('frozen')
  expect(screen.queryByText('Recorded episode')).toBeNull();expect(screen.queryByRole('textbox')).toBeNull();expect(wire.finals()).toHaveLength(1)
 })
 it.each([[409,{detail:'The reviewed switch changed.'}],[422,{detail:[{loc:['body','reason'],msg:'A reason is required',type:'missing'}]}]] as const)('a declared %s refusal needs a fresh review and remains visible after reload',async(status,body)=>{
  const wire=transport(posture(),async()=>response(body,status));await ready();await open();fireEvent.click(finalButton())
  const text=status===409?'The reviewed switch changed.':'The campus send change was refused. Check the reason and review it again.'
  await screen.findByText(text);expect(screen.queryByRole('button',{name:'Stop campus sends'})).toBeNull()
  expect(screen.getAllByText(text)).toHaveLength(1);reasonField().focus();fireEvent.change(reasonField(),{target:{value:'fresh draft'}})
  fireEvent.click(screen.getByRole('button',{name:'Reload send posture'}));await waitFor(()=>expect(wire.requests.filter(x=>!x.body)).toHaveLength(2))
  expect(document.activeElement).toBe(reasonField());expect((reasonField() as HTMLInputElement).value).toBe('fresh draft')
  await open('New review after refusal');expect(wire.requests.filter(x=>x.url.endsWith('-review'))).toHaveLength(2)
 })
 it('a late refusal persists when the public read removes the editor',async()=>{
  const wait=deferred<Response>(),wire=transport(posture(),()=>wait.promise);await ready();await open();fireEvent.click(finalButton())
  wire.fetch.mockResolvedValueOnce(response(null,500));fireEvent.click(screen.getByRole('button',{name:'Reload send posture'}));await screen.findByText('could not read')
  await act(async()=>wait.resolve(response({detail:'The reviewed switch changed.'},409)))
  expect(screen.getAllByText('The reviewed switch changed.')).toHaveLength(1);expect(document.activeElement).toBe(statusText('The reviewed switch changed.'))
  expect(screen.getByText(ACTOR.tenant_id)).toBeTruthy();expect(wire.finals()).toHaveLength(1)
 })
 it('an older public read cannot replace a newer committed posture',async()=>{
  const late=deferred<Response>(),wire=transport();await ready();await open()
  wire.fetch.mockReturnValueOnce(late.promise);fireEvent.click(screen.getByRole('button',{name:'Reload send posture'}));fireEvent.click(finalButton());await screen.findByText('The campus send stop was recorded as an episode.')
  await act(async()=>late.resolve(response(posture())))
  expect(screen.getByText('Sends').parentElement?.textContent).toContain('frozen')
 })
})
describe('identity visits and 401 barriers',()=>{
 it.each(['prepare','final','read'])('current %s 401 redacts before reading its body and ignores older reads',async(stage)=>{
  const slowBody=deferred<unknown>(),lateRead=deferred<Response>(),wire=transport();const view=await ready()
  if(stage!=='read') {await open();if(stage==='prepare'){fireEvent.click(screen.getByRole('button',{name:'Back to edit'}))}}
  wire.fetch.mockReturnValueOnce(lateRead.promise);fireEvent.click(screen.getByRole('button',{name:'Reload send posture'}))
  const denied={ok:false,status:401,json:()=>slowBody.promise} as Response
  wire.fetch.mockResolvedValueOnce(denied)
  if(stage==='final')fireEvent.click(finalButton());else if(stage==='prepare')fireEvent.click(screen.getByRole('button',{name:'Review campus send stop'}));else fireEvent.click(screen.getByRole('button',{name:'Reload send posture'}))
  await screen.findByText(SESSION_REQUIRED)
  expect(screen.queryByText(new RegExp(ACTOR.display_name))).toBeNull();expect(screen.queryByRole('textbox')).toBeNull();expect(screen.queryByRole('button',{name:/^(Stop campus sends|Resume campus sends|Review campus send)/})).toBeNull()
  expect(document.activeElement).toBe(stage === 'read' ? document.body : screen.getByText(SESSION_REQUIRED))
  await act(async()=>lateRead.resolve(response(posture())))
  expect(screen.queryByRole('textbox')).toBeNull()
  await act(async()=>slowBody.resolve({detail:null}));expect(screen.queryByRole('textbox')).toBeNull()
  view.rerender(<CampusSends seat={ACTOR} sessionVersion={2}/>);await screen.findByText('Sends')
  if(stage==='final') {expect(screen.getByText(PRIOR)).toBeTruthy();expect(screen.queryByRole('textbox')).toBeNull()}
 })
 it.each(['operator_id','handle','display_name','tenant_id','seat'] as const)('late action after %s change retains latch privately without refresh or focus theft',async(field)=>{
  const late=deferred<Response>(),wire=transport(posture(),()=>late.promise);const view=render(<><input aria-label="Other draft"/><CampusSends seat={ACTOR} sessionVersion={1}/></>);await screen.findByRole('textbox',{name:/^Why/});await open();fireEvent.click(finalButton())
  const other={...ACTOR,[field]:field.endsWith('_id')?'00000000-0000-4000-8000-0000000000DD':`Another ${field}`}
  view.rerender(<><input aria-label="Other draft"/><CampusSends seat={other} sessionVersion={2}/></>)
  await screen.findByText('Sends');screen.getByRole('textbox',{name:'Other draft'}).focus();const count=wire.requests.length
  await act(async()=>late.resolve(response(result())))
  expect(document.activeElement).toBe(screen.getByRole('textbox',{name:'Other draft'}));expect(wire.requests).toHaveLength(count)
  expect(screen.queryByText('The campus send stop was recorded as an episode.')).toBeNull()
  expect(screen.queryByText(ACTOR.tenant_id)).toBeNull()
 })
 it('A-B-A cannot turn an old successful response into the current visit receipt',async()=>{
  const late=deferred<Response>(),wire=transport(posture(),()=>late.promise);const view=await ready();await open();fireEvent.click(finalButton())
  view.rerender(<CampusSends seat={null} sessionVersion={2}/>);await screen.findByText(/Asking is free/)
  view.rerender(<CampusSends seat={ACTOR} sessionVersion={3}/>);await screen.findByText(PRIOR)
  await act(async()=>late.resolve(response(result())))
  expect(screen.queryByText('Recorded episode')).toBeNull();expect(screen.queryByText('The campus send stop was recorded as an episode.')).toBeNull();expect(wire.finals()).toHaveLength(1)
 })
 it('an old prepare401 cannot revoke a new visit or steal focus',async()=>{
  const late=deferred<Response>(),wire=transport();wire.fetch.mockImplementation(async(_input,init)=>init?.method?late.promise:response(posture()))
  const view=await ready();fireEvent.change(reasonField(),{target:{value:RAW}});fireEvent.click(screen.getByRole('button',{name:'Review campus send stop'}))
  view.rerender(<CampusSends seat={ACTOR} sessionVersion={2}/>);await screen.findByRole('textbox');reasonField().focus()
  await act(async()=>late.resolve(response({detail:'no session'},401)))
  expect(document.activeElement).toBe(reasonField());expect(screen.queryByText(SESSION_REQUIRED)).toBeNull()
 })
 it('a revoked visit focuses admission once, and late settlement never steals recovery focus',async()=>{
  const late=deferred<Response>(),wire=transport(posture(),()=>late.promise);render(<><input aria-label="Recovery"/><CampusSends seat={ACTOR}/></>);await screen.findByRole('textbox',{name:'Why this campus stops, in your words'})
  fireEvent.change(screen.getByRole('textbox',{name:'Why this campus stops, in your words'}),{target:{value:RAW}});fireEvent.click(screen.getByRole('button',{name:'Review campus send stop'}));await screen.findByRole('button',{name:'Stop campus sends'});fireEvent.click(finalButton())
  wire.fetch.mockResolvedValueOnce(response(null,401));fireEvent.click(screen.getByRole('button',{name:'Reload send posture'}));await screen.findByText(SESSION_REQUIRED)
  screen.getByRole('textbox',{name:'Recovery'}).focus();await act(async()=>late.resolve(response(result())))
  expect(document.activeElement).toBe(screen.getByRole('textbox',{name:'Recovery'}));expect(screen.queryByText('Recorded episode')).toBeNull()
 })
})
describe('additional required read/review boundaries',()=>{
 it.each(['pending','uncertain'])('a %s attempt still locks the same campus after only UUID letter-case re-entry',async(kind)=>{
  const late=deferred<Response>(),wire=transport(posture(),()=>late.promise);const view=await ready();await open();fireEvent.click(finalButton())
  if(kind==='uncertain'){await act(async()=>late.resolve(response({detail:[{}]},422)));await screen.findByText(UNKNOWN)}
  view.rerender(<CampusSends seat={{...ACTOR,tenant_id:ACTOR.tenant_id.toLowerCase()}} sessionVersion={2}/>)
  await screen.findByText(PRIOR);await screen.findByText('Sends')
  expect(screen.queryByRole('textbox')).toBeNull();expect(screen.queryByRole('button',{name:/^Review campus send/})).toBeNull()
  expect(screen.queryByText(RAW,{exact:true,normalizer:v=>v})).toBeNull();expect(wire.finals()).toHaveLength(1)
  if(kind==='pending')await act(async()=>late.resolve(response(result())))
 })

 it.each([['extra review field',200,{...review(),hidden:'authority'}],['wrong actor',200,{...review(),actor:{...ACTOR,handle:'other'}}],['unexpected201',201,review()],['malformed409',409,{detail:[]}]] as const)('a %s preparation offers no final action',async(_label,status,body)=>{
  const wire=transport();wire.fetch.mockImplementation(async(_input,init)=>init?.method?response(body,status):response(posture()));await ready()
  fireEvent.change(reasonField(),{target:{value:RAW}});fireEvent.click(screen.getByRole('button',{name:'Review campus send stop'}))
  await screen.findByText(/campus send review (could not be verified|is unavailable)/)
  expect(screen.queryByRole('button',{name:'Stop campus sends'})).toBeNull()
 })
 it('same-state ABA refusal cannot reuse the old final and requires a new commitment',async()=>{
  let prepared=0;const calls:any[]=[]
  vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
    if(!init?.method)return response(posture());const url=String(input),body=JSON.parse(String(init.body));calls.push({url,body})
    if(url.endsWith('-review')){const r=review(proposal(posture(),ACTOR,body.reason));r.commitment=++prepared===1?'a'.repeat(64):'b'.repeat(64);return response(r)}
    if(body.review_commitment==='a'.repeat(64))return response({detail:'The switch changed and returned to the same state. Review again.'},409)
    const r=review(proposal(posture(),ACTOR,body.reason));r.commitment='b'.repeat(64);return response(result(r))
  })
  await ready();await open();fireEvent.click(finalButton());await screen.findByText('The switch changed and returned to the same state. Review again.')
  expect(screen.queryByRole('button',{name:'Stop campus sends'})).toBeNull();await open();fireEvent.click(finalButton());await screen.findByText('The campus send stop was recorded as an episode.')
  expect(calls.filter(c=>!c.url.endsWith('-review')).map(c=>c.body.review_commitment)).toEqual(['a'.repeat(64),'b'.repeat(64)])
 })
 it('the former campus public read cannot overwrite a new campus visit',async()=>{
  const old=deferred<Response>();let reads=0
  vi.spyOn(globalThis,'fetch').mockImplementation(async()=>++reads===1?old.promise:response(posture(true)))
  const view=render(<CampusSends seat={ACTOR} sessionVersion={1}/>)
  view.rerender(<CampusSends seat={{...ACTOR,tenant_id:'00000000-0000-4000-8000-0000000000DD'}} sessionVersion={2}/>)
  await screen.findByText('Platform sends are stopped. Attribution is unavailable in this record.')
  await act(async()=>old.resolve(response(posture())))
  expect(screen.queryByText('open')).toBeNull();expect(screen.getByText('Platform sends are stopped. Attribution is unavailable in this record.')).toBeTruthy()
 })

})
describe('honest standing evidence',()=>{
 it('shows legacy global unavailable and keeps reason/actor/time absent',async()=>{transport(posture(true,true));await ready();expect(screen.getByText('Platform sends are stopped. Attribution is unavailable in this record.')).toBeTruthy();expect(screen.queryByText('Record timestamp')).toBeNull();expect(document.body.textContent).not.toContain('no episode recorded')})
 it('shows legacy campus current record with its actual timestamp and no episode seal',async()=>{const p=posture(false,true,'campus_record');p.at='2001-01-01T00:00:00Z';transport(p);await ready();expect(screen.getByText('Current campus switch record; episode attribution is not established.')).toBeTruthy();expect(screen.getByText(p.at)).toBeTruthy();expect(screen.queryByText('Since')).toBeNull();expect(screen.queryByText('Recorded episode')).toBeNull()})
 it('public posture without a validated operator never opens an act',async()=>{transport();await ready(null);expect(screen.queryByRole('textbox')).toBeNull();expect(screen.getByText(/Asking is free/)).toBeTruthy()})
 it('exact raw reason remains visible with the preserved wrapping stylesheet',async()=>{transport();await ready();await open();const reason=screen.getByText(RAW,{exact:true,normalizer:v=>v});expect(reason.closest('dd')).toBeTruthy();expect(reason.closest('.contactreview')).toBeTruthy();expect(screen.getAllByText(STOP_CONSEQUENCE).filter(e=>!e.closest('[hidden]'))).toHaveLength(1)})
})

describe('the stop final keeps its existing visual distinction',()=>{
 it.each([[false,true],[true,false]] as const)('campus frozen=%s: local alarm selectors match final=%s only',async(frozen,matches)=>{
  const style=document.createElement('style');style.textContent=css;document.head.append(style)
  try {
   transport(posture(false,frozen));render(<main className="console"><CampusSends seat={ACTOR}/></main>);await screen.findByRole('textbox',{name:/^Why/});const opener=await open()
   const rules=Array.from(style.sheet!.cssRules) as CSSStyleRule[]
   expect(rules).toHaveLength(2)
   const targets=Array.from(document.querySelectorAll(rules[0].selectorText))
   expect(targets).toEqual(matches?[finalButton()]:[]);expect(targets).not.toContain(opener)
   expect(Array.from(document.querySelectorAll(rules[1].selectorText))).toEqual(matches?[finalButton().querySelector('small')]:[])
   expect(rules[0].style.getPropertyValue('background')).toBe('var(--alarm-wash)')
   expect(rules[0].style.getPropertyValue('color')).toBe('var(--alarm-text)')
   expect(rules[0].style.getPropertyValue('border')).toBe('1px solid var(--alarm-text)')
   expect(rules[0].style.getPropertyValue('box-shadow')).toBe('none')
  } finally {style.remove()}
 })
})
