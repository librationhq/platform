// Wave P (issue 3748 Group 4) — Quiet Cockpit §8.4 ConsoleHealth & Campus-Wide StaleTasks.
// Fail-first test suite naming failure modes before implementation:
//   1. Collapsed <details> fires fetches or mounts form controls on load (breaks shell/draft/row-name suites).
//   2. 403 shield seat renders an error banner instead of silently degrading (Ruling 140).
//   3. 5xx / network / malformed JSON / blank-refusal hides failure or renders calm text (DON'T 6).
//   4. ConsoleHealth mislabels db_reachable=false nulls as "none recorded"/"closed" or warns on mind="unconfigured".
//   5. StaleTasks offers a resolve form/button on task_id === null (kind === "appeal_unanswered").
//   6. StaleTasks arms on ZWSP/invisible reasons, sends extra keys, or skips 900ms hold ceremony.
//   7. HoldToSign fails on contextmenu/modifier/draftKey/450ms cancel drain, mid-flight .confirmstep
//      unmount/Escape/Cancel/blur, post-409/422 focus return vs 2xx top-status focus, or post-409 fresh tap.
//   8. Multi-row stale tasks collide on accessible names (issue 1090) or violate axe-core WCAG 2.2 AA.
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { createMemoryHistory, RouterProvider } from '@tanstack/react-router'
import axe from 'axe-core'
import { Profiler, useLayoutEffect, useRef } from 'react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { ReactNode } from 'react'

import { router } from '../router'
import { ConsoleHealth, type ConsoleHealthSnapshot } from './ConsoleHealth'
import { Drafts, SeatMemoryScope, SessionEnds, useSeatMemory } from './session'
import { HOLD_MS, StaleTasks, type Seat, type StaleTaskRow } from './StaleTasks'

const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const WHOAMI_DEAN = {
  operator_id: '00000000-0000-4000-8000-0000000000aa',
  handle: 'dean-rivera',
  display_name: 'Dean Rivera',
  tenant_id: '00000000-0000-4000-8000-000000000001',
  seat: 'Meridian Ridge University (synthetic) · Dean Rivera',
}

const TASK_1 = 'bbbbbbbb-0000-4000-8000-000000000101'
const TASK_2 = 'bbbbbbbb-0000-4000-8000-000000000102'
const CARD_1 = 'eeeeeeee-0000-4000-8000-000000000101'
const CARD_2 = 'eeeeeeee-0000-4000-8000-000000000102'
const APPEAL_1 = 'aaaaaaaa-0000-4000-8000-000000000101'
const APPEAL_2 = 'aaaaaaaa-0000-4000-8000-000000000102'

const HEALTH_OK: ConsoleHealthSnapshot = {
  db_reachable: true,
  last_beat_at: '2026-12-20T19:56:00Z',
  last_beat_age_seconds: 240,
  provider_breaker_open: false,
  spend_ceiling_reached: false,
  spend_this_month_usd: 14.75,
  mind: 'unconfigured',
}

const MIXED_TASKS: StaleTaskRow[] = [
  {
    task_id: TASK_1,
    card_id: CARD_1,
    kind: 'waiting_card',
    opened_at: '2026-12-20T18:00:00Z',
    age_minutes: 120,
  },
  {
    task_id: null,
    card_id: CARD_2,
    kind: 'appeal_unanswered',
    opened_at: '2026-12-20T17:30:00Z',
    age_minutes: 150,
    appeal_id: APPEAL_1,
    held_by: 'ops-lead',
  },
  {
    task_id: TASK_2,
    card_id: CARD_2,
    kind: 'waiting_card',
    opened_at: '2026-12-20T19:00:00Z',
    age_minutes: 60,
  },
]

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function deferred<T>() {
  let resolve!: (value: T) => void
  let reject!: (reason: unknown) => void
  const promise = new Promise<T>((res, rej) => {
    resolve = res
    reject = rej
  })
  return { promise, resolve, reject }
}

function MemoryHostInner({ seatHandle, children }: { seatHandle: string; children: ReactNode }) {
  const store = useSeatMemory(seatHandle)
  return <Drafts.Provider value={store}>{children}</Drafts.Provider>
}

function MemoryHost({ seatHandle = SEAT.handle, children }: { seatHandle?: string; children: ReactNode }) {
  return (
    <SeatMemoryScope>
      <MemoryHostInner seatHandle={seatHandle}>{children}</MemoryHostInner>
    </SeatMemoryScope>
  )
}

function dispatchPointer(
  target: EventTarget,
  type: 'pointerdown' | 'pointerup' | 'pointercancel' | 'pointerout' | 'pointerleave',
  props: {
    button?: number
    pointerId?: number
    isPrimary?: boolean
    pointerType?: string
    ctrlKey?: boolean
    altKey?: boolean
    metaKey?: boolean
    shiftKey?: boolean
  } = {},
) {
  const ev = new MouseEvent(type, {
    bubbles: type !== 'pointerleave',
    cancelable: true,
    button: props.button !== undefined ? props.button : 0,
    ctrlKey: Boolean(props.ctrlKey),
    altKey: Boolean(props.altKey),
    metaKey: Boolean(props.metaKey),
    shiftKey: Boolean(props.shiftKey),
  })
  if (props.pointerId !== undefined) {
    Object.defineProperty(ev, 'pointerId', { value: props.pointerId })
  }
  if (props.isPrimary !== undefined) {
    Object.defineProperty(ev, 'isPrimary', { value: props.isPrimary })
  }
  if (props.pointerType !== undefined) {
    Object.defineProperty(ev, 'pointerType', { value: props.pointerType })
  }
  act(() => {
    target.dispatchEvent(ev)
  })
  return ev
}

function expandDetails(container: HTMLElement) {
  const details = container.querySelector('details.card.esccard') as HTMLDetailsElement | null
  expect(details).toBeTruthy()
  details!.open = true
  fireEvent(details!, new Event('toggle'))
  return details!
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
  window.history.replaceState({}, '', '/')
})

describe('ConsoleHealth (§8.4 operator health readout)', () => {
  it('fires zero fetches and mounts zero controls while collapsed, then loads 200 factual readout when expanded', async () => {
    const fetchSpy = vi.spyOn(globalThis, 'fetch').mockResolvedValue(json(HEALTH_OK))
    const { container } = render(
      <main className="console">
        <ConsoleHealth />
      </main>,
    )

    const details = container.querySelector('details.card.esccard') as HTMLDetailsElement
    expect(details).toBeTruthy()
    expect(details.open).toBe(false)
    expect(fetchSpy).toHaveBeenCalledTimes(0)
    expect(container.querySelectorAll('button, input, select, textarea')).toHaveLength(0)

    const collapsedAxe = await axe.run(container, { resultTypes: ['violations'] })
    expect(collapsedAxe.violations).toEqual([])

    expandDetails(container)

    await waitFor(() => expect(fetchSpy).toHaveBeenCalledWith('/api/console/health'))
    expect(await screen.findByText('reachable')).toBeTruthy()
    expect(screen.getByText('DRAFT, not locked')).toBeTruthy()
    expect(container.textContent?.split('DRAFT, not locked').length).toBe(2)
    expect(screen.getByText(/4m ago/)).toBeTruthy()
    expect(screen.getByText(/2026-12-20T19:56:00Z/)).toBeTruthy()
    expect(screen.getByText('closed')).toBeTruthy()
    expect(screen.getByText(/\$14\.75/)).toBeTruthy()
    expect(screen.getByText(/under ceiling/i)).toBeTruthy()

    const mindVal = screen.getByText('unconfigured')
    expect(mindVal.className).not.toContain('warn')
    expect(mindVal.className).not.toContain('alarm')

    const refreshBtn = screen.getByRole('button', { name: 'Refresh' })
    expect(refreshBtn).toBeTruthy()

    const expandedAxe = await axe.run(container, { resultTypes: ['violations'] })
    expect(expandedAxe.violations).toEqual([])
  })

  it('distinguishes db_reachable=false nulls ("not read") from db_reachable=true no-beat ("none recorded") and spend-scope unread', async () => {
    const fetchSpy = vi.spyOn(globalThis, 'fetch')
      .mockResolvedValueOnce(json({
        db_reachable: false,
        last_beat_at: null,
        last_beat_age_seconds: null,
        provider_breaker_open: null,
        spend_ceiling_reached: null,
        spend_this_month_usd: null,
        mind: 'configured',
      }))
      .mockResolvedValueOnce(json({
        db_reachable: true,
        last_beat_at: null,
        last_beat_age_seconds: null,
        provider_breaker_open: true,
        spend_ceiling_reached: null,
        spend_this_month_usd: null,
        mind: 'configured',
      }))

    const { container } = render(
      <main className="console">
        <ConsoleHealth />
      </main>,
    )
    expandDetails(container)

    expect(await screen.findByText('not reachable')).toBeTruthy()
    expect(screen.queryByText('none recorded')).toBeNull()
    expect(screen.queryByText('closed')).toBeNull()
    expect(screen.getAllByText('not read').length).toBeGreaterThanOrEqual(3)

    fireEvent.click(screen.getByRole('button', { name: 'Refresh' }))
    await waitFor(() => expect(fetchSpy).toHaveBeenCalledTimes(2))
    expect(await screen.findByText('none recorded')).toBeTruthy()
    expect(screen.getByText(/open/i)).toBeTruthy()
  })

  it('renders honest server refusal on HTTP 403 inside expanded card without unmounting <summary> or dropping focus (P1-6)', async () => {
    vi.spyOn(globalThis, 'fetch')
      .mockResolvedValueOnce(
        json({ detail: { code: 'shield_seat', message: 'Shield seats cannot read console health.' } }, 403),
      )
      .mockResolvedValueOnce(
        json({ detail: { code: 'shield_seat', message: '\u200b' } }, 403),
      )

    const { container } = render(
      <main className="console">
        <ConsoleHealth seat={SEAT} />
      </main>,
    )
    const summary = container.querySelector('summary') as HTMLElement
    summary.focus()
    expandDetails(container)

    const refused = await waitFor(() => {
      const el = container.querySelector('p.escrefused[role="status"]')
      expect(el).toBeTruthy()
      return el as HTMLElement
    })
    expect(refused.textContent).toContain('Shield seats cannot read console health.')
    expect(container.querySelector('details.card.esccard')).toBeTruthy()
    expect(document.activeElement).not.toBe(document.body)
    expect(screen.queryByText('reachable')).toBeNull()
    expect(screen.getByRole('button', { name: 'Refresh' })).toBeTruthy()

    // Blank/invisible 403 detail falls back visibly (DON'T 6)
    fireEvent.click(screen.getByRole('button', { name: 'Refresh' }))
    await waitFor(() => {
      expect(container.querySelector('p.escrefused[role="status"]')?.textContent)
        .toContain('the console health read failed (403)')
    })
  })

  it.each([
    ['HTTP 500 string detail', () => Promise.resolve(json({ detail: 'database unavailable' }, 500)), 'database unavailable'],
    ['HTTP 500 blank ZWSP detail', () => Promise.resolve(json({ detail: '\u200b' }, 500)), 'the console health read failed (500)'],
    ['HTTP 422 list detail', () => Promise.resolve(json({ detail: [{ loc: ['body'] }] }, 422)), 'the console health read failed (422)'],
    ['network rejection with invisible message', () => Promise.reject(new Error('\u200b')), 'the console health read failed'],
    ['malformed 200 JSON', () => Promise.resolve(json({ broken: true }, 200)), 'incomplete'],
  ])('renders DON\'T-6 amber .escrefused + Refresh on %s and recovers on Refresh', async (_label, firstReply, expectedText) => {
    const fetchSpy = vi.spyOn(globalThis, 'fetch')
      .mockImplementationOnce(firstReply)
      .mockImplementationOnce(() => Promise.resolve(json(HEALTH_OK)))

    const { container } = render(
      <main className="console">
        <ConsoleHealth />
      </main>,
    )
    expandDetails(container)

    const refused = await waitFor(() => {
      const el = container.querySelector('p.escrefused[role="status"]')
      expect(el).toBeTruthy()
      return el as HTMLElement
    })
    expect(refused.textContent).toContain(expectedText)
    expect(refused.textContent).not.toContain('[object Object]')
    expect(container.querySelector('.esccalm')).toBeNull()

    const failedAxe = await axe.run(container, { resultTypes: ['violations'] })
    expect(failedAxe.violations).toEqual([])

    fireEvent.click(screen.getByRole('button', { name: 'Refresh' }))
    await waitFor(() => expect(fetchSpy).toHaveBeenCalledTimes(2))
    expect(await screen.findByText('reachable')).toBeTruthy()
    expect(container.querySelector('p.escrefused')).toBeNull()
  })
})

