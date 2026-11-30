// The attacker's round one on issue 1047 (with issue 1038), at 9acb24a8: on
// her page, her focus stays on help. Each case drives the production router's
// report page as a member does, with fictional replies held open by the case.
// She moves focus with element.focus(), which fires the same focus events as
// Tab; a pointer press is a click that leaves her keyboard focus where it was,
// as the change's own pointer cases model it ("Some browsers do not move focus
// to a button a pointer presses").
//
// A BLOCKING defect fails plainly. An OPEN defect is `it.fails` (vitest's own
// expected-failure form), with the tree's two mark lines above it. The last
// case is not a defect: it is a passing guard (its comment says why).
import { act, cleanup, fireEvent, screen, within } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { at, deferred, response } from './FrontDoor.fixture'

const A = 'fictional-ramp-receipt'
const B = 'fictional-sink-receipt'
const REPORT_ID: Record<string, string> = { [A]: '10000000-0000-4000-8000-000000000171',
  [B]: '10000000-0000-4000-8000-000000000172' }
const question = 'What is wrong with how this was handled?'

afterEach(() => { cleanup(); vi.restoreAllMocks() })

// Every POST to the report door waits until the case releases its reply.
async function openPage(elevate: boolean) {
  const held: ReturnType<typeof deferred>[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: elevate })
    if (url.endsWith('/deflection-rendered')) return response({ sealed: true, already_sealed: false })
    if (url !== '/api/reports' || init?.method !== 'POST') return new Response(null, { status: 404 })
    const reply = deferred()
    held.push(reply)
    return reply.promise
  })
  await at('/')
  return held
}
const admitted = (receipt: string) => response({ disposition: 'admitted',
  card_id: REPORT_ID[receipt].replace(/7(\d)$/, '8$1'), report_id: REPORT_ID[receipt],
  emergency_redirect: false, receipt, render_token: `${receipt}-render` })
const queuedReport = () => response({ disposition: 'queued', card_id: null, report_id: null,
  emergency_redirect: false, receipt: null, render_token: null })
// She types, and presses "Send report" with a pointer: her keyboard focus stays.
function sendReportByPointer(words: string) {
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: words } })
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
}
const status = () => document.getElementById('report-status')!
function onCallTo(href: string, when: string) {
  const now = document.activeElement
  expect(now, `${when}: she was left on the page's body`).not.toBe(document.body)
  expect(now?.isConnected, `${when}: she is on nothing`).toBe(true)
  expect(now?.getAttribute('href'), `${when}: she is not on ${href}`).toBe(href)
  return now!
}

// Her first report's outcome, and the 911 link in her status she is then on.
const firstOutcomes = {
  'the danger guidance drawn in her status': { elevate: true, settle: (r: ReturnType<typeof deferred>) => r.resolve(admitted(A)),
    link: () => within(status().querySelector<HTMLElement>('.intake-emergency-guidance')!).getByRole('link', { name: '911' }) },
  'the "waiting in line" banner': { elevate: false, settle: (r: ReturnType<typeof deferred>) => r.resolve(queuedReport()),
    link: () => within(status()).getByRole('link', { name: '911' }) },
  'the "could not confirm" banner': { elevate: false, settle: (r: ReturnType<typeof deferred>) => r.reject(Error('fictional reply lost')),
    link: () => within(status()).getByRole('link', { name: '911' }) },
} as const

// FINDING BLOCKING. web/src/ReportPage.tsx:228-277 (submit: its send at :236
// redraws her status) with :123-133 (placeFocus) and :355-360 (the only placement after
// a send, at its completion). She is on a 911 link in her report's status and
// sends her next report by a pointer press. The send removes the surface that
// held her link, and nothing places her until that report completes, so for
// the whole send she is on the page's body and Enter calls nobody, although
// 911 is still on the page (the standing line's; with the guidance shown, the
// guidance drawn again above the form, which is nearer in reading order). The
// rule this change says it completes is not kept: charge decision 1, and the
// description's "What changed" 1 ("When the page removes the telephone link
// she is on ... it now puts her on the link with the same number that is still
// on the page, nearest in reading order to where she was"). Main does the same
// during the send. When the report then completes she is put back on 911,
// through the "last before" branch the description calls unreachable (K4, K5)
// for the two banners.
it.each(Object.keys(firstOutcomes) as (keyof typeof firstOutcomes)[])(
  'on the 911 link of %s, she sends her next report by a pointer press: while it is out and when it lands she is on 911',
  async first => {
    const given = firstOutcomes[first]
    const held = await openPage(given.elevate)
    sendReportByPointer('The fictional ramp needs repair.')
    await act(async () => given.settle(held[0]))
    const call = given.link()
    call.focus()
    expect(document.activeElement).toBe(call)
    sendReportByPointer('The fictional sink needs repair.')
    expect(screen.getByRole('button', { name: 'Sending…' })).toBeTruthy()
    const during = onCallTo('tel:911', 'while her next report is out')
    if (given.elevate) {
      // Nearest in reading order to her place in the status: the guidance
      // drawn again above the form, not the standing line's at the top.
      expect(during.closest('main .intake-emergency-guidance'), 'not the nearest 911').not.toBeNull()
    }
    await act(async () => held[1].resolve(admitted(B)))
    onCallTo('tel:911', 'when her next report is received')
  })

