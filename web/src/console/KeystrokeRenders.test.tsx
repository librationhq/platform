// One keystroke in any console box tells every subscriber of the seat's draft store.
// Retention, Appeals and StaleTasks each drew every one of their rows again for it.
//
// Ways this can fail, each with its witness below:
//   1. typing in another panel's box draws a panel's rows again (React's Profiler counts, never a clock);
//   2. a value the panel reads from the store while rendering changes and the screen keeps the old one;
//   3. a refusal that comes back with IDENTICAL text is not shown, or not announced, the second time;
//   4. a refusal that arrives late, after more typing, is lost, said twice, or focus lands elsewhere;
//   5. a store change between the panel's render and its subscription is missed;
//   6. a seat change, a remount, StrictMode or a replaced store leaves the panel deaf or stale.
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { Profiler, StrictMode, useEffect, useMemo } from 'react'
import type { ReactNode } from 'react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Appeals, type OpenAppeal } from './Appeals'
import { Retention } from './Retention'
import { Drafts, SeatMemoryScope, useDraft, useSeatMemory, type DraftStore } from './session'
import { StaleTasks } from './StaleTasks'

type Seat = { handle: string; display_name?: string }
const DEAN: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const OPS: Seat = { handle: 'ops-lee', display_name: 'Ops Lee' }
const id = (kind: number, n: number) => `${kind}0000000-0000-4000-8000-${String(n).padStart(12, '0')}`
const ROWS = [1, 2, 3]
const OPENED = Date.parse('2026-12-13T16:15:00.000Z')

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })
}

function appeal(n: number, over: Partial<OpenAppeal> = {}): OpenAppeal {
  return {
    appeal_id: id(8, n), card_id: id(3, n), state: 'routed', held_by: DEAN.handle,
    concerns: { report_id: id(4, n), description: 'A fictional question.' },
    opened_at: new Date(OPENED).toISOString(), overlay: 'none', emergency: false,
    this_seat: { may_answer: false, may_take_over: true, code: null, message: null }, ...over,
  }
}

type Panel = {
  name: string
  read: string
  listing: unknown
  /** What this panel shows when its first row's act is answered 409. */
  refusal: string
  /** The seat store's key under which a refusal for a row that is not on screen is kept, and its text. */
  unseen: (store: DraftStore, message: string) => void
  element: (seat: Seat) => ReactNode
  reason: RegExp
  hold: RegExp
}

const PANELS: Panel[] = [
  {
    name: 'Retention',
    read: '/api/console/retention',
    listing: {
      active_policy: null, policy_history: [], pending_proposals: [],
      legal_holds: [{
        hold_id: id(5, 1), scope: { kind: 'card', card_id: id(3, 1) }, placed_by: 'shield-officer',
        placed_at: '2026-12-15T09:00:00+00:00', lifted_at: null,
      }],
      clocks: ROWS.map((n) => ({
        clock_id: id(2, n), card_id: id(3, n), report_id: id(4, n), subject_ref: `report:${id(4, n)}`,
        data_class: 'report_content', policy_ref: 'campus-7y', state: 'running',
        expires_at: '2027-01-10T10:00:00+00:00', shredded: false, open_pauses: [],
      })),
      can_manage_policy: true, can_manage_holds: true, can_manage_person_holds: true,
    },
    refusal: 'That retention action conflicts with the current state. Refresh and review before acting again.',
    unseen: (store, message) => {
      store.setRefusal('retention:refusal:hold:lift:gone', message)
      store.setRefusal('retention:refusal-keys', JSON.stringify({ nextSeq: 1, entries: { 'hold:lift:gone': 1 } }))
    },
    element: (seat) => <Retention seat={seat} />,
    reason: /Why this legal hold is lifted/i,
    hold: /Hold to lift legal hold/i,
  },
  {
    name: 'Appeals',
    read: '/api/console/appeals',
    listing: { appeals: ROWS.map((n) => appeal(n)) },
    refusal: 'Another seat already holds this fictional appeal.',
    unseen: (store, message) => store.setRefusal(
      'appeals:said', JSON.stringify({ gone: { kind: 'stale', act: 'answer', message } })),
    element: (seat) => <Appeals seat={seat} now={() => OPENED + 5 * 60_000} />,
    reason: /Why you are taking this appeal over/i,
    hold: /Hold to take over this appeal/i,
  },
  {
    name: 'StaleTasks',
    read: '/api/console/stale',
    listing: {
      tasks: ROWS.map((n) => ({
        task_id: id(6, n), card_id: id(3, n), kind: 'waiting_card', opened_at: '2026-12-20T18:00:00Z', age_minutes: 120,
      })),
    },
    refusal: 'That fictional clock was already answered.',
    unseen: (store, message) => store.setRefusal('stale:banners', JSON.stringify({
      nextSeq: 1, acted: null, refusals: { gone: { seat: DEAN.handle, taskId: 'gone', message, seq: 1 } },
    })),
    element: (seat) => <StaleTasks seat={seat} />,
    reason: /What you did to answer this clock/i,
    hold: /Hold to answer this clock/i,
  },
]