describe('StaleTasks (campus-wide open clocks + paired resolve)', () => {
  it('fires zero fetches and mounts zero controls while collapsed, then renders mixed resolvable + appeal_unanswered rows cleanly', async () => {
    const fetchSpy = vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({ tasks: MIXED_TASKS }))
    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )

    const details = container.querySelector('details.card.esccard') as HTMLDetailsElement
    expect(details).toBeTruthy()
    expect(details.open).toBe(false)
    expect(fetchSpy).toHaveBeenCalledTimes(0)
    expect(container.querySelectorAll('button, input, select, textarea')).toHaveLength(0)

    const collapsedAxe = await axe.run(container, { resultTypes: ['violations'] })
    expect(collapsedAxe.violations).toEqual([])

    expandDetails(container)
    await waitFor(() => expect(fetchSpy).toHaveBeenCalledWith('/api/console/stale'))

    const articles = await screen.findAllByRole('article')
    expect(articles).toHaveLength(3)
    expect(screen.getByText('DRAFT, not locked')).toBeTruthy()
    expect(container.textContent?.split('DRAFT, not locked').length).toBe(2)

    // Row 0 & Row 2: resolvable tasks with inputs + hold buttons
    expect(within(articles[0]).getByRole('textbox')).toBeTruthy()
    expect(within(articles[0]).getByRole('button', { name: /Hold to answer/i })).toBeTruthy()
    expect(within(articles[2]).getByRole('textbox')).toBeTruthy()
    expect(within(articles[2]).getByRole('button', { name: /Hold to answer/i })).toBeTruthy()

    // Row 1: appeal_unanswered (task_id === null) -> factual Appeals guidance, NO input, NO hold button!
    expect(articles[1].textContent).toContain('appeal_unanswered')
    expect(articles[1].textContent).toContain(APPEAL_1)
    expect(articles[1].textContent).toContain(CARD_2)
    expect(articles[1].textContent).toContain('ops-lead')
    expect(articles[1].textContent).toMatch(/Open appeals/i)
    expect(within(articles[1]).queryByRole('textbox')).toBeNull()
    expect(within(articles[1]).queryByRole('button')).toBeNull()

    // issue 1090 multi-row accessible name disambiguation: two rows sharing kind="waiting_card" MUST have distinct names
    const input0 = within(articles[0]).getByRole('textbox')
    const input2 = within(articles[2]).getByRole('textbox')
    const btn0 = within(articles[0]).getByRole('button', { name: /Hold to answer/i })
    const btn2 = within(articles[2]).getByRole('button', { name: /Hold to answer/i })

    const input0ById = screen.getByRole('textbox', { name: new RegExp(TASK_1) })
    const input2ById = screen.getByRole('textbox', { name: new RegExp(TASK_2) })
    expect(input0ById).toBe(input0)
    expect(input2ById).toBe(input2)
    expect(screen.getByRole('button', { name: new RegExp(TASK_1) })).toBe(btn0)
    expect(screen.getByRole('button', { name: new RegExp(TASK_2) })).toBe(btn2)

    // Typing into textbox must NOT alter its accessible name
    fireEvent.change(input0, { target: { value: 'Called Cadwell Commons desk.' } })
    expect(screen.getByRole('textbox', { name: new RegExp(TASK_1) })).toBe(input0)

    const expandedAxe = await axe.run(container, { resultTypes: ['violations'] })
    expect(expandedAxe.violations).toEqual([])
  })

  it('withholds resolve forms when no operator seat is passed (DON\'T 11)', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({ tasks: [MIXED_TASKS[0]] }))
    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={null} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)

    const row = await screen.findByRole('article')
    expect(row.textContent).toContain(TASK_1)
    expect(row.textContent).toMatch(/Sign in to answer this clock/i)
    expect(within(row).queryByRole('textbox')).toBeNull()
    expect(within(row).queryByRole('button')).toBeNull()
  })

  it('handles appeal_unanswered with null opened_at, null age_minutes, null card_id, and null held_by cleanly', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      json({
        tasks: [
          {
            task_id: null,
            card_id: null,
            kind: 'appeal_unanswered',
            opened_at: null,
            age_minutes: null,
            appeal_id: APPEAL_2,
            held_by: null,
          },
        ],
      }),
    )

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)

    const row = await screen.findByRole('article')
    expect(row.textContent).toContain(APPEAL_2)
    expect(row.textContent).toMatch(/no card/i)
    expect(row.textContent).toMatch(/unheld/i)
    expect(row.textContent).toMatch(/age unknown/i)
    expect(within(row).queryByRole('button')).toBeNull()
    expect(within(row).queryByRole('textbox')).toBeNull()
  })

  it('renders honest server refusal on HTTP 403 inside expanded card without unmounting <summary> or showing operational forms (P1-6)', async () => {
    vi.spyOn(globalThis, 'fetch')
      .mockResolvedValueOnce(
        json({ detail: { code: 'shield_seat', message: 'Shield seats cannot read stale tasks.' } }, 403),
      )
      .mockResolvedValueOnce(
        json({ detail: { code: 'shield_seat', message: '\u200b' } }, 403),
      )

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    const summary = container.querySelector('summary') as HTMLElement
    summary.focus()
    expandDetails(container)

    const refused = await waitFor(() => {
      const el = container.querySelector('p.escrefused[role="status"]')
      expect(el).toBeTruthy()
      return el as HTMLElement
    })
    expect(refused.textContent).toContain('Shield seats cannot read stale tasks.')
    expect(container.querySelector('details.card.esccard')).toBeTruthy()
    expect(document.activeElement).not.toBe(document.body)
    expect(screen.queryByRole('article')).toBeNull()
    expect(screen.queryByRole('textbox')).toBeNull()
    expect(screen.getByRole('button', { name: 'Refresh' })).toBeTruthy()

    // Blank/invisible 403 detail falls back visibly (DON'T 6)
    fireEvent.click(screen.getByRole('button', { name: 'Refresh' }))
    await waitFor(() => {
      expect(container.querySelector('p.escrefused[role="status"]')?.textContent)
        .toContain('the stale tasks read failed (403)')
    })
  })

  it.each([
    ['HTTP 500', () => Promise.resolve(json({ detail: 'stale read failed upstream' }, 500)), 'stale read failed upstream'],
    ['network invisible rejection', () => Promise.reject(new Error('\u200b\u3164')), 'the stale tasks read failed'],
    ['malformed 200 payload', () => Promise.resolve(json({ tasks: [{ task_id: 42 }] }, 200)), 'incomplete'],
  ])('renders DON\'T-6 amber .escrefused + Refresh on %s and recovers on Refresh', async (_label, firstReply, expectedText) => {
    const fetchSpy = vi.spyOn(globalThis, 'fetch')
      .mockImplementationOnce(firstReply)
      .mockImplementationOnce(() => Promise.resolve(json({ tasks: [] })))

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)

    const refused = await waitFor(() => {
      const el = container.querySelector('p.escrefused[role="status"]')
      expect(el).toBeTruthy()
      return el as HTMLElement
    })
    expect(refused.textContent).toContain(expectedText)
    expect(container.querySelector('.esccalm')).toBeNull()

    const failedAxe = await axe.run(container, { resultTypes: ['violations'] })
    expect(failedAxe.violations).toEqual([])

    fireEvent.click(screen.getByRole('button', { name: 'Refresh' }))
    await waitFor(() => expect(fetchSpy).toHaveBeenCalledTimes(2))
    expect(await screen.findByText(/No open stale tasks/i)).toBeTruthy()
  })

  it('refuses ZWSP/invisible reasons, commits exact { reason } payload after 900ms hold, empties draft, re-reads, and focuses top role="status"', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    let remaining: StaleTaskRow[] = [MIXED_TASKS[0]]
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        remaining = []
        return json({ resolved: true, task_id: TASK_1 })
      }
      if (url === '/api/console/stale') {
        return json({ tasks: remaining })
      }
      throw new Error(`unexpected ${url}`)
    })

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)

    const input = await screen.findByRole('textbox', { name: new RegExp(TASK_1) }) as HTMLInputElement
    const holdBtn = screen.getByRole('button', { name: new RegExp(TASK_1) }) as HTMLButtonElement

    // Invisible inputs must keep hold button disabled
    for (const bad of ['', '   ', '\u200b', '\u200d', '\ufeff']) {
      fireEvent.change(input, { target: { value: bad } })
      expect(holdBtn.disabled).toBe(true)
    }

    fireEvent.change(input, { target: { value: 'Confirmed facilities took the work order.' } })
    expect(holdBtn.disabled).toBe(false)

    vi.useFakeTimers()
    // Early release (< 900ms) commits nothing
    fireEvent.pointerDown(holdBtn, { button: 0 })
    act(() => { vi.advanceTimersByTime(HOLD_MS - 100) })
    fireEvent.pointerUp(holdBtn)
    act(() => { vi.advanceTimersByTime(HOLD_MS) })
    expect(posts).toHaveLength(0)

    // Full 900ms hold commits exact payload
    holdBtn.focus()
    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    vi.useRealTimers()

    expect(posts).toEqual([
      {
        url: `/api/console/stale/${TASK_1}/resolve`,
        body: { reason: 'Confirmed facilities took the work order.' },
      },
    ])

    await waitFor(() => expect(screen.queryByRole('article')).toBeNull())
    const topStatus = container.querySelector('details > p[role="status"][tabindex="-1"]') as HTMLElement
    expect(topStatus).toBeTruthy()
    expect(topStatus.textContent).toContain(TASK_1)
    await waitFor(() => expect(document.activeElement).toBe(topStatus))
  })

  it('enforces contextmenu cancel + 450ms cancel drain, modifier guards, and draftKey cancellation', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push(url)
        return json({ resolved: true, task_id: TASK_1 })
      }
      return json({ tasks: [MIXED_TASKS[0]] })
    })

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)

    const input = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    const holdBtn = screen.getByRole('button', { name: new RegExp(TASK_1) })
    fireEvent.change(input, { target: { value: 'Checking safety interlocks.' } })

    vi.useFakeTimers({ now: 1_700_000_000_000 })

    // 1. Non-primary pointer button ignored
    fireEvent.pointerDown(holdBtn, { button: 2 })
    act(() => { vi.advanceTimersByTime(HOLD_MS + 50) })
    expect(posts).toHaveLength(0)

    // 2. Modifier + Space and Modifier + Enter ignored
    for (const mod of [
      { ctrlKey: true },
      { altKey: true },
      { metaKey: true },
      { shiftKey: true },
    ]) {
      fireEvent.keyDown(holdBtn, { key: ' ', ...mod })
      act(() => { vi.advanceTimersByTime(HOLD_MS + 50) })
      fireEvent.keyUp(holdBtn, { key: ' ' })
      fireEvent.keyDown(holdBtn, { key: 'Enter', ...mod })
      expect(screen.queryByRole('group', { name: /Confirm:/i })).toBeNull()
    }
    expect(posts).toHaveLength(0)

    // 3. contextmenu cancels active pointer hold AND sets 450ms cancel drain against trailing click
    fireEvent.pointerDown(holdBtn, { button: 0 })
    act(() => { vi.advanceTimersByTime(300) })
    fireEvent.contextMenu(holdBtn)
    act(() => { vi.advanceTimersByTime(HOLD_MS) })
    expect(posts).toHaveLength(0)

    // Start another pointer hold, abort via contextMenu, and immediately fire trailing click (< 450ms)
    fireEvent.pointerDown(holdBtn, { button: 0 })
    act(() => { vi.advanceTimersByTime(100) })
    fireEvent.contextMenu(holdBtn)
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/i })).toBeNull()

    // After pointer lifts and > 450ms drain window expires, pure click opens .confirmstep
    fireEvent.pointerDown(holdBtn, { button: 0 })
    act(() => { vi.advanceTimersByTime(100) })
    fireEvent.contextMenu(holdBtn)
    fireEvent.pointerUp(holdBtn)
    act(() => { vi.advanceTimersByTime(451) })
    fireEvent.click(holdBtn)
    expect(screen.getByRole('group', { name: /Confirm:/i })).toBeTruthy()

    // 4. Editing reason (draftKey change) closes .confirmstep immediately
    fireEvent.change(input, { target: { value: 'Edited reason invalidates confirm step.' } })
    expect(screen.queryByRole('group', { name: /Confirm:/i })).toBeNull()

    // Also editing reason mid-hold cancels active hold timer
    fireEvent.pointerDown(holdBtn, { button: 0 })
    act(() => { vi.advanceTimersByTime(HOLD_MS / 2) })
    fireEvent.change(input, { target: { value: 'Edited again mid-hold.' } })
    act(() => { vi.advanceTimersByTime(HOLD_MS) })
    expect(posts).toHaveLength(0)
  })

  it('keeps .confirmstep mounted mid-flight (blocking Cancel/Escape/blur), returns focus to hold button on 409/422, and allows immediate post-409 fresh tap', async () => {
    const firstPost = deferred<Response>()
    let postCall = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        postCall += 1
        if (postCall === 1) return firstPost.promise
        if (postCall === 2) return Promise.resolve(json({ detail: 'task already resolved by another operator' }, 409))
        return Promise.reject(new Error('\u200b'))
      }
      if (url === '/api/console/stale') return Promise.resolve(json({ tasks: [MIXED_TASKS[0]] }))
      throw new Error(`unexpected ${url}`)
    })

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)

    const input = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    const holdBtn = screen.getByRole('button', { name: new RegExp(TASK_1) }) as HTMLButtonElement
    fireEvent.change(input, { target: { value: 'Confirmed on shift handoff.' } })

    // Open confirmstep and check axe while open
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const group = screen.getByRole('group', { name: /Confirm:/i })
    const confirmStepAxe = await axe.run(container, { resultTypes: ['violations'] })
    expect(confirmStepAxe.violations).toEqual([])

    const confirmBtn = within(group).getByRole('button', { name: /Confirm:/i }) as HTMLButtonElement
    const cancelBtn = within(group).getByRole('button', { name: /Cancel/i }) as HTMLButtonElement
    confirmBtn.focus()
    fireEvent.click(confirmBtn)

    // Mid-flight: .confirmstep MUST stay mounted; Cancel, Escape, and blur MUST be blocked
    expect(screen.getByRole('group', { name: /Confirm:/i })).toBeTruthy()
    expect(confirmBtn.disabled).toBe(true)
    expect(cancelBtn.disabled).toBe(true)
    fireEvent.click(cancelBtn)
    fireEvent.keyDown(group, { key: 'Escape' })
    fireEvent.blur(group, { relatedTarget: null })
    expect(screen.getByRole('group', { name: /Confirm:/i })).toBeTruthy()

    // Settle 422 -> .confirmstep closes, refusal shows, focus returns to hold button
    await act(async () => {
      firstPost.resolve(json({ detail: 'reason did not satisfy server check' }, 422))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(screen.queryByRole('group', { name: /Confirm:/i })).toBeNull()
    expect(await screen.findByText('reason did not satisfy server check')).toBeTruthy()
    await waitFor(() => expect(document.activeElement).toBe(holdBtn))

    // Post-409 via 900ms pointer hold + immediate fresh tap (pointerDown -> pointerUp -> click)
    vi.useFakeTimers({ now: 1_700_000_100_000 })
    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(screen.getByText('task already resolved by another operator')).toBeTruthy()

    // Trailing click within 450ms WITHOUT fresh pointerDown is drained
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/i })).toBeNull()

    // Immediate fresh tap (pointerDown clears suppression) opens .confirmstep right away
    fireEvent.pointerDown(holdBtn, { button: 0 })
    fireEvent.pointerUp(holdBtn)
    fireEvent.click(holdBtn)
    expect(screen.getByRole('group', { name: /Confirm:/i })).toBeTruthy()

    // Confirm against invisible-message network rejection -> fallback renders visibly (never blank)
    const confirm2 = within(screen.getByRole('group', { name: /Confirm:/i })).getByRole('button', { name: /Confirm:/i })
    confirm2.focus()
    await act(async () => {
      fireEvent.click(confirm2)
      await Promise.resolve()
      await Promise.resolve()
    })
    vi.useRealTimers()
    expect(await screen.findByText('the stale task resolution was refused')).toBeTruthy()
    await waitFor(() => expect(document.activeElement).toBe(holdBtn))
  })
})

describe('ConsoleShell integration (collapsed zero-fetch mount)', () => {
  it('mounts both collapsed disclosures inside ConsoleShell without firing /health or /stale until expanded', async () => {
    const requested: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      requested.push(url)
      if (url === '/api/console/session/whoami') return json(WHOAMI_DEAN)
      if (url === '/api/console/send-posture') {
        return json({ sends_open: true, frozen_for_campus: false, thrown_by: null, reason: null, at: null, last_beat_at: null, campus_episode: null })
      }
      if (url === '/api/console/send-posture/serious-event') {
        return json({
          active: false, campus_wide_active: false, automation_suspended: false, episodes: [],
          this_seat: { posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] },
        })
      }
      if (url === '/api/console/beat-alarm') {
        return json({ page_id: null, raised_at: null, delivery: null, seat_ref: null, hold_scope: null, acknowledged_by: null, acknowledged_at: null, observer_looked_at: null })
      }
      if (url === '/api/console/escalations') return json({ escalations: [] })
      if (url === '/api/console/quarantine') return json({ quarantined: [] })
      if (url === '/api/console/queue') {
        return json({ rows: [], total: 0, assist_banner: null, backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 } })
      }
      if (url === '/api/console/dispatch') return json({ pages: [], assignments: [], follow_ups: [] })
      if (url === '/api/console/record-requests') return json({ detail: 'not shield' }, 403)
      if (url === '/api/console/appeals') return json({ appeals: [] })
      if (url === '/api/console/health') return json(HEALTH_OK)
      if (url === '/api/console/stale') return json({ tasks: MIXED_TASKS })
      return json({ detail: `unmocked ${url}` }, 404)
    })

    window.history.replaceState({}, '', '/console')
    router.update({ history: createMemoryHistory({ initialEntries: ['/console'] }) })
    await router.load()
    render(<RouterProvider router={router} />)

    await waitFor(() => expect(screen.getByText('Console health')).toBeTruthy())
    expect(screen.getByText('Stale tasks')).toBeTruthy()
    expect(requested).not.toContain('/api/console/health')
    expect(requested).not.toContain('/api/console/stale')

    const healthDetails = screen.getByText('Console health').closest('details') as HTMLDetailsElement
    healthDetails.open = true
    fireEvent(healthDetails, new Event('toggle'))
    expect(await screen.findByText('reachable')).toBeTruthy()

    const staleDetails = screen.getByText('Stale tasks').closest('details') as HTMLDetailsElement
    staleDetails.open = true
    fireEvent(staleDetails, new Event('toggle'))
    expect(await screen.findByText(TASK_1)).toBeTruthy()
    expect(requested).toContain('/api/console/health')
    expect(requested).toContain('/api/console/stale')
  })
})

