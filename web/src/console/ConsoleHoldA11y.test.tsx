// Seam 4 (PR 4A, issue 563 audit): accessible two-press confirm (issue 961) on
// Dispatch and RecordRequests, confirm-step blur stability on Safari/Firefox
// and keyboard activation, and session-scoped useInFlight lock on
// RecordRequests. Fictional data only.
import { useState } from 'react'
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Dispatch, HOLD_MS as DISPATCH_HOLD_MS, type OpenDispatch } from './Dispatch'
import { RecordRequests } from './RecordRequests'
import { Drafts, useSeatMemory } from './session'

const NOW = new Date('2026-11-30T12:00:00.000Z')
const AT = '2026-11-30T11:00:00.000Z'
const DUE = '2026-11-30T11:30:00.000Z'

const SEAT = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const SHIELD = { handle: 'shield-officer', display_name: 'Shield Officer' }

const CARD = 'eeeeeeee-0000-4000-8000-000000000001'
const CARD_2 = 'eeeeeeee-0000-4000-8000-000000000002'
const CARD_3 = 'eeeeeeee-0000-4000-8000-000000000003'
const TASK_1 = 'bbbbbbbb-0000-4000-8000-000000000001'
const PAGE_1 = 'cccccccc-0000-4000-8000-000000000001'
const ASSIGN_MINE = 'dddddddd-0000-4000-8000-000000000001'
const ASSIGN_THEIRS = 'dddddddd-0000-4000-8000-000000000002'
const REQ_1 = 'a1a1a1a1-0000-4000-8000-000000000001'
const FLOOD_1 = 'f1f1f1f1-0000-4000-8000-000000000001'

const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })

const settle = () => act(async () => { await vi.advanceTimersByTimeAsync(0) })

const sampleDispatch = (): OpenDispatch => ({
  pages: [{
    page_id: PAGE_1,
    subject_kind: 'escalation_task',
    subject_id: TASK_1,
    card_id: CARD,
    contact_ref: 'oncall-night',
    channel: 'seam',
    sent_at: AT,
    ack_deadline: DUE,
    stale_sealed_at: null,
    manual_required_at: DUE,
  }],
  assignments: [
    { assignment_id: ASSIGN_MINE, card_id: CARD, assignee_ref: SEAT.handle, assigned_at: AT, ack_deadline: DUE },
    { assignment_id: ASSIGN_THEIRS, card_id: CARD_2, assignee_ref: 'facilities-day', assigned_at: AT, ack_deadline: DUE },
  ],
  follow_ups: [],
})

