import './console-tokens.css'
import './console-shell.css'

import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { createMemoryHistory, RouterProvider } from '@tanstack/react-router'
import type { ReactElement } from 'react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { router } from '../router'
import './ConsoleShell' // before the first test: /console loads it on demand
import { CaseRoom } from './CaseRoom'
import { Dispatch, type OpenDispatch } from './Dispatch'
import { Escalations } from './Escalations'
import { Holds } from './Holds'
import { Ledger, type CardLedger } from './Ledger'
import { Quarantine } from './Quarantine'
import { Storm } from './Storm'

// The placement review exercised quarantine:calm, the shared read warnings,
// and the hold wording. The protected table governs ratification and source
// counts independently of these rendered states.
const wording = {
  calm: 'The machine has destroyed nothing that is still unreconciled.',
  noRecord: 'the read answered with no record',
  fallback: 'the read failed (422)',
  hold: 'The hold is the weight.',
}
type Counts = Partial<Record<keyof typeof wording, number>>
type Slots = Partial<Record<keyof typeof wording, string>>

function inputFace(input: HTMLInputElement): string {
  switch (input.type) {
    case 'button':
    case 'reset':
    case 'submit':
      return input.value
    case 'email':
    case 'number':
    case 'search':
    case 'tel':
    case 'text':
    case 'url':
      return input.value || input.placeholder
    case 'password':
      return input.value ? '' : input.placeholder
    default:
      return ''
  }
}

// Walk the document body for the whole screen so portals count. Keep native
// form field faces and hover titles separate from the continuous text of the page.
// Local notice and hold-note assertions still require visible text in that
// element. Layout, occlusion, CSS-generated content and the accessibility
// tree are outside what this jsdom observer measures.
function displayedText(element: Element, nativeLabels?: string[], omit?: Element): string {
  if (element === omit) return ' '
  const computed = getComputedStyle(element)
  if (computed.display === 'none') return ''
  if (element.tagName === 'BR') return ' '

  if (nativeLabels && computed.visibility === 'visible') {
    const title = element.getAttribute('title')
    if (title) nativeLabels.push(title)
    if (element instanceof HTMLInputElement) nativeLabels.push(inputFace(element))
    if (element instanceof HTMLTextAreaElement) nativeLabels.push(element.value || element.placeholder)
  }

  // A textarea's child text is its initial value. The control draws its live
  // value or placeholder, which was handled above.
  const children = element instanceof HTMLTextAreaElement ? [] : element.childNodes
  let text = ''
  for (const child of children) {
    if (child instanceof Element) {
      text += displayedText(child, nativeLabels, omit)
    } else if (child instanceof Text && computed.visibility === 'visible') {
      text += child.data
    }
  }
  const inline = !computed.display || computed.display.startsWith('inline') || computed.display === 'contents'
  return inline ? text : ` ${text} `
}

function placementCounts(surface: HTMLElement, omit?: Element) {
  const nativeLabels: string[] = []
  const text = displayedText(surface, surface === document.body ? nativeLabels : undefined, omit)
  const runs = [text, ...nativeLabels].map((part) => part.replace(/\s+/gu, ' ').trim())
  return Object.fromEntries(Object.entries(wording).map(([row, copy]) =>
    [row, runs.reduce((sum, part) => sum + part.split(copy).length - 1, 0)] as const))
}

function expectPlacement(surface: HTMLElement, expected: Counts = {}) {
  expect(placementCounts(surface)).toEqual({
    calm: 0, noRecord: 0, fallback: 0, hold: 0, ...expected,
  })
}

const CARD = '11111111-2222-4333-8444-555555555555'
const SEAT = { handle: 'fixture-operator', display_name: 'Fixture Operator' }
const ROOT = `/api/console/cards/${CARD}`
const CUTOFF = '2026-08-13T01:43:03+05:30'
const WHEN = '2026-08-12T20:12:03.000Z'

function answer(path: string, body: unknown, status = 200) {
  return { path, body, status }
}

function mockReads(answers: ReturnType<typeof answer>[]) {
  return vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
    const reply = answers.find(({ path }) => path === String(input))
    if (!reply) throw new Error('Missing fictional response for console read')
    return Response.json(reply.body, { status: reply.status })
  })
}