describe('R2 hardening (P1-1..P1-8 & P2-9..P2-11)', () => {
  const SEAT_B: Seat = { handle: 'ops-lead', display_name: 'Ops Lead' }

  it('P1-1: prevents Space key-repeat scrolling, handles Firefox Space-keyup click synthesis, and ignores modifier clicks', async () => {
    let posts = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts += 1
        return json({ detail: 'still open for test' }, 409)
      }
      if (String(input) === '/api/console/stale') return json({ tasks: [MIXED_TASKS[0]] })
      throw new Error(`unexpected ${String(input)}`)
    })

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)

    const input = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    const holdBtn = screen.getByRole('button', { name: new RegExp(TASK_1) })
    fireEvent.change(input, { target: { value: 'Checking Space repeat and keyup synthesis.' } })

    // Modifier clicks must NOT open .confirmstep
    for (const mod of [{ ctrlKey: true }, { altKey: true }, { metaKey: true }, { shiftKey: true }]) {
      fireEvent.click(holdBtn, mod)
      expect(screen.queryByRole('group', { name: /Confirm:/i })).toBeNull()
    }

    vi.useFakeTimers({ now: 1_700_000_200_000 })
    // Space keydown (initial) + Space keydown (repeat) must BOTH be defaultPrevented
    const firstDown = new KeyboardEvent('keydown', { key: ' ', bubbles: true, cancelable: true, repeat: false })
    act(() => { holdBtn.dispatchEvent(firstDown) })
    expect(firstDown.defaultPrevented).toBe(true)

    const repeatDown = new KeyboardEvent('keydown', { key: ' ', bubbles: true, cancelable: true, repeat: true })
    act(() => { holdBtn.dispatchEvent(repeatDown) })
    expect(repeatDown.defaultPrevented).toBe(true)

    // Hold Space to 900ms commit, wait 1000ms (>450ms) STILL holding Space, then release -> Firefox compat click must be drained
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(posts).toBe(1)
    act(() => { vi.advanceTimersByTime(1000) })

    const keyUpEv = new KeyboardEvent('keyup', { key: ' ', bubbles: true, cancelable: true })
    act(() => { holdBtn.dispatchEvent(keyUpEv) })
    expect(keyUpEv.defaultPrevented).toBe(true)

    // Firefox synthesized click immediately after keyup must NOT open .confirmstep
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/i })).toBeNull()
  })

  it('P1-2 & P1-3: handles Order A (in-flight release), Order B (>450ms post-settle release), off-window blur/visibilitychange, and dragged-off pointerLeave', async () => {
    const post1 = deferred<Response>()
    let postCall = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') {
        postCall += 1
        if (postCall === 1) return post1.promise
        return Promise.resolve(json({ detail: 'conflict for pointer order test' }, 409))
      }
      if (String(input) === '/api/console/stale') return Promise.resolve(json({ tasks: [MIXED_TASKS[0]] }))
      throw new Error(`unexpected ${String(input)}`)
    })

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)

    const input = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    const holdBtn = screen.getByRole('button', { name: new RegExp(TASK_1) })
    fireEvent.change(input, { target: { value: 'Checking Order A/B and dragged-off leave.' } })

    vi.useFakeTimers({ now: 1_700_000_300_000 })

    // 1. Order A: hold commits -> touch pointer releases while busy -> fast 409 settles ->
    //    delayed mobile touch-compat click is drained (one-shot), and immediate fresh AT click opens .confirmstep
    dispatchPointer(holdBtn, 'pointerdown', { button: 0, pointerId: 7, isPrimary: true, pointerType: 'touch' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    dispatchPointer(holdBtn, 'pointerup', { pointerId: 7 })

    await act(async () => {
      post1.resolve(json({ detail: 'refused in Order A' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/i })).toBeNull()
    fireEvent.click(holdBtn)
    expect(screen.getByRole('group', { name: /Confirm:/i })).toBeTruthy()
    fireEvent.keyDown(screen.getByRole('group', { name: /Confirm:/i }), { key: 'Escape' })
    expect(screen.queryByRole('group', { name: /Confirm:/i })).toBeNull()

    // 2. Order B: hold commits -> 409 settles -> user keeps holding 1000ms (>450ms) -> releases on button -> trailing compat click MUST be drained
    dispatchPointer(holdBtn, 'pointerdown', { button: 0, pointerId: 8, isPrimary: true, pointerType: 'touch' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
    })
    act(() => { vi.advanceTimersByTime(1000) })
    dispatchPointer(holdBtn, 'pointerup', { pointerId: 8 })
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/i })).toBeNull()

    // 3. P1-3: dragged-off release outside button after 900ms commit clears suppression so immediate bare AT click opens .confirmstep
    dispatchPointer(holdBtn, 'pointerdown', { button: 0, pointerId: 9, isPrimary: true, pointerType: 'mouse' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
    })
    dispatchPointer(document.body, 'pointerup', { pointerId: 9 })
    fireEvent.click(holdBtn)
    expect(screen.getByRole('group', { name: /Confirm:/i })).toBeTruthy()
    fireEvent.keyDown(screen.getByRole('group', { name: /Confirm:/i }), { key: 'Escape' })

    // 4. Off-window window blur after 900ms commit clears suppressClickUntil so immediate bare AT click opens .confirmstep
    dispatchPointer(holdBtn, 'pointerdown', { button: 0, pointerId: 10, isPrimary: true, pointerType: 'mouse' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
    })
    act(() => { window.dispatchEvent(new Event('blur')) })
    fireEvent.click(holdBtn)
    expect(screen.getByRole('group', { name: /Confirm:/i })).toBeTruthy()
  })

  it('P1-4: rejects secondary pointers and isolates cross-pointerId events during an active hold', async () => {
    let posts = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts += 1
        return json({ detail: 'refused after primary hold' }, 409)
      }
      if (String(input) === '/api/console/stale') return json({ tasks: [MIXED_TASKS[0]] })
      throw new Error(`unexpected ${String(input)}`)
    })

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)

    const input = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    const holdBtn = screen.getByRole('button', { name: new RegExp(TASK_1) })
    fireEvent.change(input, { target: { value: 'Checking multi-pointer isolation.' } })

    vi.useFakeTimers({ now: 1_700_000_400_000 })

    // Secondary pointer alone must NEVER start a hold
    dispatchPointer(holdBtn, 'pointerdown', { button: 0, isPrimary: false, pointerType: 'touch', pointerId: 2 })
    act(() => { vi.advanceTimersByTime(HOLD_MS + 100) })
    expect(posts).toBe(0)

    // Primary pointer (pointerId 1) starts hold; mismatched pointerId 2 pointerUp/pointerOut/pointerCancel must NOT cancel it
    dispatchPointer(holdBtn, 'pointerdown', { button: 0, isPrimary: true, pointerType: 'touch', pointerId: 1 })

    act(() => { vi.advanceTimersByTime(300) })
    dispatchPointer(holdBtn, 'pointerup', { pointerId: 2 })
    dispatchPointer(holdBtn, 'pointerout', { pointerId: 2 })
    dispatchPointer(holdBtn, 'pointercancel', { pointerId: 2 })

    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS - 300)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(posts).toBe(1)
  })

  it('P1-5 & P2-10: announces StaleTasks/ConsoleHealth refresh visibly, re-announces on repeat Refresh, and resets focus intent on collapse', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      if (String(input) === '/api/console/stale') return json({ tasks: [] })
      if (String(input) === '/api/console/health') return json(HEALTH_OK)
      throw new Error(`unexpected ${String(input)}`)
    })

    // 1. StaleTasks refresh announces visible text and focuses non-empty status
    const staleView = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    const staleDetails = expandDetails(staleView.container)
    await screen.findByText(/No open stale tasks/i)

    const staleRefresh = within(staleView.container).getByRole('button', { name: 'Refresh' })
    staleRefresh.focus()
    fireEvent.click(staleRefresh)
    const staleStatus = staleView.container.querySelector('details > p[role="status"][tabindex="-1"]') as HTMLElement
    await waitFor(() => expect(staleStatus.textContent).toBe('Stale tasks refreshed.'))
    await waitFor(() => expect(document.activeElement).toBe(staleStatus))

    // Collapse clears focusTargetRef so collapsing mid-refresh never hijacks focus on later re-open
    staleDetails.open = false
    fireEvent(staleDetails, new Event('toggle'))
    expect(staleView.container.querySelector('button')).toBeNull()
    staleView.unmount()

    // 2. ConsoleHealth repeat Refresh clears then re-announces statusNotice, and collapse resets refreshedByUser
    const healthDeferred = deferred<Response>()
    let healthCalls = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(() => {
      healthCalls += 1
      if (healthCalls === 2) return healthDeferred.promise
      return Promise.resolve(json(HEALTH_OK))
    })

    const healthView = render(
      <main className="console">
        <ConsoleHealth seat={SEAT} />
      </main>,
    )
    const healthDetails = expandDetails(healthView.container)
    await screen.findByText('reachable')

    const healthRefresh = within(healthView.container).getByRole('button', { name: 'Refresh' })
    healthRefresh.focus()
    fireEvent.click(healthRefresh)
    const healthStatus = healthView.container.querySelector('details > p[role="status"][tabindex="-1"]') as HTMLElement
    // Cleared immediately on Refresh click so repeat refreshes re-announce in aria-live
    expect(healthStatus.textContent).toBe('')
    await act(async () => {
      healthDeferred.resolve(json(HEALTH_OK))
      await Promise.resolve()
      await Promise.resolve()
    })
    await waitFor(() => expect(healthStatus.textContent).toBe('Console health refreshed.'))

    // Collapse resets refreshedByUser so re-expanding does NOT announce "Console health refreshed."
    healthDetails.open = false
    fireEvent(healthDetails, new Event('toggle'))
    healthDetails.open = true
    fireEvent(healthDetails, new Event('toggle'))
    await waitFor(() => expect(healthCalls).toBe(3))
    await screen.findByText('reachable')
    expect(healthView.container.querySelector('details > p[role="status"][tabindex="-1"]')?.textContent).toBe('')
  })

  it('P1-7: isolates ConsoleHealth and StaleTasks state across seat prop switches without cross-seat flashes or stale mutation callbacks', async () => {
    const seatAHealth = deferred<Response>()
    const seatBHealth = deferred<Response>()
    let healthCall = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      if (String(input) === '/api/console/health') {
        healthCall += 1
        return healthCall === 1 ? seatAHealth.promise : seatBHealth.promise
      }
      throw new Error(`unexpected ${String(input)}`)
    })

    const healthView = render(
      <main className="console">
        <ConsoleHealth seat={SEAT} />
      </main>,
    )
    expandDetails(healthView.container)
    expect(healthCall).toBe(1)

    // Switch seat BEFORE Seat A's health arrives
    healthView.rerender(
      <main className="console">
        <ConsoleHealth seat={SEAT_B} />
      </main>,
    )
    expect(healthCall).toBe(2)

    // Seat A late reply must NOT populate Seat B's UI
    await act(async () => {
      seatAHealth.resolve(json({ ...HEALTH_OK, spend_this_month_usd: 99.99 }))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(healthView.container.textContent).not.toContain('$99.99')

    await act(async () => {
      seatBHealth.resolve(json({ ...HEALTH_OK, spend_this_month_usd: 1.25 }))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(await screen.findByText(/\$1\.25/)).toBeTruthy()
    healthView.unmount()

    // StaleTasks: Seat A's in-flight resolve settling AFTER switching to Seat B must NEVER mutate Seat B's state
    const seatAPost = deferred<Response>()
    let staleGets = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') return seatAPost.promise
      if (String(input) === '/api/console/stale') {
        staleGets += 1
        return Promise.resolve(json({ tasks: staleGets === 1 ? [MIXED_TASKS[0]] : [MIXED_TASKS[2]] }))
      }
      throw new Error(`unexpected ${String(input)}`)
    })

    function SwitchableHost({ seat }: { seat: Seat }) {
      return (
        <MemoryHost seatHandle={seat.handle}>
          <main className="console">
            <StaleTasks seat={seat} />
          </main>
        </MemoryHost>
      )
    }

    const staleView = render(<SwitchableHost seat={SEAT} />)
    expandDetails(staleView.container)
    const inputA = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    fireEvent.change(inputA, { target: { value: 'Seat A resolving task 1.' } })
    fireEvent.keyDown(screen.getByRole('button', { name: new RegExp(TASK_1) }), { key: 'Enter' })
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/i })).getByRole('button', { name: /Confirm:/i }))

    // Switch to Seat B while Seat A's POST is in flight
    staleView.rerender(<SwitchableHost seat={SEAT_B} />)
    expect(await screen.findByText(TASK_2)).toBeTruthy()
    expect(staleView.container.textContent).not.toContain(TASK_1)

    // Seat A's late 200 settlement must NOT overwrite Seat B's statusNotice or trigger extra state pollution
    await act(async () => {
      seatAPost.resolve(json({ resolved: true, task_id: TASK_1 }))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(staleView.container.querySelector('details > p[role="status"][tabindex="-1"]')?.textContent).not.toContain(TASK_1)
    expect(staleView.container.textContent).toContain(TASK_2)
  })

  it('P1-8: keeps sibling in-flight .confirmstep mounted during concurrent resolve and recovers Safari <input> focus on refusal', async () => {
    const post1 = deferred<Response>()
    const post2 = deferred<Response>()
    let gets = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.includes(TASK_1)) return post1.promise
      if (init?.method === 'POST' && url.includes(TASK_2)) return post2.promise
      if (url === '/api/console/stale') {
        gets += 1
        return Promise.resolve(json({ tasks: gets === 1 ? [MIXED_TASKS[0], MIXED_TASKS[2]] : [MIXED_TASKS[2]] }))
      }
      throw new Error(`unexpected ${url}`)
    })

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)

    const input1 = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    const input2 = screen.getByRole('textbox', { name: new RegExp(TASK_2) })
    const hold1 = screen.getByRole('button', { name: new RegExp(TASK_1) })
    const hold2 = screen.getByRole('button', { name: new RegExp(TASK_2) })
    fireEvent.change(input1, { target: { value: 'Resolving task 1 concurrently.' } })
    fireEvent.change(input2, { target: { value: 'Resolving task 2 concurrently.' } })

    // Open confirm steps on BOTH rows and start BOTH mutations concurrently
    fireEvent.keyDown(hold1, { key: 'Enter' })
    const group1 = screen.getByRole('group', { name: new RegExp(TASK_1) })
    fireEvent.click(within(group1).getByRole('button', { name: /Confirm:/i }))

    fireEvent.keyDown(hold2, { key: 'Enter' })
    const group2 = screen.getByRole('group', { name: new RegExp(TASK_2) })
    fireEvent.click(within(group2).getByRole('button', { name: /Confirm:/i }))

    // Row 1 settles 200 FIRST while Row 2 is STILL in flight -> Row 2's .confirmstep MUST stay mounted (no GET wipe!)
    await act(async () => {
      post1.resolve(json({ resolved: true, task_id: TASK_1 }))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(gets).toBe(1)
    expect(screen.getByRole('group', { name: new RegExp(TASK_2) })).toBeTruthy()

    // Now Row 2 settles 409 -> deferred GET runs once activeMutations hits 0, Row 2 refusal stands
    await act(async () => {
      post2.resolve(json({ detail: 'task 2 conflict' }, 409))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    await waitFor(() => expect(gets).toBe(2))
    expect(await screen.findByText('task 2 conflict')).toBeTruthy()

    // Safari focus test: focus stays on <input> inside .escact while pointer-holding holdBtn -> refusal returns focus to holdBtn
    const liveInput2 = screen.getByRole('textbox', { name: new RegExp(TASK_2) }) as HTMLInputElement
    const liveHold2 = screen.getByRole('button', { name: new RegExp(TASK_2) }) as HTMLButtonElement
    const post3 = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return post3.promise
      return Promise.resolve(json({ tasks: [MIXED_TASKS[2]] }))
    })
    vi.useFakeTimers({ now: 1_700_000_500_000 })
    liveInput2.focus()
    expect(document.activeElement).toBe(liveInput2)
    fireEvent.pointerDown(liveHold2, { button: 0 })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    // Simulate Safari dropping focus from disabled <input> to document.body
    liveInput2.disabled = false
    liveInput2.blur()
    liveInput2.disabled = true
    expect(document.activeElement).toBe(document.body)

    await act(async () => {
      post3.resolve(json({ detail: 'safari refusal' }, 422))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    vi.useRealTimers()
    expect(await screen.findByText('safari refusal')).toBeTruthy()
    await waitFor(() => expect(document.activeElement).toBe(liveHold2))
  })

  it('P2-9 & P2-11: re-reads on POST 403 preserving panel-level refusal when row unmounts, and uses past-tense handoff_unconfirmed kicker', async () => {
    let gets = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        return json({ detail: { code: 'shield_seat', message: 'Seat demoted to shield role; cannot resolve stale tasks.' } }, 403)
      }
      if (url === '/api/console/stale') {
        gets += 1
        if (gets === 1) {
          return json({
            tasks: [
              {
                task_id: TASK_1,
                card_id: CARD_1,
                kind: 'handoff_unconfirmed',
                opened_at: '2026-12-20T18:00:00Z',
                age_minutes: 30,
              },
            ],
          })
        }
        return json({ detail: { code: 'shield_seat', message: 'Shield seats cannot read stale tasks.' } }, 403)
      }
      throw new Error(`unexpected ${url}`)
    })

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)

    const row = await screen.findByRole('article')
    // P2-11: past tense kicker
    expect(row.querySelector('.esckick')?.textContent).toBe('open clock · handoff went unconfirmed past cadence')

    // P2-9: POST 403 triggers fresh GET (gets === 2), unmounts row, and preserves refusal at panel level
    fireEvent.change(within(row).getByRole('textbox'), { target: { value: 'Checking 403 demotion.' } })
    fireEvent.keyDown(within(row).getByRole('button', { name: /Hold to answer/i }), { key: 'Enter' })
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/i })).getByRole('button', { name: /Confirm:/i }))

    await waitFor(() => expect(gets).toBe(2))
    await waitFor(() => expect(screen.queryByRole('article')).toBeNull())
    expect(container.textContent).toContain('Seat demoted to shield role; cannot resolve stale tasks.')
  })
})

