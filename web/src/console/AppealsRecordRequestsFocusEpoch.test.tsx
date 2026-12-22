// Wave AK — Epoch-gated passive-effect focus landing on Appeals and RecordRequests.
// Deterministically reproduces the React 19 delayed-passive-effect flush race where
// an earlier commit's passive useEffect flushes AFTER a reload/act bumps `acted`,
// stealing an untagged boolean ref and stranding keyboard focus on `document.body`.
// Fictional data only.
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Appeals, type OpenAppeal } from './Appeals'
import { RecordRequests } from './RecordRequests'
import {
  Drafts, SeatMemoryScope, SessionEnds, useSeatMemory, useSeatSession,
  type DraftStore, type SeatLifecycleState,
} from './session'

const OPS_SEAT = { handle: 'ops-lead', display_name: 'Ops Lead' }
const OPS_SEAT_B = { handle: 'ops-backup', display_name: 'Ops Backup' }
const SHIELD_SEAT = { handle: 'shield-officer', display_name: 'Shield Officer' }
const SHIELD_SEAT_B = { handle: 'shield-backup', display_name: 'Shield Backup' }
const NOW = new Date('2026-12-21T06:00:00Z')

const APPEAL_1 = '11111111-1111-4111-8111-111111111111'
const APPEAL_2 = '22222222-2222-4222-8222-222222222222'
const CARD_1 = 'aaaaaaaa-1111-4111-8111-111111111111'
const CARD_2 = 'bbbbbbbb-2222-4222-8222-222222222222'
const REPORT_1 = 'cccccccc-1111-4111-8111-111111111111'
const REPORT_2 = 'dddddddd-2222-4222-8222-222222222222'
const REQ_1 = 'aaaaaaaa-0000-4000-8000-000000000001'
const REQ_2 = 'bbbbbbbb-0000-4000-8000-000000000002'

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function deferred<T>() {
  let resolve!: (value: T) => void
  let reject!: (reason?: unknown) => void
  const promise = new Promise<T>((res, rej) => {
    resolve = res
    reject = rej
  })
  return { promise, resolve, reject }
}

function makeAppeal(over: Partial<OpenAppeal> = {}): OpenAppeal {
  return {
    appeal_id: APPEAL_1,
    card_id: CARD_1,
    state: 'routed',
    held_by: OPS_SEAT.handle,
    concerns: { report_id: REPORT_1, description: 'Fictional appeal narrative from Loop Hall.' },
    opened_at: '2026-12-21T05:30:00Z',
    overlay: 'none',
    emergency: false,
    content_withheld: false,
    card_accessible: true,
    this_seat: { may_answer: true, may_take_over: false, code: null, message: null },
    ...over,
  }
}

function makeRequest(over: Record<string, unknown> = {}) {
  return {
    request_id: REQ_1,
    reference: 'aaaaaaaa',
    created_at: '2026-12-21T05:00:00+00:00',
    age_minutes: 30,
    state: 'waiting',
    routed_to: 'shield_officer',
    escalated: false,
    passed_by: null,
    pass_reason: null,
    interim_class: null,
    interim_by: null,
    final_class: null,
    final_by: null,
    words: 'Fictional record request from Loop Hall.',
    words_removed: false,
    tripwire: false,
    flood: null,
    folded_count: 0,
    folded: [],
    ...over,
  }
}

function makeRecordListing(requests: unknown[]) {
  return {
    requests,
    floods: [],
    second_seat: true,
    reference_is: 'a reference for finding the request, never proof of identity',
  }
}

function MemoryHostInner({ seatHandle, children }: { seatHandle: string | null; children: React.ReactNode }) {
  const store = useSeatMemory(seatHandle)
  return <Drafts.Provider value={store}>{children}</Drafts.Provider>
}

function MemoryHost({ seatHandle, children }: { seatHandle: string | null; children: React.ReactNode }) {
  return (
    <SeatMemoryScope>
      <MemoryHostInner seatHandle={seatHandle}>{children}</MemoryHostInner>
    </SeatMemoryScope>
  )
}

const NOOP = () => {}

function SessionHostInner({
  seatHandle,
  state,
  onStore,
  children,
}: {
  seatHandle: string | null
  state: SeatLifecycleState
  onStore?: (store: DraftStore | null) => void
  children: React.ReactNode
}) {
  const { drafts } = useSeatSession(seatHandle, state, NOOP, NOOP, NOOP, NOOP, 0)
  onStore?.(drafts)
  return <Drafts.Provider value={drafts}>{children}</Drafts.Provider>
}

function SessionHost({
  seatHandle,
  state,
  onStore,
  children,
}: {
  seatHandle: string | null
  state: SeatLifecycleState
  onStore?: (store: DraftStore | null) => void
  children: React.ReactNode
}) {
  return (
    <SeatMemoryScope>
      <SessionHostInner seatHandle={seatHandle} state={state} onStore={onStore}>
        {children}
      </SessionHostInner>
    </SeatMemoryScope>
  )
}

/** Runs `onMatch` in the MutationObserver microtask right after React commits a
 *  DOM mutation — strictly BEFORE React 19's scheduled macrotask flushes the
 *  commit's passive `useEffect`s. */
function onCommitBeforePassiveEffects(
  root: Node,
  predicate: () => boolean,
  onMatch: () => void,
): () => void {
  let fired = false
  const observer = new MutationObserver(() => {
    if (fired || !predicate()) return
    fired = true
    observer.disconnect()
    onMatch()
  })
  observer.observe(root, { childList: true, subtree: true, characterData: true })
  return () => observer.disconnect()
}

