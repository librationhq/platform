import {afterEach,expect,it,vi} from 'vitest'
import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {CaseRoom} from './CaseRoom'
import {CARD,N1,SEAT,wire,json,notices,deferred,refusal} from './noticeReview.fixtures'
import {UNKNOWN,parseReview,finalBody,recordedReasonMatches} from './noticeReview'
import python from './reviewer-python-cases.json'
const reasonLabel='Why this notice, in your words'
const flush=()=>act(async()=>{await Promise.resolve();await Promise.resolve()})
afterEach(()=>{cleanup();vi.restoreAllMocks()})
it.each(['Back to edit','Cancel review'])('successor malformed409 preserves one final after %s and absent/returned rereads',async dismiss=>{
 const w=wire();w.control.hook=url=>url.endsWith('/approve')?json({detail:[]},409):undefined
 render(<CaseRoom cardId={CARD} seat={SEAT}/>)
 fireEvent.change(await screen.findByLabelText(reasonLabel),{target:{value:'Fictional repeat-boundary probe.'}})
 fireEvent.click(screen.getByRole('button',{name:'Review notice approval'}));fireEvent.click(await screen.findByRole('button',{name:'Approve this notice'}))
 await screen.findByText(UNKNOWN,{exact:false});fireEvent.click(screen.getByRole('button',{name:dismiss}))
 for(const name of ['Review notice approval','Review notice refusal']){
  const opener=screen.getByRole('button',{name}) as HTMLButtonElement;expect(opener.disabled).toBe(true);fireEvent.click(opener)
 }
 expect(w.finals()).toHaveLength(1);expect(w.preparations()).toHaveLength(1)
 w.state.read=notices([]);fireEvent.click(screen.getByRole('button',{name:'Reload case'}))
 await waitFor(()=>expect(screen.queryByRole('heading',{name:'Notice'})).toBeNull())
 expect(screen.getAllByText(UNKNOWN,{exact:false})).toHaveLength(1)
 expect(screen.queryByText('No notice has been drafted on this card yet.')).toBeNull()
 w.state.read=notices();fireEvent.click(screen.getByRole('button',{name:'Reload case'}))
 await screen.findByRole('heading',{name:'Notice'});expect(screen.queryByRole('button',{name:/Review notice/})).toBeNull()
 expect(w.finals()).toHaveLength(1);expect(w.preparations()).toHaveLength(1)
 console.log('Reviewer v4 successor locked after dismissal/absence/return:',dismiss,w.finals().length)
})
it.each(['approve','reject'] as const)('late %s409 after row remount keeps exactly one named status, focuses it once, and offers fresh review',async action=>{
 const w=wire(),late=deferred<Response>();w.control.hook=url=>url.endsWith('/'+action)?late.promise:undefined
 render(<><input aria-label="New independent recovery"/><CaseRoom cardId={CARD} seat={SEAT}/></>)
 const approving=action==='approve',label=approving?reasonLabel:'Why you are refusing, in your words'
 const openerName=approving?'Review notice approval':'Review notice refusal',finalName=approving?'Approve this notice':'Refuse this notice'
 fireEvent.change(await screen.findByLabelText(label),{target:{value:'A previously reviewed fictional reason.'}})
 fireEvent.click(screen.getByRole('button',{name:openerName}));fireEvent.click(await screen.findByRole('button',{name:finalName}))
 fireEvent.click(screen.getByRole('button',{name:'Reload case'}))
 await waitFor(()=>expect(w.calls.filter(c=>!c.init?.method)).toHaveLength(2))
 await screen.findByRole('heading',{name:'Notice'})
 const message='The independently delayed '+action+' attempt recorded no act.'
 late.resolve(json({detail:message},409));await flush()
 const statuses=screen.getAllByRole('status').filter(s=>s.textContent?.includes(message))
 expect(statuses).toHaveLength(1);expect(statuses[0].textContent).toContain(N1)
 expect(statuses[0].textContent).toContain(`${SEAT.display_name} (${SEAT.handle})`)
 expect(document.activeElement).toBe(statuses[0])
 fireEvent.change(await screen.findByLabelText(label),{target:{value:'A new fictional review reason.'}})
 expect((screen.getByRole('button',{name:openerName}) as HTMLButtonElement).disabled).toBe(false)
 const recovery=screen.getByLabelText('New independent recovery');recovery.focus()
 w.state.read=notices([]);fireEvent.click(screen.getByRole('button',{name:'Reload case'}));await flush()
 expect(document.activeElement).toBe(recovery)
 expect(screen.getAllByRole('status').filter(s=>s.textContent?.includes(message))).toHaveLength(1)
 expect(w.finals()).toHaveLength(1)
})
it('independent Python3.12 paired-space/BOM/control cases preserve exact relation and raw submission',()=>{
 expect(python.admitted_spaces).toHaveLength(17);expect(python.case_count).toBe(387)
 for(const c of python.cases){
  const p={act:'reject' as const,cardId:CARD,noticeId:N1,actor:SEAT,reason:c.raw}
  const r={...refusal(c.raw),recorded_reason:c.recorded}
  expect(recordedReasonMatches(c.raw,c.recorded),JSON.stringify(c)).toBe(c.allowed)
  if(c.allowed){
   expect(finalBody(parseReview(r,p)).reason).toBe(c.raw)
   expect(recordedReasonMatches(c.raw,c.recorded+' Changed.')).toBe(false)
  }else expect(()=>parseReview(r,p)).toThrow()
 }
 console.log('Independent Python3.12 cases checked:',python.case_count,'exact admitted spaces:',python.admitted_spaces)
})
