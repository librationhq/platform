*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import os,json
w=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform')
a=Path(Path('/private/tmp/console-door4650-artifact-path.txt').read_text())
c=a/'independent';c.mkdir()
(c/'node_modules').symlink_to(w/'web/node_modules',target_is_directory=True)
(c/'package.json').write_text('{"type":"module"}\n')
(c/'vitest.config.ts').write_text("import { defineConfig } from 'vitest/config'\nimport react from '@vitejs/plugin-react'\nexport default defineConfig({plugins:[react()],resolve:{dedupe:['react','react-dom']},test:{environment:'jsdom',globals:true,include:['door.test.tsx']}})\n")
t='''import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { ConsoleShell, SessionRead } from 'SOURCE/ConsoleShell'
import { Dispatch } from 'SOURCE/Dispatch'
import { Escalations } from 'SOURCE/Escalations'
import { Quarantine } from 'SOURCE/Quarantine'
import { Holds } from 'SOURCE/Holds'
import { Ledger } from 'SOURCE/Ledger'
const A = {operator_id:'fictional-a',tenant_id:'fictional-campus',handle:'fictional-a',display_name:'Example Operator',seat:'Example Campus · Example Operator'}
const cardA='11111111-2222-4333-8444-555555555555',cardB='22222222-2222-4333-8444-555555555555'
const names=['escalations','quarantine','dispatch','holds','ledger'] as const
function json(body:unknown,status=200){return new Response(JSON.stringify(body),{status,headers:{'Content-Type':'application/json'}})}
function body(name:string){return name==='escalations'?{escalations:[]}:name==='quarantine'?{quarantined:[]}:name==='dispatch'?{pages:[],assignments:[]}:name==='holds'?{card_id:cardA,overlay:'none',live_overlays:[],unserved:[],in_flight:[],open_tasks:[],correction_holds:[],rest_holds:[]}:{card_id:cardA,entries:[],chain:{entries:0,breaks:0,first_break:null,at:'2026-01-01T00:00:00Z',checked:[],unchecked:[]}}}
function defer<T>(){let resolve!:(value:T)=>void;let reject!:(err:Error)=>void;const promise=new Promise<T>((a,b)=>{resolve=a;reject=b});return {promise,resolve,reject}}
function view(name:string,who=A){const session={at:'in' as const,who};const child=name==='escalations'?<Escalations seat={who}/>:name==='quarantine'?<Quarantine seat={who}/>:name==='dispatch'?<Dispatch seat={who}/>:name==='holds'?<Holds cardId={cardA} seat={who}/>:<Ledger cardId={cardA} seat={who}/>;return <SessionRead session={session} cardId={name==='holds'||name==='ledger'?cardA:undefined}>{child}</SessionRead>}
afterEach(()=>{cleanup();vi.restoreAllMocks();window.history.replaceState({},'','/')})
it.each(names)('%s: a retired JSON body cannot overwrite current refusal',async name=>{
 const pending=defer<unknown>();const parse=vi.fn(()=>pending.promise)
 const fetcher=vi.spyOn(globalThis,'fetch').mockResolvedValueOnce({ok:true,status:200,json:parse} as unknown as Response).mockResolvedValueOnce(json({detail:'current identity is refused'},403))
 const mounted=render(view(name));await waitFor(()=>expect(parse).toHaveBeenCalledOnce())
 mounted.rerender(view(name,{...A,operator_id:'fictional-b'}));await screen.findByText(/current identity is refused/)
 await act(async()=>pending.resolve(body(name)));expect(mounted.container.textContent).toContain('current identity is refused');expect(fetcher).toHaveBeenCalledTimes(2)
})
it.each(names)('%s: A to B to A does not revive either retired response',async name=>{
 const oldA=defer<Response>(),oldB=defer<Response>()
 const f=vi.spyOn(globalThis,'fetch').mockReturnValueOnce(oldA.promise).mockReturnValueOnce(oldB.promise).mockResolvedValueOnce(json({detail:'newest A refusal'},403))
 const mounted=render(view(name));mounted.rerender(view(name,{...A,handle:'fictional-b'}));mounted.rerender(view(name))
 await screen.findByText(/newest A refusal/);await act(async()=>{oldA.resolve(json(body(name)));oldB.reject(new Error('retired B error'))})
 expect(mounted.container.textContent).toContain('newest A refusal');expect(mounted.container.textContent).not.toContain('retired B error');expect(f).toHaveBeenCalledTimes(3)
})
it('all dispatch draft fields survive equal identity and clear on actual identity change',async()=>{
 const f=vi.spyOn(globalThis,'fetch').mockResolvedValue(json(body('dispatch')))
 const mounted=render(view('dispatch'));await screen.findByLabelText('The seat that takes it')
 const labels=['The card to assign, by its id','The seat that takes it','Minutes allowed to acknowledge'];const values=[cardA,'fictional-next-seat','47']
 const nodes=labels.map(label=>screen.getByLabelText(label) as HTMLInputElement);nodes.forEach((node,i)=>fireEvent.change(node,{target:{value:values[i]}}))
 mounted.rerender(view('dispatch',{...A,display_name:'Example Operator (desk)',seat:'Example Campus · desk'}));nodes.forEach((node,i)=>{expect(screen.getByLabelText(labels[i])).toBe(node);expect(node.value).toBe(values[i])});expect(f).toHaveBeenCalledOnce()
 mounted.rerender(view('dispatch',{...A,tenant_id:'fictional-other-campus'}));expect(screen.queryByLabelText(labels[0])).toBeNull();await screen.findByLabelText(labels[0]);labels.forEach((label,i)=>{const node=screen.getByLabelText(label) as HTMLInputElement;expect(node).not.toBe(nodes[i]);expect(node.value).toBe(i===2?'30':'')});expect(f).toHaveBeenCalledTimes(2)
})
it('actual shell selected-card rerender preserves the seat-wide draft and open posture/queue nodes',async()=>{
 const calls:string[]=[];vi.spyOn(globalThis,'fetch').mockImplementation(input=>{const url=String(input);calls.push(url)
 if(url.endsWith('/whoami'))return Promise.resolve(json(A))
 const leaf=names.find(x=>url.endsWith('/'+x));if(leaf)return Promise.resolve(json(body(leaf)))
 if(url.endsWith('/queue'))return Promise.resolve(json({rows:[],total:0,assist_banner:null,backlog:{waiting:0,waiting_tripwire:0,oldest_enqueued_at:null,waiting_deferred:0}}))
 if(url.endsWith('/notices'))return Promise.resolve(json({card_id:cardA,notices:[]}))
 return Promise.resolve(json({platform_frozen:false,campus_frozen:false,episode:null,last_beat_at:null,beat_age_s:null}))})
 window.history.replaceState({},'',`/console?card=${cardA}`);const mounted=render(<ConsoleShell/>);const draft=await screen.findByLabelText('The seat that takes it') as HTMLInputElement
 await screen.findByText('Nothing is sealed under this card yet.');fireEvent.change(draft,{target:{value:'fictional-draft'}})
 const unchanged=calls.filter(x=>/\\/(queue|send-posture|dispatch|escalations|quarantine)$/.test(x));const storm=mounted.container.querySelector('.storm'),rail=mounted.container.querySelector('.rail')
 window.history.replaceState({},'',`/console?card=${cardB}`);mounted.rerender(<ConsoleShell/>);await waitFor(()=>expect(calls.some(x=>x.includes(cardB)&&x.endsWith('/ledger'))).toBe(true))
 expect(screen.getByLabelText('The seat that takes it')).toBe(draft);expect(draft.value).toBe('fictional-draft');expect(mounted.container.querySelector('.storm')).toBe(storm);expect(mounted.container.querySelector('.rail')).toBe(rail)
 expect(calls.filter(x=>/\\/(queue|send-posture|dispatch|escalations|quarantine)$/.test(x))).toEqual(unchanged);expect(calls.filter(x=>x.includes('/freeze')||x.includes('/stamp'))).toEqual([])
})
'''
(c/'door.test.tsx').write_text(t.replace('SOURCE',str(w/'web/src/console')))
print(c)
