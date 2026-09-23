import {act,cleanup,render,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Dispatch} from './Dispatch'
import {Escalations} from './Escalations'
import {Quarantine} from './Quarantine'
const SEAT={operator_id:'aaaaaaaa-0000-4000-8000-000000000001',tenant_id:'bbbbbbbb-0000-4000-8000-000000000001',handle:'operator-example',display_name:'Example Operator',seat:'Example campus seat'}
const VIEWS=[['dispatch',Dispatch,{pages:[],assignments:[]}],['escalations',Escalations,{escalations:[]}],['quarantine',Quarantine,{quarantined:[]}]] as const
const json=(body:unknown,status=200)=>new Response(JSON.stringify(body),{status})
function deferred<T>(){let resolve!:(v:T)=>void,reject!:(e:unknown)=>void;const promise=new Promise<T>((a,b)=>{resolve=a;reject=b});return{promise,resolve,reject}}
function delayedDecode(){const gate=deferred<unknown>();const response=json(null);const decode=vi.spyOn(response,'json').mockReturnValue(gate.promise);return{gate,response,decode}}
afterEach(()=>{cleanup();vi.restoreAllMocks()})
for(const[name,View,empty]of VIEWS){
 it(`${name}: deferred decoder error is neutral and preserves deliberately outside focus`,async()=>{
  const d=delayedDecode();const unauthorized=vi.fn();const calls=vi.spyOn(globalThis,'fetch').mockResolvedValue(d.response)
  const ui=render(<div><button>Outside</button><View seat={SEAT} onUnauthorized={unauthorized}/></div>)
  await waitFor(()=>expect(d.decode).toHaveBeenCalledTimes(1));const outside=ui.getByRole('button',{name:'Outside'});outside.focus()
  await act(async()=>d.gate.reject(new SyntaxError('DECODER-FICTIONAL-PRIVATE-BODY')))
  expect((await ui.findByRole('status')).textContent).toContain('the response could not be verified')
  expect(ui.container.textContent).not.toMatch(/DECODER-FICTIONAL|no record|Nothing waits|No one is unreached|destroyed nothing/)
  expect(ui.queryAllByRole('button')).toEqual([outside]);expect(document.activeElement).toBe(outside)
  expect(unauthorized).not.toHaveBeenCalled();expect(calls).toHaveBeenCalledTimes(1)
 })
 it(`${name}: old failed decoding cannot cross an A-B-A identity visit or steal focus`,async()=>{
  const d=delayedDecode();const unauthorized=vi.fn();const calls=vi.spyOn(globalThis,'fetch').mockResolvedValueOnce(d.response).mockImplementation(async()=>json(empty))
  const tree=(handle:string)=><div><button>Outside</button><View seat={{...SEAT,handle}} onUnauthorized={unauthorized}/></div>
  const ui=render(tree(SEAT.handle));await waitFor(()=>expect(d.decode).toHaveBeenCalledTimes(1))
  ui.rerender(tree('second-example'));await ui.findByText(/Nothing waits|No one is unreached|destroyed nothing/)
  ui.rerender(tree(SEAT.handle));await waitFor(()=>expect(calls).toHaveBeenCalledTimes(3));await ui.findByText(/Nothing waits|No one is unreached|destroyed nothing/)
  const outside=ui.getByRole('button',{name:'Outside'});outside.focus()
  await act(async()=>d.gate.reject(new SyntaxError('OLD-VISIT-FICTIONAL-BODY')))
  expect(ui.queryByRole('status')).toBeNull();expect(ui.container.textContent).not.toMatch(/OLD-VISIT|could not be verified/)
  expect(document.activeElement).toBe(outside);expect(unauthorized).not.toHaveBeenCalled();expect(calls).toHaveBeenCalledTimes(3)
 })
 it(`${name}: unmount during decoder wait cannot publish or revoke afterward`,async()=>{
  const d=delayedDecode();const unauthorized=vi.fn();const calls=vi.spyOn(globalThis,'fetch').mockResolvedValue(d.response)
  const ui=render(<div><button>Outside</button><View seat={SEAT} onUnauthorized={unauthorized}/></div>)
  await waitFor(()=>expect(d.decode).toHaveBeenCalledTimes(1));ui.rerender(<div><button>Outside</button></div>);const outside=ui.getByRole('button',{name:'Outside'});outside.focus()
  await act(async()=>d.gate.reject(new SyntaxError('UNMOUNT-FICTIONAL-BODY')))
  expect(ui.queryByRole('status')).toBeNull();expect(ui.container.textContent).toBe('Outside');expect(document.activeElement).toBe(outside)
  expect(unauthorized).not.toHaveBeenCalled();expect(calls).toHaveBeenCalledTimes(1)
 })
 it(`${name}: current401 revokes without waiting for a body or acquiring a generic decoder failure`,async()=>{
  const response=json({detail:'Fictional guard response'},401);const decode=vi.spyOn(response,'json').mockImplementation(()=>new Promise(()=>{}));const unauthorized=vi.fn();const calls=vi.spyOn(globalThis,'fetch').mockResolvedValue(response)
  const ui=render(<View seat={SEAT} onUnauthorized={unauthorized}/>);await waitFor(()=>expect(unauthorized).toHaveBeenCalledTimes(1))
  expect((await ui.findByRole('status')).textContent).not.toContain('the response could not be verified')
  expect(ui.container.textContent).not.toMatch(/Nothing waits|No one is unreached|destroyed nothing/)
  expect(ui.queryAllByRole('button')).toHaveLength(0);expect(decode).not.toHaveBeenCalled();expect(calls).toHaveBeenCalledTimes(1)
 })
 it(`${name}: non-success declared error remains distinct from a successful-body verification error`,async()=>{
  const calls=vi.spyOn(globalThis,'fetch').mockImplementation(async()=>json({detail:'Fictional upstream maintenance.'},503))
  const ui=render(<View seat={SEAT}/>);const status=await ui.findByRole('status')
  expect(status.textContent).toContain('Fictional upstream maintenance.');expect(status.textContent).not.toContain('the response could not be verified')
  expect(ui.queryAllByRole('button')).toHaveLength(0);expect(calls).toHaveBeenCalledTimes(1)
 })
}
