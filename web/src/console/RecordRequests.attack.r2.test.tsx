// Issue 528, the attack's round two: the shield seats' panel. Every act on
// it (an answer, a pass, closing a flood, closing it with the bulk answer)
// is now a hold: a pointer held, or the Space key held, for HOLD_MS. A seat
// who cannot hold one (a screen reader's virtual cursor, a switch, voice
// control: each sends an activation, a click, and holds nothing) must still
// reach the same outcome by an accessible route (ruling 347: WCAG 2.2 AA,
// whose keyboard criterion forbids requiring a specific timing for a
// keystroke). The test activates the answer's control as such a seat does,
// follows any control that activation brings up the same way, and asks
// whether the answer reached the server. Fictional data only.
import { act, fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { HOLD_MS, RecordRequests } from './RecordRequests'

const SEAT = { handle: 'shield-officer' }
const REQUEST = {
  request_id: 'aaaaaaaa-0000-4000-8000-000000000001', reference: 'aaaaaaaa',
  created_at: '2026-11-25T09:00:00+00:00', age_minutes: 30, state: 'waiting',
  routed_to: 'shield_officer', escalated: false, passed_by: null,
  pass_reason: null, interim_class: null, interim_by: null,
  final_class: null, final_by: null,
  words: 'What does the campus hold about me? I lived in fictional Loop Hall.',
  words_removed: false, tripwire: false, flood: null, folded_count: 0, folded: [],
}
const listing = {
  requests: [REQUEST], floods: [], second_seat: true,
  reference_is: 'a reference for finding the request, never proof of identity',
}
const reply = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status })

afterEach(() => {
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('record requests: a seat who cannot hold', () => {
  it('answers her by activation alone, as a screen reader or a switch sends it', async () => {
    const posted: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posted.push(String(input))
        return reply({ answer_class: 'not_proved' })
      }
      return reply(listing)
    })
    render(<RecordRequests seat={SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'),
      { target: { value: 'not_proved' } })
    vi.useFakeTimers()
    const before = new Set(screen.getAllByRole('button'))
    // Issue 1090 names the hold by its request's reference first, then its
    // label whole: anchored on both, this is her request's answer hold, never
    // another request's and never this request's pass or Confirm.
    fireEvent.click(within(article).getByRole('button',
      { name: new RegExp(`^${REQUEST.reference} Hold to record this answer`) }))
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS * 2) })
    for (const next of screen.getAllByRole('button').filter(b => !before.has(b))) {
      fireEvent.click(next)
    }
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS * 2) })
    // A click holds nothing: the hold never starts, Enter is swallowed, and
    // no other control reaches the same answer, so it never reaches her.
    expect(posted.filter(u => u.endsWith('/answer'))).toEqual(
      ['/api/console/record-requests/aaaaaaaa-0000-4000-8000-000000000001/answer'])
  })
})
