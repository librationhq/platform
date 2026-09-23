import { afterEach, expect, it, vi } from 'vitest'
import { act, cleanup, fireEvent, render, waitFor } from '@testing-library/react'
import { CaseRoom, HOLD_MS } from '/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/web/src/console/CaseRoom'
afterEach(()=>{cleanup();vi.restoreAllMocks()})
const seat={handle:'ops-lead',display_name:'Operations lead'}
const notice={notice_id:'notice-one',state:'draft',owner_ref:seat.handle,urgency:'urgent',harm_correction:false,expiry:null,approval:null,recipient_count:7,deliveries:[],confession:null,words:{source:'notice_columns',body:'Old public words.',instruction:null,refusal:null}}
const review={format:'notice-approval-review/v1',notice_id:notice.notice_id,approver_ref:seat.handle,state:'draft',owner_ref:seat.handle,urgency:'urgent',harm_correction:false,expiry:null,commitment:'a'.repeat(64),artifact:{rendered_body:'Reviewed access guidance.',instruction:null,recipient_count:7,criteria_version:'test/v1',criteria_trace:[],sample:[],sample_suppressed:'below_k',k_threshold:5}}
const json=(v:unknown)=>new Response(JSON.stringify(v),{headers:{'Content-Type':'application/json'}})
for (const change of ['operator','card'] as const) {
 it(`cancels an armed sign when the ${change} changes`,async()=>{
   const posts:RequestInit[]=[]
   let reviewCalls=0
   vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
     const url=String(input)
     if(url.endsWith('/approval-review')){reviewCalls++; if(reviewCalls===1)return json(review);return new Promise<Response>(()=>{})}
     if(url.endsWith('/approve')){posts.push(init!);return json({})}
     if(url.includes('/card-two/')) return json({card_id:'card-two',notices:[]})
     return json({card_id:'card-one',notices:[notice]})
   })
   const view=render(<CaseRoom cardId="card-one" seat={seat}/>)
   await waitFor(()=>expect(view.container.querySelector('.draftwell')?.textContent).toContain('Reviewed access guidance.'))
   const panel=view.container.querySelector('.theact:not(.refuseact)')!
   fireEvent.change(panel.querySelector('input')!,{target:{value:'I reviewed this.'}})
   fireEvent.pointerDown(panel.querySelector('button')!)
   expect(panel.querySelector('button')!.className).toContain('holding')
   view.rerender(<CaseRoom cardId={change==='card'?'card-two':'card-one'} seat={change==='operator'?{handle:'another-operator',display_name:'Another operator'}:seat}/>)
   await act(async()=>{await new Promise(resolve=>setTimeout(resolve,HOLD_MS+100))})
   expect(posts).toHaveLength(0)
   expect(view.container.querySelector('.theact:not(.refuseact) .holding')).toBeNull()
 })
}