describe('R3 hardening (R2-PROBE-1..R2-PROBE-8)', () => {
  const SEAT_B: Seat = { handle: 'ops-lead', display_name: 'Ops Lead' }

  it('R2-PROBE-1 (P1-1): unmounted in-flight POST 200 and 403 still call markActed() so same-seat Mount 2 refreshes under SeatMemoryScope', async () => {
    // Part 1: 200 OK while Mount 1 is unmounted refreshes Mount 2
    const post1 = deferred<Response>()
    let gets = 0
    let task1Open = true
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') return post1.promise
      if (String(input) === '/api/console/stale') {
        gets += 1
        return Promise.resolve(json({ tasks: task1Open ? [MIXED_TASKS[0]] : [] }))
      }
      throw new Error(`unexpected ${String(input)}`)
    })

    function RemountableStale({ mountId }: { mountId: number }) {
      return (
        <MemoryHost>
          <main className="console">
            <StaleTasks key={mountId} seat={SEAT} />
          </main>
        </MemoryHost>
      )
    }

    const view = render(<RemountableStale mountId={1} />)
    expandDetails(view.container)
    const input1 = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    fireEvent.change(input1, { target: { value: 'Resolving across unmount.' } })
    fireEvent.keyDown(screen.getByRole('button', { name: new RegExp(TASK_1) }), { key: 'Enter' })
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/i })).getByRole('button', { name: /Confirm:/i }))

    // Unmount Mount 1 and mount Mount 2 while POST is still in flight
    view.rerender(<RemountableStale mountId={2} />)
    expandDetails(view.container)
    expect(await screen.findByText(TASK_1)).toBeTruthy()
    expect(gets).toBe(2)

    // Now Mount 1's POST settles 200 OK -> markActed() must trigger GET 3 on Mount 2
    task1Open = false
    await act(async () => {
      post1.resolve(json({ resolved: true, task_id: TASK_1 }))
      await Promise.resolve()
      await Promise.resolve()
    })
    await waitFor(() => expect(gets).toBe(3))
    expect(await screen.findByText(/No open stale tasks/i)).toBeTruthy()
    view.unmount()

    // Part 2: 403 while Mount 1 is unmounted also triggers markActed() on Mount 2
    const post2 = deferred<Response>()
    let gets2 = 0
    let demoted = false
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') return post2.promise
      if (String(input) === '/api/console/stale') {
        gets2 += 1
        if (demoted) {
          return Promise.resolve(json({ detail: 'Shield seat cannot read stale tasks.' }, 403))
        }
        return Promise.resolve(json({ tasks: [MIXED_TASKS[0]] }))
      }
      throw new Error(`unexpected ${String(input)}`)
    })

    const view2 = render(<RemountableStale mountId={10} />)
    expandDetails(view2.container)
    const input2 = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    fireEvent.change(input2, { target: { value: 'Checking 403 across unmount.' } })
    fireEvent.keyDown(screen.getByRole('button', { name: new RegExp(TASK_1) }), { key: 'Enter' })
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/i })).getByRole('button', { name: /Confirm:/i }))

    view2.rerender(<RemountableStale mountId={11} />)
    expandDetails(view2.container)
    expect(await screen.findByText(TASK_1)).toBeTruthy()
    expect(gets2).toBe(2)

    demoted = true
    await act(async () => {
      post2.resolve(json({ detail: 'Demoted to shield.' }, 403))
      await Promise.resolve()
      await Promise.resolve()
    })
    await waitFor(() => expect(gets2).toBe(3))
    expect(await screen.findByText(/Shield seat cannot read stale tasks\./)).toBeTruthy()
    expect(screen.queryByRole('article')).toBeNull()
  })

  it('R2-PROBE-2 (P1-2): never renders false .esccalm before follow-up GET /api/console/stale settles (DON\'T 2)', async () => {
    const get2 = deferred<Response>()
    let gets = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') {
        return Promise.resolve(json({ resolved: true, task_id: TASK_1 }))
      }
      if (String(input) === '/api/console/stale') {
        gets += 1
        if (gets === 1) return Promise.resolve(json({ tasks: [MIXED_TASKS[0]] }))
        return get2.promise
      }
      throw new Error(`unexpected ${String(input)}`)
    })

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)
    const input = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    fireEvent.change(input, { target: { value: 'Resolving sole visible task.' } })
    fireEvent.keyDown(screen.getByRole('button', { name: new RegExp(TASK_1) }), { key: 'Enter' })
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/i })).getByRole('button', { name: /Confirm:/i }))

    // Wait for POST 200 and follow-up GET 2 to start, while GET 2 is STILL pending
    await waitFor(() => expect(gets).toBe(2))
    expect(screen.queryByRole('article')).toBeNull()
    expect(container.querySelector('.esccalm')).toBeNull()
    expect(screen.queryByText(/No open stale tasks/i)).toBeNull()

    // Authoritative GET 2 returns empty -> NOW .esccalm may render
    await act(async () => {
      get2.resolve(json({ tasks: [] }))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(await screen.findByText(/No open stale tasks/i)).toBeTruthy()
    expect(container.querySelector('.esccalm')).not.toBeNull()
  })

  it('R2-PROBE-3, R2-PROBE-4 & R2-PROBE-7 (P1-3): Space Order-A release, Space blur-on-disable Order-B, and pre-pointerup >450ms compat click', async () => {
    const post1 = deferred<Response>()
    let postCall = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') {
        postCall += 1
        if (postCall === 1) return post1.promise
        return Promise.resolve(json({ detail: 'conflict for R3 hold probes' }, 409))
      }
      if (String(input) === '/api/console/stale') return Promise.resolve(json({ tasks: [MIXED_TASKS[0]] }))
      throw new Error(`unexpected ${String(input)}`)
    })

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)
    const input = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    const holdBtn = screen.getByRole('button', { name: new RegExp(TASK_1) }) as HTMLButtonElement
    fireEvent.change(input, { target: { value: 'Probing Space Order-A/B and pre-pointerup click.' } })

    vi.useFakeTimers({ now: 1_700_000_600_000 })

    // 1. R2-PROBE-3 (Space Order-A): Space hold commits -> Space released WHILE POST is in flight (disabled) -> fast 409 -> bare click opens .confirmstep
    holdBtn.focus()
    fireEvent.keyDown(holdBtn, { key: ' ' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(holdBtn.disabled).toBe(true)
    fireEvent.keyUp(holdBtn, { key: ' ' })

    await act(async () => {
      vi.advanceTimersByTime(50)
      post1.resolve(json({ detail: 'fast 409 after Space Order-A' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(holdBtn.disabled).toBe(false)
    fireEvent.click(holdBtn)
    expect(screen.getByRole('group', { name: /Confirm:/i })).toBeTruthy()
    fireEvent.keyDown(screen.getByRole('group', { name: /Confirm:/i }), { key: 'Escape' })
    expect(screen.queryByRole('group', { name: /Confirm:/i })).toBeNull()

    // 2. R2-PROBE-4 (Space blur-on-disable -> Order-B): hold commits -> browser blurs disabled button -> 409 restores focus -> Space held >450ms -> Space keyup drains trailing click
    const post2 = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') return post2.promise
      if (String(input) === '/api/console/stale') return Promise.resolve(json({ tasks: [MIXED_TASKS[0]] }))
      throw new Error(`unexpected ${String(input)}`)
    })
    holdBtn.focus()
    fireEvent.keyDown(holdBtn, { key: ' ' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(holdBtn.disabled).toBe(true)
    // Simulate real browser firing element blur when focused button becomes disabled
    fireEvent.blur(holdBtn)

    await act(async () => {
      post2.resolve(json({ detail: '409 after disable blur' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(holdBtn.disabled).toBe(false)
    act(() => { vi.advanceTimersByTime(1000) })
    fireEvent.keyUp(holdBtn, { key: ' ' })
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/i })).toBeNull()

    // 3. R2-PROBE-7: pointer hold commits -> 409 settles -> >450ms elapses WITHOUT pointerup -> compat click arrives before pointerup -> must be drained
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') return Promise.resolve(json({ detail: '409 for probe 7' }, 409))
      if (String(input) === '/api/console/stale') return Promise.resolve(json({ tasks: [MIXED_TASKS[0]] }))
      throw new Error(`unexpected ${String(input)}`)
    })
    dispatchPointer(holdBtn, 'pointerdown', { button: 0, pointerId: 12, isPrimary: true, pointerType: 'touch' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
    })
    act(() => { vi.advanceTimersByTime(1000) })
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/i })).toBeNull()
  })

  it('R2-PROBE-5 (P1-4): resolving TASK_1 does not steal keyboard focus out of TASK_2 input mid-typing', async () => {
    const post1 = deferred<Response>()
    let gets = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') return post1.promise
      if (String(input) === '/api/console/stale') {
        gets += 1
        return Promise.resolve(json({ tasks: gets === 1 ? [MIXED_TASKS[0], MIXED_TASKS[2]] : [MIXED_TASKS[2]] }))
      }
      throw new Error(`unexpected ${String(input)}`)
    })

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)

    const input1 = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    const input2 = screen.getByRole('textbox', { name: new RegExp(TASK_2) })
    fireEvent.change(input1, { target: { value: 'Resolving task 1 while moving to task 2.' } })
    fireEvent.keyDown(screen.getByRole('button', { name: new RegExp(TASK_1) }), { key: 'Enter' })
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/i })).getByRole('button', { name: /Confirm:/i }))

    // Operator moves to TASK_2's input and starts typing before TASK_1 settles
    input2.focus()
    fireEvent.change(input2, { target: { value: 'Typing in task 2' } })
    expect(document.activeElement).toBe(input2)

    await act(async () => {
      post1.resolve(json({ resolved: true, task_id: TASK_1 }))
      await Promise.resolve()
      await Promise.resolve()
    })
    await waitFor(() => expect(gets).toBe(2))
    expect(screen.queryByText(new RegExp(`Stale clock ${TASK_1} resolved\\.`))).toBeTruthy()
    expect(document.activeElement).toBe(input2)
  })

  it('R2-PROBE-6 (P1-5): POST 403 unmounts operational forms while GET re-read is in flight, avoids duplicate role="status" on GET 200, and clears panelRefusal on row edit', async () => {
    const get2 = deferred<Response>()
    let gets = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') {
        return Promise.resolve(json({ detail: 'Demoted mid-session for this resolve.' }, 403))
      }
      if (String(input) === '/api/console/stale') {
        gets += 1
        if (gets === 1) return Promise.resolve(json({ tasks: [MIXED_TASKS[0]] }))
        if (gets === 2) return get2.promise
        return Promise.resolve(json({ tasks: [] }))
      }
      throw new Error(`unexpected ${String(input)}`)
    })

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)

    const input1 = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    fireEvent.change(input1, { target: { value: 'Testing POST 403 lifecycle.' } })
    fireEvent.keyDown(screen.getByRole('button', { name: new RegExp(TASK_1) }), { key: 'Enter' })
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/i })).getByRole('button', { name: /Confirm:/i }))

    // While GET 2 is STILL in flight: operational rows/forms MUST be unmounted, panel refusal shown once
    await waitFor(() => expect(gets).toBe(2))
    expect(screen.queryByRole('article')).toBeNull()
    expect(screen.queryByRole('textbox')).toBeNull()
    expect(screen.getAllByText('Demoted mid-session for this resolve.')).toHaveLength(1)

    // GET 2 returns 200 STILL containing TASK_1 -> row renders refusal, top panelRefusal suppressed (NO duplicate role="status")
    await act(async () => {
      get2.resolve(json({ tasks: [MIXED_TASKS[0]] }))
      await Promise.resolve()
      await Promise.resolve()
    })
    const remountedInput = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    expect(screen.getAllByText('Demoted mid-session for this resolve.')).toHaveLength(1)

    // Editing the row clears BOTH row refusal and panelRefusal -> subsequent GET 3 returning empty must NOT resurrect panelRefusal
    fireEvent.change(remountedInput, { target: { value: 'Edited after 403.' } })
    expect(screen.queryByText('Demoted mid-session for this resolve.')).toBeNull()

    fireEvent.click(within(container).getByRole('button', { name: 'Refresh' }))
    await waitFor(() => expect(gets).toBe(3))
    expect(await screen.findByText(/No open stale tasks/i)).toBeTruthy()
    expect(screen.queryByText('Demoted mid-session for this resolve.')).toBeNull()
  })

  it('R2-PROBE-8 (P2-6): zero 1-frame cross-seat render leak of statusNotice or panelRefusal before useEffect runs', async () => {
    // 1. StaleTasks: capture DOM text synchronously in useLayoutEffect on seat switch (before useEffect runs)
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') return Promise.resolve(json({ resolved: true, task_id: TASK_1 }))
      if (String(input) === '/api/console/stale') return Promise.resolve(json({ tasks: [MIXED_TASKS[0]] }))
      if (String(input) === '/api/console/health') return Promise.resolve(json(HEALTH_OK))
      throw new Error(`unexpected ${String(input)}`)
    })

    const staleLayoutSnapshots: Array<{ seat: string; text: string }> = []
    function StaleLayoutProbe({ seat }: { seat: Seat }) {
      const rootRef = useRef<HTMLElement | null>(null)
      useLayoutEffect(() => {
        staleLayoutSnapshots.push({ seat: seat.handle, text: rootRef.current?.textContent || '' })
      }, [seat])
      return (
        <MemoryHost seatHandle={seat.handle}>
          <main className="console" ref={rootRef}>
            <StaleTasks seat={seat} />
          </main>
        </MemoryHost>
      )
    }

    const staleView = render(<StaleLayoutProbe seat={SEAT} />)
    expandDetails(staleView.container)
    const input = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    fireEvent.change(input, { target: { value: 'Seat A resolving before seat switch.' } })
    fireEvent.keyDown(screen.getByRole('button', { name: new RegExp(TASK_1) }), { key: 'Enter' })
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/i })).getByRole('button', { name: /Confirm:/i }))
    await waitFor(() => expect(staleView.container.textContent).toContain(`Stale clock ${TASK_1} resolved.`))

    staleLayoutSnapshots.length = 0
    staleView.rerender(<StaleLayoutProbe seat={SEAT_B} />)
    expect(staleLayoutSnapshots.length).toBeGreaterThanOrEqual(1)
    expect(staleLayoutSnapshots[0].seat).toBe(SEAT_B.handle)
    expect(staleLayoutSnapshots[0].text).not.toContain(TASK_1)
    expect(staleLayoutSnapshots[0].text).not.toContain('resolved.')
    await screen.findByText(TASK_1)
    staleView.unmount()

    // 1b. StaleTasks panelRefusal 1-frame cross-seat leak check
    let staleGetForRefusal = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') return Promise.resolve(json({ detail: 'Seat A panel refusal secret.' }, 403))
      if (String(input) === '/api/console/stale') {
        staleGetForRefusal += 1
        if (staleGetForRefusal === 1) return Promise.resolve(json({ tasks: [MIXED_TASKS[0]] }))
        if (staleGetForRefusal === 2) return Promise.resolve(json({ tasks: [] }))
        return Promise.resolve(json({ tasks: [MIXED_TASKS[2]] }))
      }
      if (String(input) === '/api/console/health') return Promise.resolve(json(HEALTH_OK))
      throw new Error(`unexpected ${String(input)}`)
    })
    staleLayoutSnapshots.length = 0
    const refusalView = render(<StaleLayoutProbe seat={SEAT} />)
    expandDetails(refusalView.container)
    const refusalInput = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    fireEvent.change(refusalInput, { target: { value: 'Seat A triggering panel refusal.' } })
    fireEvent.keyDown(screen.getByRole('button', { name: new RegExp(TASK_1) }), { key: 'Enter' })
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/i })).getByRole('button', { name: /Confirm:/i }))
    await waitFor(() => expect(refusalView.container.textContent).toContain('Seat A panel refusal secret.'))

    staleLayoutSnapshots.length = 0
    refusalView.rerender(<StaleLayoutProbe seat={SEAT_B} />)
    expect(staleLayoutSnapshots.length).toBeGreaterThanOrEqual(1)
    expect(staleLayoutSnapshots[0].seat).toBe(SEAT_B.handle)
    expect(staleLayoutSnapshots[0].text).not.toContain('Seat A panel refusal secret.')
    await screen.findByText(TASK_2)
    refusalView.unmount()

    // 2. ConsoleHealth: same 1-frame layout check for statusNotice ("Console health refreshed.")
    const healthLayoutSnapshots: Array<{ seat: string; text: string }> = []
    function HealthLayoutProbe({ seat }: { seat: Seat }) {
      const rootRef = useRef<HTMLElement | null>(null)
      useLayoutEffect(() => {
        healthLayoutSnapshots.push({ seat: seat.handle, text: rootRef.current?.textContent || '' })
      }, [seat])
      return (
        <main className="console" ref={rootRef}>
          <ConsoleHealth seat={seat} />
        </main>
      )
    }

    const healthView = render(<HealthLayoutProbe seat={SEAT} />)
    expandDetails(healthView.container)
    await screen.findByText('reachable')
    fireEvent.click(within(healthView.container).getByRole('button', { name: 'Refresh' }))
    await waitFor(() => expect(healthView.container.textContent).toContain('Console health refreshed.'))

    healthLayoutSnapshots.length = 0
    healthView.rerender(<HealthLayoutProbe seat={SEAT_B} />)
    expect(healthLayoutSnapshots.length).toBeGreaterThanOrEqual(1)
    expect(healthLayoutSnapshots[0].seat).toBe(SEAT_B.handle)
    expect(healthLayoutSnapshots[0].text).not.toContain('Console health refreshed.')
    await screen.findByText('reachable')
  })
})

