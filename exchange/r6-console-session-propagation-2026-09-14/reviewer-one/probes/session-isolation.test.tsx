import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Dispatch} from '../candidate/web/src/console/Dispatch'
import {Escalations} from '../candidate/web/src/console/Escalations'
import {Quarantine} from '../candidate/web/src/console/Quarantine'
import {Holds} from '../candidate/web/src/console/Holds'
import {Ledger} from '../candidate/web/src/console/Ledger'
import {ACTOR,deferred,response} from '../candidate/web/src/console/freezeFixtures'

const CARD='00000000-0000-4000-8000-000000000041',OTHER='00000000-0000-4000-8000-000000000042'
const marker='Fictional current guarded row'
const complete={
 Dispatch:{pages:[{page_id:OTHER,subject_kind:'escalation_task',subject_id:CARD,card_id:CARD,contact_ref:marker,channel:'sms',sent_at:'2026-09-14T12:00:00Z',ack_deadline:'2026-09-14T12:10:00Z',stale_sealed_at:null}],assignments:[]},
 Escalations:{escalations:[{task_id:OTHER,notice_id:CARD,member_ref:marker,reason:'unreached_timeout',high_need:false,opened_at:'2026-09-14T12:00:00Z',notice_owner_ref:'fictional-owner',notice_urgency:'urgent',notice_harm_correction:false,notice_state:'notice_active'}]},
 Quarantine:{quarantined:[{quarantine_id:OTHER,reason:marker,quarantined_at:'2026-09-14T12:00:00Z',source:'worker',readmittable:true,claimed_channel:null,claimed_tier:null,claimed_lane:null}]},
 Holds:{card_id:CARD,overlay:'none',live_overlays:[],unserved:[],in_flight:[],open_tasks:[{task_id:OTHER,kind:marker,opened_at:'2026-09-14T12:00:00Z'}]},
 Ledger:{card_id:CARD,entries:[{event_id:OTHER,seq:1,literal:'report_received',actor_type:'human',actor_ref:marker,recorded_at:'2026-09-14T12:00:00Z'}],chain:{entries:1,breaks:0,first_break:null,at:'2026-09-14T12:00:00Z',checked:[],unchecked:[]}},
}
const readers={Dispatch,Escalations,Quarantine,Holds,Ledger}
afterEach(()=>{cleanup();vi.restoreAllMocks()})

it.each(Object.entries(readers))('%s ignores an old HTTP200 body that finishes after same-actor session replacement',async(name,Component)=>{
 const body=deferred<unknown>();let reads=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async()=>++reads===1?{status:200,ok:true,json:()=>body.promise} as Response:response(complete[name as keyof typeof complete]))
 const revoked=vi.fn(),view=render(<><input aria-label="Outside draft"/><Component cardId={CARD} seat={ACTOR} sessionVersion={1} onUnauthorized={revoked}/></>)
 await act(async()=>{})
 view.rerender(<><input aria-label="Outside draft"/><Component cardId={CARD} seat={ACTOR} sessionVersion={2} onUnauthorized={revoked}/></>)
 await screen.findByText(marker);const outside=screen.getByLabelText('Outside draft');outside.focus();fireEvent.change(outside,{target:{value:'Keep current fictional draft'}})
 await act(async()=>body.resolve(null))
 expect(screen.getByText(marker)).toBeTruthy();expect(revoked).not.toHaveBeenCalled();expect(document.activeElement).toBe(outside);expect(reads).toBe(2)
 expect(screen.queryByText(/the read answered with no record/)).toBeNull()
})

it.each(Object.entries(readers))('%s treats an HTTP403 raw refusal as a read failure, not fresh global401 evidence',async(_name,Component)=>{
 const revoked=vi.fn();vi.spyOn(globalThis,'fetch').mockResolvedValue(new Response('upstream unavailable',{status:403}))
 const view=render(<Component cardId={CARD} seat={ACTOR} sessionVersion={1} onUnauthorized={revoked}/>)
 await waitFor(()=>expect(view.container.textContent).toContain('403'))
 expect(revoked).not.toHaveBeenCalled();expect(view.container.textContent).not.toContain(marker)
})

it.each([['Holds',Holds],['Ledger',Ledger]] as const)('%s hides former card rows and rejects a late old-card JSON body',async(name,Component)=>{
 const body=deferred<unknown>();let reads=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async()=>++reads===1?{status:200,ok:true,json:()=>body.promise} as Response:response({...complete[name],card_id:OTHER}))
 const revoked=vi.fn(),view=render(<Component cardId={CARD} seat={ACTOR} onUnauthorized={revoked}/>);await act(async()=>{})
 view.rerender(<Component cardId={OTHER} seat={ACTOR} onUnauthorized={revoked}/>);await screen.findByText(marker)
 await act(async()=>body.resolve({...complete[name],card_id:CARD,entries:[],open_tasks:[]}))
 expect(screen.getByText(marker)).toBeTruthy();expect(revoked).not.toHaveBeenCalled();expect(reads).toBe(2)
})

it.each([['Holds',Holds],['Ledger',Ledger]] as const)('diagnostic: %s still displays a structurally valid wrong-card current HTTP200 response',async(name,Component)=>{
 const fetcher=vi.spyOn(globalThis,'fetch').mockResolvedValue(response({...complete[name],card_id:OTHER}))
 render(<Component cardId={CARD} seat={ACTOR}/>);await screen.findByText(marker)
 expect(String(fetcher.mock.calls[0][0])).toContain(CARD)
 expect(screen.getByText(marker)).toBeTruthy()
 // This is a measured limitation, not an acceptance assertion: the row is
 // from OTHER despite the requested CARD. No action is activated here.
})