/** Flushes all pending React passive effects and microtasks. */
async function flushPassive(): Promise<void> {
  await act(async () => {
    await Promise.resolve()
  })
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('Wave AK — Appeals epoch-gated passive-effect focus landing', () => {
  it('reproduces delayed passive-effect steal on handleRefresh (failed -> failed): focus lands on failedRef, never document.body', async () => {
    const get1 = deferred<Response>()
    const get2 = deferred<Response>()
    let getCount = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation(() => {
      getCount += 1
      if (getCount === 1) return get1.promise
      return get2.promise
    })

    const { container } = render(
      <MemoryHost seatHandle={OPS_SEAT.handle}>
        <Appeals seat={OPS_SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    await waitFor(() => expect(getCount).toBe(1))

    let clickedBeforePassive = false
    const stop = onCommitBeforePassiveEffects(
      container,
      () => Boolean(container.querySelector('button.quiet')),
      () => {
        const refreshBtn = container.querySelector('button.quiet') as HTMLButtonElement
        refreshBtn.focus()
        expect(document.activeElement).toBe(refreshBtn)
        clickedBeforePassive = true
        // Native discrete click triggers handleRefresh() and forces React 19 to
        // flush Commit #3's pending passive useEffect BEFORE rendering Commit #4.
        refreshBtn.click()
      },
    )
    try {
      // Resolve GET #1 OUTSIDE act() so Commit #3's passive useEffect stays queued
      // until our MutationObserver microtask clicks Refresh.
      get1.resolve(json({ detail: 'read failed' }, 500))
      await waitFor(() => expect(clickedBeforePassive).toBe(true))
      await waitFor(() => expect(getCount).toBe(2))
    } finally {
      stop()
    }

    // While GET #2 is in flight, Refresh button unmounted so focus dropped to body.
    expect(container.querySelector('button.quiet')).toBeNull()
    expect(document.activeElement).toBe(document.body)

    await act(async () => {
      get2.resolve(json({ detail: 'still failing' }, 500))
    })
    await flushPassive()

    const failedAfterRefresh = await screen.findByText('Open appeals could not be read from this seat.')
    expect(document.activeElement).toBe(failedAfterRefresh)
    expect(document.activeElement).not.toBe(document.body)
  })

  it('reproduces delayed passive-effect steal on handleRefresh (failed -> healthy recovery): focus lands on listHeadingRef', async () => {
    const get1 = deferred<Response>()
    const get2 = deferred<Response>()
    let getCount = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation(() => {
      getCount += 1
      if (getCount === 1) return get1.promise
      return get2.promise
    })

    const { container } = render(
      <MemoryHost seatHandle={OPS_SEAT.handle}>
        <Appeals seat={OPS_SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    await waitFor(() => expect(getCount).toBe(1))

    let clickedBeforePassive = false
    const stop = onCommitBeforePassiveEffects(
      container,
      () => Boolean(container.querySelector('button.quiet')),
      () => {
        const refreshBtn = container.querySelector('button.quiet') as HTMLButtonElement
        refreshBtn.focus()
        clickedBeforePassive = true
        refreshBtn.click()
      },
    )
    try {
      get1.resolve(json({ detail: 'read failed' }, 500))
      await waitFor(() => expect(clickedBeforePassive).toBe(true))
      await waitFor(() => expect(getCount).toBe(2))
    } finally {
      stop()
    }

    await act(async () => {
      get2.resolve(json({ appeals: [makeAppeal()] }))
    })
    await flushPassive()

    const heading = await screen.findByText('1 open appeal')
    expect(document.activeElement).toBe(heading)
    expect(document.activeElement).not.toBe(document.body)
  })

  it('reproduces delayed passive-effect steal on handleActed: focus lands on top status, never document.body', async () => {
    const rowA = makeAppeal({ appeal_id: APPEAL_1, card_id: CARD_1 })
    const rowB = makeAppeal({
      appeal_id: APPEAL_2,
      card_id: CARD_2,
      emergency: true,
      card_accessible: true,
      concerns: { report_id: REPORT_2, description: 'Second open emergency appeal.' },
    })

    const postA = deferred<Response>()
    const postB = deferred<Response>()
    const get2 = deferred<Response>()
    const get3 = deferred<Response>()
    let getCount = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.includes(APPEAL_1)) return postA.promise
      if (init?.method === 'POST' && url.includes(APPEAL_2)) return postB.promise
      if (url.endsWith('/api/console/appeals')) {
        getCount += 1
        if (getCount === 1) return Promise.resolve(json({ appeals: [rowA, rowB] }))
        if (getCount === 2) return get2.promise
        return get3.promise
      }
      throw new Error(`unexpected ${url}`)
    })

    const { container } = render(
      <MemoryHost seatHandle={OPS_SEAT.handle}>
        <Appeals seat={OPS_SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const [articleA, articleB] = await screen.findAllByRole('article')

    // Start both POSTs concurrently so Row B's POST is in flight when GET #2 commits.
    fireEvent.change(within(articleA).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(articleA).getByRole('textbox'), { target: { value: 'Verified A.' } })
    fireEvent.click(within(articleA).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(articleA).getByRole('button', { name: /Confirm: record this answer/ }))

    fireEvent.change(within(articleB).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(articleB).getByRole('textbox'), { target: { value: 'Verified B.' } })
    fireEvent.click(within(articleB).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(articleB).getByRole('button', { name: /Confirm: record this answer/ }))

    // Settle POST A -> triggers GET #2 (acted=1) which unmounts rows while in flight.
    await act(async () => {
      postA.resolve(json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: OPS_SEAT.handle }))
    })
    await waitFor(() => expect(getCount).toBe(2))
    expect(screen.queryByRole('article')).toBeNull()

    // Watch for GET #2 remounting Row B; BEFORE GET #2's passive useEffect flushes,
    // focus Row B's enabled card link and resolve POST B (triggers handleActed -> acted=2).
    let settledBInMicrotask = false
    const stop = onCommitBeforePassiveEffects(
      container,
      () => Boolean(container.querySelector(`a[href="/console?card=${CARD_2}"]`)),
      () => {
        const cardLink = container.querySelector(`a[href="/console?card=${CARD_2}"]`) as HTMLAnchorElement
        cardLink.focus()
        expect(document.activeElement).toBe(cardLink)
        settledBInMicrotask = true
        postB.resolve(json({ appeal_id: APPEAL_2, outcome: 'covered', answered_by: OPS_SEAT.handle }))
      },
    )
    try {
      // Resolve GET #2 OUTSIDE act() so passive effects stay pending for the race.
      get2.resolve(json({ appeals: [rowB] }))
      await waitFor(() => expect(settledBInMicrotask).toBe(true))
      await waitFor(() => expect(getCount).toBe(3))
    } finally {
      stop()
    }

    await act(async () => {
      get3.resolve(json({ appeals: [] }))
    })
    await flushPassive()

    const topStatus = container.querySelector('section.holds > p[role="status"]') as HTMLElement
    expect(topStatus.textContent).toContain(`Answer recorded for appeal ${APPEAL_2}.`)
    expect(document.activeElement).toBe(topStatus)
    expect(document.activeElement).not.toBe(document.body)
  })

  it('reproduces delayed passive-effect steal on handleStale: focus lands on targeted rowRefusal by appeal_id', async () => {
    const rowA = makeAppeal({ appeal_id: APPEAL_1, card_id: CARD_1 })
    const rowB = makeAppeal({
      appeal_id: APPEAL_2,
      card_id: CARD_2,
      emergency: true,
      card_accessible: true,
      concerns: { report_id: REPORT_2, description: 'Second open emergency appeal.' },
    })

    const postA = deferred<Response>()
    const postB = deferred<Response>()
    const get2 = deferred<Response>()
    const get3 = deferred<Response>()
    let getCount = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.includes(APPEAL_1)) return postA.promise
      if (init?.method === 'POST' && url.includes(APPEAL_2)) return postB.promise
      if (url.endsWith('/api/console/appeals')) {
        getCount += 1
        if (getCount === 1) return Promise.resolve(json({ appeals: [rowA, rowB] }))
        if (getCount === 2) return get2.promise
        return get3.promise
      }
      throw new Error(`unexpected ${url}`)
    })

    const { container } = render(
      <MemoryHost seatHandle={OPS_SEAT.handle}>
        <Appeals seat={OPS_SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const [articleA, articleB] = await screen.findAllByRole('article')

    fireEvent.change(within(articleA).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(articleA).getByRole('textbox'), { target: { value: 'Reason A.' } })
    fireEvent.click(within(articleA).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(articleA).getByRole('button', { name: /Confirm: record this answer/ }))

    fireEvent.change(within(articleB).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(articleB).getByRole('textbox'), { target: { value: 'Reason B.' } })
    fireEvent.click(within(articleB).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(articleB).getByRole('button', { name: /Confirm: record this answer/ }))

    // Row A gets same-form 409 -> triggers GET #2 (acted=1).
    await act(async () => {
      postA.resolve(json({ detail: 'Row A conflict.' }, 409))
    })
    await waitFor(() => expect(getCount).toBe(2))

    let settledBInMicrotask = false
    const stop = onCommitBeforePassiveEffects(
      container,
      () => Boolean(container.querySelector(`a[href="/console?card=${CARD_2}"]`)),
      () => {
        const cardLink = container.querySelector(`a[href="/console?card=${CARD_2}"]`) as HTMLAnchorElement
        cardLink.focus()
        expect(document.activeElement).toBe(cardLink)
        settledBInMicrotask = true
        postB.resolve(json({ detail: 'Row B delayed passive conflict.' }, 409))
      },
    )
    try {
      get2.resolve(json({ appeals: [rowA, rowB] }))
      await waitFor(() => expect(settledBInMicrotask).toBe(true))
      await waitFor(() => expect(getCount).toBe(3))
    } finally {
      stop()
    }

    await act(async () => {
      get3.resolve(json({ appeals: [rowA, rowB] }))
    })
    await flushPassive()

    const rowBRefusal = await screen.findByText('Row B delayed passive conflict.')
    expect(rowBRefusal.getAttribute('data-refusal-appeal-id')).toBe(APPEAL_2)
    expect(document.activeElement).toBe(rowBRefusal)
    expect(document.activeElement).not.toBe(document.body)
  })

  it.each(['with-store', 'standalone'] as const)(
    'handles rapid double-refresh cleanly (%s) and focuses final settled banner',
    async (mode) => {
      let getCount = 0
      const gets: Array<ReturnType<typeof deferred<Response>>> = []
      vi.spyOn(globalThis, 'fetch').mockImplementation(() => {
        getCount += 1
        const d = deferred<Response>()
        gets.push(d)
        return d.promise
      })

      const tree = <Appeals seat={OPS_SEAT} now={() => NOW.getTime()} />
      render(mode === 'with-store' ? <MemoryHost seatHandle={OPS_SEAT.handle}>{tree}</MemoryHost> : tree)
      await waitFor(() => expect(getCount).toBe(1))

      await act(async () => {
        gets[0].resolve(json({ detail: 'first failure' }, 500))
      })
      const refresh1 = await screen.findByRole('button', { name: /refresh/i })
      refresh1.focus()
      fireEvent.click(refresh1)
      await waitFor(() => expect(getCount).toBe(2))

      // Resolve GET #2 with another 500 and immediately trigger a second Refresh
      await act(async () => {
        gets[1].resolve(json({ detail: 'second failure' }, 500))
      })
      const refresh2 = await screen.findByRole('button', { name: /refresh/i })
      refresh2.focus()
      // Double-click Refresh rapidly before Commit #6 unmounts the button:
      // both calls must advance targetActed cleanly without stranding focus.
      act(() => {
        refresh2.click()
        refresh2.click()
      })
      await waitFor(() => expect(getCount).toBe(3))

      await act(async () => {
        gets[2].resolve(json({ appeals: [] }))
      })
      await flushPassive()

      const calm = await screen.findByText('No open appeals.')
      expect(document.activeElement).toBe(calm)
    },
  )

  it('clears landAfterActedRef and lastActedAppealIdRef on seat switch so seat B initial load never steals focus', async () => {
    let getCount = 0
    const get2 = deferred<Response>()
    const getSeatB = deferred<Response>()

    vi.spyOn(globalThis, 'fetch').mockImplementation(() => {
      getCount += 1
      if (getCount === 1) return Promise.resolve(json({ detail: 'seat A failed' }, 500))
      if (getCount === 2) return get2.promise
      return getSeatB.promise
    })

    function Host({ seat }: { seat: typeof OPS_SEAT | null }) {
      return (
        <MemoryHost seatHandle={seat ? seat.handle : null}>
          <Appeals seat={seat} now={() => NOW.getTime()} />
        </MemoryHost>
      )
    }

    const view = render(<Host seat={OPS_SEAT} />)
    const refreshBtn = await screen.findByRole('button', { name: /refresh/i })
    refreshBtn.focus()
    fireEvent.click(refreshBtn)
    await waitFor(() => expect(getCount).toBe(2))
    expect(document.activeElement).toBe(document.body)

    // Switch to Seat B while Seat A's Refresh GET is still in flight -> exactly 1 GET for Seat B.
    view.rerender(<Host seat={OPS_SEAT_B} />)
    await waitFor(() => expect(getCount).toBe(3))

    await act(async () => {
      getSeatB.resolve(json({ detail: 'seat B initial fail' }, 500))
    })
    await flushPassive()

    expect(getCount).toBe(3)
    expect(await screen.findByText('Open appeals could not be read from this seat.')).toBeTruthy()
    // Seat A's pending focus-landing intent MUST have been cleared on seat switch.
    expect(document.activeElement).toBe(document.body)
  })

  it('does not interfere when operator intentionally moves focus to another control before re-read settles', async () => {
    const get2 = deferred<Response>()
    let getCount = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation(() => {
      getCount += 1
      if (getCount === 1) return Promise.resolve(json({ detail: 'initial fail' }, 500))
      return get2.promise
    })

    render(
      <MemoryHost seatHandle={OPS_SEAT.handle}>
        <button type="button">Other console control</button>
        <Appeals seat={OPS_SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const refreshBtn = await screen.findByRole('button', { name: /refresh/i })
    refreshBtn.focus()
    fireEvent.click(refreshBtn)
    await waitFor(() => expect(getCount).toBe(2))

    const otherBtn = screen.getByRole('button', { name: 'Other console control' })
    otherBtn.focus()
    expect(document.activeElement).toBe(otherBtn)

    await act(async () => {
      get2.resolve(json({ detail: 'still failed' }, 500))
    })
    await flushPassive()

    expect(await screen.findByText('Open appeals could not be read from this seat.')).toBeTruthy()
    expect(document.activeElement).toBe(otherBtn)
  })
})

describe('Wave AK — RecordRequests epoch-gated passive-effect focus landing', () => {
  it.each(['with-store', 'standalone'] as const)(
    'reproduces delayed passive-effect steal on act() (%s): focus lands on status, never document.body',
    async (mode) => {
      const reqA = makeRequest({ request_id: REQ_1, reference: 'aaaaaaaa' })
      const reqB = makeRequest({ request_id: REQ_2, reference: 'bbbbbbbb' })
      const reqAAnswered = makeRequest({
        request_id: REQ_1,
        reference: 'aaaaaaaa',
        state: 'answered',
        final_class: 'not_proved',
        final_by: SHIELD_SEAT.handle,
      })
      const reqBAnswered = makeRequest({
        request_id: REQ_2,
        reference: 'bbbbbbbb',
        state: 'answered',
        final_class: 'not_proved',
        final_by: SHIELD_SEAT.handle,
      })

      const postA = deferred<Response>()
      const postB = deferred<Response>()
      const get2 = deferred<Response>()
      const get3 = deferred<Response>()
      let getCount = 0

      vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
        const url = String(input)
        if (init?.method === 'POST' && url.includes(REQ_1)) return postA.promise
        if (init?.method === 'POST' && url.includes(REQ_2)) return postB.promise
        if (url.endsWith('/api/console/record-requests')) {
          getCount += 1
          if (getCount === 1) return Promise.resolve(json(makeRecordListing([reqA, reqB])))
          if (getCount === 2) return get2.promise
          return get3.promise
        }
        throw new Error(`unexpected ${url}`)
      })

      const tree = <RecordRequests seat={SHIELD_SEAT} />
      const { container } = render(
        mode === 'with-store' ? <MemoryHost seatHandle={SHIELD_SEAT.handle}>{tree}</MemoryHost> : tree,
      )
      const articleA = await screen.findByRole('article', { name: 'Request aaaaaaaa' })
      const articleB = await screen.findByRole('article', { name: 'Request bbbbbbbb' })

      // Start Answer POST on both sibling requests concurrently.
      fireEvent.change(within(articleA).getByLabelText('Answer'), { target: { value: 'not_proved' } })
      fireEvent.click(within(articleA).getByRole('button', { name: /Hold to record this answer/ }))
      fireEvent.click(within(articleA).getByRole('button', { name: /Confirm: record this answer/ }))

      fireEvent.change(within(articleB).getByLabelText('Answer'), { target: { value: 'not_proved' } })
      fireEvent.click(within(articleB).getByRole('button', { name: /Hold to record this answer/ }))
      fireEvent.click(within(articleB).getByRole('button', { name: /Confirm: record this answer/ }))

      // Settle POST A -> launches GET #2 (acted=1).
      await act(async () => {
        postA.resolve(json({ answer_class: 'not_proved' }))
      })
      await waitFor(() => expect(getCount).toBe(2))

      // Move focus to REQ_2's enabled Pass <select> BEFORE GET #2 commits so
      // focusing it cannot flush GET #2's passive effects via Confirm's blur.
      const passSelectB = within(articleB).getByLabelText('Reason to pass') as HTMLSelectElement
      act(() => { passSelectB.focus() })
      expect(document.activeElement).toBe(passSelectB)

      // Watch for GET #2 committing REQ_1's answered text; BEFORE GET #2's passive
      // useEffect flushes, resolve POST B (triggers act() -> acted=2) while focus
      // is still on passSelectB (which will unmount once REQ_2 is answered).
      let settledBInMicrotask = false
      const stop = onCommitBeforePassiveEffects(
        container,
        () => (container.textContent || '').includes('Answered: not_proved'),
        () => {
          expect(document.activeElement).toBe(passSelectB)
          settledBInMicrotask = true
          postB.resolve(json({ answer_class: 'not_proved' }))
        },
      )
      try {
        // Resolve GET #2 OUTSIDE act() so Commit #X's passive useEffect stays pending.
        get2.resolve(json(makeRecordListing([reqAAnswered, reqB])))
        await waitFor(() => expect(settledBInMicrotask).toBe(true))
        await waitFor(() => expect(getCount).toBe(3))
      } finally {
        stop()
      }

      // Resolve GET #3 (both answered) -> REQ_2's controls unmount (focus drops to body)
      // -> focus MUST land on the status line.
      await act(async () => {
        get3.resolve(json(makeRecordListing([reqAAnswered, reqBAnswered])))
      })
      await flushPassive()

      const status = screen.getByRole('status')
      expect(status.textContent).toContain('Answer recorded for bbbbbbbb.')
      expect(document.activeElement).toBe(status)
      expect(document.activeElement).not.toBe(document.body)
    },
  )

  it.each(['with-store', 'standalone'] as const)(
    'handles rapid back-to-back settlements across two rows (%s) without dropping focus',
    async (mode) => {
      const reqA = makeRequest({ request_id: REQ_1, reference: 'aaaaaaaa' })
      const reqB = makeRequest({ request_id: REQ_2, reference: 'bbbbbbbb' })
      const reqAAnswered = makeRequest({
        request_id: REQ_1,
        reference: 'aaaaaaaa',
        state: 'answered',
        final_class: 'not_proved',
        final_by: SHIELD_SEAT.handle,
      })
      const reqBAnswered = makeRequest({
        request_id: REQ_2,
        reference: 'bbbbbbbb',
        state: 'answered',
        final_class: 'not_proved',
        final_by: SHIELD_SEAT.handle,
      })

      const postA = deferred<Response>()
      const postB = deferred<Response>()
      const gets: Array<ReturnType<typeof deferred<Response>>> = []
      let getCount = 0

      vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
        const url = String(input)
        if (init?.method === 'POST' && url.includes(REQ_1)) return postA.promise
        if (init?.method === 'POST' && url.includes(REQ_2)) return postB.promise
        if (url.endsWith('/api/console/record-requests')) {
          getCount += 1
          if (getCount === 1) return Promise.resolve(json(makeRecordListing([reqA, reqB])))
          const d = deferred<Response>()
          gets.push(d)
          return d.promise
        }
        throw new Error(`unexpected ${url}`)
      })

      const tree = <RecordRequests seat={SHIELD_SEAT} />
      render(mode === 'with-store' ? <MemoryHost seatHandle={SHIELD_SEAT.handle}>{tree}</MemoryHost> : tree)
      const articleA = await screen.findByRole('article', { name: 'Request aaaaaaaa' })
      const articleB = await screen.findByRole('article', { name: 'Request bbbbbbbb' })

      fireEvent.change(within(articleA).getByLabelText('Answer'), { target: { value: 'not_proved' } })
      fireEvent.click(within(articleA).getByRole('button', { name: /Hold to record this answer/ }))
      fireEvent.click(within(articleA).getByRole('button', { name: /Confirm: record this answer/ }))

      fireEvent.change(within(articleB).getByLabelText('Answer'), { target: { value: 'not_proved' } })
      fireEvent.click(within(articleB).getByRole('button', { name: /Hold to record this answer/ }))
      const confirmB = within(articleB).getByRole('button', { name: /Confirm: record this answer/ })
      confirmB.focus()
      fireEvent.click(confirmB)

      // Settle BOTH POSTs in the exact same turn before any follow-up GET resolves.
      await act(async () => {
        postA.resolve(json({ answer_class: 'not_proved' }))
        postB.resolve(json({ answer_class: 'not_proved' }))
      })
      await waitFor(() => expect(gets.length).toBeGreaterThanOrEqual(1))

      // Resolve the latest GET with both answered -> controls unmount -> status receives focus.
      await act(async () => {
        gets[gets.length - 1].resolve(json(makeRecordListing([reqAAnswered, reqBAnswered])))
      })
      await flushPassive()

      const status = screen.getByRole('status')
      expect(document.activeElement).toBe(status)
    },
  )

  it('clears landAfterActedRef on seat switch so seat B initial load never steals focus', async () => {
    const reqA = makeRequest({ request_id: REQ_1, reference: 'aaaaaaaa' })
    const get2 = deferred<Response>()
    const getSeatB = deferred<Response>()
    let getCount = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST') return Promise.resolve(json({ answer_class: 'not_proved' }))
      if (url.endsWith('/api/console/record-requests')) {
        getCount += 1
        if (getCount === 1) return Promise.resolve(json(makeRecordListing([reqA])))
        if (getCount === 2) return get2.promise
        return getSeatB.promise
      }
      throw new Error(`unexpected ${url}`)
    })

    function Host({ seat }: { seat: typeof SHIELD_SEAT | null }) {
      return (
        <MemoryHost seatHandle={seat ? seat.handle : null}>
          <RecordRequests seat={seat} />
        </MemoryHost>
      )
    }

    const view = render(<Host seat={SHIELD_SEAT} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    fireEvent.click(within(article).getByRole('button', { name: /Hold to record this answer/ }))
    const confirmBtn = within(article).getByRole('button', { name: /Confirm: record this answer/ })
    confirmBtn.focus()
    fireEvent.click(confirmBtn)
    await waitFor(() => expect(getCount).toBe(2))
    expect(document.activeElement).toBe(document.body)

    // Switch to Seat B before Seat A's post-act GET resolves -> exactly 1 GET for Seat B.
    view.rerender(<Host seat={SHIELD_SEAT_B} />)
    await waitFor(() => expect(getCount).toBe(3))

    await act(async () => {
      getSeatB.resolve(json(makeRecordListing([reqA])))
    })
    await flushPassive()

    expect(getCount).toBe(3)
    expect(await screen.findByRole('article')).toBeTruthy()
    expect(document.activeElement).toBe(document.body)
  })

  it('does not interfere when operator intentionally moves focus to another control before re-read settles', async () => {
    const reqA = makeRequest({ request_id: REQ_1, reference: 'aaaaaaaa' })
    const reqAAnswered = makeRequest({
      request_id: REQ_1,
      reference: 'aaaaaaaa',
      state: 'answered',
      final_class: 'not_proved',
      final_by: SHIELD_SEAT.handle,
    })
    const get2 = deferred<Response>()
    let getCount = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST') return Promise.resolve(json({ answer_class: 'not_proved' }))
      if (url.endsWith('/api/console/record-requests')) {
        getCount += 1
        if (getCount === 1) return Promise.resolve(json(makeRecordListing([reqA])))
        return get2.promise
      }
      throw new Error(`unexpected ${url}`)
    })

    render(
      <MemoryHost seatHandle={SHIELD_SEAT.handle}>
        <button type="button">Other console control</button>
        <RecordRequests seat={SHIELD_SEAT} />
      </MemoryHost>,
    )
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    fireEvent.click(within(article).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(article).getByRole('button', { name: /Confirm: record this answer/ }))
    await waitFor(() => expect(getCount).toBe(2))

    const otherBtn = screen.getByRole('button', { name: 'Other console control' })
    otherBtn.focus()
    expect(document.activeElement).toBe(otherBtn)

    await act(async () => {
      get2.resolve(json(makeRecordListing([reqAAnswered])))
    })
    await flushPassive()

    expect(await screen.findByText(/Answered: not_proved/)).toBeTruthy()
    expect(document.activeElement).toBe(otherBtn)
  })
})