function mount(panel: ReactElement, ...answers: ReturnType<typeof answer>[]) {
  const request = mockReads(answers)
  return { ...render(<main className="console">{panel}</main>), request }
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
})

async function warning(container: HTMLElement, selector: string) {
  return waitFor(() => {
    const notice = container.querySelector<HTMLElement>(selector)
    if (!notice) throw new Error(`Missing read warning at ${selector}`)
    return notice
  })
}

const CONSOLE = '/console'
const WHOAMI = '/api/console/session/whoami'
const QUARANTINE_READ = '/api/console/quarantine'
const DISPATCH_READ = '/api/console/dispatch'
const QUARANTINE_CALM = 'section.quarantine > p.esccalm'
const QUARANTINE_WARNING = 'section.quarantine > p.escrefused[role="status"]'
const DISPATCH_WEIGHT = 'section.dispatch button[aria-describedby="weight-assign"] + p.wnote#weight-assign'
const LEDGER_WARNING = 'section.ledgrid > div.who'
const CONSOLE_READS = [
  answer(WHOAMI, { ...SEAT, operator_id: 'fixture-operator', tenant_id: 'fixture-campus',
    seat: 'Fixture University (synthetic)' }),
  answer('/api/console/send-posture', { sends_open: true, thrown_by: null, reason: null }),
  answer('/api/console/send-posture/serious-event', {
    active: false, campus_wide_active: false, automation_suspended: false, episodes: [],
    this_seat: { posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] },
  }),
  answer('/api/console/beat-alarm', { page_id: null, raised_at: null, delivery: null, seat_ref: null, hold_scope: null, acknowledged_by: null, acknowledged_at: null, observer_looked_at: null }),
  answer('/api/console/escalations', { escalations: [] }),
  answer(QUARANTINE_READ, { quarantined: [] }),
  answer('/api/console/queue', { rows: [], total: 0, assist_banner: null,
    backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 } }),
  answer(DISPATCH_READ, { pages: [], assignments: [], follow_ups: [] }),
  answer('/api/console/record-requests', { requests: [], floods: [], second_seat: true,
    reference_is: 'Fixture request reference' }),
  answer('/api/console/appeals', { appeals: [] }),
  answer('/api/console/oncall/roster', { revision: null, primary: null, backup: null }),
  answer('/api/console/pages/manual-required', { pages: [], prompt: 'No manual path needed.' }),
  answer('/api/console/retention', {
    active_policy: null, policy_history: [], pending_proposals: [],
    legal_holds: [], clocks: [], can_manage_policy: true, can_manage_holds: true,
    can_manage_person_holds: true,
  }),
]

async function mountConsoleRoute(location: string, ...overrides: ReturnType<typeof answer>[]) {
  const answers = [...overrides, ...CONSOLE_READS]
  const request = mockReads(answers)
  // The shell reads its selected card from window.location.search.
  window.history.replaceState({}, '', location)
  router.update({ history: createMemoryHistory({ initialEntries: [location] }) })
  // Load first so the singleton cannot initially render the previous route.
  await router.load()
  await act(async () => { render(<RouterProvider router={router} />) })
  const [path] = location.split('?')
  expect(router.state.location.pathname).toBe(path)
  expect(router.state.matches.at(-1)).toMatchObject({ fullPath: path, status: 'success' })
  expect(document.querySelector('[data-standing-safety-fallback]')).toBeNull()
  const reads = request.mock.calls.map(([input]) => String(input))
  expect(reads.filter((url) => !answers.some(({ path }) => path === url)), 'Missing fictional console reads').toEqual([])
  return reads
}

function emptyConsoleSlots(reads: string[]): Slots {
  return {
    calm: reads.includes(QUARANTINE_READ) ? QUARANTINE_CALM : undefined,
    hold: reads.includes(DISPATCH_READ) ? DISPATCH_WEIGHT : undefined,
  }
}

