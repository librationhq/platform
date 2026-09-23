import {afterEach,expect,it,vi} from 'vitest'
import {act,cleanup,fireEvent,render,waitFor} from '@testing-library/react'
import {mount,open,finalCalls,response,deferred,SEAT as DISPATCH_SEAT} from './reviewer-Dispatch-fixture'
import {withAct,posts,esc,SEAT as CONTACT_SEAT,TASK,COMMITMENT} from './reviewer-Escalations-fixture'
import {Escalations} from './Escalations'
import {isActionRefusal} from './actionResponse'
const issue={loc:['body','reason'],msg:'Required fictional field',type:'missing'}
const flush=()=>act(async()=>{await Promise.resolve();await Promise.resolve()})
afterEach(()=>{cleanup();vi.restoreAllMocks()})
it.each([[409,{detail:[issue]}],[422,{detail:[issue,{...issue,msg:' \u200b\u200d '}]}]])('Dispatch preserves unknown status=%s with deceptive array',async(status,body)=>{
 const ui=await mount({final:async()=>response(body,status as number)})
 fireEvent.click(await open(ui,'page_ack'));await ui.findByText(/The action result could not be verified/)
 fireEvent.click(ui.getByRole('button',{name:'Back to edit'}))
 const opener=ui.getByRole('button',{name:'Review page acknowledgment'}) as HTMLButtonElement
 expect(opener.disabled).toBe(true);fireEvent.click(opener);await flush();expect(finalCalls(ui.fetch)).toHaveLength(1)
 console.log('Reviewer Dispatch unknown retained:',status,finalCalls(ui.fetch).length)
})
it.each([[403,{detail:'A valid-shaped but undeclared contact refusal.'}],[409,{detail:[issue]}],[422,{detail:[issue,{...issue,loc:['body',true]}]}]])('Contact keeps its narrower boundary at status=%s',async(status,body)=>{
 const ui=await withAct(CONTACT_SEAT,[body,status as number])
 fireEvent.change(ui.getByLabelText('How you reached them, in your words'),{target:{value:'Fictional contact description.'}})
 fireEvent.click(ui.getByRole('button',{name:'Review contact claim'}));fireEvent.click(await ui.findByRole('button',{name:'Close this contact task'}))
 await ui.findByText(/The close request’s outcome is unknown/)
 fireEvent.click(ui.getByRole('button',{name:'Cancel review'}))
 const opener=ui.queryByRole('button',{name:'Review contact claim'}) as HTMLButtonElement|null
 expect(!opener||opener.disabled).toBe(true);if(opener)fireEvent.click(opener);await flush();expect(posts(ui.calls)).toHaveLength(1)
 console.log('Reviewer Contact unknown retained:',status,posts(ui.calls).length)
})
it('proper nested validation metadata stays private while both adapters preserve fresh-review recovery',async()=>{
 const body={detail:[{loc:['body','items',0,'reason'],msg:'Fictional field required',type:'missing',input:{text:'PRIVATE INPUT NOT FOR UI'},ctx:{limit:2},url:'https://example.edu/fictional-validation'}]}
 expect(isActionRefusal(422,body)).toBe(true)
 const d=await mount({final:async()=>response(body,422)})
 fireEvent.click(await open(d,'page_ack'));await d.findByText(/This attempt was refused\./)
 expect(d.container.textContent).not.toContain('PRIVATE INPUT NOT FOR UI')
 fireEvent.click(d.getByRole('button',{name:'Back to edit'}));await open(d,'page_ack');expect(finalCalls(d.fetch)).toHaveLength(1)
 cleanup();vi.restoreAllMocks()
 const c=await withAct(CONTACT_SEAT,[body,422])
 fireEvent.change(c.getByLabelText('How you reached them, in your words'),{target:{value:'Fictional contact description.'}})
 fireEvent.click(c.getByRole('button',{name:'Review contact claim'}));fireEvent.click(await c.findByRole('button',{name:'Close this contact task'}))
 await c.findByText('the close was refused (422)');expect(c.container.textContent).not.toContain('PRIVATE INPUT NOT FOR UI')
 fireEvent.click(c.getByRole('button',{name:'Back to edit'}));fireEvent.click(c.getByRole('button',{name:'Review contact claim'}))
 await c.findByRole('button',{name:'Close this contact task'});expect(posts(c.calls)).toHaveLength(1)
})
it('Contact current401 redacts before delayed valid-shaped body and never refocuses after recovery begins',async()=>{
 const body=deferred<unknown>(),task=esc({member_ref:'reviewer-fictional-member'});let finalCount=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  if(!init?.method)return response({escalations:[task]})
  if(String(input).endsWith('/resolve-review'))return response({task,actor:CONTACT_SEAT,reason:JSON.parse(String(init.body)).reason,commitment:COMMITMENT})
  finalCount++;return {status:401,ok:false,json:()=>body.promise} as Response
 })
 const ui=render(<><input aria-label="Reviewer recovery"/><Escalations seat={CONTACT_SEAT}/></>)
 fireEvent.change(await ui.findByLabelText('How you reached them, in your words'),{target:{value:'PRIVATE CONTACT DRAFT'}})
 fireEvent.click(ui.getByRole('button',{name:'Review contact claim'}));fireEvent.click(await ui.findByRole('button',{name:'Close this contact task'}))
 await ui.findByText(/no operator is signed in/);expect(ui.container.textContent).not.toContain('reviewer-fictional-member')
 expect(ui.container.textContent).not.toContain('PRIVATE CONTACT DRAFT');expect(ui.queryAllByRole('button')).toHaveLength(0)
 const recovery=ui.getByLabelText('Reviewer recovery');recovery.focus()
 body.resolve({detail:[issue]});await flush()
 expect(document.activeElement).toBe(recovery);expect(ui.queryAllByRole('button')).toHaveLength(0);expect(finalCount).toBe(1)
})
it('same structural 403 is admitted by Dispatch but not Contact',async()=>{
 expect(isActionRefusal(403,{detail:'A declared forbidden act.'})).toBe(true)
 const d=await mount({final:async()=>response({detail:'A declared forbidden act.'},403)})
 fireEvent.click(await open(d,'page_ack'));await d.findByText(/This attempt was refused\. A declared forbidden act\./)
 fireEvent.click(d.getByRole('button',{name:'Back to edit'}));expect((d.getByRole('button',{name:'Review page acknowledgment'}) as HTMLButtonElement).disabled).toBe(false)
 expect(finalCalls(d.fetch)).toHaveLength(1)
})
