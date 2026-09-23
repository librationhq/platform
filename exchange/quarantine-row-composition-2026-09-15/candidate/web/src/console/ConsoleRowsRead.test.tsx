import {Component} from 'react'
import type {ReactNode} from 'react'
import {cleanup, render, waitFor, within} from '@testing-library/react'
import {afterEach, describe, expect, it, vi} from 'vitest'
import {Dispatch} from './Dispatch'
import {Escalations} from './Escalations'

const seat={operator_id:'aaaaaaaa-0000-4000-8000-000000000001',tenant_id:'bbbbbbbb-0000-4000-8000-000000000001',handle:'fictional-operator',display_name:'Fictional Operator',seat:'Example Campus · Fictional Operator'}
const page={page_id:'cccccccc-0000-4000-8000-000000000001',subject_kind:'escalation_task',subject_id:'dddddddd-0000-4000-8000-000000000001',card_id:null,contact_ref:'fictional-oncall',channel:'seam',sent_at:'2026-09-15T09:00:00.123456Z',ack_deadline:'2026-09-15T10:00:00+00:00',stale_sealed_at:null}
const assignment={assignment_id:'eeeeeeee-0000-4000-8000-000000000001',card_id:'ffffffff-0000-4000-8000-000000000001',assignee_ref:'fictional-assignee',assigned_at:'2026-09-15T09:00:00.000001Z',ack_deadline:'2026-09-15T10:00:00Z'}
const task={task_id:'aaaaaaaa-0000-4000-8000-000000000099',notice_id:'bbbbbbbb-0000-4000-8000-000000000099',member_ref:'fictional-member-visible',reason:'unreached_timeout',high_need:false,opened_at:'2026-09-15T09:00:00.123456Z',notice_owner_ref:null,notice_urgency:null,notice_harm_correction:null,notice_state:null}
class Boundary extends Component<{children:ReactNode},{failed:boolean}>{
  state={failed:false}
  static getDerivedStateFromError(){return {failed:true}}
  render(){return this.state.failed?<p>Fixture captured render failure.</p>:this.props.children}
}
const dispatch=(p:unknown=page,a:unknown=assignment)=>({pages:[p],assignments:[a]})
const escalation=(t:unknown=task)=>({escalations:[t]})
const variants:[string,'dispatch'|'escalations',unknown][]=[
  ['page object-valued channel','dispatch',dispatch({...page,channel:{secret:'PRIVATE-ROW-BODY'}})],
  ['assignment array-valued card','dispatch',dispatch(page,{...assignment,card_id:[assignment.card_id]})],
  ['missing nullable page key','dispatch',dispatch(Object.fromEntries(Object.entries(page).filter(([k])=>k!=='stale_sealed_at')))],
  ['case-equivalent duplicate pages','dispatch',{pages:[page,{...page,page_id:page.page_id.toUpperCase()}],assignments:[assignment]}],
  ['case-equivalent duplicate assignments','dispatch',{pages:[page],assignments:[assignment,{...assignment,assignment_id:assignment.assignment_id.toUpperCase()}]}],
  ['unexpected empty-wrapper property','dispatch',{pages:[],assignments:[],private:'PRIVATE-ROW-BODY'}],
  ['valid page plus poisoned assignment','dispatch',{pages:[page],assignments:[assignment,null]}],
  ['string-valued high need','escalations',escalation({...task,high_need:'false'})],
  ['missing member reference','escalations',escalation(Object.fromEntries(Object.entries(task).filter(([k])=>k!=='member_ref')))],
  ['object-valued machine reason','escalations',escalation({...task,reason:{secret:'PRIVATE-ROW-BODY'}})],
  ['unexpected row property','escalations',escalation({...task,report_text:'PRIVATE-ROW-BODY'})],
  ['case-equivalent duplicate tasks','escalations',{escalations:[task,{...task,task_id:task.task_id.toUpperCase()}]}],
  ['impossible Gregorian date','escalations',escalation({...task,opened_at:'2026-02-30T12:00:00Z'})],
  ['valid task plus poisoned row','escalations',{escalations:[task,null]}],
]
afterEach(()=>{cleanup();vi.restoreAllMocks()})
describe('whole read refusal for malformed rows',()=>{
  it.each(variants)('%s',async(_name,lane,body)=>{
    const fetch=vi.spyOn(globalThis,'fetch').mockResolvedValue(new Response(JSON.stringify(body)))
    const ui=render(<Boundary><input aria-label="outside" defaultValue="fictional draft"/>{lane==='dispatch'?<Dispatch seat={seat}/>:<Escalations seat={seat}/>}</Boundary>)
    const outside=ui.getByRole('textbox',{name:'outside'});outside.focus()
    await waitFor(()=>expect(ui.queryByRole('status')?.textContent).toContain('the response could not be verified'),{timeout:350})
    const region=ui.getByRole('region',{name:lane==='dispatch'?'Dispatch — pages and assignments':'Unreached — the last inch'})
    expect(within(region).queryAllByRole('button')).toHaveLength(0)
    expect(region.textContent).not.toMatch(/fictional-member-visible|fictional-oncall|PRIVATE-|No one is unreached|Nothing waits|no record/)
    expect(ui.queryByText('Fixture captured render failure.')).toBeNull()
    expect(document.activeElement).toBe(outside)
    expect(fetch).toHaveBeenCalledTimes(1)
    expect(fetch.mock.calls[0][1]?.method).toBeUndefined()
  })
  it.each(['dispatch','escalations'] as const)('%s preserves a valid populated read with nullable context',async lane=>{
    vi.spyOn(globalThis,'fetch').mockResolvedValue(new Response(JSON.stringify(lane==='dispatch'?dispatch():escalation())))
    const ui=render(lane==='dispatch'?<Dispatch seat={seat}/>:<Escalations seat={seat}/>)
    await ui.findByText(lane==='dispatch'?'fictional-oncall':'fictional-member-visible')
    expect(ui.queryByText(/the response could not be verified/)).toBeNull()
    expect(ui.getAllByRole('button').length).toBeGreaterThan(0)
  })
})
