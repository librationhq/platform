import {act,cleanup,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Dispatch} from './Dispatch'
import {Escalations} from './Escalations'
import {Quarantine} from './Quarantine'
import {deferred,json,SEAT} from './noticeReview.fixtures'
const cases=[['dispatch',Dispatch,{pages:[],assignments:[]}],['contact',Escalations,{escalations:[]}],['quarantine',Quarantine,{quarantined:[]}]] as const
const CALM=/Nothing waits|No one is unreached|destroyed nothing/
afterEach(()=>{cleanup();vi.restoreAllMocks()})
for(const [name,View,empty] of cases){
 it(`${name} current401 revokes before an unread body without borrowing the new parser error`,async()=>{
  const body=deferred<unknown>(),read=vi.fn(()=>body.promise),onUnauthorized=vi.fn()
  const response=new Response('',{status:401});response.json=read
  const fetch=vi.spyOn(globalThis,'fetch').mockResolvedValue(response)
  render(<><input aria-label="Unrelated draft"/><View seat={SEAT} onUnauthorized={onUnauthorized}/></>)
  const outside=screen.getByLabelText('Unrelated draft');outside.focus()
  await waitFor(()=>expect(onUnauthorized).toHaveBeenCalledTimes(1))
  expect(read).not.toHaveBeenCalled();expect(screen.queryByText(CALM)).toBeNull()
  expect(screen.queryByText(/the response could not be verified/)).toBeNull()
  expect(document.activeElement).toBe(outside);expect(screen.queryAllByRole('button')).toHaveLength(0)
  expect(fetch).toHaveBeenCalledTimes(1);expect(fetch.mock.calls[0][1]?.method??'GET').toBe('GET')
 })
 it(`${name} late decode rejection cannot overwrite a replacement session's valid empty read`,async()=>{
  const oldBody=deferred<unknown>(),oldRead=vi.fn(()=>oldBody.promise)
  const first=new Response('{}',{status:200});first.json=oldRead
  const fetch=vi.spyOn(globalThis,'fetch').mockResolvedValueOnce(first).mockResolvedValueOnce(json(empty))
  const unauthorized=vi.fn();const ui=render(<View seat={SEAT} sessionVersion={1} onUnauthorized={unauthorized}/>)
  await waitFor(()=>expect(oldRead).toHaveBeenCalledTimes(1))
  ui.rerender(<View seat={SEAT} sessionVersion={2} onUnauthorized={unauthorized}/>)
  await screen.findByText(CALM)
  await act(async()=>oldBody.reject(new SyntaxError('PRIVATE-DECODER-CONTENT should remain unseen.')))
  expect(screen.getByText(CALM)).toBeTruthy();expect(screen.queryByText(/could not be verified|PRIVATE-DECODER/)).toBeNull()
  expect(unauthorized).not.toHaveBeenCalled();expect(fetch).toHaveBeenCalledTimes(2)
 })
 it(`${name} still presents a declared non-success server reason as a server reason`,async()=>{
  vi.spyOn(globalThis,'fetch').mockResolvedValue(json({detail:'Fictional service policy refusal.'},503))
  const ui=render(<View seat={SEAT}/>)
  expect((await ui.findByRole('status')).textContent).toContain('Fictional service policy refusal.')
  expect(ui.container.textContent).not.toContain('the response could not be verified')
  expect(ui.queryByText(CALM)).toBeNull();expect(ui.queryAllByRole('button')).toHaveLength(0)
 })
 it(`${name} keeps its previous outer-container acceptance with unrelated surplus data`,async()=>{
  vi.spyOn(globalThis,'fetch').mockResolvedValue(json({...empty,unrelated_private:'EXTRA-TOP-LEVEL-CONTENT'}))
  const ui=render(<View seat={SEAT}/>)
  await ui.findByText(CALM);expect(ui.queryByRole('status')).toBeNull()
  expect(ui.container.textContent).not.toContain('EXTRA-TOP-LEVEL-CONTENT')
 })
}
