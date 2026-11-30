// The same reviewer's third and last round on issue 679, at pull request
// 1040's head 51b0716c. The case drives the production router's report page
// with fictional replies held open by the case, the way a member uses it:
// with the in-form danger guidance shown, she reports B, asks for review of
// B in words that suggest an emergency, and moves to the guidance's 911 link
// while the answer is out.
import { act, cleanup, fireEvent, screen, within } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { at, deferred, response } from './FrontDoor.fixture'

const B = 'fictional-sink-receipt'
const B_REPORT = '10000000-0000-4000-8000-000000000093'
const heading = 'If someone may be in danger, call 911 now'

afterEach(() => { cleanup(); vi.restoreAllMocks() })

// FINDING OPEN. web/src/ReportPage.tsx:89-105 (placeFocus) with :346-363:
// when the answer to her own appeal on the receipt on screen is an emergency
// direction, the direction replaces the whole page, and the in-form guidance
// inside B's status goes with it. She was on its 911 link; the rule puts her
// back only on the same number in the same surface, and that surface is gone,
// so she lands on the direction's heading and Enter calls nobody, although
// the direction and the standing line both carry 911. This is neither of the
// change's two named exclusions (it is not a completion). Main and pull
// request 681 do the same, so nobody is worse off than on main.
// EXPECTED_FAILURE: when a page her own emergency direction replaces took the telephone link she was on, she is put on a link with the same number that is still on the page (issue 1038's family: the in-form guidance)
// EXPECTED_FAILURE_PATH: web/src/ReportPage.tsx
it.fails('keeps her on a 911 link when her own appeal’s emergency direction replaces the page she was on', async () => {
  const held: ReturnType<typeof deferred>[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    // The posture says to keep the in-form danger guidance shown.
    if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: true })
    if (url.endsWith('/deflection-rendered')) return response({ sealed: true, already_sealed: false })
    if (url !== '/api/reports' || init?.method !== 'POST') return new Response(null, { status: 404 })
    const reply = deferred()
    held.push(reply)
    return reply.promise
  })
  await at('/')
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: 'The fictional sink needs repair.' } })
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  await act(async () => held[0].resolve(response({ disposition: 'admitted', card_id: '10000000-0000-4000-8000-000000000094',
    report_id: B_REPORT, emergency_redirect: false, receipt: B, render_token: B + '-render' })))
  fireEvent.change(screen.getByLabelText('What is wrong with how this was handled?'),
    { target: { value: 'Someone is trapped at the fictional sink right now.' } })
  fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
  const guidance = document.querySelector<HTMLElement>('[id="report-status"] .intake-emergency-guidance')!
  const call = within(guidance).getAllByRole('link', { name: '911' })[0]
  call.focus()
  expect(document.activeElement).toBe(call)
  await act(async () => held[1].resolve(response({ disposition: 'appealed', report_id: B_REPORT,
    words: null, emergency_redirect: true })))
  expect(within(screen.getByRole('main')).getByRole('heading', { name: heading })).toBeTruthy()
  const now = document.activeElement
  expect(now?.isConnected).toBe(true)
  expect(now?.getAttribute('href'), 'the page she was on was replaced and took her off 911').toBe('tel:911')
})
