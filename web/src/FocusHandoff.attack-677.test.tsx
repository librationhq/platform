// The independent fallback attack on pull request 677 (issues 604 and 605) at
// 2d8aebeb6840b10ec9682a0bf52979353f00f670. Each case drives the production
// router with fictional fetch replies held open by the case (never by the
// machine's speed), the way an operator and a member use the two pages.
import { act, cleanup, fireEvent, screen, within } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { at, deferred, response } from './FrontDoor.fixture'
import './console/ConsoleShell' // before the first test: /console loads it on demand

afterEach(() => { cleanup(); vi.restoreAllMocks() })

const RETIRED = 'The fictional campus signs in through its identity provider.'
const CAMPUS = 'Sign in with your campus account'

// FINDING BLOCKING. web/src/console/ConsoleShell.tsx:180 (:249 on the change
// merged with main) decides whether she is "still using the form" at the
// moment the 410 is read, and :157 (:226) moves focus to the campus link
// later, in an effect after the page has redrawn, without looking at where
// focus is then. A Tab that lands between the two (the 410 has been read, the
// page still shows "Signing in…") reaches the standing 911 link, and the
// effect then pulls her off it. The change says "Someone who moved to another
// control keeps their place"; issue 605 says focus that moved during the
// pending request stays there. In a browser the redraw and the effect run in
// later tasks than the 410's own continuation, so the gap is real there too;
// here act's queue holds the redraw until the case has moved her.
// For a person: an operator who reaches the standing 911 link as the
// retirement answer arrives is moved onto "Sign in with your campus account",
// so her next Enter opens the identity provider instead of calling 911. It is
// the harm #681's round one blocked on the member page: a page's own focus
// move takes her off a link that calls for help.
it('keeps her on the 911 link she reached after the 410 was read and before the page redrew', async () => {
  const reply = deferred()
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
    const path = String(input)
    if (path === '/api/console/session/login') return reply.promise
    return Response.json({}, { status: 401 })
  })
  await at('/console')
  const panel = within(await screen.findByRole('region', { name: 'Operator sign-in' }))
  fireEvent.change(panel.getByLabelText('Operator handle'), { target: { value: 'fictional-seat' } })
  fireEvent.change(panel.getByLabelText('Password'), { target: { value: 'fictional-input' } })
  const submit = panel.getByRole('button', { name: 'Sign in' })
  submit.focus()
  fireEvent.click(submit)
  const call = within(screen.getAllByRole('note', { name: 'Emergency guidance' })[0])
    .getByRole('link', { name: '911' })

  // The retirement answer arrives; its body is held, so the page reads the
  // 410 only when the case releases it.
  let release!: (value: unknown) => void
  const body = new Promise<unknown>((yes) => { release = yes })
  let read = 0
  const retired = new Response(null, { status: 410 })
  Object.defineProperty(retired, 'json', { value: () => { read += 1; return body } })
  await act(async () => { reply.resolve(retired) })
  expect(read, 'the page asked for the 410 body').toBe(1)

  await act(async () => {
    release({ detail: RETIRED })
    // Every microtask (the page's reading of the 410) runs before this timer.
    await new Promise((done) => { setTimeout(done, 0) })
    expect(panel.queryByRole('link', { name: CAMPUS }), 'the page has not redrawn yet').toBeNull()
    expect(panel.getByRole('button', { name: 'Signing in…' }).isConnected).toBe(true)
    // Her Tab lands here.
    call.focus()
  })

  const campus = await panel.findByRole('link', { name: CAMPUS })
  expect(panel.getByRole('status').textContent).toBe(RETIRED)
  expect(campus.getAttribute('href')).toBe('/api/console/session/oidc/start')
  expect(document.activeElement, 'the redraw moved her off the 911 link onto the campus sign-in')
    .toBe(call)
})

// OPEN, not blocking: a fault on main that this change neither touches nor
// makes reachable (its member-page line is in contestIt alone). The earlier
// receipt's notice and its retry exist on main, after this change's base; CI
// runs this file on the change merged with main, where it fails as named.
// web/src/ReportPage.tsx:268-273 (appealAgain) with :511-516: her retry for an
// earlier receipt's appeal, pressed from that receipt's notice, removes the
// button she pressed while the retry is out, and nothing moves her: focus
// falls to the document, the loss issue 604 names for the shown receipt's form.
// For a person: a member who asks again by keyboard for review of an earlier
// report is left nowhere on the page while it is sent, and her next Tab
// starts again from the top of the page.
// Fixed on main by #1092 (6f1cf527): AppealOutcomeNotice takes focus on
// retry, so this witness now runs as a live passing regression test.
it('keeps her somewhere meaningful when her retry for an earlier receipt removes its own button', async () => {
  const held: ReturnType<typeof deferred>[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
    if (url !== '/api/reports' || init?.method !== 'POST') return new Response(null, { status: 404 })
    const reply = deferred()
    held.push(reply)
    return reply.promise
  })
  const report = (n: 1 | 2, receipt: string) => response({ disposition: 'admitted',
    card_id: `10000000-0000-4000-8000-00000000067${n}`, report_id: `10000000-0000-4000-8000-00000000068${n}`,
    emergency_redirect: false, receipt, render_token: `${receipt}-render` })
  const send = (words: string) => {
    fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: words } })
    fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
  }
  await at('/')
  send('The fictional ramp needs repair.')
  await act(async () => held[0].resolve(report(1, 'fictional-677-a')))
  fireEvent.change(screen.getByLabelText('What is wrong with how this was handled?'),
    { target: { value: 'The fictional ramp is still closed.' } })
  fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
  send('The fictional sink needs repair.')
  await act(async () => held[2].resolve(report(2, 'fictional-677-b')))
  await act(async () => held[1].reject(Error('fictional connection ended')))
  const retry = [...document.querySelectorAll<HTMLButtonElement>('button[type="button"]')]
    .find((b) => b.textContent === 'Say this is wrong')!
  retry.focus()
  fireEvent.click(retry)
  expect(held.length, 'her retry went out').toBe(4)
  expect(document.activeElement, 'her retry left her on the document').not.toBe(document.body)
  expect(document.activeElement?.isConnected).toBe(true)
})
