/** ONE MOUSE MOVE COSTS THE SAME WITH 10 ROWS OPEN AND WITH 100.
 *
 *  Every drawn hold button of the dispatch lane and of the open appeals used
 *  to listen to the whole window for itself, only to remember where the mouse
 *  last was: 100 open pages, one move, 100 handlers. Now one listener notes
 *  the place for all buttons of a panel.
 *
 *  Ways it can fail, named before the code:
 *    (M1) the work of one move grows with the rows again;
 *    (M2) a listener stays behind when the last hold button is gone, or the
 *         buttons that remain go deaf when another one leaves;
 *    (M3) a button knows a place from before it was drawn, and its confirm
 *         step refuses a click that it takes;
 *    (M4) a button that saw a touch takes the browser's echo of it for the
 *         mouse, or one drawn after the touch loses the mouse move that
 *         follows: the touch was before its time.
 *  Handler runs are counted, never time. */
import { act, cleanup, fireEvent, render, waitFor } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { Appeals, type OpenAppeal } from './Appeals'
import { Dispatch, type DispatchPage } from './Dispatch'

const SEAT = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const id = (kind: string, n: number) =>
  `${kind.repeat(8)}-0000-4000-8000-${String(n).padStart(12, '0')}`

const page = (n: number): DispatchPage => ({
  page_id: id('c', n),
  subject_kind: 'escalation_task',
  subject_id: id('f', n),
  card_id: id('e', n),
  contact_ref: 'oncall-night',
  channel: 'seam',
  sent_at: '2026-12-20T17:00:00.000Z',
  ack_deadline: '2026-12-20T17:30:00.000Z',
  stale_sealed_at: null,
  manual_required_at: null,
})

const appeal = (n: number): OpenAppeal => ({
  appeal_id: id('1', n),
  card_id: id('e', n),
  state: 'routed',
  held_by: SEAT.handle,
  concerns: { report_id: id('2', n), description: 'Fictional contest: the door latch.' },
  opened_at: '2026-12-20T17:10:00.000Z',
  overlay: 'none',
  emergency: false,
  content_withheld: false,
  this_seat: { may_answer: true, may_take_over: false, code: null, message: null },
})

const upTo = <T,>(count: number, row: (n: number) => T) =>
  Array.from({ length: count }, (_, i) => row(i + 1))

/** The window's own listeners, each wrapped in a counter: how many are there
 *  now, and how often one ran. */
type Heard = 'pointermove' | 'pointerdown' | 'mousemove'
let runs: Record<Heard, number>
let there: Record<Heard, number>

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'], now: Date.parse('2026-12-20T18:00:00.000Z') })
  runs = { pointermove: 0, pointerdown: 0, mousemove: 0 }
  there = { pointermove: 0, pointerdown: 0, mousemove: 0 }
  const add = window.addEventListener.bind(window)
  const remove = window.removeEventListener.bind(window)
  // one map per event: the same function may be heard by two of them
  const counted: Record<string, Map<unknown, EventListener>> = {
    pointermove: new Map(), pointerdown: new Map(), mousemove: new Map(),
  }
  vi.spyOn(window, 'addEventListener').mockImplementation(
    (type: string, heard: EventListenerOrEventListenerObject, options?: boolean | AddEventListenerOptions) => {
      if (!Object.hasOwn(runs, type)) { add(type, heard, options); return }
      const run: EventListener = (ev) => {
        runs[type as Heard] += 1
        ;(heard as EventListener)(ev)
      }
      counted[type].set(heard, run)
      there[type as Heard] += 1
      add(type, run, options)
    })
  vi.spyOn(window, 'removeEventListener').mockImplementation(
    (type: string, heard: EventListenerOrEventListenerObject, options?: boolean | EventListenerOptions) => {
      const run = counted[type]?.get(heard)
      if (!run) { remove(type, heard, options); return }
      counted[type].delete(heard)
      there[type as Heard] -= 1
      remove(type, run, options)
    })
})

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

const PANELS = [
  { name: 'open pages', of: 'pages', draw: (key: number) => <Dispatch key={key} seat={SEAT} /> },
  { name: 'open appeals', of: 'appeals',
    draw: (key: number) => <Appeals key={key} seat={SEAT} now={() => Date.now()} /> },
] as const

/** One panel with `count` rows. An act on a row is accepted, and the next read
 *  no longer lists it. `again` draws the panel anew, every button with it. */
async function draw(panel: (typeof PANELS)[number], count: number) {
  const posts: string[] = []
  const left = <T extends object>(rows: T[]) =>
    rows.filter((row) => !posts.some((url) => url.includes(Object.values(row)[0])))
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    if (init?.method === 'POST') posts.push(String(input))
    return new Response(JSON.stringify(init?.method === 'POST' ? {} : {
      pages: left(upTo(count, page)), assignments: [], follow_ups: [],
      appeals: left(upTo(count, appeal)),
    }), { status: 200, headers: { 'Content-Type': 'application/json' } })
  })
  const view = render(<main className="console">{panel.draw(0)}</main>)
  // a row's hold has an id; the lane's assign form, which is no row, has none
  const holds = () => [...view.container.querySelectorAll<HTMLButtonElement>('button.signhold[id]')]
  const drawn = async (rows: number) => {
    await waitFor(() => expect(holds()).toHaveLength(rows))
    await act(async () => {})              // the buttons listen once their effects ran
  }
  await drawn(count)
  return {
    posts, holds, drawn, unmount: view.unmount, container: view.container,
    again: async () => {
      view.rerender(<main className="console">{panel.draw(1)}</main>)
      await drawn(count)
    },
  }
}

