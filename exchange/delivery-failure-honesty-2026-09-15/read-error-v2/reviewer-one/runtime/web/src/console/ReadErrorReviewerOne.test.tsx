import {cleanup, fireEvent, render, waitFor} from '@testing-library/react'
import {afterEach, expect, it, vi} from 'vitest'
import {CaseRoom} from './CaseRoom'
import {CARD, CARD2, json, notice, notices} from './noticeReview.fixtures'

afterEach(()=>{cleanup();vi.restoreAllMocks()})
const unverified='✕ case read unavailable — the returned case record could not be verified'
const valid=notices([notice({state:'notice_active',deliveries:[{channel:'email',state:'failed',count:1,honesty:'presumed',claims_read:false}]})])

it('unparseable 200 content stays unverified without exposing its returned private prose',async()=>{
  vi.spyOn(globalThis,'fetch').mockResolvedValue(new Response('<b>PRIVATE-FICTIONAL-RETURNED-BODY</b>',{status:200,headers:{'Content-Type':'text/html'}}))
  const ui=render(<CaseRoom cardId={CARD}/>)
  expect((await ui.findByRole('status')).textContent).toBe(unverified)
  expect(ui.container.textContent).not.toContain('PRIVATE-FICTIONAL')
  expect(ui.container.textContent).not.toMatch(/no case|no record/)
  expect(ui.container.querySelector('.casenote')).toBeNull()
})

it('wrong-card response refuses then the same mounted public reread recovers without a POST',async()=>{
  const fetch=vi.spyOn(globalThis,'fetch').mockResolvedValueOnce(json(notices(valid.notices,CARD2))).mockResolvedValueOnce(json(valid))
  const ui=render(<CaseRoom cardId={CARD}/>)
  expect((await ui.findByRole('status')).textContent).toBe(unverified)
  expect(ui.container.querySelector('.casenote')).toBeNull()
  fireEvent.click(ui.getByRole('button',{name:'Reload case'}))
  await waitFor(()=>expect(ui.container.querySelector('.fate.gone')?.textContent).toContain('1 email · failed'))
  expect(ui.queryByRole('status')).toBeNull()
  expect(fetch).toHaveBeenCalledTimes(2)
  expect(fetch.mock.calls.every(([url,init])=>String(url)===`/api/console/cards/${CARD}/notices`&&!init?.method)).toBe(true)
})

it('outage on a later read removes cached notice but keeps the supplied operational reason',async()=>{
  const fetch=vi.spyOn(globalThis,'fetch').mockResolvedValueOnce(json(valid)).mockResolvedValueOnce(json({detail:'Fictional temporary service failure.'},503))
  const ui=render(<CaseRoom cardId={CARD}/>)
  await waitFor(()=>expect(ui.container.querySelector('.casenote')).not.toBeNull())
  fireEvent.click(ui.getByRole('button',{name:'Reload case'}))
  expect((await ui.findByRole('status')).textContent).toBe('✕ case read unavailable — Fictional temporary service failure.')
  expect(ui.container.querySelector('.casenote')).toBeNull()
  expect(ui.container.textContent).not.toContain('could not be verified')
  expect(fetch).toHaveBeenCalledTimes(2)
})