const sampleRecordListing = () => ({
  requests: [{
    request_id: REQ_1,
    reference: 'r1aaaaaa',
    created_at: AT,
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
    words: 'Fictional question about Alder Hall.',
    words_removed: false,
    tripwire: false,
    flood: null,
    folded_count: 0,
    folded: [],
  }],
  floods: [{
    flood_id: FLOOD_1,
    reference: 'f1cccccc',
    opened_at: AT,
    marked: 2,
    unanswered: 2,
  }],
  second_seat: true,
  reference_is: 'a reference for finding the request, never proof of identity',
})

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('seam 4A: two-press confirm (issue 961) across Dispatch', () => {
  it('commits page ack, manual fallback, assignment ack, on-behalf, reassign, and assign via two presses without holding, refusing ZWSP and keeping issue 1090 row names', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ ok: true })
      }
      return json(sampleDispatch())
    })

    render(<Dispatch seat={SEAT} />)
    await screen.findByRole('button', { name: new RegExp(`${TASK_1}.*Hold to acknowledge the page`) })
    vi.useFakeTimers({ now: NOW })

    // 1. AckPageAct: single click opens row-named step, does not post on press 1; Confirm posts once
    const ackPageHold = screen.getByRole('button', { name: new RegExp(`${TASK_1}.*Hold to acknowledge the page`) })
    fireEvent.click(ackPageHold)
    const ackPageStep = screen.getByRole('group', { name: new RegExp(`${TASK_1}.*Confirm: acknowledge the page`) })
    expect(document.activeElement).toBe(ackPageStep)
    expect(posts).toEqual([])
    const ackCancel = within(ackPageStep).getByRole('button', { name: 'Cancel' })
    expect(ackCancel.hasAttribute('aria-labelledby')).toBe(false)
    expect(ackCancel.hasAttribute('aria-describedby')).toBe(false)
    fireEvent.click(within(ackPageStep).getByRole('button', { name: new RegExp(`${TASK_1}.*Confirm: acknowledge the page`) }))
    await settle()
    expect(posts[0]).toEqual({ url: `/api/console/pages/${PAGE_1}/acknowledge`, body: {} })

    // 2. ManualFallbackAct via click + Confirm
    fireEvent.change(screen.getByLabelText(new RegExp(`${TASK_1}.*Outcome of manual path`)), { target: { value: 'attempted' } })
    fireEvent.click(screen.getByRole('button', { name: new RegExp(`${TASK_1}.*Hold to record manual path`) }))
    const manualStep = screen.getByRole('group', { name: new RegExp(`${TASK_1}.*Confirm: record manual path`) })
    fireEvent.click(within(manualStep).getByRole('button', { name: new RegExp(`${TASK_1}.*Confirm: record manual path`) }))
    await settle()
    expect(posts[1]).toEqual({ url: `/api/console/pages/${PAGE_1}/manual-fallback`, body: { outcome: 'attempted' } })

    // 3. AckAssignmentAct via Enter + Confirm
    const ackAssignHold = screen.getByRole('button', { name: new RegExp(`${CARD}.*Hold to acknowledge the assignment`) })
    fireEvent.keyDown(ackAssignHold, { key: 'Enter' })
    const ackAssignStep = screen.getByRole('group', { name: new RegExp(`${CARD}.*Confirm: acknowledge the assignment`) })
    fireEvent.click(within(ackAssignStep).getByRole('button', { name: new RegExp(`${CARD}.*Confirm: acknowledge the assignment`) }))
    await settle()
    expect(posts[2]).toEqual({ url: `/api/console/assignments/${ASSIGN_MINE}/acknowledge`, body: {} })

    // 4. OnBehalfAct: ZWSP opens nothing; visible reason commits via Enter + Confirm
    const behalfInput = screen.getByLabelText(new RegExp(`${CARD_2}.*Why you are closing this for`))
    const behalfHold = screen.getByRole('button', { name: new RegExp(`${CARD_2}.*Hold to close on their behalf`) })
    fireEvent.change(behalfInput, { target: { value: '\u200b' } })
    fireEvent.keyDown(behalfHold, { key: 'Enter' })
    expect(screen.queryByRole('group', { name: /Confirm: close on their behalf/ })).toBeNull()

    fireEvent.change(behalfInput, { target: { value: 'day seat is off shift' } })
    fireEvent.keyDown(behalfHold, { key: 'Enter' })
    const behalfStep = screen.getByRole('group', { name: new RegExp(`${CARD_2}.*Confirm: close on their behalf`) })
    fireEvent.click(within(behalfStep).getByRole('button', { name: new RegExp(`${CARD_2}.*Confirm: close on their behalf`) }))
    await settle()
    expect(posts[3]).toEqual({
      url: `/api/console/assignments/${ASSIGN_THEIRS}/acknowledge-on-behalf`,
      body: { reason: 'day seat is off shift' },
    })

    // 5. ReassignAct: ZWSP opens nothing; visible fields commit via click + Confirm
    const reassignSeat = screen.getByLabelText(new RegExp(`${CARD_2}.*The seat that takes it now`))
    const reassignReason = screen.getByLabelText(new RegExp(`${CARD_2}.*Why this passes to another seat`))
    const reassignHold = screen.getByRole('button', { name: new RegExp(`${CARD_2}.*Hold to reassign`) })
    fireEvent.change(reassignSeat, { target: { value: 'night-lead' } })
    fireEvent.change(reassignReason, { target: { value: '\u200b' } })
    fireEvent.click(reassignHold)
    expect(screen.queryByRole('group', { name: /Confirm: reassign/ })).toBeNull()

    fireEvent.change(reassignReason, { target: { value: 'shift handover' } })
    fireEvent.click(reassignHold)
    const reassignStep = screen.getByRole('group', { name: new RegExp(`${CARD_2}.*Confirm: reassign`) })
    fireEvent.click(within(reassignStep).getByRole('button', { name: new RegExp(`${CARD_2}.*Confirm: reassign`) }))
    await settle()
    expect(posts[4]).toEqual({
      url: `/api/console/assignments/${ASSIGN_THEIRS}/reassign`,
      body: { assignee_ref: 'night-lead', ack_minutes: 30, reason: 'shift handover' },
    })

    // 6. AssignAct (non-row form) via click + Confirm
    fireEvent.change(screen.getByLabelText('The card to assign, by its id'), { target: { value: CARD_3 } })
    fireEvent.change(screen.getByLabelText('The seat that takes it'), { target: { value: 'night-lead' } })
    fireEvent.click(screen.getByRole('button', { name: /Hold to assign the case/ }))
    const assignStep = screen.getByRole('group', { name: /Confirm: assign the case/ })
    fireEvent.click(within(assignStep).getByRole('button', { name: /Confirm: assign the case/ }))
    await settle()
    expect(posts[5]).toEqual({
      url: `/api/console/cards/${CARD_3}/assign`,
      body: { assignee_ref: 'night-lead', ack_minutes: 30 },
    })
  })

  it('Dispatch pointerleave after a completed hold does not swallow a later click', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push(url)
        return json({ detail: 'try again' }, 409)
      }
      return json(sampleDispatch())
    })

    render(<Dispatch seat={SEAT} />)
    const holdBtn = await screen.findByRole('button', { name: new RegExp(`${TASK_1}.*Hold to acknowledge the page`) })
    vi.useFakeTimers({ now: NOW })

    // Complete a pointer hold, then leave the button without firing a trailing click
    fireEvent.pointerDown(holdBtn)
    await act(async () => { await vi.advanceTimersByTimeAsync(DISPATCH_HOLD_MS) })
    await settle()
    expect(posts).toHaveLength(1)
    fireEvent.pointerLeave(holdBtn)

    // A later single click must open the confirm step immediately on the first click
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: new RegExp(`${TASK_1}.*Confirm: acknowledge the page`) })).not.toBeNull()
  })
})

