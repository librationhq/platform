import {act, cleanup, fireEvent, render, screen} from '@testing-library/react'
import {afterEach, expect, it, vi} from 'vitest'
import {Dispatch} from './cure/web/src/console/Dispatch'
import {Quarantine} from './cure/web/src/console/Quarantine'
import {ACTOR, deferred, response} from './cure/web/src/console/freezeFixtures'

afterEach(() => {cleanup(); vi.restoreAllMocks()})
it.each([false,true])('a current dispatch401 recovers only its own removed focus (outside=%s)',async outside => {
  const pending=deferred<Response>()
  vi.spyOn(globalThis,'fetch').mockImplementation(async (_input,init) => init?.method ? pending.promise : response({pages:[],assignments:[]}))
  render(<><input aria-label="Another draft"/><Dispatch seat={ACTOR}/></>)
  fireEvent.change(await screen.findByRole('textbox',{name:'The card to assign, by its id'}),{target:{value:'00000000-0000-4000-8000-000000000031'}})
  fireEvent.change(screen.getByRole('textbox',{name:'The seat that takes it'}),{target:{value:'ops-fiction'}})
  fireEvent.click(screen.getByRole('button',{name:'Review assignment'}))
  const preparing=await screen.findByText('Reading the current record for review.')
  expect(document.activeElement).toBe(preparing)
  const draft=screen.getByRole('textbox',{name:'Another draft'})
  if(outside)draft.focus()
  await act(async () => pending.resolve(response({detail:'session expired'},401)))
  const status=screen.getByRole('status')
  expect(status.textContent).toContain('the dispatch lane could not be read')
  expect(document.activeElement).toBe(outside?draft:status)
})
function row(reason:string) {
  return {quarantined:[{quarantine_id:'00000000-0000-4000-8000-000000000071',reason,
    quarantined_at:'2026-09-14T12:00:00Z',source:'worker',readmittable:false,
    claimed_channel:null,claimed_tier:null,claimed_lane:null}]}
}
it('quarantine ignores an old A response after same-handle tenant B and fresh A visits',async () => {
  const old=deferred<Response>();let reads=0
  vi.spyOn(globalThis,'fetch').mockImplementation(async () => {
    reads++;return reads===1?old.promise:response(row(reads===2?'fictional-B-row':'fictional-current-A-row'))
  })
  const view=render(<Quarantine seat={ACTOR}/>)
  const other={...ACTOR,tenant_id:'00000000-0000-4000-8000-0000000000CC'}
  view.rerender(<Quarantine seat={other}/>)
  await screen.findByText('fictional-B-row')
  view.rerender(<Quarantine seat={ACTOR}/>)
  expect(screen.queryByText('fictional-B-row')).toBeNull()
  await screen.findByText('fictional-current-A-row')
  await act(async () => old.resolve(response(row('fictional-old-A-row'))))
  expect(screen.queryByText('fictional-old-A-row')).toBeNull()
  expect(screen.getByText('fictional-current-A-row')).toBeTruthy()
})
it('an unseated quarantine view neither reads nor displays a guarded row',async () => {
  const fetch=vi.spyOn(globalThis,'fetch').mockResolvedValue(response(row('fictional-hidden-row')))
  render(<Quarantine seat={null}/>)
  expect(fetch).not.toHaveBeenCalled()
  expect(screen.queryByText('fictional-hidden-row')).toBeNull()
  expect(screen.getByRole('status').textContent).toContain('a verified operator identity is required')
})