function expectRoutePlacement(slots: Slots = {}) {
  // A route under the /console prefix can be a standalone sibling. Only
  // the matched ConsoleShell's own room can contain these sanctioned slots.
  const rooms = router.state.matches.some(({ routeId }) => routeId === CONSOLE)
    ? document.querySelectorAll('main.console > .surface > .room') : []
  expect(rooms.length, 'ConsoleShell rooms').toBeLessThanOrEqual(1)
  const whole = placementCounts(document.body)
  for (const kind of Object.keys(wording) as (keyof typeof wording)[]) {
    const selector = slots[kind]
    const notes = selector ? rooms[0]?.querySelectorAll(`:scope > ${selector}`) : undefined
    expect(notes?.length ?? 0, `sanctioned ${kind} notes`).toBeLessThanOrEqual(1)
    const note = notes?.[0]
    // Omit a note only for its own sentence. Other governed words inside
    // that note, and words anywhere else in the document, remain observable.
    const outside = note ? placementCounts(document.body, note)[kind] : whole[kind]
    expect(outside, `${kind} outside its sanctioned panel`).toBe(0)
    expect(whole[kind], `copies of ${kind}`).toBeLessThanOrEqual(1)
  }
}

describe('registered console initial placement', () => {
  afterEach(() => window.history.replaceState({}, '', '/'))

  // Like the axe route census, use the router's flat index so registration
  // supplies the test path at any depth. These are initial rendered states.
  const paths = [...new Set(Object.values(router.routesById)
    .map(({ fullPath }) => fullPath)
    .filter((path) => path === CONSOLE || path.startsWith(`${CONSOLE}/`)))]

  it('includes the console entry', () => {
    expect(paths).toContain(CONSOLE)
  })

  it.each(paths)('keeps governed wording on its own panels on %s', async (path) => {
    const reads = await mountConsoleRoute(path)
    // The empty successful reads render Quarantine's calm and Dispatch's
    // assign-case consequence. There are no refusal warnings in this state.
    expectRoutePlacement(emptyConsoleSlots(reads))
    if (path === CONSOLE) expectPlacement(document.body, { calm: 1, hold: 1 })
  })

  it('leaves governed placement words absent while signed out', async () => {
    const reads = await mountConsoleRoute(CONSOLE, answer(WHOAMI, null, 401))
    await screen.findByRole('region', { name: 'Operator sign-in' })
    expect(reads).not.toContain(QUARANTINE_READ)
    expectPlacement(document.body)
  })

  it('keeps the Dispatch hold and leaves calm absent when the Quarantine read is denied', async () => {
    await mountConsoleRoute(CONSOLE, answer(QUARANTINE_READ, {}, 403))
    await warning(document.body, QUARANTINE_WARNING)
    expectRoutePlacement({ hold: DISPATCH_WEIGHT })
    expectPlacement(document.body, { hold: 1 })
  })

  it('allows the shared 422 fallback in the refused Quarantine read', async () => {
    await mountConsoleRoute(CONSOLE, answer(QUARANTINE_READ, { detail: [{ type: 'fixture' }] }, 422))
    await warning(document.body, QUARANTINE_WARNING)
    expectRoutePlacement({ fallback: QUARANTINE_WARNING, hold: DISPATCH_WEIGHT })
    expectPlacement(document.body, { fallback: 1, hold: 1 })
  })

  it('allows no-record on the selected card’s Ledger after a null ledger read', async () => {
    const reads = await mountConsoleRoute(`${CONSOLE}?card=${CARD}`,
      answer(`${ROOT}/ledger`, null),
      answer(`${ROOT}/notices`, { card_id: CARD, notices: [] }),
      answer(`${ROOT}/holds`, { card_id: CARD, overlay: 'none', live_overlays: [], unserved: [],
        in_flight: [], open_tasks: [], correction_holds: [], rest_holds: [] }),
      answer(`${ROOT}/late-disposition`, {}, 403),
    )
    await warning(document.body, LEDGER_WARNING)
    expectRoutePlacement({ ...emptyConsoleSlots(reads), noRecord: LEDGER_WARNING })
    expectPlacement(document.body, { calm: 1, noRecord: 1, hold: 1 })
  })
})

const readers = [
  { name: 'CaseRoom', panel: <CaseRoom cardId={CARD} />, path: `${ROOT}/notices`, failure: '.caseroom .who' },
  { name: 'Dispatch', panel: <Dispatch />, path: '/api/console/dispatch', failure: '.dispatch .escrefused' },
  { name: 'Escalations', panel: <Escalations />, path: '/api/console/escalations', failure: '.escalations .escrefused' },
  { name: 'Holds', panel: <Holds cardId={CARD} />, path: `${ROOT}/holds`, failure: '.holds .escrefused' },
  { name: 'Ledger', panel: <Ledger cardId={CARD} />, path: `${ROOT}/ledger`, failure: '.ledgrid > .who' },
  { name: 'Quarantine', panel: <Quarantine />, path: '/api/console/quarantine', failure: '.quarantine .escrefused' },
  { name: 'Storm', panel: <Storm />, path: '/api/console/queue', failure: '.escrefused' },
]