describe('seam 4A: RecordRequests confirm-step blur stability and useInFlight lock', () => {
  it('survives Safari/Firefox non-focusing button mousedown and mouseup->blur->click race on Confirm and Cancel', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ answer_class: 'not_proved' })
      }
      return json(sampleRecordListing())
    })

    render(<RecordRequests seat={SHIELD} />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    vi.useFakeTimers({ now: NOW })

    const holdBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    // Cancel with Safari/Firefox relatedTarget === null blur
    fireEvent.click(holdBtn)
    const cancelStep = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const cancelBtn = within(cancelStep).getByRole('button', { name: 'Cancel' })
    fireEvent.pointerDown(cancelBtn)
    fireEvent.mouseDown(cancelBtn)
    fireEvent.blur(cancelStep, { relatedTarget: null })
    expect(screen.queryByRole('group', { name: /Confirm: record this answer/ })).not.toBeNull()
    fireEvent.pointerUp(cancelBtn)
    fireEvent.mouseUp(cancelBtn)
    fireEvent.click(cancelBtn)
    expect(screen.queryByRole('group', { name: /Confirm: record this answer/ })).toBeNull()
    expect(document.activeElement).toBe(holdBtn)
    expect(posts).toEqual([])

    // Confirm with mouseup -> synchronous blur(relatedTarget: null) -> click (touch/iOS Safari race)
    fireEvent.click(holdBtn)
    const confirmStep = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirmBtn = within(confirmStep).getByRole('button', { name: /Confirm: record this answer/ })
    fireEvent.pointerDown(confirmBtn)
    fireEvent.mouseDown(confirmBtn)
    fireEvent.pointerUp(confirmBtn)
    fireEvent.mouseUp(confirmBtn)
    fireEvent.blur(confirmStep, { relatedTarget: null })
    expect(screen.queryByRole('group', { name: /Confirm: record this answer/ })).not.toBeNull()
    fireEvent.click(confirmBtn)
    await settle()
    expect(posts).toEqual([{
      url: `/api/console/record-requests/${REQ_1}/answer`,
      body: { answer_class: 'not_proved' },
    }])
  })

  it('keyboard Confirm keeps step mounted and focus stable mid-flight (aria-disabled, not disabled), locks select & hold button, and returns focus on refusal', async () => {
    const posts: string[] = []
    let finishPost: ((r: Response) => void) | null = null
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push(url)
        return new Promise<Response>((resolve) => { finishPost = resolve })
      }
      return json(sampleRecordListing())
    })

    render(<RecordRequests seat={SHIELD} />)
    const article = await screen.findByRole('article')
    const select = within(article).getByLabelText('Answer') as HTMLSelectElement
    fireEvent.change(select, { target: { value: 'not_proved' } })
    vi.useFakeTimers({ now: NOW })

    const holdBtn = within(article).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement
    act(() => { holdBtn.focus() })
    fireEvent.keyDown(holdBtn, { key: 'Enter' })

    const step = screen.getByRole('group', { name: /Confirm: record this answer/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm: record this answer/ }) as HTMLButtonElement
    act(() => { confirmBtn.focus() })
    expect(document.activeElement).toBe(confirmBtn)

    fireEvent.click(confirmBtn)
    await settle()

    // Mid-flight invariants
    expect(posts).toHaveLength(1)
    expect(screen.queryByRole('group', { name: /Confirm: record this answer/ })).not.toBeNull()
    expect(confirmBtn.disabled).toBe(false)
    expect(confirmBtn.getAttribute('aria-disabled')).toBe('true')
    expect(document.activeElement).toBe(confirmBtn)
    expect(holdBtn.disabled).toBe(true)
    expect(select.disabled).toBe(true)

    // Blur mid-flight does not unmount the step
    fireEvent.blur(step, { relatedTarget: null })
    expect(screen.queryByRole('group', { name: /Confirm: record this answer/ })).not.toBeNull()

    // Re-activating Confirm while in flight sends nothing
    fireEvent.click(confirmBtn)
    await settle()
    expect(posts).toHaveLength(1)

    // Refusal settles -> step closes, controls unlock, focus returns to hold button
    finishPost!(json({ detail: 'already answered' }, 409))
    await settle()
    expect(screen.queryByRole('group', { name: /Confirm: record this answer/ })).toBeNull()
    expect(holdBtn.disabled).toBe(false)
    expect(select.disabled).toBe(false)
    expect(document.activeElement).toBe(holdBtn)
  })

  it('does not steal focus on refusal if the operator moved focus elsewhere while in flight', async () => {
    let finishPost: ((r: Response) => void) | null = null
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        return new Promise<Response>((resolve) => { finishPost = resolve })
      }
      return json(sampleRecordListing())
    })

    render(<><RecordRequests seat={SHIELD} /><button type="button">Other control</button></>)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    vi.useFakeTimers({ now: NOW })

    const holdBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })
    fireEvent.click(holdBtn)
    const confirmBtn = within(screen.getByRole('group', { name: /Confirm: record this answer/ }))
      .getByRole('button', { name: /Confirm: record this answer/ })
    fireEvent.click(confirmBtn)
    await settle()

    // Operator moves focus to another control while request is in flight
    const other = screen.getByRole('button', { name: 'Other control' })
    act(() => { other.focus() })
    expect(document.activeElement).toBe(other)

    finishPost!(json({ detail: 'conflict' }, 409))
    await settle()
    expect(document.activeElement).toBe(other)
  })

  it('RecordRequests wires useInFlight: an in-flight act survives remount under the seat memory and blocks concurrent double-submit', async () => {
    const posts: string[] = []
    let finishPost: ((r: Response) => void) | null = null
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push(url)
        return new Promise<Response>((resolve) => { finishPost = resolve })
      }
      return json(sampleRecordListing())
    })

    function Harness() {
      const store = useSeatMemory(SHIELD.handle)
      const [mountKey, setMountKey] = useState(0)
      return (
        <Drafts.Provider value={store}>
          <button type="button" onClick={() => setMountKey((k) => k + 1)}>Remount</button>
          <RecordRequests key={mountKey} seat={SHIELD} />
        </Drafts.Provider>
      )
    }

    render(<Harness />)
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByLabelText('Answer'), { target: { value: 'not_proved' } })
    fireEvent.click(within(article).getByRole('button', { name: /Hold to record this answer/ }))
    const confirm = within(screen.getByRole('group', { name: /Confirm: record this answer/ }))
      .getByRole('button', { name: /Confirm: record this answer/ })
    fireEvent.click(confirm)
    await waitFor(() => expect(posts).toHaveLength(1))

    // Remount RecordRequests while POST is still pending
    fireEvent.click(screen.getByRole('button', { name: 'Remount' }))
    const remountedArticle = await screen.findByRole('article')
    const remountedSelect = within(remountedArticle).getByLabelText('Answer') as HTMLSelectElement
    const remountedHold = within(remountedArticle).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement

    expect(remountedSelect.disabled).toBe(true)
    expect(remountedHold.disabled).toBe(true)
    fireEvent.click(remountedHold)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()
    expect(posts).toHaveLength(1)

    await act(async () => { finishPost!(json({ answer_class: 'not_proved' })) })
    await waitFor(() => expect(remountedSelect.disabled).toBe(false))
    expect(remountedSelect.value).toBe('')
  })
})
