import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {ConsoleShell} from './ConsoleShell'
import {ACTOR,deferred,posture,response} from './freezeFixtures'

afterEach(()=>{cleanup();vi.restoreAllMocks();window.history.replaceState({},'', '/')})
function wire(initialStatus=500){
  const state={who:()=>Promise.resolve(response(initialStatus===200?ACTOR:null,initialStatus)),
    login:()=>Promise.resolve(response({})),whoReads:0,logins:0,otherPosts:0}
  vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
    const url=String(input)
    if(url.endsWith('/whoami')){state.whoReads++;return state.who()}
    if(url.endsWith('/login')){state.logins++;return state.login()}
    if(init?.method){state.otherPosts++;throw Error('No consequential action in this focus fixture')}
    if(url.endsWith('/send-posture'))return response(posture())
    if(url.endsWith('/queue'))return response({rows:[],total:0})
    if(url.endsWith('/dispatch'))return response({pages:[],assignments:[]})
    if(url.endsWith('/escalations'))return response({escalations:[]})
    if(url.endsWith('/quarantine'))return response({quarantined:[]})
    throw Error(url)
  });return state
}
async function fillLogin(){
  fireEvent.change(await screen.findByLabelText('Operator handle'),{target:{value:'operator@example.edu'}})
  fireEvent.change(screen.getByLabelText('Password'),{target:{value:'fictional-test-password'}})
  return screen.getByRole('button',{name:'Sign in'})
}

it('keeps a focused explicit reload reachable during its read, then focuses sign-in after401',async()=>{
  const w=wire(),read=deferred<Response>();render(<ConsoleShell/>)
  const reload=await screen.findByRole('button',{name:'Reload operator session'});reload.focus()
  w.who=()=>read.promise;fireEvent.click(reload)
  await waitFor(()=>expect(w.whoReads).toBe(2))
  expect.soft(reload.isConnected).toBe(true);expect.soft(document.activeElement).toBe(reload)
  await act(async()=>read.resolve(response(null,401)))
  const heading=await screen.findByRole('heading',{name:'Sign in to the console'})
  expect(document.activeElement).toBe(heading);expect(w.otherPosts).toBe(0)
})

it('keeps sign-in ownership through login and identity validation, then focuses the verified identity',async()=>{
  const w=wire(401),login=deferred<Response>(),identity=deferred<Response>();render(<ConsoleShell/>)
  const submit=await fillLogin();w.login=()=>login.promise;w.who=()=>identity.promise
  submit.focus();fireEvent.click(submit);expect(document.activeElement).toBe(submit)
  await act(async()=>login.resolve(response({})))
  await waitFor(()=>expect(w.whoReads).toBe(2))
  expect.soft(submit.isConnected).toBe(true);expect.soft(document.activeElement).toBe(submit)
  expect(screen.queryByText(ACTOR.seat)).toBeNull()
  await act(async()=>identity.resolve(response(ACTOR)))
  const label=await screen.findByText(ACTOR.seat)
  expect(document.activeElement).toBe(label);expect(w.logins).toBe(1);expect(w.otherPosts).toBe(0)
})

it('never autofocuses startup or steals an outside control during explicit reload',async()=>{
  const w=wire(),read=deferred<Response>();render(<><input aria-label="Outside work"/><ConsoleShell/></>)
  const reload=await screen.findByRole('button',{name:'Reload operator session'})
  expect(document.activeElement).toBe(document.body)
  reload.focus();w.who=()=>read.promise;fireEvent.click(reload)
  const outside=screen.getByLabelText('Outside work');outside.focus();fireEvent.change(outside,{target:{value:'Unfinished outside draft'}})
  await act(async()=>read.resolve(response(ACTOR)))
  await screen.findByText(ACTOR.seat)
  expect(document.activeElement).toBe(outside);expect((outside as HTMLInputElement).value).toBe('Unfinished outside draft')
  expect(w.otherPosts).toBe(0)
})

for(const result of ['200','500','malformed200'] as const)it(`explicit reload ${result} preserves its pending control and reaches only its current result`,async()=>{
  const w=wire(),read=deferred<Response>();render(<ConsoleShell/>)
  const reload=await screen.findByRole('button',{name:'Reload operator session'});reload.focus();w.who=()=>read.promise
  fireEvent.click(reload);fireEvent.click(reload);fireEvent.click(reload)
  await waitFor(()=>expect(w.whoReads).toBe(2))
  expect(screen.getByRole('button',{name:'Reading operator session'})).toBe(reload)
  expect(reload.getAttribute('aria-disabled')).toBe('true');expect((reload as HTMLButtonElement).disabled).toBe(false)
  expect(document.activeElement).toBe(reload)
  await act(async()=>read.resolve(result==='200'?response(ACTOR):result==='500'?response(null,500):response({})))
  if(result==='200')expect(document.activeElement).toBe(await screen.findByText(ACTOR.seat))
  else expect(document.activeElement).toBe(await screen.findByRole('button',{name:'Reload operator session'}))
  expect(w.otherPosts).toBe(0)
})

it('does not revive a relinquished focus claim when an outside node is removed before the reply',async()=>{
  const w=wire(),read=deferred<Response>()
  const view=render(<><input aria-label="Temporary outside"/><ConsoleShell/></>)
  const reload=await screen.findByRole('button',{name:'Reload operator session'});reload.focus();w.who=()=>read.promise;fireEvent.click(reload)
  screen.getByLabelText('Temporary outside').focus()
  view.rerender(<><span/><ConsoleShell/></>);expect(document.activeElement).toBe(document.body)
  await act(async()=>read.resolve(response(ACTOR)));await screen.findByText(ACTOR.seat)
  expect(document.activeElement).toBe(document.body)
})

