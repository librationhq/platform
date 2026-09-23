import {StrictMode, Suspense, startTransition, useState} from 'react'
import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {CaseRoom} from './CaseRoom'
import {CARD,CARD2,SEAT,deferred,json,notices,wire} from './noticeReview.fixtures'
import {SESSION_REQUIRED} from './noticeReview'

afterEach(()=>{cleanup();vi.restoreAllMocks()})
function activate(button:HTMLElement){button.focus();fireEvent.click(button)}

it('a same-value actor object and unrelated parent commit do not replace the pending reload owner',async()=>{
  const w=wire(), pending=deferred<Response>()
  let update:(value:number)=>void=()=>{throw Error('not mounted')}
  function Parent(){
    const [count,setCount]=useState(0);update=setCount
    return <><p>{count}</p><CaseRoom cardId={CARD} seat={{...SEAT}}/></>
  }
  render(<Parent/>)
  const reload=await screen.findByRole('button',{name:'Reload case'})
  const section=reload.closest('section')
  w.control.hook=(_url,init)=>!init?.method?pending.promise:undefined
  activate(reload)
  await act(async()=>update(1))
  expect(screen.getByRole('button',{name:'Reload case'})).toBe(reload)
  expect(reload.closest('section')).toBe(section)
  expect(document.activeElement).toBe(reload)
  expect(reload.getAttribute('aria-busy')).toBe('true')
  expect(screen.queryByRole('button',{name:'Review notice approval'})).toBeNull()
  await act(async()=>pending.resolve(json(notices())))
  expect(reload.getAttribute('aria-busy')).toBe('false')
  expect(document.activeElement).toBe(reload)
  expect(w.calls.filter(call=>!call.init?.method)).toHaveLength(2)
  expect(w.finals()).toHaveLength(0)
})

it('an explicit public reread after local401 retains focus without restoring acting authority',async()=>{
  const w=wire(), unauthorized=vi.fn()
  render(<CaseRoom cardId={CARD} seat={SEAT} onUnauthorized={unauthorized}/>)
  const reload=await screen.findByRole('button',{name:'Reload case'})
  w.control.hook=(_url,init)=>!init?.method?json(null,401):undefined
  activate(reload)
  await screen.findByText(SESSION_REQUIRED)
  expect(document.activeElement).toBe(reload)
  const pending=deferred<Response>()
  w.control.hook=(_url,init)=>!init?.method?pending.promise:undefined
  fireEvent.click(reload)
  expect(document.activeElement).toBe(reload)
  expect(reload.getAttribute('aria-busy')).toBe('true')
  await act(async()=>pending.resolve(json(notices())))
  expect(reload.getAttribute('aria-busy')).toBe('false')
  expect(document.activeElement).toBe(reload)
  expect(screen.queryByRole('button',{name:'Review notice approval'})).toBeNull()
  expect(screen.queryByRole('button',{name:'Review notice refusal'})).toBeNull()
  expect(screen.getByText(SESSION_REQUIRED)).toBeTruthy()
  expect(unauthorized).toHaveBeenCalledTimes(1)
  expect(w.calls.filter(call=>!call.init?.method)).toHaveLength(3)
  expect(w.preparations()).toHaveLength(0);expect(w.finals()).toHaveLength(0)
})

it('StrictMode cleanup ignores an abandoned first-effect401 while the focused later reread waits',async()=>{
  const first=deferred<Response>(), reread=deferred<Response>(), unauthorized=vi.fn()
  let reads=0
  vi.spyOn(globalThis,'fetch').mockImplementation(async(_url,init)=>{
    if(init?.method)throw Error('No action allowed in this fictional control')
    reads++
    return reads===1?first.promise:reads===2?json(notices()):reread.promise
  })
  render(<StrictMode><CaseRoom cardId={CARD} seat={SEAT} onUnauthorized={unauthorized}/></StrictMode>)
  const reload=await screen.findByRole('button',{name:'Reload case'})
  expect(reads).toBe(2)
  activate(reload)
  await act(async()=>first.resolve(json(null,401)))
  expect(unauthorized).not.toHaveBeenCalled()
  expect(document.activeElement).toBe(reload)
  expect(reload.getAttribute('aria-busy')).toBe('true')
  await act(async()=>reread.resolve(json(notices([]))))
  expect(document.activeElement).toBe(reload)
  expect(reload.getAttribute('aria-busy')).toBe('false')
  expect(reads).toBe(3)
})

it.each(['same committed visit','uncommitted different card'] as const)(
  'abandoning a suspended parent transition preserves focus: %s',async(kind)=>{
    const w=wire(), barrier=deferred<void>(), read=deferred<Response>()
    const seen:number[]=[]
    let update:(value:number)=>void=()=>{throw Error('not mounted')}
    function Barrier({mode}:{mode:number}){if(mode===1){seen.push(mode);throw barrier.promise}return null}
    function Parent(){
      const [mode,setMode]=useState(0);update=setMode
      return <Suspense fallback={<p>Fictional parent fallback.</p>}>
        <CaseRoom cardId={mode===1&&kind==='uncommitted different card'?CARD2:CARD} seat={SEAT}/>
        <Barrier mode={mode}/>
      </Suspense>
    }
    render(<Parent/>)
    const reload=await screen.findByRole('button',{name:'Reload case'})
    reload.focus()
    w.control.hook=(_url,init)=>!init?.method?read.promise:undefined
    await act(async()=>startTransition(()=>update(1)))
    expect(seen.length).toBeGreaterThan(0)
    // B's render was reached, but the boundary retained A and ran no B effect.
    expect(reload.isConnected).toBe(true)
    expect(document.activeElement).toBe(reload)
    expect(w.calls.filter(call=>!call.init?.method)).toHaveLength(1)
    await act(async()=>update(0))
    expect.soft(reload.isConnected).toBe(true)
    if(reload.isConnected)fireEvent.click(reload)
    expect.soft(reload.isConnected).toBe(true)
    expect.soft(document.activeElement).toBe(reload)
    await act(async()=>read.resolve(json(notices())))
    await waitFor(()=>expect(screen.getByRole('button',{name:'Reload case'})).toBeTruthy())
    expect.soft(screen.getByRole('button',{name:'Reload case'})).toBe(reload)
    expect.soft(document.activeElement).toBe(reload)
    expect(w.calls.every(call=>call.url===`/api/console/cards/${CARD}/notices`&&!call.init?.method)).toBe(true)
    expect(w.preparations()).toHaveLength(0);expect(w.finals()).toHaveLength(0)
  })
