// The independent fallback attack on pull request 681 (issue 679) at
// bd0f4db566cf64ee6bcd2ccce5207ec389bbaa19. Each case drives the production
// router's report page with fictional fetch replies held open by the case
// (never by the machine's speed), the way a member uses it: she reports A,
// asks for review of A, then sends report B before A's reply is back.
import { act, cleanup, fireEvent, screen, within } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { at, deferred, response } from './FrontDoor.fixture'
import reviewResponseWords from './review_response_words.json'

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

// FINDING BLOCKING. web/src/ReportPage.tsx:199-202: once B's receipt is shown,
// a reply to her appeal on A that is lost or refused is discarded
// (`if (!current()) return`), and an ordinary success at :199 likewise. She
// is never told that her request for review of A was not received, and A's
// receipt (the link that can contest A again) is no longer on the page, so
// she believes she asked for review while no named human will ever see it.
// Main told her "Not received." (beside the wrong receipt); this change makes
// the loss silent, while its title says delayed appeals are kept with their
// original receipt. The case asks only that the existing words reach her
// tied to A's own receipt link, never to B's.
it.each(['lost', 'refused with a 503'])('tells her that her appeal on A was not received when its reply is %s after B is shown', async how => {
  const held = await appealOnAHeldAcrossB('The fictional ramp is still closed.')
  await act(async () => {
    if (how === 'lost') held[1].reply.reject(Error('fictional connection ended'))
    else held[1].reply.resolve(new Response('{}', { status: 503, headers: { 'Content-Type': 'application/json' } }))
  })
  expect(document.getElementById('report-status')?.textContent).not.toContain(reviewResponseWords.unconfirmed)
  const toldWithA = [...document.body.querySelectorAll('*')].filter(el =>
    (el.textContent ?? '').includes(reviewResponseWords.unconfirmed)
    && el.querySelector(`a[href="/r/${A}"]`) !== null
    && el.querySelector(`a[href="/r/${B}"]`) === null)
  expect(toldWithA.length, 'nothing on the page tells her that her appeal on A was not received').toBeGreaterThan(0)
})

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

// FINDING BLOCKING, by the description's own sentence: "A pending ordinary
// report can complete while a member is using an emergency-guidance control.
// Its completion now keeps focus on that control." web/src/ReportPage.tsx:211
// spares only a control inside a warning (`.deflection`); the standing line
// named "Emergency guidance" loses her focus to B's status, so Enter on the
// 911 link she chose then calls nobody (round one's blocking harm). Main moves
// focus the same way: if the owner narrows that sentence to a warning's own
// controls instead, this case is OPEN and its expected-failure mark waits for
// the exemption at web/src/ReportPage.tsx:211 to cover web/src/SafetyLine.tsx.
it('keeps her on the standing Emergency guidance 911 link when B’s report completes', async () => {
  const held = await openPage()
  sendReport('The fictional ramp needs repair.')
  await act(async () => held[0].reply.resolve(response(report(1, A))))
  sendReport('The fictional sink needs repair.')
  const line = screen.getAllByRole('note', { name: 'Emergency guidance' })[0]
  const call = within(line).getByRole('link', { name: '911' })
  call.focus()
  expect(document.activeElement).toBe(call)
  await act(async () => held[1].reply.resolve(response(report(2, B))))
  expect(document.getElementById('report-status')?.textContent).toContain('Received.')
  expect(document.activeElement, 'the completion moved her off the 911 link').toBe(call)
})
