import {Suspense,startTransition,useState} from 'react'
import {act,cleanup,render,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {CaseRoom} from './CaseRoom'
import {CARD,CARD2,SEAT,deferred,json,notices} from './noticeReview.fixtures'

afterEach(()=>{cleanup();vi.restoreAllMocks()})
it.each(['same committed visit','uncommitted different card'] as const)(
  'initial response remains current after abandoned parent transition: %s',async(kind)=>{
    const response=deferred<Response>(),barrier=deferred<void>(),seen:number[]=[]
    const fetch=vi.spyOn(globalThis,'fetch').mockReturnValue(response.promise)
    let update:(value:number)=>void=()=>{throw Error('not mounted')}
    function Barrier({mode}:{mode:number}){if(mode===1){seen.push(mode);throw barrier.promise}return null}
    function Parent(){
      const[mode,setMode]=useState(0);update=setMode
      return <Suspense fallback={<p>Fictional parent fallback.</p>}>
        <CaseRoom cardId={mode===1&&kind==='uncommitted different card'?CARD2:CARD} seat={SEAT}/>
        <Barrier mode={mode}/>
      </Suspense>
    }
    const ui=render(<Parent/>)
    expect(ui.container.querySelector('.caseroom')).toBeNull()
    expect(fetch).toHaveBeenCalledTimes(1)
    await act(async()=>startTransition(()=>update(1)))
    expect(seen.length).toBeGreaterThan(0)
    expect(ui.queryByText('Fictional parent fallback.')).toBeNull()
    expect(fetch).toHaveBeenCalledTimes(1)
    await act(async()=>update(0))
    await act(async()=>response.resolve(json(notices())))
    // No reload or materialized surface ever participated in this control.
    // Only A committed and only A issued a read. B's render was abandoned.
    expect(fetch).toHaveBeenCalledTimes(1)
    expect(String(fetch.mock.calls[0][0])).toBe(`/api/console/cards/${CARD}/notices`)
    await waitFor(()=>expect(ui.container.querySelector('.caseroom')).not.toBeNull(),{timeout:150})
  })
