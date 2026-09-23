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
