import {cleanup,render,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {CaseRoom} from './CaseRoom'
import {CARD,json,notice,notices} from './noticeReview.fixtures'
afterEach(()=>{cleanup();vi.restoreAllMocks()})
it('does not call a populated but unverifiable notice response an absent case or record',async()=>{
 const populated=notices([notice({state:'notice_active',deliveries:[{channel:'email',state:'failed',count:1,honesty:'presumed',claims_read:true}]})])
 const calls=vi.spyOn(globalThis,'fetch').mockImplementation(async()=>json(populated))
 const view=render(<CaseRoom cardId={CARD}/>);await waitFor(()=>expect(view.queryByRole('status')).not.toBeNull())
 expect(view.container.querySelector('.deliverypanel')).toBeNull()
 const observed=view.getByRole('status').textContent
 console.log('Observed populated-response rejection:',observed)
 expect(calls.mock.calls.length).toBe(1)
 expect(observed).not.toMatch(/no case|no record/)
})
