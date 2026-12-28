// Issues 1038 and 1047, and the open finding of pull request 1040's review:
// on her page, her focus stays on help. Each case drives the production
// router's report page as a member does, with fictional replies held open by
// the case. She moves focus the way pull request 1040's table does it
// (element.focus(), which fires the same focus events as Tab) and presses a
// button as Enter does (its click).
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { createMemoryHistory, RouterProvider } from '@tanstack/react-router'
import { Profiler } from 'react'
import { afterEach, expect, it, vi } from 'vitest'
import { at, deferred, response } from './FrontDoor.fixture'
import { router } from './router'

const A = 'fictional-ramp-receipt'
const B = 'fictional-sink-receipt'
const REPORT_ID: Record<string, string> = { [A]: '10000000-0000-4000-8000-000000000071',
  [B]: '10000000-0000-4000-8000-000000000072' }
const question = 'What is wrong with how this was handled?'
const heading = 'If someone may be in danger, call 911 now'

afterEach(() => { cleanup(); vi.restoreAllMocks() })

// Every POST to the report door waits until the case releases its reply.
async function openPage(elevate: boolean, onCommit?: () => void) {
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
  if (!onCommit) await at('/')
  else {
    router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
    await router.load()
    render(<Profiler id="page" onRender={onCommit}><RouterProvider router={router} /></Profiler>)
    await waitFor(() => expect(document.querySelector('main')).not.toBeNull())
  }
  return held
}
const admitted = (receipt: string, extra: Record<string, unknown> = {}) => response({ disposition: 'admitted',
  card_id: REPORT_ID[receipt].replace(/7(\d)$/, '8$1'), report_id: REPORT_ID[receipt],
  emergency_redirect: false, receipt, render_token: `${receipt}-render`, ...extra })
const queuedReport = () => response({ disposition: 'queued', card_id: null, report_id: null,
  emergency_redirect: false, receipt: null, render_token: null })
function sendReport(words: string) {
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: words } })
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
}
// Reach a control by focus, as Tab would, and press it, as Enter would.
function press(control: HTMLElement) {
  control.focus()
  expect(document.activeElement).toBe(control)
  fireEvent.click(control)
}
const status = () => document.getElementById('report-status')!
const formGuidance = () => {
  const guidance = document.querySelector<HTMLElement>('main .intake-emergency-guidance')!
  expect(guidance.closest('[id="report-status"]'), 'the guidance is in the form').toBeNull()
  return guidance
}
const standingLine = () => document.querySelector<HTMLElement>('header .safety-line')!
const askLink = () => screen.getByRole('link', { name: 'Ask a person at the campus' })

// ISSUE 1038: with the in-form guidance shown, she sends B and moves to one of
// its telephone links while B is out. Whatever B's reply, she is still on a
// link with that number: the guidance drawn again in B's status, or, where her
// own emergency replaces the page, the direction that replaced it.
const completions = {
  received: () => admitted(B),
  queued: queuedReport,
  failed: null,
  'her own emergency': () => admitted(B, { emergency_redirect: true }),
} as const
const numbers = [['911', 'tel:911'], ['555-0199 (demo)', 'tel:555-0199']] as const
it.each((Object.keys(completions) as (keyof typeof completions)[]).flatMap(how =>
  numbers.map(([name, href]) => [name, how, href] as const)))(
  'issue 1038: on the in-form guidance’s %s link, when her report completes (%s) she is still on that number',
  async (name, how, href) => {
    const held = await openPage(true)
    sendReport('The fictional sink needs repair.')
    const call = within(formGuidance()).getByRole('link', { name })
    call.focus()
    expect(document.activeElement).toBe(call)
    const reply = completions[how]
    await act(async () => { if (reply) held[0].resolve(reply()); else held[0].reject(Error('fictional reply lost')) })
    const now = document.activeElement
    expect(now?.isConnected, 'she is on nothing').toBe(true)
    expect(now?.getAttribute('href'), `B ${how} took her off ${href}`).toBe(href)
    // Nearest in reading order to where she was.
    expect(now?.closest(how === 'her own emergency' ? 'main.deflection' : 'main .intake-emergency-guidance')).not.toBeNull()
  })

