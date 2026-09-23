import {act, cleanup, fireEvent, render, screen, waitFor} from '@testing-library/react'
import {afterEach, expect, it, vi} from 'vitest'
import {ConsoleShell} from './ConsoleShell'
import {ACTOR, deferred, posture, response} from './freezeFixtures'
const CARD='00000000-0000-4000-8000-000000000041'
afterEach(()=>{cleanup();vi.restoreAllMocks();window.history.replaceState({},'', '/')})
it('current Dispatch review401 revokes Shell and guarded siblings before its body parses',async()=>{
 const body=deferred<unknown>();const json=vi.fn(()=>body.promise)
 const fetch=vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  const url=String(input)
  if(url.endsWith('/whoami'))return response(ACTOR)
  if(url.endsWith('/send-posture'))return response(posture())
  if(url.endsWith('/assign-review'))return {status:401,ok:false,json} as unknown as Response
  if(url.endsWith('/dispatch'))return response({pages:[],assignments:[]})
  if(url.endsWith('/quarantine'))return response({quarantined:[{quarantine_id:CARD,reason:'private quarantine marker',quarantined_at:'2026-09-14T12:00:00Z',source:'worker',readmittable:false,claimed_channel:null,claimed_tier:null,claimed_lane:null}]})
  if(url.endsWith('/escalations'))return response({escalations:[]})
  if(url.endsWith('/queue'))return response({rows:[],total:0})
  throw Error(`Unexpected ${url} ${init?.method}`)
 })
 render(<ConsoleShell/>);await screen.findByText('private quarantine marker')
 fireEvent.change(await screen.findByLabelText('The card to assign, by its id'),{target:{value:CARD}})
 fireEvent.change(screen.getByLabelText('The seat that takes it'),{target:{value:'fictional-ops'}})
 fireEvent.click(screen.getByRole('button',{name:'Review assignment'}))
 await waitFor(()=>expect(screen.queryByText(ACTOR.seat)).toBeNull())
 expect(screen.queryByText('private quarantine marker')).toBeNull()
 expect(screen.queryByRole('button',{name:'Review campus send stop'})).toBeNull()
 expect(screen.getByRole('button',{name:'Reload operator session'})).toBeTruthy()
 expect(fetch.mock.calls.filter(([,init])=>init?.method==='POST')).toHaveLength(1)
 await act(async()=>body.resolve({detail:'expired'}))
})