// FINDING OPEN. web/src/ReportPage.tsx:301-307 (appealAgain) with :551-567
// (AppealOutcomeNotice): her retry in an earlier receipt's notice is the same
// "Say this is wrong". Pressed by keyboard, the button leaves the page while the
// retry is out and her focus falls to the page's body, and when the answer
// lands in that notice nothing takes her to it. Issue 1047's title, on the one
// button this change does not cure. Pull request 1040 and this change state it
// as a limit, and main does the same, so nobody is worse off than on main.
// EXPECTED_FAILURE: her retry of an earlier receipt's appeal, pressed by keyboard in that receipt's notice, keeps her focus in that notice while it is out and when its answer lands (issue 1047's "Say this is wrong" in a notice; the stated limit of pull request 1040 and of issue 1047's change)
// EXPECTED_FAILURE_PATH: web/src/ReportPage.tsx
it.fails('she retries A’s appeal by keyboard from A’s notice: while it is out and when its answer lands she is in that notice, never on the page’s body', async () => {
  const held = await openPage(false)
  sendReportByPointer('The fictional ramp needs repair.')
  await act(async () => held[0].resolve(admitted(A)))
  fireEvent.change(screen.getByLabelText(question), { target: { value: 'The fictional ramp is still closed.' } })
  fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
  sendReportByPointer('The fictional sink needs repair.')
  await act(async () => held[1].reject(Error('fictional reply lost')))
  await act(async () => held[2].resolve(admitted(B)))
  const noticeForA = () => [...document.querySelectorAll<HTMLElement>('main .banner')]
    .find(el => !el.closest('[id="report-status"]') && el.querySelector(`a[href="/r/${A}"]`))!
  const retry = within(noticeForA()).getByRole('button', { name: 'Say this is wrong' })
  retry.focus()
  expect(document.activeElement).toBe(retry)
  fireEvent.click(retry)
  expect(document.activeElement, 'while her retry is out she was left on the page’s body').not.toBe(document.body)
  expect(noticeForA().contains(document.activeElement)).toBe(true)
  await act(async () => held[3].resolve(response({ disposition: 'appealed', report_id: REPORT_ID[A],
    words: 'Fictional: your review of the ramp was received.', emergency_redirect: false })))
  expect(noticeForA().textContent).toContain('Fictional: your review of the ramp was received.')
  expect(document.activeElement, 'when its answer landed she was on the page’s body').not.toBe(document.body)
  expect(noticeForA().contains(document.activeElement)).toBe(true)
})

// A PASSING GUARD, not a defect. The description says the fallback's "last
// before" branch is unreachable (K4, K5 survive). It is reached: she is on the
// "waiting in line" banner's 911, her next report's send takes that banner away,
// and when the report is received no 911 follows her place, so the standing
// line's, before it, is the one link with that number still on the page. With
// that branch removed (K5) she lands on her status, as on main, and every case
// committed with the change still passes; this case does not.
it('her next report is received after its send took her status’s 911 away: she is put on the standing line’s 911, not on her status', async () => {
  const held = await openPage(false)
  sendReportByPointer('The fictional ramp needs repair.')
  await act(async () => held[0].resolve(queuedReport()))
  within(status()).getByRole('link', { name: '911' }).focus()
  sendReportByPointer('The fictional sink needs repair.')
  await act(async () => held[1].resolve(admitted(B)))
  const now = onCallTo('tel:911', 'when her next report is received')
  expect(now.closest('header .safety-line')).not.toBeNull()
})

// A PASSING GUARD, not a defect. Only the answer to the contest on the receipt
// on screen is told in her status, so only it may take her there. An answer
// for A that lands once B is on screen (received, or her send of B failed) is
// told elsewhere, and she is not moved. With either condition dropped (an
// earlier receipt's answer counted as her contest's answer; or "her next report
// failed" not counted as "not shown"), she is taken from where she is to a
// status that does not hold that answer, and every case committed with the
// change still passes; these do not.
it.each(['received', 'failed'] as const)('A’s answer lands after her next report B %s: it does not take her from where she is', async how => {
  const held = await openPage(false)
  sendReportByPointer('The fictional ramp needs repair.')
  await act(async () => held[0].resolve(admitted(A)))
  fireEvent.change(screen.getByLabelText(question), { target: { value: 'The fictional ramp is still closed.' } })
  fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
  sendReportByPointer('The fictional sink needs repair.')
  await act(async () => { if (how === 'received') held[2].resolve(admitted(B)); else held[2].reject(Error('fictional reply lost')) })
  const ask = screen.getByRole('link', { name: 'Ask a person at the campus' })
  ask.focus()
  await act(async () => held[1].resolve(response({ disposition: 'appealed', report_id: REPORT_ID[A],
    words: 'Fictional: your review of the ramp was received.', emergency_redirect: false })))
  expect(status().textContent).not.toContain('Fictional: your review of the ramp was received.')
  expect(document.activeElement).toBe(ask)
})
