import {act,cleanup,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {ConsoleShell} from '../candidate/web/src/console/ConsoleShell'
import {ACTOR,deferred,posture,response} from '../candidate/web/src/console/freezeFixtures'
import {CARD,notices} from '../candidate/web/src/console/noticeReview.fixtures'
afterEach(()=>{cleanup();vi.restoreAllMocks();window.history.replaceState({},'', '/')})

it.each(['notices','send-posture'].flatMap(lane=>['startup','unseated','signed-in'].map(stage=>({lane,stage}))))('$lane repeated raw HTTP401 converges without a read storm from $stage',async({lane,stage})=>{
 const gate=deferred<Response>(),pendingWho=deferred<Response>(),cap=deferred<Response>()
 let reads=0,whoReads=0,posts=0,armed=false,limit=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  const url=String(input);if(init?.method){posts++;throw new Error('No act requested')}
  if(url.endsWith('/whoami')){whoReads++;return stage==='startup'?pendingWho.promise:response(stage==='unseated'?null:ACTOR,stage==='unseated'?401:200)}
  if(url.endsWith('/'+lane)){reads++;if(!armed)return gate.promise;return reads<=limit?new Response('Fictional upstream login required',{status:401}):cap.promise}
  if(url.endsWith('/notices'))return response(notices())
  if(url.endsWith('/send-posture'))return response(posture())
  if(url.endsWith('/queue'))return response({rows:[],total:0})
  if(url.endsWith('/dispatch'))return response({pages:[],assignments:[]})
  if(url.endsWith('/escalations'))return response({escalations:[]})
  if(url.endsWith('/quarantine'))return response({quarantined:[]})
  if(url.endsWith('/holds'))return response({card_id:CARD,overlay:'none',live_overlays:[],unserved:[],in_flight:[],open_tasks:[]})
  if(url.endsWith('/ledger'))return response({card_id:CARD,entries:[],chain:{entries:0,breaks:0,first_break:null,at:'2026-09-14T12:00:00Z',checked:[],unchecked:[]}})
  throw new Error('Unexpected fictional route '+url)
 })
 window.history.replaceState({},'',`/?card=${CARD}`);render(<><input aria-label="Independent outside draft"/><ConsoleShell/></>)
 await waitFor(()=>expect(whoReads).toBe(1))
 if(stage==='signed-in')await screen.findByText(ACTOR.seat)
 if(stage==='unseated')await screen.findByText('no operator signed in')
 if(stage==='startup')expect(document.querySelector('.mast .meta')?.textContent).toBe('')
 const outside=screen.getByLabelText('Independent outside draft');outside.focus()
 const before=reads;limit=before+4;armed=true
 await act(async()=>gate.resolve(new Response('Fictional upstream login required',{status:401})))
 for(let i=0;i<8;i++)await act(async()=>{await new Promise(resolve=>setTimeout(resolve,0))})
 console.log('bounded public-state counts',{lane,stage,before,reads,whoReads,posts,mast:document.querySelector('.mast .meta')?.textContent})
 expect(document.activeElement).toBe(outside);expect(whoReads).toBe(1);expect(posts).toBe(0)
 expect(reads).toBeLessThanOrEqual(before+1)
})
