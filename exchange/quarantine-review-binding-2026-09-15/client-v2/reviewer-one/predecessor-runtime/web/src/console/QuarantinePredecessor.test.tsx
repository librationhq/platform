import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Quarantine} from './Quarantine'
import {ACTOR,RAW,qrow,response,review} from './quarantineFixtures'
afterEach(()=>{cleanup();vi.restoreAllMocks()})
// This same source runs against the unchanged predecessor and the candidate.
// The legacy branch activates its real timer; the new branch uses its real
// explicit review/final controls. Only the final transport is fault-injected.
it('a malformed conflict response cannot invite a second consequential request',async()=>{
 let final=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  const url=String(input)
  if(url.endsWith('/quarantine'))return response({quarantined:[qrow()]})
  if(url.endsWith('-review'))return response(review(qrow(),JSON.parse(String(init?.body)).reason))
  final++;return response({detail:[]},409)
 })
 render(<Quarantine seat={ACTOR}/>);fireEvent.change(await screen.findByLabelText('Why this should not have been destroyed, in your words'),{target:{value:RAW}})
 const open=screen.queryByRole('button',{name:'Review re-admission'})
 if(open){fireEvent.click(open);fireEvent.click(await screen.findByRole('button',{name:'Re-admit this report'}))}
 else{fireEvent.pointerDown(screen.getByRole('button',{name:/Hold to put it back/}));await act(async()=>{await new Promise(ok=>setTimeout(ok,950))})}
 await waitFor(()=>expect(final).toBe(1))
 const oldRetry=screen.queryByRole('button',{name:/Hold to put it back/})
 if(oldRetry){fireEvent.pointerDown(oldRetry);await act(async()=>{await new Promise(ok=>setTimeout(ok,950))})}
 expect(final).toBe(1)
 expect(screen.queryByRole('button',{name:'Re-admit this report'})).toBeNull()
})
it.each([{quarantined:[{...qrow(),claimed_channel:['member_sms']}]},{quarantined:[qrow(),{...qrow(),quarantine_id:qrow().quarantine_id.toUpperCase()}]},{quarantined:[{...qrow(),reporter_ref:'PRIVATE-UNEXPECTED'}]}])('a wrong or duplicate row %# rejects the whole read without an actionable partial list',async body=>{
 vi.spyOn(globalThis,'fetch').mockResolvedValue(response(body));const view=render(<Quarantine seat={ACTOR}/>);await screen.findByText(/the response could not be verified/);expect(view.container.querySelector('.reasonin')).toBeNull();expect(view.container.querySelector('.esccard')).toBeNull();expect(view.container.textContent).not.toContain('PRIVATE-UNEXPECTED')
})
