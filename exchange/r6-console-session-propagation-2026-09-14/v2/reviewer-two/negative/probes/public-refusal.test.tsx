import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {ConsoleShell} from '../candidate/web/src/console/ConsoleShell'
import {ACTOR,deferred,posture,response} from '../candidate/web/src/console/freezeFixtures'
import {CARD,notices} from '../candidate/web/src/console/noticeReview.fixtures'
afterEach(()=>{cleanup();vi.restoreAllMocks();window.history.replaceState({},'', '/')})

// Capped fictional transport: after six requests hold further reads unresolved,
// so an implementation loop cannot create an unbounded test request storm.
function wire(variant:'401'|'success') {
 const first=deferred<Response>(),forever=deferred<Response>();let noticeReads=0,whoReads=0,posts=0,armed=false
 vi.spyOn(globalThis,'fetch').mockImplementation(async(url,init)=>{
  if(init?.method){posts++;throw new Error('No action requested by this probe')}
  const path=String(url)
  if(path.endsWith('/whoami')){whoReads++;return response(ACTOR)}
  if(path.endsWith('/send-posture'))return response(posture())
  if(path.endsWith('/notices')){noticeReads++;if(!armed)return first.promise;return noticeReads<=6?response(variant==='401'?null:notices(),variant==='401'?401:200):forever.promise}
  if(path.endsWith('/dispatch'))return response({pages:[],assignments:[]})
  if(path.endsWith('/escalations'))return response({escalations:[]})
  if(path.endsWith('/quarantine'))return response({quarantined:[]})
  if(path.endsWith('/holds'))return response({card_id:CARD,overlay:'none',live_overlays:[],unserved:[],in_flight:[],open_tasks:[]})
  if(path.endsWith('/ledger'))return response({card_id:CARD,entries:[],chain:{entries:0,breaks:0,first_break:null,at:'2026-09-14T12:00:00Z',checked:[],unchecked:[]}})
  if(path.endsWith('/queue'))return response({rows:[],total:0})
  throw new Error('Unexpected fictional route '+path)
 });return {release:()=>{armed=true;first.resolve(response(variant==='401'?null:notices(),variant==='401'?401:200))},counts:()=>({noticeReads,whoReads,posts})}
}
it('public notice401 must not re-revoke the already-unseated Shell into an automatic GET loop',async()=>{
 const w=wire('401');window.history.replaceState({},'',`/?card=${CARD}`);render(<ConsoleShell/>)
 await screen.findByText(ACTOR.seat);await screen.findByLabelText('Why this campus stops, in your words')
 const before=w.counts().noticeReads
 await act(async()=>w.release())
 await screen.findByText('the seat could not be read')
 // Flush a finite number of scheduling turns, independent of any expected bug.
 for(let i=0;i<8;i++)await act(async()=>{await new Promise(resolve=>setTimeout(resolve,0))})
 console.log('public401 bounded counts',w.counts())
 expect(w.counts().noticeReads).toBeLessThanOrEqual(before+1)
 expect(w.counts().whoReads).toBe(1);expect(w.counts().posts).toBe(0)
})
it('successful public notice read and deliberate reread do not replace session authority',async()=>{
 const w=wire('success');window.history.replaceState({},'',`/?card=${CARD}`);render(<ConsoleShell/>)
 await screen.findByText(ACTOR.seat);await act(async()=>w.release())
 fireEvent.click(await screen.findByRole('button',{name:'Reload case'}));await waitFor(()=>expect(w.counts().noticeReads).toBeGreaterThanOrEqual(2))
 expect(screen.getByText(ACTOR.seat)).toBeTruthy();expect(w.counts().whoReads).toBe(1);expect(w.counts().posts).toBe(0)
})
