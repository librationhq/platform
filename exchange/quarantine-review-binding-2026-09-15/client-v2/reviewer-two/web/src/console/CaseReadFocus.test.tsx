import {act, cleanup, fireEvent, render, screen, waitFor} from '@testing-library/react'
import {afterEach, expect, it, vi} from 'vitest'
import {CaseRoom} from './CaseRoom'
import {ConsoleShell} from './ConsoleShell'
import {CARD, CARD2, SEAT, deferred, json, notice, notices, wire} from './noticeReview.fixtures'
import {ACTOR, posture} from './freezeFixtures'
import {SESSION_REQUIRED, UNKNOWN} from './noticeReview'

const REASON = 'Why this notice, in your words'
const outcomeNames = ['success', 'server error', 'malformed', 'unauthorized', 'network error'] as const
type Outcome = typeof outcomeNames[number]
async function settle(p: ReturnType<typeof deferred<Response>>, outcome: Outcome) {
  await act(async () => {
    if (outcome === 'network error') p.reject(new Error('Fictional connection failure.'))
    else p.resolve(outcome === 'success' ? json(notices([])) : outcome === 'server error'
      ? json({detail:'Fictional service unavailable.'}, 503) : outcome === 'unauthorized'
      ? json(null, 401) : json({card_id:CARD, notices:[{state:'draft'}]}))
  })
}
function frame(cardId = CARD, seat: typeof SEAT | null = SEAT, sessionVersion = 0) {
  return <><input aria-label="Outside draft"/><CaseRoom cardId={cardId} seat={seat} sessionVersion={sessionVersion}/></>
}
function activate(button: HTMLElement) {
  // A keyboard/pointer activation reaches native click after focus. fireEvent
  // alone does not supply browser focus, so establish it explicitly here.
  button.focus(); fireEvent.click(button)
}
afterEach(() => {cleanup(); vi.restoreAllMocks(); window.history.replaceState({}, '', '/')})

it.each((['data', 'error'] as const).flatMap(initial => outcomeNames.map(outcome => ({initial, outcome}))))(
  '$initial reload retains the same focused control through delayed $outcome', async ({initial, outcome}) => {
    const w = wire(), pending = deferred<Response>(), unauthorized = vi.fn()
    if (initial === 'error') w.control.hook = () => json({detail:'Fictional first read failure.'},503)
    render(<CaseRoom cardId={CARD} seat={SEAT} onUnauthorized={unauthorized}/>)
    const reload = await screen.findByRole('button', {name:'Reload case'})
    const surface = reload.closest('section')
    w.control.hook = (_url, init) => !init?.method ? pending.promise : undefined
    activate(reload)
    expect.soft(reload.isConnected).toBe(true)
    expect.soft(document.activeElement).toBe(reload)
    expect(screen.getByRole('button', {name:'Reload case'})).toBe(reload)
    expect(reload.closest('section')).toBe(surface)
    expect(reload.getAttribute('aria-busy')).toBe('true')
    expect(screen.queryByRole('heading', {name:'Notice'})).toBeNull()
    expect(screen.queryByRole('button', {name:'Review notice approval'})).toBeNull()
    await settle(pending, outcome)
    await waitFor(() => expect(reload.getAttribute('aria-busy')).toBe('false'))
    expect(screen.getByRole('button', {name:'Reload case'})).toBe(reload)
    expect(document.activeElement).toBe(reload)
    if (outcome === 'success') await screen.findByText('No notice has been drafted on this card yet.')
    if (outcome === 'unauthorized') {expect(unauthorized).toHaveBeenCalledTimes(1); expect(screen.getByText(SESSION_REQUIRED)).toBeTruthy()}
    expect(w.finals()).toHaveLength(0); expect(w.preparations()).toHaveLength(0)
  })

it.each(['success', 'server error', 'malformed', 'unauthorized'] as const)(
  'a delayed %s never reclaims focus after the person moves outside', async outcome => {
    const w = wire(), pending = deferred<Response>(); render(frame())
    const reload = await screen.findByRole('button', {name:'Reload case'})
    w.control.hook = () => pending.promise; activate(reload)
    const outside = screen.getByLabelText('Outside draft'); outside.focus()
    fireEvent.change(outside, {target:{value:'Keep this unfinished thought.'}})
    await settle(pending, outcome)
    expect(document.activeElement).toBe(outside)
    expect((outside as HTMLInputElement).value).toBe('Keep this unfinished thought.')
    expect(w.finals()).toHaveLength(0)
  })