describe('StaleTasks — proactive F1–F4 hardening (settled-read gating, failed re-read survival, >450ms release, viewport/nav hold cancel)', () => {
  it('F1: withholds stale pre-act controls when sibling mount bumps useActed while follow-up GET is still in flight', async () => {
    const post1 = deferred<Response>()
    const mount2FollowUp = deferred<Response>()
    let gets = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.includes(TASK_1)) return post1.promise
      if (url === '/api/console/stale') {
        gets += 1
        if (gets <= 2) return Promise.resolve(json({ tasks: [MIXED_TASKS[0]] }))
        return mount2FollowUp.promise
      }
      throw new Error(`unexpected ${url}`)
    })

    function DualStale({ showFirst }: { showFirst: boolean }) {
      const drafts = useSeatMemory(SEAT.handle)
      return (
        <Drafts.Provider value={drafts}>
          <main className="console">
            {showFirst && (
              <div data-testid="mount-1">
                <StaleTasks seat={SEAT} />
              </div>
            )}
            <div data-testid="mount-2">
              <StaleTasks seat={SEAT} />
            </div>
          </main>
        </Drafts.Provider>
      )
    }

    const view = render(
      <SeatMemoryScope>
        <DualStale showFirst />
      </SeatMemoryScope>,
    )
    const m1 = screen.getByTestId('mount-1')
    const m2 = screen.getByTestId('mount-2')
    expandDetails(m1)
    expandDetails(m2)

    const input1 = await within(m1).findByRole('textbox', { name: new RegExp(TASK_1) })
    await within(m2).findByRole('textbox', { name: new RegExp(TASK_1) })

    // Start resolve on Mount 1, then unmount Mount 1 while POST is in flight
    fireEvent.change(input1, { target: { value: 'Resolving from sibling mount.' } })
    fireEvent.keyDown(within(m1).getByRole('button', { name: new RegExp(TASK_1) }), { key: 'Enter' })
    fireEvent.click(within(m1).getByRole('button', { name: /Confirm:/i }))

    view.rerender(
      <SeatMemoryScope>
        <DualStale showFirst={false} />
      </SeatMemoryScope>,
    )

    // Mount 1's POST settles 200 OK -> bumps useActed('stale-tasks') -> Mount 2's follow-up GET is still pending!
    await act(async () => {
      post1.resolve(json({ resolved: true, task_id: TASK_1 }))
      await Promise.resolve()
      await Promise.resolve()
    })

    await waitFor(() => expect(gets).toBe(3))
    // Mount 2 MUST NOT render stale pre-act TASK_1 controls while its follow-up GET is in flight!
    expect(within(m2).queryByRole('button', { name: new RegExp(TASK_1) })).toBeNull()
    expect(within(m2).queryByText(/No open stale tasks across the campus\./i)).toBeNull()

    await act(async () => {
      mount2FollowUp.resolve(json({ tasks: [] }))
      await Promise.resolve()
      await Promise.resolve()
    })
    await within(m2).findByText(/No open stale tasks across the campus\./i)
  })

  it('F2: preserves confirmed 200 OK status and 409 stale refusal across failed follow-up GET /api/console/stale', async () => {
    // Part A: 200 OK resolve -> follow-up GET 500 preserves confirmation notice
    let getsA = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') return Promise.resolve(json({ resolved: true, task_id: TASK_1 }))
      if (String(input) === '/api/console/stale') {
        getsA += 1
        if (getsA === 1) return Promise.resolve(json({ tasks: [MIXED_TASKS[0]] }))
        return Promise.resolve(json({ detail: 'stale read failed after 200' }, 500))
      }
      throw new Error(`unexpected ${String(input)}`)
    })

    const viewA = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(viewA.container)
    const inputA = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    fireEvent.change(inputA, { target: { value: 'Resolving before GET failure.' } })
    fireEvent.keyDown(screen.getByRole('button', { name: new RegExp(TASK_1) }), { key: 'Enter' })
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/i })).getByRole('button', { name: /Confirm:/i }))

    await screen.findByText(/stale read failed after 200/i)
    expect(screen.getByText(`Stale clock ${TASK_1} resolved.`)).toBeTruthy()
    viewA.unmount()

    // Part B: 409 stale refusal -> follow-up GET 500 preserves 409 refusal banner!
    vi.restoreAllMocks()
    let getsB = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') {
        return Promise.resolve(json({ detail: 'Task already resolved by ops-backup.' }, 409))
      }
      if (String(input) === '/api/console/stale') {
        getsB += 1
        if (getsB === 1) return Promise.resolve(json({ tasks: [MIXED_TASKS[0]] }))
        return Promise.resolve(json({ detail: 'stale read failed after 409' }, 500))
      }
      throw new Error(`unexpected ${String(input)}`)
    })

    const viewB = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(viewB.container)
    const inputB = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    fireEvent.change(inputB, { target: { value: 'Triggering 409 with failed follow-up.' } })
    fireEvent.keyDown(screen.getByRole('button', { name: new RegExp(TASK_1) }), { key: 'Enter' })
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/i })).getByRole('button', { name: /Confirm:/i }))

    await screen.findByText(/stale read failed after 409/i)
    expect(screen.getByText('Task already resolved by ops-backup.')).toBeTruthy()
  })

  it('F3: >450ms slow-refusal pointer/Space release never opens .confirmstep while immediate fresh assistive click afterward opens it', async () => {
    const writes: Array<ReturnType<typeof deferred<Response>>> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') {
        const d = deferred<Response>()
        writes.push(d)
        return d.promise
      }
      if (String(input) === '/api/console/stale') return Promise.resolve(json({ tasks: [MIXED_TASKS[0]] }))
      throw new Error(`unexpected ${String(input)}`)
    })

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)
    const input = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    const holdBtn = screen.getByRole('button', { name: new RegExp(TASK_1) })
    fireEvent.change(input, { target: { value: 'Slow refusal F3 test.' } })

    vi.useFakeTimers({ now: 1_700_000_700_000 })

    // Subcase A: pointer hold -> >450ms 422 -> pointerup + trailing click does NOT open .confirmstep,
    // and immediate fresh assistive click right afterward DOES open .confirmstep!
    dispatchPointer(holdBtn, 'pointerdown', { button: 0, pointerId: 21, isPrimary: true, pointerType: 'touch' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(writes).toHaveLength(1)
    act(() => { vi.advanceTimersByTime(600) })
    await act(async () => {
      writes[0].resolve(json({ detail: 'slow 422 refusal' }, 422))
      await Promise.resolve()
      await Promise.resolve()
    })
    dispatchPointer(holdBtn, 'pointerup', { pointerId: 21 })
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/i })).toBeNull()

    act(() => { vi.advanceTimersByTime(10) })
    fireEvent.click(holdBtn)
    expect(screen.getByRole('group', { name: /Confirm:/i })).toBeTruthy()
    fireEvent.keyDown(screen.getByRole('group', { name: /Confirm:/i }), { key: 'Escape' })
    expect(screen.queryByRole('group', { name: /Confirm:/i })).toBeNull()

    // Subcase B: Space hold -> >450ms 422 -> pre-keyup & post-keyup compat click do NOT open .confirmstep,
    // and immediate fresh assistive click right afterward DOES open .confirmstep!
    holdBtn.focus()
    fireEvent.keyDown(holdBtn, { key: ' ' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(writes).toHaveLength(2)
    act(() => { vi.advanceTimersByTime(600) })
    await act(async () => {
      writes[1].resolve(json({ detail: 'slow 422 space refusal' }, 422))
      await Promise.resolve()
      await Promise.resolve()
    })
    // Pre-keyup click is drained while Space is still held
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/i })).toBeNull()

    // Space keyup drains Firefox synthesized click, then immediate fresh assistive click opens .confirmstep
    fireEvent.keyUp(holdBtn, { key: ' ' })
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/i })).toBeNull()

    fireEvent.click(holdBtn)
    expect(screen.getByRole('group', { name: /Confirm:/i })).toBeTruthy()
  })

  it('F4: cancels armed 900ms hold on visibilitychange, pagehide, popstate, capture scroll, and resize with deterministic cleanup', async () => {
    let posts = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') {
        posts += 1
        return Promise.resolve(json({ resolved: true, task_id: TASK_1 }))
      }
      if (String(input) === '/api/console/stale') return Promise.resolve(json({ tasks: [MIXED_TASKS[0]] }))
      throw new Error(`unexpected ${String(input)}`)
    })

    const removeWindowSpy = vi.spyOn(window, 'removeEventListener')
    const removeDocSpy = vi.spyOn(document, 'removeEventListener')
    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)
    const input = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    const holdBtn = screen.getByRole('button', { name: new RegExp(TASK_1) })
    fireEvent.change(input, { target: { value: 'Testing F4 hold cancellations.' } })

    vi.useFakeTimers({ now: 1_700_000_800_000 })

    const triggerCases: Array<{ name: string; fire: () => void }> = [
      {
        name: 'visibilitychange',
        fire: () => {
          const origHidden = Object.getOwnPropertyDescriptor(document, 'hidden')
          const origVis = Object.getOwnPropertyDescriptor(document, 'visibilityState')
          try {
            Object.defineProperty(document, 'hidden', { configurable: true, get: () => true })
            Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' })
            document.dispatchEvent(new Event('visibilitychange'))
          } finally {
            if (origHidden) Object.defineProperty(document, 'hidden', origHidden)
            else Object.defineProperty(document, 'hidden', { configurable: true, get: () => false })
            if (origVis) Object.defineProperty(document, 'visibilityState', origVis)
            else Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'visible' })
          }
        },
      },
      { name: 'pagehide', fire: () => { window.dispatchEvent(new Event('pagehide')) } },
      { name: 'popstate', fire: () => { window.dispatchEvent(new Event('popstate')) } },
      { name: 'scroll', fire: () => { container.dispatchEvent(new Event('scroll', { bubbles: false })) } },
      { name: 'resize', fire: () => { window.dispatchEvent(new Event('resize')) } },
    ]

    for (const [idx, tc] of triggerCases.entries()) {
      removeWindowSpy.mockClear()
      removeDocSpy.mockClear()
      dispatchPointer(holdBtn, 'pointerdown', { button: 0, pointerId: idx + 40, isPrimary: true })
      expect(holdBtn.className).toContain('holding')
      act(() => { vi.advanceTimersByTime(400) })
      act(() => { tc.fire() })
      expect(holdBtn.className).not.toContain('holding')

      expect(removeDocSpy.mock.calls.some(([type]) => type === 'visibilitychange')).toBe(true)
      expect(removeWindowSpy.mock.calls.some(([type]) => type === 'pagehide')).toBe(true)
      expect(removeWindowSpy.mock.calls.some(([type]) => type === 'popstate')).toBe(true)
      expect(removeWindowSpy.mock.calls.some(([type, , capture]) =>
        type === 'scroll' && (capture === true || Boolean((capture as EventListenerOptions)?.capture)))).toBe(true)
      expect(removeWindowSpy.mock.calls.some(([type]) => type === 'resize')).toBe(true)

      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await Promise.resolve()
      })
      expect(posts).toBe(0)
    }
  })

  it('[R2-F2] persists 409 stale refusal and 200 OK confirmation across issue 941 route unmount/remount inside SeatMemoryScope, survives 500 re-read, and clears on healthy unmount or seat switch', async () => {
    const SEAT_B: Seat = { handle: 'ops-lead', display_name: 'Ops Lead' }
    const post1 = deferred<Response>()
    let taskOpen = true
    let failReads = false

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') return post1.promise
      if (String(input) === '/api/console/stale') {
        if (failReads) return Promise.resolve(json({ detail: 'stale store unavailable' }, 500))
        return Promise.resolve(json({ tasks: taskOpen ? [MIXED_TASKS[0]] : [] }))
      }
      throw new Error(`unexpected ${String(input)}`)
    })

    function ScopedHost({ mounted, seat = SEAT }: { mounted: boolean; seat?: Seat }) {
      const store = useSeatMemory(seat.handle)
      return (
        <Drafts.Provider value={store}>
          <main className="console">
            {mounted ? <StaleTasks seat={seat} /> : <p>away</p>}
          </main>
        </Drafts.Provider>
      )
    }

    // Part A: 409 settling while unmounted hydrates on remount when TASK_1 is gone
    const viewA = render(<SeatMemoryScope><ScopedHost mounted /></SeatMemoryScope>)
    expandDetails(viewA.container)
    const inputA = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    fireEvent.change(inputA, { target: { value: 'Resolving across unmount.' } })
    fireEvent.click(screen.getByRole('button', { name: new RegExp(TASK_1) }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/i })).getByRole('button', { name: /Confirm:/i }))

    viewA.rerender(<SeatMemoryScope><ScopedHost mounted={false} /></SeatMemoryScope>)
    taskOpen = false
    await act(async () => {
      post1.resolve(json({ detail: 'task already closed by ops-backup' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })

    viewA.rerender(<SeatMemoryScope><ScopedHost mounted /></SeatMemoryScope>)
    expandDetails(viewA.container)
    expect(await screen.findByText(/No open stale tasks across the campus\./i)).toBeTruthy()
    expect(screen.getByText(/task already closed by ops-backup/i)).toBeTruthy()

    // Healthy settled unmount clears presented banner
    viewA.rerender(<SeatMemoryScope><ScopedHost mounted={false} /></SeatMemoryScope>)
    viewA.rerender(<SeatMemoryScope><ScopedHost mounted /></SeatMemoryScope>)
    expandDetails(viewA.container)
    await screen.findByText(/No open stale tasks across the campus\./i)
    expect(screen.queryByText(/task already closed by ops-backup/i)).toBeNull()
    viewA.unmount()

    // Part B: 200 OK settling while unmounted survives failed 500 follow-up read and clears on seat switch
    vi.restoreAllMocks()
    const post2 = deferred<Response>()
    taskOpen = true
    failReads = false
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') return post2.promise
      if (String(input) === '/api/console/stale') {
        if (failReads) return Promise.resolve(json({ detail: 'stale store unavailable' }, 500))
        return Promise.resolve(json({ tasks: [MIXED_TASKS[0]] }))
      }
      throw new Error(`unexpected ${String(input)}`)
    })

    const viewB = render(<SeatMemoryScope><ScopedHost mounted /></SeatMemoryScope>)
    expandDetails(viewB.container)
    const inputB = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    fireEvent.change(inputB, { target: { value: 'Resolving before 500 follow-up.' } })
    fireEvent.click(screen.getByRole('button', { name: new RegExp(TASK_1) }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/i })).getByRole('button', { name: /Confirm:/i }))

    viewB.rerender(<SeatMemoryScope><ScopedHost mounted={false} /></SeatMemoryScope>)
    failReads = true
    await act(async () => {
      post2.resolve(json({ resolved: true, task_id: TASK_1 }, 200))
      await Promise.resolve()
      await Promise.resolve()
    })

    viewB.rerender(<SeatMemoryScope><ScopedHost mounted /></SeatMemoryScope>)
    expandDetails(viewB.container)
    expect(await screen.findByText(/stale store unavailable/i)).toBeTruthy()
    expect(screen.getByText(`Stale clock ${TASK_1} resolved.`)).toBeTruthy()

    // Unmount during 500 read preserves banner on remount
    viewB.rerender(<SeatMemoryScope><ScopedHost mounted={false} /></SeatMemoryScope>)
    viewB.rerender(<SeatMemoryScope><ScopedHost mounted /></SeatMemoryScope>)
    expandDetails(viewB.container)
    expect(await screen.findByText(`Stale clock ${TASK_1} resolved.`)).toBeTruthy()

    // Seat switch clears banner immediately
    failReads = false
    viewB.rerender(<SeatMemoryScope><ScopedHost mounted seat={SEAT_B} /></SeatMemoryScope>)
    expect(viewB.container.textContent).not.toContain(`Stale clock ${TASK_1} resolved.`)
  })

  it('[R2-F3] visibilitychange (hidden) and pagehide during in-flight pointer-committed POST leak 0 listeners and allow immediate bare assistive click', async () => {
    const writes: Array<ReturnType<typeof deferred<Response>>> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') {
        const d = deferred<Response>()
        writes.push(d)
        return d.promise
      }
      if (String(input) === '/api/console/stale') return Promise.resolve(json({ tasks: [MIXED_TASKS[0]] }))
      throw new Error(`unexpected ${String(input)}`)
    })

    const activeWin = new Set<string>()
    const origAdd = window.addEventListener.bind(window)
    const origRem = window.removeEventListener.bind(window)
    const ids = new WeakMap<object, number>()
    let seq = 1
    const tag = (type: string, fn: unknown, opts: unknown) => {
      const cap = typeof opts === 'boolean' ? opts : Boolean((opts as AddEventListenerOptions)?.capture)
      let id = 0
      if (fn && (typeof fn === 'object' || typeof fn === 'function')) {
        id = ids.get(fn as object) || 0
        if (!id) { id = seq++; ids.set(fn as object, id) }
      }
      return `${type}:${id}:${cap}`
    }
    vi.spyOn(window, 'addEventListener').mockImplementation((t, fn, opts) => {
      if (t === 'pointerup' || t === 'pointercancel') activeWin.add(tag(t, fn, opts))
      return origAdd(t, fn, opts)
    })
    vi.spyOn(window, 'removeEventListener').mockImplementation((t, fn, opts) => {
      if (t === 'pointerup' || t === 'pointercancel') activeWin.delete(tag(t, fn, opts))
      return origRem(t, fn, opts)
    })

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)
    const input = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    const holdBtn = screen.getByRole('button', { name: new RegExp(TASK_1) }) as HTMLButtonElement
    fireEvent.change(input, { target: { value: 'Checking R2-F3 teardown.' } })

    vi.useFakeTimers({ now: 1_700_000_900_000 })
    for (const [idx, mode] of (['visibilitychange', 'pagehide'] as const).entries()) {
      dispatchPointer(holdBtn, 'pointerdown', { button: 0, pointerId: 50 + idx, isPrimary: true })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await Promise.resolve()
      })
      expect(activeWin.size).toBe(2)

      if (mode === 'visibilitychange') {
        Object.defineProperty(document, 'hidden', { configurable: true, get: () => true })
        Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' })
        act(() => { document.dispatchEvent(new Event('visibilitychange')) })
        Object.defineProperty(document, 'hidden', { configurable: true, get: () => false })
        Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'visible' })
      } else {
        act(() => { window.dispatchEvent(new Event('pagehide')) })
      }
      expect(activeWin.size).toBe(0)

      await act(async () => {
        vi.advanceTimersByTime(600)
        writes[idx].resolve(json({ detail: 'refused by server' }, 422))
        await Promise.resolve()
        await Promise.resolve()
      })
      expect(holdBtn.disabled).toBe(false)
      expect(activeWin.size).toBe(0)

      fireEvent.click(holdBtn)
      const group = screen.getByRole('group', { name: /Confirm:/i })
      expect(group).toBeTruthy()
      fireEvent.keyDown(group, { key: 'Escape' })
      expect(screen.queryByRole('group', { name: /Confirm:/i })).toBeNull()
    }
  })

  it('[R2-F4] mid-hold abort (scroll, resize, visualViewport, popstate, contextmenu, blur) suppresses trailing click when pointer releases >450ms later, while fresh tap opens confirmstep', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      if (String(input) === '/api/console/stale') return Promise.resolve(json({ tasks: [MIXED_TASKS[0]] }))
      throw new Error(`unexpected ${String(input)}`)
    })

    const vvTarget = new EventTarget()
    const origVv = Object.getOwnPropertyDescriptor(window, 'visualViewport')
    Object.defineProperty(window, 'visualViewport', { configurable: true, value: vvTarget })

    try {
      const { container } = render(
        <MemoryHost>
          <main className="console">
            <StaleTasks seat={SEAT} />
          </main>
        </MemoryHost>,
      )
      expandDetails(container)
      const input = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
      const holdBtn = screen.getByRole('button', { name: new RegExp(TASK_1) })
      fireEvent.change(input, { target: { value: 'Checking R2-F4 mid-hold abort release.' } })

      vi.useFakeTimers({ now: 1_700_001_000_000 })
      const aborts: Array<[string, () => void, boolean]> = [
        ['scroll', () => { window.dispatchEvent(new Event('scroll')) }, true],
        ['resize', () => { window.dispatchEvent(new Event('resize')) }, true],
        ['visualViewport.resize', () => { vvTarget.dispatchEvent(new Event('resize')) }, true],
        ['visualViewport.scroll', () => { vvTarget.dispatchEvent(new Event('scroll')) }, true],
        ['popstate', () => { window.dispatchEvent(new Event('popstate')) }, false],
        ['contextmenu', () => { fireEvent.contextMenu(holdBtn) }, true],
        ['blur', () => { fireEvent.blur(holdBtn) }, true],
      ]

      for (const [idx, [label, trigger, longRelease]] of aborts.entries()) {
        const pid = 80 + idx
        dispatchPointer(holdBtn, 'pointerdown', { button: 0, pointerId: pid, isPrimary: true })
        act(() => { vi.advanceTimersByTime(200) })
        act(() => { trigger() })
        expect(holdBtn.className, `${label} must cancel hold`).not.toContain('holding')

        if (longRelease) {
          act(() => { vi.advanceTimersByTime(650) })
        }
        dispatchPointer(holdBtn, 'pointerup', { button: 0, pointerId: pid, isPrimary: true })
        fireEvent.click(holdBtn)
        expect(screen.queryByRole('group', { name: /Confirm:/i }), `${label} trailing click`).toBeNull()

        dispatchPointer(holdBtn, 'pointerdown', { button: 0, pointerId: pid + 100, isPrimary: true })
        act(() => { vi.advanceTimersByTime(40) })
        dispatchPointer(holdBtn, 'pointerup', { button: 0, pointerId: pid + 100, isPrimary: true })
        fireEvent.click(holdBtn)
        const group = screen.getByRole('group', { name: /Confirm:/i })
        expect(group, `${label} fresh tap`).toBeTruthy()
        fireEvent.keyDown(group, { key: 'Escape' })
      }
    } finally {
      if (origVv) Object.defineProperty(window, 'visualViewport', origVv)
      else delete (window as unknown as Record<string, unknown>).visualViewport
    }
  })

  it('[R2-F5] withholds stale pre-collapse controls/readouts on StaleTasks and ConsoleHealth when collapsed <details> re-expands while fresh GET is in flight', async () => {
    let staleReads = 0
    let healthReads = 0
    const secondStale = deferred<Response>()
    const secondHealth = deferred<Response>()

    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      if (url === '/api/console/stale') {
        staleReads += 1
        if (staleReads === 1) return Promise.resolve(json({ tasks: [MIXED_TASKS[0]] }))
        return secondStale.promise
      }
      if (url === '/api/console/health') {
        healthReads += 1
        if (healthReads === 1) return Promise.resolve(json(HEALTH_OK))
        return secondHealth.promise
      }
      throw new Error(`unexpected ${url}`)
    })

    // 1. StaleTasks collapse/re-expand
    const staleView = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    const staleDetails = expandDetails(staleView.container)
    await screen.findByRole('button', { name: new RegExp(TASK_1) })
    expect(staleReads).toBe(1)

    staleDetails.open = false
    fireEvent(staleDetails, new Event('toggle'))
    staleDetails.open = true
    fireEvent(staleDetails, new Event('toggle'))
    await waitFor(() => expect(staleReads).toBe(2))

    expect(screen.queryByRole('button', { name: new RegExp(TASK_1) })).toBeNull()
    expect(screen.queryByText(/No open stale tasks across the campus\./i)).toBeNull()

    await act(async () => {
      secondStale.resolve(json({ tasks: [] }))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(await screen.findByText(/No open stale tasks across the campus\./i)).toBeTruthy()
    staleView.unmount()

    // 2. ConsoleHealth collapse/re-expand
    const healthView = render(
      <main className="console">
        <ConsoleHealth seat={SEAT} />
      </main>,
    )
    const healthDetails = expandDetails(healthView.container)
    await screen.findByText('reachable')
    expect(healthReads).toBe(1)

    healthDetails.open = false
    fireEvent(healthDetails, new Event('toggle'))
    healthDetails.open = true
    fireEvent(healthDetails, new Event('toggle'))
    await waitFor(() => expect(healthReads).toBe(2))

    expect(screen.queryByText('reachable')).toBeNull()
    await act(async () => {
      secondHealth.resolve(json({
        ...HEALTH_OK,
        db_reachable: false,
        last_beat_at: null,
        last_beat_age_seconds: null,
        provider_breaker_open: null,
        spend_ceiling_reached: null,
        spend_this_month_usd: null,
      }))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(await screen.findByText('not reachable')).toBeTruthy()
  })
})

