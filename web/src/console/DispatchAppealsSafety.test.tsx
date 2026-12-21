// Wave M (issues 3671, 563, 3731): Dispatch.tsx & Appeals.tsx action-safety hardening.
// Fail-first witnesses covering:
// 1. Dispatch ManualFallbackAct outcome switch (Reached -> Unreachable / Attempted):
//    stable Reached reference slot (stays mounted, disabled & cleared — zero upward
//    layout substitution onto the Hold button) + 450ms post-switch pointer settling guard.
// 2. Appeals AnswerAct outcome switch (Record expired -> Report handling was right):
//    stable Retention policy reference slot (stays mounted, disabled & cleared — zero
//    upward layout substitution onto the Hold button), caveat below HoldToSign with
//    aria-describedby linkage, + 450ms post-switch pointer settling guard.
// 3. Appeals bounded 450ms post-hold click suppression (never permanently latching
//    held.current across a 409 refusal where pointerUp fired on a disabled button).
// 4. Both panels' HoldToSign 450ms cancel drain after aborted holds (pointerLeave,
//    pointerCancel, blur, contextmenu, early release), non-primary button & modifier-key
//    guards (Ctrl/Alt/Meta/Shift), mid-hold draftKey cancellation, and refusal focus
//    reachability.
// Fictional data only.
import { useLayoutEffect } from 'react'
import { act, cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Appeals, HOLD_MS as APPEALS_HOLD_MS, type OpenAppeal } from './Appeals'
import { Dispatch, HOLD_MS as DISPATCH_HOLD_MS, type DispatchPage, type OpenDispatch } from './Dispatch'
import { Drafts, SeatMemoryScope, useDraft, useSeatMemory } from './session'

const SEAT = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const NOW = new Date('2026-12-20T18:00:00.000Z')

const PAGE_1 = 'cccccccc-0000-4000-8000-000000003671'
const CARD_1 = 'eeeeeeee-0000-4000-8000-000000003671'
const ASSIGNMENT_1 = 'dddddddd-0000-4000-8000-000000003671'
const APPEAL_1 = '11111111-0000-4000-8000-000000003671'
const REPORT_1 = '22222222-0000-4000-8000-000000003671'

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function deferred<T>() {
  let resolve!: (value: T) => void
  let reject!: (reason?: unknown) => void
  const promise = new Promise<T>((res, rej) => { resolve = res; reject = rej })
  return { promise, resolve, reject }
}

function manualPage(over: Partial<DispatchPage> = {}): DispatchPage {
  return {
    page_id: PAGE_1,
    subject_kind: 'escalation_task',
    subject_id: 'ffffffff-0000-4000-8000-000000003671',
    card_id: CARD_1,
    contact_ref: 'oncall-night',
    channel: 'seam',
    sent_at: '2026-12-20T17:00:00.000Z',
    ack_deadline: '2026-12-20T17:30:00.000Z',
    stale_sealed_at: '2026-12-20T17:35:00.000Z',
    manual_required_at: '2026-12-20T17:35:00.000Z',
    ...over,
  }
}

function manualLane(over: Partial<OpenDispatch> = {}): OpenDispatch {
  return {
    pages: [manualPage()],
    assignments: [],
    follow_ups: [],
    ...over,
  }
}

function anchoredAppeal(over: Partial<OpenAppeal> = {}): OpenAppeal {
  return {
    appeal_id: APPEAL_1,
    card_id: CARD_1,
    state: 'routed',
    held_by: SEAT.handle,
    concerns: {
      report_id: REPORT_1,
      description: 'Fictional contest: Cadwell Commons north door latch remained jammed.',
    },
    opened_at: '2026-12-20T17:10:00.000Z',
    overlay: 'none',
    emergency: false,
    content_withheld: false,
    this_seat: {
      may_answer: true,
      may_take_over: false,
      code: null,
      message: null,
    },
    ...over,
  }
}

function MemoryHost({ children }: { children: React.ReactNode }) {
  function Inner() {
    const store = useSeatMemory(`t-1|op-1|${SEAT.handle}`)
    return (
      <main className="console">
        <Drafts.Provider value={store}>{children}</Drafts.Provider>
      </main>
    )
  }
  return (
    <SeatMemoryScope>
      <Inner />
    </SeatMemoryScope>
  )
}

function precedesInDocument(a: Node, b: Node): boolean {
  return Boolean(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING)
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('Dispatch.tsx (issues 3671, 563) — outcome-switch geometry stability and HoldToSign safety', () => {
  it('keeps Reached reference mounted in place (disabled & cleared) when switching Reached -> Unreachable so the Hold button never collapses upward onto the input slot', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({}, 200)
      }
      return json(manualLane())
    })

    const { container } = render(
      <MemoryHost>
        <Dispatch seat={SEAT} />
      </MemoryHost>,
    )
    const outcomeSelect = await screen.findByLabelText('Outcome of manual path') as HTMLSelectElement
    const holdBtn = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
      .find((el) => el.textContent?.includes('Hold to record manual path'))!

    // 1. Choose Reached and leave Reached reference empty (exact issue 563 repro)
    fireEvent.change(outcomeSelect, { target: { value: 'reached' } })
    const reachedInput = screen.getByLabelText('Reached reference') as HTMLInputElement
    expect(reachedInput.disabled).toBe(false)
    expect(holdBtn.disabled).toBe(true)
    expect(precedesInDocument(reachedInput, holdBtn)).toBe(true)

    // 2. Switch Outcome to Unreachable: the exact same Reached reference node MUST remain
    //    mounted above the Hold button (now disabled & empty) rather than collapsing away.
    fireEvent.change(outcomeSelect, { target: { value: 'unreachable' } })
    expect(reachedInput.isConnected).toBe(true)
    expect(reachedInput.disabled).toBe(true)
    expect(reachedInput.value).toBe('')
    expect(precedesInDocument(reachedInput, holdBtn)).toBe(true)
    expect(holdBtn.disabled).toBe(false)

    // 3. Typing a reached reference and switching to Attempted clears and disables the input
    //    and never leaks reached_ref in the payload.
    fireEvent.change(outcomeSelect, { target: { value: 'reached' } })
    expect(reachedInput.disabled).toBe(false)
    fireEvent.change(reachedInput, { target: { value: 'desk-log-3671' } })
    expect(reachedInput.value).toBe('desk-log-3671')

    fireEvent.change(outcomeSelect, { target: { value: 'attempted' } })
    expect(reachedInput.isConnected).toBe(true)
    expect(reachedInput.disabled).toBe(true)
    expect(reachedInput.value).toBe('')

    // Accessible in both disabled-slot and active-slot states
    const axeResult = await axe.run(container, { resultTypes: ['violations'] })
    expect(axeResult.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
    expect(posts).toEqual([])
  })

  it('guards the 450ms post-switch pointer settling window on Reached -> Unreachable (including Reached -> empty -> Unreachable) and cancels mid-hold outcome switches', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({}, 200)
      }
      return json(manualLane())
    })

    const { container } = render(
      <MemoryHost>
        <Dispatch seat={SEAT} />
      </MemoryHost>,
    )
    const outcomeSelect = await screen.findByLabelText('Outcome of manual path') as HTMLSelectElement
    const holdBtn = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
      .find((el) => el.textContent?.includes('Hold to record manual path'))!

    vi.useFakeTimers({ now: NOW })

    // 1. Mid-hold outcome switch immediately cancels the active hold timer
    fireEvent.change(outcomeSelect, { target: { value: 'attempted' } })
    fireEvent.pointerDown(holdBtn, { button: 0 })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(Math.floor(DISPATCH_HOLD_MS / 2)) })
    fireEvent.change(outcomeSelect, { target: { value: 'unreachable' } })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(DISPATCH_HOLD_MS) })
    expect(posts).toHaveLength(0)

    // 2. Reached (empty) -> Unreachable: pointerDown within 450ms settling window is ignored
    //    and HoldToSign stays mounted (same DOM node, never remounted by key)
    fireEvent.change(outcomeSelect, { target: { value: 'reached' } })
    fireEvent.change(outcomeSelect, { target: { value: 'unreachable' } })
    expect(holdBtn.isConnected).toBe(true)

    fireEvent.pointerDown(holdBtn, { button: 0 })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(449) })
    fireEvent.pointerDown(holdBtn, { button: 0 })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(DISPATCH_HOLD_MS) })
    expect(posts).toHaveLength(0)

    // 3. Bypass check: Reached -> "" -> Unreachable restarts a full 450ms settling window on "" -> Unreachable
    fireEvent.change(outcomeSelect, { target: { value: 'reached' } })
    fireEvent.change(outcomeSelect, { target: { value: '' } })
    await act(async () => { await vi.advanceTimersByTimeAsync(100) })
    fireEvent.change(outcomeSelect, { target: { value: 'unreachable' } })
    fireEvent.pointerDown(holdBtn, { button: 0 })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(350) })
    // Still inside the fresh 450ms settling window from "" -> unreachable
    fireEvent.pointerDown(holdBtn, { button: 0 })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(100) })

    // 4. Past 450ms settling window: fresh deliberate hold commits { outcome: 'unreachable' } once
    fireEvent.pointerDown(holdBtn, { button: 0 })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(DISPATCH_HOLD_MS) })
    expect(posts).toEqual([{
      url: `/api/console/pages/${PAGE_1}/manual-fallback`,
      body: { outcome: 'unreachable' },
    }])
  })

  it('enforces 450ms cancel drain after aborted holds, ignores non-primary/modifier inputs, cancels on contextmenu and shared draft mutation, and focuses refusals', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    const conflictDetail = 'This page already has a manual-path record.'
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ detail: conflictDetail }, 409)
      }
      return json(manualLane({
        assignments: [{
          assignment_id: ASSIGNMENT_1,
          card_id: CARD_1,
          assignee_ref: 'facilities-day',
          assigned_at: '2026-12-20T17:00:00.000Z',
          ack_deadline: '2026-12-20T17:30:00.000Z',
        }],
      }))
    })

    const { container } = render(
      <MemoryHost>
        <Dispatch seat={SEAT} />
      </MemoryHost>,
    )
    const outcomeSelect = await screen.findByLabelText('Outcome of manual path') as HTMLSelectElement
    const holdBtn = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
      .find((el) => el.textContent?.includes('Hold to record manual path'))!
    fireEvent.change(outcomeSelect, { target: { value: 'unreachable' } })

    vi.useFakeTimers({ now: NOW })

    // Non-primary pointer buttons and modifier chords never start a hold
    for (const evInit of [
      { button: 1 },
      { button: 2 },
      { button: 0, ctrlKey: true },
      { button: 0, altKey: true },
      { button: 0, metaKey: true },
      { button: 0, shiftKey: true },
    ]) {
      fireEvent.pointerDown(holdBtn, evInit)
      expect(holdBtn.classList.contains('holding')).toBe(false)
    }
    for (const mod of [{ ctrlKey: true }, { altKey: true }, { metaKey: true }, { shiftKey: true }]) {
      fireEvent.keyDown(holdBtn, { key: ' ', ...mod })
      expect(holdBtn.classList.contains('holding')).toBe(false)
    }

    // Aborting via contextmenu / pointerLeave / pointerCancel / blur / early pointerUp enforces 450ms cancel drain
    const abortTriggers: Array<[string, () => void]> = [
      ['contextmenu', () => fireEvent.contextMenu(holdBtn)],
      ['pointerLeave', () => fireEvent.pointerLeave(holdBtn)],
      ['pointerCancel', () => fireEvent.pointerCancel(holdBtn)],
      ['blur', () => fireEvent.blur(holdBtn)],
      ['early pointerUp', () => fireEvent.pointerUp(holdBtn)],
    ]
    for (const [label, trigger] of abortTriggers) {
      fireEvent.pointerDown(holdBtn, { button: 0 })
      expect(holdBtn.classList.contains('holding'), label).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(300) })
      trigger()
      expect(holdBtn.classList.contains('holding'), label).toBe(false)

      // Within 450ms cancel drain, immediate re-press is ignored
      await act(async () => { await vi.advanceTimersByTimeAsync(449) })
      fireEvent.pointerDown(holdBtn, { button: 0 })
      expect(holdBtn.classList.contains('holding'), `${label} at 449ms`).toBe(false)

      // At 450ms, drain clears
      await act(async () => { await vi.advanceTimersByTimeAsync(1) })
    }
    expect(posts).toHaveLength(0)

    // Mid-hold draft edit in OnBehalfAct cancels hold timer cleanly
    const behalfInput = container.querySelector<HTMLInputElement>(`#behalf-${ASSIGNMENT_1}`)!
    const behalfBtn = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
      .find((el) => el.textContent?.includes('Hold to close on their behalf'))!
    fireEvent.change(behalfInput, { target: { value: 'Initial fictional reason.' } })
    fireEvent.pointerDown(behalfBtn, { button: 0 })
    expect(behalfBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(Math.floor(DISPATCH_HOLD_MS / 2)) })
    fireEvent.change(behalfInput, { target: { value: 'Edited fictional reason mid-hold.' } })
    expect(behalfBtn.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(DISPATCH_HOLD_MS) })
    expect(posts).toHaveLength(0)

    // Complete hold on manual fallback -> 409 refusal renders with tabIndex=-1 and receives focus
    holdBtn.focus()
    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => {
      await vi.advanceTimersByTimeAsync(DISPATCH_HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(posts).toHaveLength(1)
    const refusal = container.querySelector<HTMLElement>('.escact p.refused[role="status"]')
    expect(refusal).toBeTruthy()
    expect(refusal?.textContent).toBe(conflictDetail)
    expect(refusal?.getAttribute('tabindex')).toBe('-1')
    expect(document.activeElement).toBe(refusal)
  })

  it('does not steal focus on Dispatch 409 refusal if operator moved focus to another control, and keeps failed-read banner focusable', async () => {
    const pendingPost = deferred<Response>()
    const conflictDetail = 'This page is already acknowledged.'
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return pendingPost.promise
      return Promise.resolve(json(manualLane()))
    })

    const { container, unmount } = render(
      <MemoryHost>
        <Dispatch seat={SEAT} />
      </MemoryHost>,
    )
    const outcomeSelect = await screen.findByLabelText('Outcome of manual path') as HTMLSelectElement
    const ackBtn = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
      .find((el) => el.textContent?.includes('Hold to acknowledge the page'))!

    vi.useFakeTimers({ now: NOW })
    fireEvent.pointerDown(ackBtn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(DISPATCH_HOLD_MS) })

    // Operator moves focus to the manual outcome select while ack POST is in flight
    outcomeSelect.focus()
    expect(document.activeElement).toBe(outcomeSelect)

    await act(async () => {
      pendingPost.resolve(json({ detail: conflictDetail }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(container.querySelector('.escact p.refused[role="status"]')?.textContent).toBe(conflictDetail)
    expect(document.activeElement).toBe(outcomeSelect)
    unmount()
    vi.useRealTimers()

    // Failed initial read renders escrefused with tabIndex=-1
    vi.restoreAllMocks()
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({ detail: 'dispatch read unavailable' }, 500))
    const failedView = render(
      <MemoryHost>
        <Dispatch seat={SEAT} />
      </MemoryHost>,
    )
    const failedBanner = await screen.findByRole('status')
    expect(failedBanner.classList.contains('escrefused')).toBe(true)
    expect(failedBanner.getAttribute('tabindex')).toBe('-1')
    failedView.unmount()
  })
})

