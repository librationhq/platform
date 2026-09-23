import {cleanup, fireEvent, render, waitFor} from '@testing-library/react'
import {afterEach, expect, it, vi} from 'vitest'
import {CaseRoom} from './CaseRoom'
import {CARD, json, notice, notices} from './noticeReview.fixtures'

afterEach(()=>{cleanup();vi.restoreAllMocks()})
const bad = notices([notice({state:'notice_active',deliveries:[{
  channel:'email',state:'failed',count:2,honesty:'confirmed',claims_read:false,
}]})])
const good = notices([notice({state:'notice_active',deliveries:[{
  channel:'email',state:'failed',count:2,honesty:'presumed',claims_read:false,
}]})])

it('calls a populated malformed read unverifiable, not absent, and recovers on reload',async()=>{
  const fetch=vi.spyOn(globalThis,'fetch').mockResolvedValueOnce(json(bad)).mockResolvedValueOnce(json(good))
  const ui=render(<CaseRoom cardId={CARD}/>)
  const status=await ui.findByRole('status')
  expect(status.textContent).toBe('✕ case read unavailable — the returned case record could not be verified')
  expect(ui.container.textContent).not.toContain('no case')
  expect(ui.container.textContent).not.toContain('no record')
  expect(ui.container.querySelector('article')).toBeNull()
  fireEvent.click(ui.getByRole('button',{name:'Reload case'}))
  await waitFor(()=>expect(ui.container.querySelector('.fate.gone')?.textContent).toContain('2 email · failed'))
  expect(ui.queryByRole('status')).toBeNull()
  expect(fetch).toHaveBeenCalledTimes(2)
  expect(fetch.mock.calls.every(([url,init])=>String(url).endsWith('/notices')&&(!init?.method||init.method==='GET'))).toBe(true)
})

it.each([
  ['outage',()=>Promise.resolve(json({detail:'Fictional upstream outage.'},503)),'Fictional upstream outage.'],
  ['network',()=>Promise.reject(new Error('Fictional connection loss.')),'Fictional connection loss.'],
] as const)('calls a %s failure unavailable while preserving its reason',async(_name,response,reason)=>{
  vi.spyOn(globalThis,'fetch').mockImplementation(response)
  const ui=render(<CaseRoom cardId={CARD}/>)
  expect((await ui.findByRole('status')).textContent).toBe('✕ case read unavailable — '+reason)
  expect(ui.container.querySelector('article')).toBeNull()
  expect(ui.getByRole('button',{name:'Reload case'})).toBeTruthy()
})

it('keeps a valid empty notice list distinct from an unavailable read',async()=>{
  vi.spyOn(globalThis,'fetch').mockResolvedValue(json(notices([])))
  const ui=render(<CaseRoom cardId={CARD}/>)
  await ui.findByText('No notice has been drafted on this card yet.')
  expect(ui.queryByRole('status')).toBeNull()
  expect(ui.container.textContent).not.toContain('unavailable')
})
