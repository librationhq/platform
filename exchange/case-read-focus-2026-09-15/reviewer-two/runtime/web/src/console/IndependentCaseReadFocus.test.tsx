import {StrictMode} from 'react'
import {act, cleanup, fireEvent, render, screen, waitFor} from '@testing-library/react'
import {afterEach, expect, it, vi} from 'vitest'
import {CaseRoom} from './CaseRoom'
import {CARD, SEAT, deferred, json, notices, wire} from './noticeReview.fixtures'
import {SESSION_REQUIRED} from './noticeReview'

afterEach(() => {cleanup(); vi.restoreAllMocks()})
function clickFocused(node: HTMLElement) {node.focus(); fireEvent.click(node)}
function frame(seat = SEAT, show = true, outside = true) {
  return <>{outside && <input aria-label="Independent outside draft"/>}{show && <CaseRoom cardId={CARD} seat={seat}/>}</>
}

it('keeps the committed reload control through header and body waits, clearing old editors immediately', async () => {
  const w = wire(), headers = deferred<Response>(), body = deferred<unknown>()
  render(frame())
  const reason = await screen.findByLabelText('Why this notice, in your words')
  fireEvent.change(reason, {target:{value:'A fictional unsent reason.'}})
  const button = screen.getByRole('button', {name:'Reload case'}), section = button.closest('section')
  w.control.hook = () => headers.promise
  clickFocused(button)
  expect(button.isConnected).toBe(true)
  expect(document.activeElement).toBe(button)
  expect(button.closest('section')).toBe(section)
  expect(screen.queryByLabelText('Why this notice, in your words')).toBeNull()
  const response = json(null)
  const decoding = vi.spyOn(response, 'json').mockImplementation(() => body.promise)
  await act(async () => headers.resolve(response))
  await waitFor(() => expect(decoding).toHaveBeenCalledTimes(1))
  expect(button.getAttribute('aria-busy')).toBe('true')
  expect(document.activeElement).toBe(button)
  await act(async () => body.resolve(notices([])))
  await screen.findByText('No notice has been drafted on this card yet.')
  expect(screen.getByRole('button', {name:'Reload case'})).toBe(button)
  expect(button.getAttribute('aria-busy')).toBe('false')
  expect(document.activeElement).toBe(button)
  expect(w.finals()).toHaveLength(0); expect(w.preparations()).toHaveLength(0)
})

it.each(['success', 'malformed'] as const)('an old decoding %s cannot replace a newer failed read or clear its control state', async oldOutcome => {
  const w = wire(), oldBody = deferred<unknown>(), latest = deferred<Response>()
  render(frame()); const reload = await screen.findByRole('button',{name:'Reload case'})
  const oldResponse = json(null), decoding = vi.spyOn(oldResponse,'json').mockImplementation(() => oldBody.promise)
  let reads = 0
  w.control.hook = () => ++reads === 1 ? oldResponse : latest.promise
  clickFocused(reload); await waitFor(() => expect(decoding).toHaveBeenCalledTimes(1))
  fireEvent.click(reload); await waitFor(() => expect(reads).toBe(2))
  await act(async () => latest.resolve(json({detail:'Independent latest read failure.'},503)))
  await screen.findByText(/Independent latest read failure/)
  expect(reload.getAttribute('aria-busy')).toBe('false')
  await act(async () => oldBody.resolve(oldOutcome === 'success' ? notices() : {notices:[]}))
  expect(screen.getByText(/Independent latest read failure/)).toBeTruthy()
  expect(screen.queryByRole('heading',{name:'Notice'})).toBeNull()
  expect(screen.getByRole('button',{name:'Reload case'})).toBe(reload)
  expect(document.activeElement).toBe(reload)
  expect(reads).toBe(2); expect(w.finals()).toHaveLength(0)
})

it.each(['display_name', 'seat', 'operator_id', 'tenant_id'] as const)('a change of only actor %s requires a newly materialized visit, including A-B-A', async field => {
  const w = wire(), aRead = deferred<Response>(), bRead = deferred<Response>()
  const view = render(frame()); await screen.findByRole('button',{name:'Reload case'})
  const outside = screen.getByLabelText('Independent outside draft'); outside.focus()
  const next = {...SEAT, [field]: field.endsWith('_id') ? 'eeeeeeee-1111-4111-8111-111111111111' : 'Independent revised actor field'}
  let reads = 0
  w.control.hook = () => ++reads === 1 ? bRead.promise : aRead.promise
  view.rerender(frame(next)); await waitFor(() => expect(reads).toBe(1))
  expect(view.container.querySelector('.caseroom')).toBeNull()
  view.rerender(frame()); await waitFor(() => expect(reads).toBe(2))
  expect(view.container.querySelector('.caseroom')).toBeNull()
  await act(async () => bRead.resolve(json(notices())))
  expect(view.container.querySelector('.caseroom')).toBeNull()
  await act(async () => aRead.resolve(json(notices([]))))
  await screen.findByRole('button',{name:'Reload case'})
  expect(document.activeElement).toBe(outside)
  expect(w.finals()).toHaveLength(0)
})

