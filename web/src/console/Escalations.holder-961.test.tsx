// Wave AF — Escalations.tsx: Journey B holder / ack_due surfacing (DD-001 /
// issue 1041 / issue 560) and Founder Ruling 961 "Two separate presses"
// accessible alternative to hold-to-sign.
//
// Written red-first against every named failure mode (H1–H6, R1–R6).
// Fictional handles, refs, and UUIDs only (`example.edu`, `555-01xx`).
import { act, cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { Escalations, HOLD_MS } from './Escalations'
import type { Escalation, OpenEscalations, Seat } from './Escalations'
import { Drafts, SeatMemoryScope, SessionEnds, useSeatMemory } from './session'

const NOW = new Date('2026-12-20T14:00:00.000Z')
const ago = (minutes: number) => new Date(NOW.getTime() - minutes * 60000).toISOString()
const ahead = (minutes: number) => new Date(NOW.getTime() + minutes * 60000).toISOString()

const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const OTHER_SEAT: Seat = { handle: 'r-okafor', display_name: 'R. Okafor' }
const NOTICE_1 = 'aaaaaaaa-0000-4000-8000-00000000af01'
const NOTICE_2 = 'aaaaaaaa-0000-4000-8000-00000000af02'
const TASK_1 = 'bbbbbbbb-0000-4000-8000-00000000af01'
const TASK_2 = 'bbbbbbbb-0000-4000-8000-00000000af02'
const HOLDING_1 = 'cccccccc-0000-4000-8000-00000000af01'
const HOLDING_2 = 'cccccccc-0000-4000-8000-00000000af02'

const WCAG_22_AA_TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']

function esc(over: Partial<Escalation> = {}): Escalation {
  return {
    task_id: TASK_1,
    member_ref: 'member-cadwell-a1',
    notice_id: NOTICE_1,
    reason: 'dispatch_expired',
    high_need: false,
    opened_at: ago(40),
    notice_owner_ref: 'duty-safety-lead',
    notice_urgency: 'urgent',
    notice_harm_correction: false,
    notice_state: 'dispatch_expired',
    ...over,
  }
}

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function SeatHost({
  seat,
  children,
}: {
  seat: Seat | null
  children: React.ReactNode
}) {
  const drafts = useSeatMemory(seat ? seat.handle : null)
  return (
    <Drafts.Provider value={drafts}>
      <main className="console">{children}</main>
    </Drafts.Provider>
  )
}

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'] })
  vi.setSystemTime(NOW)
})

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('H1–H6 · Journey B follow-up holder and ack_due surfacing on Escalations', () => {
  it('H1/H4/H5: names current seat as holder ("held by you"), shows basis, held_since age, and future ack_due without claiming told/acknowledged', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({
      escalations: [esc({
        high_need: true,
        holding_id: HOLDING_1,
        held_by: SEAT.handle,
        holder_basis: 'on_call_contact',
        held_since: ago(20),
        ack_due: ahead(10),
      })],
    } satisfies OpenEscalations))

    const { container } = render(
      <main className="console"><Escalations seat={SEAT} /></main>,
    )
    const holder = await waitFor(() => {
      const el = container.querySelector('.escholder')
      expect(el).toBeTruthy()
      return el!
    })

    expect(holder.textContent).toContain('follow-up held by you')
    expect(holder.textContent).toContain(SEAT.handle)
    expect(holder.textContent).toContain('on_call_contact')
    expect(holder.textContent).toContain('held 20m')
    expect(holder.textContent).toContain('ack due in 10m')
    // Basis and handle ride the mono machine voice
    const monos = [...holder.querySelectorAll('.mono')].map((el) => el.textContent)
    expect(monos).toContain(SEAT.handle)
    expect(monos).toContain('on_call_contact')
    expect(monos).toContain('20m')
    expect(monos).toContain('10m')
    // Honesty law: never claim told, paged, notified, or acknowledged
    expect(holder.textContent).not.toMatch(/\b(told|paged|notified|acknowledged|alerted)\b/i)
  })

  it('H1: distinguishes another seat (and different letter case) from signed-in seat', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({
      escalations: [
        esc({
          task_id: TASK_1,
          member_ref: 'member-other-holder',
          holding_id: HOLDING_1,
          held_by: OTHER_SEAT.handle,
          holder_basis: 'card_assignee',
          held_since: ago(130),
          ack_due: ahead(125),
        }),
        esc({
          task_id: TASK_2,
          member_ref: 'member-case-diff',
          holding_id: HOLDING_2,
          held_by: 'Dean-Rivera', // exact case-sensitive match: NOT `dean-rivera`
          holder_basis: 'campus_on_call',
          held_since: ago(5),
          ack_due: ahead(5),
        }),
      ],
    } satisfies OpenEscalations))

    const { container } = render(
      <main className="console"><Escalations seat={SEAT} /></main>,
    )
    await waitFor(() => expect(container.querySelectorAll('.escholder')).toHaveLength(2))
    const [otherRow, caseRow] = [...container.querySelectorAll('.escholder')]

    expect(otherRow.textContent).toContain(`follow-up held by ${OTHER_SEAT.handle}`)
    expect(otherRow.textContent).not.toContain('held by you')
    expect(otherRow.textContent).toContain('card_assignee')
    expect(otherRow.textContent).toContain('held 2h')
    expect(otherRow.textContent).toContain('ack due in 2h')

    expect(caseRow.textContent).toContain('follow-up held by Dean-Rivera')
    expect(caseRow.textContent).not.toContain('held by you')
  })

  it('H2/H4: when held_by is explicitly null (unheld or unwritten), states nobody holds this follow-up now and NEVER falls back to notice_owner_ref', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({
      escalations: [
        esc({
          task_id: TASK_1,
          member_ref: 'member-unheld',
          high_need: false,
          notice_owner_ref: 'duty-safety-lead',
          holding_id: HOLDING_1,
          held_by: null,
          holder_basis: null,
          held_since: ago(15),
          ack_due: ago(2), // overdue on an ordinary row -> must NOT earn .high
        }),
        esc({
          task_id: TASK_2,
          member_ref: 'member-unwritten',
          high_need: false,
          notice_owner_ref: 'duty-safety-lead',
          holding_id: null,
          held_by: null,
          holder_basis: null,
          held_since: null,
          ack_due: null,
        }),
      ],
    } satisfies OpenEscalations))

    const { container } = render(
      <main className="console"><Escalations seat={SEAT} /></main>,
    )
    await waitFor(() => expect(container.querySelectorAll('.esc')).toHaveLength(2))
    const [unheldEsc, unwrittenEsc] = [...container.querySelectorAll('.esc')]

    const unheldLine = unheldEsc.querySelector('.escholder')!
    expect(unheldLine.textContent).toContain('nobody holds this follow-up now')
    expect(unheldLine.textContent).toContain('ack overdue by 2m')
    expect(unheldLine.textContent).not.toContain('duty-safety-lead')
    expect(unheldLine.textContent).not.toContain('held by')
    // Client-clock overdue ack_due must never promote an ordinary row to .high or alarm
    expect(unheldEsc.classList.contains('high')).toBe(false)
    expect(container.querySelector('.breakage')).toBeNull()

    const unwrittenLine = unwrittenEsc.querySelector('.escholder')!
    expect(unwrittenLine.textContent).toBe('nobody holds this follow-up now')
    expect(unwrittenLine.textContent).not.toContain('duty-safety-lead')
    expect(unwrittenLine.textContent).not.toContain('ack')
  })

  it('H3: omits holder line completely when held_by is undefined (backward-compatible legacy fixture)', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({
      escalations: [esc()], // holding fields omitted
    } satisfies OpenEscalations))

    const { container } = render(
      <main className="console"><Escalations seat={SEAT} /></main>,
    )
    await waitFor(() => expect(container.querySelector('.esccard')).toBeTruthy())
    expect(container.querySelector('.escholder')).toBeNull()
    expect(container.textContent).not.toContain('nobody holds')
    expect(container.textContent).not.toContain('follow-up held')
  })

  it('H4: handles overdue sub-minute, multi-day, and invalid ISO timestamps cleanly without NaN or bare labels', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({
      escalations: [
        esc({
          task_id: TASK_1,
          member_ref: 'member-invalid-dates',
          holding_id: HOLDING_1,
          held_by: OTHER_SEAT.handle,
          holder_basis: 'on_call_backup',
          held_since: 'not-an-iso-timestamp',
          ack_due: 'also-not-an-iso-timestamp',
        }),
        esc({
          task_id: TASK_2,
          member_ref: 'member-subminute-overdue',
          holding_id: HOLDING_2,
          held_by: SEAT.handle,
          holder_basis: 'notice_owner',
          held_since: ago(3 * 24 * 60 + 15),
          ack_due: new Date(NOW.getTime() - 25 * 1000).toISOString(),
        }),
      ],
    } satisfies OpenEscalations))

    const { container } = render(
      <main className="console"><Escalations seat={SEAT} /></main>,
    )
    await waitFor(() => expect(container.querySelectorAll('.escholder')).toHaveLength(2))
    const [invalidLine, subMinLine] = [...container.querySelectorAll('.escholder')]

    expect(invalidLine.textContent).toContain(`follow-up held by ${OTHER_SEAT.handle}`)
    expect(invalidLine.textContent).toContain('on_call_backup')
    expect(invalidLine.textContent).not.toContain('NaN')
    expect(invalidLine.textContent).not.toMatch(/· held\b/)
    expect(invalidLine.textContent).not.toMatch(/ack (due|overdue)/)

    expect(subMinLine.textContent).toContain('held 3d')
    expect(subMinLine.textContent).toContain('ack overdue by <1m')
    expect(subMinLine.textContent).not.toContain('NaN')
  })

  it.each([
    ['non-string held_by', { holding_id: HOLDING_1, held_by: 42, holder_basis: 'on_call_contact', held_since: ago(10), ack_due: ahead(10) }],
    ['non-string ack_due', { holding_id: HOLDING_1, held_by: SEAT.handle, holder_basis: 'on_call_contact', held_since: ago(10), ack_due: { due: true } }],
    ['non-string holding_id', { holding_id: ['bad'], held_by: SEAT.handle, holder_basis: 'on_call_contact', held_since: ago(10), ack_due: ahead(10) }],
    ['non-string holder_basis', { holding_id: HOLDING_1, held_by: SEAT.handle, holder_basis: true, held_since: ago(10), ack_due: ahead(10) }],
    ['non-string held_since', { holding_id: HOLDING_1, held_by: SEAT.handle, holder_basis: 'on_call_contact', held_since: 12345, ack_due: ahead(10) }],
    ['held_by without holding_id', { holding_id: null, held_by: SEAT.handle, holder_basis: 'on_call_contact', held_since: ago(10), ack_due: ahead(10) }],
    ['unwritten holding_id null with non-null held_since', { holding_id: null, held_by: null, holder_basis: null, held_since: ago(10), ack_due: null }],
    ['unwritten holding_id null with non-null ack_due', { holding_id: null, held_by: null, holder_basis: null, held_since: null, ack_due: ahead(10) }],
    ['holder_basis while held_by is null', { holding_id: HOLDING_1, held_by: null, holder_basis: 'on_call_contact', held_since: ago(10), ack_due: ahead(10) }],
    ['held with null holder_basis', { holding_id: HOLDING_1, held_by: SEAT.handle, holder_basis: null, held_since: ago(10), ack_due: ahead(10) }],
    ['partial holding keys (1 of 5)', { held_by: SEAT.handle }],
    ['partial holding keys (4 of 5, missing held_by — renamed key)', { holding_id: HOLDING_1, holder_basis: 'on_call_contact', held_since: ago(10), ack_due: ahead(10) }],
    ['partial holding keys (4 of 5, missing ack_due)', { holding_id: HOLDING_1, held_by: SEAT.handle, holder_basis: 'on_call_contact', held_since: ago(10) }],
    ['blank held_by ("")', { holding_id: HOLDING_1, held_by: '', holder_basis: 'on_call_contact', held_since: ago(10), ack_due: ahead(10) }],
    ['whitespace held_by ("   ")', { holding_id: HOLDING_1, held_by: '   ', holder_basis: 'on_call_contact', held_since: ago(10), ack_due: ahead(10) }],
    ['ZWSP held_by', { holding_id: HOLDING_1, held_by: '\u200b', holder_basis: 'on_call_contact', held_since: ago(10), ack_due: ahead(10) }],
    ['Braille Blank U+2800 held_by', { holding_id: HOLDING_1, held_by: '\u2800', holder_basis: 'on_call_contact', held_since: ago(10), ack_due: ahead(10) }],
    ['Hangul Filler U+3164 held_by', { holding_id: HOLDING_1, held_by: '\u3164', holder_basis: 'on_call_contact', held_since: ago(10), ack_due: ahead(10) }],
    ['Braille Blank U+2800 holder_basis', { holding_id: HOLDING_1, held_by: SEAT.handle, holder_basis: '\u2800', held_since: ago(10), ack_due: ahead(10) }],
    ['ZWSP holder_basis', { holding_id: HOLDING_1, held_by: SEAT.handle, holder_basis: '\u200b', held_since: ago(10), ack_due: ahead(10) }],
    ['Braille Blank U+2800 holding_id', { holding_id: '\u2800', held_by: null, holder_basis: null, held_since: null, ack_due: null }],
    ['blank holding_id ("")', { holding_id: '', held_by: null, holder_basis: null, held_since: null, ack_due: null }],
  ])('H6/P0-1: refuses the whole read cleanly on malformed holder contract (%s)', async (_label, badFields) => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({
      escalations: [{ ...esc(), ...badFields }],
    }))

    const { container } = render(
      <main className="console"><Escalations seat={SEAT} /></main>,
    )
    await waitFor(() => expect(container.querySelector('.escrefused')).toBeTruthy())
    expect(container.querySelector('.escrefused')!.textContent).toContain('the read answered with no record')
    expect(container.querySelector('.esccard')).toBeNull()
    expect(container.querySelector('.esccalm')).toBeNull()
  })
})

