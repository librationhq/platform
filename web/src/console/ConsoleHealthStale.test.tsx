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
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { ReactNode } from 'react'

import { router } from '../router'
import { ConsoleHealth, type ConsoleHealthSnapshot } from './ConsoleHealth'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'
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

function MemoryHost({ seatHandle = SEAT.handle, children }: { seatHandle?: string; children: ReactNode }) {
  function Inner() {
    const store = useSeatMemory(seatHandle)
    return <Drafts.Provider value={store}>{children}</Drafts.Provider>
  }
  return (
    <SeatMemoryScope>
      <Inner />
    </SeatMemoryScope>
  )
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

  it('silently degrades (returns null) on HTTP 403 for shield seats', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      json({ detail: { code: 'shield_seat', message: 'Shield seats cannot read console health.' } }, 403),
    )

    const { container } = render(
      <main className="console">
        <ConsoleHealth />
      </main>,
    )
    expandDetails(container)

    await waitFor(() => expect(container.querySelector('section')).toBeNull())
    expect(container.querySelector('.escrefused')).toBeNull()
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

  it('silently degrades (returns null) on HTTP 403 for shield seats', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      json({ detail: { code: 'shield_seat', message: 'Shield seats cannot read stale tasks.' } }, 403),
    )

    const { container } = render(
      <MemoryHost>
        <main className="console">
          <StaleTasks seat={SEAT} />
        </main>
      </MemoryHost>,
    )
    expandDetails(container)

    await waitFor(() => expect(container.querySelector('section')).toBeNull())
    expect(container.querySelector('.escrefused')).toBeNull()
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

    // After > 450ms drain window expires, pure click opens .confirmstep
    fireEvent.pointerDown(holdBtn, { button: 0 })
    act(() => { vi.advanceTimersByTime(100) })
    fireEvent.contextMenu(holdBtn)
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