describe('Wave AK Round 2 — seat isolation, ABA session generation, and single-GET switch invariants', () => {
  it('ATTACK-1: standalone Appeals seat switch isolates Seat B from Seat A in-flight POST (zero notice leak, zero refetch, zero focus steal)', async () => {
    const rowA = makeAppeal({ appeal_id: APPEAL_1, held_by: OPS_SEAT.handle })
    const rowB = makeAppeal({ appeal_id: APPEAL_2, card_id: CARD_2, held_by: OPS_SEAT_B.handle })
    const postA = deferred<Response>()
    let getCount = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.includes(APPEAL_1)) return postA.promise
      if (url.endsWith('/api/console/appeals')) {
        getCount += 1
        if (getCount === 1) return Promise.resolve(json({ appeals: [rowA] }))
        return Promise.resolve(json({ appeals: [rowB] }))
      }
      throw new Error(`unexpected ${url}`)
    })

    const view = render(<Appeals seat={OPS_SEAT} now={() => NOW.getTime()} />)
    const articleA = await screen.findByRole('article')
    expect(getCount).toBe(1)

    fireEvent.change(within(articleA).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(articleA).getByRole('textbox'), { target: { value: 'Seat A answer.' } })
    fireEvent.click(within(articleA).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(articleA).getByRole('button', { name: /Confirm: record this answer/ }))

    // Switch directly to Seat B (standalone, no Drafts store) while Seat A's POST is in flight.
    view.rerender(<Appeals seat={OPS_SEAT_B} now={() => NOW.getTime()} />)
    await screen.findByText(APPEAL_2)
    await flushPassive()
    expect(getCount).toBe(2)
    expect(document.activeElement).toBe(document.body)

    // Seat A's stale POST settles 200 OK -> MUST NOT leak notice, refetch Seat B, or steal focus!
    await act(async () => {
      postA.resolve(json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: OPS_SEAT.handle }))
    })
    await flushPassive()

    expect(getCount).toBe(2)
    const topStatus = view.container.querySelector('section.holds > p[role="status"]') as HTMLElement
    expect(topStatus.textContent).toBe('')
    expect(document.activeElement).toBe(document.body)
  })

  it('ATTACK-2: standalone RecordRequests seat switch isolates Seat B from Seat A in-flight POST (zero status leak, zero refetch, zero focus steal)', async () => {
    const reqA = makeRequest({ request_id: REQ_1, reference: 'aaaaaaaa' })
    const reqB = makeRequest({ request_id: REQ_2, reference: 'bbbbbbbb' })
    const postA = deferred<Response>()
    let getCount = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.includes(REQ_1)) return postA.promise
      if (url.endsWith('/api/console/record-requests')) {
        getCount += 1
        if (getCount === 1) return Promise.resolve(json(makeRecordListing([reqA])))
        return Promise.resolve(json(makeRecordListing([reqB])))
      }
      throw new Error(`unexpected ${url}`)
    })

    const view = render(<RecordRequests seat={SHIELD_SEAT} />)
    const articleA = await screen.findByRole('article', { name: 'Request aaaaaaaa' })
    expect(getCount).toBe(1)

    fireEvent.change(within(articleA).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    fireEvent.click(within(articleA).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(articleA).getByRole('button', { name: /Confirm: record this answer/ }))

    // Switch directly to Seat B (standalone, no Drafts store) while Seat A's POST is in flight.
    view.rerender(<RecordRequests seat={SHIELD_SEAT_B} />)
    await screen.findByRole('article', { name: 'Request bbbbbbbb' })
    await flushPassive()
    expect(getCount).toBe(2)
    expect(document.activeElement).toBe(document.body)

    // Seat A's stale POST settles 200 OK -> MUST NOT leak Seat A's said banner, refetch Seat B, or steal focus!
    await act(async () => {
      postA.resolve(json({ answer_class: 'not_proved' }))
    })
    await flushPassive()

    expect(getCount).toBe(2)
    expect(screen.getByRole('status').textContent).toBe('')
    expect(document.activeElement).toBe(document.body)
  })

  it('ATTACK-3: Appeals + useSeatSession ABA (A -> B -> A) isolates Session 2 from Session 1 in-flight POST', async () => {
    const rowA = makeAppeal({ appeal_id: APPEAL_1, held_by: OPS_SEAT.handle })
    const rowB = makeAppeal({ appeal_id: APPEAL_2, card_id: CARD_2, held_by: OPS_SEAT_B.handle })
    const postA1 = deferred<Response>()
    let getCount = 0
    const latestStore: { current: DraftStore | null } = { current: null }

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.includes(APPEAL_1)) return postA1.promise
      if (url.endsWith('/api/console/appeals')) {
        getCount += 1
        if (getCount === 2) return Promise.resolve(json({ appeals: [rowB] }))
        return Promise.resolve(json({ appeals: [rowA] }))
      }
      throw new Error(`unexpected ${url}`)
    })

    function Host({ seat }: { seat: typeof OPS_SEAT }) {
      return (
        <SessionHost seatHandle={seat.handle} state="in" onStore={(s) => { latestStore.current = s }}>
          <Appeals seat={seat} now={() => NOW.getTime()} />
        </SessionHost>
      )
    }

    const view = render(<Host seat={OPS_SEAT} />)
    const articleA = await screen.findByRole('article')
    expect(getCount).toBe(1)

    fireEvent.change(within(articleA).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(articleA).getByRole('textbox'), { target: { value: 'Session 1 reason.' } })
    fireEvent.click(within(articleA).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(articleA).getByRole('button', { name: /Confirm: record this answer/ }))

    // ABA transition: A -> B -> A while Session 1 POST is still in flight.
    view.rerender(<Host seat={OPS_SEAT_B} />)
    await screen.findByText(APPEAL_2)
    expect(getCount).toBe(2)

    view.rerender(<Host seat={OPS_SEAT} />)
    await screen.findByText(APPEAL_1)
    await flushPassive()
    expect(getCount).toBe(3)
    expect(document.activeElement).toBe(document.body)

    // Stale Session 1 POST settles 200 OK under Session 2 of Seat A -> MUST NOT leak notice, bump acted, refetch, or hijack focus!
    await act(async () => {
      postA1.resolve(json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: OPS_SEAT.handle }))
    })
    await flushPassive()

    expect(getCount).toBe(3)
    expect(latestStore.current?.acted('appeals')).toBe(0)
    const topStatus = view.container.querySelector('section.holds > p[role="status"]') as HTMLElement
    expect(topStatus.textContent).toBe('')
    expect(document.activeElement).toBe(document.body)
  })

  it('ATTACK-4: RecordRequests + useSeatSession ABA (A -> B -> A) isolates Session 2 from Session 1 in-flight POST', async () => {
    const reqA = makeRequest({ request_id: REQ_1, reference: 'aaaaaaaa' })
    const reqB = makeRequest({ request_id: REQ_2, reference: 'bbbbbbbb' })
    const postA1 = deferred<Response>()
    let getCount = 0
    const latestStore: { current: DraftStore | null } = { current: null }

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.includes(REQ_1)) return postA1.promise
      if (url.endsWith('/api/console/record-requests')) {
        getCount += 1
        if (getCount === 2) return Promise.resolve(json(makeRecordListing([reqB])))
        return Promise.resolve(json(makeRecordListing([reqA])))
      }
      throw new Error(`unexpected ${url}`)
    })

    function Host({ seat }: { seat: typeof SHIELD_SEAT }) {
      return (
        <SessionHost seatHandle={seat.handle} state="in" onStore={(s) => { latestStore.current = s }}>
          <RecordRequests seat={seat} />
        </SessionHost>
      )
    }

    const view = render(<Host seat={SHIELD_SEAT} />)
    const articleA = await screen.findByRole('article', { name: 'Request aaaaaaaa' })
    expect(getCount).toBe(1)

    fireEvent.change(within(articleA).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    fireEvent.click(within(articleA).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(articleA).getByRole('button', { name: /Confirm: record this answer/ }))

    // ABA transition: A -> B -> A while Session 1 POST is still in flight.
    view.rerender(<Host seat={SHIELD_SEAT_B} />)
    await screen.findByRole('article', { name: 'Request bbbbbbbb' })
    expect(getCount).toBe(2)

    view.rerender(<Host seat={SHIELD_SEAT} />)
    await screen.findByRole('article', { name: 'Request aaaaaaaa' })
    await flushPassive()
    expect(getCount).toBe(3)
    expect(document.activeElement).toBe(document.body)

    // Stale Session 1 POST settles 200 OK under Session 2 -> MUST NOT leak said, bump acted, refetch, or hijack focus!
    await act(async () => {
      postA1.resolve(json({ answer_class: 'not_proved' }))
    })
    await flushPassive()

    expect(getCount).toBe(3)
    expect(latestStore.current?.acted('record-requests')).toBe(0)
    expect(screen.getByRole('status').textContent).toBe('')
    expect(document.activeElement).toBe(document.body)
  })

  it('ATTACK-5: with-store seat switch after acted > 0 issues exactly one GET and one SessionEnds 401 check on both Appeals and RecordRequests', async () => {
    let activeSeat = OPS_SEAT.handle
    let appealsGetsForSeatB = 0
    let rrGetsForSeatB = 0
    let appealsSessionChecksForSeatB = 0
    let rrSessionChecksForSeatB = 0
    const onAppealsSessionEnd = vi.fn(() => {
      if (activeSeat === OPS_SEAT_B.handle) appealsSessionChecksForSeatB += 1
    })
    const onRrSessionEnd = vi.fn(() => {
      if (activeSeat === OPS_SEAT_B.handle) rrSessionChecksForSeatB += 1
    })

    const reqA = makeRequest({ request_id: REQ_1, reference: 'aaaaaaaa' })
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST') return Promise.resolve(json({ answer_class: 'not_proved' }))
      if (url.endsWith('/api/console/appeals')) {
        if (activeSeat === OPS_SEAT_B.handle) {
          appealsGetsForSeatB += 1
          return Promise.resolve(json({ detail: 'session ended' }, 401))
        }
        return Promise.resolve(json({ detail: 'seat A failed' }, 500))
      }
      if (url.endsWith('/api/console/record-requests')) {
        if (activeSeat === OPS_SEAT_B.handle) {
          rrGetsForSeatB += 1
          return Promise.resolve(json({ detail: 'session ended' }, 401))
        }
        return Promise.resolve(json(makeRecordListing([reqA])))
      }
      throw new Error(`unexpected ${url}`)
    })

    function Host({ seat }: { seat: typeof OPS_SEAT }) {
      return (
        <SessionHost seatHandle={seat.handle} state="in">
          <SessionEnds.Provider value={onAppealsSessionEnd}>
            <Appeals seat={seat} now={() => NOW.getTime()} />
          </SessionEnds.Provider>
          <SessionEnds.Provider value={onRrSessionEnd}>
            <RecordRequests seat={seat} />
          </SessionEnds.Provider>
        </SessionHost>
      )
    }

    const view = render(<Host seat={OPS_SEAT} />)
    const refreshBtn = await screen.findByRole('button', { name: /refresh/i })
    const rrArticle = await screen.findByRole('article', { name: 'Request aaaaaaaa' })

    // Bump acted > 0 on BOTH Appeals (via Refresh) and RecordRequests (via Answer POST) under Seat A.
    fireEvent.click(refreshBtn)
    fireEvent.change(within(rrArticle).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    fireEvent.click(within(rrArticle).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(rrArticle).getByRole('button', { name: /Confirm: record this answer/ }))
    await waitFor(() => expect(screen.getByText('Answer recorded for aaaaaaaa.')).toBeTruthy())
    await screen.findByRole('button', { name: /refresh/i })

    // Switch to Seat B whose reads return 401 -> each panel MUST issue exactly 1 GET and 1 SessionEnds check.
    activeSeat = OPS_SEAT_B.handle
    view.rerender(<Host seat={OPS_SEAT_B} />)
    await waitFor(() => {
      expect(appealsGetsForSeatB).toBe(1)
      expect(rrGetsForSeatB).toBe(1)
      expect(appealsSessionChecksForSeatB).toBe(1)
      expect(rrSessionChecksForSeatB).toBe(1)
    })
    await flushPassive()

    expect(appealsGetsForSeatB).toBe(1)
    expect(rrGetsForSeatB).toBe(1)
    expect(appealsSessionChecksForSeatB).toBe(1)
    expect(rrSessionChecksForSeatB).toBe(1)
  })

  it('ATTACK-11: Appeals + useSeatSession sign-out and re-sign-in (A -> null -> A) isolates Session 2 from Session 1 in-flight POST', async () => {
    const rowA = makeAppeal({ appeal_id: APPEAL_1, held_by: OPS_SEAT.handle })
    const postA1 = deferred<Response>()
    let getCount = 0
    const latestStore: { current: DraftStore | null } = { current: null }

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.includes(APPEAL_1)) return postA1.promise
      if (url.endsWith('/api/console/appeals')) {
        getCount += 1
        return Promise.resolve(json({ appeals: [rowA] }))
      }
      throw new Error(`unexpected ${url}`)
    })

    function Host({ seat, state }: { seat: typeof OPS_SEAT | null; state: SeatLifecycleState }) {
      return (
        <SessionHost seatHandle={seat ? seat.handle : null} state={state} onStore={(s) => { latestStore.current = s }}>
          <Appeals seat={seat} now={() => NOW.getTime()} />
        </SessionHost>
      )
    }

    const view = render(<Host seat={OPS_SEAT} state="in" />)
    const articleA = await screen.findByRole('article')
    expect(getCount).toBe(1)

    fireEvent.change(within(articleA).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(articleA).getByRole('textbox'), { target: { value: 'Session 1 before sign-out.' } })
    fireEvent.click(within(articleA).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(articleA).getByRole('button', { name: /Confirm: record this answer/ }))

    // Sign out (A -> null / out) and sign back in as the same seat (null -> A / in).
    view.rerender(<Host seat={null} state="out" />)
    expect(screen.queryByRole('article')).toBeNull()

    view.rerender(<Host seat={OPS_SEAT} state="in" />)
    await screen.findByText(APPEAL_1)
    await flushPassive()
    expect(getCount).toBe(2)
    expect(document.activeElement).toBe(document.body)

    // Session 1's stale POST settles 200 OK -> MUST NOT leak notice, bump acted, refetch, or hijack focus!
    await act(async () => {
      postA1.resolve(json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: OPS_SEAT.handle }))
    })
    await flushPassive()

    expect(getCount).toBe(2)
    expect(latestStore.current?.acted('appeals')).toBe(0)
    const topStatus = view.container.querySelector('section.holds > p[role="status"]') as HTMLElement
    expect(topStatus.textContent).toBe('')
    expect(document.activeElement).toBe(document.body)
  })

  it('ATTACK-12: stale storeA.markActed() after seat switch or sign-out writes no zombie entry (storeA.acted === 0)', async () => {
    let storeA: DraftStore | null = null
    let currentStore: DraftStore | null = null

    function Host({ seatHandle, state }: { seatHandle: string | null; state: SeatLifecycleState }) {
      return (
        <SessionHost
          seatHandle={seatHandle}
          state={state}
          onStore={(s) => {
            if (!storeA && seatHandle === OPS_SEAT.handle) storeA = s
            currentStore = s
          }}
        >
          <div />
        </SessionHost>
      )
    }

    const view = render(<Host seatHandle={OPS_SEAT.handle} state="in" />)
    expect(storeA).not.toBeNull()
    expect(storeA!.acted('appeals')).toBe(0)

    // Switch to Seat B -> sessionGen advances, Seat A's keys are swept.
    view.rerender(<Host seatHandle={OPS_SEAT_B.handle} state="in" />)
    await flushPassive()

    // Calling stale storeA.markActed MUST be ignored — no zombie 'ops-lead|appeals' -> 1 entry!
    storeA!.markActed('appeals')
    expect(storeA!.acted('appeals')).toBe(0)
    expect(currentStore!.acted('appeals')).toBe(0)

    // Also verify ABA return to Seat A sees acted === 0 (never poisoned by stale storeA.markActed).
    view.rerender(<Host seatHandle={OPS_SEAT.handle} state="in" />)
    await flushPassive()
    expect(currentStore!.acted('appeals')).toBe(0)
    storeA!.markActed('appeals')
    expect(currentStore!.acted('appeals')).toBe(0)
  })
})