// The rule's negative: a link she left on purpose is not given back to her.
it('she Tabbed from the in-form guidance’s 911 to "Ask a person" just before her report completed: she is put on its status, not back on 911', async () => {
  const held = await openPage(true)
  sendReport('The fictional sink needs repair.')
  within(formGuidance()).getByRole('link', { name: '911' }).focus()
  askLink().focus()
  await act(async () => held[0].resolve(admitted(B)))
  expect(document.activeElement).toBe(status())
})
it('she moved from the in-form guidance’s 911 to its Campus Safety number just before her report completed: she is on that number, not on 911', async () => {
  const held = await openPage(true)
  sendReport('The fictional sink needs repair.')
  within(formGuidance()).getByRole('link', { name: '911' }).focus()
  within(formGuidance()).getByRole('link', { name: '555-0199 (demo)' }).focus()
  await act(async () => held[0].resolve(admitted(B)))
  expect(document.activeElement?.getAttribute('href')).toBe('tel:555-0199')
  expect(document.activeElement?.closest('[id="report-status"] .intake-emergency-guidance')).not.toBeNull()
})

// ISSUE 1047: she says "this is wrong" by keyboard. While it is out she is on
// her report's status, where its answer will be told; when it lands she is on
// that answer, or on the direction an emergency answer puts in place of the page.
async function contestByKeyboard(held: ReturnType<typeof deferred>[], why = 'The fictional ramp is still closed.') {
  sendReport('The fictional ramp needs repair.')
  await act(async () => held[0].resolve(admitted(A)))
  const field = screen.getByLabelText<HTMLTextAreaElement>(question)
  field.focus()
  fireEvent.change(field, { target: { value: why } })
  press(screen.getByRole('button', { name: 'Say this is wrong' }))
}
const answers = {
  received: () => response({ disposition: 'appealed', report_id: REPORT_ID[A],
    words: 'Fictional: you said this was wrong.', mark: 'DRAFT, not locked', emergency_redirect: false }),
  queued: () => response({ disposition: 'queued', report_id: null, receipt: null, words: null,
    emergency_redirect: false }),
  lost: null,
  emergency: () => response({ disposition: 'appealed', report_id: REPORT_ID[A], words: null,
    emergency_redirect: true }),
} as const
it.each(Object.keys(answers) as (keyof typeof answers)[])(
  'issue 1047: she says this is wrong by keyboard; while it is out she is on her status, and its answer (%s) takes her to it',
  async how => {
    const held = await openPage(false)
    await contestByKeyboard(held)
    expect(document.activeElement, 'she was left on the page’s body').not.toBe(document.body)
    expect(document.activeElement).toBe(status())
    const reply = answers[how]
    await act(async () => { if (reply) held[1].resolve(reply()); else held[1].reject(Error('fictional reply lost')) })
    if (how === 'emergency') {
      expect(document.activeElement).toBe(within(screen.getByRole('main')).getByRole('heading', { name: heading }))
      return
    }
    expect(document.activeElement).toBe(status())
    if (how === 'received') expect(status().textContent).toContain('Fictional: you said this was wrong.')
    if (how === 'lost') expect(status().textContent).toContain('We could not confirm that we received your request for review.')
    if (how === 'queued') expect(screen.queryByLabelText(question)).toBeNull()
  })

it.each(['received', 'queued', 'lost'] as const)('issue 1047: she moved to "Ask a person" while her appeal was out: its answer (%s) takes her to her status', async how => {
  const held = await openPage(false)
  await contestByKeyboard(held)
  askLink().focus()
  const reply = answers[how]
  await act(async () => { if (reply) held[1].resolve(reply()); else held[1].reject(Error('fictional reply lost')) })
  expect(document.activeElement).toBe(status())
})

it('issue 1047, under the rule: she moved to the standing line’s 911 while her appeal was out, and stays on it', async () => {
  const held = await openPage(false)
  await contestByKeyboard(held)
  const call = within(standingLine()).getByRole('link', { name: '911' })
  call.focus()
  await act(async () => held[1].resolve(answers.received()))
  expect(document.activeElement).toBe(call)
})

it('issue 1047, under the rule: she started typing a new report while her appeal was out, and stays in it', async () => {
  const held = await openPage(false)
  await contestByKeyboard(held)
  const field = screen.getByLabelText<HTMLTextAreaElement>('What is happening, and where?')
  field.focus()
  fireEvent.change(field, { target: { value: 'The fictional door is jammed.' } })
  await act(async () => held[1].reject(Error('fictional reply lost')))
  expect(document.activeElement).toBe(field)
  expect(field.value).toBe('The fictional door is jammed.')
})

it('issue 1047, under the rule: pressed by a pointer while her keyboard stays on 911, sending and its answer leave her there', async () => {
  const held = await openPage(false)
  sendReport('The fictional ramp needs repair.')
  await act(async () => held[0].resolve(admitted(A)))
  fireEvent.change(screen.getByLabelText(question), { target: { value: 'The fictional ramp is still closed.' } })
  const call = within(standingLine()).getByRole('link', { name: '911' })
  call.focus()
  // Some browsers do not move focus to a button a pointer presses.
  fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
  expect(document.activeElement).toBe(call)
  await act(async () => held[1].resolve(answers.received()))
  expect(document.activeElement).toBe(call)
})