describe('R1–R6 · Founder Ruling 961 two-separate-presses accessible route on ResolveAct', () => {
  it('R1/R2/R3: Enter opens confirmstep focused on group (never submits on 1st or 2nd Enter); Escape/Cancel restore focus; blur closes without moving focus; Confirm POSTs exact { reason } and re-reads', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    let open = [esc({
      holding_id: HOLDING_1,
      held_by: SEAT.handle,
      holder_basis: 'on_call_contact',
      held_since: ago(10),
      ack_due: ahead(20),
    })]
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        open = []
        return json({})
      }
      return json({ escalations: open })
    })

    const { container } = render(
      <main className="console"><Escalations seat={SEAT} /></main>,
    )
    await waitFor(() => expect(container.querySelector('.esccard')).toBeTruthy())

    const reasonInput = container.querySelector(`#walk-${TASK_1}`) as HTMLInputElement
    const holdBtn = container.querySelector(`#close-${TASK_1}`) as HTMLButtonElement

    // Disarmed control opens nothing on Enter or click
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()

    fireEvent.change(reasonInput, { target: { value: 'Spoke in person at Cadwell front desk.' } })
    expect(holdBtn.disabled).toBe(false)

    // Repeated Enter opens nothing
    fireEvent.keyDown(holdBtn, { key: 'Enter', repeat: true })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // First Enter opens .confirmstep and focuses the group itself (not Confirm)
    holdBtn.focus()
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step = container.querySelector('.confirmstep') as HTMLElement
    expect(step).toBeTruthy()
    expect(step.getAttribute('role')).toBe('group')
    expect(document.activeElement).toBe(step)
    expect(posts).toHaveLength(0)

    // Second Enter on the group commits nothing
    fireEvent.keyDown(step, { key: 'Enter' })
    expect(posts).toHaveLength(0)

    // Accountability line stands inside .confirmstep
    expect(step.querySelector('small')?.textContent).toContain(`closed by ${SEAT.display_name}`)

    // Escape dismisses and restores focus to hold button
    fireEvent.keyDown(step, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()
    expect(document.activeElement).toBe(holdBtn)
    expect(posts).toHaveLength(0)

    // Short click opens .confirmstep; Cancel dismisses and restores focus to hold button
    fireEvent.click(holdBtn)
    const step2 = container.querySelector('.confirmstep') as HTMLElement
    expect(step2).toBeTruthy()
    fireEvent.click(within(step2).getByRole('button', { name: 'Cancel' }))
    expect(container.querySelector('.confirmstep')).toBeNull()
    expect(document.activeElement).toBe(holdBtn)
    expect(posts).toHaveLength(0)

    // Blur leaving .confirmstep closes without moving focus back to hold button
    fireEvent.click(holdBtn)
    const step3 = container.querySelector('.confirmstep') as HTMLElement
    expect(step3).toBeTruthy()
    act(() => { reasonInput.focus() })
    expect(container.querySelector('.confirmstep')).toBeNull()
    expect(document.activeElement).toBe(reasonInput)
    expect(posts).toHaveLength(0)

    // Enter + Confirm posts exact { reason } (no resolver) and re-reads to calm state
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step4 = container.querySelector('.confirmstep') as HTMLElement
    const confirmBtn = within(step4).getByRole('button', { name: /Confirm: close the last inch/ })
    fireEvent.click(confirmBtn)
    await waitFor(() => expect(posts).toHaveLength(1))
    expect(posts[0]).toEqual({
      url: `/api/console/escalations/${TASK_1}/resolve`,
      body: { reason: 'Spoke in person at Cadwell front desk.' },
    })
    expect(JSON.stringify(posts[0].body)).not.toContain(SEAT.handle)
    await waitFor(() => expect(container.querySelector('.esccalm')).toBeTruthy())
  })

  it('R4: editing/clearing reason, seat change, and sign-out close .confirmstep; completed pointer hold does not pop open .confirmstep (and pointerLeave does not swallow next click)', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        postCount += 1
        // 409 keeps the row standing so we can test post-hold click/pointerLeave cleanly
        return json({ detail: 'colleague already closed' }, 409)
      }
      return json({ escalations: [esc()] })
    })

    const view = render(
      <SeatMemoryScope>
        <SeatHost seat={SEAT}><Escalations seat={SEAT} /></SeatHost>
      </SeatMemoryScope>,
    )
    await waitFor(() => expect(view.container.querySelector(`#walk-${TASK_1}`)).toBeTruthy())
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)
    const reasonInput = view.container.querySelector(`#walk-${TASK_1}`) as HTMLInputElement
    const holdBtn = view.container.querySelector(`#close-${TASK_1}`) as HTMLButtonElement

    // 1. Editing valid reason closes open .confirmstep
    fireEvent.change(reasonInput, { target: { value: 'Initial note' } })
    fireEvent.click(holdBtn)
    expect(view.container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.change(reasonInput, { target: { value: 'Initial note updated' } })
    expect(view.container.querySelector('.confirmstep')).toBeNull()

    // 2. Clearing reason closes open .confirmstep
    fireEvent.click(holdBtn)
    expect(view.container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.change(reasonInput, { target: { value: '   ' } })
    expect(view.container.querySelector('.confirmstep')).toBeNull()

    // 3. Seat change closes open .confirmstep
    fireEvent.change(reasonInput, { target: { value: 'Reached at desk' } })
    fireEvent.click(holdBtn)
    expect(view.container.querySelector('.confirmstep')).toBeTruthy()
    view.rerender(
      <SeatMemoryScope>
        <SeatHost seat={OTHER_SEAT}><Escalations seat={OTHER_SEAT} /></SeatHost>
      </SeatMemoryScope>,
    )
    expect(view.container.querySelector('.confirmstep')).toBeNull()

    // 4. Sign-out removes act and confirmstep
    view.rerender(
      <SeatMemoryScope>
        <SeatHost seat={SEAT}><Escalations seat={SEAT} /></SeatHost>
      </SeatMemoryScope>,
    )
    fireEvent.change(view.container.querySelector(`#walk-${TASK_1}`)!, { target: { value: 'Reached by phone' } })
    fireEvent.click(view.container.querySelector(`#close-${TASK_1}`)!)
    expect(view.container.querySelector('.confirmstep')).toBeTruthy()
    view.rerender(
      <SeatMemoryScope>
        <SeatHost seat={null}><Escalations seat={null} /></SeatHost>
      </SeatMemoryScope>,
    )
    expect(view.container.querySelector('.confirmstep')).toBeNull()
    expect(view.container.querySelector('.unsigned')).toBeTruthy()

    // 5. Completed pointer hold + pointerUp + click must NOT open .confirmstep
    view.rerender(
      <SeatMemoryScope>
        <SeatHost seat={SEAT}><Escalations seat={SEAT} /></SeatHost>
      </SeatMemoryScope>,
    )
    const input2 = view.container.querySelector(`#walk-${TASK_1}`) as HTMLInputElement
    const btn2 = view.container.querySelector(`#close-${TASK_1}`) as HTMLButtonElement
    fireEvent.change(input2, { target: { value: 'Reached in hall' } })
    fireEvent.pointerDown(btn2)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(postCount).toBe(1)
    fireEvent.pointerUp(btn2)
    fireEvent.click(btn2)
    expect(view.container.querySelector('.confirmstep')).toBeNull()

    // 6. Completed pointer hold + pointerLeave (no click) must NOT swallow next deliberate click
    fireEvent.pointerDown(btn2)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(postCount).toBe(2)
    fireEvent.pointerLeave(btn2)
    fireEvent.click(btn2)
    expect(view.container.querySelector('.confirmstep')).toBeTruthy()
  })

  it('R3/R5: single-flight useInFlight guard blocks double-submit across hold + confirm, blocks mid-flight Escape, and restores focus to hold button after 409 refusal', async () => {
    let releasePost!: (r: Response) => void
    let postCount = 0
    const sessionAsked = vi.fn()
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') {
        postCount += 1
        return new Promise<Response>((res) => { releasePost = res })
      }
      return Promise.resolve(json({ escalations: [esc()] }))
    })

    const { container } = render(
      <SessionEnds.Provider value={sessionAsked}>
        <SeatMemoryScope>
          <SeatHost seat={SEAT}><Escalations seat={SEAT} /></SeatHost>
        </SeatMemoryScope>
      </SessionEnds.Provider>,
    )
    await waitFor(() => expect(container.querySelector(`#walk-${TASK_1}`)).toBeTruthy())

    const reasonInput = container.querySelector(`#walk-${TASK_1}`) as HTMLInputElement
    const holdBtn = container.querySelector(`#close-${TASK_1}`) as HTMLButtonElement
    fireEvent.change(reasonInput, { target: { value: 'Confirmed in person at lobby.' } })

    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step = container.querySelector('.confirmstep') as HTMLElement
    const confirmBtn = within(step).getByRole('button', { name: /Confirm: close the last inch/ }) as HTMLButtonElement
    const cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement

    confirmBtn.focus()
    fireEvent.click(confirmBtn)
    await waitFor(() => expect(postCount).toBe(1))

    // Both hold and confirm paths are disarmed while in-flight
    expect(holdBtn.disabled).toBe(true)
    expect(confirmBtn.disabled).toBe(true)
    expect(cancelBtn.disabled).toBe(true)
    expect(reasonInput.disabled).toBe(true)

    // Mid-flight Escape does not dismiss .confirmstep; repeated clicks/holds send nothing
    fireEvent.keyDown(step, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.pointerDown(holdBtn)
    fireEvent.click(confirmBtn)
    expect(postCount).toBe(1)

    // Settle with 409 refusal -> closes .confirmstep, surfaces refusal, preserves draft, restores focus to holdBtn
    await act(async () => {
      releasePost(json({ detail: 'colleague already closed this task' }, 409))
    })
    await waitFor(() => expect(container.querySelector('.confirmstep')).toBeNull())
    expect(container.querySelector('.escact .refused')?.textContent).toBe('colleague already closed this task')
    expect(reasonInput.value).toBe('Confirmed in person at lobby.')
    expect(document.activeElement).toBe(holdBtn)
    expect(sessionAsked).not.toHaveBeenCalled()
  })

  it('R6: multi-row confirm steps have distinct row-scoped accessible names/descriptions, unique IDs, and zero axe WCAG 2.2 AA violations', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({
      escalations: [
        esc({
          task_id: TASK_1,
          member_ref: 'member-row-alpha',
          notice_id: NOTICE_1,
          notice_owner_ref: 'ops-alpha',
          high_need: true,
          holding_id: HOLDING_1,
          held_by: SEAT.handle,
          holder_basis: 'on_call_contact',
          held_since: ago(15),
          ack_due: ahead(10),
        }),
        esc({
          task_id: TASK_2,
          member_ref: 'member-row-beta',
          notice_id: NOTICE_2,
          notice_owner_ref: 'ops-beta',
          high_need: false,
          holding_id: HOLDING_2,
          held_by: null,
          holder_basis: null,
          held_since: ago(25),
          ack_due: ago(5),
        }),
      ],
    } satisfies OpenEscalations))

    const { container } = render(
      <main className="console"><Escalations seat={SEAT} /></main>,
    )
    await waitFor(() => expect(container.querySelectorAll('.esc')).toHaveLength(2))
    const [row1, row2] = [...container.querySelectorAll('.esc')] as HTMLElement[]

    // Ready both rows and open confirm step on row 2
    fireEvent.change(row1.querySelector('.reasonin')!, { target: { value: 'Alpha reached.' } })
    fireEvent.change(row2.querySelector('.reasonin')!, { target: { value: 'Beta reached.' } })
    fireEvent.keyDown(row2.querySelector('.signhold')!, { key: 'Enter' })

    const step2 = row2.querySelector('.confirmstep') as HTMLElement
    expect(step2).toBeTruthy()
    expect(row1.querySelector('.confirmstep')).toBeNull()

    // Group and Confirm button are named by row 2's person and described by row 2's notice meta
    const confirm2 = within(step2).getByRole('button', {
      name: (n) => n.startsWith('member-row-beta ') && n.includes('Confirm: close the last inch'),
    })
    expect(confirm2.getAttribute('aria-labelledby')).toBe(`esc-who-${TASK_2} close-${TASK_2}-confirm`)
    expect(confirm2.getAttribute('aria-describedby')).toBe(`esc-meta-${TASK_2}`)
    expect(step2.getAttribute('aria-labelledby')).toBe(`esc-who-${TASK_2} close-${TASK_2}-confirm`)
    expect(step2.getAttribute('aria-describedby')).toBe(`esc-meta-${TASK_2}`)
    // Cancel stays exempt/plain with .quiet styling
    const cancel2 = within(step2).getByRole('button', { name: 'Cancel' })
    expect(cancel2.hasAttribute('aria-labelledby')).toBe(false)
    expect(cancel2.hasAttribute('aria-describedby')).toBe(false)
    expect(cancel2.classList.contains('quiet')).toBe(true)
    expect(confirm2.classList.contains('fill')).toBe(true)

    // Zero duplicate IDs in document
    const ids = [...container.querySelectorAll('[id]')].map((el) => el.id)
    expect(new Set(ids).size).toBe(ids.length)

    // WCAG 2.2 AA axe-core check with holder lines AND open confirmstep
    const result = await axe.run(container, {
      runOnly: { type: 'tag', values: WCAG_22_AA_TAGS },
      resultTypes: ['violations', 'passes'],
    })
    expect(result.passes.length).toBeGreaterThan(0)
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })

  it('P0-2 (issue 3671 PROBE-6): Enter pressed mid-hold at HOLD_MS - 1 cancels hold timer and never commits a POST', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        postCount += 1
        return json({})
      }
      return json({ escalations: [esc()] })
    })

    const { container } = render(
      <main className="console"><Escalations seat={SEAT} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#walk-${TASK_1}`)).toBeTruthy())
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    const reasonInput = container.querySelector(`#walk-${TASK_1}`) as HTMLInputElement
    const holdBtn = container.querySelector(`#close-${TASK_1}`) as HTMLButtonElement
    fireEvent.change(reasonInput, { target: { value: 'Spoke at front desk.' } })

    // Space-hold interrupted by Enter at HOLD_MS - 1
    fireEvent.keyDown(holdBtn, { key: ' ' })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 1) })
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    expect(holdBtn.classList.contains('holding')).toBe(false)

    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 100) })
    expect(postCount).toBe(0)
    expect(container.querySelector('.confirmstep')).toBeTruthy()

    // Dismiss, then repeat for pointer-hold interrupted by Enter at HOLD_MS - 1
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()
    fireEvent.pointerDown(holdBtn)
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 1) })
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    expect(holdBtn.classList.contains('holding')).toBe(false)

    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 100) })
    expect(postCount).toBe(0)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
  })

  it('P1-1: synthetic blur during fast 409 does not pop confirmstep on trailing click, and slow 409 pointer release does not swallow a later bare assistive click', async () => {
    let releasePost!: (r: Response) => void
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') {
        postCount += 1
        return new Promise<Response>((res) => { releasePost = res })
      }
      return Promise.resolve(json({ escalations: [esc()] }))
    })

    const { container } = render(
      <main className="console"><Escalations seat={SEAT} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#walk-${TASK_1}`)).toBeTruthy())
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    const reasonInput = container.querySelector(`#walk-${TASK_1}`) as HTMLInputElement
    const holdBtn = container.querySelector(`#close-${TASK_1}`) as HTMLButtonElement
    fireEvent.change(reasonInput, { target: { value: 'Confirmed in person.' } })

    // Leg 1: Fast 409 settles AFTER synthetic blur while in flight, BEFORE user releases pointer
    holdBtn.focus()
    fireEvent.pointerDown(holdBtn)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(postCount).toBe(1)
    expect(holdBtn.disabled).toBe(true)
    // Browser fires synthetic blur when button becomes disabled mid-hold
    fireEvent.blur(holdBtn)
    // Fast 409 returns before pointerUp + trailing click
    await act(async () => {
      releasePost(json({ detail: 'colleague already closed' }, 409))
    })
    expect(holdBtn.disabled).toBe(false)
    fireEvent.pointerUp(holdBtn)
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Subsequent deliberate click opens .confirmstep cleanly
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Leg 2: Slow 409 where user releases pointer WHILE button is still disabled -> no trailing click;
    // after 409 settles, a bare assistive click() (no pointerDown) MUST immediately open .confirmstep.
    fireEvent.pointerDown(holdBtn)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(postCount).toBe(2)
    expect(holdBtn.disabled).toBe(true)
    // User lifts finger while button is disabled (event fires on window/document)
    fireEvent.pointerUp(window)
    await act(async () => {
      releasePost(json({ detail: 'still already closed' }, 409))
    })
    expect(holdBtn.disabled).toBe(false)
    // Bare assistive click with no preceding pointerDown must NOT be swallowed
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
  })

  it('P1-2: synchronous rapid double-click on Confirm sends once without closing step, and SEAT_A stale 409 never closes SEAT_B confirmstep', async () => {
    const pending: Array<(r: Response) => void> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') {
        return new Promise<Response>((res) => { pending.push(res) })
      }
      return Promise.resolve(json({ escalations: [esc()] }))
    })

    const view = render(
      <SeatMemoryScope>
        <SeatHost seat={SEAT}><Escalations seat={SEAT} /></SeatHost>
      </SeatMemoryScope>,
    )
    await waitFor(() => expect(view.container.querySelector(`#walk-${TASK_1}`)).toBeTruthy())

    const reasonInput = view.container.querySelector(`#walk-${TASK_1}`) as HTMLInputElement
    const holdBtn = view.container.querySelector(`#close-${TASK_1}`) as HTMLButtonElement
    fireEvent.change(reasonInput, { target: { value: 'SEAT_A reached person.' } })
    fireEvent.keyDown(holdBtn, { key: 'Enter' })

    const stepA = view.container.querySelector('.confirmstep') as HTMLElement
    const confirmA = within(stepA).getByRole('button', { name: /Confirm: close the last inch/ }) as HTMLButtonElement
    const cancelA = within(stepA).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement

    // Synchronous rapid double-click on Confirm (and immediate Escape/Cancel) before React re-renders
    act(() => {
      fireEvent.click(confirmA)
      fireEvent.click(confirmA)
      fireEvent.keyDown(stepA, { key: 'Escape' })
      fireEvent.click(cancelA)
    })
    expect(pending).toHaveLength(1)
    expect(view.container.querySelector('.confirmstep')).toBeTruthy()

    // Switch seat to OTHER_SEAT while SEAT_A's POST is still in flight
    view.rerender(
      <SeatMemoryScope>
        <SeatHost seat={OTHER_SEAT}><Escalations seat={OTHER_SEAT} /></SeatHost>
      </SeatMemoryScope>,
    )
    expect(view.container.querySelector('.confirmstep')).toBeNull()

    // SEAT_B types its own reason and opens its own .confirmstep
    const inputB = view.container.querySelector(`#walk-${TASK_1}`) as HTMLInputElement
    const holdB = view.container.querySelector(`#close-${TASK_1}`) as HTMLButtonElement
    fireEvent.change(inputB, { target: { value: 'SEAT_B reached person.' } })
    fireEvent.keyDown(holdB, { key: 'Enter' })
    const stepB = view.container.querySelector('.confirmstep') as HTMLElement
    expect(stepB).toBeTruthy()
    expect(document.activeElement).toBe(stepB)

    // SEAT_A's stale 409 settles -> MUST NOT close SEAT_B's open .confirmstep or steal focus
    await act(async () => {
      pending[0](json({ detail: 'stale refusal for SEAT_A' }, 409))
    })
    expect(view.container.querySelector('.confirmstep')).toBe(stepB)
    expect(document.activeElement).toBe(stepB)
  })

  it('P1-3: repeated Space and modified Enter are both preventDefault-ed without opening confirmstep or double-starting hold', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({ escalations: [esc()] }))

    const { container } = render(
      <main className="console"><Escalations seat={SEAT} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#walk-${TASK_1}`)).toBeTruthy())

    const reasonInput = container.querySelector(`#walk-${TASK_1}`) as HTMLInputElement
    const holdBtn = container.querySelector(`#close-${TASK_1}`) as HTMLButtonElement
    fireEvent.change(reasonInput, { target: { value: 'Reached in hallway.' } })

    // Modified Enter variants must be preventDefault-ed AND never open .confirmstep
    for (const mods of [
      { shiftKey: true },
      { ctrlKey: true },
      { metaKey: true },
      { altKey: true },
    ]) {
      const ev = new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true, ...mods })
      act(() => { holdBtn.dispatchEvent(ev) })
      expect(ev.defaultPrevented).toBe(true)
      expect(container.querySelector('.confirmstep')).toBeNull()
    }

    // Repeated Space must ALSO be preventDefault-ed so browser never scrolls or synthesizes click
    const spaceFirst = new KeyboardEvent('keydown', { key: ' ', bubbles: true, cancelable: true, repeat: false })
    act(() => { holdBtn.dispatchEvent(spaceFirst) })
    expect(spaceFirst.defaultPrevented).toBe(true)
    expect(holdBtn.classList.contains('holding')).toBe(true)

    const spaceRepeat = new KeyboardEvent('keydown', { key: ' ', bubbles: true, cancelable: true, repeat: true })
    act(() => { holdBtn.dispatchEvent(spaceRepeat) })
    expect(spaceRepeat.defaultPrevented).toBe(true)
    expect(container.querySelector('.confirmstep')).toBeNull()
    fireEvent.keyUp(holdBtn, { key: ' ' })
  })
})
