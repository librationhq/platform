import {useEffect,useState} from 'react'
import {createRoot} from 'react-dom/client'
import {Dispatch} from './snapshot/Dispatch'
import './snapshot/console-tokens.css'
import './snapshot/console-shell.css'

const PAGE='cccccccc-0000-4000-8000-000000000001'
const actor={operator_id:'aaaaaaaa-0000-4000-8000-000000000001',tenant_id:'bbbbbbbb-0000-4000-8000-000000000001',handle:'dean-rivera',display_name:'Dean Rivera',seat:'Example Campus · Dean Rivera'}
const page={page_id:PAGE,subject_kind:'escalation_task',subject_id:'ffffffff-0000-4000-8000-000000000001',card_id:'eeeeeeee-0000-4000-8000-000000000001',contact_ref:'oncall-night',channel:'seam',sent_at:'2026-09-14T09:00:00+05:30',ack_deadline:'2026-09-14T10:00:00+05:30',stale_sealed_at:null}
const calls:{url:string,body:unknown}[]=[]
let pending:{resolve:(value:Response)=>void,reject:(reason:Error)=>void}|null=null
const response=(body:unknown,status=200)=>new Response(JSON.stringify(body),{status,headers:{'Content-Type':'application/json'}})
const update=()=>window.dispatchEvent(new Event('fixture-change'))
window.fetch=async (input,init)=>{
  const url=String(input)
  if(url==='/api/console/dispatch'&&!init?.method)return response({pages:[page],assignments:[]})
  const final=`/api/console/pages/${PAGE}/acknowledge`
  const body=JSON.parse(String(init?.body));calls.push({url,body});update()
  if(url===`${final}-review`)return response({act:'page_ack',actor,proposal:body,commitment:'a'.repeat(64),target:{page:{...page,acked_at:null,acked_by:null},card:null,assignment:null,assignee:null,resolve_after:null}})
  if(url===final)return new Promise<Response>((resolve,reject)=>{pending={resolve,reject};update()})
  throw new Error('Unexpected fictional route')
}
function Fixture(){
  const [version,setVersion]=useState(0),[,refresh]=useState(0)
  useEffect(()=>{const changed=()=>refresh(n=>n+1);window.addEventListener('fixture-change',changed);return()=>window.removeEventListener('fixture-change',changed)},[])
  function finish(kind:'refuse'|'unknown'){
    const request=pending;pending=null
    if(kind==='refuse')request?.resolve(response({detail:'The fictional reviewed record changed.'},409))
    else request?.reject(new Error('Fictional lost response'))
    update()
  }
  function reset(){if(pending)return;calls.length=0;setVersion(n=>n+1)}
  return <>
    <aside style={{padding:12,background:'#fff',color:'#111'}}>
      <h1>Fictional transport controls</h1>
      <p>Browser presentation check only. These responses and this identity are simulated; no backend act occurs.</p>
      <button disabled={!pending} onClick={()=>finish('refuse')}>Return fictional refusal</button>
      <button disabled={!pending} onClick={()=>finish('unknown')}>Lose fictional response</button>
      <button disabled={!!pending} onClick={reset}>Reset fictional view</button>
      <label>Independent draft <input /></label>
      <pre id="calls" style={{whiteSpace:'pre-wrap',overflowWrap:'anywhere'}}>{JSON.stringify(calls,null,2)}</pre>
    </aside>
    <main className="console"><Dispatch key={version} seat={actor}/></main>
  </>
}
createRoot(document.getElementById('root')!).render(<Fixture/> )
