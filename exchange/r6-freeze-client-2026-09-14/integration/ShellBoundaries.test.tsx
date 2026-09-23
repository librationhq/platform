import {act, cleanup, fireEvent, render, screen, waitFor} from '@testing-library/react'
import {afterEach, expect, it, vi} from 'vitest'
import {ConsoleShell} from '../live-snapshot/web/src/console/ConsoleShell'
import {Dispatch} from '../live-snapshot/web/src/console/Dispatch'
import {ACTOR, RAW, deferred, posture, proposal, response, review} from '../live-snapshot/web/src/console/freezeFixtures'
import {SESSION_REQUIRED} from '../live-snapshot/web/src/console/freezeReview'

afterEach(() => {cleanup(); vi.restoreAllMocks()})
const quarantined = {
  quarantine_id: '00000000-0000-4000-8000-000000000071',
  reason: 'fictional-guarded-quarantine-marker', quarantined_at: '2026-09-14T12:00:00Z',
  source: 'worker', readmittable: false, claimed_channel: null, claimed_tier: null, claimed_lane: null,
}
function wire() {
  let expired = false
  const dispatch401 = deferred<Response>()
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (url.endsWith('/whoami')) return response(ACTOR)
    if (url.endsWith('/send-posture')) return response(posture())
    if (url.endsWith('/freeze-review')) {
      const body = JSON.parse(String(init?.body))
      return response(review(proposal(posture(), ACTOR, body.reason)))
    }
    if (url.endsWith('/freeze')) {expired = true; return response({detail: 'session expired'}, 401)}
    if (url.endsWith('/dispatch')) return expired ? dispatch401.promise : response({pages: [], assignments: []})
    if (url.endsWith('/quarantine')) return expired ? response({detail:'session expired'},401) : response({quarantined:[quarantined]})
    if (url.endsWith('/escalations')) return expired ? response({detail:'session expired'},401) : response({escalations:[]})
    if (url.endsWith('/queue')) return response({rows:[],total:0})
    throw new Error(`Unexpected fixture request: ${url}`)
  })
  return dispatch401
}
async function expireFromCampusAct() {
  const field = await screen.findByRole('textbox', {name:'Why this campus stops, in your words'})
  fireEvent.change(field, {target:{value:RAW}})
  fireEvent.click(screen.getByRole('button', {name:'Review campus send stop'}))
  fireEvent.click(await screen.findByRole('button', {name:'Stop campus sends'}))
  await screen.findByText('the seat could not be read')
}
it('a sibling background401 cannot steal the campus session-recovery focus', async () => {
  const late = wire(); render(<ConsoleShell/>); await expireFromCampusAct()
  const admission = screen.getByText(SESSION_REQUIRED)
  expect(document.activeElement).toBe(admission)
  await act(async () => late.resolve(response({detail:'session expired'},401)))
  expect(document.activeElement).toBe(admission)
})
it('a guarded quarantine row disappears when the parent revokes the acting identity', async () => {
  wire(); render(<ConsoleShell/>)
  await screen.findByText(quarantined.reason)
  await expireFromCampusAct()
  expect(screen.queryByText(quarantined.reason)).toBeNull()
})
it('a signed-out background dispatch read leaves another draft focused', async () => {
  const late = deferred<Response>()
  vi.spyOn(globalThis,'fetch').mockImplementation(() => late.promise)
  render(<><label>Another draft<input aria-label="Another draft"/></label><Dispatch seat={null}/></>)
  const field = screen.getByRole('textbox',{name:'Another draft'}); field.focus()
  fireEvent.change(field,{target:{value:'Keep this fictional draft'}})
  await act(async () => late.resolve(response({detail:'session expired'},401)))
  await waitFor(() => expect(screen.getByRole('status')).toBeTruthy())
  expect(document.activeElement).toBe(field)
})