describe('the place of the console read warnings', () => {
  it.each(readers)('$name displays one existing no-record warning', async ({ panel, path, failure }) => {
    const { baseElement, container, request } = mount(panel, answer(path, null))
    const notice = await warning(container, failure)
    expect(request).toHaveBeenCalledExactlyOnceWith(path)
    expectPlacement(baseElement, { noRecord: 1 })
    expectPlacement(notice, { noRecord: 1 })
  })

  it.each(readers)('$name displays one existing fallback on a refused read', async ({ panel, path, failure }) => {
    const { baseElement, container, request } = mount(panel, answer(path, { detail: [{ type: 'fixture' }] }, 422))
    const notice = await warning(container, failure)
    expect(request).toHaveBeenCalledExactlyOnceWith(path)
    expectPlacement(baseElement, { fallback: 1 })
    expectPlacement(notice, { fallback: 1 })
  })

  it('keeps the Quarantine calm on its successful empty read', async () => {
    const { baseElement, container } = mount(<Quarantine />, answer('/api/console/quarantine', { quarantined: [] }))
    const calm = await warning(container, '.esccalm')
    expectPlacement(baseElement, { calm: 1 })
    expectPlacement(calm, { calm: 1 })
  })
})

it('keeps read warnings out of the Ledger cutoff typing and validation states', async () => {
  const current: CardLedger = {
    card_id: CARD,
    entries: [],
    chain: { entries: 0, breaks: 0, first_break: null, at: WHEN, checked: [], unchecked: [] },
  }
  const currentPath = `${ROOT}/ledger`
  const cutoffPath = `${currentPath}/as-recorded?recorded_before=${encodeURIComponent(CUTOFF)}`
  const { baseElement, container, request } = mount(
    <Ledger cardId={CARD} seat={SEAT} />,
    answer(currentPath, current),
    answer(cutoffPath, {}, 422),
  )
  await screen.findByText('Nothing is sealed under this card yet.')
  const field = screen.getByRole('textbox', { name: 'Recorded on or before' })
  const apply = screen.getByRole('button', { name: 'Apply cutoff' })
  expectPlacement(baseElement)

  fireEvent.change(field, { target: { value: '2026-08-13' } })
  expectPlacement(baseElement)
  expect(screen.queryByRole('status')).toBeNull()

  fireEvent.click(apply)
  expect(screen.getByRole('status')).toBeTruthy()
  expectPlacement(baseElement)
  expect(request).toHaveBeenCalledExactlyOnceWith(currentPath)

  fireEvent.change(field, { target: { value: CUTOFF } })
  expectPlacement(baseElement)
  expect(screen.queryByRole('status')).toBeNull()

  fireEvent.click(apply)
  const notice = await warning(container, '.ledgrid > .who')
  expect(request).toHaveBeenLastCalledWith(cutoffPath)
  expectPlacement(baseElement, { fallback: 1 })
  expectPlacement(notice, { fallback: 1 })
})

const ASSIGNMENT = 'aaaaaaaa-0000-4000-8000-000000000001'
const OCCUPIED: OpenDispatch = {
  pages: [{
    page_id: 'bbbbbbbb-0000-4000-8000-000000000001',
    subject_kind: 'escalation_task',
    subject_id: 'cccccccc-0000-4000-8000-000000000001',
    card_id: CARD,
    contact_ref: 'fixture-oncall',
    channel: 'seam',
    sent_at: WHEN,
    ack_deadline: WHEN,
    stale_sealed_at: null,
    manual_required_at: null,
  }],
  assignments: [{
    assignment_id: ASSIGNMENT,
    card_id: CARD,
    assignee_ref: SEAT.handle,
    assigned_at: WHEN,
    ack_deadline: WHEN,
  }],
  follow_ups: [],
}

function expectHoldNote(button: HTMLElement) {
  const note = document.getElementById((button.getAttribute('aria-describedby') ?? '').split(' ').pop() ?? '')
  if (!note) throw new Error('Hold control is missing its linked consequence')
  expectPlacement(note, { hold: 1 })
}

