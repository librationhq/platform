// The independent fallback attack on pull request 681 (issue 679) at
// bd0f4db566cf64ee6bcd2ccce5207ec389bbaa19. Each case drives the production
// router's report page with fictional fetch replies held open by the case
// (never by the machine's speed), the way a member uses it: she reports A,
// asks for review of A, then sends report B before A's reply is back.
import { act, cleanup, fireEvent, screen, within } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { at, deferred, response } from './FrontDoor.fixture'

const A = 'fictional-ramp-receipt'
const B = 'fictional-sink-receipt'
const question = 'What is wrong with how this was handled?'
const statusLink = "Your report's status"
const heading = 'If someone may be in danger, call 911 now'

afterEach(() => { cleanup(); vi.restoreAllMocks() })

type Held = { appeal: string | null; reply: ReturnType<typeof deferred> }

function report(n: 1 | 2, receipt: string) {
  return { disposition: 'admitted', card_id: `10000000-0000-4000-8000-00000000004${n}`,
    report_id: `10000000-0000-4000-8000-00000000005${n}`, emergency_redirect: false,
    receipt, render_token: `${receipt}-render` }
}

// Every POST to the report door waits until the case releases its reply.
async function openPage() {
  const held: Held[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
    if (url.endsWith('/deflection-rendered')) return response({ sealed: true, already_sealed: false })
    if (url !== '/api/reports' || init?.method !== 'POST') return new Response(null, { status: 404 })
    const body = JSON.parse(String(init.body))
    const reply = deferred()
    held.push({ appeal: body.appeal?.receipt ?? null, reply })
    return reply.promise
  })
  await at('/')
  return held
}

function sendReport(words: string) {
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: words } })
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
}

function appeal(words: string) {
  fireEvent.change(screen.getByLabelText(question), { target: { value: words } })
  fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
}

// The issue's own witness up to the release: A's appeal held, B sent and shown.
async function appealOnAHeldAcrossB(why: string) {
  const held = await openPage()
  sendReport('The fictional ramp needs repair.')
  await act(async () => held[0].reply.resolve(response(report(1, A))))
  appeal(why)
  sendReport('The fictional sink needs repair.')
  await act(async () => held[2].reply.resolve(response(report(2, B))))
  expect(held.map(h => h.appeal)).toEqual([null, A, null])
  expect(screen.getByRole('link', { name: statusLink }).getAttribute('href')).toBe('/r/' + B)
  return held
}

// FINDING BLOCKING. web/src/ReportPage.tsx:221-225 with :369: A's late
// emergency direction is appended after the whole report page (B's form,
// B's "Received." response and B's own contest form), outside <main>, and is
// not focused. ARCHITECTURE.md 5.8 asks that she see the 911 redirect
// "immediately and unmistakably, before any other response"; on main it
// replaced the page. Here a member who wrote that someone is trapped can be
// left reading B's receipt while her direction sits below everything she is
// using. The case also holds what the change got right: her place and draft.
it('puts A’s late emergency direction before B’s own response and leaves her where she is', async () => {
  const held = await appealOnAHeldAcrossB('Someone is trapped at the fictional ramp right now.')
  const why = screen.getByLabelText<HTMLTextAreaElement>(question)
  why.focus()
  fireEvent.change(why, { target: { value: 'The fictional sink was closed wrongly.' } })
  await act(async () => held[1].reply.resolve(response({ disposition: 'appealed',
    report_id: report(1, A).report_id, words: null, emergency_redirect: true })))
  const direction = screen.getByRole('region', { name: heading })
  expect(within(direction).getByRole('link', { name: statusLink }).getAttribute('href')).toBe('/r/' + A)
  const bResponse = document.getElementById('report-status')
  expect(bResponse?.textContent).toContain('Received.')
  expect(direction.compareDocumentPosition(bResponse!) & Node.DOCUMENT_POSITION_FOLLOWING,
    'A’s emergency direction is read after B’s response').toBeTruthy()
  expect(document.activeElement).toBe(why)
  expect(why.value).toBe('The fictional sink was closed wrongly.')
})
