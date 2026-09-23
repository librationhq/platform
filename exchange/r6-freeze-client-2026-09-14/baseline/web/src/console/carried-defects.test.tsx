import {cleanup,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {ConsoleShell} from './ConsoleShell'
vi.mock('./CaseRoom',()=>({CaseRoom:()=>null}))
vi.mock('./Dispatch',()=>({Dispatch:()=>null}))
vi.mock('./Escalations',()=>({Escalations:()=>null}))
vi.mock('./Holds',()=>({Holds:()=>null}))
vi.mock('./Ledger',()=>({Ledger:()=>null}))
vi.mock('./Quarantine',()=>({Quarantine:()=>null}))
vi.mock('./Storm',()=>({Storm:()=>null}))
const actor={operator_id:'00000000-0000-4000-8000-000000000001',tenant_id:'00000000-0000-4000-8000-000000000002',handle:'ops-fiction',display_name:'Fiction Operator',seat:'Example Campus · Fiction Operator'}
const posture={sends_open:true,frozen_globally:false,frozen_for_campus:false,thrown_by:null,reason:null,at:null,scope:null,last_beat_at:null,attribution_source:null}
const reply=(body:unknown)=>new Response(JSON.stringify(body),{status:200})
afterEach(()=>{cleanup();vi.restoreAllMocks()})
it('a malformed successful whoami must not seat an acting person',async()=>{
 vi.spyOn(globalThis,'fetch').mockImplementation(async input=>reply(String(input).includes('whoami')?{...actor,operator_id:null}:posture))
 render(<ConsoleShell/>);await screen.findByText(actor.seat)
 expect(document.querySelector('.mast .meta')?.textContent).not.toBe(actor.seat)
})
it('contradictory successful posture must not advertise sends open',async()=>{
 vi.spyOn(globalThis,'fetch').mockImplementation(async input=>reply(String(input).includes('whoami')?actor:{...posture,frozen_globally:true}))
 render(<ConsoleShell/>);await waitFor(()=>expect(screen.getByText('Sends')).toBeTruthy())
 expect(screen.getByText('Sends').closest('.kv')?.textContent).not.toContain('open')
})