it('issue 1047: pressed by a pointer while she is still in the field she wrote it in, she is not left on the page’s body', async () => {
  const held = await openPage(false)
  sendReport('The fictional ramp needs repair.')
  await act(async () => held[0].resolve(admitted(A)))
  const field = screen.getByLabelText<HTMLTextAreaElement>(question)
  field.focus()
  fireEvent.change(field, { target: { value: 'The fictional ramp is still closed.' } })
  // Some browsers leave focus in the field when a pointer presses a button.
  fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
  expect(document.activeElement).toBe(status())
  await act(async () => held[1].resolve(answers.received()))
  expect(document.activeElement).toBe(status())
})

it('issue 1047: an answer that lands while her next report is out is not shown, and does not move her', async () => {
  const held = await openPage(false)
  await contestByKeyboard(held)
  sendReport('The fictional sink needs repair.')
  askLink().focus()
  await act(async () => held[1].resolve(answers.received()))
  expect(document.activeElement).toBe(askLink())
})

// The attack's round one: her next report's send takes away her status, and
// with it the 911 of a "waiting in line" banner. A link she left on purpose
// before the send is not given back to her, and the send moves nobody else.
it('she Tabbed from the "waiting in line" banner’s 911 to "Ask a person", then sent her next report by a pointer press: she stays on "Ask a person"', async () => {
  const held = await openPage(false)
  sendReport('The fictional ramp needs repair.')
  await act(async () => held[0].resolve(queuedReport()))
  within(status()).getByRole('link', { name: '911' }).focus()
  askLink().focus()
  sendReport('The fictional sink needs repair.')
  expect(screen.getByRole('button', { name: 'Sending…' })).toBeTruthy()
  expect(document.activeElement).toBe(askLink())
})

// Her retry in an earlier receipt's notice takes her to that notice by the
// page's rule: pressed by a pointer while her keyboard stays on 911, she stays.
it('her retry of A’s appeal in A’s notice, pressed by a pointer while her keyboard stays on 911, leaves her on 911 while it is out and when it lands', async () => {
  const held = await openPage(false)
  sendReport('The fictional ramp needs repair.')
  await act(async () => held[0].resolve(admitted(A)))
  fireEvent.change(screen.getByLabelText(question), { target: { value: 'The fictional ramp is still closed.' } })
  fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
  sendReport('The fictional sink needs repair.')
  await act(async () => held[1].reject(Error('fictional reply lost')))
  await act(async () => held[2].resolve(admitted(B)))
  const call = within(standingLine()).getByRole('link', { name: '911' })
  call.focus()
  const noticeForA = [...document.querySelectorAll<HTMLElement>('main .banner')]
    .find(el => !el.closest('[id="report-status"]') && el.querySelector(`a[href="/r/${A}"]`))!
  fireEvent.click(within(noticeForA).getByRole('button', { name: 'Say this is wrong' }))
  expect(document.activeElement).toBe(call)
  await act(async () => held[3].resolve(answers.received()))
  expect(document.activeElement).toBe(call)
})

// She presses her retry the moment its notice is drawn, before the page's own
// passive effects have placed her on that notice: the retry's notice takes its
// place, and she must be on it, not on the page's body.
it('her retry of A’s appeal, pressed at the commit that draws A’s notice, leaves her on the notice of that retry', async () => {
  let pressed = false
  const retry = () => [...document.querySelectorAll<HTMLButtonElement>('main .banner button')]
    .find(el => el.dataset.actionKey === `appeal-retry:${A}`)
  const held = await openPage(false, () => {
    const button = retry()
    if (pressed || !button) return
    pressed = true
    button.focus()
    button.click()
  })
  sendReport('The fictional ramp needs repair.')
  await act(async () => held[0].resolve(admitted(A)))
  sendReport('The fictional sink needs repair.')
  await act(async () => held[1].reject(Error('fictional reply lost')))
  fireEvent.change(screen.getByLabelText(question), { target: { value: 'The fictional ramp is still closed.' } })
  fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
  await act(async () => held[2].reject(Error('fictional reply lost')))
  expect(pressed).toBe(true)
  expect(held).toHaveLength(4)
  expect(document.activeElement).not.toBe(document.body)
  await act(async () => held[3].reject(Error('fictional reply lost')))
  expect(document.activeElement).toBe(retry()!.closest('.banner'))
})
