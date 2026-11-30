// The attacker's confirm round on issue 1047 (with issue 1038), at d41ec6b9: on
// her page, her focus stays on help. Each case drives the production router's
// report page as a member does, with fictional replies held open by the case.
// She moves focus with element.focus(), which fires the same focus events as
// Tab; a pointer press is a click that leaves her keyboard focus where it was,
// as the change's own pointer cases model it.
//
// An OPEN defect is `it.fails` (vitest's own expected-failure form), with the
// tree's two mark lines above it.
import { act, cleanup, fireEvent, screen, within } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { at, deferred, response } from './FrontDoor.fixture'

const A = 'fictional-ramp-receipt'
const REPORT_ID = '10000000-0000-4000-8000-000000000371'
const B = 'fictional-sink-receipt'
const REPORT_ID_B = '10000000-0000-4000-8000-000000000372'

afterEach(() => { cleanup(); vi.restoreAllMocks() })

// Every POST to the report door waits until the case releases its reply. The
// posture asks for the danger guidance, so the form shows it.
async function openPage() {
  const held: ReturnType<typeof deferred>[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: true })
    if (url.endsWith('/deflection-rendered')) return response({ sealed: true, already_sealed: false })
    if (url !== '/api/reports' || init?.method !== 'POST') return new Response(null, { status: 404 })
    const reply = deferred()
    held.push(reply)
    return reply.promise
  })
  await at('/')
  return held
}
const admitted = (receipt: string, report: string) => response({ disposition: 'admitted',
  card_id: report.replace(/7(\d)$/, '8$1'), report_id: report,
  emergency_redirect: false, receipt, render_token: `${receipt}-render` })
// She types, and presses "Send report" with a pointer: her keyboard focus stays.
function sendReportByPointer(words: string) {
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: words } })
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
}
const status = () => document.getElementById('report-status')!
const helpLink = (surface: HTMLElement) => within(surface).getByRole('link', { name: 'Is this an emergency?' })
function onEmergencyHelp(when: string) {
  const now = document.activeElement
  expect(now, `${when}: she was left on the page's body`).not.toBe(document.body)
  expect(now?.isConnected, `${when}: she is on nothing`).toBe(true)
  expect(now?.getAttribute('href'), `${when}: she is not on "Is this an emergency?"`).toBe('/emergency-help')
}

// FINDING OPEN. web/src/ReportPage.tsx:102-135 (sameCall and placeFocus: the
// page gives back only a telephone link it took away) with :362-364 (the send's
// restore) and :365-370 (the completion's placement). The danger guidance
// ("If someone may be in danger") holds three controls: 911, 555-0199 and "Is
// this an emergency?", which opens the emergency guidance. The page's own rule
// (holdsHer, :69-80) counts all three as help: it never moves her off them. When
// her next report's send takes away the guidance drawn in her status, the
// change puts her back on 911 or 555-0199, but on "Is this an emergency?" she is
// left on the page's body for the whole send, though the same control is still
// on the page (the guidance drawn again above the form, and the standing
// line's). Main does the same, and the change's rule names telephone links
// only, so nobody is worse off than on main.
// EXPECTED_FAILURE: the danger guidance's "Is this an emergency?" link she is on, taken away by her next report's send, is given back as its telephone links are (the same control still on the page, nearest in reading order), never the page's body
// EXPECTED_FAILURE_PATH: web/src/ReportPage.tsx
it.fails('on the "Is this an emergency?" link of the guidance drawn in her status, she sends her next report by a pointer press: she stays on that control, never on the page’s body', async () => {
  const held = await openPage()
  sendReportByPointer('The fictional ramp needs repair.')
  await act(async () => held[0].resolve(admitted(A, REPORT_ID)))
  const guidance = status().querySelector<HTMLElement>('.intake-emergency-guidance')!
  const control = helpLink(guidance)
  control.focus()
  expect(document.activeElement).toBe(control)
  sendReportByPointer('The fictional sink needs repair.')
  expect(screen.getByRole('button', { name: 'Sending…' })).toBeTruthy()
  onEmergencyHelp('while her next report is out')
  await act(async () => held[1].resolve(admitted(B, REPORT_ID_B)))
  onEmergencyHelp('when her next report is received')
})