describe('ConsoleHealth Refresh focus ownership', () => {
  it.each([
    ['a successful opening', () => json(HEALTH_OK), 500],
    ['the same refusal', () => json({ detail: 'health read refused' }, 403), 403],
  ] as const)('focuses only the new refusal when Refresh is activated at the first commit after %s', async (_label, opening, code) => {
    const reply = deferred<Response>()
    const fetchSpy = vi.spyOn(globalThis, 'fetch')
      .mockResolvedValueOnce(opening())
      .mockReturnValueOnce(reply.promise)

    // Activate the real control when it first becomes usable, before passive
    // effects for the opening result can consume the new focus request.
    let clicked = false
    function refreshOnCommit() {
      const button = screen.queryByRole<HTMLButtonElement>('button', { name: 'Refresh' })
      if (clicked || !button || button.disabled) return
      clicked = true
      button.focus()
      button.click()
    }
    const { container } = render(
      <Profiler id="health" onRender={refreshOnCommit}>
        <ConsoleHealth seat={SEAT} />
      </Profiler>,
    )
    await act(async () => { expandDetails(container) })
    expect(fetchSpy).toHaveBeenCalledTimes(2)
    const refresh = screen.getByRole<HTMLButtonElement>('button', { name: 'Refresh' })
    expect(refresh.disabled).toBe(true)
    expect(document.activeElement).toBe(refresh)

    await act(async () => { reply.resolve(json({ detail: 'health read refused' }, code)) })
    const refusal = container.querySelector('p.escrefused[role="status"]')
    expect(refusal?.textContent).toContain('health read refused')
    expect(refresh.disabled).toBe(false)
    expect(document.activeElement).toBe(refusal)
  })

  it('leaves focus on a control chosen while the Refresh reply was pending', async () => {
    const reply = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(json(HEALTH_OK)).mockReturnValueOnce(reply.promise)
    const { container } = render(<><ConsoleHealth seat={SEAT} /><button>Other</button></>)
    await act(async () => { expandDetails(container) })
    const refresh = screen.getByRole('button', { name: 'Refresh' })
    refresh.focus()
    fireEvent.click(refresh)
    const other = screen.getByRole('button', { name: 'Other' })
    other.focus()
    await act(async () => { reply.resolve(json({ detail: 'health read refused' }, 500)) })
    expect(container.querySelector('p.escrefused')?.textContent).toContain('health read refused')
    expect(document.activeElement).toBe(other)
  })

  it.each([
    ['reopen', 403],
    ['replace the reader', 403],
    ['replace the reader', 200],
  ] as const)('does not pass a pending Refresh to a later read when we %s (HTTP %i)', async (action, status) => {
    const refreshReply = deferred<Response>()
    const laterReply = deferred<Response>()
    const fetchSpy = vi.spyOn(globalThis, 'fetch')
      .mockResolvedValueOnce(json(HEALTH_OK))
      .mockReturnValueOnce(refreshReply.promise)
      .mockReturnValueOnce(laterReply.promise)
    const view = (check: () => void) => (
      <SessionEnds.Provider value={check}>
        <ConsoleHealth seat={SEAT} />
      </SessionEnds.Provider>
    )
    const { container, rerender } = render(view(vi.fn()))
    await act(async () => { expandDetails(container) })
    const refresh = screen.getByRole('button', { name: 'Refresh' })
    refresh.focus()
    fireEvent.click(refresh)
    expect(fetchSpy).toHaveBeenCalledTimes(2)
    if (action === 'reopen') {
      const details = container.querySelector('details')!
      details.open = false
      fireEvent(details, new Event('toggle'))
      expandDetails(container)
    } else {
      rerender(view(vi.fn()))
    }
    expect(fetchSpy).toHaveBeenCalledTimes(3)
    const before = document.activeElement
    const later = status === 200 ? json(HEALTH_OK) : json({ detail: 'later refusal' }, 403)
    function checkLaterRead() {
      expect(screen.getByRole<HTMLButtonElement>('button', { name: 'Refresh' }).disabled).toBe(false)
      if (status === 200) expect(screen.getByText('reachable')).toBeTruthy()
      else expect(container.querySelector('p.escrefused')?.textContent).toContain('later refusal')
      expect(container.textContent).not.toContain('Console health refreshed.')
      expect(document.activeElement).toBe(before)
    }
    await act(async () => { laterReply.resolve(later) })
    checkLaterRead()
    await act(async () => { refreshReply.resolve(json({ detail: 'stale refusal' }, 500)) })
    checkLaterRead()
  })
})