describe('the Dispatch hold placements', () => {
  it('shows only the standing hold on an empty lane with a seat', async () => {
    const empty: OpenDispatch = { pages: [], assignments: [], follow_ups: [] }
    const { baseElement } = mount(<Dispatch seat={SEAT} />, answer('/api/console/dispatch', empty))
    const assign = await screen.findByRole('button', { name: /^Hold to assign the case / })
    expectPlacement(baseElement, { hold: 1 })
    expectHoldNote(assign)
  })

  it.each([
    { handle: SEAT.handle, act: 'Hold to acknowledge the assignment' },
    { handle: 'fixture-another-operator', act: 'Hold to close on their behalf' },
  ])('counts the visible holds with the $act control', async ({ handle, act }) => {
    const { baseElement } = mount(
      <Dispatch seat={{ ...SEAT, handle }} />,
      answer('/api/console/dispatch', OCCUPIED),
    )
    const assignment = await screen.findByRole('button', { name: new RegExp(`${act} `) })
    expectPlacement(baseElement, { hold: 4 })
    expectHoldNote(assignment)
    expectHoldNote(screen.getByRole('button', { name: /Hold to acknowledge the page / }))
    expectHoldNote(screen.getByRole('button', { name: /Hold to reassign / }))
    expectHoldNote(screen.getByRole('button', { name: /^Hold to assign the case / }))
  })
})

it('counts conditionally split text in an open dialog and omits it when closed', () => {
  function Example({ open }: { open: boolean }) {
    const end = 'unreconciled.'
    const start = wording.calm.slice(0, -end.length)
    return (
      <dialog open={open}>
        <p>{start}{open ? <em>{end}</em> : end}</p>
      </dialog>
    )
  }

  const view = render(<Example open={false} />)
  expectPlacement(view.container)
  view.rerender(<Example open />)
  expectPlacement(view.container, { calm: 1 })
})

it('counts native labels only when the operator can read them', () => {
  const suffix = 'unreconciled.'
  const view = render(<>
    <style>{'.hidden-native-label { visibility: hidden; }'}</style>
    <input aria-label="Cutoff" placeholder={wording.noRecord} defaultValue="2026-08-13" />
    <input type="checkbox" value={wording.noRecord} />
    <input type="hidden" value={wording.fallback} title={wording.noRecord} />
    <dialog>
      <input type="button" value={wording.hold} />
    </dialog>
    <label hidden title={wording.noRecord}>Hidden</label>
    <label className="hidden-native-label" title={wording.noRecord}>Hidden</label>
    <label title={wording.fallback}>Current cutoff</label>
    <input type="button" value={wording.hold} />
    <p>{wording.calm.slice(0, -suffix.length)}<em title="Current state">{suffix}</em></p>
  </>)

  expectPlacement(view.baseElement, { calm: 1, fallback: 1, hold: 1 })
  fireEvent.change(screen.getByRole('textbox', { name: 'Cutoff' }), { target: { value: '' } })
  expectPlacement(view.baseElement, { calm: 1, noRecord: 1, fallback: 1, hold: 1 })
})

it.each([
  ['number', '42'],
  ['password', wording.fallback],
])('counts the placeholder only while a %s input is empty', (type, value) => {
  const view = render(<input aria-label="Fixture field" type={type} placeholder={wording.noRecord} />)
  const field = screen.getByLabelText('Fixture field')

  expectPlacement(view.baseElement, { noRecord: 1 })
  fireEvent.change(field, { target: { value } })
  expectPlacement(view.baseElement)
  fireEvent.change(field, { target: { value: '' } })
  expectPlacement(view.baseElement, { noRecord: 1 })
})

it('counts only the live textarea face, once', () => {
  const view = render(<textarea
    aria-label="Fixture reason"
    defaultValue={wording.noRecord}
    placeholder={wording.hold}
  />)
  const field = screen.getByRole('textbox', { name: 'Fixture reason' })

  expectPlacement(view.baseElement, { noRecord: 1 })
  fireEvent.change(field, { target: { value: wording.fallback } })
  expectPlacement(view.baseElement, { fallback: 1 })
  fireEvent.change(field, { target: { value: '' } })
  expectPlacement(view.baseElement, { hold: 1 })
})