it('unmount and remount reset materialization; the retired read401 cannot revoke the new instance', async () => {
  const w = wire(), retired = deferred<Response>(), fresh = deferred<Response>(), revoked = vi.fn()
  function host(show: boolean) {return <><input aria-label="Outside"/>{show && <CaseRoom cardId={CARD} seat={SEAT} onUnauthorized={revoked}/>}</>}
  const view = render(host(true)), old = await screen.findByRole('button',{name:'Reload case'})
  let reads = 0
  w.control.hook = () => ++reads === 1 ? retired.promise : fresh.promise
  clickFocused(old); await waitFor(() => expect(reads).toBe(1))
  view.rerender(host(false)); screen.getByLabelText('Outside').focus(); view.rerender(host(true))
  await waitFor(() => expect(reads).toBe(2))
  expect(view.container.querySelector('.caseroom')).toBeNull()
  await act(async () => retired.resolve(json(null,401)))
  expect(revoked).not.toHaveBeenCalled(); expect(view.container.querySelector('.caseroom')).toBeNull()
  await act(async () => fresh.resolve(json(notices([]))))
  const current = await screen.findByRole('button',{name:'Reload case'})
  expect(current).not.toBe(old); expect(document.activeElement).toBe(screen.getByLabelText('Outside'))
  expect(w.finals()).toHaveLength(0)
})

it('repeated explicit public401 reads retain the revoked control without loops or restoring actions', async () => {
  const w = wire(), revoked = vi.fn()
  render(<CaseRoom cardId={CARD} seat={SEAT} onUnauthorized={revoked}/>)
  const reload = await screen.findByRole('button',{name:'Reload case'})
  const initial = w.calls.length
  w.control.hook = () => json(null,401)
  clickFocused(reload); await waitFor(() => expect(revoked).toHaveBeenCalledTimes(1))
  expect(screen.getByText(SESSION_REQUIRED)).toBeTruthy()
  expect(document.activeElement).toBe(reload)
  for (let i = 0; i < 2; i++) {
    const before = w.calls.length
    fireEvent.click(reload)
    await waitFor(() => expect(reload.getAttribute('aria-busy')).toBe('false'))
    expect(w.calls.length).toBe(before + 1)
    expect(document.activeElement).toBe(reload)
  }
  w.control.hook = () => json(notices())
  fireEvent.click(reload); await screen.findByRole('heading',{name:'Notice'})
  expect(screen.queryByRole('button',{name:'Review notice approval'})).toBeNull()
  expect(revoked).toHaveBeenCalledTimes(1)
  expect(w.calls.length).toBe(initial + 4)
  expect(document.activeElement).toBe(reload); expect(w.finals()).toHaveLength(0)
})

it('outside focus removed by React is not reclaimed by the delayed read', async () => {
  const w = wire(), pending = deferred<Response>(), view = render(frame())
  const reload = await screen.findByRole('button',{name:'Reload case'})
  w.control.hook = () => pending.promise; clickFocused(reload)
  screen.getByLabelText('Independent outside draft').focus()
  view.rerender(frame(SEAT,true,false))
  expect(document.activeElement).toBe(document.body)
  await act(async () => pending.resolve(json(notices([]))))
  await screen.findByText('No notice has been drafted on this card yet.')
  expect(document.activeElement).toBe(document.body)
  expect(screen.getByRole('button',{name:'Reload case'})).toBe(reload)
})

it('StrictMode commit/effect replay retains one same-visit reload surface without startup autofocus', async () => {
  const w = wire(), pending = deferred<Response>()
  render(<StrictMode>{frame()}</StrictMode>)
  const outside = screen.getByLabelText('Independent outside draft'); outside.focus()
  const reload = await screen.findByRole('button',{name:'Reload case'})
  expect(document.activeElement).toBe(outside)
  w.control.hook = () => pending.promise; clickFocused(reload)
  expect(screen.getAllByRole('button',{name:'Reload case'})).toEqual([reload])
  expect(document.activeElement).toBe(reload)
  await act(async () => pending.resolve(json(notices([]))))
  await screen.findByText('No notice has been drafted on this card yet.')
  expect(document.activeElement).toBe(reload)
  expect(w.finals()).toHaveLength(0)
})