describe('StaleTasks acts pressed at the commit that shows an answer, before its passive effects', () => {
  it('says and focuses the answer to a second Refresh pressed the moment the first answer shows', async () => {
    const secondAnswer = deferred<Response>()
    const fetchSpy = vi.spyOn(globalThis, 'fetch')
      .mockResolvedValueOnce(json({ tasks: [MIXED_TASKS[0]] }))
      .mockResolvedValueOnce(json({ tasks: [MIXED_TASKS[0]] }))
      .mockReturnValueOnce(secondAnswer.promise)

    // The Profiler reports inside the commit: the first answer is on the
    // screen and the button is usable, but no passive effect has run yet.
    let pressedAgain = false
    function pressAtCommit() {
      const button = screen.queryByRole<HTMLButtonElement>('button', { name: 'Refresh' })
      if (pressedAgain || !button || button.disabled) return
      if (!screen.queryByText('Stale tasks refreshed.')) return
      pressedAgain = true
      button.focus()
      button.click()
    }
    const { container } = render(
      <Profiler id="stale" onRender={pressAtCommit}>
        <StaleTasks seat={SEAT} />
      </Profiler>,
    )
    await act(async () => { expandDetails(container) })
    const refresh = screen.getByRole<HTMLButtonElement>('button', { name: 'Refresh' })
    const status = container.querySelector('details > p[role="status"][tabindex="-1"]') as HTMLElement
    refresh.focus()
    await act(async () => { refresh.click() })
    expect(pressedAgain).toBe(true)
    expect(fetchSpy).toHaveBeenCalledTimes(3)
    expect(refresh.disabled).toBe(true)
    expect(status.textContent).toBe('')

    await act(async () => { secondAnswer.resolve(json({ tasks: [MIXED_TASKS[0]] })) })
    expect(refresh.disabled).toBe(false)
    expect(status.textContent).toBe('Stale tasks refreshed.')
    expect(document.activeElement).toBe(status)
  })

  it('does not show a refusal again after the card is closed the moment that refusal shows', async () => {
    let gets = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') return json({ detail: 'clock already resolved elsewhere' }, 409)
      gets += 1
      return json({ tasks: gets === 1 ? [MIXED_TASKS[0]] : [] })
    })

    let closedOnRefusal = false
    function closeAtCommit() {
      if (closedOnRefusal || !screen.queryByText(/No open stale tasks/)) return
      if (!screen.queryByText('clock already resolved elsewhere')) return
      closedOnRefusal = true
      const details = document.querySelector('details') as HTMLDetailsElement
      details.open = false
      details.dispatchEvent(new Event('toggle'))
    }
    const { container } = render(
      <Profiler id="stale" onRender={closeAtCommit}>
        <StaleTasks seat={SEAT} />
      </Profiler>,
    )
    await act(async () => { expandDetails(container) })
    fireEvent.change(screen.getByRole('textbox', { name: new RegExp(TASK_1) }), {
      target: { value: 'Answering a clock somebody else has closed.' },
    })
    fireEvent.keyDown(screen.getByRole('button', { name: new RegExp(TASK_1) }), { key: 'Enter' })
    const confirm = within(screen.getByRole('group', { name: /Confirm:/i })).getByRole('button', { name: /Confirm:/i })
    await act(async () => { fireEvent.click(confirm) })
    expect(closedOnRefusal).toBe(true)
    expect(container.querySelector('button')).toBeNull()

    await act(async () => { expandDetails(container) })
    expect(screen.getByText(/No open stale tasks/)).toBeTruthy()
    expect(screen.queryByText('clock already resolved elsewhere')).toBeNull()
  })
})