it('two deliberate rereads keep one control and ignore an older401 after the second read starts', async () => {
  const w = wire(), first = deferred<Response>(), second = deferred<Response>(), unauthorized = vi.fn()
  render(<CaseRoom cardId={CARD} seat={SEAT} onUnauthorized={unauthorized}/>)
  const reload = await screen.findByRole('button', {name:'Reload case'})
  let reads = 0
  w.control.hook = (_url, init) => !init?.method ? (++reads === 1 ? first.promise : second.promise) : undefined
  activate(reload); await waitFor(() => expect(reads).toBe(1))
  fireEvent.click(screen.getByRole('button', {name:'Reload case'})); await waitFor(() => expect(reads).toBe(2))
  await act(async () => first.resolve(json(null,401)))
  expect(unauthorized).not.toHaveBeenCalled(); expect(reload.getAttribute('aria-busy')).toBe('true')
  expect(document.activeElement).toBe(reload); expect(screen.queryByRole('heading', {name:'Notice'})).toBeNull()
  await act(async () => second.resolve(json(notices())))
  await screen.findByRole('heading', {name:'Notice'})
  expect(reload.getAttribute('aria-busy')).toBe('false'); expect(document.activeElement).toBe(reload)
  expect(w.calls.filter(c => !c.init?.method)).toHaveLength(3); expect(w.finals()).toHaveLength(0)
})

it('the first load still materializes only after its response, without taking focus', async () => {
  const pending = deferred<Response>(); vi.spyOn(globalThis,'fetch').mockReturnValue(pending.promise)
  const view = render(frame()); screen.getByLabelText('Outside draft').focus()
  expect(view.container.querySelector('.caseroom')).toBeNull()
  expect(screen.queryByRole('button', {name:'Reload case'})).toBeNull()
  await act(async () => pending.resolve(json(notices())))
  await screen.findByRole('button', {name:'Reload case'})
  expect(document.activeElement).toBe(screen.getByLabelText('Outside draft'))
})

it.each(['card', 'actor', 'session generation'] as const)(
  'a new %s visit cannot reuse the prior surface or a late read during A-B-A navigation', async kind => {
    const w = wire(); const view = render(frame()); await screen.findByRole('button', {name:'Reload case'})
    const pendingB = deferred<Response>(), pendingA = deferred<Response>(); let reads = 0
    w.control.hook = () => ++reads === 1 ? pendingB.promise : pendingA.promise
    const outside = screen.getByLabelText('Outside draft'); outside.focus()
    view.rerender(frame(kind === 'card' ? CARD2 : CARD, kind === 'actor' ? {...SEAT, handle:'revised-example', display_name:'Revised Example'} : SEAT, kind === 'session generation' ? 1 : 0))
    await waitFor(() => expect(reads).toBe(1)); expect(view.container.querySelector('.caseroom')).toBeNull()
    view.rerender(frame()); await waitFor(() => expect(reads).toBe(2))
    expect(view.container.querySelector('.caseroom')).toBeNull()
    await act(async () => pendingB.resolve(json(notices([notice({words:{source:'notice_columns',body:'Old visit words.',instruction:null,refusal:null}})],kind === 'card' ? CARD2 : CARD))))
    expect(view.container.querySelector('.caseroom')).toBeNull(); expect(screen.queryByText('Old visit words.')).toBeNull()
    await act(async () => pendingA.resolve(json(notices())))
    await screen.findByRole('button', {name:'Reload case'}); expect(document.activeElement).toBe(outside)
    expect(w.finals()).toHaveLength(0)
  })

