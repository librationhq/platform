import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Holds} from './Holds'
import {card,seat,holds,proposal,review,receipt} from './holdsReview.fixtures'
import {labels,CHANGED,PENDING} from './holdsReview'
import type {Act,HoldsReview} from './holdsReview'
const json=(value:unknown,status=200)=>new Response(JSON.stringify(value),{status})
function deferred<T>(){let resolve!:(v:T)=>void;const promise=new Promise<T>(r=>{resolve=r});return {promise,resolve}}
afterEach(()=>{cleanup();vi.unstubAllGlobals();vi.restoreAllMocks()})
function wire(operation:Act,first:Response|Promise<Response>){
 const s={preps:0,finals:0,reads:0,actor:seat,data:structuredClone(holds),last:null as HoldsReview|null,final:null as null|Promise<Response>}
 const fetcher=vi.fn((url:string,init?:RequestInit)=>{
  if(!init?.method){s.reads++;return Promise.resolve(json(s.data))}
  if(url.endsWith('-review')){s.preps++;if(s.preps===1)return Promise.resolve(first);s.last=review(proposal(operation,JSON.parse(String(init.body)).reason,s.actor,s.data));return Promise.resolve(json(s.last))}
  s.finals++;return s.final??Promise.resolve(json(receipt(s.last!)))
 });vi.stubGlobal('fetch',fetcher);return s
}
async function start(operation:Act,reason='First fictional reason'){
 const field=await screen.findByLabelText(labels[operation][2]);fireEvent.change(field,{target:{value:reason}});fireEvent.click(screen.getByRole('button',{name:labels[operation][0]}));await screen.findByRole('button',{name:'Cancel review'});return field
}
async function replacement(operation:Act,reason='New fictional reason'){
 fireEvent.click(screen.getByRole('button',{name:'Cancel review'}));const field=screen.getByLabelText(labels[operation][2]);fireEvent.change(field,{target:{value:reason}});fireEvent.click(screen.getByRole('button',{name:labels[operation][0]}));return await screen.findByRole('button',{name:labels[operation][1]}) as HTMLButtonElement
}
it('body-delayed first draft stays invalid after edit A-B-A even without Cancel',async()=>{
 const body=deferred<unknown>(),decode=vi.fn(()=>body.promise);const s=wire('audience_discharge',{status:409,json:decode} as unknown as Response);render(<Holds cardId={card} seat={seat}/>);const field=await start('audience_discharge');await waitFor(()=>expect(decode).toHaveBeenCalledTimes(1));fireEvent.change(field,{target:{value:'Transient different reason'}});fireEvent.change(field,{target:{value:'First fictional reason'}})
 await act(async()=>body.resolve({detail:'First draft stale'}));expect(screen.getByText(CHANGED)).toBeTruthy();expect(screen.queryByRole('button',{name:'Reload holds for a new review'})).toBeNull();expect(s.finals).toBe(0);fireEvent.click(screen.getByRole('button',{name:labels.audience_discharge[0]}));expect((await screen.findByRole('button',{name:labels.audience_discharge[1]}) as HTMLButtonElement).disabled).toBe(false)
})
it('Cancel then a completed review Back-to-edit and another opening cannot revive old malformed body ownership',async()=>{
 const body=deferred<unknown>(),decode=vi.fn(()=>body.promise);const s=wire('notice_resolve',{status:200,json:decode} as unknown as Response);render(<Holds cardId={card} seat={seat}/>);await start('notice_resolve');await waitFor(()=>expect(decode).toHaveBeenCalledTimes(1));await replacement('notice_resolve');fireEvent.click(screen.getByRole('button',{name:'Back to edit'}));const field=screen.getByLabelText(labels.notice_resolve[2]);expect(document.activeElement).toBe(screen.getByRole('button',{name:labels.notice_resolve[0]}));fireEvent.change(field,{target:{value:'Third fictional reason'}});fireEvent.click(screen.getByRole('button',{name:labels.notice_resolve[0]}));const final=await screen.findByRole('button',{name:labels.notice_resolve[1]}) as HTMLButtonElement;final.focus()
 await act(async()=>body.resolve({}));expect(final.disabled).toBe(false);expect(document.activeElement).toBe(final);expect(screen.queryByRole('button',{name:'Reload holds for a new review'})).toBeNull();expect(s.preps).toBe(3);expect(s.finals).toBe(0);await act(async()=>fireEvent.click(final));expect(s.finals).toBe(1)
})
it('same-origin read removes then recreates the editor without restoring its first preparation owner',async()=>{
 const body=deferred<unknown>(),decode=vi.fn(()=>body.promise);const s=wire('audience_discharge',{status:409,json:decode} as unknown as Response);render(<Holds cardId={card} seat={seat}/>);await start('audience_discharge');await waitFor(()=>expect(decode).toHaveBeenCalledTimes(1));s.data.unserved=[];fireEvent.click(screen.getByRole('button',{name:'Reload holds'}));await waitFor(()=>expect(screen.queryByLabelText(labels.audience_discharge[2])).toBeNull());s.data=structuredClone(holds);fireEvent.click(screen.getByRole('button',{name:'Reload holds'}));const field=await screen.findByLabelText(labels.audience_discharge[2]);expect((field as HTMLInputElement).value).toBe('');fireEvent.change(field,{target:{value:'Recreated editor reason'}});fireEvent.click(screen.getByRole('button',{name:labels.audience_discharge[0]}));const final=await screen.findByRole('button',{name:labels.audience_discharge[1]}) as HTMLButtonElement;final.focus()
 await act(async()=>body.resolve({detail:'Removed editor stale'}));expect(final.disabled).toBe(false);expect(document.activeElement).toBe(final);expect(screen.queryByRole('button',{name:'Reload holds for a new review'})).toBeNull();expect(s.preps).toBe(2);expect(s.finals).toBe(0)
})
it.each(['audience_discharge','notice_resolve','stale_resolve'] as Act[])('%s cancelled preparation401 still revokes while the newer final is pending',async operation=>{
 const old=deferred<Response>(),last=deferred<Response>(),s=wire(operation,old.promise),revoked=vi.fn();s.final=last.promise;render(<Holds cardId={card} seat={seat} onUnauthorized={revoked}/>);await start(operation);const final=await replacement(operation);fireEvent.click(final);await screen.findByText(PENDING);const decode=vi.fn(async()=>({detail:'Private stale body'}));await act(async()=>old.resolve({status:401,json:decode} as unknown as Response));expect(revoked).toHaveBeenCalledTimes(1);expect(decode).not.toHaveBeenCalled();expect(screen.queryByText('New fictional reason')).toBeNull();const focused=document.activeElement;await act(async()=>last.resolve(json(receipt(s.last!))));expect(document.activeElement).toBe(focused);expect(screen.queryByText('Record returned for this request')).toBeNull();expect(s.finals).toBe(1)
})
it('cancelled preparation from an old generation cannot revoke the same actor admitted again',async()=>{
 const old=deferred<Response>(),s=wire('stale_resolve',old.promise),revoked=vi.fn();const view=render(<Holds cardId={card} seat={seat} sessionVersion={1} onUnauthorized={revoked}/>);await start('stale_resolve');fireEvent.click(screen.getByRole('button',{name:'Cancel review'}));view.rerender(<Holds cardId={card} seat={seat} sessionVersion={2} onUnauthorized={revoked}/>);const field=await screen.findByLabelText(labels.stale_resolve[2]);expect((field as HTMLTextAreaElement).value).toBe('');fireEvent.change(field,{target:{value:'New generation draft'}});field.focus();const decode=vi.fn(async()=>null);await act(async()=>old.resolve({status:401,json:decode} as unknown as Response));expect(revoked).not.toHaveBeenCalled();expect(decode).not.toHaveBeenCalled();expect(document.activeElement).toBe(field);expect((field as HTMLTextAreaElement).value).toBe('New generation draft');expect(s.finals).toBe(0)
})
it('editor unmount invalidates preparation recovery but does not discard a newer actual successful final',async()=>{
 const body=deferred<unknown>(),decode=vi.fn(()=>body.promise),last=deferred<Response>(),s=wire('audience_discharge',{status:409,json:decode} as unknown as Response);s.final=last.promise;render(<><button type="button">Outside control</button><Holds cardId={card} seat={seat}/></>);await start('audience_discharge');await waitFor(()=>expect(decode).toHaveBeenCalledTimes(1));const final=await replacement('audience_discharge');fireEvent.click(final);await screen.findByText(PENDING);const outside=screen.getByRole('button',{name:'Outside control'});outside.focus();await act(async()=>body.resolve({detail:'Old cancelled reason'}));expect(screen.queryByRole('button',{name:'Reload holds for a new review'})).toBeNull();expect(screen.getByText(PENDING)).toBeTruthy();s.data.unserved=[];await act(async()=>last.resolve(json(receipt(s.last!))));await screen.findByText('Record returned for this request');expect(document.activeElement).toBe(outside);expect(s.finals).toBe(1);expect(screen.queryByRole('button',{name:labels.audience_discharge[0]})).toBeNull();expect(screen.queryByText('Old cancelled reason')).toBeNull()
})