/** Answers every read with the panel's listing and hands each POST to the test. */
function serve(panel: Panel) {
  const posts: Array<(r: Response) => void> = []
  vi.spyOn(globalThis, 'fetch').mockImplementation((_url, init) => (
    init?.method === 'POST'
      ? new Promise<Response>((answer) => { posts.push(answer) })
      : Promise.resolve(json(panel.listing))
  ))
  return posts
}

function ElsewhereBox() {
  const [value, setValue] = useDraft('elsewhere:reason')
  return <input aria-label="Another panel" value={value} onChange={(e) => setValue(e.target.value)} />
}

type Probe = { commits: number; store: DraftStore | null }

function Console({ panel, probe, seat = DEAN, show = true, before, wrap }: {
  panel: Panel
  probe: Probe
  seat?: Seat
  show?: boolean
  before?: ReactNode
  wrap?: (store: DraftStore) => DraftStore | null
}) {
  const memory = useSeatMemory(seat.handle)
  const store = useMemo(() => (memory && wrap ? wrap(memory) : memory), [memory, wrap])
  probe.store = store
  return (
    <Drafts.Provider value={store}>
      <ElsewhereBox />
      {before}
      <Profiler id={panel.name} onRender={() => { probe.commits += 1 }}>
        {show ? panel.element(seat) : null}
      </Profiler>
    </Drafts.Provider>
  )
}

function type(times: number) {
  const box = screen.getByLabelText<HTMLInputElement>('Another panel')
  for (let i = 0; i < times; i += 1) fireEvent.change(box, { target: { value: `${box.value}x` } })
}

/** Opens StaleTasks (collapsed on arrival) and waits until the panel's rows are drawn. */
async function settle(panel: Panel) {
  if (panel.name === 'StaleTasks') {
    const details = document.querySelector('details') as HTMLDetailsElement
    if (!details.open) {
      details.open = true
      fireEvent(details, new Event('toggle'))
    }
  }
  await waitFor(() => expect(screen.getAllByLabelText(panel.reason).length).toBeGreaterThan(0))
  await act(async () => { await Promise.resolve() })
}

/** Signs the first row's act with the keyboard, so focus starts inside the confirm step. */
function sign(panel: Panel, words: string) {
  fireEvent.change(screen.getAllByLabelText(panel.reason)[0], { target: { value: words } })
  const hold = screen.getAllByRole('button', { name: panel.hold })[0]
  fireEvent.keyDown(hold, { key: 'Enter' })
  const step = document.querySelector('.confirmstep') as HTMLElement
  const confirm = within(step).getByRole('button', { name: /Confirm: / })
  confirm.focus()
  fireEvent.click(confirm)
}

/** How many live regions carry `text`, each time that number changes. */
function heard(text: string) {
  const live = () => [...document.querySelectorAll('[role="status"]')].filter((el) => el.textContent?.includes(text)).length
  const said = [live()]
  const watch = new MutationObserver(() => {
    const n = live()
    if (n !== said[said.length - 1]) said.push(n)
  })
  watch.observe(document.body, { childList: true, subtree: true, characterData: true })
  return said
}

async function answer(posts: Array<(r: Response) => void>, nth: number, r: Response) {
  await waitFor(() => expect(posts.length).toBeGreaterThan(nth))
  await act(async () => { posts[nth](r) })
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
})