it('a reload invalidates a prepared action and its detached final control cannot post', async () => {
  const w = wire(), pending = deferred<Response>(); render(frame())
  fireEvent.change(await screen.findByLabelText(REASON), {target:{value:'The reviewed fictional reason.'}})
  fireEvent.click(screen.getByRole('button', {name:'Review notice approval'}))
  const oldFinal = await screen.findByRole('button', {name:'Approve this notice'})
  const reload = screen.getByRole('button', {name:'Reload case'})
  w.control.hook = (_url, init) => !init?.method ? pending.promise : undefined; activate(reload)
  expect(screen.queryByRole('button', {name:'Approve this notice'})).toBeNull()
  fireEvent.click(oldFinal); expect(w.finals()).toHaveLength(0)
  await act(async () => pending.resolve(json(notices())))
  expect((await screen.findByLabelText(REASON) as HTMLInputElement).value).toBe('')
  expect((screen.getByRole('button', {name:'Review notice approval'}) as HTMLButtonElement).disabled).toBe(true)
  expect(document.activeElement).toBe(reload); expect(w.preparations()).toHaveLength(1)
})

it.each(['pending','unknown'] as const)('the %s attempt survives delayed error and successful rereads with no new final', async stage => {
  const w = wire(), final = deferred<Response>(); w.control.hook = url => url.endsWith('/approve') ? final.promise : undefined
  render(frame()); fireEvent.change(await screen.findByLabelText(REASON), {target:{value:'A fictional retained act.'}})
  fireEvent.click(screen.getByRole('button', {name:'Review notice approval'}))
  fireEvent.click(await screen.findByRole('button', {name:'Approve this notice'}))
  if (stage === 'unknown') {await act(async () => final.reject(new Error('Fictional unknown outcome.'))); await screen.findByText(UNKNOWN,{exact:false})}
  const read = deferred<Response>(); w.control.hook = (_url,init) => !init?.method ? read.promise : undefined
  const reload = screen.getByRole('button',{name:'Reload case'}); activate(reload)
  expect(document.activeElement).toBe(reload)
  const message = stage === 'pending' ? 'The notice approval request is in progress.' : UNKNOWN
  expect(screen.getAllByText(message,{exact:false})).toHaveLength(1)
  await act(async () => read.resolve(json({detail:'Fictional read unavailable.'},503)))
  expect(document.activeElement).toBe(reload); expect(screen.getAllByText(message,{exact:false})).toHaveLength(1)
  w.control.hook = undefined; fireEvent.click(reload); await screen.findByRole('heading',{name:'Notice'})
  expect(screen.queryByRole('button',{name:/Review notice/})).toBeNull()
  expect(document.activeElement).toBe(reload); expect(w.finals()).toHaveLength(1)
})

it('a composed current401 clears global authority and keeps an honest Shell recovery focus', async () => {
  const pending = deferred<Response>(); let reread = false, caseReads = 0, posts = 0
  vi.spyOn(globalThis,'fetch').mockImplementation(async (input,init) => {
    const url = String(input); if(init?.method){posts++;throw Error('No action authorized in this fixture')}
    if(url.endsWith('/whoami'))return json(ACTOR)
    if(url.endsWith('/notices')){caseReads++;return reread ? pending.promise : json(notices())}
    if(url.endsWith('/send-posture'))return json(posture())
    if(url.endsWith('/queue'))return json({rows:[],total:0})
    if(url.endsWith('/dispatch'))return json({pages:[],assignments:[]})
    if(url.endsWith('/escalations'))return json({escalations:[]})
    if(url.endsWith('/quarantine'))return json({quarantined:[]})
    if(url.endsWith('/holds'))return json({card_id:CARD,overlay:'none',live_overlays:[],unserved:[],in_flight:[],open_tasks:[]})
    if(url.endsWith('/ledger'))return json({card_id:CARD,entries:[],chain:{entries:0,breaks:0,first_break:null,at:'2026-09-14T12:00:00Z',checked:[],unchecked:[]}})
    throw Error(url)
  })
  window.history.replaceState({},'',`/?card=${CARD}`); render(<ConsoleShell/>); await screen.findByText(ACTOR.seat)
  const reload = await screen.findByRole('button',{name:'Reload case'}); const before = caseReads; reread = true; activate(reload)
  await act(async () => pending.resolve(json(null,401)))
  const recovery = await screen.findByRole('button',{name:'Reload operator session'})
  expect(document.activeElement).toBe(recovery)
  expect(screen.queryByRole('button',{name:'Review notice approval'})).toBeNull()
  expect(screen.queryByRole('button',{name:'Review campus send stop'})).toBeNull()
  expect(caseReads).toBeLessThanOrEqual(before + 2); expect(posts).toBe(0)
})
