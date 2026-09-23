import {act,cleanup,fireEvent,render,waitFor} from '@testing-library/react'
import {afterEach,describe,expect,it,vi} from 'vitest'
import {Dispatch} from './Dispatch'
import {Escalations} from './Escalations'
import {isActionRefusal} from './actionResponse'

const actor={operator_id:'aaaaaaaa-0000-4000-8000-000000000001',tenant_id:'bbbbbbbb-0000-4000-8000-000000000001',handle:'reviewer-one',display_name:'Fictional Reviewer',seat:'Example Campus · Fictional Reviewer'}
const page={page_id:'cccccccc-0000-4000-8000-000000000001',subject_kind:'escalation_task',subject_id:'dddddddd-0000-4000-8000-000000000001',card_id:null,contact_ref:'fictional-contact-private',channel:'seam',sent_at:'2026-09-14T09:00:00.123456+05:30',ack_deadline:'2026-09-14T10:00:00+05:30',stale_sealed_at:null}
const task={task_id:'dddddddd-0000-4000-8000-000000000001',notice_id:'eeeeeeee-0000-4000-8000-000000000001',member_ref:'fictional-member-private',reason:'unreached_timeout',high_need:false,opened_at:'2026-09-14T09:00:00.123456+05:30',notice_owner_ref:'ops-lead',notice_urgency:'urgent',notice_harm_correction:false,notice_state:'notice_active'}
const token='a'.repeat(64)
const validIssue={loc:['body','reason'],msg:'Value error',type:'value_error',input:'PRIVATE VALIDATION INPUT'}
type Surface='dispatch'|'contact'
const opening=(s:Surface)=>s==='dispatch'?'Review page acknowledgment':'Review contact claim'
const confirming=(s:Surface)=>s==='dispatch'?'Acknowledge this page':'Close this contact task'
const unknownText=(s:Surface)=>s==='dispatch'?'The action result could not be verified.':'The close request’s outcome is unknown.'
const reply=(body:unknown,status=200)=>new Response(JSON.stringify(body),{status,headers:{'Content-Type':'application/json'}})
function deferred<T>() {let resolve!:(v:T)=>void,reject!:(e:unknown)=>void;const promise=new Promise<T>((a,b)=>{resolve=a;reject=b});return {promise,resolve,reject}}

async function mount(s:Surface,status:number,body:unknown,bodyWait?:ReturnType<typeof deferred<unknown>>) {
  let currentActor=actor
  const calls:Array<{url:string;init?:RequestInit}>=[]
  const spy=vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
    const url=String(input);calls.push({url,init})
    if(!init?.method)return reply(s==='dispatch'?{pages:[page],assignments:[]}:{escalations:[task]})
    if(url.endsWith('-review')){
      const proposal=JSON.parse(String(init.body)) as {reason?:string}
      return reply(s==='dispatch'?{act:'page_ack',actor:currentActor,proposal:{},commitment:token,target:{page:{...page,acked_at:null,acked_by:null},card:null,assignment:null,assignee:null,resolve_after:null}}:{task,actor:currentActor,reason:proposal.reason,commitment:token})
    }
    return bodyWait?{status,ok:status>=200&&status<300,json:()=>bodyWait.promise} as Response:reply(body,status)
  })
  const component=()=>s==='dispatch'?<Dispatch seat={currentActor}/>:<Escalations seat={currentActor}/>
  const ui=render(component());await ui.findByRole('button',{name:opening(s)})
  const finals=()=>calls.filter(c=>c.init?.method==='POST'&&!c.url.endsWith('-review'))
  const prepare=async()=>{
    if(s==='contact')fireEvent.change(ui.getByLabelText('How you reached them, in your words'),{target:{value:'Fictional contact account.'}})
    fireEvent.click(ui.getByRole('button',{name:opening(s)}))
    return ui.findByRole('button',{name:confirming(s)})
  }
  const identity=async(other:boolean)=>{
    currentActor=other?{...actor,operator_id:'aaaaaaaa-0000-4000-8000-000000000002',handle:'other-reviewer',display_name:'Other Fictional Reviewer',seat:'Example Campus · Other Fictional Reviewer'}:actor
    ui.rerender(component());await act(async()=>{await Promise.resolve();await Promise.resolve()})
  }
  return {...ui,finals,prepare,identity,spy}
}
afterEach(()=>{cleanup();vi.restoreAllMocks()})

