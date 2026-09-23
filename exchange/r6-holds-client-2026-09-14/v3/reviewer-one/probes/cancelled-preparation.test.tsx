import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Holds} from '../candidate/web/src/console/Holds'
import {card,seat,holds,proposal,review,receipt} from '../candidate/web/src/console/holdsReview.fixtures'
import {labels} from '../candidate/web/src/console/holdsReview'
afterEach(()=>{cleanup();vi.unstubAllGlobals()})
const json=(body:unknown,status=200)=>new Response(JSON.stringify(body),{status})
function deferred<T>(){let resolve!:(v:T)=>void;const promise=new Promise<T>(r=>{resolve=r});return {promise,resolve}}
for(const oldReply of ['409','malformed200','valid200'] as const)it(`cancelled old preparation ${oldReply} cannot disable its newer successfully reviewed proposal`,async()=>{
  const oldBody=deferred<unknown>();let prepares=0,finals=0
  const oldReason='Cancelled private proposal',newReason='New reviewed proposal'
  const newer=review(proposal('audience_discharge',newReason))
  // The old response headers arrive before cancellation/newer preparation.
  // Only decoding that older response body is delayed past the new review.
  const oldResponse=json(null,oldReply==='409'?409:200)
  const decodeOldBody=vi.spyOn(oldResponse,'json').mockImplementation(()=>oldBody.promise)
  vi.stubGlobal('fetch',vi.fn((url:string,init?:RequestInit)=>{
    if(!init?.method)return Promise.resolve(json(holds))
    if(url.endsWith('/discharge-review'))return Promise.resolve(++prepares===1?oldResponse:json(newer))
    if(url.endsWith('/discharge')){finals++;return Promise.resolve(json(receipt(newer)))}
    throw Error(url)
  }))
  render(<Holds cardId={card} seat={seat}/>)
  const input=await screen.findByLabelText(labels.audience_discharge[2])
  fireEvent.change(input,{target:{value:oldReason}});fireEvent.click(screen.getByRole('button',{name:labels.audience_discharge[0]}))
  await waitFor(()=>expect(decodeOldBody).toHaveBeenCalledTimes(1))
  fireEvent.click(await screen.findByRole('button',{name:'Cancel review'}))
  fireEvent.change(input,{target:{value:newReason}});fireEvent.click(screen.getByRole('button',{name:labels.audience_discharge[0]}))
  const final=await screen.findByRole('button',{name:labels.audience_discharge[1]}) as HTMLButtonElement
  final.focus();expect(final.disabled).toBe(false);expect(prepares).toBe(2)
  await act(async()=>oldBody.resolve(oldReply==='409'?{detail:'Old preparation state changed'}:oldReply==='malformed200'?{}:review(proposal('audience_discharge',oldReason))))
  expect(final.isConnected).toBe(true)
  expect.soft(final.disabled).toBe(false)
  expect.soft(screen.queryByRole('button',{name:'Reload holds for a new review'})).toBeNull()
  expect(document.body.textContent).toContain(newReason)
  expect(screen.queryByText('Old preparation state changed')).toBeNull()
  fireEvent.click(final)
  expect.soft(finals).toBe(1)
})