describe('Local Brutal Pre-Attack cures (P1-1..P1-4 & P2-5..P2-7)', () => {
  it('[P1-1] dual StaleTasks mounts emit strictly unique DOM IDs and wired aria/htmlFor refs including confirm/cancel controls', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      if (String(input) === '/api/console/stale') return Promise.resolve(json({ tasks: [MIXED_TASKS[0]] }))
      throw new Error(`unexpected ${String(input)}`)
    })

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <div data-testid="stale-mount-a">
            <StaleTasks seat={SEAT} />
          </div>
          <div data-testid="stale-mount-b">
            <StaleTasks seat={SEAT} />
          </div>
        </main>
      </MemoryHost>,
    )

    const mountA = screen.getByTestId('stale-mount-a')
    const mountB = screen.getByTestId('stale-mount-b')
    expandDetails(mountA)
    expandDetails(mountB)

    const inputA = await within(mountA).findByRole('textbox', { name: new RegExp(TASK_1) })
    const inputB = await within(mountB).findByRole('textbox', { name: new RegExp(TASK_1) })
    fireEvent.change(inputA, { target: { value: 'Checking unique IDs in mount A.' } })
    fireEvent.change(inputB, { target: { value: 'Checking unique IDs in mount B.' } })

    fireEvent.keyDown(within(mountA).getByRole('button', { name: new RegExp(TASK_1) }), { key: 'Enter' })
    fireEvent.keyDown(within(mountB).getByRole('button', { name: new RegExp(TASK_1) }), { key: 'Enter' })

    const allIds = Array.from(container.querySelectorAll('[id]')).map((el) => el.id)
    expect(allIds.length).toBeGreaterThanOrEqual(16)
    expect(new Set(allIds).size).toBe(allIds.length)

    // Labels and ARIA refs in each mount must resolve strictly within that mount
    expect(inputA.id).not.toBe(inputB.id)
    const labelA = mountA.querySelector(`label[for="${CSS.escape(inputA.id)}"]`)
    const labelB = mountB.querySelector(`label[for="${CSS.escape(inputB.id)}"]`)
    expect(labelA).toBeTruthy()
    expect(labelB).toBeTruthy()
  })

  it.each([
    ['task_id containing whitespace ("task 1")', { ...MIXED_TASKS[0], task_id: 'task 1' }],
    ['task_id containing only invisible ZWSP', { ...MIXED_TASKS[0], task_id: '\u200b' }],
    ['card_id containing whitespace', { ...MIXED_TASKS[0], card_id: 'card 1' }],
    ['appeal_id containing only invisible ZWSP', { ...MIXED_TASKS[1], appeal_id: '\u200b' }],
    ['kind containing only invisible ZWSP', { ...MIXED_TASKS[0], kind: '\u200b' }],
    ['held_by containing only invisible ZWSP', { ...MIXED_TASKS[1], held_by: '\u200b' }],
  ])('[P1-2] rejects malformed StaleTaskRow payload: %s', async (_label, badRow) => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(json({ tasks: [badRow] }))

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)

    const refused = await waitFor(() => {
      const el = container.querySelector('p.escrefused[role="status"]')
      expect(el).toBeTruthy()
      return el as HTMLElement
    })
    expect(refused.textContent).toContain('incomplete')
    expect(screen.queryByRole('article')).toBeNull()
  })

  it('[P1-3] ConsoleHealth keyboard-focused Refresh -> error hands focus to .escrefused', async () => {
    let calls = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(() => {
      calls += 1
      if (calls === 1) return Promise.resolve(json(HEALTH_OK))
      return Promise.resolve(json({ detail: 'health backend refused' }, 500))
    })

    const { container } = render(
      <main className="console">
        <ConsoleHealth seat={SEAT} />
      </main>,
    )
    expandDetails(container)
    await screen.findByText('reachable')

    const refreshBtn = screen.getByRole('button', { name: 'Refresh' })
    refreshBtn.focus()
    expect(document.activeElement).toBe(refreshBtn)
    fireEvent.click(refreshBtn)

    const refused = await waitFor(() => {
      const el = container.querySelector('p.escrefused[role="status"]')
      expect(el).toBeTruthy()
      return el as HTMLElement
    })
    expect(refused.textContent).toContain('health backend refused')
    await waitFor(() => expect(document.activeElement).toBe(refused))
  })

  it('[P1-4] StaleTasks 409/404 conflict refresh that unmounts the stale row moves focus to panel refusal banner instead of document.body', async () => {
    let gets = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      if (init?.method === 'POST') {
        return Promise.resolve(json({ detail: 'clock already resolved elsewhere' }, 409))
      }
      if (String(input) === '/api/console/stale') {
        gets += 1
        return Promise.resolve(json({ tasks: gets === 1 ? [MIXED_TASKS[0]] : [] }))
      }
      throw new Error(`unexpected ${String(input)}`)
    })

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)

    const input = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    const holdBtn = screen.getByRole('button', { name: new RegExp(TASK_1) })
    fireEvent.change(input, { target: { value: 'Attempting resolve on already-closed clock.' } })
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const confirmBtn = within(screen.getByRole('group', { name: /Confirm:/i })).getByRole('button', { name: /Confirm:/i })
    confirmBtn.focus()
    fireEvent.click(confirmBtn)

    await waitFor(() => expect(gets).toBe(2))
    await waitFor(() => expect(screen.queryByRole('article')).toBeNull())
    const panelRefusal = container.querySelector('p.escrefused[role="status"][tabindex="-1"]') as HTMLElement
    expect(panelRefusal).toBeTruthy()
    expect(panelRefusal.textContent).toContain('clock already resolved elsewhere')
    await waitFor(() => expect(document.activeElement).toBe(panelRefusal))
  })

  it('[P2-6] rejects duplicate appeal_id on task_id === null rows as incomplete payload', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(
      json({
        tasks: [
          { ...MIXED_TASKS[1], appeal_id: APPEAL_1 },
          { ...MIXED_TASKS[1], appeal_id: APPEAL_1, age_minutes: 90 },
        ],
      }),
    )

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)

    const refused = await waitFor(() => {
      const el = container.querySelector('p.escrefused[role="status"]')
      expect(el).toBeTruthy()
      return el as HTMLElement
    })
    expect(refused.textContent).toContain('incomplete')
    expect(screen.queryByRole('article')).toBeNull()
  })

  it('[R1 P1-4] persists non-409/404/403 (503) refusal across unmount/remount when tasks becomes empty and triggers re-read', async () => {
    const postDeferred = deferred<Response>()
    let gets = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      const method = init?.method || 'GET'
      if (method === 'GET' && url === '/api/console/stale') {
        gets += 1
        return json(gets === 1 ? { tasks: [MIXED_TASKS[0]] } : { tasks: [] })
      }
      if (method === 'POST' && url.endsWith(`/${TASK_1}/resolve`)) {
        return postDeferred.promise
      }
      throw new Error(`unexpected ${method} ${url}`)
    })

    const Host = ({ mounted }: { mounted: boolean }) => (
      <MemoryHost>
        <main className="console">
          {mounted && <StaleTasks seat={SEAT} />}
        </main>
      </MemoryHost>
    )
    const view = render(<Host mounted />)
    expandDetails(view.container)
    const input = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    fireEvent.change(input, { target: { value: 'Resolving task 1 before 503.' } })
    fireEvent.keyDown(screen.getByRole('button', { name: new RegExp(TASK_1) }), { key: 'Enter' })
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/i })).getByRole('button', { name: /Confirm:/i }))

    // Unmount while 503 POST is still in flight
    view.rerender(<Host mounted={false} />)
    await act(async () => {
      postDeferred.resolve(json({ detail: 'Database temporarily unavailable.' }, 503))
      await Promise.resolve()
      await Promise.resolve()
    })

    // Remount and expand -> must re-fetch (gets === 2) and display the persisted 503 refusal
    view.rerender(<Host mounted />)
    expandDetails(view.container)
    await waitFor(() => expect(gets).toBe(2))
    await waitFor(() => expect(view.container.textContent).toContain('Database temporarily unavailable.'))
  })

  it('[R1 P1-5] concurrent multi-row TASK_1 409 + TASK_2 200 preserves TASK_1 refusal when deferred GET returns empty tasks', async () => {
    const task2Deferred = deferred<Response>()
    const task2Row: StaleTaskRow = {
      task_id: TASK_2,
      card_id: CARD_2,
      kind: 'waiting_card',
      opened_at: '2026-12-20T18:10:00Z',
      age_minutes: 110,
    }
    let gets = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      const method = init?.method || 'GET'
      if (method === 'GET' && url === '/api/console/stale') {
        gets += 1
        return json(gets === 1 ? { tasks: [MIXED_TASKS[0], task2Row] } : { tasks: [] })
      }
      if (method === 'POST' && url.endsWith(`/${TASK_1}/resolve`)) {
        return json({ detail: 'Task 1 was already closed elsewhere.' }, 409)
      }
      if (method === 'POST' && url.endsWith(`/${TASK_2}/resolve`)) {
        return task2Deferred.promise
      }
      throw new Error(`unexpected ${method} ${url}`)
    })

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)
    const input1 = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    const input2 = screen.getByRole('textbox', { name: new RegExp(TASK_2) })
    fireEvent.change(input1, { target: { value: 'Resolving task 1.' } })
    fireEvent.change(input2, { target: { value: 'Resolving task 2.' } })

    const row1 = screen.getByRole('textbox', { name: new RegExp(TASK_1) }).closest('article') as HTMLElement
    const row2 = screen.getByRole('textbox', { name: new RegExp(TASK_2) }).closest('article') as HTMLElement

    // Start TASK_2 POST (held in flight)
    fireEvent.keyDown(within(row2).getByRole('button', { name: new RegExp(TASK_2) }), { key: 'Enter' })
    fireEvent.click(within(row2).getByRole('button', { name: /Confirm:/i }))

    // TASK_1 fails 409 immediately while TASK_2 is still in flight
    fireEvent.keyDown(within(row1).getByRole('button', { name: new RegExp(TASK_1) }), { key: 'Enter' })
    fireEvent.click(within(row1).getByRole('button', { name: /Confirm:/i }))
    await waitFor(() => expect(container.textContent).toContain('Task 1 was already closed elsewhere.'))

    // Now TASK_2 resolves 200 -> deferred GET returns tasks: [] -> BOTH TASK_2 confirmation AND TASK_1 refusal must survive!
    await act(async () => {
      task2Deferred.resolve(json({ ok: true }, 200))
      await Promise.resolve()
      await Promise.resolve()
    })
    await waitFor(() => expect(gets).toBe(2))
    await waitFor(() => expect(screen.queryByRole('article')).toBeNull())
    expect(container.textContent).toContain(`Stale clock ${TASK_2} resolved.`)
    expect(container.textContent).toContain('Task 1 was already closed elsewhere.')
  })

  it('[R1 P1-5] unmounting after TASK_1 409 while TASK_2 is in flight still flushes pendingConflictRefresh via markActed', async () => {
    const task2Deferred = deferred<Response>()
    const task2Row: StaleTaskRow = {
      task_id: TASK_2,
      card_id: CARD_2,
      kind: 'waiting_card',
      opened_at: '2026-12-20T18:10:00Z',
      age_minutes: 110,
    }
    let gets = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      const method = init?.method || 'GET'
      if (method === 'GET' && url === '/api/console/stale') {
        gets += 1
        return json(gets === 1 ? { tasks: [MIXED_TASKS[0], task2Row] } : { tasks: [] })
      }
      if (method === 'POST' && url.endsWith(`/${TASK_1}/resolve`)) {
        return json({ detail: 'Task 1 stale conflict.' }, 409)
      }
      if (method === 'POST' && url.endsWith(`/${TASK_2}/resolve`)) {
        return task2Deferred.promise
      }
      throw new Error(`unexpected ${method} ${url}`)
    })

    const Host = ({ mounted }: { mounted: boolean }) => (
      <MemoryHost>
        <main className="console">
          {mounted && <StaleTasks seat={SEAT} />}
        </main>
      </MemoryHost>
    )
    const view = render(<Host mounted />)
    expandDetails(view.container)
    fireEvent.change(await screen.findByRole('textbox', { name: new RegExp(TASK_1) }), { target: { value: 'Resolving task 1.' } })
    fireEvent.change(screen.getByRole('textbox', { name: new RegExp(TASK_2) }), { target: { value: 'Resolving task 2.' } })

    const row1 = screen.getByRole('textbox', { name: new RegExp(TASK_1) }).closest('article') as HTMLElement
    const row2 = screen.getByRole('textbox', { name: new RegExp(TASK_2) }).closest('article') as HTMLElement
    fireEvent.keyDown(within(row2).getByRole('button', { name: new RegExp(TASK_2) }), { key: 'Enter' })
    fireEvent.click(within(row2).getByRole('button', { name: /Confirm:/i }))
    fireEvent.keyDown(within(row1).getByRole('button', { name: new RegExp(TASK_1) }), { key: 'Enter' })
    fireEvent.click(within(row1).getByRole('button', { name: /Confirm:/i }))
    await waitFor(() => expect(view.container.textContent).toContain('Task 1 stale conflict.'))

    // Unmount while TASK_2 is still pending -> resolve TASK_2 with 500 -> remount must trigger fresh GET (gets === 2)
    view.rerender(<Host mounted={false} />)
    await act(async () => {
      task2Deferred.resolve(json({ detail: 'Task 2 failed.' }, 500))
      await Promise.resolve()
      await Promise.resolve()
    })
    view.rerender(<Host mounted />)
    expandDetails(view.container)
    await waitFor(() => expect(gets).toBe(2))
    await waitFor(() => expect(view.container.textContent).toContain('Task 1 stale conflict.'))
  })
})



describe('a hold goes on while it is held, and stops when it is let go or interrupted', () => {
  const LONG = 'Facilities took the work order and will replace the third-floor valve before the evening shift.'
  const pid = { mouse: 1, touch: 2 } as const
  const pointer = (btn: HTMLElement, by: 'mouse' | 'touch', type: 'pointerdown' | 'pointerup') =>
    dispatchPointer(btn, type, { button: 0, pointerId: pid[by], isPrimary: true, pointerType: by })
  const finger = (btn: HTMLElement, type: 'touchstart' | 'touchend') => {
    const at = { identifier: 7, clientX: 0, clientY: 0 }
    const ev = new Event(type, { bubbles: true, cancelable: true })
    Object.defineProperty(ev, 'changedTouches', { value: [at] })
    Object.defineProperty(ev, 'touches', { value: type === 'touchstart' ? [at] : [] })
    act(() => { btn.dispatchEvent(ev) })
  }
  const press = {
    mouse: (btn: HTMLElement) => { pointer(btn, 'mouse', 'pointerdown') },
    touch: (btn: HTMLElement) => { pointer(btn, 'touch', 'pointerdown'); finger(btn, 'touchstart') },
    Space: (btn: HTMLElement) => { act(() => { btn.focus() }); fireEvent.keyDown(btn, { key: ' ', code: 'Space' }) },
  }
  const lift = {
    mouse: (btn: HTMLElement) => { pointer(btn, 'mouse', 'pointerup'); fireEvent.click(btn) },
    touch: (btn: HTMLElement) => { pointer(btn, 'touch', 'pointerup'); finger(btn, 'touchend'); fireEvent.click(btn) },
    Space: (btn: HTMLElement) => { fireEvent.keyUp(btn, { key: ' ', code: 'Space' }); fireEvent.click(btn) },
  }
  const longPressMenu = (on: Element, bubbles = true) => {
    const ev = new MouseEvent('contextmenu', { bubbles, cancelable: true })
    act(() => { on.dispatchEvent(ev) })
    expect(ev.defaultPrevented).toBe(true)
  }
  const wait = (ms: number) => act(async () => { await vi.advanceTimersByTimeAsync(ms) })
  const step = () => screen.queryByRole('group', { name: /Confirm:/i })

  async function staleRow() {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push(String(input))
        return json({ detail: 'a colleague already closed it' }, 409)
      }
      return json({ tasks: [MIXED_TASKS[0]] })
    })
    const { container } = render(
      <MemoryHost><main className="console"><StaleTasks seat={SEAT} /></main></MemoryHost>,
    )
    expandDetails(container)
    const input = await screen.findByRole('textbox', { name: new RegExp(TASK_1) })
    const btn = screen.getByRole('button', { name: new RegExp(TASK_1) })
    fireEvent.change(input, { target: { value: LONG } })
    act(() => { input.focus() })

    const standing: string[] = []
    for (const [name, target] of [['window', window], ['document', document]] as Array<[string, EventTarget]>) {
      const add = target.addEventListener.bind(target)
      const remove = target.removeEventListener.bind(target)
      vi.spyOn(target, 'addEventListener').mockImplementation((type, fn, opts) => {
        standing.push(`${name} ${type}`)
        add(type, fn, opts)
      })
      vi.spyOn(target, 'removeEventListener').mockImplementation((type, fn, opts) => {
        const at = standing.indexOf(`${name} ${type}`)
        if (at >= 0) standing.splice(at, 1)
        remove(type, fn, opts)
      })
    }
    vi.useFakeTimers()
    return { posts, input, btn, standing }
  }
  type Row = Awaited<ReturnType<typeof staleRow>>

  // The other reasons to stop have their tests elsewhere. A scrolled container of
  // the button: 'F4: cancels armed 900ms hold' above. A menu on the button under a
  // mouse: 'enforces contextmenu cancel' above. In HoldToSign.test.tsx: a menu in a
  // Space hold or outside the button ('Side-Kick P1 #3', 3b and 3c), and a button
  // or pointer that moved more than 4 px ('F1', 'Item 3', 'pointMoved').
  it.each<[string, keyof typeof press, 'goes on' | 'stops', (row: Row) => void]>([
    ['the reason box scrolls its own text back', 'mouse', 'goes on', ({ input }) => {
      act(() => { input.blur() })
      fireEvent.scroll(input)
    }],
    ["the finger's own long-press menu fires on the button", 'touch', 'goes on', ({ btn }) => { longPressMenu(btn) }],
    ["the finger's own long-press menu fires on the words in the button", 'touch', 'goes on',
      ({ btn }) => { longPressMenu(btn.querySelector('small')!, false) }],
    ['the page scrolls', 'mouse', 'stops', () => { fireEvent.scroll(document) }],
    ['the window is left, the button without the focus', 'mouse', 'stops', () => { fireEvent.blur(window) }],
    ['Command goes down', 'Space', 'goes on', ({ btn }) => { fireEvent.keyDown(btn, { key: 'Meta', metaKey: true }) }],
    ['Option goes down', 'Space', 'goes on', ({ btn }) => { fireEvent.keyDown(btn, { key: 'Alt', altKey: true }) }],
    ['Control goes down', 'Space', 'goes on', ({ btn }) => { fireEvent.keyDown(btn, { key: 'Control', ctrlKey: true }) }],
    ['Shift goes down', 'Space', 'goes on', ({ btn }) => { fireEvent.keyDown(btn, { key: 'Shift', shiftKey: true }) }],
  ])('%s: a %s hold %s', async (_what, by, then, interrupt) => {
    const row = await staleRow()
    press[by](row.btn)
    await wait(500)
    expect(row.btn.className).toContain('holding')
    interrupt(row)
    expect(row.btn.className.includes('holding')).toBe(then === 'goes on')
    await wait(HOLD_MS)
    expect(row.posts).toHaveLength(then === 'goes on' ? 1 : 0)
    // The late release and the click after it commit nothing, open no confirm
    // step and leave no listener.
    lift[by](row.btn)
    expect(step()).toBeNull()
    await wait(HOLD_MS)
    expect(row.posts).toHaveLength(then === 'goes on' ? 1 : 0)
    expect(row.standing).toEqual([])
  })

  it.each([
    ['Alt', '\u00a0', { altKey: true }],
    ['Control', ' ', { ctrlKey: true }],
    ['Shift', ' ', { shiftKey: true }],
  ])('Space let go early with %s down commits nothing and opens nothing', async (modifier, key, down) => {
    const { posts, btn, standing } = await staleRow()
    press.Space(btn)
    await wait(300)
    fireEvent.keyDown(btn, { key: modifier, ...down })
    await wait(300)
    fireEvent.keyUp(btn, { key, code: 'Space', ...down })
    expect(btn.className).not.toContain('holding')
    await wait(HOLD_MS)
    expect(posts).toEqual([])
    expect(step()).toBeNull()
    expect(standing).toEqual([])
  })

  it('a finger lifted at 700 ms, after its long-press menu, commits nothing and opens nothing', async () => {
    const { posts, btn, standing } = await staleRow()
    press.touch(btn)
    await wait(500)
    longPressMenu(btn)
    await wait(200)
    lift.touch(btn)
    expect(btn.className).not.toContain('holding')
    expect(step()).toBeNull()
    await wait(HOLD_MS)
    expect(posts).toEqual([])
    expect(standing).toEqual([])
    // The short press then opens the confirm step as always.
    press.touch(btn)
    await wait(80)
    lift.touch(btn)
    expect(step()).not.toBeNull()
  })
})