describe('Appeals.tsx (issues 3671, 563, 3731) — outcome-switch geometry stability and HoldToSign safety', () => {
  it('keeps Retention policy reference mounted in place (disabled & cleared) when switching Record expired -> Report handling was right, and places caveat below HoldToSign', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'handling_stands', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    const { container } = render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    const outcomeSelect = within(row).getByRole('combobox') as HTMLSelectElement
    const reasonInput = within(row).getByLabelText(/Why this answer/i) as HTMLInputElement
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

    // 1. Exact issue 563 repro: choose Record expired, keep retention reference empty, enter reason
    fireEvent.change(outcomeSelect, { target: { value: 'record_expired' } })
    const policyInput = within(row).getByLabelText(/Retention policy reference/i) as HTMLInputElement
    expect(policyInput.disabled).toBe(false)
    fireEvent.change(reasonInput, { target: { value: 'Fictional reason verifying review.' } })
    expect(holdBtn.disabled).toBe(true)
    expect(precedesInDocument(policyInput, reasonInput)).toBe(true)
    expect(precedesInDocument(reasonInput, holdBtn)).toBe(true)

    // 2. Return to Outcome and choose Report handling was right:
    //    the exact same Retention policy reference input stays mounted in place (disabled & cleared),
    //    so neither Why this answer nor HoldToSign collapses upward onto the input coordinates!
    fireEvent.change(outcomeSelect, { target: { value: 'handling_stands' } })
    expect(policyInput.isConnected).toBe(true)
    expect(policyInput.disabled).toBe(true)
    expect(policyInput.value).toBe('')
    expect(precedesInDocument(policyInput, reasonInput)).toBe(true)
    expect(precedesInDocument(reasonInput, holdBtn)).toBe(true)
    expect(holdBtn.disabled).toBe(false)

    // 3. Selecting an outcome with a caveat renders the caveat AFTER HoldToSign (zero shift above button)
    //    and wires its id into aria-describedby so screen readers still announce it.
    fireEvent.change(outcomeSelect, { target: { value: 'should_have_been' } })
    const caveatEl = within(row).getByText(/This answer sends no correction by itself\./)
    expect(precedesInDocument(holdBtn, caveatEl)).toBe(true)
    expect(holdBtn.getAttribute('aria-describedby')).toContain(caveatEl.id)

    // WCAG 2.2 AA axe scan clean with disabled policy slot + caveat below HoldToSign
    const axeResult = await axe.run(container, { resultTypes: ['violations'] })
    expect(axeResult.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
    expect(posts).toEqual([])
  })

  it('guards the 450ms post-switch settling window when leaving Record expired (blocks stray click and pointerDown, allows deliberate submit after 450ms without leaking policy)', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'handling_stands', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    const outcomeSelect = within(row).getByRole('combobox') as HTMLSelectElement
    const reasonInput = within(row).getByLabelText(/Why this answer/i) as HTMLInputElement
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

    vi.useFakeTimers({ now: NOW })

    // Choose Record expired, type a policy + reason, then switch to Report handling was right
    fireEvent.change(outcomeSelect, { target: { value: 'record_expired' } })
    const policyInput = within(row).getByLabelText(/Retention policy reference/i) as HTMLInputElement
    fireEvent.change(policyInput, { target: { value: 'retention-30d' } })
    fireEvent.change(reasonInput, { target: { value: 'Fictional reason for handling review.' } })

    // Open confirm step while on Record expired -> switching Outcome MUST close it immediately
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).not.toBeNull()

    fireEvent.change(outcomeSelect, { target: { value: 'handling_stands' } })
    expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()
    expect(policyInput.value).toBe('')

    // Immediately and at +449ms: stray pointerDown and click MUST be rejected
    fireEvent.pointerDown(holdBtn, { button: 0 })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()

    await act(async () => { await vi.advanceTimersByTimeAsync(449) })
    fireEvent.pointerDown(holdBtn, { button: 0 })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()

    // Bypass check: Record expired -> "" -> Report handling was right restarts a full 450ms settling window
    fireEvent.change(outcomeSelect, { target: { value: 'record_expired' } })
    fireEvent.change(outcomeSelect, { target: { value: '' } })
    await act(async () => { await vi.advanceTimersByTimeAsync(100) })
    fireEvent.change(outcomeSelect, { target: { value: 'handling_stands' } })
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()
    await act(async () => { await vi.advanceTimersByTimeAsync(350) })
    // Still inside the fresh 450ms settling window from "" -> handling_stands
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()
    await act(async () => { await vi.advanceTimersByTimeAsync(100) })

    // At >= 450ms: deliberate click opens confirm step and Confirm submits cleanly without policy
    fireEvent.click(holdBtn)
    const step = screen.getByRole('group', { name: /Confirm:/ })
    fireEvent.click(within(step).getByRole('button', { name: /Confirm:/ }))
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(posts).toEqual([{
      url: `/api/console/appeals/${APPEAL_1}/answer`,
      body: { outcome: 'handling_stands', reason: 'Fictional reason for handling review.' },
    }])
  })

  it('never permanently latches held.current across a 409 refusal when pointerUp occurs on the disabled in-flight button — first fresh deliberate click after 450ms opens confirm step (issue 3731)', async () => {
    const pendingPost = deferred<Response>()
    const conflictMsg = 'Recording that handling was wrong requires reopening the report first.'
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') {
        postCount += 1
        return pendingPost.promise
      }
      return Promise.resolve(json({ appeals: [anchoredAppeal()] }))
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'handling_was_wrong' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), {
      target: { value: 'Needs card reopen first.' },
    })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

    vi.useFakeTimers({ now: NOW })

    // Complete 900ms primary pointer hold -> button disables immediately while POST is in flight
    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
    expect(postCount).toBe(1)
    expect(holdBtn.disabled).toBe(true)

    // Operator lifts pointer while button is disabled -> browser fires NO click event on disabled button!
    await act(async () => { await vi.advanceTimersByTimeAsync(50) })
    fireEvent.pointerUp(holdBtn)

    // Server returns 409 conflict -> button re-enables (note: row reloads on 409; same HoldToSign or remount)
    // Use 503 too? Wait: on 409 Appeals re-reads GET and re-renders AnswerAct — let's test BOTH 503
    // (guaranteed same HoldToSign instance!) AND 409 (same-row conflict)!
    await act(async () => {
      pendingPost.resolve(json({ detail: conflictMsg }, 409))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    const refreshedRow = screen.getByRole('article')
    expect(refreshedRow.querySelector('p.refused[role="status"]')?.textContent).toBe(conflictMsg)
    const refreshedHold = within(refreshedRow).getByRole('button', {
      name: /Hold to record this answer/,
    }) as HTMLButtonElement
    expect(refreshedHold.disabled).toBe(false)

    // Advance past 450ms bounded window -> VERY FIRST fresh deliberate click MUST open confirm step
    await act(async () => { await vi.advanceTimersByTimeAsync(450) })
    fireEvent.click(refreshedHold)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).not.toBeNull()
  })

  it('never permanently latches held.current on a same-instance 503/422 refusal when pointerUp fires while disabled (issue 3731)', async () => {
    const pendingPost = deferred<Response>()
    const busyMsg = 'Another transaction holds the card this appeal concerns.'
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return pendingPost.promise
      return Promise.resolve(json({ appeals: [anchoredAppeal()] }))
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), {
      target: { value: 'Verified record.' },
    })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

    vi.useFakeTimers({ now: NOW })

    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
    expect(holdBtn.disabled).toBe(true)

    // pointerUp fires on disabled button (no trailing click ever fires!)
    await act(async () => { await vi.advanceTimersByTimeAsync(60) })
    fireEvent.pointerUp(holdBtn)

    await act(async () => {
      pendingPost.resolve(json({ detail: { code: 'card_busy', message: busyMsg } }, 503))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    // Exact same HoldToSign instance stayed mounted!
    expect(holdBtn.isConnected).toBe(true)
    expect(holdBtn.disabled).toBe(false)
    expect(row.querySelector('p.refused[role="status"]')?.textContent).toBe(busyMsg)
    expect(row.querySelector('p.refused[role="status"]')?.getAttribute('tabindex')).toBe('-1')

    // Past 450ms bounded window, the VERY FIRST fresh deliberate click MUST open confirm step
    await act(async () => { await vi.advanceTimersByTimeAsync(450) })
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).not.toBeNull()
  })

  it('enforces 450ms cancel drain on contextmenu/leave/cancel/blur/early-release and blocks modifier chords while preserving normal short-click confirm step', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        postCount += 1
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), {
      target: { value: 'Checking cancel drain and modifiers.' },
    })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

    vi.useFakeTimers({ now: NOW })

    // Modifier chords on Space, Enter, pointerDown, click must never hold or open confirm step
    for (const mod of [{ ctrlKey: true }, { altKey: true }, { metaKey: true }, { shiftKey: true }]) {
      fireEvent.keyDown(holdBtn, { key: ' ', ...mod })
      expect(holdBtn.classList.contains('holding')).toBe(false)
      fireEvent.keyDown(holdBtn, { key: 'Enter', ...mod })
      expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()
      fireEvent.pointerDown(holdBtn, { button: 0, ...mod })
      expect(holdBtn.classList.contains('holding')).toBe(false)
      fireEvent.click(holdBtn, mod)
      expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()
    }

    // Aborted holds via contextmenu / pointerLeave / pointerCancel / blur / mid-hold early release drain 450ms
    const abortCases: Array<[string, () => void]> = [
      ['contextmenu', () => fireEvent.contextMenu(holdBtn)],
      ['pointerLeave', () => fireEvent.pointerLeave(holdBtn)],
      ['pointerCancel', () => fireEvent.pointerCancel(holdBtn)],
      ['blur', () => fireEvent.blur(holdBtn)],
      ['mid-hold pointerUp', () => fireEvent.pointerUp(holdBtn)],
    ]
    for (const [label, abort] of abortCases) {
      fireEvent.pointerDown(holdBtn, { button: 0 })
      expect(holdBtn.classList.contains('holding'), label).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(400) })
      abort()
      expect(holdBtn.classList.contains('holding'), label).toBe(false)

      // Within 450ms: both stray click and bouncing pointerDown are drained
      await act(async () => { await vi.advanceTimersByTimeAsync(449) })
      fireEvent.click(holdBtn)
      expect(screen.queryByRole('group', { name: /Confirm:/ }), `${label} click at 449ms`).toBeNull()
      fireEvent.pointerDown(holdBtn, { button: 0 })
      expect(holdBtn.classList.contains('holding'), `${label} pointerDown at 449ms`).toBe(false)

      await act(async () => { await vi.advanceTimersByTimeAsync(1) })
    }
    expect(postCount).toBe(0)

    // Normal short browser click (pointerDown -> 40ms -> pointerUp -> click) MUST still open confirm step!
    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(40) })
    fireEvent.pointerUp(holdBtn)
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).not.toBeNull()
  })

  it('[P0-1] keeps Appeals .confirmstep mounted mid-flight across Cancel, Escape, non-null blur, and shared draftKey/!ready/settleSignal changes', async () => {
    const pendingPost = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return pendingPost.promise
      return Promise.resolve(json({ appeals: [anchoredAppeal()] }))
    })

    function SharedHost() {
      const store = useSeatMemory(`t-1|op-1|${SEAT.handle}`)
      return (
        <main className="console">
          <Drafts.Provider value={store}>
            <div data-testid="mount-a"><Appeals seat={SEAT} now={() => NOW.getTime()} /></div>
            <div data-testid="mount-b"><Appeals seat={SEAT} now={() => NOW.getTime()} /></div>
          </Drafts.Provider>
        </main>
      )
    }

    render(<SharedHost />)
    const mountA = screen.getByTestId('mount-a')
    const mountB = screen.getByTestId('mount-b')
    const rowA = await within(mountA).findByRole('article')
    const rowB = await within(mountB).findByRole('article')

    fireEvent.change(within(rowA).getByRole('combobox'), { target: { value: 'record_expired' } })
    fireEvent.change(within(rowA).getByLabelText(/Retention policy reference/i), { target: { value: 'ret-30d' } })
    fireEvent.change(within(rowA).getByLabelText(/Why this answer/i), { target: { value: 'Fictional reason.' } })

    fireEvent.click(within(rowA).getByRole('button', { name: /Hold to record this answer/ }))
    const step = within(mountA).getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    const cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement

    // Start in-flight POST via Confirm
    fireEvent.click(confirmBtn)
    expect(cancelBtn.disabled).toBe(true)

    // Cancel click, Escape, and blur to non-null target must NOT unmount .confirmstep while in flight
    fireEvent.click(cancelBtn)
    fireEvent.keyDown(step, { key: 'Escape' })
    fireEvent.blur(step, { relatedTarget: within(rowB).getByRole('combobox') })
    expect(within(mountA).queryByRole('group', { name: /Confirm:/ })).not.toBeNull()

    // Sibling mount mutating draftKey, !ready, and settleSignal (leaving record_expired) must NOT unmount .confirmstep mid-flight
    fireEvent.change(within(rowB).getByRole('combobox'), { target: { value: 'handling_stands' } })
    fireEvent.change(within(rowB).getByLabelText(/Why this answer/i), { target: { value: '' } })
    expect(within(mountA).queryByRole('group', { name: /Confirm:/ })).not.toBeNull()

    // Once POST settles, .confirmstep closes cleanly
    await act(async () => {
      pendingPost.resolve(json({ detail: { code: 'card_busy', message: 'Busy.' } }, 503))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(within(mountA).queryByRole('group', { name: /Confirm:/ })).toBeNull()
  })

  it('[P0-2] keeps conditional slot mounted across intermediate empty outcome (Reached -> "" -> Unreachable and Record expired -> "" -> Report handling was right) and enforces 450ms settle even after pausing on empty', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      if (url.endsWith('/dispatch')) return json(manualLane())
      if (url.endsWith('/appeals')) return json({ appeals: [anchoredAppeal()] })
      return json({}, 200)
    })

    const { container } = render(
      <MemoryHost>
        <Dispatch seat={SEAT} />
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const dispatchSelect = await screen.findByLabelText('Outcome of manual path') as HTMLSelectElement
    const dispatchHold = [...container.querySelectorAll<HTMLButtonElement>('section.dispatch .signhold')]
      .find((el) => el.textContent?.includes('Hold to record manual path'))!
    const appealRow = await screen.findByRole('article')
    const appealSelect = within(appealRow).getByRole('combobox') as HTMLSelectElement
    const appealReason = within(appealRow).getByLabelText(/Why this answer/i) as HTMLInputElement
    const appealHold = within(appealRow).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

    vi.useFakeTimers({ now: NOW })

    // 1. Dispatch: Reached -> "" (must keep Reached reference mounted!), wait 600ms (>450ms), then "" -> Unreachable
    fireEvent.change(dispatchSelect, { target: { value: 'reached' } })
    const reachedInput = screen.getByLabelText('Reached reference') as HTMLInputElement
    fireEvent.change(dispatchSelect, { target: { value: '' } })
    expect(reachedInput.isConnected).toBe(true)
    expect(reachedInput.disabled).toBe(true)
    expect(precedesInDocument(reachedInput, dispatchHold)).toBe(true)

    await act(async () => { await vi.advanceTimersByTimeAsync(600) })
    fireEvent.change(dispatchSelect, { target: { value: 'unreachable' } })
    expect(reachedInput.isConnected).toBe(true)
    // Fresh 450ms settle window MUST block pointerDown immediately after "" -> Unreachable
    fireEvent.pointerDown(dispatchHold, { button: 0 })
    expect(dispatchHold.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(450) })
    fireEvent.pointerDown(dispatchHold, { button: 0 })
    expect(dispatchHold.classList.contains('holding')).toBe(true)
    fireEvent.pointerUp(dispatchHold)

    // 2. Appeals: Record expired -> "" (must keep Retention policy reference mounted!), wait 600ms, then "" -> handling_stands
    fireEvent.change(appealSelect, { target: { value: 'record_expired' } })
    const policyInput = within(appealRow).getByLabelText(/Retention policy reference/i) as HTMLInputElement
    fireEvent.change(appealReason, { target: { value: 'Fictional reason.' } })
    fireEvent.change(appealSelect, { target: { value: '' } })
    expect(policyInput.isConnected).toBe(true)
    expect(policyInput.disabled).toBe(true)
    expect(precedesInDocument(policyInput, appealReason)).toBe(true)

    await act(async () => { await vi.advanceTimersByTimeAsync(600) })
    fireEvent.change(appealSelect, { target: { value: 'handling_stands' } })
    expect(policyInput.isConnected).toBe(true)
    // Fresh 450ms settle window MUST block stray click/pointerDown immediately after "" -> handling_stands
    fireEvent.click(appealHold)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()
    fireEvent.pointerDown(appealHold, { button: 0 })
    expect(appealHold.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(450) })
    fireEvent.click(appealHold)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).not.toBeNull()
  })

  it('[P1-1] restores focus from document.body after a rejected 900ms hold on 503/422/network error in Appeals', async () => {
    let postIndex = 0
    const pendingPosts = [deferred<Response>(), deferred<Response>()]
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return pendingPosts[postIndex++].promise
      return Promise.resolve(json({ appeals: [anchoredAppeal()] }))
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Verified.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

    vi.useFakeTimers({ now: NOW })
    holdBtn.focus()
    expect(document.activeElement).toBe(holdBtn)

    fireEvent.keyDown(holdBtn, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
    fireEvent.keyUp(holdBtn, { key: ' ' })
    // Simulate real browser dropping focus to document.body when the focused button becomes disabled;
    // jsdom ignores .blur() on an already-disabled button, so temporarily toggle disabled to blur.
    expect(holdBtn.disabled).toBe(true)
    holdBtn.disabled = false
    holdBtn.blur()
    holdBtn.disabled = true
    expect(document.activeElement).toBe(document.body)

    await act(async () => {
      pendingPosts[0].resolve(json({ detail: { code: 'card_busy', message: 'Card busy.' } }, 503))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(row.querySelector('p.refused[role="status"]')?.textContent).toBe('Card busy.')
    expect(document.activeElement).not.toBe(document.body)
    expect(document.activeElement).toBe(holdBtn)

    // Network rejection on a subsequent 900ms hold also restores focus from document.body
    fireEvent.keyDown(holdBtn, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
    fireEvent.keyUp(holdBtn, { key: ' ' })
    expect(holdBtn.disabled).toBe(true)
    holdBtn.disabled = false
    holdBtn.blur()
    holdBtn.disabled = true
    expect(document.activeElement).toBe(document.body)

    await act(async () => {
      pendingPosts[1].reject(new Error('network reset'))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(row.querySelector('p.refused[role="status"]')?.textContent).toBe('network reset')
    expect(document.activeElement).toBe(holdBtn)
  })

  it('[P1-2] wraps blank/invisible fetch() rejections through visibleOrFallback in Dispatch GET/POST and Appeals POST (never silent or null surface)', async () => {
    // 1. Dispatch GET rejecting with blank / invisible messages never blanks surface to null
    for (const bad of ['', '   ', '\u200b', '\u2800']) {
      vi.restoreAllMocks()
      vi.spyOn(globalThis, 'fetch').mockRejectedValueOnce(new Error(bad))
      const view = render(
        <MemoryHost>
          <Dispatch seat={SEAT} />
        </MemoryHost>,
      )
      const banner = await within(view.container).findByRole('status')
      expect(banner.classList.contains('escrefused')).toBe(true)
      expect(banner.textContent).toContain('the dispatch lane could not be read')
      expect(banner.textContent).toContain('the read failed')
      view.unmount()
    }

    // 2. Dispatch POST rejecting with invisible error renders visible fallback refusal
    vi.restoreAllMocks()
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return Promise.reject(new Error('\u200b\u2800'))
      return Promise.resolve(json(manualLane()))
    })
    const dispatchView = render(
      <MemoryHost>
        <Dispatch seat={SEAT} />
      </MemoryHost>,
    )
    const ackBtn = [...(await within(dispatchView.container).findAllByRole('button'))]
      .find((el) => el.textContent?.includes('Hold to acknowledge the page'))!
    vi.useFakeTimers({ now: NOW })
    fireEvent.pointerDown(ackBtn, { button: 0 })
    await act(async () => {
      await vi.advanceTimersByTimeAsync(DISPATCH_HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(dispatchView.container.querySelector('.escact p.refused[role="status"]')?.textContent)
      .toBe('the acknowledgment was refused')
    dispatchView.unmount()
    vi.useRealTimers()

    // 3. Appeals POST rejecting with blank/invisible error renders visible fallback refusal
    vi.restoreAllMocks()
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return Promise.reject(new Error('\u2800'))
      return Promise.resolve(json({ appeals: [anchoredAppeal()] }))
    })
    const appealsView = render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await within(appealsView.container).findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Checked.' } })
    fireEvent.click(within(row).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(row.querySelector('p.refused[role="status"]')?.textContent).toBe('the appeal answer was refused')
    appealsView.unmount()
  })

  it('[P1-3] handles both Order A (lift while disabled -> immediate bare assistive click at +200ms works) and Order B (slow 600ms refusal before lift -> trailing compat click suppressed)', async () => {
    let pending = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return pending.promise
      return Promise.resolve(json({ appeals: [anchoredAppeal()] }))
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Testing orders.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

    vi.useFakeTimers({ now: NOW })

    // Order A: lift while disabled at +50ms -> fast 503 at +100ms -> bare assistive click at +200ms (<450ms!) MUST open confirm step
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 11, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
    expect(holdBtn.disabled).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(50) })
    fireEvent.pointerUp(holdBtn, { pointerId: 11 })
    await act(async () => {
      await vi.advanceTimersByTimeAsync(50)
      pending.resolve(json({ detail: 'fast busy refusal' }, 503))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(holdBtn.disabled).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(100) })
    // Total 200ms since commit (<450ms): bare assistive click (no pointerDown) MUST NOT be swallowed!
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).not.toBeNull()
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: 'Cancel' }))

    // Order B: slow 600ms refusal re-enables button BEFORE lift -> lift at +700ms -> trailing compat click MUST be suppressed!
    pending = deferred<Response>()
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 22, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
    expect(holdBtn.disabled).toBe(true)
    await act(async () => {
      await vi.advanceTimersByTimeAsync(600)
      pending.resolve(json({ detail: 'slow busy refusal' }, 503))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(holdBtn.disabled).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(100) })
    // Finger finally lifts at +700ms (after refusal re-enabled button) -> trailing compat click at +710ms MUST NOT open confirm step!
    fireEvent.pointerUp(holdBtn, { pointerId: 22 })
    await act(async () => { await vi.advanceTimersByTimeAsync(10) })
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()
  })

  it('[P1-4] drains trailing click when mid-hold draftKey mutation cancels an active pointer hold in Appeals', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(() => Promise.resolve(json({ appeals: [anchoredAppeal()] })))
    function SharedHost() {
      const store = useSeatMemory(`t-1|op-1|${SEAT.handle}`)
      return (
        <main className="console">
          <Drafts.Provider value={store}>
            <div data-testid="mount-a"><Appeals seat={SEAT} now={() => NOW.getTime()} /></div>
            <div data-testid="mount-b"><Appeals seat={SEAT} now={() => NOW.getTime()} /></div>
          </Drafts.Provider>
        </main>
      )
    }

    render(<SharedHost />)
    const mountA = screen.getByTestId('mount-a')
    const mountB = screen.getByTestId('mount-b')
    const rowA = await within(mountA).findByRole('article')
    const rowB = await within(mountB).findByRole('article')

    fireEvent.change(within(rowA).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(rowA).getByLabelText(/Why this answer/i), { target: { value: 'Draft A.' } })
    const holdA = within(rowA).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers({ now: NOW })
    fireEvent.pointerDown(holdA, { button: 0 })
    expect(holdA.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(150) })

    // Sibling mount mutates draftKey mid-hold -> cancels hold AND arms 450ms click drain
    fireEvent.change(within(rowB).getByLabelText(/Why this answer/i), { target: { value: 'Mutated draft B.' } })
    expect(holdA.classList.contains('holding')).toBe(false)

    // Lifting pointer + trailing click must NOT spontaneously open .confirmstep for mutated draft!
    fireEvent.pointerUp(holdA)
    fireEvent.click(holdA)
    expect(within(mountA).queryByRole('group', { name: /Confirm:/ })).toBeNull()
  })

  it('[P1-5] enforces 450ms cancel drain on early keyboard Space-hold release in Appeals', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({ appeals: [anchoredAppeal()] }))
    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Space drain check.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers({ now: NOW })
    fireEvent.keyDown(holdBtn, { key: ' ' })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    const upEvent = new KeyboardEvent('keyup', { key: ' ', bubbles: true, cancelable: true })
    act(() => { holdBtn.dispatchEvent(upEvent) })
    expect(upEvent.defaultPrevented).toBe(true)
    expect(holdBtn.classList.contains('holding')).toBe(false)

    // Within 450ms: immediate Space re-press must be blocked by cancel drain
    await act(async () => { await vi.advanceTimersByTimeAsync(449) })
    fireEvent.keyDown(holdBtn, { key: ' ' })
    expect(holdBtn.classList.contains('holding')).toBe(false)

    // At 450ms: fresh Space-hold starts cleanly
    await act(async () => { await vi.advanceTimersByTimeAsync(1) })
    fireEvent.keyDown(holdBtn, { key: ' ' })
    expect(holdBtn.classList.contains('holding')).toBe(true)
  })

  it('[P2-1] does not arm 450ms cancelDrainUntil on a normal 40ms short click in Appeals', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({ appeals: [anchoredAppeal()] }))
    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Short click check.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers({ now: NOW })
    // Normal 40ms short click -> opens confirm step -> Cancel -> immediate hold at +100ms MUST start!
    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(40) })
    fireEvent.pointerUp(holdBtn)
    fireEvent.click(holdBtn)
    const step = screen.getByRole('group', { name: /Confirm:/ })
    fireEvent.click(within(step).getByRole('button', { name: 'Cancel' }))

    await act(async () => { await vi.advanceTimersByTimeAsync(60) })
    fireEvent.pointerDown(holdBtn, { button: 0 })
    expect(holdBtn.classList.contains('holding')).toBe(true)
  })

  it('[P2-2] calls preventDefault() on Space key-repeat events in both Dispatch and Appeals so OS repeat never scrolls mid-hold', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      if (url.endsWith('/dispatch')) return json(manualLane())
      return json({ appeals: [anchoredAppeal()] })
    })

    const { container } = render(
      <MemoryHost>
        <Dispatch seat={SEAT} />
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const dispatchBtn = [...(await within(container).findAllByRole('button'))]
      .find((el) => el.textContent?.includes('Hold to acknowledge the page'))!
    const appealRow = await screen.findByRole('article')
    fireEvent.change(within(appealRow).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(appealRow).getByLabelText(/Why this answer/i), { target: { value: 'Repeat check.' } })
    const appealBtn = within(appealRow).getByRole('button', { name: /Hold to record this answer/ })

    for (const btn of [dispatchBtn, appealBtn]) {
      const repeatSpace = new KeyboardEvent('keydown', { key: ' ', repeat: true, bubbles: true, cancelable: true })
      act(() => { btn.dispatchEvent(repeatSpace) })
      expect(repeatSpace.defaultPrevented).toBe(true)
      expect(btn.classList.contains('holding')).toBe(false)
    }
  })

  it('[R3 P1-1] clears completedPointerPendingRelease on window blur and document hidden visibilitychange so off-window release never swallows the next bare click', async () => {
    const pendingPosts = [deferred<Response>(), deferred<Response>()]
    let postIndex = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return pendingPosts[postIndex++].promise
      return Promise.resolve(json({ appeals: [anchoredAppeal()] }))
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Off-window release test.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

    vi.useFakeTimers({ now: NOW })

    // Case 1: window blur while finger released off-window (no pointerup delivered to this tab)
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 11, pointerType: 'mouse', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
    act(() => { window.dispatchEvent(new Event('blur')) })
    await act(async () => {
      pendingPosts[0].resolve(json({ detail: 'Card busy.' }, 503))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    fireEvent.click(holdBtn)
    const step1 = screen.getByRole('group', { name: /Confirm:/ })
    fireEvent.click(within(step1).getByRole('button', { name: 'Cancel' }))

    // Case 2: document becomes hidden (visibilitychange) while finger released on another tab
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 12, pointerType: 'touch', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
    Object.defineProperty(document, 'hidden', { configurable: true, value: true })
    try {
      act(() => { document.dispatchEvent(new Event('visibilitychange')) })
    } finally {
      Object.defineProperty(document, 'hidden', { configurable: true, value: false })
    }
    await act(async () => {
      pendingPosts[1].resolve(json({ detail: 'Card busy again.' }, 503))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).not.toBeNull()
  })

  it('[R3 P1-2] rejects secondary pointers and isolates cross-pointerId events during holds and Order B watcher in both Dispatch and Appeals', async () => {
    const dispatchPosts: Array<{ url: string; body: unknown }> = []
    const appealPost = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (url.endsWith('/dispatch')) return Promise.resolve(json(manualLane()))
      if (url.includes('/manual-fallback') && init?.method === 'POST') {
        dispatchPosts.push({ url, body: JSON.parse(String(init.body)) })
        return Promise.resolve(json({ ok: true }))
      }
      if (url.includes('/answer') && init?.method === 'POST') return appealPost.promise
      return Promise.resolve(json({ appeals: [anchoredAppeal()] }))
    })

    const { container } = render(
      <MemoryHost>
        <Dispatch seat={SEAT} />
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const outcomeSelect = await screen.findByLabelText('Outcome of manual path') as HTMLSelectElement
    fireEvent.change(outcomeSelect, { target: { value: 'unreachable' } })
    const dispatchBtn = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
      .find((el) => el.textContent?.includes('Hold to record manual path'))!

    const appealRow = await screen.findByRole('article')
    fireEvent.change(within(appealRow).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(appealRow).getByLabelText(/Why this answer/i), { target: { value: 'Multi-pointer check.' } })
    const appealBtn = within(appealRow).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

    vi.useFakeTimers({ now: NOW })

    // 1. Secondary touch pointer (isPrimary: false, pointerType: 'touch') MUST NOT start a hold on Dispatch or Appeals
    fireEvent.pointerDown(dispatchBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: false })
    expect(dispatchBtn.classList.contains('holding')).toBe(false)
    fireEvent.pointerDown(appealBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: false })
    expect(appealBtn.classList.contains('holding')).toBe(false)

    // 2. Dispatch: primary pointerId 1 starts hold; secondary pointerId 2 pointerUp/Leave/Cancel MUST NOT abort it
    fireEvent.pointerDown(dispatchBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true })
    expect(dispatchBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    fireEvent.pointerUp(dispatchBtn, { pointerId: 2, pointerType: 'touch', isPrimary: false })
    fireEvent.pointerLeave(dispatchBtn, { pointerId: 2, pointerType: 'touch', isPrimary: false })
    fireEvent.pointerCancel(dispatchBtn, { pointerId: 2, pointerType: 'touch', isPrimary: false })
    expect(dispatchBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(DISPATCH_HOLD_MS - 300) })
    expect(dispatchPosts).toHaveLength(1)

    // 3. Appeals: primary pointerId 1 starts hold; secondary pointerId 2 MUST NOT abort mid-hold
    //    AND after commit (Order B), secondary pointerId 2 pointerLeave/Cancel MUST NOT destroy the watcher
    fireEvent.pointerDown(appealBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true })
    expect(appealBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    fireEvent.pointerUp(appealBtn, { pointerId: 2, pointerType: 'touch', isPrimary: false })
    fireEvent.pointerLeave(appealBtn, { pointerId: 2, pointerType: 'touch', isPrimary: false })
    fireEvent.pointerCancel(appealBtn, { pointerId: 2, pointerType: 'touch', isPrimary: false })
    expect(appealBtn.classList.contains('holding')).toBe(true)

    await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS - 300) })
    expect(appealBtn.disabled).toBe(true)
    // Order B slow refusal at +600ms before finger 1 lifts
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })
    await act(async () => {
      appealPost.resolve(json({ detail: 'Slow refusal.' }, 503))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(appealBtn.disabled).toBe(false)
    // Secondary finger 2 leaving or cancelling on appealBtn MUST NOT clear finger 1's Order B watcher
    fireEvent.pointerLeave(appealBtn, { pointerId: 2, pointerType: 'touch', isPrimary: false })
    fireEvent.pointerCancel(appealBtn, { pointerId: 2, pointerType: 'touch', isPrimary: false })
    // Now finger 1 lifts -> trailing compat click MUST still be suppressed!
    act(() => {
      const up = new Event('pointerup', { bubbles: true })
      Object.defineProperty(up, 'pointerId', { value: 1 })
      appealBtn.dispatchEvent(up)
    })
    fireEvent.click(appealBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()
  })

  it('[R3 P1-3] restores focus from document.body after rejected pointer hold when focus started on same-form reasonInput (Safari pattern)', async () => {
    const pendingPost = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return pendingPost.promise
      return Promise.resolve(json({ appeals: [anchoredAppeal()] }))
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    const reasonInput = within(row).getByLabelText(/Why this answer/i) as HTMLInputElement
    fireEvent.change(reasonInput, { target: { value: 'Safari focus check.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

    vi.useFakeTimers({ now: NOW })
    // macOS/iOS Safari: focus remains on reasonInput during pointerDown on holdBtn
    reasonInput.focus()
    expect(document.activeElement).toBe(reasonInput)

    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
    // When POST starts, reasonInput disables -> Safari drops activeElement to document.body
    expect(reasonInput.disabled).toBe(true)
    reasonInput.disabled = false
    reasonInput.blur()
    reasonInput.disabled = true
    expect(document.activeElement).toBe(document.body)

    await act(async () => {
      pendingPost.resolve(json({ detail: 'Card busy.' }, 503))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(row.querySelector('p.refused[role="status"]')?.textContent).toBe('Card busy.')
    expect(document.activeElement).toBe(holdBtn)
  })

  it('[R3 P2-4] closes .confirmstep on sibling mount when !ready occurs while sending === true and sending later settles false', async () => {
    const pendingPost = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return pendingPost.promise
      return Promise.resolve(json({ appeals: [anchoredAppeal()] }))
    })

    let clearSharedReason!: () => void
    function DraftMutator() {
      const [, setReason] = useDraft(`appeal:answer:reason:${APPEAL_1}`)
      clearSharedReason = () => setReason('')
      return null
    }
    function SharedHost() {
      const memory = useSeatMemory('t-1|op-1|dean-rivera')
      return (
        <main className="console">
          <Drafts.Provider value={memory}>
            <DraftMutator />
            <div data-testid="mount-a"><Appeals seat={SEAT} now={() => NOW.getTime()} /></div>
            <div data-testid="mount-b"><Appeals seat={SEAT} now={() => NOW.getTime()} /></div>
          </Drafts.Provider>
        </main>
      )
    }

    render(<SharedHost />)
    const mountA = screen.getByTestId('mount-a')
    const mountB = screen.getByTestId('mount-b')
    const rowA = await within(mountA).findByRole('article')
    const rowB = await within(mountB).findByRole('article')

    fireEvent.change(within(rowA).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(rowA).getByLabelText(/Why this answer/i), { target: { value: 'Cross-mount check.' } })

    // Open .confirmstep on Mount A
    fireEvent.click(within(rowA).getByRole('button', { name: /Hold to record this answer/ }))
    expect(within(rowA).queryByRole('group', { name: /Confirm:/ })).not.toBeNull()

    // Start POST from Mount B via 900ms pointer hold (sets shared sending=true while Mount A's .confirmstep stays open)
    vi.useFakeTimers({ now: NOW })
    const holdBtnB = within(rowB).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement
    fireEvent.pointerDown(holdBtnB, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
    expect(holdBtnB.disabled).toBe(true)
    expect(within(rowA).queryByRole('group', { name: /Confirm:/ })).not.toBeNull()

    // While sending === true, shared draft becomes invalid (ready flips false during sending)
    act(() => { clearSharedReason() })
    expect(within(rowA).queryByRole('group', { name: /Confirm:/ })).not.toBeNull()

    // Now POST settles with 503 (sending flips false while ready is ALREADY false):
    // Mount A's .confirmstep MUST close instead of remaining orphaned!
    await act(async () => {
      pendingPost.resolve(json({ detail: 'Card busy.' }, 503))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(within(rowA).queryByRole('group', { name: /Confirm:/ })).toBeNull()
  })

  it('[R4 P1-1] preserves Order B completedPointerPendingRelease across pointerLeave and contextmenu while primary pointer 1 stays down', async () => {
    const pendingPosts = [deferred<Response>(), deferred<Response>()]
    let postIndex = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return pendingPosts[postIndex++].promise
      return Promise.resolve(json({ appeals: [anchoredAppeal()] }))
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Order B leave/contextmenu.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

    vi.useFakeTimers({ now: NOW })

    // Case 1: pointer 1 leaves and re-enters during Order B before lifting on holdBtn -> trailing click MUST be suppressed
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
    await act(async () => {
      await vi.advanceTimersByTimeAsync(600)
      pendingPosts[0].resolve(json({ detail: 'Slow refusal 1.' }, 503))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(holdBtn.disabled).toBe(false)
    fireEvent.pointerLeave(holdBtn, { pointerId: 1, pointerType: 'mouse', isPrimary: true })
    act(() => {
      const up = new Event('pointerup', { bubbles: true })
      Object.defineProperty(up, 'pointerId', { value: 1 })
      holdBtn.dispatchEvent(up)
    })
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()

    // Case 2: contextmenu fires while pointer 1 is still down during Order B -> trailing click MUST be suppressed
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
    await act(async () => {
      await vi.advanceTimersByTimeAsync(600)
      pendingPosts[1].resolve(json({ detail: 'Slow refusal 2.' }, 503))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(holdBtn.disabled).toBe(false)
    fireEvent.contextMenu(holdBtn)
    act(() => {
      const up = new Event('pointerup', { bubbles: true })
      Object.defineProperty(up, 'pointerId', { value: 1 })
      holdBtn.dispatchEvent(up)
    })
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()
  })

  it('[R4 P1-2] blocks render-to-effect draftKey/settleSignal race so a 900ms timer firing before passive useEffect never commits an unheld target in Dispatch or Appeals', async () => {
    const dispatchPosts: Array<{ url: string; body: unknown }> = []
    const appealPosts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/dispatch')) return json(manualLane())
      if (url.includes('/manual-fallback') && init?.method === 'POST') {
        dispatchPosts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ ok: true })
      }
      if (url.includes('/answer') && init?.method === 'POST') {
        appealPosts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'handling_stands', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    let fireDuringLayout = false
    function LayoutRaceProbe() {
      const [manualOutcome] = useDraft(`manual-outcome:${PAGE_1}`)
      const [appealOutcome] = useDraft(`appeal:answer:outcome:${APPEAL_1}`)
      useLayoutEffect(() => {
        if (fireDuringLayout && (manualOutcome === 'unreachable' || appealOutcome === 'handling_stands')) {
          fireDuringLayout = false
          // Advance remaining 5ms synchronously inside useLayoutEffect — AFTER HoldToSign rendered
          // the new onCommitRef.current, BEFORE HoldToSign's passive useEffect cancels the timer!
          vi.advanceTimersByTime(5)
        }
      }, [manualOutcome, appealOutcome])
      return null
    }

    const { container } = render(
      <MemoryHost>
        <Dispatch seat={SEAT} />
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
        <LayoutRaceProbe />
      </MemoryHost>,
    )

    const dispatchSelect = await screen.findByLabelText('Outcome of manual path') as HTMLSelectElement
    fireEvent.change(dispatchSelect, { target: { value: 'attempted' } })
    const dispatchBtn = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
      .find((el) => el.textContent?.includes('Hold to record manual path'))!

    const appealRow = await screen.findByRole('article')
    const appealSelect = within(appealRow).getByRole('combobox') as HTMLSelectElement
    fireEvent.change(appealSelect, { target: { value: 'covered' } })
    fireEvent.change(within(appealRow).getByLabelText(/Why this answer/i), { target: { value: 'Race check.' } })
    const appealBtn = within(appealRow).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers({ now: NOW })

    // 1. Dispatch render-to-effect race: hold on 'attempted' for 895ms, switch to 'unreachable' -> timer fires in layout phase
    fireEvent.pointerDown(dispatchBtn, { button: 0, pointerId: 1, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(DISPATCH_HOLD_MS - 5) })
    fireDuringLayout = true
    fireEvent.change(dispatchSelect, { target: { value: 'unreachable' } })
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(dispatchPosts).toHaveLength(0)

    // 2. Appeals render-to-effect race: hold on 'covered' for 895ms, switch to 'handling_stands' -> timer fires in layout phase
    fireEvent.pointerDown(appealBtn, { button: 0, pointerId: 1, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS - 5) })
    fireDuringLayout = true
    fireEvent.change(appealSelect, { target: { value: 'handling_stands' } })
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(appealPosts).toHaveLength(0)
  })

  it('[R4 P2-w3] never lets a stray mouse pointerLeave/pointerUp/pointerCancel abort an active keyboard Space hold in Dispatch or Appeals', async () => {
    const dispatchPosts: Array<{ url: string; body: unknown }> = []
    const appealPosts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/dispatch')) return json(manualLane())
      if (url.includes('/manual-fallback') && init?.method === 'POST') {
        dispatchPosts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ ok: true })
      }
      if (url.includes('/answer') && init?.method === 'POST') {
        appealPosts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    const { container } = render(
      <MemoryHost>
        <Dispatch seat={SEAT} />
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )

    const dispatchSelect = await screen.findByLabelText('Outcome of manual path') as HTMLSelectElement
    fireEvent.change(dispatchSelect, { target: { value: 'unreachable' } })
    const dispatchBtn = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
      .find((el) => el.textContent?.includes('Hold to record manual path'))!

    const appealRow = await screen.findByRole('article')
    fireEvent.change(within(appealRow).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(appealRow).getByLabelText(/Why this answer/i), { target: { value: 'Space hold test.' } })
    const appealBtn = within(appealRow).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers({ now: NOW })

    // Dispatch: start Space hold, stray mouse leaves/ups/cancels mid-hold -> hold MUST still commit
    fireEvent.keyDown(dispatchBtn, { key: ' ' })
    expect(dispatchBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    fireEvent.pointerLeave(dispatchBtn, { pointerId: 1, pointerType: 'mouse', isPrimary: true })
    fireEvent.pointerUp(dispatchBtn, { pointerId: 1, pointerType: 'mouse', isPrimary: true })
    fireEvent.pointerCancel(dispatchBtn, { pointerId: 1, pointerType: 'mouse', isPrimary: true })
    expect(dispatchBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(DISPATCH_HOLD_MS - 300) })
    expect(dispatchPosts).toHaveLength(1)

    // Appeals: start Space hold, stray mouse leaves/ups/cancels mid-hold -> hold MUST still commit
    fireEvent.keyDown(appealBtn, { key: ' ' })
    expect(appealBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    fireEvent.pointerLeave(appealBtn, { pointerId: 1, pointerType: 'mouse', isPrimary: true })
    fireEvent.pointerUp(appealBtn, { pointerId: 1, pointerType: 'mouse', isPrimary: true })
    fireEvent.pointerCancel(appealBtn, { pointerId: 1, pointerType: 'mouse', isPrimary: true })
    expect(appealBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS - 300) })
    expect(appealPosts).toHaveLength(1)
  })

  it('[R4 P2-w4] arms 450ms cancel drain in Dispatch when an active hold is interrupted by mid-hold draftKey change', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json(manualLane({
      assignments: [{
        assignment_id: ASSIGNMENT_1,
        card_id: CARD_1,
        assignee_ref: 'facilities-day',
        assigned_at: '2026-12-20T17:00:00.000Z',
        ack_deadline: '2026-12-20T17:30:00.000Z',
      }],
    })))

    const { container } = render(
      <MemoryHost>
        <Dispatch seat={SEAT} />
      </MemoryHost>,
    )
    const behalfInput = await screen.findByLabelText(/Why you are closing this for/i) as HTMLInputElement
    fireEvent.change(behalfInput, { target: { value: 'Initial reason.' } })
    const behalfBtn = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
      .find((el) => el.textContent?.includes('Hold to close on their behalf'))!

    vi.useFakeTimers({ now: NOW })
    fireEvent.pointerDown(behalfBtn, { button: 0 })
    expect(behalfBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })

    // Mid-hold draftKey mutation interrupts the active hold -> MUST arm 450ms cancel drain
    fireEvent.change(behalfInput, { target: { value: 'Changed mid-hold.' } })
    expect(behalfBtn.classList.contains('holding')).toBe(false)

    // Within 450ms: immediate pointerDown or Space MUST be blocked by cancel drain
    await act(async () => { await vi.advanceTimersByTimeAsync(200) })
    fireEvent.pointerDown(behalfBtn, { button: 0 })
    expect(behalfBtn.classList.contains('holding')).toBe(false)
    fireEvent.keyDown(behalfBtn, { key: ' ' })
    expect(behalfBtn.classList.contains('holding')).toBe(false)

    // After 450ms: fresh hold starts cleanly
    await act(async () => { await vi.advanceTimersByTimeAsync(250) })
    fireEvent.pointerDown(behalfBtn, { button: 0 })
    expect(behalfBtn.classList.contains('holding')).toBe(true)
  })

  it('[R4 P2-w5] closes Appeals .confirmstep once sending settles false if draftKey changed to another valid value while sending === true', async () => {
    const pendingPost = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return pendingPost.promise
      return Promise.resolve(json({ appeals: [anchoredAppeal()] }))
    })

    let mutateSharedReason!: () => void
    function DraftMutator() {
      const [, setReason] = useDraft(`appeal:answer:reason:${APPEAL_1}`)
      mutateSharedReason = () => setReason('Mutated valid reason while sending.')
      return null
    }
    function SharedHost() {
      const memory = useSeatMemory('t-1|op-1|dean-rivera')
      return (
        <main className="console">
          <Drafts.Provider value={memory}>
            <DraftMutator />
            <div data-testid="mount-a"><Appeals seat={SEAT} now={() => NOW.getTime()} /></div>
            <div data-testid="mount-b"><Appeals seat={SEAT} now={() => NOW.getTime()} /></div>
          </Drafts.Provider>
        </main>
      )
    }

    render(<SharedHost />)
    const mountA = screen.getByTestId('mount-a')
    const mountB = screen.getByTestId('mount-b')
    const rowA = await within(mountA).findByRole('article')
    const rowB = await within(mountB).findByRole('article')

    fireEvent.change(within(rowA).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(rowA).getByLabelText(/Why this answer/i), { target: { value: 'Original valid reason.' } })

    // Open .confirmstep on Mount A
    fireEvent.click(within(rowA).getByRole('button', { name: /Hold to record this answer/ }))
    expect(within(rowA).queryByRole('group', { name: /Confirm:/ })).not.toBeNull()

    // Start POST from Mount B via 900ms hold (shared sending === true while Mount A's .confirmstep stays open)
    vi.useFakeTimers({ now: NOW })
    const holdBtnB = within(rowB).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement
    fireEvent.pointerDown(holdBtnB, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
    expect(holdBtnB.disabled).toBe(true)

    // Mutate draftKey to ANOTHER valid value while sending === true (ready stays true!)
    act(() => { mutateSharedReason() })
    expect(within(rowA).queryByRole('group', { name: /Confirm:/ })).not.toBeNull()

    // POST settles 503 -> sending flips false; Mount A's stale .confirmstep MUST close!
    await act(async () => {
      pendingPost.resolve(json({ detail: 'Card busy.' }, 503))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(within(rowA).queryByRole('group', { name: /Confirm:/ })).toBeNull()
  })

  it('[R4 UI-A] blocks same-spot double-tap across focus-scroll and 4px touch-fuzz near Confirm while preserving deliberate re-aim, keyboard Enter, and bare zero-coord AT clicks', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'handling_stands', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    const outcomeSelect = within(row).getByRole('combobox') as HTMLSelectElement
    const reasonInput = within(row).getByLabelText(/Why this answer/i) as HTMLInputElement
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

    vi.useFakeTimers({ now: NOW })
    fireEvent.change(outcomeSelect, { target: { value: 'record_expired' } })
    fireEvent.change(reasonInput, { target: { value: 'Fictional reason.' } })
    fireEvent.change(outcomeSelect, { target: { value: 'handling_stands' } })
    await act(async () => { await vi.advanceTimersByTimeAsync(589) })

    // Short 77ms tap at (215, 739) opens .confirmstep -> focus-scroll shifts Confirm under (215, 739)
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 739 })
    await act(async () => { await vi.advanceTimersByTimeAsync(77) })
    fireEvent.pointerUp(holdBtn, { pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 739 })
    fireEvent.click(holdBtn, { clientX: 215, clientY: 739 })

    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    // Simulate focus-scroll shifting viewport right after .confirmstep mounts
    act(() => { window.dispatchEvent(new Event('scroll')) })

    // 1. Tap 2 at exact same point (215, 739) 181ms later MUST NOT submit AND must preventDefault pointerdown!
    await act(async () => { await vi.advanceTimersByTimeAsync(181) })
    const pd1 = new MouseEvent('pointerdown', { bubbles: true, cancelable: true, button: 0, clientX: 215, clientY: 739 })
    act(() => { confirmBtn.dispatchEvent(pd1) })
    expect(pd1.defaultPrevented).toBe(true)
    fireEvent.click(confirmBtn, { clientX: 215, clientY: 739 })
    expect(posts).toHaveLength(0)

    // 2. Close & re-open at (215, 739), wait 600ms (>450ms settle!) without moving pointer,
    //    then tap (215, 730) (9px away — Chromium 4px touch-fuzzing onto Confirm) -> STILL blocked by 24px radius!
    fireEvent.click(within(step).getByRole('button', { name: 'Cancel' }))
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 739 })
    await act(async () => { await vi.advanceTimersByTimeAsync(50) })
    fireEvent.pointerUp(holdBtn, { pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 739 })
    fireEvent.click(holdBtn, { clientX: 215, clientY: 739 })
    const step2 = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn2 = within(step2).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })

    const pdFuzz = new MouseEvent('pointerdown', { bubbles: true, cancelable: true, button: 0, clientX: 215, clientY: 730 })
    act(() => { confirmBtn2.dispatchEvent(pdFuzz) })
    expect(pdFuzz.defaultPrevented).toBe(true)
    fireEvent.click(confirmBtn2, { clientX: 215, clientY: 730 })
    expect(posts).toHaveLength(0)

    // 3. Resize reflow while Cancel is focused arms reflowStaleAimRef -> even after 450ms,
    //    a stale tap at (260, 750) without pointermove > 8px is blocked; moving > 8px then clicking submits!
    const cancelBtn2 = within(step2).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement
    cancelBtn2.focus()
    act(() => { window.dispatchEvent(new Event('resize')) })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    const pdReflow = new MouseEvent('pointerdown', { bubbles: true, cancelable: true, button: 0, clientX: 260, clientY: 750 })
    act(() => { confirmBtn2.dispatchEvent(pdReflow) })
    expect(pdReflow.defaultPrevented).toBe(true)
    fireEvent.click(confirmBtn2, { clientX: 260, clientY: 750 })
    expect(posts).toHaveLength(0)

    // Deliberately move mouse >8px after the blocked stale tap + wait 450ms settle -> deliberate tap now submits cleanly!
    await act(async () => { await vi.advanceTimersByTimeAsync(450) })
    act(() => {
      const mv1 = new MouseEvent('pointermove', { bubbles: true, clientX: 240, clientY: 750 })
      Object.defineProperty(mv1, 'pointerType', { value: 'mouse' })
      Object.defineProperty(mv1, 'isPrimary', { value: true })
      window.dispatchEvent(mv1)
      const mv2 = new MouseEvent('pointermove', { bubbles: true, clientX: 260, clientY: 750 })
      Object.defineProperty(mv2, 'pointerType', { value: 'mouse' })
      Object.defineProperty(mv2, 'isPrimary', { value: true })
      window.dispatchEvent(mv2)
    })
    fireEvent.pointerDown(confirmBtn2, { button: 0, pointerId: 3, pointerType: 'mouse', isPrimary: true, clientX: 260, clientY: 750 })
    fireEvent.click(confirmBtn2, { clientX: 260, clientY: 750 })
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(posts).toEqual([{
      url: `/api/console/appeals/${APPEAL_1}/answer`,
      body: { outcome: 'handling_stands', reason: 'Fictional reason.' },
    }])
  })

  it('[R4 UI-B] preserves keepPolicySlot across 409 listing refresh in Appeals and keepReachedSlot across refresh in Dispatch so the hold button never collapses 85px upward', async () => {
    let appealGetCount = 0
    let dispatchGetCount = 0
    let appealPostStatus = 409
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/api/console/appeals')) {
        appealGetCount += 1
        return json({ appeals: [anchoredAppeal()] })
      }
      if (url.includes('/answer') && init?.method === 'POST') {
        if (appealPostStatus === 409) {
          return json({ detail: 'Reopen the report before recording this outcome.' }, 409)
        }
        return json({ appeal_id: APPEAL_1, outcome: 'handling_stands', answered_by: SEAT.handle })
      }
      if (url.endsWith('/api/console/dispatch')) {
        dispatchGetCount += 1
        return json(manualLane({
          assignments: [{
            assignment_id: ASSIGNMENT_1,
            card_id: CARD_1,
            assignee_ref: 'facilities-day',
            assigned_at: '2026-12-20T17:00:00.000Z',
            ack_deadline: '2026-12-20T17:30:00.000Z',
          }],
        }))
      }
      if (url.includes('/acknowledge-on-behalf') && init?.method === 'POST') {
        return json({ ok: true })
      }
      throw new Error(`unexpected ${url}`)
    })

    const { container } = render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
        <Dispatch seat={SEAT} />
      </MemoryHost>,
    )

    // 1. Appeals: Record expired -> reason -> Report handling was right -> 409 + listing refresh
    const row = await screen.findByRole('article')
    vi.useFakeTimers({ now: NOW })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'record_expired' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Verified.' } })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'handling_stands' } })
    expect(within(row).getByLabelText(/Retention policy reference/i)).toBeTruthy()

    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
    // Flush 409 + follow-up GET /api/console/appeals refresh
    await act(async () => {
      for (let i = 0; i < 8; i++) await Promise.resolve()
    })
    expect(appealGetCount).toBeGreaterThanOrEqual(2)

    // After 409 listing refresh, Retention policy reference slot MUST STILL be mounted (disabled & cleared) — zero 85px upward collapse!
    const refreshedRow = screen.getByRole('article')
    const policyAfter409 = within(refreshedRow).queryByLabelText(/Retention policy reference/i) as HTMLInputElement | null
    expect(policyAfter409).not.toBeNull()
    expect(policyAfter409!.disabled).toBe(true)
    expect(policyAfter409!.value).toBe('')
    expect(refreshedRow.querySelector('p.refused[role="status"]')?.textContent).toContain('Reopen the report')

    // 2. Dispatch: Reached -> Unreachable -> sibling act triggers listing refresh -> Reached reference MUST STILL be mounted (disabled & cleared)!
    const manualSelect = screen.getByLabelText('Outcome of manual path') as HTMLSelectElement
    fireEvent.change(manualSelect, { target: { value: 'reached' } })
    fireEvent.change(manualSelect, { target: { value: 'unreachable' } })
    expect(screen.getByLabelText('Reached reference')).toBeTruthy()

    const behalfInput = screen.getByLabelText(/Why you are closing this for/i)
    fireEvent.change(behalfInput, { target: { value: 'Sibling close triggers dispatch refresh.' } })
    const behalfBtn = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
      .find((el) => el.textContent?.includes('Hold to close on their behalf'))!
    fireEvent.pointerDown(behalfBtn, { button: 0, pointerId: 2, isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(DISPATCH_HOLD_MS) })
    await act(async () => {
      for (let i = 0; i < 8; i++) await Promise.resolve()
    })
    expect(dispatchGetCount).toBeGreaterThanOrEqual(2)
    const reachedAfterRefresh = screen.queryByLabelText('Reached reference') as HTMLInputElement | null
    expect(reachedAfterRefresh).not.toBeNull()
    expect(reachedAfterRefresh!.disabled).toBe(true)
    expect(reachedAfterRefresh!.value).toBe('')

    // 3. Subsequent 200 OK accept on Appeals clears policySlotDraft cleanly
    appealPostStatus = 200
    const refreshedHold = within(refreshedRow).getByRole('button', { name: /Hold to record this answer/ })
    fireEvent.click(refreshedHold)
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await act(async () => {
      for (let i = 0; i < 8; i++) await Promise.resolve()
    })
    const postAcceptRow = screen.getByRole('article')
    expect(within(postAcceptRow).queryByLabelText(/Retention policy reference/i)).toBeNull()
  })

  it('[R5 P1-1a] clears confirmPointerBlockedRef and confirmPointerDownRef when a blocked Confirm press drags off and releases outside so later bare AT click submits', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Drag-off blocked check.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers({ now: NOW })
    fireEvent.click(holdBtn, { clientX: 215, clientY: 739 })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement

    // Blocked press during 450ms settle -> user drags off Confirm and releases on document.body (no click on Confirm!)
    await act(async () => { await vi.advanceTimersByTimeAsync(100) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 215, clientY: 739 })
    act(() => {
      const up = new MouseEvent('pointerup', { bubbles: true, button: 0, clientX: 10, clientY: 10 })
      Object.defineProperty(up, 'pointerId', { value: 1 })
      Object.defineProperty(up, 'pointerType', { value: 'mouse' })
      Object.defineProperty(up, 'isPrimary', { value: true })
      document.body.dispatchEvent(up)
    })

    // 10s later: deliberate bare zero-coord AT click on Confirm MUST NOT be swallowed!
    await act(async () => { await vi.advanceTimersByTimeAsync(10000) })
    fireEvent.click(confirmBtn)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(posts).toHaveLength(1)
  })

  it('[R5 P1-1b] clears confirmPointerDownRef when an unblocked Confirm press drags off and releases outside so resize + deliberate focus + bare AT click submits', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Drag-off unblocked check.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers({ now: NOW })
    fireEvent.click(holdBtn, { clientX: 215, clientY: 739 })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement

    // Wait past 450ms settle -> unblocked press on Confirm (far from openTapPoint) -> drags off and releases outside
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 300, clientY: 739 })
    act(() => {
      const up = new MouseEvent('pointerup', { bubbles: true, button: 0, clientX: 10, clientY: 10 })
      Object.defineProperty(up, 'pointerId', { value: 1 })
      Object.defineProperty(up, 'pointerType', { value: 'mouse' })
      Object.defineProperty(up, 'isPrimary', { value: true })
      document.body.dispatchEvent(up)
    })

    // Viewport resize arms reflowStaleAimRef; deliberate focus onto Confirm MUST clear reflowStaleAimRef (requires confirmPointerDownRef === false!)
    act(() => { window.dispatchEvent(new Event('resize')) })
    confirmBtn.focus()
    fireEvent.click(confirmBtn)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(posts).toHaveLength(1)
  })

  it('[R5 P1-2a] ignores secondary touch pointermove (>24px) so Finger 2 cannot disarm openTapPointRef for primary Finger 1', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Secondary move openTapPoint.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers({ now: NOW })
    fireEvent.click(holdBtn, { clientX: 215, clientY: 739 })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })

    // Secondary touch Finger 2 moves far away (>24px) -> MUST NOT clear openTapPointRef!
    act(() => {
      const mv = new MouseEvent('pointermove', { bubbles: true, clientX: 400, clientY: 100 })
      Object.defineProperty(mv, 'pointerId', { value: 2 })
      Object.defineProperty(mv, 'pointerType', { value: 'touch' })
      Object.defineProperty(mv, 'isPrimary', { value: false })
      window.dispatchEvent(mv)
    })

    // Primary Finger 1 tapping same spot (215, 739) MUST STILL be blocked!
    const pd = new MouseEvent('pointerdown', { bubbles: true, cancelable: true, button: 0, clientX: 215, clientY: 739 })
    Object.defineProperty(pd, 'pointerId', { value: 1 })
    Object.defineProperty(pd, 'pointerType', { value: 'touch' })
    Object.defineProperty(pd, 'isPrimary', { value: true })
    act(() => { confirmBtn.dispatchEvent(pd) })
    expect(pd.defaultPrevented).toBe(true)
    fireEvent.click(confirmBtn, { clientX: 215, clientY: 739 })
    expect(posts).toHaveLength(0)
  })

  it('[R5 P1-2b] ignores secondary touch pointermove (>8px) after resize so Finger 2 cannot disarm reflowStaleAimRef for primary Finger 1', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Secondary move reflow.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers({ now: NOW })
    fireEvent.click(holdBtn, { clientX: 215, clientY: 739 })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement

    // Resize arms reflowStaleAimRef
    act(() => { window.dispatchEvent(new Event('resize')) })
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })

    // Secondary touch Finger 2 moves >8px -> MUST NOT clear reflowStaleAimRef!
    act(() => {
      const mv = new MouseEvent('pointermove', { bubbles: true, clientX: 260, clientY: 700 })
      Object.defineProperty(mv, 'pointerId', { value: 2 })
      Object.defineProperty(mv, 'pointerType', { value: 'touch' })
      Object.defineProperty(mv, 'isPrimary', { value: false })
      window.dispatchEvent(mv)
    })

    // Primary Finger 1 tapping (300, 739) without primary re-aim MUST STILL be blocked by reflowStaleAimRef!
    const pd = new MouseEvent('pointerdown', { bubbles: true, cancelable: true, button: 0, clientX: 300, clientY: 739 })
    Object.defineProperty(pd, 'pointerId', { value: 1 })
    Object.defineProperty(pd, 'pointerType', { value: 'touch' })
    Object.defineProperty(pd, 'isPrimary', { value: true })
    act(() => { confirmBtn.dispatchEvent(pd) })
    expect(pd.defaultPrevented).toBe(true)
    fireEvent.click(confirmBtn, { clientX: 300, clientY: 739 })
    expect(posts).toHaveLength(0)
  })

  it('[R5 P1-2c] ignores secondary touch pointerCancel on Confirm while primary Finger 1 is blocked so Finger 1 trailing click stays blocked', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Secondary cancel Confirm.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers({ now: NOW })
    fireEvent.click(holdBtn, { clientX: 215, clientY: 739 })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })

    // Primary Finger 1 blocked on Confirm (same spot 215, 739 -> arms confirmPointerBlockedRef = true)
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 739 })

    // Secondary Finger 2 fires pointercancel on Confirm (and pointerup outside) -> MUST NOT wipe primary Finger 1's blocked state!
    fireEvent.pointerCancel(confirmBtn, { pointerId: 2, pointerType: 'touch', isPrimary: false })
    act(() => {
      const up2 = new MouseEvent('pointerup', { bubbles: true, button: 0, clientX: 10, clientY: 10 })
      Object.defineProperty(up2, 'pointerId', { value: 2 })
      Object.defineProperty(up2, 'pointerType', { value: 'touch' })
      Object.defineProperty(up2, 'isPrimary', { value: false })
      document.body.dispatchEvent(up2)
    })

    // Primary Finger 1's trailing click (even at zero-coord or after openTapPointRef was consumed) MUST STILL be blocked!
    fireEvent.click(confirmBtn)
    expect(posts).toHaveLength(0)
  })

  it('[R6 P1-1] handles window-targeted pointerup and mouseup without TypeError on Confirm drag-off and Order B release', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    let postAttempt = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        postAttempt += 1
        posts.push({ url, body: JSON.parse(String(init.body)) })
        if (postAttempt === 1) {
          return json({ detail: 'Slow refusal.' }, 503)
        }
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    const uncaught: unknown[] = []
    const onError = (ev: ErrorEvent) => {
      ev.preventDefault()
      uncaught.push(ev.error)
    }
    window.addEventListener('error', onError)
    try {
      render(
        <MemoryHost>
          <Appeals seat={SEAT} now={() => NOW.getTime()} />
        </MemoryHost>,
      )
      const row = await screen.findByRole('article')
      fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
      fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Window target check.' } })
      const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

      vi.useFakeTimers({ now: NOW })

      // 1. Order B: window-targeted pointerup (ev.target === window, not a Node) MUST NOT throw TypeError
      fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true })
      await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
      await act(async () => {
        for (let i = 0; i < 6; i++) await Promise.resolve()
      })
      expect(holdBtn.disabled).toBe(false)
      act(() => {
        const winUp = new Event('pointerup', { bubbles: false })
        Object.defineProperty(winUp, 'pointerId', { value: 1 })
        Object.defineProperty(winUp, 'isPrimary', { value: true })
        window.dispatchEvent(winUp)
      })
      expect(uncaught).toHaveLength(0)

      // 2. Confirm drag-off with window-targeted pointerup AND window-targeted mouseup:
      //    MUST NOT throw TypeError and MUST clear confirmPointerBlockedRef so bare AT click submits!
      fireEvent.click(holdBtn, { clientX: 215, clientY: 739 })
      const step = screen.getByRole('group', { name: /Confirm:/ })
      const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement

      fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 215, clientY: 739 })
      act(() => {
        const winUp = new MouseEvent('pointerup', { bubbles: false, button: 0, clientX: 5, clientY: 5 })
        Object.defineProperty(winUp, 'pointerId', { value: 1 })
        Object.defineProperty(winUp, 'pointerType', { value: 'mouse' })
        Object.defineProperty(winUp, 'isPrimary', { value: true })
        window.dispatchEvent(winUp)
      })
      expect(uncaught).toHaveLength(0)

      // Also exercise mouseDown -> window-targeted mouseup (no pointerId tracked)
      fireEvent.mouseDown(confirmBtn, { button: 0, clientX: 215, clientY: 739 })
      act(() => {
        window.dispatchEvent(new MouseEvent('mouseup', { bubbles: false, button: 0, clientX: 5, clientY: 5 }))
      })
      expect(uncaught).toHaveLength(0)

      await act(async () => { await vi.advanceTimersByTimeAsync(1000) })
      fireEvent.click(confirmBtn)
      await act(async () => {
        for (let i = 0; i < 6; i++) await Promise.resolve()
      })
      expect(posts).toHaveLength(2)
    } finally {
      window.removeEventListener('error', onError)
    }
  })

  it('[R6 P1-2] clears confirmPointerBlockedRef and confirmPointerDownRef on touch implicit-capture drag-off (ev.target === confirmBtn, coords 200px outside rect)', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Touch capture drag-off.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    vi.useFakeTimers({ now: NOW })
    fireEvent.click(holdBtn, { clientX: 215, clientY: 739 })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement

    vi.spyOn(confirmBtn, 'getBoundingClientRect').mockReturnValue({
      x: 160,
      y: 734,
      left: 160,
      top: 734,
      right: 360,
      bottom: 778,
      width: 200,
      height: 44,
      toJSON: () => ({}),
    } as DOMRect)

    // Blocked touch press on Confirm during 450ms settle -> finger drags 200px upward off Confirm
    // Real touchscreen implicit pointer capture still delivers pointerup with ev.target === confirmBtn!
    await act(async () => { await vi.advanceTimersByTimeAsync(100) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 750 })
    act(() => {
      const up = new MouseEvent('pointerup', { bubbles: true, button: 0, clientX: 215, clientY: 520 })
      Object.defineProperty(up, 'pointerId', { value: 1 })
      Object.defineProperty(up, 'pointerType', { value: 'touch' })
      Object.defineProperty(up, 'isPrimary', { value: true })
      confirmBtn.dispatchEvent(up)
    })

    // 10s later: deliberate bare zero-coord AT click MUST NOT be swallowed!
    await act(async () => { await vi.advanceTimersByTimeAsync(10000) })
    fireEvent.click(confirmBtn)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(posts).toHaveLength(1)
  })

  it('[R7 Finding-1] blocks touch hold on displaced old-reason center (235, 635) and 4.58px touch-fuzz point (235, 679) after 409 scroll, while allowing valid tap away from old reason or keyboard hold', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    let postStatus = 409
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/api/console/appeals')) {
        return json({ appeals: [anchoredAppeal()] })
      }
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        if (postStatus === 409) {
          return json({ detail: 'Reopen report first.' }, 409)
        }
        return json({ appeal_id: APPEAL_1, outcome: 'handling_stands', answered_by: SEAT.handle })
      }
      throw new Error(`unexpected ${url}`)
    })

    const origScrollY = Object.getOwnPropertyDescriptor(window, 'scrollY')
    let curScrollY = 3331
    Object.defineProperty(window, 'scrollY', { configurable: true, get: () => curScrollY })

    try {
      render(
        <MemoryHost>
          <Appeals seat={SEAT} now={() => NOW.getTime()} />
        </MemoryHost>,
      )
      const row = await screen.findByRole('article')
      vi.useFakeTimers({ now: NOW })

      const outcomeSelect = within(row).getByRole('combobox') as HTMLSelectElement
      const reasonInput = within(row).getByLabelText(/Why this answer/i) as HTMLInputElement
      fireEvent.change(outcomeSelect, { target: { value: 'record_expired' } })
      fireEvent.change(reasonInput, { target: { value: 'Fictional reason.' } })
      fireEvent.change(outcomeSelect, { target: { value: 'handling_stands' } })

      // 920x760 geometry before 409: reason at y 612.83..656.42 (center 235, 635), Hold at y 683.58..745.27
      vi.spyOn(reasonInput, 'getBoundingClientRect').mockReturnValue({
        x: 120, y: 612.83, left: 120, top: 612.83, right: 350, bottom: 656.42, width: 230, height: 43.59, toJSON: () => ({}),
      } as DOMRect)

      await act(async () => { await vi.advanceTimersByTimeAsync(500) })
      const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement
      fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 714 })
      await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
      // Lift while pending -> 409 settles ~570ms later and scrolls 3331 -> 3381
      fireEvent.pointerUp(holdBtn, { pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 714 })
      curScrollY = 3381
      await act(async () => {
        for (let i = 0; i < 8; i++) await Promise.resolve()
      })
      expect(posts).toHaveLength(1)

      const refreshedRow = screen.getByRole('article')
      const refreshedHold = within(refreshedRow).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement
      vi.spyOn(refreshedHold, 'getBoundingClientRect').mockReturnValue({
        x: 120, y: 633.58, left: 120, top: 633.58, right: 310, bottom: 695.27, width: 190, height: 61.69, toJSON: () => ({}),
      } as DOMRect)

      // 1. After settling (600ms), holding the old reason center (235, 635) MUST be blocked (no second POST)!
      await act(async () => { await vi.advanceTimersByTimeAsync(600) })
      fireEvent.pointerDown(refreshedHold, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 235, clientY: 635 })
      expect(refreshedHold.classList.contains('holding')).toBe(false)
      await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
      expect(posts).toHaveLength(1)

      // 2. Even a second attempt after another 600ms at the touch-fuzz edge (235, 665 — within +12px of old reason bottom 656.42) MUST STAY blocked!
      await act(async () => { await vi.advanceTimersByTimeAsync(600) })
      fireEvent.pointerDown(refreshedHold, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 235, clientY: 665 })
      expect(refreshedHold.classList.contains('holding')).toBe(false)
      await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
      expect(posts).toHaveLength(1)

      // 3. Valid fresh touch hold away from the padded old reason rect (y=685 > 656.42 + 12 = 668.42) MUST succeed!
      postStatus = 200
      fireEvent.pointerDown(refreshedHold, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 685 })
      expect(refreshedHold.classList.contains('holding')).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
      await act(async () => {
        for (let i = 0; i < 8; i++) await Promise.resolve()
      })
      expect(posts).toHaveLength(2)
    } finally {
      if (origScrollY) Object.defineProperty(window, 'scrollY', origScrollY)
      else delete (window as unknown as Record<string, unknown>).scrollY
    }
  })

  it('[R7 Finding-2] blocks 3 stationary taps at (215, 739) spaced 570ms and 574ms apart (never inferring re-selection from waiting or discarded touch) while deliberate tap >24px away submits', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'handling_stands', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    vi.useFakeTimers({ now: NOW })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'record_expired' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Three stationary taps.' } })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'handling_stands' } })
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    // Tap #1 at (215, 739) opens review
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 739 })
    fireEvent.pointerUp(holdBtn, { pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 739 })
    fireEvent.click(holdBtn, { clientX: 215, clientY: 739 })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement

    // Tap #2 at (215, 739) 570ms later -> suppressed!
    await act(async () => { await vi.advanceTimersByTimeAsync(570) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 739 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 739 })
    fireEvent.click(confirmBtn, { clientX: 215, clientY: 739 })
    expect(posts).toHaveLength(0)

    // Tap #3 at (215, 739) 574ms later -> MUST STILL be suppressed (NOT submit on tap #3)!
    await act(async () => { await vi.advanceTimersByTimeAsync(574) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 739 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 739 })
    fireEvent.click(confirmBtn, { clientX: 215, clientY: 739 })
    expect(posts).toHaveLength(0)

    // Deliberate tap >24px away at (260, 750) after 450ms settle -> submits cleanly!
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 260, clientY: 750 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 260, clientY: 750 })
    fireEvent.click(confirmBtn, { clientX: 260, clientY: 750 })
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(posts).toHaveLength(1)
  })

  it('[R7 Reflow-Cancel] preserves full pre-resize Cancel rect (+12px pad) and unknown pointer origin across 1px travel and repeated clicks inside former Cancel', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    vi.useFakeTimers({ now: NOW })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Cancel reflow check.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    // Open confirmstep via keyboard Enter (unknown pointer origin!)
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    const cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement

    // Pre-resize Cancel rect: x 309..401, y 650..694 -> resize moves Cancel out of that rect
    let cancelRect: DOMRect = {
      x: 309, y: 650, left: 309, top: 650, right: 401, bottom: 694, width: 92, height: 44, toJSON: () => ({}),
    } as DOMRect
    vi.spyOn(cancelBtn, 'getBoundingClientRect').mockImplementation(() => cancelRect)
    cancelBtn.focus()

    // Resize triggers reflow while pointer origin is unknown
    cancelRect = {
      x: 160, y: 720, left: 160, top: 720, right: 252, bottom: 764, width: 92, height: 44, toJSON: () => ({}),
    } as DOMRect
    act(() => { window.dispatchEvent(new Event('resize')) })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })

    // 1px mouse travel inside former Cancel (375, 670) -> (375, 671) MUST anchor and stay blocked!
    act(() => {
      const mv1 = new MouseEvent('pointermove', { bubbles: true, clientX: 375, clientY: 670 })
      Object.defineProperty(mv1, 'pointerType', { value: 'mouse' })
      Object.defineProperty(mv1, 'isPrimary', { value: true })
      window.dispatchEvent(mv1)
      const mv2 = new MouseEvent('pointermove', { bubbles: true, clientX: 375, clientY: 671 })
      Object.defineProperty(mv2, 'pointerType', { value: 'mouse' })
      Object.defineProperty(mv2, 'isPrimary', { value: true })
      window.dispatchEvent(mv2)
    })

    // Repeated clicks inside former Cancel (even 600ms apart!) MUST ALL stay blocked!
    for (let attempt = 0; attempt < 2; attempt++) {
      fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 10 + attempt, pointerType: 'mouse', isPrimary: true, clientX: 375, clientY: 671 })
      fireEvent.pointerUp(confirmBtn, { pointerId: 10 + attempt, pointerType: 'mouse', isPrimary: true, clientX: 375, clientY: 671 })
      fireEvent.click(confirmBtn, { clientX: 375, clientY: 671 })
      expect(posts).toHaveLength(0)
      await act(async () => { await vi.advanceTimersByTimeAsync(600) })
    }

    // Moving >8px AND exiting Cancel+12px (to x=220, y=670) unlocks deliberate click!
    act(() => {
      const mvOut = new MouseEvent('pointermove', { bubbles: true, clientX: 220, clientY: 670 })
      Object.defineProperty(mvOut, 'pointerType', { value: 'mouse' })
      Object.defineProperty(mvOut, 'isPrimary', { value: true })
      window.dispatchEvent(mvOut)
    })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 12, pointerType: 'mouse', isPrimary: true, clientX: 220, clientY: 670 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 12, pointerType: 'mouse', isPrimary: true, clientX: 220, clientY: 670 })
    fireEvent.click(confirmBtn, { clientX: 220, clientY: 670 })
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(posts).toHaveLength(1)
  })

  it('[R7 WebKit-Touch-Context] handles WebKit 100ms compat mousedown, 460ms hesitant touch onFocus, and Confirm contextmenu + bare AT click cleanly', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    vi.useFakeTimers({ now: NOW })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'WebKit compat check.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    fireEvent.click(holdBtn, { clientX: 215, clientY: 739 })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement

    // 1. WebKit 100ms compat mousedown gap: blocked pointerdown at 400ms, pointerup at 410ms, delayed compat mousedown at 500ms, click at 505ms -> blocked!
    await act(async () => { await vi.advanceTimersByTimeAsync(400) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 739 })
    await act(async () => { await vi.advanceTimersByTimeAsync(10) })
    fireEvent.pointerUp(confirmBtn, { pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 739 })
    await act(async () => { await vi.advanceTimersByTimeAsync(90) })
    const md = new MouseEvent('mousedown', { bubbles: true, cancelable: true, button: 0, clientX: 215, clientY: 739 })
    act(() => { confirmBtn.dispatchEvent(md) })
    expect(md.defaultPrevented).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(5) })
    fireEvent.click(confirmBtn, { clientX: 215, clientY: 739 })
    expect(posts).toHaveLength(0)

    // 2. 460ms hesitant touch onFocus: blocked pointerdown held 460ms while focus fires on Confirm -> MUST NOT wipe openTapPointRef!
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 739 })
    await act(async () => { await vi.advanceTimersByTimeAsync(460) })
    confirmBtn.focus()
    fireEvent.pointerUp(confirmBtn, { pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 739 })
    fireEvent.click(confirmBtn, { clientX: 215, clientY: 739 })
    expect(posts).toHaveLength(0)
    // Even 600ms later, same spot (215, 739) MUST STILL be blocked because 460ms touch focus did NOT clear openTapPointRef!
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 739 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 739 })
    fireEvent.click(confirmBtn, { clientX: 215, clientY: 739 })
    expect(posts).toHaveLength(0)

    // 3. Confirm contextmenu clears blocked pointer state so subsequent bare zero-coord AT click submits cleanly!
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 4, pointerType: 'mouse', isPrimary: true, clientX: 215, clientY: 739 })
    fireEvent.contextMenu(confirmBtn)
    fireEvent.click(confirmBtn)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(posts).toHaveLength(1)
  })

  it('[R7 SK-1] aborts active 900ms pointer and Space holds on off-button window pointerup, window blur, document hidden, and 200px touch drag-off in BOTH Dispatch and Appeals', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push(url)
        return json({ ok: true })
      }
      if (url.endsWith('/dispatch')) return json(manualLane())
      return json({ appeals: [anchoredAppeal()] })
    })

    const { container } = render(
      <MemoryHost>
        <Dispatch seat={SEAT} />
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )

    const dispatchSelect = await screen.findByLabelText('Outcome of manual path') as HTMLSelectElement
    fireEvent.change(dispatchSelect, { target: { value: 'unreachable' } })
    const dispatchBtn = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
      .find((el) => el.textContent?.includes('Hold to record manual path'))!

    const appealRow = await screen.findByRole('article')
    fireEvent.change(within(appealRow).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(appealRow).getByLabelText(/Why this answer/i), { target: { value: 'Window abort checks.' } })
    const appealBtn = within(appealRow).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

    for (const btn of [dispatchBtn, appealBtn]) {
      vi.spyOn(btn, 'getBoundingClientRect').mockReturnValue({
        x: 120, y: 680, left: 120, top: 680, right: 320, bottom: 740, width: 200, height: 60, toJSON: () => ({}),
      } as DOMRect)
    }

    vi.useFakeTimers({ now: NOW })

    for (const btn of [dispatchBtn, appealBtn]) {
      // 1a. Off-button window pointerup aborts active 900ms hold
      fireEvent.pointerDown(btn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 200, clientY: 700 })
      expect(btn.classList.contains('holding')).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(300) })
      act(() => {
        const up = new MouseEvent('pointerup', { bubbles: true, button: 0, clientX: 10, clientY: 10 })
        Object.defineProperty(up, 'pointerId', { value: 1 })
        Object.defineProperty(up, 'pointerType', { value: 'mouse' })
        Object.defineProperty(up, 'isPrimary', { value: true })
        document.body.dispatchEvent(up)
      })
      expect(btn.classList.contains('holding')).toBe(false)
      await act(async () => { await vi.advanceTimersByTimeAsync(1000) })
      expect(posts).toHaveLength(0)

      // 1b. Unfocused window blur + hidden document visibilitychange abort active pointer & Space holds
      fireEvent.pointerDown(btn, { button: 0, pointerId: 2, pointerType: 'mouse', isPrimary: true, clientX: 200, clientY: 700 })
      expect(btn.classList.contains('holding')).toBe(true)
      act(() => { window.dispatchEvent(new Event('blur')) })
      expect(btn.classList.contains('holding')).toBe(false)
      await act(async () => { await vi.advanceTimersByTimeAsync(1000) })
      expect(posts).toHaveLength(0)

      fireEvent.keyDown(btn, { key: ' ' })
      expect(btn.classList.contains('holding')).toBe(true)
      Object.defineProperty(document, 'hidden', { configurable: true, value: true })
      try {
        act(() => { document.dispatchEvent(new Event('visibilitychange')) })
      } finally {
        Object.defineProperty(document, 'hidden', { configurable: true, value: false })
      }
      expect(btn.classList.contains('holding')).toBe(false)
      await act(async () => { await vi.advanceTimersByTimeAsync(1000) })
      expect(posts).toHaveLength(0)

      // 1c. 200px touchscreen drag-off (implicit capture: NO pointerleave, pointermove still targets btn at y=480) aborts hold!
      fireEvent.pointerDown(btn, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 700 })
      expect(btn.classList.contains('holding')).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(300) })
      act(() => {
        const mv = new MouseEvent('pointermove', { bubbles: true, clientX: 200, clientY: 480 })
        Object.defineProperty(mv, 'pointerId', { value: 3 })
        Object.defineProperty(mv, 'pointerType', { value: 'touch' })
        Object.defineProperty(mv, 'isPrimary', { value: true })
        btn.dispatchEvent(mv)
      })
      expect(btn.classList.contains('holding')).toBe(false)
      await act(async () => { await vi.advanceTimersByTimeAsync(1000) })
      expect(posts).toHaveLength(0)
    }
  })

  it('[R7 SK-2] keeps 4px edge touch-fuzz tap on Confirm blocked across pointerdown -> pointerup -> focus -> click without clearing openTapPointRef', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    vi.useFakeTimers({ now: NOW })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Edge fuzz check.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    fireEvent.click(holdBtn, { clientX: 215, clientY: 739 })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    vi.spyOn(confirmBtn, 'getBoundingClientRect').mockReturnValue({
      x: 160, y: 734, left: 160, top: 734, right: 360, bottom: 778, width: 200, height: 44, toJSON: () => ({}),
    } as DOMRect)

    // Wait >450ms settle, then 4px above Confirm top (y=730 vs top=734, within 24px of 739 AND within 12px touch fuzz!)
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 730 })
    act(() => {
      const up = new MouseEvent('pointerup', { bubbles: true, button: 0, clientX: 215, clientY: 730 })
      Object.defineProperty(up, 'pointerId', { value: 1 })
      Object.defineProperty(up, 'pointerType', { value: 'touch' })
      Object.defineProperty(up, 'isPrimary', { value: true })
      confirmBtn.dispatchEvent(up)
    })
    // If pointerup falsely treated y=730 as "outside", confirmBtn.focus() here would clear confirmReadyAtRef & openTapPointRef!
    confirmBtn.focus()
    fireEvent.click(confirmBtn, { clientX: 215, clientY: 730 })
    expect(posts).toHaveLength(0)

    // Repeat 600ms later at (215, 730): MUST STILL be blocked because openTapPointRef was preserved!
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 730 })
    fireEvent.click(confirmBtn, { clientX: 215, clientY: 730 })
    expect(posts).toHaveLength(0)
  })

  it('[R7 SK-3] never permanently wedges Confirm on Ctrl+Click, inside-Confirm pointerup with no click, or sending disabling Confirm mid-press', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    let postNum = 0
    const firstPost = deferred<Response>()
    const thirdPost = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        postNum += 1
        posts.push({ url, body: JSON.parse(String(init.body)) })
        if (postNum === 1) return firstPost.promise
        if (postNum === 2) return Promise.resolve(json({ detail: 'Busy 2.' }, 503))
        if (postNum === 3) return thirdPost.promise
        return Promise.resolve(json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle }))
      }
      return Promise.resolve(json({ appeals: [anchoredAppeal()] }))
    })

    function SharedHost() {
      const memory = useSeatMemory('t-1|op-1|dean-rivera')
      return (
        <main className="console">
          <Drafts.Provider value={memory}>
            <div data-testid="mount-a"><Appeals seat={SEAT} now={() => NOW.getTime()} /></div>
            <div data-testid="mount-b"><Appeals seat={SEAT} now={() => NOW.getTime()} /></div>
          </Drafts.Provider>
        </main>
      )
    }

    render(<SharedHost />)
    const rowA = await within(screen.getByTestId('mount-a')).findByRole('article')
    const rowB = await within(screen.getByTestId('mount-b')).findByRole('article')
    vi.useFakeTimers({ now: NOW })
    fireEvent.change(within(rowA).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(rowA).getByLabelText(/Why this answer/i), { target: { value: 'Wedge checks.' } })

    const holdA = within(rowA).getByRole('button', { name: /Hold to record this answer/ })
    fireEvent.click(holdA, { clientX: 215, clientY: 739 })
    const stepA = within(rowA).getByRole('group', { name: /Confirm:/ })
    const confirmA = within(stepA).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement

    // 2a. macOS Ctrl+Click on Confirm during 450ms settle (no click follows) -> MUST NOT wedge Confirm!
    fireEvent.pointerDown(confirmA, { button: 0, ctrlKey: true, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 215, clientY: 739 })
    fireEvent.mouseDown(confirmA, { button: 0, ctrlKey: true, clientX: 215, clientY: 739 })
    fireEvent.click(confirmA)
    await act(async () => {
      firstPost.resolve(json({ detail: 'Busy 1.' }, 503))
      for (let i = 0; i < 6; i++) await Promise.resolve()
    })
    expect(posts).toHaveLength(1)

    // 2b. Inside-Confirm blocked pointerup with NO follow-up click -> expires after 450ms TTL (never wedged 10s later!)
    fireEvent.click(holdA, { clientX: 215, clientY: 739 })
    const stepA2 = within(rowA).getByRole('group', { name: /Confirm:/ })
    const confirmA2 = within(stepA2).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    fireEvent.pointerDown(confirmA2, { button: 0, pointerId: 2, pointerType: 'mouse', isPrimary: true, clientX: 215, clientY: 739 })
    act(() => {
      const up = new MouseEvent('pointerup', { bubbles: true, button: 0, clientX: 215, clientY: 739 })
      Object.defineProperty(up, 'pointerId', { value: 2 })
      Object.defineProperty(up, 'pointerType', { value: 'mouse' })
      Object.defineProperty(up, 'isPrimary', { value: true })
      confirmA2.dispatchEvent(up)
    })
    await act(async () => { await vi.advanceTimersByTimeAsync(10000) })
    fireEvent.click(confirmA2)
    await act(async () => {
      for (let i = 0; i < 6; i++) await Promise.resolve()
    })
    expect(posts).toHaveLength(2)

    // 2c. Blocked press on Confirm during 450ms settle -> Mount B starts POST (disabling Confirm mid-press without pointerup/click) -> after settle, bare AT click works!
    fireEvent.click(holdA, { clientX: 215, clientY: 739 })
    const stepA3 = within(rowA).getByRole('group', { name: /Confirm:/ })
    const confirmA3 = within(stepA3).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    fireEvent.pointerDown(confirmA3, { button: 0, pointerId: 3, pointerType: 'mouse', isPrimary: true, clientX: 215, clientY: 739 })
    const holdB = within(rowB).getByRole('button', { name: /Hold to record this answer/ })
    fireEvent.pointerDown(holdB, { button: 0, pointerId: 4, pointerType: 'mouse', isPrimary: true })
    await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
    expect(confirmA3.disabled).toBe(true)
    await act(async () => {
      thirdPost.resolve(json({ detail: 'Busy 3.' }, 503))
      for (let i = 0; i < 6; i++) await Promise.resolve()
    })
    expect(confirmA3.disabled).toBe(false)
    fireEvent.click(confirmA3)
    await act(async () => {
      for (let i = 0; i < 6; i++) await Promise.resolve()
    })
    expect(posts).toHaveLength(4)
  })

  it('[R7 SK-4] aborts active Space hold when Enter opens .confirmstep so the hold never commits alongside an orphaned confirmstep', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ detail: 'Busy.' }, 503)
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    vi.useFakeTimers({ now: NOW })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Space plus Enter check.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    // Press Space (starts 900ms hold), then immediately press Enter (opens .confirmstep) before 900ms!
    fireEvent.keyDown(holdBtn, { key: ' ' })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).not.toBeNull()

    // Advancing past 900ms MUST NOT fire the old Space hold POST!
    await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS + 100) })
    expect(posts).toHaveLength(0)
  })

  it('[R8 P1-1a] retains pre-resize Cancel Rect A across multi-event resize bursts (window.resize + visualViewport.resize / ResizeObserver) for both touch and 15px mouse travel inside Rect A', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    const vvListeners = new Map<string, Set<EventListener>>()
    const fakeVV = {
      addEventListener: (type: string, fn: EventListener) => {
        if (!vvListeners.has(type)) vvListeners.set(type, new Set())
        vvListeners.get(type)!.add(fn)
      },
      removeEventListener: (type: string, fn: EventListener) => {
        vvListeners.get(type)?.delete(fn)
      },
      dispatch: (type: string) => {
        for (const fn of vvListeners.get(type) || []) fn(new Event(type))
      },
    }
    const origVV = Object.getOwnPropertyDescriptor(window, 'visualViewport')
    Object.defineProperty(window, 'visualViewport', { configurable: true, value: fakeVV })

    try {
      render(
        <MemoryHost>
          <Appeals seat={SEAT} now={() => NOW.getTime()} />
        </MemoryHost>,
      )
      const row = await screen.findByRole('article')
      vi.useFakeTimers({ now: NOW })
      fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
      fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Multi-event resize.' } })
      const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

      fireEvent.keyDown(holdBtn, { key: 'Enter' })
      const step = screen.getByRole('group', { name: /Confirm:/ })
      const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
      const cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement

      // Pre-resize Cancel Rect A: x 309..401, y 650..694
      let cancelRect: DOMRect = {
        x: 309, y: 650, left: 309, top: 650, right: 401, bottom: 694, width: 92, height: 44, toJSON: () => ({}),
      } as DOMRect
      vi.spyOn(cancelBtn, 'getBoundingClientRect').mockImplementation(() => cancelRect)
      cancelBtn.focus()

      // Resize moves Cancel to Rect B: x 160..252, y 734..778, firing BOTH window.resize AND visualViewport.resize!
      cancelRect = {
        x: 160, y: 734, left: 160, top: 734, right: 252, bottom: 778, width: 92, height: 44, toJSON: () => ({}),
      } as DOMRect
      act(() => {
        window.dispatchEvent(new Event('resize'))
        fakeVV.dispatch('resize')
      })
      await act(async () => { await vi.advanceTimersByTimeAsync(600) })

      // 1. Touch tap inside pre-resize Cancel Rect A (350, 670) MUST STILL be blocked!
      fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 670 })
      fireEvent.pointerUp(confirmBtn, { pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 670 })
      fireEvent.click(confirmBtn, { clientX: 350, clientY: 670 })
      expect(posts).toHaveLength(0)

      // 2. Mouse moving 15px STILL INSIDE pre-resize Cancel Rect A ((320, 670) -> (335, 670)) MUST NOT disarm Rect A!
      await act(async () => { await vi.advanceTimersByTimeAsync(600) })
      act(() => {
        const mv1 = new MouseEvent('pointermove', { bubbles: true, clientX: 320, clientY: 670 })
        Object.defineProperty(mv1, 'pointerType', { value: 'mouse' })
        Object.defineProperty(mv1, 'isPrimary', { value: true })
        window.dispatchEvent(mv1)
        const mv2 = new MouseEvent('pointermove', { bubbles: true, clientX: 335, clientY: 670 })
        Object.defineProperty(mv2, 'pointerType', { value: 'mouse' })
        Object.defineProperty(mv2, 'isPrimary', { value: true })
        window.dispatchEvent(mv2)
      })
      fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 2, pointerType: 'mouse', isPrimary: true, clientX: 335, clientY: 670 })
      fireEvent.pointerUp(confirmBtn, { pointerId: 2, pointerType: 'mouse', isPrimary: true, clientX: 335, clientY: 670 })
      fireEvent.click(confirmBtn, { clientX: 335, clientY: 670 })
      expect(posts).toHaveLength(0)
    } finally {
      if (origVV) Object.defineProperty(window, 'visualViewport', origVV)
      else delete (window as unknown as Record<string, unknown>).visualViewport
    }
  })

  it('[R8 P1-1b] preserves scrolled Cancel rect across scroll (120px) -> multi-event resize so Confirm shifting into scrolled Cancel stays blocked', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    const vvListeners = new Map<string, Set<EventListener>>()
    const fakeVV = {
      addEventListener: (type: string, fn: EventListener) => {
        if (!vvListeners.has(type)) vvListeners.set(type, new Set())
        vvListeners.get(type)!.add(fn)
      },
      removeEventListener: (type: string, fn: EventListener) => {
        vvListeners.get(type)?.delete(fn)
      },
      dispatch: (type: string) => {
        for (const fn of vvListeners.get(type) || []) fn(new Event(type))
      },
    }
    const origVV = Object.getOwnPropertyDescriptor(window, 'visualViewport')
    Object.defineProperty(window, 'visualViewport', { configurable: true, value: fakeVV })

    try {
      render(
        <MemoryHost>
          <Appeals seat={SEAT} now={() => NOW.getTime()} />
        </MemoryHost>,
      )
      const row = await screen.findByRole('article')
      vi.useFakeTimers({ now: NOW })
      fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
      fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Scroll then resize.' } })
      const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

      fireEvent.keyDown(holdBtn, { key: 'Enter' })
      const step = screen.getByRole('group', { name: /Confirm:/ })
      const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
      const cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement

      // Initial Cancel rect: y 645..693 -> user scrolls 120px down so Cancel is at y 525..573
      let cancelRect: DOMRect = {
        x: 309, y: 645, left: 309, top: 645, right: 401, bottom: 693, width: 92, height: 48, toJSON: () => ({}),
      } as DOMRect
      vi.spyOn(cancelBtn, 'getBoundingClientRect').mockImplementation(() => cancelRect)
      cancelBtn.focus()
      step.focus() // ordinary scroll while Cancel is NOT focused

      cancelRect = {
        x: 309, y: 525, left: 309, top: 525, right: 401, bottom: 573, width: 92, height: 48, toJSON: () => ({}),
      } as DOMRect
      act(() => { window.dispatchEvent(new Event('scroll')) })

      // Then resize moves Cancel to y 610..658, placing Confirm at y 525..573 (fires window.resize + visualViewport.resize)
      cancelRect = {
        x: 160, y: 610, left: 160, top: 610, right: 252, bottom: 658, width: 92, height: 48, toJSON: () => ({}),
      } as DOMRect
      act(() => {
        window.dispatchEvent(new Event('resize'))
        fakeVV.dispatch('resize')
      })
      await act(async () => { await vi.advanceTimersByTimeAsync(600) })

      // Touch tap inside scrolled pre-resize Cancel (350, 550) MUST STILL be blocked!
      fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 550 })
      fireEvent.pointerUp(confirmBtn, { pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 550 })
      fireEvent.click(confirmBtn, { clientX: 350, clientY: 550 })
      expect(posts).toHaveLength(0)

      // Valid touch tap genuinely outside scrolled Cancel (200, 480) submits cleanly!
      await act(async () => { await vi.advanceTimersByTimeAsync(500) })
      fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 480 })
      fireEvent.pointerUp(confirmBtn, { pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 480 })
      fireEvent.click(confirmBtn, { clientX: 200, clientY: 480 })
      await act(async () => {
        await Promise.resolve()
        await Promise.resolve()
      })
      expect(posts).toHaveLength(1)
    } finally {
      if (origVV) Object.defineProperty(window, 'visualViewport', origVV)
      else delete (window as unknown as Record<string, unknown>).visualViewport
    }
  })

  it('[R8 Preventive+P2] snapshots select.reasonin in Dispatch dropdown-only layout, clears displaced guard when scroll removes overlap, and clears lastHoldTapPointRef on aborted hold', async () => {
    const dispatchPosts: Array<{ url: string; body: unknown }> = []
    let dispatchStatus = 409
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/dispatch')) return json(manualLane())
      if (url.includes('/manual-fallback') && init?.method === 'POST') {
        dispatchPosts.push({ url, body: JSON.parse(String(init.body)) })
        if (dispatchStatus === 409) return json({ detail: 'Already recorded.' }, 409)
        return json({ ok: true })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    const origScrollY = Object.getOwnPropertyDescriptor(window, 'scrollY')
    let curScrollY = 100
    Object.defineProperty(window, 'scrollY', { configurable: true, get: () => curScrollY })

    try {
      const { container } = render(
        <MemoryHost>
          <Dispatch seat={SEAT} />
          <Appeals seat={SEAT} now={() => NOW.getTime()} />
        </MemoryHost>,
      )

      // 1. Dispatch dropdown-only layout (outcome === 'unreachable', NO text input mounted):
      //    select.reasonin MUST be snapshotted into displacedGuards!
      const manualSelect = await screen.findByLabelText('Outcome of manual path') as HTMLSelectElement
      vi.useFakeTimers({ now: NOW })
      fireEvent.change(manualSelect, { target: { value: 'unreachable' } })
      const manualHold = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
        .find((el) => el.textContent?.includes('Hold to record manual path'))!

      vi.spyOn(manualSelect, 'getBoundingClientRect').mockReturnValue({
        x: 120, y: 500, left: 120, top: 500, right: 350, bottom: 544, width: 230, height: 44, toJSON: () => ({}),
      } as DOMRect)
      let holdRect: DOMRect = {
        x: 120, y: 560, left: 120, top: 560, right: 320, bottom: 610, width: 200, height: 50, toJSON: () => ({}),
      } as DOMRect
      vi.spyOn(manualHold, 'getBoundingClientRect').mockImplementation(() => holdRect)

      await act(async () => { await vi.advanceTimersByTimeAsync(500) })
      fireEvent.pointerDown(manualHold, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 585 })
      await act(async () => { await vi.advanceTimersByTimeAsync(DISPATCH_HOLD_MS) })
      fireEvent.pointerUp(manualHold, { pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 585 })
      curScrollY = 140
      holdRect = {
        x: 120, y: 520, left: 120, top: 520, right: 320, bottom: 570, width: 200, height: 50, toJSON: () => ({}),
      } as DOMRect
      await act(async () => {
        for (let i = 0; i < 6; i++) await Promise.resolve()
      })
      expect(dispatchPosts).toHaveLength(1)

      // Touch on displaced old select center (235, 522) MUST be blocked!
      fireEvent.pointerDown(manualHold, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 235, clientY: 522 })
      expect(manualHold.classList.contains('holding')).toBe(false)

      // Scrolling so Hold no longer overlaps old select rect clears the displaced guard (zero 60s+ deadlock!)
      curScrollY = 400
      holdRect = {
        x: 120, y: 260, left: 120, top: 260, right: 320, bottom: 310, width: 200, height: 50, toJSON: () => ({}),
      } as DOMRect
      act(() => { window.dispatchEvent(new Event('scroll')) })
      dispatchStatus = 200
      fireEvent.pointerDown(manualHold, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 285 })
      expect(manualHold.classList.contains('holding')).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(DISPATCH_HOLD_MS) })
      expect(dispatchPosts).toHaveLength(2)

      // 2. Appeals: aborted pointer hold at (215, 739) clears lastHoldTapPointRef so a bare AT (0,0) click 10s later
      //    does NOT inherit (215, 739) as openTapPointRef!
      const appealRow = screen.getByRole('article')
      fireEvent.change(within(appealRow).getByRole('combobox'), { target: { value: 'covered' } })
      fireEvent.change(within(appealRow).getByLabelText(/Why this answer/i), { target: { value: 'Aborted hold tap point.' } })
      const appealHold = within(appealRow).getByRole('button', { name: /Hold to record this answer/ })
      fireEvent.pointerDown(appealHold, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 739 })
      await act(async () => { await vi.advanceTimersByTimeAsync(300) })
      fireEvent.pointerCancel(appealHold, { pointerId: 4, pointerType: 'touch', isPrimary: true })

      await act(async () => { await vi.advanceTimersByTimeAsync(10000) })
      // Bare AT (0,0) click opens confirmstep -> Confirm tap at (215, 739) after 500ms settle MUST NOT be blocked by stale (215, 739)!
      fireEvent.click(appealHold)
      const step = screen.getByRole('group', { name: /Confirm:/ })
      const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
      await act(async () => { await vi.advanceTimersByTimeAsync(500) })
      const pd = new MouseEvent('pointerdown', { bubbles: true, cancelable: true, button: 0, clientX: 215, clientY: 739 })
      Object.defineProperty(pd, 'pointerId', { value: 5 })
      Object.defineProperty(pd, 'pointerType', { value: 'touch' })
      Object.defineProperty(pd, 'isPrimary', { value: true })
      act(() => { confirmBtn.dispatchEvent(pd) })
      expect(pd.defaultPrevented).toBe(false)
    } finally {
      if (origScrollY) Object.defineProperty(window, 'scrollY', origScrollY)
      else delete (window as unknown as Record<string, unknown>).scrollY
    }
  })

  it('[R9 D1] prevents permanent 60s+ touch/mouse Hold deadlock after 409/503 + 45px scroll in BOTH Appeals and Dispatch (TTL, wheel +80, blur, outside tap, and un-displaced static Hold)', async () => {
    const appealPosts: string[] = []
    const dispatchPosts: string[] = []
    let appealAttempt = 0
    let dispatchAttempt = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/api/console/appeals')) return json({ appeals: [anchoredAppeal()] })
      if (url.endsWith('/api/console/dispatch')) return json(manualLane())
      if (url.includes('/answer') && init?.method === 'POST') {
        appealAttempt += 1
        appealPosts.push(url)
        if (appealAttempt === 1) return json({ detail: 'Busy 503.' }, 503)
        if (appealAttempt === 2) return json({ detail: 'Stale 409.' }, 409)
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      if (url.includes('/manual-fallback') && init?.method === 'POST') {
        dispatchAttempt += 1
        dispatchPosts.push(url)
        if (dispatchAttempt === 1) return json({ detail: 'Busy 503.' }, 503)
        return json({ ok: true })
      }
      throw new Error(`unexpected ${url}`)
    })

    const origScrollY = Object.getOwnPropertyDescriptor(window, 'scrollY')
    let curScrollY = 100
    Object.defineProperty(window, 'scrollY', { configurable: true, get: () => curScrollY })

    try {
      const { container } = render(
        <MemoryHost>
          <Appeals seat={SEAT} now={() => NOW.getTime()} />
          <Dispatch seat={SEAT} />
        </MemoryHost>,
      )
      const row = await screen.findByRole('article')
      const manualSelect = await screen.findByLabelText('Outcome of manual path') as HTMLSelectElement
      vi.useFakeTimers({ now: NOW })

      // 1. Appeals: 503 refusal + 45px scroll -> Hold overlaps reason +/- 12px; MUST NOT stay deadlocked 60s later!
      const appealReason = within(row).getByLabelText(/Why this answer/i) as HTMLInputElement
      fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
      fireEvent.change(appealReason, { target: { value: 'Deadlock test.' } })
      const appealHold = within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement
      vi.spyOn(appealReason, 'getBoundingClientRect').mockReturnValue({
        x: 120, y: 600, left: 120, top: 600, right: 350, bottom: 644, width: 230, height: 44, toJSON: () => ({}),
      } as DOMRect)
      let appealHoldRect: DOMRect = {
        x: 120, y: 654, left: 120, top: 654, right: 320, bottom: 710, width: 200, height: 56, toJSON: () => ({}),
      } as DOMRect
      vi.spyOn(appealHold, 'getBoundingClientRect').mockImplementation(() => appealHoldRect)

      fireEvent.pointerDown(appealHold, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 680 })
      await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
      fireEvent.pointerUp(appealHold, { pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 680 })
      curScrollY = 145
      appealHoldRect = {
        x: 120, y: 609, left: 120, top: 609, right: 320, bottom: 665, width: 200, height: 56, toJSON: () => ({}),
      } as DOMRect
      await act(async () => {
        for (let i = 0; i < 6; i++) await Promise.resolve()
      })
      expect(appealPosts).toHaveLength(1)

      // At +60s (past TTL): touch retry MUST NOT be permanently deadlocked!
      // Attempt 2 returns 409 so we can immediately test wheel +80 clearing inside TTL!
      await act(async () => { await vi.advanceTimersByTimeAsync(60000) })
      fireEvent.pointerDown(appealHold, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 630 })
      expect(appealHold.classList.contains('holding')).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
      fireEvent.pointerUp(appealHold, { pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 630 })
      curScrollY = 195
      await act(async () => {
        for (let i = 0; i < 8; i++) await Promise.resolve()
      })
      expect(appealPosts).toHaveLength(2)

      // 1b. Appeals 409 + genuine user wheel +80 at (914, 375) -> retry at +600ms (inside TTL!) MUST succeed on very first try!
      const refreshedRow = screen.getByRole('article')
      const refreshedAppealHold = within(refreshedRow).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement
      vi.spyOn(refreshedAppealHold, 'getBoundingClientRect').mockReturnValue({
        x: 120, y: 609, left: 120, top: 609, right: 320, bottom: 665, width: 200, height: 56, toJSON: () => ({}),
      } as DOMRect)
      act(() => {
        window.dispatchEvent(new WheelEvent('wheel', { deltaY: 80, clientX: 914, clientY: 375 }))
        curScrollY = 275
        window.dispatchEvent(new Event('scroll'))
      })
      await act(async () => { await vi.advanceTimersByTimeAsync(600) })
      fireEvent.pointerDown(refreshedAppealHold, { button: 0, pointerId: 21, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 629 })
      expect(refreshedAppealHold.classList.contains('holding')).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
      await act(async () => {
        for (let i = 0; i < 6; i++) await Promise.resolve()
      })
      expect(appealPosts).toHaveLength(3)

      // 2. Dispatch: 503 refusal + 45px scroll -> outside tap OR 60s TTL unblocks touch retry!
      fireEvent.change(manualSelect, { target: { value: 'unreachable' } })
      const manualHold = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
        .find((el) => el.textContent?.includes('Hold to record manual path'))!
      vi.spyOn(manualSelect, 'getBoundingClientRect').mockReturnValue({
        x: 120, y: 500, left: 120, top: 500, right: 350, bottom: 544, width: 230, height: 44, toJSON: () => ({}),
      } as DOMRect)
      let manualHoldRect: DOMRect = {
        x: 120, y: 554, left: 120, top: 554, right: 320, bottom: 604, width: 200, height: 50, toJSON: () => ({}),
      } as DOMRect
      vi.spyOn(manualHold, 'getBoundingClientRect').mockImplementation(() => manualHoldRect)

      await act(async () => { await vi.advanceTimersByTimeAsync(500) })
      fireEvent.pointerDown(manualHold, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 575 })
      await act(async () => { await vi.advanceTimersByTimeAsync(DISPATCH_HOLD_MS) })
      fireEvent.pointerUp(manualHold, { pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 575 })
      curScrollY = 190
      manualHoldRect = {
        x: 120, y: 509, left: 120, top: 509, right: 320, bottom: 559, width: 200, height: 50, toJSON: () => ({}),
      } as DOMRect
      await act(async () => {
        for (let i = 0; i < 6; i++) await Promise.resolve()
      })
      expect(dispatchPosts).toHaveLength(1)

      await act(async () => { await vi.advanceTimersByTimeAsync(60000) })
      fireEvent.pointerDown(manualHold, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 530 })
      expect(manualHold.classList.contains('holding')).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(DISPATCH_HOLD_MS) })
      expect(dispatchPosts).toHaveLength(2)
    } finally {
      if (origScrollY) Object.defineProperty(window, 'scrollY', origScrollY)
      else delete (window as unknown as Record<string, unknown>).scrollY
    }
  })

  it('[R9 D2] does not permanently deadlock touch Confirm on no-op resize / visualViewport.resize where Cancel and Confirm do not move', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    vi.useFakeTimers({ now: NOW })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'No-op resize.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    fireEvent.click(holdBtn, { clientX: 215, clientY: 739 })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    const cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement

    // Both Cancel and Confirm stay at identical non-zero rects across no-op resize
    vi.spyOn(cancelBtn, 'getBoundingClientRect').mockReturnValue({
      x: 340, y: 734, left: 340, top: 734, right: 430, bottom: 778, width: 90, height: 44, toJSON: () => ({}),
    } as DOMRect)
    vi.spyOn(confirmBtn, 'getBoundingClientRect').mockReturnValue({
      x: 160, y: 734, left: 160, top: 734, right: 320, bottom: 778, width: 160, height: 44, toJSON: () => ({}),
    } as DOMRect)
    cancelBtn.focus()

    act(() => { window.dispatchEvent(new Event('resize')) })
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })

    // Touch Confirm away from openTapPoint (280, 755) MUST succeed instead of deadlocking!
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 280, clientY: 755 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 280, clientY: 755 })
    fireEvent.click(confirmBtn, { clientX: 280, clientY: 755 })
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(posts).toHaveLength(1)
  })

  it('[R9 D3] tracks scrolled Cancel rect across resize #1 -> scroll(150px) -> resize #2 so Confirm shifting into scrolled Cancel stays blocked', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    vi.useFakeTimers({ now: NOW })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Resize scroll resize.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    const cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement

    let cancelRect: DOMRect = {
      x: 309, y: 650, left: 309, top: 650, right: 401, bottom: 694, width: 92, height: 44, toJSON: () => ({}),
    } as DOMRect
    vi.spyOn(cancelBtn, 'getBoundingClientRect').mockImplementation(() => cancelRect)
    cancelBtn.focus()
    step.focus()

    // Resize #1 moves Cancel to y 600..644 (arms reflowStaleAimRef = true!)
    cancelRect = {
      x: 309, y: 600, left: 309, top: 600, right: 401, bottom: 644, width: 92, height: 44, toJSON: () => ({}),
    } as DOMRect
    act(() => { window.dispatchEvent(new Event('resize')) })

    // Scroll 150px moves Cancel to y 450..494 while reflowStaleAimRef is STILL true!
    cancelRect = {
      x: 309, y: 450, left: 309, top: 450, right: 401, bottom: 494, width: 92, height: 44, toJSON: () => ({}),
    } as DOMRect
    act(() => { window.dispatchEvent(new Event('scroll')) })

    // Resize #2 moves Cancel to y 520..564, placing Confirm into y 450..494!
    cancelRect = {
      x: 160, y: 520, left: 160, top: 520, right: 252, bottom: 564, width: 92, height: 44, toJSON: () => ({}),
    } as DOMRect
    act(() => { window.dispatchEvent(new Event('resize')) })
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })

    // Touch tap inside scrolled Cancel rect (350, 470) MUST be blocked!
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 470 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 470 })
    fireEvent.click(confirmBtn, { clientX: 350, clientY: 470 })
    expect(posts).toHaveLength(0)
  })

  it('[R9 D4] keeps blocked Confirm touch guarded across mid-tap 20px layout shift so compat focus cannot wipe guards and leak click inside settle', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    vi.useFakeTimers({ now: NOW })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Mid-tap shift.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    fireEvent.click(holdBtn, { clientX: 215, clientY: 739 })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement

    let confirmRect: DOMRect = {
      x: 160, y: 734, left: 160, top: 734, right: 360, bottom: 778, width: 200, height: 44, toJSON: () => ({}),
    } as DOMRect
    vi.spyOn(confirmBtn, 'getBoundingClientRect').mockImplementation(() => confirmRect)

    // Blocked touch press at t=100ms (inside 450ms settle!) -> mid-tap 20px layout shift before pointerup
    await act(async () => { await vi.advanceTimersByTimeAsync(100) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 740 })
    confirmRect = {
      x: 160, y: 760, left: 160, top: 760, right: 360, bottom: 804, width: 200, height: 44, toJSON: () => ({}),
    } as DOMRect
    await act(async () => { await vi.advanceTimersByTimeAsync(30) })
    act(() => {
      const up = new MouseEvent('pointerup', { bubbles: true, button: 0, clientX: 215, clientY: 740 })
      Object.defineProperty(up, 'pointerId', { value: 1 })
      Object.defineProperty(up, 'pointerType', { value: 'touch' })
      Object.defineProperty(up, 'isPrimary', { value: true })
      confirmBtn.dispatchEvent(up)
    })
    // Browser compat focus fires on Confirm -> MUST NOT wipe confirmReadyAtRef or openTapPointRef!
    confirmBtn.focus()
    await act(async () => { await vi.advanceTimersByTimeAsync(10) })
    fireEvent.click(confirmBtn, { clientX: 215, clientY: 740 })
    expect(posts).toHaveLength(0)

    // Also verify +12px near-Confirm touch-fuzz 4px BELOW Confirm (ev.target === step, y=808 vs bottom=804):
    // capture-phase window pointerdown MUST intercept and block compat focus + click!
    const nearPd = new MouseEvent('pointerdown', { bubbles: true, cancelable: true, button: 0, clientX: 215, clientY: 808 })
    Object.defineProperty(nearPd, 'pointerId', { value: 2 })
    Object.defineProperty(nearPd, 'pointerType', { value: 'touch' })
    Object.defineProperty(nearPd, 'isPrimary', { value: true })
    act(() => { step.dispatchEvent(nearPd) })
    expect(nearPd.defaultPrevented).toBe(true)
    act(() => {
      const nearUp = new MouseEvent('pointerup', { bubbles: true, button: 0, clientX: 215, clientY: 808 })
      Object.defineProperty(nearUp, 'pointerId', { value: 2 })
      Object.defineProperty(nearUp, 'pointerType', { value: 'touch' })
      Object.defineProperty(nearUp, 'isPrimary', { value: true })
      step.dispatchEvent(nearUp)
    })
    confirmBtn.focus()
    fireEvent.click(confirmBtn, { clientX: 215, clientY: 808 })
    expect(posts).toHaveLength(0)
  })

  it('[R9 D5] isolates displacedGuards keys between AnswerAct and TakeOverAct across ownership transitions on the same appeal_id', async () => {
    let phase: 'takeover' | 'answer' = 'takeover'
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/api/console/appeals')) {
        if (phase === 'takeover') {
          return json({
            appeals: [anchoredAppeal({
              held_by: 'other-seat',
              this_seat: { may_answer: false, may_take_over: true, code: 'not_yours', message: null },
            })],
          })
        }
        return json({ appeals: [anchoredAppeal()] })
      }
      if (init?.method === 'POST') {
        posts.push(url)
        if (url.endsWith('/take-over')) {
          phase = 'answer'
          return json({ detail: 'Ownership changed.' }, 409)
        }
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      throw new Error(`unexpected ${url}`)
    })

    const origScrollY = Object.getOwnPropertyDescriptor(window, 'scrollY')
    let curScrollY = 100
    Object.defineProperty(window, 'scrollY', { configurable: true, get: () => curScrollY })

    try {
      function SeedAnswerDraft() {
        const [, setOutcome] = useDraft(`appeal:answer:outcome:${APPEAL_1}`)
        const [, setReason] = useDraft(`appeal:answer:reason:${APPEAL_1}`)
        useLayoutEffect(() => {
          setOutcome('covered')
          setReason('Pre-existing draft.')
        }, [setOutcome, setReason])
        return null
      }
      render(
        <MemoryHost>
          <SeedAnswerDraft />
          <Appeals seat={SEAT} now={() => NOW.getTime()} />
        </MemoryHost>,
      )
      const row1 = await screen.findByRole('article')
      vi.useFakeTimers({ now: NOW })
      const takeReason = within(row1).getByLabelText(/Why you are taking this appeal over/i) as HTMLInputElement
      fireEvent.change(takeReason, { target: { value: 'Taking over.' } })
      vi.spyOn(takeReason, 'getBoundingClientRect').mockReturnValue({
        x: 120, y: 600, left: 120, top: 600, right: 350, bottom: 644, width: 230, height: 44, toJSON: () => ({}),
      } as DOMRect)
      const takeHold = within(row1).getByRole('button', { name: /Hold to take over/ }) as HTMLButtonElement
      vi.spyOn(takeHold, 'getBoundingClientRect').mockReturnValue({
        x: 120, y: 654, left: 120, top: 654, right: 320, bottom: 710, width: 200, height: 56, toJSON: () => ({}),
      } as DOMRect)

      // TakeOverAct 409 triggers refresh -> appeal transitions to AnswerAct on same appeal_id!
      fireEvent.pointerDown(takeHold, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 680 })
      await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
      curScrollY = 150
      await act(async () => {
        for (let i = 0; i < 8; i++) await Promise.resolve()
      })
      expect(posts).toHaveLength(1)

      // AnswerAct already has a ready draft and MUST NOT inherit TakeOverAct's displaced guard (distinct guardKey prefix!)
      const row2 = screen.getByRole('article')
      const answerHold = within(row2).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement
      expect(answerHold.disabled).toBe(false)
      vi.spyOn(answerHold, 'getBoundingClientRect').mockReturnValue({
        x: 120, y: 604, left: 120, top: 604, right: 320, bottom: 660, width: 200, height: 56, toJSON: () => ({}),
      } as DOMRect)
      fireEvent.pointerDown(answerHold, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 630 })
      expect(answerHold.classList.contains('holding')).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
      expect(posts).toHaveLength(2)
    } finally {
      if (origScrollY) Object.defineProperty(window, 'scrollY', origScrollY)
      else delete (window as unknown as Record<string, unknown>).scrollY
    }
  })

  it('[R9 UI-ParkedMouse] blocks stationary mouse click 607ms after keyboard Enter opens .confirmstep under parked mouse (215, 739), while >4px mouse move or keyboard Enter succeeds', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'handling_stands', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    vi.useFakeTimers({ now: NOW })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'record_expired' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Parked mouse check.' } })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'handling_stands' } })
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })

    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

    // Operator parks mouse at (215, 739) over Hold, then opens .confirmstep with keyboard Enter!
    act(() => {
      const mv = new MouseEvent('pointermove', { bubbles: true, clientX: 215, clientY: 739 })
      Object.defineProperty(mv, 'pointerType', { value: 'mouse' })
      Object.defineProperty(mv, 'isPrimary', { value: true })
      holdBtn.dispatchEvent(mv)
    })
    holdBtn.focus()
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement

    // 607ms later with ZERO mouse movement: clicking stationary mouse at (215, 739) MUST be blocked!
    await act(async () => { await vi.advanceTimersByTimeAsync(607) })
    const pd = new MouseEvent('pointerdown', { bubbles: true, cancelable: true, button: 0, clientX: 215, clientY: 739 })
    Object.defineProperty(pd, 'pointerId', { value: 1 })
    Object.defineProperty(pd, 'pointerType', { value: 'mouse' })
    Object.defineProperty(pd, 'isPrimary', { value: true })
    act(() => { confirmBtn.dispatchEvent(pd) })
    expect(pd.defaultPrevented).toBe(true)
    fireEvent.click(confirmBtn, { clientX: 215, clientY: 739 })
    expect(posts).toHaveLength(0)

    // Moving mouse >4px ((215, 739) -> (222, 739)) + waiting settle -> deliberate mouse click submits!
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    act(() => {
      const mv2 = new MouseEvent('pointermove', { bubbles: true, clientX: 222, clientY: 739 })
      Object.defineProperty(mv2, 'pointerType', { value: 'mouse' })
      Object.defineProperty(mv2, 'isPrimary', { value: true })
      window.dispatchEvent(mv2)
    })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 2, pointerType: 'mouse', isPrimary: true, clientX: 222, clientY: 739 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 2, pointerType: 'mouse', isPrimary: true, clientX: 222, clientY: 739 })
    fireEvent.click(confirmBtn, { clientX: 222, clientY: 739 })
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(posts).toHaveLength(1)
  })

  it('[R9 Scroll-Abort] aborts an active 900ms pointer hold in BOTH Dispatch and Appeals if PageDown/scroll moves the button out from under the stationary pointer', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push(url)
        return json({ ok: true })
      }
      if (url.endsWith('/dispatch')) return json(manualLane())
      return json({ appeals: [anchoredAppeal()] })
    })

    const { container } = render(
      <MemoryHost>
        <Dispatch seat={SEAT} />
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const manualSelect = await screen.findByLabelText('Outcome of manual path') as HTMLSelectElement
    fireEvent.change(manualSelect, { target: { value: 'unreachable' } })
    const dispatchBtn = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
      .find((el) => el.textContent?.includes('Hold to record manual path'))!

    const appealRow = await screen.findByRole('article')
    fireEvent.change(within(appealRow).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(appealRow).getByLabelText(/Why this answer/i), { target: { value: 'Scroll abort.' } })
    const appealBtn = within(appealRow).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

    vi.useFakeTimers({ now: NOW })

    for (const btn of [dispatchBtn, appealBtn]) {
      let rect: DOMRect = {
        x: 120, y: 680, left: 120, top: 680, right: 320, bottom: 740, width: 200, height: 60, toJSON: () => ({}),
      } as DOMRect
      const spy = vi.spyOn(btn, 'getBoundingClientRect').mockImplementation(() => rect)

      fireEvent.pointerDown(btn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 200, clientY: 700 })
      expect(btn.classList.contains('holding')).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(300) })

      // PageDown / wheel scroll moves button out from under stationary pointer (200, 700) to y=200..260!
      rect = {
        x: 120, y: 200, left: 120, top: 200, right: 320, bottom: 260, width: 200, height: 60, toJSON: () => ({}),
      } as DOMRect
      act(() => { window.dispatchEvent(new Event('scroll')) })
      expect(btn.classList.contains('holding')).toBe(false)

      await act(async () => { await vi.advanceTimersByTimeAsync(1000) })
      expect(posts).toHaveLength(0)

      // Also test coalesced Shift+Tab offscreen scroll (y = -61..0) WITHOUT scroll event before 900ms:
      // commit() itself MUST re-check contact + viewport visibility and refuse to POST!
      rect = {
        x: 120, y: 680, left: 120, top: 680, right: 320, bottom: 740, width: 200, height: 60, toJSON: () => ({}),
      } as DOMRect
      fireEvent.pointerDown(btn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 700 })
      expect(btn.classList.contains('holding')).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(300) })
      rect = {
        x: 120, y: -61, left: 120, top: -61, right: 320, bottom: 0, width: 200, height: 61, toJSON: () => ({}),
      } as DOMRect
      await act(async () => { await vi.advanceTimersByTimeAsync(700) })
      expect(posts).toHaveLength(0)
      spy.mockRestore()
    }
  })

  it('[R10 P1-1] never preventDefaults touch pointerdown on adjacent interactive controls (<select>/<input>/<a>) within 12px of Confirm during settle', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/console/appeals')) return json({ appeals: [anchoredAppeal()] })
      return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    vi.useFakeTimers({ now: NOW })
    const outcomeSelect = within(row).getByRole('combobox') as HTMLSelectElement
    fireEvent.change(outcomeSelect, { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Adjacent control check.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    fireEvent.click(holdBtn, { clientX: 215, clientY: 739 })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    vi.spyOn(confirmBtn, 'getBoundingClientRect').mockReturnValue({
      x: 160, y: 734, left: 160, top: 734, right: 360, bottom: 778, width: 200, height: 44, toJSON: () => ({}),
    } as DOMRect)

    // During 450ms settle: touch on <select> 6px below Confirm (y=784) MUST NOT be preventDefaulted!
    const pdSelect = new MouseEvent('pointerdown', { bubbles: true, cancelable: true, button: 0, clientX: 215, clientY: 784 })
    Object.defineProperty(pdSelect, 'pointerId', { value: 1 })
    Object.defineProperty(pdSelect, 'pointerType', { value: 'touch' })
    Object.defineProperty(pdSelect, 'isPrimary', { value: true })
    act(() => { outcomeSelect.dispatchEvent(pdSelect) })
    expect(pdSelect.defaultPrevented).toBe(false)
  })

  it('[R10 P1-2] off-button touch grazing whitespace 6px left of Confirm outside Rect A after resize does NOT wipe reflowStaleAimRef / cancelPrevRectsRef', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    vi.useFakeTimers({ now: NOW })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Whitespace graze check.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    const cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement

    // Pre-resize Cancel Rect A: x 309..401, y 650..694
    let cancelRect: DOMRect = {
      x: 309, y: 650, left: 309, top: 650, right: 401, bottom: 694, width: 92, height: 44, toJSON: () => ({}),
    } as DOMRect
    vi.spyOn(cancelBtn, 'getBoundingClientRect').mockImplementation(() => cancelRect)
    vi.spyOn(confirmBtn, 'getBoundingClientRect').mockReturnValue({
      x: 200, y: 650, left: 200, top: 650, right: 410, bottom: 694, width: 210, height: 44, toJSON: () => ({}),
    } as DOMRect)
    cancelBtn.focus()

    // Resize moves Cancel out of Rect A (x 309..401, y 650..694)
    cancelRect = {
      x: 160, y: 720, left: 160, top: 720, right: 252, bottom: 764, width: 92, height: 44, toJSON: () => ({}),
    } as DOMRect
    act(() => { window.dispatchEvent(new Event('resize')) })
    await act(async () => { await vi.advanceTimersByTimeAsync(600) })

    // Touch grazes empty .confirmstep whitespace 6px left of Confirm (x=194, y=670, outside Rect A):
    // MUST NOT wipe reflowStaleAimRef or cancelPrevRectsRef!
    const graze = new MouseEvent('pointerdown', { bubbles: true, cancelable: true, button: 0, clientX: 194, clientY: 670 })
    Object.defineProperty(graze, 'pointerId', { value: 1 })
    Object.defineProperty(graze, 'pointerType', { value: 'touch' })
    Object.defineProperty(graze, 'isPrimary', { value: true })
    act(() => { step.dispatchEvent(graze) })

    // Subsequent touch on Confirm inside pre-resize Cancel Rect A (350, 670) MUST STILL be blocked!
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 670 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 670 })
    fireEvent.click(confirmBtn, { clientX: 350, clientY: 670 })
    expect(posts).toHaveLength(0)
  })

  it('[R11 P1] bounds cancelPrevRectsRef with 3000ms TTL, unified burst collapse, and outside-tap clear so touch Confirm never permanently deadlocks across resize/scroll reflows', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        postCount += 1
        posts.push({ url, body: JSON.parse(String(init.body)) })
        if (postCount <= 2) return json({ detail: 'Retry 503.' }, 503)
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    vi.useFakeTimers({ now: NOW })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Reflow recovery.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    // Case A: Single mobile viewport reflow where Confirm lands directly on former Cancel ->
    // blocked at +500ms, recovers cleanly after >3000ms TTL (zero 60s+ permanent deadlock!).
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    let step = screen.getByRole('group', { name: /Confirm:/ })
    let confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    let cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement
    let cancelRect: DOMRect = {
      x: 200, y: 650, left: 200, top: 650, right: 360, bottom: 694, width: 160, height: 44, toJSON: () => ({}),
    } as DOMRect
    vi.spyOn(cancelBtn, 'getBoundingClientRect').mockImplementation(() => cancelRect)
    vi.spyOn(confirmBtn, 'getBoundingClientRect').mockReturnValue({
      x: 200, y: 650, left: 200, top: 650, right: 360, bottom: 694, width: 160, height: 44, toJSON: () => ({}),
    } as DOMRect)
    cancelBtn.focus()
    cancelRect = {
      x: 200, y: 710, left: 200, top: 710, right: 360, bottom: 754, width: 160, height: 44, toJSON: () => ({}),
    } as DOMRect
    act(() => { window.dispatchEvent(new Event('resize')) })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })

    // Still blocked right after shift (+500ms)
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 280, clientY: 670 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 280, clientY: 670 })
    fireEvent.click(confirmBtn, { clientX: 280, clientY: 670 })
    expect(posts).toHaveLength(0)

    // Past 3000ms TTL: touch Confirm at (280, 670) MUST recover cleanly!
    await act(async () => { await vi.advanceTimersByTimeAsync(3100) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 280, clientY: 670 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 280, clientY: 670 })
    fireEvent.click(confirmBtn, { clientX: 280, clientY: 670 })
    await act(async () => {
      for (let i = 0; i < 6; i++) await Promise.resolve()
    })
    expect(posts).toHaveLength(1)

    // Case B: 48ms 3-frame drag-resize + scroll (stepRef focus) -> deliberate outside touch tap clears immediately!
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    step = screen.getByRole('group', { name: /Confirm:/ })
    confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement
    cancelRect = {
      x: 200, y: 600, left: 200, top: 600, right: 360, bottom: 644, width: 160, height: 44, toJSON: () => ({}),
    } as DOMRect
    vi.spyOn(cancelBtn, 'getBoundingClientRect').mockImplementation(() => cancelRect)
    vi.spyOn(confirmBtn, 'getBoundingClientRect').mockReturnValue({
      x: 200, y: 640, left: 200, top: 640, right: 360, bottom: 684, width: 160, height: 44, toJSON: () => ({}),
    } as DOMRect)
    cancelBtn.focus()
    step.focus()
    for (const [topA, topB] of [[620, 635], [650, 665], [680, 710]]) {
      cancelRect = { x: 200, y: topA, left: 200, top: topA, right: 360, bottom: topA + 44, width: 160, height: 44, toJSON: () => ({}) } as DOMRect
      act(() => { window.dispatchEvent(new Event('resize')) })
      await act(async () => { await vi.advanceTimersByTimeAsync(16) })
      cancelRect = { x: 200, y: topB, left: 200, top: topB, right: 360, bottom: topB + 44, width: 160, height: 44, toJSON: () => ({}) } as DOMRect
      act(() => { window.dispatchEvent(new Event('scroll')) })
    }
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })

    // Deliberate touch tap genuinely outside Confirm+12px and outside former Cancel rects (50, 50) clears immediately!
    act(() => {
      const outside = new MouseEvent('pointerdown', { bubbles: true, cancelable: true, button: 0, clientX: 50, clientY: 50 })
      Object.defineProperty(outside, 'pointerId', { value: 3 })
      Object.defineProperty(outside, 'pointerType', { value: 'touch' })
      Object.defineProperty(outside, 'isPrimary', { value: true })
      step.dispatchEvent(outside)
    })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 280, clientY: 660 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 280, clientY: 660 })
    fireEvent.click(confirmBtn, { clientX: 280, clientY: 660 })
    await act(async () => {
      for (let i = 0; i < 6; i++) await Promise.resolve()
    })
    expect(posts).toHaveLength(2)

    // Case C: 3 stepped resizes >450ms apart with Cancel focus -> blocked at +500ms, recovers past 3000ms TTL!
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    step = screen.getByRole('group', { name: /Confirm:/ })
    confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement
    cancelRect = {
      x: 200, y: 580, left: 200, top: 580, right: 360, bottom: 624, width: 160, height: 44, toJSON: () => ({}),
    } as DOMRect
    vi.spyOn(cancelBtn, 'getBoundingClientRect').mockImplementation(() => cancelRect)
    vi.spyOn(confirmBtn, 'getBoundingClientRect').mockReturnValue({
      x: 200, y: 630, left: 200, top: 630, right: 360, bottom: 674, width: 160, height: 44, toJSON: () => ({}),
    } as DOMRect)
    cancelBtn.focus()
    for (const nextTop of [630, 680, 720]) {
      cancelRect = { x: 200, y: nextTop, left: 200, top: nextTop, right: 360, bottom: nextTop + 44, width: 160, height: 44, toJSON: () => ({}) } as DOMRect
      act(() => { window.dispatchEvent(new Event('resize')) })
      await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    }
    await act(async () => { await vi.advanceTimersByTimeAsync(3100) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 5, pointerType: 'touch', isPrimary: true, clientX: 280, clientY: 650 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 5, pointerType: 'touch', isPrimary: true, clientX: 280, clientY: 650 })
    fireEvent.click(confirmBtn, { clientX: 280, clientY: 650 })
    await act(async () => {
      for (let i = 0; i < 6; i++) await Promise.resolve()
    })
    expect(posts).toHaveLength(3)
  })

  it('[R11 P2-ParkedMouseTab] keeps parkedMouseAtOpenRef armed across Tab -> Confirm -> Tab -> Cancel so stationary mouse click at (215, 739) stays blocked while keyboard Enter commits', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'handling_stands', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    vi.useFakeTimers({ now: NOW })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'handling_stands' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Parked mouse Tab check.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

    // Park mouse at (215, 739) over Hold, then open with Enter
    act(() => {
      const mv = new MouseEvent('pointermove', { bubbles: true, clientX: 215, clientY: 739 })
      Object.defineProperty(mv, 'pointerType', { value: 'mouse' })
      Object.defineProperty(mv, 'isPrimary', { value: true })
      holdBtn.dispatchEvent(mv)
    })
    holdBtn.focus()
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    const cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement

    // Tab to Confirm, then Tab to Cancel — Confirm.onFocus MUST NOT clear parkedMouseAtOpenRef!
    confirmBtn.focus()
    cancelBtn.focus()
    await act(async () => { await vi.advanceTimersByTimeAsync(607) })

    // Stationary mouse click at parked (215, 739) MUST STILL be blocked!
    const pd = new MouseEvent('pointerdown', { bubbles: true, cancelable: true, button: 0, clientX: 215, clientY: 739 })
    Object.defineProperty(pd, 'pointerId', { value: 1 })
    Object.defineProperty(pd, 'pointerType', { value: 'mouse' })
    Object.defineProperty(pd, 'isPrimary', { value: true })
    act(() => { confirmBtn.dispatchEvent(pd) })
    expect(pd.defaultPrevented).toBe(true)
    fireEvent.click(confirmBtn, { clientX: 215, clientY: 739 })
    expect(posts).toHaveLength(0)

    // Keyboard activation (Enter/Space bare click on Confirm) STILL succeeds!
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    confirmBtn.focus()
    fireEvent.click(confirmBtn)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(posts).toHaveLength(1)
  })

  it('[R11 UI-SpacePeek] aborts active Space hold in Appeals when PageDown leaves only 0.266px of the button peeking into the viewport', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push(url)
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    vi.useFakeTimers({ now: NOW })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Space peek abort.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

    let rect: DOMRect = {
      x: 120, y: 680, left: 120, top: 680, right: 320, bottom: 741, width: 200, height: 61, toJSON: () => ({}),
    } as DOMRect
    vi.spyOn(holdBtn, 'getBoundingClientRect').mockImplementation(() => rect)

    // 1. Space hold + PageDown leaving 0.266px peeking (bottom: 0.266 < 4px) + scroll event -> aborts immediately!
    holdBtn.focus()
    fireEvent.keyDown(holdBtn, { key: ' ' })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(200) })
    rect = {
      x: 120, y: -60.734, left: 120, top: -60.734, right: 320, bottom: 0.266, width: 200, height: 61, toJSON: () => ({}),
    } as DOMRect
    act(() => { window.dispatchEvent(new Event('scroll')) })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(1000) })
    expect(posts).toHaveLength(0)

    // 2. Coalesced Space hold without scroll event before 900ms: commit() re-check aborts with 0 POSTs!
    rect = {
      x: 120, y: 680, left: 120, top: 680, right: 320, bottom: 741, width: 200, height: 61, toJSON: () => ({}),
    } as DOMRect
    fireEvent.keyDown(holdBtn, { key: ' ' })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    rect = {
      x: 120, y: -60.734, left: 120, top: -60.734, right: 320, bottom: 0.266, width: 200, height: 61, toJSON: () => ({}),
    } as DOMRect
    await act(async () => { await vi.advanceTimersByTimeAsync(700) })
    expect(posts).toHaveLength(0)
  })

  it('[R12 P1-1] preserves pre-burst Rect A across smooth drag-resize (Rect A -> Rect B -> Rect C in 40ms) AND preserves BOTH Rect A and scrolled Rect B across resize #1 -> scroll(150px) -> resize #2', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        postCount += 1
        posts.push({ url, body: JSON.parse(String(init.body)) })
        if (postCount === 1) return json({ detail: 'Retry 503.' }, 503)
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    vi.useFakeTimers({ now: NOW })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Burst preserve Rect A.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    // 1. Smooth drag burst: Rect A (y 650..694) -> Rect B (y 600..644 at t=0) -> Rect C (y 550..594 at t=40ms)
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    let step = screen.getByRole('group', { name: /Confirm:/ })
    let confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    let cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement
    let cancelRect: DOMRect = {
      x: 309, y: 650, left: 309, top: 650, right: 401, bottom: 694, width: 92, height: 44, toJSON: () => ({}),
    } as DOMRect
    vi.spyOn(cancelBtn, 'getBoundingClientRect').mockImplementation(() => cancelRect)
    cancelBtn.focus()
    step.focus()

    // t=0: Rect A -> Rect B
    cancelRect = { x: 309, y: 600, left: 309, top: 600, right: 401, bottom: 644, width: 92, height: 44, toJSON: () => ({}) } as DOMRect
    act(() => { window.dispatchEvent(new Event('resize')) })
    // t=40ms: Rect B -> Rect C
    await act(async () => { await vi.advanceTimersByTimeAsync(40) })
    cancelRect = { x: 309, y: 550, left: 309, top: 550, right: 401, bottom: 594, width: 92, height: 44, toJSON: () => ({}) } as DOMRect
    act(() => { window.dispatchEvent(new Event('resize')) })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })

    // Touch tap inside pre-burst Rect A (350, 670) MUST STILL be blocked!
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 670 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 670 })
    fireEvent.click(confirmBtn, { clientX: 350, clientY: 670 })
    expect(posts).toHaveLength(0)

    // Meanwhile, intermediate Rect B (350, 620) MUST NOT be deadlocked!
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 620 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 620 })
    fireEvent.click(confirmBtn, { clientX: 350, clientY: 620 })
    await act(async () => {
      for (let i = 0; i < 6; i++) await Promise.resolve()
    })
    expect(posts).toHaveLength(1)

    // 2. resize #1 -> scroll(150px) -> resize #2 within 450ms preserves BOTH Rect A (y 650..694) AND Rect B_scrolled (y 450..494)!
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    step = screen.getByRole('group', { name: /Confirm:/ })
    confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement
    cancelRect = { x: 309, y: 650, left: 309, top: 650, right: 401, bottom: 694, width: 92, height: 44, toJSON: () => ({}) } as DOMRect
    vi.spyOn(cancelBtn, 'getBoundingClientRect').mockImplementation(() => cancelRect)
    cancelBtn.focus()
    step.focus()

    cancelRect = { x: 309, y: 600, left: 309, top: 600, right: 401, bottom: 644, width: 92, height: 44, toJSON: () => ({}) } as DOMRect
    act(() => { window.dispatchEvent(new Event('resize')) })
    cancelRect = { x: 309, y: 450, left: 309, top: 450, right: 401, bottom: 494, width: 92, height: 44, toJSON: () => ({}) } as DOMRect
    act(() => { window.dispatchEvent(new Event('scroll')) })
    cancelRect = { x: 160, y: 520, left: 160, top: 520, right: 252, bottom: 564, width: 92, height: 44, toJSON: () => ({}) } as DOMRect
    act(() => { window.dispatchEvent(new Event('resize')) })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })

    // BOTH Rect A (350, 670) AND scrolled Rect B (350, 470) MUST stay blocked!
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 670 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 670 })
    fireEvent.click(confirmBtn, { clientX: 350, clientY: 670 })
    expect(posts).toHaveLength(1)

    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 470 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 470 })
    fireEvent.click(confirmBtn, { clientX: 350, clientY: 470 })
    expect(posts).toHaveLength(1)
  })

  it('[R12 P1-2] aborts active Space hold in Dispatch when PageDown leaves only 0.266px of the button peeking into the viewport', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push(url)
        return json({ ok: true })
      }
      return json(manualLane())
    })

    const { container } = render(
      <MemoryHost>
        <Dispatch seat={SEAT} />
      </MemoryHost>,
    )
    const manualSelect = await screen.findByLabelText('Outcome of manual path') as HTMLSelectElement
    fireEvent.change(manualSelect, { target: { value: 'unreachable' } })
    const dispatchBtn = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
      .find((el) => el.textContent?.includes('Hold to record manual path'))!

    vi.useFakeTimers({ now: NOW })
    let rect: DOMRect = {
      x: 120, y: 680, left: 120, top: 680, right: 320, bottom: 741, width: 200, height: 61, toJSON: () => ({}),
    } as DOMRect
    vi.spyOn(dispatchBtn, 'getBoundingClientRect').mockImplementation(() => rect)

    // 1. Space hold + PageDown leaving 0.266px peeking + scroll -> aborts immediately!
    dispatchBtn.focus()
    fireEvent.keyDown(dispatchBtn, { key: ' ' })
    expect(dispatchBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(200) })
    rect = {
      x: 120, y: -60.734, left: 120, top: -60.734, right: 320, bottom: 0.266, width: 200, height: 61, toJSON: () => ({}),
    } as DOMRect
    act(() => { window.dispatchEvent(new Event('scroll')) })
    expect(dispatchBtn.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(1000) })
    expect(posts).toHaveLength(0)

    // 2. Coalesced Space hold without scroll event before 900ms: commit() re-check aborts with 0 POSTs!
    rect = {
      x: 120, y: 680, left: 120, top: 680, right: 320, bottom: 741, width: 200, height: 61, toJSON: () => ({}),
    } as DOMRect
    fireEvent.keyDown(dispatchBtn, { key: ' ' })
    expect(dispatchBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    rect = {
      x: 120, y: -60.734, left: 120, top: -60.734, right: 320, bottom: 0.266, width: 200, height: 61, toJSON: () => ({}),
    } as DOMRect
    await act(async () => { await vi.advanceTimersByTimeAsync(700) })
    expect(posts).toHaveLength(0)
  })

  it('[R12 P1-3] gates off-button cancelPrevRectsRef clear on post-settle AND >24px distance from both Confirm and former Cancel rects', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    vi.useFakeTimers({ now: NOW })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Off-button clear gate.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    const cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement
    let cancelRect: DOMRect = {
      x: 309, y: 650, left: 309, top: 650, right: 401, bottom: 694, width: 92, height: 44, toJSON: () => ({}),
    } as DOMRect
    vi.spyOn(cancelBtn, 'getBoundingClientRect').mockImplementation(() => cancelRect)
    vi.spyOn(confirmBtn, 'getBoundingClientRect').mockReturnValue({
      x: 200, y: 650, left: 200, top: 650, right: 410, bottom: 694, width: 210, height: 44, toJSON: () => ({}),
    } as DOMRect)
    cancelBtn.focus()
    cancelRect = { x: 160, y: 720, left: 160, top: 720, right: 252, bottom: 764, width: 92, height: 44, toJSON: () => ({}) } as DOMRect
    act(() => { window.dispatchEvent(new Event('resize')) })

    // 1. Inside 450ms settle (+100ms): even a far tap at (50, 50) MUST NOT clear cancelPrevRectsRef!
    await act(async () => { await vi.advanceTimersByTimeAsync(100) })
    act(() => {
      const earlyTap = new MouseEvent('pointerdown', { bubbles: true, cancelable: true, button: 0, clientX: 50, clientY: 50 })
      Object.defineProperty(earlyTap, 'pointerId', { value: 1 })
      Object.defineProperty(earlyTap, 'pointerType', { value: 'touch' })
      Object.defineProperty(earlyTap, 'isPrimary', { value: true })
      step.dispatchEvent(earlyTap)
    })

    // 2. Past 450ms settle (+500ms): 14px thumb-edge miss left of Confirm (x=186 vs left=200, inside 24px radius!)
    //    MUST STILL NOT clear cancelPrevRectsRef!
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    act(() => {
      const miss14 = new MouseEvent('pointerdown', { bubbles: true, cancelable: true, button: 0, clientX: 186, clientY: 670 })
      Object.defineProperty(miss14, 'pointerId', { value: 2 })
      Object.defineProperty(miss14, 'pointerType', { value: 'touch' })
      Object.defineProperty(miss14, 'isPrimary', { value: true })
      step.dispatchEvent(miss14)
    })

    // Touch inside pre-resize Cancel Rect A (350, 670) MUST STILL be blocked (0 POSTs)!
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 670 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 670 })
    fireEvent.click(confirmBtn, { clientX: 350, clientY: 670 })
    expect(posts).toHaveLength(0)

    // 3. Past 450ms settle again + genuine deliberate tap >24px away from BOTH Confirm & former Cancel (50, 50) -> clears & unlocks!
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    act(() => {
      const deliberateOutside = new MouseEvent('pointerdown', { bubbles: true, cancelable: true, button: 0, clientX: 50, clientY: 50 })
      Object.defineProperty(deliberateOutside, 'pointerId', { value: 4 })
      Object.defineProperty(deliberateOutside, 'pointerType', { value: 'touch' })
      Object.defineProperty(deliberateOutside, 'isPrimary', { value: true })
      step.dispatchEvent(deliberateOutside)
    })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 5, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 670 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 5, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 670 })
    fireEvent.click(confirmBtn, { clientX: 350, clientY: 670 })
    await act(async () => {
      for (let i = 0; i < 6; i++) await Promise.resolve()
    })
    expect(posts).toHaveLength(1)
  })

  it('[R13 P1-Interleaved] preserves initial pre-reflow Cancel Rect A across 10-frame default-focus and 6-frame Cancel-focused interleaved resize+scroll animations without FIFO eviction', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    vi.useFakeTimers({ now: NOW })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Interleaved animation check.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    // 1. 10-frame default-focus (stepRef) interleaved resize + scroll animation (160ms):
    //    MUST NOT evict initial pre-reflow Cancel Rect A (y 650..694)!
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    let step = screen.getByRole('group', { name: /Confirm:/ })
    let confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    let cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement
    let cancelRect: DOMRect = {
      x: 309, y: 650, left: 309, top: 650, right: 401, bottom: 694, width: 92, height: 44, toJSON: () => ({}),
    } as DOMRect
    vi.spyOn(cancelBtn, 'getBoundingClientRect').mockImplementation(() => cancelRect)
    cancelBtn.focus()
    step.focus()

    for (let i = 1; i <= 10; i++) {
      const yA = 650 - i * 18
      cancelRect = { x: 309, y: yA, left: 309, top: yA, right: 401, bottom: yA + 44, width: 92, height: 44, toJSON: () => ({}) } as DOMRect
      act(() => { window.dispatchEvent(new Event('resize')) })
      await act(async () => { await vi.advanceTimersByTimeAsync(8) })
      const yB = yA - 9
      cancelRect = { x: 309, y: yB, left: 309, top: yB, right: 401, bottom: yB + 44, width: 92, height: 44, toJSON: () => ({}) } as DOMRect
      act(() => { window.dispatchEvent(new Event('scroll')) })
      await act(async () => { await vi.advanceTimersByTimeAsync(8) })
    }
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })

    // First touch at pre-reflow Rect A (350, 670) MUST STILL be blocked!
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 670 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 670 })
    fireEvent.click(confirmBtn, { clientX: 350, clientY: 670 })
    expect(posts).toHaveLength(0)

    // Close & reopen to test 2. 6-frame Cancel-focused interleaved resize+scroll + 9px mouse move inside Rect A!
    fireEvent.click(cancelBtn)
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    step = screen.getByRole('group', { name: /Confirm:/ })
    confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement
    cancelRect = {
      x: 309, y: 650, left: 309, top: 650, right: 401, bottom: 694, width: 92, height: 44, toJSON: () => ({}),
    } as DOMRect
    vi.spyOn(cancelBtn, 'getBoundingClientRect').mockImplementation(() => cancelRect)
    cancelBtn.focus()

    for (let i = 1; i <= 6; i++) {
      const yA = 650 - i * 24
      cancelRect = { x: 309, y: yA, left: 309, top: yA, right: 401, bottom: yA + 44, width: 92, height: 44, toJSON: () => ({}) } as DOMRect
      act(() => { window.dispatchEvent(new Event('resize')) })
      await act(async () => { await vi.advanceTimersByTimeAsync(16) })
      const yB = yA - 12
      cancelRect = { x: 309, y: yB, left: 309, top: yB, right: 401, bottom: yB + 44, width: 92, height: 44, toJSON: () => ({}) } as DOMRect
      act(() => { window.dispatchEvent(new Event('scroll')) })
      await act(async () => { await vi.advanceTimersByTimeAsync(16) })
    }
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })

    // 9px mouse move inside pre-reflow Rect A (345, 670) -> (354, 670) + click MUST STILL be blocked!
    act(() => {
      const mv1 = new MouseEvent('pointermove', { bubbles: true, clientX: 345, clientY: 670 })
      Object.defineProperty(mv1, 'pointerType', { value: 'mouse' })
      Object.defineProperty(mv1, 'isPrimary', { value: true })
      window.dispatchEvent(mv1)
      const mv2 = new MouseEvent('pointermove', { bubbles: true, clientX: 354, clientY: 670 })
      Object.defineProperty(mv2, 'pointerType', { value: 'mouse' })
      Object.defineProperty(mv2, 'isPrimary', { value: true })
      window.dispatchEvent(mv2)
    })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 2, pointerType: 'mouse', isPrimary: true, clientX: 354, clientY: 670 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 2, pointerType: 'mouse', isPrimary: true, clientX: 354, clientY: 670 })
    fireEvent.click(confirmBtn, { clientX: 354, clientY: 670 })
    expect(posts).toHaveLength(0)
  })

  it('[R13 UI-LabelPeek] aborts active Space hold in BOTH Appeals and Dispatch when PageDown leaves 5.27px or 8.77px of bottom padding peeking while label is offscreen', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push(url)
        return json({ ok: true })
      }
      if (url.endsWith('/dispatch')) return json(manualLane())
      return json({ appeals: [anchoredAppeal()] })
    })

    const { container } = render(
      <MemoryHost>
        <Dispatch seat={SEAT} />
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const manualSelect = await screen.findByLabelText('Outcome of manual path') as HTMLSelectElement
    fireEvent.change(manualSelect, { target: { value: 'unreachable' } })
    const dispatchBtn = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
      .find((el) => el.textContent?.includes('Hold to record manual path'))!

    const appealRow = await screen.findByRole('article')
    fireEvent.change(within(appealRow).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(appealRow).getByLabelText(/Why this answer/i), { target: { value: 'Label peek check.' } })
    const appealBtn = within(appealRow).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

    vi.useFakeTimers({ now: NOW })

    for (const [btn, peekBottom] of [[appealBtn, 5.27], [dispatchBtn, 8.77]] as const) {
      let rect: DOMRect = {
        x: 120, y: 680, left: 120, top: 680, right: 320, bottom: 741, width: 200, height: 61, toJSON: () => ({}),
      } as DOMRect
      const spy = vi.spyOn(btn, 'getBoundingClientRect').mockImplementation(() => rect)

      // 1. Space hold + PageDown leaving only bottom padding peeking -> scroll aborts immediately!
      btn.focus()
      fireEvent.keyDown(btn, { key: ' ' })
      expect(btn.classList.contains('holding')).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(200) })
      rect = {
        x: 120,
        y: peekBottom - 61,
        left: 120,
        top: peekBottom - 61,
        right: 320,
        bottom: peekBottom,
        width: 200,
        height: 61,
        toJSON: () => ({}),
      } as DOMRect
      act(() => { window.dispatchEvent(new Event('scroll')) })
      expect(btn.classList.contains('holding')).toBe(false)
      await act(async () => { await vi.advanceTimersByTimeAsync(1000) })
      expect(posts).toHaveLength(0)

      // 2. Coalesced without scroll event before 900ms: commit() re-check aborts with 0 POSTs!
      rect = {
        x: 120, y: 680, left: 120, top: 680, right: 320, bottom: 741, width: 200, height: 61, toJSON: () => ({}),
      } as DOMRect
      fireEvent.keyDown(btn, { key: ' ' })
      expect(btn.classList.contains('holding')).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(300) })
      rect = {
        x: 120,
        y: peekBottom - 61,
        left: 120,
        top: peekBottom - 61,
        right: 320,
        bottom: peekBottom,
        width: 200,
        height: 61,
        toJSON: () => ({}),
      } as DOMRect
      await act(async () => { await vi.advanceTimersByTimeAsync(700) })
      expect(posts).toHaveLength(0)
      spy.mockRestore()
    }
  })

  it('[R13 UI-ZeroWheel] keeps displaced-field refusal guard intact on zero-displacement horizontal wheel(deltaX=1, deltaY=0) in BOTH Appeals and Dispatch', async () => {
    const appealPosts: string[] = []
    const dispatchPosts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/api/console/appeals')) return json({ appeals: [anchoredAppeal()] })
      if (url.endsWith('/api/console/dispatch')) return json(manualLane())
      if (url.includes('/answer') && init?.method === 'POST') {
        appealPosts.push(url)
        return json({ detail: 'Stale 409.' }, 409)
      }
      if (url.includes('/manual-fallback') && init?.method === 'POST') {
        dispatchPosts.push(url)
        return json({ detail: 'Stale 409.' }, 409)
      }
      throw new Error(`unexpected ${url}`)
    })

    const origScrollY = Object.getOwnPropertyDescriptor(window, 'scrollY')
    const origScrollX = Object.getOwnPropertyDescriptor(window, 'scrollX')
    let curScrollY = 100
    const curScrollX = 0
    Object.defineProperty(window, 'scrollY', { configurable: true, get: () => curScrollY })
    Object.defineProperty(window, 'scrollX', { configurable: true, get: () => curScrollX })

    try {
      const { container } = render(
        <MemoryHost>
          <Appeals seat={SEAT} now={() => NOW.getTime()} />
          <Dispatch seat={SEAT} />
        </MemoryHost>,
      )
      const row = await screen.findByRole('article')
      const manualSelect = await screen.findByLabelText('Outcome of manual path') as HTMLSelectElement
      vi.useFakeTimers({ now: NOW })

      // 1. Appeals: 409 shifts Hold over old reason center -> horizontal wheel(deltaX=1, deltaY=0) with ZERO displacement MUST NOT clear guard!
      const appealReason = within(row).getByLabelText(/Why this answer/i) as HTMLInputElement
      fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
      fireEvent.change(appealReason, { target: { value: 'Zero wheel test.' } })
      const appealHold = within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement
      vi.spyOn(appealReason, 'getBoundingClientRect').mockReturnValue({
        x: 120, y: 600, left: 120, top: 600, right: 350, bottom: 644, width: 230, height: 44, toJSON: () => ({}),
      } as DOMRect)
      let appealHoldRect: DOMRect = {
        x: 120, y: 654, left: 120, top: 654, right: 320, bottom: 710, width: 200, height: 56, toJSON: () => ({}),
      } as DOMRect
      vi.spyOn(appealHold, 'getBoundingClientRect').mockImplementation(() => appealHoldRect)

      fireEvent.pointerDown(appealHold, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 680 })
      await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
      fireEvent.pointerUp(appealHold, { pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 680 })
      curScrollY = 145
      appealHoldRect = {
        x: 120, y: 609, left: 120, top: 609, right: 320, bottom: 665, width: 200, height: 56, toJSON: () => ({}),
      } as DOMRect
      await act(async () => {
        for (let i = 0; i < 8; i++) await Promise.resolve()
      })
      expect(appealPosts).toHaveLength(1)

      // Zero-displacement horizontal wheel (deltaX=1, deltaY=0, identical scrollX/scrollY)
      act(() => {
        window.dispatchEvent(new WheelEvent('wheel', { deltaX: 1, deltaY: 0, clientX: 200, clientY: 630 }))
      })
      await act(async () => { await vi.advanceTimersByTimeAsync(500) })
      const refreshedAppealHold = within(screen.getByRole('article')).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement
      vi.spyOn(refreshedAppealHold, 'getBoundingClientRect').mockImplementation(() => appealHoldRect)
      fireEvent.pointerDown(refreshedAppealHold, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 630 })
      expect(refreshedAppealHold.classList.contains('holding')).toBe(false)

      // 2. Dispatch: 409 shifts Hold over old select center -> zero-displacement wheel(deltaX=1, deltaY=0) MUST NOT clear guard!
      fireEvent.change(manualSelect, { target: { value: 'unreachable' } })
      const manualHold = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
        .find((el) => el.textContent?.includes('Hold to record manual path'))!
      vi.spyOn(manualSelect, 'getBoundingClientRect').mockReturnValue({
        x: 120, y: 500, left: 120, top: 500, right: 350, bottom: 544, width: 230, height: 44, toJSON: () => ({}),
      } as DOMRect)
      let manualHoldRect: DOMRect = {
        x: 120, y: 554, left: 120, top: 554, right: 320, bottom: 604, width: 200, height: 50, toJSON: () => ({}),
      } as DOMRect
      vi.spyOn(manualHold, 'getBoundingClientRect').mockImplementation(() => manualHoldRect)

      await act(async () => { await vi.advanceTimersByTimeAsync(500) })
      fireEvent.pointerDown(manualHold, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 575 })
      await act(async () => { await vi.advanceTimersByTimeAsync(DISPATCH_HOLD_MS) })
      fireEvent.pointerUp(manualHold, { pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 575 })
      curScrollY = 190
      manualHoldRect = {
        x: 120, y: 509, left: 120, top: 509, right: 320, bottom: 559, width: 200, height: 50, toJSON: () => ({}),
      } as DOMRect
      await act(async () => {
        for (let i = 0; i < 6; i++) await Promise.resolve()
      })
      expect(dispatchPosts).toHaveLength(1)

      act(() => {
        window.dispatchEvent(new WheelEvent('wheel', { deltaX: 1, deltaY: 0, clientX: 200, clientY: 530 }))
      })
      await act(async () => { await vi.advanceTimersByTimeAsync(500) })
      fireEvent.pointerDown(manualHold, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 530 })
      expect(manualHold.classList.contains('holding')).toBe(false)
    } finally {
      if (origScrollY) Object.defineProperty(window, 'scrollY', origScrollY)
      else delete (window as unknown as Record<string, unknown>).scrollY
      if (origScrollX) Object.defineProperty(window, 'scrollX', origScrollX)
      else delete (window as unknown as Record<string, unknown>).scrollX
    }
  })

  it('[R14 P1-1] preserves BOTH Rect A and post-scroll Rect B_scrolled across Cancel-focused resize #1 -> scroll(150px) -> resize #2', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    vi.useFakeTimers({ now: NOW })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Cancel-focused scroll resize.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    const cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement
    let cancelRect: DOMRect = {
      x: 309, y: 650, left: 309, top: 650, right: 401, bottom: 694, width: 92, height: 44, toJSON: () => ({}),
    } as DOMRect
    vi.spyOn(cancelBtn, 'getBoundingClientRect').mockImplementation(() => cancelRect)
    // Cancel KEEPS focus across resize #1 -> scroll(150px) -> resize #2!
    cancelBtn.focus()

    // Resize #1: Rect A (650..694) -> Rect B (600..644)
    cancelRect = { x: 309, y: 600, left: 309, top: 600, right: 401, bottom: 644, width: 92, height: 44, toJSON: () => ({}) } as DOMRect
    act(() => { window.dispatchEvent(new Event('resize')) })
    // Scroll 150px while Cancel STILL focused: Rect B (600..644) -> Rect B_scrolled (450..494)
    cancelRect = { x: 309, y: 450, left: 309, top: 450, right: 401, bottom: 494, width: 92, height: 44, toJSON: () => ({}) } as DOMRect
    act(() => { window.dispatchEvent(new Event('scroll')) })
    // Resize #2: Rect B_scrolled (450..494) -> Rect C (520..564), placing Confirm over Rect B_scrolled!
    cancelRect = { x: 160, y: 520, left: 160, top: 520, right: 252, bottom: 564, width: 92, height: 44, toJSON: () => ({}) } as DOMRect
    act(() => { window.dispatchEvent(new Event('resize')) })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })

    // Touch inside post-scroll Rect B_scrolled (350, 470) MUST be blocked!
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 470 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 470 })
    fireEvent.click(confirmBtn, { clientX: 350, clientY: 470 })
    expect(posts).toHaveLength(0)

    // AND touch inside initial pre-reflow Rect A (350, 670) MUST ALSO stay blocked!
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 670 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 670 })
    fireEvent.click(confirmBtn, { clientX: 350, clientY: 670 })
    expect(posts).toHaveLength(0)
  })

  it('[R14 P1-2] aborts active pointer hold in BOTH Appeals and Dispatch when pinch-zoom visualViewport pan shifts a stationary finger off the held button', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push(url)
        return json({ ok: true })
      }
      if (url.endsWith('/dispatch')) return json(manualLane())
      return json({ appeals: [anchoredAppeal()] })
    })

    const origVV = Object.getOwnPropertyDescriptor(window, 'visualViewport')
    const vvListeners = new Map<string, Set<EventListener>>()
    let vvOffsetTop = 0
    const fakeVV = {
      get offsetLeft() { return 0 },
      get offsetTop() { return vvOffsetTop },
      get width() { return 460 },
      get height() { return 400 },
      get scale() { return 2 },
      addEventListener(type: string, fn: EventListener) {
        if (!vvListeners.has(type)) vvListeners.set(type, new Set())
        vvListeners.get(type)!.add(fn)
      },
      removeEventListener(type: string, fn: EventListener) {
        vvListeners.get(type)?.delete(fn)
      },
      dispatch(type: string) {
        for (const fn of vvListeners.get(type) || []) fn(new Event(type))
      },
    }
    Object.defineProperty(window, 'visualViewport', { configurable: true, value: fakeVV })

    try {
      const { container } = render(
        <MemoryHost>
          <Dispatch seat={SEAT} />
          <Appeals seat={SEAT} now={() => NOW.getTime()} />
        </MemoryHost>,
      )
      const manualSelect = await screen.findByLabelText('Outcome of manual path') as HTMLSelectElement
      fireEvent.change(manualSelect, { target: { value: 'unreachable' } })
      const dispatchBtn = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
        .find((el) => el.textContent?.includes('Hold to record manual path'))!

      const appealRow = await screen.findByRole('article')
      fireEvent.change(within(appealRow).getByRole('combobox'), { target: { value: 'covered' } })
      fireEvent.change(within(appealRow).getByLabelText(/Why this answer/i), { target: { value: 'Pinch-zoom pan check.' } })
      const appealBtn = within(appealRow).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

      vi.useFakeTimers({ now: NOW })

      for (const btn of [appealBtn, dispatchBtn]) {
        vvOffsetTop = 0
        // Button stays at layout coords y=200..260 (still fully inside vv 150..550 after pan!)
        const spy = vi.spyOn(btn, 'getBoundingClientRect').mockReturnValue({
          x: 100, y: 200, left: 100, top: 200, right: 300, bottom: 260, width: 200, height: 60, toJSON: () => ({}),
        } as DOMRect)

        fireEvent.pointerDown(btn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 230 })
        expect(btn.classList.contains('holding')).toBe(true)
        await act(async () => { await vi.advanceTimersByTimeAsync(200) })

        // Pinch-zoom visualViewport pans +150px without moving layout rect or firing pointermove!
        vvOffsetTop = 150
        act(() => { fakeVV.dispatch('scroll') })
        expect(btn.classList.contains('holding')).toBe(false)
        await act(async () => { await vi.advanceTimersByTimeAsync(1000) })
        expect(posts).toHaveLength(0)

        // Also check coalesced pan without vv scroll event before 900ms: commit() MUST abort!
        vvOffsetTop = 0
        fireEvent.pointerDown(btn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 230 })
        expect(btn.classList.contains('holding')).toBe(true)
        await act(async () => { await vi.advanceTimersByTimeAsync(300) })
        vvOffsetTop = 150
        await act(async () => { await vi.advanceTimersByTimeAsync(700) })
        expect(posts).toHaveLength(0)
        spy.mockRestore()
      }
    } finally {
      if (origVV) Object.defineProperty(window, 'visualViewport', origVV)
      else delete (window as unknown as Record<string, unknown>).visualViewport
    }
  })

  it('[R14 P1-3] does not clear displaced-field guard on stale horizontal wheel(deltaX=1, deltaY=0) followed by vertical programmatic scroll or window.resize in BOTH Appeals and Dispatch', async () => {
    const appealPosts: string[] = []
    const dispatchPosts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/api/console/appeals')) return json({ appeals: [anchoredAppeal()] })
      if (url.endsWith('/api/console/dispatch')) return json(manualLane())
      if (url.includes('/answer') && init?.method === 'POST') {
        appealPosts.push(url)
        return json({ detail: 'Stale 409.' }, 409)
      }
      if (url.includes('/manual-fallback') && init?.method === 'POST') {
        dispatchPosts.push(url)
        return json({ detail: 'Stale 409.' }, 409)
      }
      throw new Error(`unexpected ${url}`)
    })

    const origScrollY = Object.getOwnPropertyDescriptor(window, 'scrollY')
    const origScrollX = Object.getOwnPropertyDescriptor(window, 'scrollX')
    let curScrollY = 100
    const curScrollX = 0
    Object.defineProperty(window, 'scrollY', { configurable: true, get: () => curScrollY })
    Object.defineProperty(window, 'scrollX', { configurable: true, get: () => curScrollX })

    try {
      const { container } = render(
        <MemoryHost>
          <Appeals seat={SEAT} now={() => NOW.getTime()} />
          <Dispatch seat={SEAT} />
        </MemoryHost>,
      )
      const row = await screen.findByRole('article')
      const manualSelect = await screen.findByLabelText('Outcome of manual path') as HTMLSelectElement
      vi.useFakeTimers({ now: NOW })

      // 1. Appeals: 409 shifts Hold over old reason -> horizontal wheel(deltaX=1, deltaY=0) + vertical programmatic scroll + resize MUST NOT clear guard!
      const appealReason = within(row).getByLabelText(/Why this answer/i) as HTMLInputElement
      fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
      fireEvent.change(appealReason, { target: { value: 'Cross-axis wheel check.' } })
      const appealHold = within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement
      vi.spyOn(appealReason, 'getBoundingClientRect').mockReturnValue({
        x: 120, y: 600, left: 120, top: 600, right: 350, bottom: 644, width: 230, height: 44, toJSON: () => ({}),
      } as DOMRect)
      let appealHoldRect: DOMRect = {
        x: 120, y: 654, left: 120, top: 654, right: 320, bottom: 710, width: 200, height: 56, toJSON: () => ({}),
      } as DOMRect
      vi.spyOn(appealHold, 'getBoundingClientRect').mockImplementation(() => appealHoldRect)

      fireEvent.pointerDown(appealHold, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 680 })
      await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
      fireEvent.pointerUp(appealHold, { pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 680 })
      curScrollY = 145
      appealHoldRect = {
        x: 120, y: 609, left: 120, top: 609, right: 320, bottom: 665, width: 200, height: 56, toJSON: () => ({}),
      } as DOMRect
      await act(async () => {
        for (let i = 0; i < 8; i++) await Promise.resolve()
      })
      expect(appealPosts).toHaveLength(1)

      const refreshedAppealHold = within(screen.getByRole('article')).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement
      vi.spyOn(refreshedAppealHold, 'getBoundingClientRect').mockImplementation(() => appealHoldRect)

      // Horizontal wheel (deltaX=1, deltaY=0), then 50ms later a vertical programmatic scroll (scrollY += 20) + resize!
      act(() => {
        window.dispatchEvent(new WheelEvent('wheel', { deltaX: 1, deltaY: 0, clientX: 200, clientY: 630 }))
      })
      await act(async () => { await vi.advanceTimersByTimeAsync(50) })
      curScrollY = 165
      act(() => {
        window.dispatchEvent(new Event('scroll'))
        window.dispatchEvent(new Event('resize'))
      })
      fireEvent.pointerDown(refreshedAppealHold, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 630 })
      expect(refreshedAppealHold.classList.contains('holding')).toBe(false)

      // 2. Dispatch: same cross-axis wheel + vertical programmatic scroll + resize MUST NOT clear guard!
      fireEvent.change(manualSelect, { target: { value: 'unreachable' } })
      const manualHold = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
        .find((el) => el.textContent?.includes('Hold to record manual path'))!
      vi.spyOn(manualSelect, 'getBoundingClientRect').mockReturnValue({
        x: 120, y: 500, left: 120, top: 500, right: 350, bottom: 544, width: 230, height: 44, toJSON: () => ({}),
      } as DOMRect)
      let manualHoldRect: DOMRect = {
        x: 120, y: 554, left: 120, top: 554, right: 320, bottom: 604, width: 200, height: 50, toJSON: () => ({}),
      } as DOMRect
      vi.spyOn(manualHold, 'getBoundingClientRect').mockImplementation(() => manualHoldRect)

      await act(async () => { await vi.advanceTimersByTimeAsync(500) })
      fireEvent.pointerDown(manualHold, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 575 })
      await act(async () => { await vi.advanceTimersByTimeAsync(DISPATCH_HOLD_MS) })
      fireEvent.pointerUp(manualHold, { pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 575 })
      curScrollY = 210
      manualHoldRect = {
        x: 120, y: 509, left: 120, top: 509, right: 320, bottom: 559, width: 200, height: 50, toJSON: () => ({}),
      } as DOMRect
      await act(async () => {
        for (let i = 0; i < 6; i++) await Promise.resolve()
      })
      expect(dispatchPosts).toHaveLength(1)

      act(() => {
        window.dispatchEvent(new WheelEvent('wheel', { deltaX: 1, deltaY: 0, clientX: 200, clientY: 530 }))
      })
      await act(async () => { await vi.advanceTimersByTimeAsync(50) })
      curScrollY = 230
      act(() => {
        window.dispatchEvent(new Event('scroll'))
        window.dispatchEvent(new Event('resize'))
      })
      fireEvent.pointerDown(manualHold, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 530 })
      expect(manualHold.classList.contains('holding')).toBe(false)
    } finally {
      if (origScrollY) Object.defineProperty(window, 'scrollY', origScrollY)
      else delete (window as unknown as Record<string, unknown>).scrollY
      if (origScrollX) Object.defineProperty(window, 'scrollX', origScrollX)
      else delete (window as unknown as Record<string, unknown>).scrollX
    }
  })

  it('[R15 P1-PaddingAndCliff] allows 2px-12px outer padding clip when label text is readable, ignores .holdring, and has no 300px/301px width cliff in BOTH Appeals and Dispatch', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push(url)
        return json({ detail: 'Retry 503.' }, 503)
      }
      if (url.endsWith('/dispatch')) return json(manualLane())
      return json({ appeals: [anchoredAppeal()] })
    })

    const origInnerWidth = Object.getOwnPropertyDescriptor(window, 'innerWidth')
    Object.defineProperty(window, 'innerWidth', { configurable: true, get: () => 300 })

    try {
      const { container } = render(
        <MemoryHost>
          <Dispatch seat={SEAT} />
          <Appeals seat={SEAT} now={() => NOW.getTime()} />
        </MemoryHost>,
      )
      const manualSelect = await screen.findByLabelText('Outcome of manual path') as HTMLSelectElement
      fireEvent.change(manualSelect, { target: { value: 'unreachable' } })
      const dispatchBtn = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
        .find((el) => el.textContent?.includes('Hold to record manual path'))!

      const appealRow = await screen.findByRole('article')
      fireEvent.change(within(appealRow).getByRole('combobox'), { target: { value: 'covered' } })
      fireEvent.change(within(appealRow).getByLabelText(/Why this answer/i), { target: { value: 'Padding clip check.' } })
      const appealBtn = within(appealRow).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

      vi.useFakeTimers({ now: NOW })

      for (const btn of [appealBtn, dispatchBtn]) {
        const before = posts.length
        // 1. Button outer padding (61px tall) clipped by 10px at top (top=-10, bottom=51) while label text is fully visible inside vp!
        const spy = vi.spyOn(btn, 'getBoundingClientRect').mockReturnValue({
          x: 10, y: -10, left: 10, top: -10, right: 210, bottom: 51, width: 200, height: 61, toJSON: () => ({}),
        } as DOMRect)
        btn.focus()
        fireEvent.keyDown(btn, { key: ' ' })
        await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS + 50) })
        await act(async () => { for (let i = 0; i < 6; i++) await Promise.resolve() })
        expect(posts.length).toBe(before + 1)

        // 2. No 300px/301px cliff (vpW = 300): at overlapX = 240, BOTH rectW=300 AND rectW=301 MUST commit!
        await act(async () => { await vi.advanceTimersByTimeAsync(500) })
        spy.mockReturnValue({
          x: 60, y: 100, left: 60, top: 100, right: 360, bottom: 161, width: 300, height: 61, toJSON: () => ({}),
        } as DOMRect)
        fireEvent.keyDown(btn, { key: ' ' })
        await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS + 50) })
        await act(async () => { for (let i = 0; i < 6; i++) await Promise.resolve() })
        expect(posts.length).toBe(before + 2)

        await act(async () => { await vi.advanceTimersByTimeAsync(500) })
        spy.mockReturnValue({
          x: 60, y: 100, left: 60, top: 100, right: 361, bottom: 161, width: 301, height: 61, toJSON: () => ({}),
        } as DOMRect)
        fireEvent.keyDown(btn, { key: ' ' })
        await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS + 50) })
        await act(async () => { for (let i = 0; i < 6; i++) await Promise.resolve() })
        expect(posts.length).toBe(before + 3)

        // 3. Conversely, at overlapX = 120 (only 40% of 300px viewport), BOTH rectW=300 AND rectW=301 MUST abort continuously (no cliff)!
        await act(async () => { await vi.advanceTimersByTimeAsync(500) })
        spy.mockReturnValue({
          x: 180, y: 100, left: 180, top: 100, right: 481, bottom: 161, width: 301, height: 61, toJSON: () => ({}),
        } as DOMRect)
        fireEvent.keyDown(btn, { key: ' ' })
        await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS + 50) })
        expect(posts.length).toBe(before + 3)
        spy.mockRestore()
      }
    } finally {
      if (origInnerWidth) Object.defineProperty(window, 'innerWidth', origInnerWidth)
      else delete (window as unknown as Record<string, unknown>).innerWidth
    }
  })

  it('[R15 P2-1] preserves Rect A, pre-scroll Rect B, AND post-scroll Rect B_scrolled across Cancel-focused resize -> scroll -> resize', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    vi.useFakeTimers({ now: NOW })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'All three Cancel rects.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    const cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement
    let cancelRect: DOMRect = {
      x: 309, y: 650, left: 309, top: 650, right: 401, bottom: 694, width: 92, height: 44, toJSON: () => ({}),
    } as DOMRect
    vi.spyOn(cancelBtn, 'getBoundingClientRect').mockImplementation(() => cancelRect)
    cancelBtn.focus()

    // Resize #1: Rect A (650..694) -> Rect B (580..624)
    cancelRect = { x: 309, y: 580, left: 309, top: 580, right: 401, bottom: 624, width: 92, height: 44, toJSON: () => ({}) } as DOMRect
    act(() => { window.dispatchEvent(new Event('resize')) })
    // Cancel-focused scroll: Rect B (580..624) -> Rect B_scrolled (450..494)
    cancelRect = { x: 309, y: 450, left: 309, top: 450, right: 401, bottom: 494, width: 92, height: 44, toJSON: () => ({}) } as DOMRect
    act(() => { window.dispatchEvent(new Event('scroll')) })
    // Resize #2: Rect B_scrolled (450..494) -> Rect C (510..554)
    cancelRect = { x: 160, y: 510, left: 160, top: 510, right: 252, bottom: 554, width: 92, height: 44, toJSON: () => ({}) } as DOMRect
    act(() => { window.dispatchEvent(new Event('resize')) })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })

    // Pre-scroll Rect B (350, 600) MUST ALSO be blocked (not skipped by Cancel-focused scroll early return)!
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 600 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 600 })
    fireEvent.click(confirmBtn, { clientX: 350, clientY: 600 })
    expect(posts).toHaveLength(0)

    // AND Rect B_scrolled (350, 470) AND Rect A (350, 670) MUST ALSO stay blocked!
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 470 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 350, clientY: 470 })
    fireEvent.click(confirmBtn, { clientX: 350, clientY: 470 })
    expect(posts).toHaveLength(0)
  })

  it('[R15 P2-2] ignores ctrlKey pinch-zoom wheel events and checks unscaled axis displacement (>0.5px) in BOTH Appeals and Dispatch', async () => {
    const appealPosts: string[] = []
    const dispatchPosts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/api/console/appeals')) return json({ appeals: [anchoredAppeal()] })
      if (url.endsWith('/api/console/dispatch')) return json(manualLane())
      if (url.includes('/answer') && init?.method === 'POST') {
        appealPosts.push(url)
        return json({ detail: 'Stale 409.' }, 409)
      }
      if (url.includes('/manual-fallback') && init?.method === 'POST') {
        dispatchPosts.push(url)
        return json({ detail: 'Stale 409.' }, 409)
      }
      throw new Error(`unexpected ${url}`)
    })

    const origScrollY = Object.getOwnPropertyDescriptor(window, 'scrollY')
    let curScrollY = 100
    Object.defineProperty(window, 'scrollY', { configurable: true, get: () => curScrollY })

    try {
      const { container } = render(
        <MemoryHost>
          <Appeals seat={SEAT} now={() => NOW.getTime()} />
          <Dispatch seat={SEAT} />
        </MemoryHost>,
      )
      const row = await screen.findByRole('article')
      const manualSelect = await screen.findByLabelText('Outcome of manual path') as HTMLSelectElement
      vi.useFakeTimers({ now: NOW })

      // 1. Appeals: 409 refusal + ctrlKey pinch-zoom wheel + scroll MUST NOT clear displaced guard!
      const appealReason = within(row).getByLabelText(/Why this answer/i) as HTMLInputElement
      fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
      fireEvent.change(appealReason, { target: { value: 'Ctrl wheel check.' } })
      const appealHold = within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement
      vi.spyOn(appealReason, 'getBoundingClientRect').mockReturnValue({
        x: 120, y: 600, left: 120, top: 600, right: 350, bottom: 644, width: 230, height: 44, toJSON: () => ({}),
      } as DOMRect)
      let appealHoldRect: DOMRect = {
        x: 120, y: 654, left: 120, top: 654, right: 320, bottom: 710, width: 200, height: 56, toJSON: () => ({}),
      } as DOMRect
      vi.spyOn(appealHold, 'getBoundingClientRect').mockImplementation(() => appealHoldRect)

      fireEvent.pointerDown(appealHold, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 680 })
      await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS) })
      fireEvent.pointerUp(appealHold, { pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 680 })
      curScrollY = 145
      appealHoldRect = {
        x: 120, y: 609, left: 120, top: 609, right: 320, bottom: 665, width: 200, height: 56, toJSON: () => ({}),
      } as DOMRect
      await act(async () => { for (let i = 0; i < 8; i++) await Promise.resolve() })
      expect(appealPosts).toHaveLength(1)

      const refreshedAppealHold = within(screen.getByRole('article')).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement
      vi.spyOn(refreshedAppealHold, 'getBoundingClientRect').mockImplementation(() => appealHoldRect)

      // ctrlKey pinch-zoom wheel + scroll MUST NOT clear guard!
      act(() => {
        window.dispatchEvent(new WheelEvent('wheel', { ctrlKey: true, deltaY: 80, clientX: 200, clientY: 630 }))
        curScrollY = 165
        window.dispatchEvent(new Event('scroll'))
      })
      fireEvent.pointerDown(refreshedAppealHold, { button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 630 })
      expect(refreshedAppealHold.classList.contains('holding')).toBe(false)

      // 2. Dispatch: same ctrlKey pinch-zoom wheel + scroll MUST NOT clear guard!
      fireEvent.change(manualSelect, { target: { value: 'unreachable' } })
      const manualHold = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
        .find((el) => el.textContent?.includes('Hold to record manual path'))!
      vi.spyOn(manualSelect, 'getBoundingClientRect').mockReturnValue({
        x: 120, y: 500, left: 120, top: 500, right: 350, bottom: 544, width: 230, height: 44, toJSON: () => ({}),
      } as DOMRect)
      let manualHoldRect: DOMRect = {
        x: 120, y: 554, left: 120, top: 554, right: 320, bottom: 604, width: 200, height: 50, toJSON: () => ({}),
      } as DOMRect
      vi.spyOn(manualHold, 'getBoundingClientRect').mockImplementation(() => manualHoldRect)

      await act(async () => { await vi.advanceTimersByTimeAsync(500) })
      fireEvent.pointerDown(manualHold, { button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 575 })
      await act(async () => { await vi.advanceTimersByTimeAsync(DISPATCH_HOLD_MS) })
      fireEvent.pointerUp(manualHold, { pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 575 })
      curScrollY = 210
      manualHoldRect = {
        x: 120, y: 509, left: 120, top: 509, right: 320, bottom: 559, width: 200, height: 50, toJSON: () => ({}),
      } as DOMRect
      await act(async () => { for (let i = 0; i < 6; i++) await Promise.resolve() })
      expect(dispatchPosts).toHaveLength(1)

      act(() => {
        window.dispatchEvent(new WheelEvent('wheel', { ctrlKey: true, deltaY: 80, clientX: 200, clientY: 530 }))
        curScrollY = 230
        window.dispatchEvent(new Event('scroll'))
      })
      fireEvent.pointerDown(manualHold, { button: 0, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 530 })
      expect(manualHold.classList.contains('holding')).toBe(false)
    } finally {
      if (origScrollY) Object.defineProperty(window, 'scrollY', origScrollY)
      else delete (window as unknown as Record<string, unknown>).scrollY
    }
  })

  it('[R15 P2-3] falls back cleanly when visualViewport has NaN/undefined offsetLeft/offsetTop/width/height so holds never deadlock in BOTH Appeals and Dispatch', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push(url)
        return json({ ok: true })
      }
      if (url.endsWith('/dispatch')) return json(manualLane())
      return json({ appeals: [anchoredAppeal()] })
    })

    const origVV = Object.getOwnPropertyDescriptor(window, 'visualViewport')
    Object.defineProperty(window, 'visualViewport', {
      configurable: true,
      value: {
        width: 920,
        height: 760,
        offsetLeft: Number.NaN,
        offsetTop: Number.NaN,
        scale: Number.NaN,
        addEventListener() {},
        removeEventListener() {},
      },
    })

    try {
      const { container } = render(
        <MemoryHost>
          <Dispatch seat={SEAT} />
          <Appeals seat={SEAT} now={() => NOW.getTime()} />
        </MemoryHost>,
      )
      const manualSelect = await screen.findByLabelText('Outcome of manual path') as HTMLSelectElement
      fireEvent.change(manualSelect, { target: { value: 'unreachable' } })
      const dispatchBtn = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
        .find((el) => el.textContent?.includes('Hold to record manual path'))!

      const appealRow = await screen.findByRole('article')
      fireEvent.change(within(appealRow).getByRole('combobox'), { target: { value: 'covered' } })
      fireEvent.change(within(appealRow).getByLabelText(/Why this answer/i), { target: { value: 'NaN visualViewport check.' } })
      const appealBtn = within(appealRow).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

      vi.useFakeTimers({ now: NOW })

      for (const btn of [appealBtn, dispatchBtn]) {
        const before = posts.length
        const spy = vi.spyOn(btn, 'getBoundingClientRect').mockReturnValue({
          x: 120, y: 200, left: 120, top: 200, right: 320, bottom: 261, width: 200, height: 61, toJSON: () => ({}),
        } as DOMRect)
        fireEvent.pointerDown(btn, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 200, clientY: 230 })
        await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS + 50) })
        await act(async () => { for (let i = 0; i < 6; i++) await Promise.resolve() })
        expect(posts.length).toBe(before + 1)
        spy.mockRestore()
      }
    } finally {
      if (origVV) Object.defineProperty(window, 'visualViewport', origVV)
      else delete (window as unknown as Record<string, unknown>).visualViewport
    }
  })

  it('[R15 UI-CancelParked3s] keeps stationary parked mouse over displaced Cancel blocked past 3324ms while Cancel retains focus, while moving mouse to (990, 562) submits', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'handling_stands', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    vi.useFakeTimers({ now: NOW })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'handling_stands' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Cancel parked past 3s.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    const cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement

    // Cancel starts at y 543..591, x 860..950; user focuses Cancel and parks mouse at (907, 562)
    let cancelRect: DOMRect = {
      x: 860, y: 543, left: 860, top: 543, right: 950, bottom: 591, width: 90, height: 48, toJSON: () => ({}),
    } as DOMRect
    vi.spyOn(cancelBtn, 'getBoundingClientRect').mockImplementation(() => cancelRect)
    cancelBtn.focus()
    act(() => {
      const mv = new MouseEvent('pointermove', { bubbles: true, clientX: 907, clientY: 562 })
      Object.defineProperty(mv, 'pointerType', { value: 'mouse' })
      Object.defineProperty(mv, 'isPrimary', { value: true })
      window.dispatchEvent(mv)
    })

    // Wheel -65 scrolls Cancel down to y 608..656 while Confirm moves to y 530..592 under parked (907, 562)
    cancelRect = {
      x: 860, y: 608, left: 860, top: 608, right: 950, bottom: 656, width: 90, height: 48, toJSON: () => ({}),
    } as DOMRect
    act(() => { window.dispatchEvent(new Event('scroll')) })

    // At +767ms: stationary mouse click at (907, 562) blocked
    await act(async () => { await vi.advanceTimersByTimeAsync(767) })
    const pd1 = new MouseEvent('pointerdown', { bubbles: true, cancelable: true, button: 0, clientX: 907, clientY: 562 })
    Object.defineProperty(pd1, 'pointerId', { value: 1 })
    Object.defineProperty(pd1, 'pointerType', { value: 'mouse' })
    Object.defineProperty(pd1, 'isPrimary', { value: true })
    act(() => { confirmBtn.dispatchEvent(pd1) })
    expect(pd1.defaultPrevented).toBe(true)
    fireEvent.click(confirmBtn, { clientX: 907, clientY: 562 })
    expect(posts).toHaveLength(0)

    // At +3324ms (> 3000ms TTL!) while Cancel STILL retains focus and mouse stayed parked at (907, 562):
    // MUST STILL BE BLOCKED!
    await act(async () => { await vi.advanceTimersByTimeAsync(2557) })
    const pd2 = new MouseEvent('pointerdown', { bubbles: true, cancelable: true, button: 0, clientX: 907, clientY: 562 })
    Object.defineProperty(pd2, 'pointerId', { value: 2 })
    Object.defineProperty(pd2, 'pointerType', { value: 'mouse' })
    Object.defineProperty(pd2, 'isPrimary', { value: true })
    act(() => { confirmBtn.dispatchEvent(pd2) })
    expect(pd2.defaultPrevented).toBe(true)
    fireEvent.click(confirmBtn, { clientX: 907, clientY: 562 })
    expect(posts).toHaveLength(0)

    // Deliberately moving mouse away to a fresh target (990, 562) + waiting settle -> submits cleanly!
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    act(() => {
      const mvFresh = new MouseEvent('pointermove', { bubbles: true, clientX: 990, clientY: 562 })
      Object.defineProperty(mvFresh, 'pointerType', { value: 'mouse' })
      Object.defineProperty(mvFresh, 'isPrimary', { value: true })
      window.dispatchEvent(mvFresh)
    })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 3, pointerType: 'mouse', isPrimary: true, clientX: 990, clientY: 562 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 3, pointerType: 'mouse', isPrimary: true, clientX: 990, clientY: 562 })
    fireEvent.click(confirmBtn, { clientX: 990, clientY: 562 })
    await act(async () => { for (let i = 0; i < 6; i++) await Promise.resolve() })
    expect(posts).toHaveLength(1)
  })

  it('[R15 UI-OffscreenRefusalFocus] scrolls offscreen refusal message (y 750..770 in 920x744) into view on focus instead of calling preventScroll when only outer .escact is in view', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/api/console/appeals')) return json({ appeals: [anchoredAppeal()] })
      if (url.endsWith('/api/console/dispatch')) return json(manualLane())
      if (init?.method === 'POST') return json({ detail: 'Offscreen refusal check.' }, 409)
      throw new Error(`unexpected ${url}`)
    })

    const origInnerHeight = Object.getOwnPropertyDescriptor(window, 'innerHeight')
    const origFocus = HTMLElement.prototype.focus
    const focusCalls: Array<{ el: HTMLElement; options: FocusOptions | undefined }> = []
    Object.defineProperty(window, 'innerHeight', { configurable: true, get: () => 744 })

    try {
      const { container } = render(
        <MemoryHost>
          <Dispatch seat={SEAT} />
        </MemoryHost>,
      )
      const manualSelect = await screen.findByLabelText('Outcome of manual path') as HTMLSelectElement
      fireEvent.change(manualSelect, { target: { value: 'unreachable' } })
      const manualHold = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
        .find((el) => el.textContent?.includes('Hold to record manual path'))!
      const actGroup = manualHold.closest('.escact') as HTMLElement

      // Outer .escact intersects 0..744, while newly mounted p.refused sits offscreen at y 750..770!
      vi.spyOn(actGroup, 'getBoundingClientRect').mockReturnValue({
        x: 20, y: 500, left: 20, top: 500, right: 900, bottom: 770, width: 880, height: 270, toJSON: () => ({}),
      } as DOMRect)
      const origGetRect = HTMLElement.prototype.getBoundingClientRect
      const rectSpy = vi.spyOn(HTMLElement.prototype, 'getBoundingClientRect').mockImplementation(function (this: HTMLElement) {
        if (this.matches && this.matches('p.refused')) {
          return { x: 20, y: 750, left: 20, top: 750, right: 500, bottom: 770, width: 480, height: 20, toJSON: () => ({}) } as DOMRect
        }
        return origGetRect.call(this)
      })
      const focusSpy = vi.spyOn(HTMLElement.prototype, 'focus').mockImplementation(function (this: HTMLElement, options?: FocusOptions) {
        focusCalls.push({ el: this, options })
        return origFocus.call(this, options)
      })

      try {
        vi.useFakeTimers({ now: NOW })
        manualSelect.focus()
        fireEvent.pointerDown(manualHold, { button: 0, pointerId: 1, pointerType: 'touch', isPrimary: true, clientX: 215, clientY: 706 })
        await act(async () => { await vi.advanceTimersByTimeAsync(DISPATCH_HOLD_MS) })
        await act(async () => { for (let i = 0; i < 6; i++) await Promise.resolve() })

        const refusalFocus = focusCalls.find((c) => c.el.matches('p.refused'))
        expect(refusalFocus).toBeDefined()
        expect(refusalFocus?.options?.preventScroll).not.toBe(true)
      } finally {
        rectSpy.mockRestore()
        focusSpy.mockRestore()
      }
    } finally {
      if (origInnerHeight) Object.defineProperty(window, 'innerHeight', origInnerHeight)
      else delete (window as unknown as Record<string, unknown>).innerHeight
    }
  })

  it('[R16 P1-1] supports 3x mobile left-edge zoom (108px of 130px vp) and 400% oversized buttons (420px of 800px vp) while still aborting 32px partial label slips in BOTH Appeals and Dispatch', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push(url)
        return json({ detail: 'Retry 503.' }, 503)
      }
      if (url.endsWith('/dispatch')) return json(manualLane())
      return json({ appeals: [anchoredAppeal()] })
    })

    const origVV = Object.getOwnPropertyDescriptor(window, 'visualViewport')
    let vvW = 130
    let vvH = 300
    Object.defineProperty(window, 'visualViewport', {
      configurable: true,
      value: {
        get width() { return vvW },
        get height() { return vvH },
        offsetLeft: 0,
        offsetTop: 0,
        scale: 3,
      },
    })

    try {
      const { container } = render(
        <MemoryHost>
          <Dispatch seat={SEAT} />
          <Appeals seat={SEAT} now={() => NOW.getTime()} />
        </MemoryHost>,
      )
      const manualSelect = await screen.findByLabelText('Outcome of manual path') as HTMLSelectElement
      fireEvent.change(manualSelect, { target: { value: 'unreachable' } })
      const dispatchBtn = [...container.querySelectorAll<HTMLButtonElement>('.signhold')]
        .find((el) => el.textContent?.includes('Hold to record manual path'))!

      const appealRow = await screen.findByRole('article')
      fireEvent.change(within(appealRow).getByRole('combobox'), { target: { value: 'covered' } })
      fireEvent.change(within(appealRow).getByLabelText(/Why this answer/i), { target: { value: '3x zoom check.' } })
      const appealBtn = within(appealRow).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

      vi.useFakeTimers({ now: NOW })

      for (const btn of [appealBtn, dispatchBtn]) {
        const before = posts.length
        // 1. 3x mobile zoom: vpW=130, button left=22 (22px left padding/margin), width=240 -> overlapX=108px (>= 65px = 50% of vpW) -> MUST commit!
        //    (Also verifies [P2-1] stubbed visualViewport without addEventListener/removeEventListener never throws!)
        vvW = 130
        vvH = 300
        const spy = vi.spyOn(btn, 'getBoundingClientRect').mockReturnValue({
          x: 22, y: 80, left: 22, top: 80, right: 262, bottom: 141, width: 240, height: 61, toJSON: () => ({}),
        } as DOMRect)
        btn.focus()
        fireEvent.keyDown(btn, { key: ' ' })
        await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS + 50) })
        await act(async () => { for (let i = 0; i < 6; i++) await Promise.resolve() })
        expect(posts.length).toBe(before + 1)

        // 2. Partial "swer"-only slip (overlapX = 32px < 65px) -> MUST abort!
        await act(async () => { await vi.advanceTimersByTimeAsync(500) })
        spy.mockReturnValue({
          x: -208, y: 80, left: -208, top: 80, right: 32, bottom: 141, width: 240, height: 61, toJSON: () => ({}),
        } as DOMRect)
        fireEvent.keyDown(btn, { key: ' ' })
        await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS + 50) })
        expect(posts.length).toBe(before + 1)

        // 3. 400% oversized button (vpH=800, rectH=900, overlapY=420px >= 400px) -> MUST commit!
        await act(async () => { await vi.advanceTimersByTimeAsync(500) })
        vvW = 800
        vvH = 800
        spy.mockReturnValue({
          x: 20, y: 380, left: 20, top: 380, right: 320, bottom: 1280, width: 300, height: 900, toJSON: () => ({}),
        } as DOMRect)
        fireEvent.keyDown(btn, { key: ' ' })
        await act(async () => { await vi.advanceTimersByTimeAsync(APPEALS_HOLD_MS + 50) })
        await act(async () => { for (let i = 0; i < 6; i++) await Promise.resolve() })
        expect(posts.length).toBe(before + 2)
        spy.mockRestore()
      }
    } finally {
      if (origVV) Object.defineProperty(window, 'visualViewport', origVV)
      else delete (window as unknown as Record<string, unknown>).visualViewport
    }
  })

  it('[R16 P1-2] does not pin intermediate smooth drag-resize Rect B into cancelDisplacedNonTouchRef while Cancel has focus so clicking Confirm at Rect B succeeds', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    vi.useFakeTimers({ now: NOW })
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByLabelText(/Why this answer/i), { target: { value: 'Smooth drag Cancel focus.' } })
    const holdBtn = within(row).getByRole('button', { name: /Hold to record this answer/ })

    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ }) as HTMLButtonElement
    const cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement

    // Smooth drag-resize while Cancel has focus: Rect A (650..694) -> Rect B (580..624, t=0) -> Rect C (510..554, t=40ms)
    let cancelRect: DOMRect = {
      x: 309, y: 650, left: 309, top: 650, right: 401, bottom: 694, width: 92, height: 44, toJSON: () => ({}),
    } as DOMRect
    vi.spyOn(cancelBtn, 'getBoundingClientRect').mockImplementation(() => cancelRect)
    cancelBtn.focus()
    act(() => {
      const mv = new MouseEvent('pointermove', { bubbles: true, clientX: 350, clientY: 670 })
      Object.defineProperty(mv, 'pointerType', { value: 'mouse' })
      Object.defineProperty(mv, 'isPrimary', { value: true })
      window.dispatchEvent(mv)
    })

    cancelRect = { x: 309, y: 580, left: 309, top: 580, right: 401, bottom: 624, width: 92, height: 44, toJSON: () => ({}) } as DOMRect
    act(() => { window.dispatchEvent(new Event('resize')) })
    await act(async () => { await vi.advanceTimersByTimeAsync(40) })
    cancelRect = { x: 309, y: 510, left: 309, top: 510, right: 401, bottom: 554, width: 92, height: 44, toJSON: () => ({}) } as DOMRect
    act(() => { window.dispatchEvent(new Event('resize')) })

    // 5s later: moving mouse deliberately to intermediate Rect B (350, 600) and clicking Confirm MUST NOT be deadlocked!
    await act(async () => { await vi.advanceTimersByTimeAsync(5000) })
    act(() => {
      const mvB = new MouseEvent('pointermove', { bubbles: true, clientX: 350, clientY: 600 })
      Object.defineProperty(mvB, 'pointerType', { value: 'mouse' })
      Object.defineProperty(mvB, 'isPrimary', { value: true })
      window.dispatchEvent(mvB)
    })
    fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 350, clientY: 600 })
    fireEvent.pointerUp(confirmBtn, { pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: 350, clientY: 600 })
    fireEvent.click(confirmBtn, { clientX: 350, clientY: 600 })
    await act(async () => { for (let i = 0; i < 6; i++) await Promise.resolve() })
    expect(posts).toHaveLength(1)
  })
})
