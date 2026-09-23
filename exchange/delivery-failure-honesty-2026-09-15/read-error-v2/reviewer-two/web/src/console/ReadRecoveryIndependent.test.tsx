import {cleanup,fireEvent,render,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {CaseRoom} from './CaseRoom'
import {CARD,json,notice,notices} from './noticeReview.fixtures'
afterEach(()=>{cleanup();vi.restoreAllMocks()})
const unverified='✕ case read unavailable — the returned case record could not be verified'
it('describes an undecodable 200 without leaking its bytes or claiming record absence',async()=>{
 const calls=vi.spyOn(globalThis,'fetch').mockImplementation(async()=>new Response('fictional malformed JSON {', {status:200}))
 const view=render(<CaseRoom cardId={CARD}/>)
 expect((await view.findByRole('status')).textContent).toBe(unverified)
 expect(view.container.textContent).not.toContain('fictional malformed JSON')
 expect(view.container.querySelector('article')).toBeNull()
 expect(view.getByRole('button',{name:'Reload case'})).toBeTruthy()
 expect(calls).toHaveBeenCalledTimes(1)
})
it('distinguishes a lost reread from a later valid empty response in the same mounted component',async()=>{
 const full=notices([notice({state:'notice_active',deliveries:[{channel:'email',state:'failed',count:4,honesty:'presumed',claims_read:false}]})])
 const calls=vi.spyOn(globalThis,'fetch').mockResolvedValueOnce(json(full)).mockRejectedValueOnce(new Error('Fictional connection lost.')).mockResolvedValueOnce(json(notices([])))
 const view=render(<CaseRoom cardId={CARD}/>)
 await waitFor(()=>expect(view.container.querySelector('.fate.gone')?.textContent).toContain('4 email · failed'))
 fireEvent.click(view.getByRole('button',{name:'Reload case'}))
 expect((await view.findByRole('status')).textContent).toBe('✕ case read unavailable — Fictional connection lost.')
 expect(view.container.querySelector('article')).toBeNull()
 expect(view.container.textContent).not.toContain('No notice has been drafted')
 fireEvent.click(view.getByRole('button',{name:'Reload case'}))
 await view.findByText('No notice has been drafted on this card yet.')
 expect(view.queryByRole('status')).toBeNull()
 expect(view.container.textContent).not.toContain('unavailable')
 expect(calls).toHaveBeenCalledTimes(3)
 expect(calls.mock.calls.every(([,init])=>!init?.method||init.method==='GET')).toBe(true)
})