for (const strict of [false, true]) {
  const show = (ui: ReactNode) => render(
    strict ? <StrictMode><SeatMemoryScope>{ui}</SeatMemoryScope></StrictMode> : <SeatMemoryScope>{ui}</SeatMemoryScope>,
  )
  describe.each(PANELS)(`$name and a keystroke in another panel${strict ? ' (StrictMode)' : ''}`, (panel) => {
    it('draws nothing again while she types elsewhere', async () => {
      serve(panel)
      const probe: Probe = { commits: 0, store: null }
      show(<Console panel={panel} probe={probe} />)
      await settle(panel)
      // the first equal value set after an update costs React one pass that draws nothing
      type(1)
      probe.commits = 0
      type(10)
      expect(screen.getByLabelText<HTMLInputElement>('Another panel').value).toBe('x'.repeat(11))
      expect(probe.commits).toBe(0)
    })

    it('draws again when ANY value it reads from the store while rendering changes', async () => {
      serve(panel)
      const probe: Probe = { commits: 0, store: null }
      const reads = new Set<string>()
      const wrap = (store: DraftStore): DraftStore => ({
        ...store, refusal: (key) => { reads.add(key); return store.refusal(key) },
      })
      show(<Console panel={panel} probe={probe} wrap={wrap} />)
      await settle(panel)
      // with a refusal on screen whose row is gone: its own slot is read as well
      act(() => { panel.unseen(probe.store as DraftStore, 'Kept for a row that is gone.') })
      expect(screen.getAllByText('Kept for a row that is gone.')).toHaveLength(1)
      const keys = [...reads]
      const deaf: string[] = []
      for (const key of keys) {
        // changed, then put back: a session check clears one refusal and touches nothing else
        for (const value of ['A changed fictional value.', (probe.store as DraftStore).refusal(key)]) {
          probe.commits = 0
          act(() => { probe.store?.setRefusal(key, value) })
          if (probe.commits === 0) deaf.push(`${key} -> ${value}`)
        }
      }
      expect(deaf).toEqual([])
    })

    it('shows and announces the same refusal again when the act is refused twice in the same words', async () => {
      const posts = serve(panel)
      show(<Console panel={panel} probe={{ commits: 0, store: null }} />)
      await settle(panel)
      const said = heard(panel.refusal)
      sign(panel, 'A fictional reason')
      await answer(posts, 0, json({ detail: panel.refusal }, 409))
      await settle(panel)
      await waitFor(() => expect(said[said.length - 1]).toBe(1))
      const landed = document.activeElement?.textContent
      sign(panel, 'A fictional reason, again')
      await waitFor(() => expect(said[said.length - 1]).toBe(0))
      await answer(posts, 1, json({ detail: panel.refusal }, 409))
      await settle(panel)
      await waitFor(() => expect(said[said.length - 1]).toBe(1))
      expect(said.filter((n, i) => n > (said[i - 1] ?? 0))).toHaveLength(2)
      expect(Math.max(...said)).toBe(1)
      expect(document.activeElement).not.toBe(document.body)
      expect(document.activeElement?.textContent).toBe(landed)
    })

    it('shows a refusal that arrives late, after more typing elsewhere, once', async () => {
      const posts = serve(panel)
      show(<Console panel={panel} probe={{ commits: 0, store: null }} />)
      await settle(panel)
      const said = heard(panel.refusal)
      sign(panel, 'A fictional reason')
      await waitFor(() => expect(posts).toHaveLength(1))
      const box = screen.getByLabelText<HTMLInputElement>('Another panel')
      box.focus()
      type(25)
      await answer(posts, 0, json({ detail: panel.refusal }, 409))
      type(25)
      await settle(panel)
      await waitFor(() => expect(said[said.length - 1]).toBe(1))
      type(25)
      expect(said.filter((n, i) => n > (said[i - 1] ?? 0))).toHaveLength(1)
      expect(box.value).toHaveLength(75)
      expect(document.activeElement).toBe(box)
    })

    it('shows a refusal kept while it was unmounted, and one that lands between its render and its subscription', async () => {
      serve(panel)
      const probe: Probe = { commits: 0, store: null }
      const ui = (shown: boolean, before?: ReactNode) => {
        const body = <SeatMemoryScope><Console panel={panel} probe={probe} show={shown} before={before} /></SeatMemoryScope>
        return strict ? <StrictMode>{body}</StrictMode> : body
      }
      const { rerender } = render(ui(true))
      await settle(panel)
      rerender(ui(false))
      act(() => { panel.unseen(probe.store as DraftStore, 'Kept while away.') })
      rerender(ui(true))
      await settle(panel)
      expect(screen.getAllByText('Kept while away.')).toHaveLength(1)

      rerender(ui(false))
      let landed = false
      function LandsFirst() {
        // an earlier sibling's effect runs after the panel has rendered and before it subscribes
        useEffect(() => {
          if (landed) return
          landed = true
          panel.unseen(probe.store as DraftStore, 'Landed in between.')
        }, [])
        return null
      }
      rerender(ui(true, <LandsFirst />))
      await settle(panel)
      expect(landed).toBe(true)
      expect(screen.getAllByText('Landed in between.')).toHaveLength(1)
    })

    it('follows the new seat after a seat change and shows it nothing of the last one', async () => {
      const posts = serve(panel)
      const probe: Probe = { commits: 0, store: null }
      const ui = (seat: Seat) => {
        const body = <SeatMemoryScope><Console panel={panel} probe={probe} seat={seat} /></SeatMemoryScope>
        return strict ? <StrictMode>{body}</StrictMode> : body
      }
      const { rerender } = render(ui(DEAN))
      await settle(panel)
      sign(panel, 'A fictional reason')
      await waitFor(() => expect(posts).toHaveLength(1))
      rerender(ui(OPS))
      await settle(panel)
      type(5)
      await answer(posts, 0, json({ detail: panel.refusal }, 409))
      type(5)
      expect(screen.queryAllByText(panel.refusal)).toHaveLength(0)
      sign(panel, 'Another fictional reason')
      await answer(posts, 1, json({ detail: panel.refusal }, 409))
      await settle(panel)
      await waitFor(() => expect(screen.getAllByText(panel.refusal)).toHaveLength(1))
    })

    it('follows the seat store that replaces its own fallback store', async () => {
      serve(panel)
      const probe: Probe = { commits: 0, store: null }
      let real: DraftStore | null = null
      const none = (store: DraftStore) => { real = store; return null }
      const ui = (wrap?: (store: DraftStore) => DraftStore | null) => {
        const body = <SeatMemoryScope><Console panel={panel} probe={probe} wrap={wrap} /></SeatMemoryScope>
        return strict ? <StrictMode>{body}</StrictMode> : body
      }
      const { rerender } = render(ui(none))
      await settle(panel)
      act(() => { panel.unseen(real as unknown as DraftStore, 'Kept by the seat store.') })
      rerender(ui())
      await settle(panel)
      expect(screen.getAllByText('Kept by the seat store.')).toHaveLength(1)
      act(() => { panel.unseen(probe.store as DraftStore, 'Said after the change.') })
      expect(screen.getAllByText('Said after the change.')).toHaveLength(1)
      expect(screen.queryAllByText('Kept by the seat store.')).toHaveLength(0)
    })
  })
}