const send = (over: Element, type: string, at: { x: number; y: number }, pointerType?: string) => {
  const ev = new MouseEvent(type, { bubbles: true, cancelable: true, clientX: at.x, clientY: at.y })
  if (pointerType) {
    Object.defineProperties(ev, {
      pointerType: { value: pointerType }, pointerId: { value: 1 }, isPrimary: { value: true },
    })
  }
  act(() => { over.dispatchEvent(ev) })
}

/** What a browser sends for one small movement of a mouse over the page. */
function moveOnce(over: Element, at = { x: 215, y: 739 }) {
  runs.pointermove = runs.pointerdown = runs.mousemove = 0
  send(over, 'pointermove', at, 'mouse')
  send(over, 'mousemove', at)
  return { ...runs }
}

const wait = (ms: number) => vi.setSystemTime(Date.now() + ms)

/** Opens the row's confirm step by keyboard, then clicks Confirm with a mouse
 *  that has not moved: refused if this button knows the mouse was there. */
async function confirmWithoutMoving(hold: HTMLButtonElement, at: { x: number; y: number }) {
  openByKeyboard(hold)
  await clickConfirm(hold, at)
}

function openByKeyboard(hold: HTMLButtonElement) {
  const row = hold.closest('.escact') as HTMLElement
  const outcome = row.querySelector('select')
  if (outcome) {
    fireEvent.change(outcome, { target: { value: 'handling_stands' } })
    fireEvent.change(row.querySelector('.reasonin:not(select):not(:disabled)') as Element,
      { target: { value: 'Fictional reason.' } })
    wait(600)
  }
  fireEvent.keyDown(hold, { key: 'Enter' })
}

async function clickConfirm(hold: HTMLButtonElement, at: { x: number; y: number }) {
  const row = hold.closest('.escact') as HTMLElement
  const confirm = [...row.querySelectorAll('.confirmstep button')]
    .find((b) => b.textContent?.startsWith('Confirm')) as HTMLButtonElement
  wait(600)
  send(confirm, 'pointerdown', at, 'mouse')
  send(confirm, 'pointerup', at, 'mouse')
  await act(async () => { fireEvent.click(confirm, { clientX: at.x, clientY: at.y }) })
}

describe.each(PANELS)('the mouse over a long list of $name', (panel) => {
  // A hold with a field above it also listens for the pointer to leave that
  // field (`onDisplacedMove`), one per row and with a rule of its own; that
  // one stays, so `pointermove` is held for the pages, which have none.
  it.each([10, 100])('(M1) runs one handler for one move with %i rows', async (count) => {
    const { container } = await draw(panel, count)
    const { pointermove, mousemove } = moveOnce(container)
    if (panel.of === 'pages') expect({ pointermove, mousemove }).toEqual({ pointermove: 1, mousemove: 1 })
    else expect(mousemove).toBe(1)
  })

  it('(M2) goes on hearing when a row leaves, and stops with the last one', async () => {
    const { container, posts, holds, drawn, unmount } = await draw(panel, 3)
    await confirmWithoutMoving(holds()[0], { x: 600, y: 90 })
    expect(posts).toHaveLength(1)
    await drawn(2)
    expect(moveOnce(container).mousemove).toBe(1)
    await confirmWithoutMoving(holds()[1], { x: 215, y: 739 })
    expect(posts).toHaveLength(1)
    unmount()
    expect(there).toEqual({ pointermove: 0, pointerdown: 0, mousemove: 0 })
  })

  it('(M3) a button drawn under a resting mouse does not know its place', async () => {
    const { container, posts, holds, again } = await draw(panel, 2)
    moveOnce(container)
    await again()
    await confirmWithoutMoving(holds()[0], { x: 215, y: 739 })
    expect(posts).toHaveLength(1)
  })

  it('(M4) a mouse move after a touch is an echo for the buttons that saw the touch', async () => {
    const { container, posts, holds } = await draw(panel, 2)
    send(container, 'pointerdown', { x: 215, y: 739 }, 'touch')
    wait(100)
    send(container, 'mousemove', { x: 215, y: 739 })
    await confirmWithoutMoving(holds()[0], { x: 215, y: 739 })
    expect(posts).toHaveLength(1)
  })

  it('(M4) and it is the mouse for a button drawn since', async () => {
    const { container, posts, holds, again } = await draw(panel, 2)
    send(container, 'pointerdown', { x: 215, y: 739 }, 'touch')
    await again()
    wait(100)
    send(container, 'mousemove', { x: 215, y: 739 })
    await confirmWithoutMoving(holds()[0], { x: 215, y: 739 })
    expect(posts).toHaveLength(0)
  })
})

// Only a page's hold can be pressed that early: an appeal's waits for a choice.
it('(M3) a button pressed before its first effect ran does not know the place either', async () => {
  const { container, posts, holds, again } = await draw(PANELS[0], 2)
  moveOnce(container)
  let pressed: Element | undefined
  const rows = new MutationObserver(() => {      // runs after the drawing, before the effects
    if (pressed || holds().length === 0) return
    pressed = holds()[0]
    pressed.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }))
  })
  rows.observe(container, { childList: true, subtree: true })
  await again()
  rows.disconnect()
  expect(holds()).toContain(pressed)
  await clickConfirm(holds()[0], { x: 215, y: 739 })
  expect(posts).toHaveLength(1)
})