describe('independent helper envelope boundary',()=>{
  it.each([Number.MAX_SAFE_INTEGER+1,NaN,Infinity,-Infinity,-1,.5,null,true,{},[]])('rejects invalid path segment %j',segment=>{
    expect(isActionRefusal(422,{detail:[{...validIssue,loc:['body',segment]}]})).toBe(false)
  })
  it.each(['\u2060','\uFEFF','\u2028\u2029','\u00a0\u2007'])('invisible string detail %j is unknown',detail=>{
    expect(isActionRefusal(409,{detail})).toBe(false)
    expect(isActionRefusal(422,{detail:[{...validIssue,msg:detail}]})).toBe(false)
  })
  it('reads but never mutates nested optional validation metadata',()=>{
    const body=Object.freeze({detail:Object.freeze([Object.freeze({...validIssue,loc:Object.freeze(['body',0]),ctx:Object.freeze({private:'DO NOT DISPLAY'})})])})
    expect(isActionRefusal(422,body)).toBe(true)
    expect(body.detail[0].ctx.private).toBe('DO NOT DISPLAY')
  })
})

describe.each(['dispatch','contact'] as Surface[])('independent %s final outcomes',s=>{
  it.each([
    ['wrong-status issues',409,{detail:[validIssue]}],
    ['mixed issues',422,{detail:[validIssue,{loc:['body'],msg:'ok',type:''}]}],
    ['invalid numeric path',422,{detail:[{...validIssue,loc:['body',9007199254740992]}]}],
    ['invisible string',422,{detail:'\u2060\u200b'}],
    ['undeclared status',400,{detail:'Fictional visible refusal.'}],
  ] as const)('%s remains unknown and blocked through dismissal and identity return',async(_name,status,body)=>{
    const ui=await mount(s,status,body)
    fireEvent.click(await ui.prepare())
    await waitFor(()=>expect(ui.container.textContent).toContain(unknownText(s)))
    expect(ui.container.textContent).not.toContain('PRIVATE VALIDATION INPUT')
    fireEvent.click(ui.getByRole('button',{name:'Back to edit'}))
    const old=ui.queryByRole('button',{name:opening(s)}) as HTMLButtonElement|null
    expect(old===null||old.disabled).toBe(true)
    if(old)fireEvent.click(old)
    await ui.identity(true);await ui.identity(false)
    await waitFor(()=>expect(ui.container.textContent).toContain(s==='dispatch'?'earlier attempt':'unknown'))
    const returned=ui.queryByRole('button',{name:opening(s)}) as HTMLButtonElement|null
    expect(returned===null||returned.disabled).toBe(true)
    if(returned)fireEvent.click(returned)
    expect(ui.finals()).toHaveLength(1)
  })
  it('uses its own 403 allowlist despite shared visible refusal',async()=>{
    const ui=await mount(s,403,{detail:'Fictional access refusal.'})
    fireEvent.click(await ui.prepare())
    await waitFor(()=>expect(ui.container.textContent).toContain(s==='dispatch'?'This attempt was refused.':unknownText(s)))
    fireEvent.click(ui.getByRole('button',{name:'Back to edit'}))
    const opener=ui.queryByRole('button',{name:opening(s)}) as HTMLButtonElement|null
    if(s==='dispatch'){
      expect(opener?.disabled).toBe(false)
      fireEvent.click(await ui.prepare());await waitFor(()=>expect(ui.finals()).toHaveLength(2))
    }else{
      expect(opener===null||opener.disabled).toBe(true);expect(ui.finals()).toHaveLength(1)
      expect(ui.container.textContent).not.toContain('Fictional access refusal.')
    }
  })
  it('valid 422 is a refusal and a second act requires a second review',async()=>{
    const ui=await mount(s,422,{detail:[validIssue]})
    fireEvent.click(await ui.prepare())
    await waitFor(()=>expect(ui.container.textContent).toContain(s==='dispatch'?'This attempt was refused.':'the close was refused (422)'))
    expect(ui.container.textContent).not.toContain('PRIVATE VALIDATION INPUT')
    fireEvent.click(ui.getByRole('button',{name:'Cancel review'}))
    expect(ui.finals()).toHaveLength(1)
    fireEvent.click(await ui.prepare());await waitFor(()=>expect(ui.finals()).toHaveLength(2))
    expect(ui.spy.mock.calls.filter(([url])=>String(url).endsWith('-review'))).toHaveLength(2)
  })
  it('401 redacts before its body rejects; detached final cannot send again',async()=>{
    const wait=deferred<unknown>();const ui=await mount(s,401,null,wait)
    const final=await ui.prepare();fireEvent.click(final)
    await ui.findByText(/no operator is signed in/)
    expect(ui.queryAllByRole('button')).toHaveLength(0)
    expect(ui.container.textContent).not.toContain('fictional-contact-private')
    expect(ui.container.textContent).not.toContain('fictional-member-private')
    expect(final.isConnected).toBe(false);fireEvent.click(final)
    await act(async()=>wait.reject(new Error('fictional unreadable 401 body')))
    expect(ui.queryAllByRole('button')).toHaveLength(0);expect(ui.finals()).toHaveLength(1)
  })
})