it('Retention shows a refusal that lands between its render and its subscription while its read hangs', async () => {
  vi.spyOn(globalThis, 'fetch').mockImplementation(() => new Promise<Response>(() => {}))
  const probe: Probe = { commits: 0, store: null }
  function LandsFirst() {
    useEffect(() => { PANELS[0].unseen(probe.store as DraftStore, 'Landed in between.') }, [])
    return null
  }
  render(<SeatMemoryScope><Console panel={PANELS[0]} probe={probe} before={<LandsFirst />} /></SeatMemoryScope>)
  expect(await screen.findAllByText('Landed in between.')).toHaveLength(1)
})

it('Appeals still brings its "opened ... ago" up to date while she types elsewhere, once a minute', async () => {
  const panel = PANELS[1]
  let now = OPENED + 5 * 60_000
  serve(panel)
  const probe: Probe = { commits: 0, store: null }
  const timed: Panel = { ...panel, element: (seat) => <Appeals seat={seat} now={() => now} /> }
  render(<SeatMemoryScope><Console panel={timed} probe={probe} /></SeatMemoryScope>)
  await settle(panel)
  expect(screen.getAllByText(/opened 5m ago/)).toHaveLength(ROWS.length)
  now += 60_000
  type(1)
  expect(screen.getAllByText(/opened 6m ago/)).toHaveLength(ROWS.length)
  type(1)
  probe.commits = 0
  type(10)
  expect(probe.commits).toBe(0)
})