for(const status of [401,500])it(`login's WhoAmI${status} never admits an actor and preserves a usable recovery`,async()=>{
  const w=wire(401),identityRead=deferred<Response>();render(<ConsoleShell/>)
  const submit=await fillLogin();w.who=()=>identityRead.promise;submit.focus();fireEvent.click(submit)
  await waitFor(()=>expect(w.whoReads).toBe(2));expect(submit.isConnected).toBe(true)
  await act(async()=>identityRead.resolve(response(null,status)))
  expect(screen.queryByText(ACTOR.seat)).toBeNull()
  if(status===401){
    expect(document.activeElement).toBe(submit);expect((submit as HTMLButtonElement).disabled).toBe(false)
    expect((screen.getByLabelText('Operator handle') as HTMLInputElement).readOnly).toBe(false)
    expect((screen.getByLabelText('Operator handle') as HTMLInputElement).value).toBe('operator@example.edu')
    w.who=()=>Promise.resolve(response(ACTOR));fireEvent.click(submit)
    await screen.findByText(ACTOR.seat);expect(w.logins).toBe(2)
  }else expect(document.activeElement).toBe(await screen.findByRole('button',{name:'Reload operator session'}))
  expect(w.otherPosts).toBe(0)
})

for(const entry of ['button','handle','password'] as const)it(`login from ${entry} retains focus and blocks duplicate submits through WhoAmI`,async()=>{
  const w=wire(401),login=deferred<Response>(),identityRead=deferred<Response>();render(<ConsoleShell/>)
  const submit=await fillLogin(),form=submit.closest('form')!,owner=entry==='button'?submit:screen.getByLabelText(entry==='handle'?'Operator handle':'Password')
  w.login=()=>login.promise;w.who=()=>identityRead.promise;owner.focus();fireEvent.submit(form);fireEvent.submit(form)
  expect(w.logins).toBe(1);expect(document.activeElement).toBe(owner)
  expect((screen.getByLabelText('Password') as HTMLInputElement).readOnly).toBe(true)
  expect((submit as HTMLButtonElement).disabled).toBe(false);expect(submit.getAttribute('aria-disabled')).toBe('true')
  await act(async()=>login.resolve(response({})));await waitFor(()=>expect(w.whoReads).toBe(2))
  expect(owner.isConnected).toBe(true);expect(document.activeElement).toBe(owner)
  fireEvent.submit(form);expect(w.logins).toBe(1);expect(screen.queryByText(ACTOR.seat)).toBeNull()
  await act(async()=>identityRead.resolve(response(ACTOR)))
  expect(document.activeElement).toBe(await screen.findByText(ACTOR.seat));expect(w.otherPosts).toBe(0)
})

for(const moveOutside of [false,true])it(`retired password door's delayed410 ${moveOutside?'preserves outside focus':'moves removed form focus to the existing SSO link'}`,async()=>{
  const w=wire(401),body=deferred<unknown>();let bodyStarted=false
  render(<><input aria-label="Outside work"/><ConsoleShell/></>);const submit=await fillLogin()
  const retired=new Response('',{status:410});retired.json=()=>{bodyStarted=true;return body.promise};w.login=()=>Promise.resolve(retired)
  submit.focus();fireEvent.click(submit);await waitFor(()=>expect(bodyStarted).toBe(true))
  if(moveOutside)screen.getByLabelText('Outside work').focus()
  await act(async()=>body.resolve({detail:'Fictional campus uses its identity provider.'}))
  const link=await screen.findByRole('link',{name:'Sign in with your campus account'})
  expect(link.getAttribute('href')).toBe('/api/console/session/oidc/start')
  expect(document.activeElement).toBe(moveOutside?screen.getByLabelText('Outside work'):link)
  expect(w.whoReads).toBe(1);expect(w.otherPosts).toBe(0)
})

for(const kind of ['200','401','410-body','network-error'] as const)it(`a departed login's late ${kind} cannot alter the replacement Shell`,async()=>{
  const w=wire(401),login=deferred<Response>(),body=deferred<unknown>();let bodyStarted=false
  let view=render(<ConsoleShell/>);const submit=await fillLogin()
  if(kind==='410-body'){
    const retired=new Response('',{status:410});retired.json=()=>{bodyStarted=true;return body.promise};w.login=()=>Promise.resolve(retired)
  }else w.login=()=>login.promise
  fireEvent.click(submit);if(kind==='410-body')await waitFor(()=>expect(bodyStarted).toBe(true))
  view.unmount();w.who=()=>Promise.resolve(response(ACTOR))
  view=render(<><input aria-label="Replacement draft"/><ConsoleShell/></>);await screen.findByText(ACTOR.seat)
  const outside=screen.getByLabelText('Replacement draft');outside.focus();const reads=w.whoReads
  await act(async()=>{
    if(kind==='410-body')body.resolve({detail:'Departed private retirement response'})
    else if(kind==='network-error')login.reject(Error('Departed transport failure'))
    else login.resolve(response({},Number(kind)))
  })
  expect(w.whoReads).toBe(reads);expect(document.activeElement).toBe(outside)
  expect(screen.getByText(ACTOR.seat)).toBeTruthy();expect(screen.queryByText('Departed private retirement response')).toBeNull()
  expect(w.otherPosts).toBe(0)
})
