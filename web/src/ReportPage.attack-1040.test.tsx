// The same reviewer's return attack on issue 679, at the cure of pull
// request 681's round one (pull request 1040, head ad330f82). Each case drives
// the production router's report page with fictional replies held open by the
// case, the way a member uses it: she reports A, asks for review of A in words
// that suggest an emergency, then sends report B before A's reply is back.
import { act, cleanup, fireEvent, screen, within } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { at, deferred, response } from './FrontDoor.fixture'

const A = 'fictional-ramp-receipt'
const A_REPORT = '10000000-0000-4000-8000-000000000091'
const question = 'What is wrong with how this was handled?'
const statusLink = "Your report's status"
const heading = 'If someone may be in danger, call 911 now'

afterEach(() => { cleanup(); vi.restoreAllMocks() })

// Every POST to the report door waits until the case releases its reply.
async function openPage() {
  const held: ReturnType<typeof deferred>[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
    if (url.endsWith('/deflection-rendered')) return response({ sealed: true, already_sealed: false })
    if (url !== '/api/reports' || init?.method !== 'POST') return new Response(null, { status: 404 })
    const reply = deferred()
    held.push(reply)
    return reply.promise
  })
  await at('/')
  return held
}

function sendReport(words: string) {
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: words } })
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
}

// FINDING BLOCKING. web/src/ReportPage.tsx:70-72 with :524: a late emergency
// direction for an earlier receipt takes focus unless she is typing or inside
// a warning or the standing line. The 911 link in B's own status (the failed
// report's "If anyone is in danger, call 911 now", the queued report's "or
// 911 if anyone is in danger") is neither, so A's direction moves her off it
// while she is about to call: Enter then lands on a heading and calls nobody.
// This is round one's blocking harm, which the cure made reachable again: on
// the carried change and on main her focus stayed on that link. The case also
// holds what the cure got right: A's direction is still read first.
it.each(['failed', 'queued'] as const)('keeps her on the 911 link in B’s %s status when A’s late emergency direction arrives', async kind => {
  const held = await openPage()
  sendReport('The fictional ramp needs repair.')
  await act(async () => held[0].resolve(response({ disposition: 'admitted', card_id: '10000000-0000-4000-8000-000000000092',
    report_id: A_REPORT, emergency_redirect: false, receipt: A, render_token: A + '-render' })))
  fireEvent.change(screen.getByLabelText(question), { target: { value: 'Someone is trapped at the fictional ramp right now.' } })
  fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
  sendReport('The fictional sink needs repair.')
  await act(async () => {
    if (kind === 'failed') held[2].reject(Error('fictional connection ended'))
    else held[2].resolve(response({ disposition: 'queued', card_id: null, report_id: null,
      emergency_redirect: false, receipt: null, render_token: null }))
  })
  const bStatus = document.getElementById('report-status')!
  const call = within(bStatus).getByRole('link', { name: '911' })
  expect(call.getAttribute('href')).toBe('tel:911')
  call.focus()
  expect(document.activeElement).toBe(call)
  await act(async () => held[1].resolve(response({ disposition: 'appealed', report_id: A_REPORT,
    words: null, emergency_redirect: true })))
  const direction = screen.getByRole('region', { name: heading })
  expect(within(direction).getByRole('link', { name: statusLink }).getAttribute('href')).toBe('/r/' + A)
  expect(direction.compareDocumentPosition(bStatus) & Node.DOCUMENT_POSITION_FOLLOWING,
    'A’s direction is still read before B’s status').toBeTruthy()
  expect(call.isConnected).toBe(true)
  expect(document.activeElement, 'A’s late direction took her off the 911 link').toBe(call)
})
