// PILOT ARC · SAFETY FORK #2 — THE LAST INCH SURFACE, CHECKED.
//
// **NOT GATED, for the reason `CaseRoom.test.tsx`/`Ledger.test.tsx` state**:
// `web/` sits outside every gate; the layer that IS gated over these files is
// `packages/spine/tests/test_console_design.py` (colour literals, a third
// font, a size that is not a rung, an inline style). The properties here are
// the ones the python witnesses cannot see — that an unreached HIGH-NEED
// person lands LOUDLY (amber, not alarm), that an ordinary one does not, that
// the person is NAMED, that an empty queue is the calm best-state and a FAILED
// read is an amber admission (never the calm), and that nothing here ever
// takes the alarm register.
import { act, fireEvent, render, waitFor } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Escalations, ResolveAct } from './Escalations'
import type { Escalation, OpenEscalations, Seat } from './Escalations'

const N1 = 'aaaaaaaa-0000-4000-8000-000000000001'
const TASK = 'bbbbbbbb-0000-4000-8000-000000000001'
const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera', operator_id: '00000000-0000-4000-8000-000000000091', tenant_id: '00000000-0000-4000-8000-000000000092', seat: 'Fictional campus · Dean Rivera' }
const COMMITMENT = 'a'.repeat(64)

function resolved(over: Record<string, unknown> = {}) {
  return { task_id: TASK, notice_id: N1, member_ref: 'esc-to-close', reason: 'unreached_timeout', high_need: false, resolved_by: SEAT.handle, resolved_at: '2026-09-14T01:00:00.000Z', ...over }
}

function esc(over: Partial<Escalation> = {}): Escalation {
  return {
    task_id: TASK,
    member_ref: 'esc-plain',
    notice_id: N1,
    reason: 'unreached_timeout',
    high_need: false,
    opened_at: '2026-08-11T14:31:00.000Z',
    notice_owner_ref: 'ops-lead',
    notice_urgency: 'urgent',
    notice_harm_correction: false,
    notice_state: 'notice_active',
    ...over,
  }
}

async function withEscalations(body: unknown, status = 200) {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(
    new Response(JSON.stringify(body), {
      status,
      headers: { 'Content-Type': 'application/json' },
    }),
  )
  return render(
    <main className="console">
      <Escalations seat={SEAT} />
    </main>,
  )
}

/** The wire for the ACT (R4a), dispatching on URL so the POST is a real,
 *  separately-asserted call rather than an echo of the read — the `CaseRoom.
 *  test.tsx` `mockWire` pattern, and a FRESH `Response` per call because the
 *  surface re-READS after a close and a body may only be consumed once.
 *  Returns the call log. */
function mockWire(body: unknown, resolveWith: [unknown, number] = [resolved(), 200], readAfter?: [unknown, number]) {
  let reads = 0
  const calls: Array<{ url: string; init?: RequestInit }> = []
  const json = (b: unknown, s: number) =>
    new Response(JSON.stringify(b), {
      status: s, headers: { 'Content-Type': 'application/json' },
    })
  vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string,
                                                     init?: RequestInit) => {
    calls.push({ url: String(url), init })
    if (!init?.method) {
      reads += 1
      if (reads > 1 && readAfter) return Promise.resolve(json(readAfter[0], readAfter[1]))
    }
    return Promise.resolve(
      String(url).endsWith('/resolve-review')
        ? json({ task: esc({ member_ref: 'esc-to-close' }), actor: SEAT, reason: JSON.parse(String(init?.body)).reason, commitment: COMMITMENT }, 200)
        : String(url).endsWith('/resolve')
        ? json(resolveWith[0], resolveWith[1])
        : json(body, 200))
  }) as typeof fetch)
  return calls
}

async function withAct(seat: Seat | null = SEAT,
                       resolveWith: [unknown, number] = [resolved(), 200], readAfter?: [unknown, number]) {
  const calls = mockWire(
    { escalations: [esc({ member_ref: 'esc-to-close' })] } as OpenEscalations,
    resolveWith, readAfter)
  const view = render(
    <main className="console"><Escalations seat={seat} /></main>,
  )
  await waitFor(() =>
    expect(view.container.querySelector(seat ? '.esccard' : '.escrefused')).toBeTruthy())
  return { ...view, calls }
}

const posts = (calls: Array<{ url: string; init?: RequestInit }>) =>
  calls.filter((c) => c.url.endsWith('/resolve'))

afterEach(() => {
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('§7.2 — loading materializes, it never spins', () => {
  it('renders NOTHING while the read is in flight', async () => {
    vi.spyOn(globalThis, 'fetch')
      .mockReturnValue(new Promise<Response>(() => {}))
    const { container } = render(
      <main className="console"><Escalations seat={SEAT} /></main>,
    )
    expect(container.querySelector('.escalations')).toBeNull()
    expect(container.querySelector('[role="progressbar"]')).toBeNull()
    expect(container.textContent).toBe('')
  })
})

describe('the unreached HIGH-NEED person lands LOUDLY (safety fork #2)', () => {
  const data: OpenEscalations = {
    escalations: [
      esc({ member_ref: 'esc-hn', high_need: true,
            reason: 'endpoint_suppressed' }),
      esc({ task_id: 'bbbbbbbb-0000-4000-8000-000000000002', member_ref: 'esc-ordinary', high_need: false }),
    ],
  }

  it('flags the high-need row with the amber attention register', async () => {
    const { container } = await withEscalations(data)
    const high = await waitFor(() => {
      const el = container.querySelector('.esc.high')
      expect(el).toBeTruthy()
      return el!
    })
    // SIGNAL — the amber classification. The class carries the left-rule and
    // the amber ink (proven --warn-text on --raised); the label says it in
    // words (DON'T 5). Dropping the `high` prominence is the sabotage this
    // asserts against.
    expect(high.querySelector('.esckick')!.textContent!.toLowerCase())
      .toContain('high need')
    expect(high.textContent).toContain('esc-hn')
  })

  it('does NOT flag an ordinary unreached row — loud is EARNED', async () => {
    const { container } = await withEscalations(data)
    await waitFor(() => expect(container.querySelector('.esc')).toBeTruthy())
    const ordinary = [...container.querySelectorAll('.esc')].find(
      (el) => el.textContent!.includes('esc-ordinary'))!
    expect(ordinary.className).not.toContain('high')
    // a suite where EVERY row were loud would pass a stuck-true just as
    // happily — so the negative case is asserted beside the positive one.
    expect(container.querySelectorAll('.esc.high')).toHaveLength(1)
  })

  it('NAMES the person — the §11-A26 departure, the machine voice', async () => {
    const { container } = await withEscalations(data)
    await waitFor(() =>
      expect(container.querySelector('.esccard')).toBeTruthy())
    // a last-inch task cannot be an aggregate — the human must know WHO. The
    // ref is machine identity, so it rides the mono voice (§3.1).
    const who = [...container.querySelectorAll('.escwho')].find(
      (el) => el.textContent === 'esc-hn')
    expect(who).toBeTruthy()
  })

  it('NEVER takes the alarm register — a person unreached is not breakage',
     async () => {
    const { container } = await withEscalations(data)
    await waitFor(() =>
      expect(container.querySelector('.esc.high')).toBeTruthy())
    // §2.3/§7.3, DON'T 2: alarm is truth-of-breakage ONLY. Nothing broke.
    expect(container.querySelector('.breakage')).toBeNull()
  })

  it('carries the reason in words (DON\'T 5) and the notice context',
     async () => {
    const { container } = await withEscalations(data)
    await waitFor(() =>
      expect(container.querySelector('.esccard')).toBeTruthy())
    // the survives-suppression reason, as a sentence — never the bare literal.
    expect(container.textContent).toContain('obligation survives the suppression')
    expect(container.textContent).not.toContain('endpoint_suppressed')
    // the notice's own context — the accountable owner, read from the record.
    expect(container.textContent).toContain('ops-lead')
  })

  it('speaks the THIRD reason in HIS words — the bare token is gone (A35)',
     async () => {
    // **THE DEFECT THE R8 SWEEP FOUND, ANSWERED BY THE HAND THAT COULD.**
    // 0091 admitted two reasons and `why()` answered two; **0094 widened the
    // CHECK to three** — `channel_failed`, R6's dead-channel fast-path,
    // written by `restore_reach.py:455` — and nothing gave it words, so this
    // surface rendered the column's own token where DON'T 5 demands a reason.
    // It was §11-A35's loudest row and the arc refused to invent a sentence
    // for it; row 1 of the A35 sheet put it to the founder and he ratified it
    // as drafted (`A35-RAT 2026-08-14`).
    //
    // The sentence says the thing the operator has to act on: no clock will
    // fix this, the machine will not retry, the last inch is a human's walk.
    const body = JSON.parse(JSON.stringify(data)) as OpenEscalations
    body.escalations[0].reason = 'channel_failed'
    const { container } = await withEscalations(body)
    const why = await waitFor(() => {
      const el = container.querySelector('.escwhy')
      expect(el).toBeTruthy()
      return el!
    })
    expect(why.textContent).toBe(
      'the channel is dead and no clock will fix it — the machine will not '
      + 'try again, so reaching them is a human’s walk.')
    // the column's word is GONE from the one surface that exists because a
    // real person was not reached.
    expect(container.textContent).not.toContain('channel_failed')
  })
})

describe('§7.1 — no one unreached is the calm best-state', () => {
  it('renders a calm sentence, no card, no alarm', async () => {
    const { container } = await withEscalations(
      { escalations: [] } satisfies OpenEscalations)
    await waitFor(() =>
      expect(container.querySelector('.esccalm')).toBeTruthy())
    expect(container.textContent).toContain('No one is unreached')
    // the best state is a sentence, never a zero-state card and never alarm.
    expect(container.querySelector('.esccard')).toBeNull()
    expect(container.querySelector('.breakage')).toBeNull()
  })
})

describe('§7.3 — a FAILED read is an amber admission, never the calm', () => {
  it('admits the failure and does NOT show "no one unreached"', async () => {
    const detail = 'this session has no tenant context (app.tenant_id unset)'
    const { container } = await withEscalations({ detail }, 500)
    await waitFor(() =>
      expect(container.querySelector('.escrefused')).toBeTruthy())
    expect(container.textContent).toContain('could not be read')
    expect(container.textContent).toContain(detail)
    // THE LOAD-BEARING NEGATIVE: a read that failed must never render the calm
    // sentence — that false calm would hide the very person this surface
    // exists to surface (posture.py's own refusal, one layer over).
    expect(container.textContent).not.toContain('No one is unreached')
    expect(container.querySelector('.esccalm')).toBeNull()
    // and a refusal is not breakage.
    expect(container.querySelector('.breakage')).toBeNull()
  })

  it('admits a 200 that PARSES TO A FALSY BODY rather than sitting blank',
     async () => {
    const { container } = await withEscalations(null)
    await waitFor(() =>
      expect(container.textContent).toContain('the response could not be verified'))
    expect(container.querySelector('.esccalm')).toBeNull()
  })

  it('R3 — a 401 admits the SEAT is needed, never the calm and never blank',
     async () => {
    // The founder gated this one read on 2026-08-12 because it NAMES a
    // person, so 401 is now a normal answer for a browser with no session.
    // The failure this guards is the quietest one: an unauthenticated
    // console rendering "No one is unreached" while the queue is full.
    const { container } = await withEscalations(
      { detail: 'this seat has no witnessed session — an operator must '
        + 'sign in.' }, 401)
    await waitFor(() =>
      expect(container.querySelector('.escrefused')).toBeTruthy())
    // it names WHAT THE READER MUST DO, in the surface's own words.
    expect(container.textContent).toContain('no operator is signed in')
    expect(container.textContent).toContain('witnessed seat')
    // THE LOAD-BEARING NEGATIVES: never the calm, never alarm, never blank.
    expect(container.textContent).not.toContain('No one is unreached')
    expect(container.querySelector('.esccalm')).toBeNull()
    expect(container.querySelector('.breakage')).toBeNull()
    expect(container.querySelector('.esccard')).toBeNull()
  })
})

describe('F4 — opened_at renders the ELAPSED AGE, never a wall clock', () => {
  it('renders a days-old task as its age ("3d"), not a HH:MM time', async () => {
    // a standing seat-scoped queue: a bare HH:MM clock makes a 3-day wait read
    // like a time TODAY. The durable guard for `age()` (the throwaway check the
    // cure ran lives nowhere; this is its home). Reverting to a clock() makes
    // the meta read "waiting 14:31" — both assertions below then fail.
    const stale = new Date(Date.now() - 3 * 86400000 - 31 * 60000).toISOString()
    const { container } = await withEscalations({
      escalations: [esc({ member_ref: 'esc-stale', opened_at: stale })],
    })
    await waitFor(() => expect(container.querySelector('.esccard')).toBeTruthy())
    const meta = container.querySelector('.escmeta')!.textContent!
    expect(meta).toMatch(/waiting\s*3d/)            // the true wait on the last inch
    expect(meta).not.toMatch(/waiting\s*\d\d:\d\d/) // never a clock that reads as today
  })
})

// R6 replaces only the superseded timer assertions. The read, named-person,
// high-need, refusal, age and necessary axe coverage above/below is preserved.
describe('R6 — review a contact claim, then confirm with native activation', () => {
  const fill = (container: HTMLElement, reason = 'Fictional contact assertion.') =>
    fireEvent.change(container.querySelector('.reasonin')!, { target: { value: reason } })
  const open = async (view: Awaited<ReturnType<typeof withAct>>) => {
    fill(view.container)
    fireEvent.click(view.getByRole('button', { name: 'Review contact claim' }))
    return await view.findByRole('button', { name: 'Close this contact task' })
  }

  it('offers no act without the witnessed seat', async () => {
    const view = await withAct(null)
    expect(view.queryByRole('button')).toBeNull()
    expect(view.container.querySelector('.reasonin')).toBeNull()
    expect(view.container.textContent).toContain('a verified operator identity is required')
    expect(view.container.textContent).not.toContain('esc-to-close')
    expect(view.calls).toHaveLength(0)
  })

  it('requires a visible reason and never starts on pointer-down or time passage', async () => {
    const view = await withAct()
    const opener = view.getByRole('button', { name: 'Review contact claim' }) as HTMLButtonElement
    expect(opener.disabled).toBe(true)
    fill(view.container, '\u200b\u2060')
    expect(opener.disabled).toBe(true)
    fill(view.container)
    expect(opener.disabled).toBe(false)
    vi.useFakeTimers()
    fireEvent.pointerDown(opener)
    fireEvent.pointerCancel(opener)
    await act(async () => { await vi.advanceTimersByTimeAsync(10000) })
    expect(view.calls.filter(c => c.init?.method === 'POST')).toHaveLength(0)
    vi.useRealTimers()
  })

  it('opens a distinct server review without closing, focusing its heading not its final button', async () => {
    const view = await withAct()
    const opener = view.getByRole('button', { name: 'Review contact claim' })
    const final = await open(view)
    expect(final).not.toBe(opener)
    expect(final.querySelector('small')?.textContent).toBe(`closed by ${SEAT.display_name} · reason required`)
    expect(final.getAttribute('aria-describedby')).toBe(final.querySelector('small')?.id)
    expect(document.activeElement).toBe(view.getByRole('heading', { name: 'Review contact claim' }))
    expect(view.container.querySelector('.contactreview')!.textContent).toContain(SEAT.display_name)
    expect(view.container.querySelector('.contactreview')!.textContent).toContain(SEAT.seat)
    expect(view.container.querySelector('.contactreview')!.textContent).not.toContain(SEAT.operator_id)
    expect(view.container.querySelector('.contactreview')!.textContent).toContain(TASK)
    expect(view.container.querySelector('.contactreview')!.textContent).toContain(N1)
    expect(view.container.textContent).toContain('One person comes off the last inch.')
    expect(view.container.textContent).toContain('never a delivery the wire proved')
    expect(view.container.textContent).not.toContain('The hold is the weight.')
    expect(view.container.textContent).not.toContain('· sealed')
    expect(posts(view.calls)).toHaveLength(0)
  })

  it('posts the reviewed reason and commitment once, with no caller-chosen resolver', async () => {
    const view = await withAct()
    const final = await open(view)
    act(() => {
      final.dispatchEvent(new MouseEvent('click', { bubbles: true }))
      final.dispatchEvent(new MouseEvent('click', { bubbles: true }))
    })
    await waitFor(() => expect(posts(view.calls)).toHaveLength(1))
    expect(posts(view.calls)[0].url).toBe(`/api/console/escalations/${TASK}/resolve`)
    expect(JSON.parse(String(posts(view.calls)[0].init?.body))).toEqual({
      reason: 'Fictional contact assertion.', review_commitment: COMMITMENT,
    })
    expect(posts(view.calls)[0].init?.method).toBe('POST')
  })

  it('Back to edit preserves the reason; Cancel review clears it; neither closes', async () => {
    const view = await withAct()
    await open(view)
    fireEvent.click(view.getByRole('button', { name: 'Back to edit' }))
    expect((view.getByLabelText('How you reached them, in your words') as HTMLInputElement).value)
      .toBe('Fictional contact assertion.')
    expect(document.activeElement).toBe(view.getByRole('button', { name: 'Review contact claim' }))
    fireEvent.click(view.getByRole('button', { name: 'Review contact claim' }))
    await view.findByRole('button', { name: 'Close this contact task' })
    fireEvent.click(view.getByRole('button', { name: 'Cancel review' }))
    expect((view.getByLabelText('How you reached them, in your words') as HTMLInputElement).value).toBe('')
    expect(document.activeElement).toBe(view.getByLabelText('How you reached them, in your words'))
    expect(posts(view.calls)).toHaveLength(0)
  })

  it('does not cancel normal Enter or Space events; key events alone do not invent native clicks in jsdom', async () => {
    const view = await withAct()
    const final = await open(view)
    for (const key of ['Enter', ' ']) {
      expect(fireEvent.keyDown(final, { key })).toBe(true)
      expect(fireEvent.keyUp(final, { key })).toBe(true)
    }
    expect(posts(view.calls)).toHaveLength(0)
    // Explicit platform click simulation, not a real browser/AT assertion.
    fireEvent.click(final, { detail: 0 })
    await waitFor(() => expect(posts(view.calls)).toHaveLength(1))
  })

  it('refuses confirmation after an observed reason change and requires a new review', async () => {
    const view = await withAct()
    const final = await open(view) as HTMLButtonElement
    fill(view.container, 'A materially different fictional account.')
    expect(final.disabled).toBe(true)
    expect(view.container.textContent).toContain('The proposal changed')
    fireEvent.click(final)
    expect(posts(view.calls)).toHaveLength(0)
  })

  it.each(['operator_id', 'tenant_id', 'handle', 'display_name', 'seat'] as const)(
    'invalidates an open review when the observed actor %s changes', async (field) => {
      const view = await withAct()
      const final = await open(view) as HTMLButtonElement
      view.rerender(<main className="console"><Escalations seat={{ ...SEAT, [field]: field === 'operator_id' || field === 'tenant_id' ? '00000000-0000-4000-8000-000000000093' : `${SEAT[field]}-changed` }} /></main>)
      // The identity-scoped lane now removes cached person context entirely.
      // A detached old control is also unavailable; it need not stay painted
      // merely to expose a disabled property to this component witness.
      expect(final.disabled || !final.isConnected).toBe(true)
      expect(view.queryByRole('button', {name:'Close this contact task'})).toBeNull()
      fireEvent.click(final)
      expect(posts(view.calls)).toHaveLength(0)
      const fresh = await view.findByRole('button', {name:'Review contact claim'}) as HTMLButtonElement
      expect(fresh.disabled).toBe(true)
      expect((view.getByLabelText('How you reached them, in your words') as HTMLInputElement).value).toBe('')
    })

  it('shows a definite server refusal; another attempt requires another review', async () => {
    const view = await withAct(SEAT, [{ detail: 'Fictional task already closed by another operator.' }, 409])
    fireEvent.click(await open(view))
    await view.findByText('Fictional task already closed by another operator.')
    expect(view.container.textContent).toContain('esc-to-close')
    expect((view.getByRole('button', { name: 'Close this contact task' }) as HTMLButtonElement).disabled).toBe(true)
    expect(posts(view.calls)).toHaveLength(1)
    fireEvent.click(view.getByRole('button', { name: 'Back to edit' }))
    fireEvent.click(view.getByRole('button', { name: 'Review contact claim' }))
    await view.findByRole('button', { name: 'Close this contact task' })
    expect(view.calls.filter(c => c.url.endsWith('/resolve-review'))).toHaveLength(2)
    expect(posts(view.calls)).toHaveLength(1)
  })

  it.each([500, 502, 503])('keeps an uncertain %s outcome locked, even after dismissing or editing', async (status) => {
    const view = await withAct(SEAT, [{}, status])
    fireEvent.click(await open(view))
    await view.findByText(/The close request’s outcome is unknown/)
    fireEvent.click(view.getByRole('button', { name: 'Back to edit' }))
    fill(view.container, 'Another fictional value cannot clear uncertainty.')
    expect((view.getByRole('button', { name: 'Review contact claim' }) as HTMLButtonElement).disabled).toBe(true)
    expect(view.container.textContent).toContain('outcome is unknown')
    expect(posts(view.calls)).toHaveLength(1)
  })

  it('rereads only after the accepted act and never removes a row from local memory', async () => {
    const view = await withAct()
    fireEvent.click(await open(view))
    await waitFor(() => expect(view.calls.filter(c => !c.init?.method)).toHaveLength(2))
    expect(view.container.querySelector('.breakage')).toBeNull()
    await waitFor(() => expect(view.container.textContent).toContain('esc-to-close'))
  })
})


describe('R6 — exact review and truthful outcomes', () => {
  const task = esc({ member_ref: 'esc-to-close' })
  const reason = 'Fictional contact assertion.'
  const snapshot = () => ({ task, actor: SEAT, reason, commitment: COMMITMENT })
  const response = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status,
    headers: { 'Content-Type': 'application/json' } })
  async function direct(reviewBody: unknown = snapshot(), proposedTask: Escalation = task) {
    const onResolved = vi.fn()
    const calls: Array<{ url: string; init?: RequestInit }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (url, init) => {
      calls.push({ url: String(url), init })
      return String(url).endsWith('/resolve-review') ? response(reviewBody) : response(resolved())
    })
    const view = render(<main className="console"><ResolveAct e={proposedTask} seat={SEAT} onResolved={onResolved} /></main>)
    fireEvent.change(view.getByLabelText('How you reached them, in your words'), { target: { value: reason } })
    fireEvent.click(view.getByRole('button', { name: 'Review contact claim' }))
    return { ...view, onResolved, calls }
  }

  const invalidRecordedTimes = [
    '2026-02-30T00:00:00Z', '2026-02-29T00:00:00Z', '1900-02-29T00:00:00Z',
    '2024-04-31T00:00:00Z', '2026-00-14T00:00:00Z', '2026-13-14T00:00:00Z',
    '2026-09-00T00:00:00Z', '0000-09-14T00:00:00Z', '2026-09-14T24:00:00Z',
    '2026-09-14T00:60:00Z', '2026-09-14T00:00:60Z', '2026-09-14T00:00:00+24:00',
    '2026-09-14T00:00:00+00:60', '2026-09-14T00:00:00.1234567Z',
    '2026-09-14T00:00:00', '2026-09-14T00:00:00Z\n',
  ]
  const validRecordedTimes = [
    '2024-02-29T23:59:59.123456+05:30', '2000-02-29T01:02:03.000001-04:45',
    '2026-09-14T00:00:00Z', '2026-09-14T01:02:03.1+00:00',
  ]

  it.each(invalidRecordedTimes)('refuses impossible or non-wire review opened_at %s', async (opened_at) => {
    const changed = { ...task, opened_at }
    const view = await direct({ ...snapshot(), task: changed }, changed)
    await view.findByText('The review is unavailable.')
    expect(view.queryByRole('button', { name: 'Close this contact task' })).toBeNull()
    expect(posts(view.calls)).toHaveLength(0)
    expect(view.onResolved).not.toHaveBeenCalled()
  })

  it.each(invalidRecordedTimes)('keeps impossible or non-wire resolved_at %s uncertain', async (resolved_at) => {
    const view = await withAct(SEAT, [resolved({ resolved_at }), 200])
    fireEvent.change(view.getByLabelText('How you reached them, in your words'), { target: { value: reason } })
    fireEvent.click(view.getByRole('button', { name: 'Review contact claim' }))
    fireEvent.click(await view.findByRole('button', { name: 'Close this contact task' }))
    await view.findByText(/The close request’s outcome is unknown/)
    expect(view.calls.filter(c => !c.init?.method)).toHaveLength(1)
    expect(posts(view.calls)).toHaveLength(1)
  })

  it.each(validRecordedTimes)('accepts valid Python-shaped review opened_at %s without date normalization', async (opened_at) => {
    const changed = { ...task, opened_at }
    const view = await direct({ ...snapshot(), task: changed }, changed)
    await view.findByRole('button', { name: 'Close this contact task' })
    expect(view.container.querySelector('.contactreview')?.textContent).toContain(opened_at)
    expect(posts(view.calls)).toHaveLength(0)
  })

  it.each(validRecordedTimes)('accepts valid Python-shaped resolved_at %s', async (resolved_at) => {
    const view = await withAct(SEAT, [resolved({ resolved_at }), 200])
    fireEvent.change(view.getByLabelText('How you reached them, in your words'), { target: { value: reason } })
    fireEvent.click(view.getByRole('button', { name: 'Review contact claim' }))
    fireEvent.click(await view.findByRole('button', { name: 'Close this contact task' }))
    await waitFor(() => expect(view.calls.filter(c => !c.init?.method)).toHaveLength(2))
    expect(view.container.querySelector('.escactstatus')?.textContent).toContain('was closed by')
  })

  it.each([
    ['empty body', null],
    ['wrong target', { ...snapshot(), task: { ...task, task_id: 'fictional-wrong-task' } }],
    ['different reason', { ...snapshot(), reason: 'Unreviewed fictional reason.' }],
    ['different actor', { ...snapshot(), actor: { ...SEAT, operator_id: 'fictional-other-operator' } }],
    ['invalid commitment', { ...snapshot(), commitment: 'not-an-authentication-token' }],
    ['missing context', { ...snapshot(), task: { task_id: TASK } }],
    ['stale context', { ...snapshot(), task: { ...task, notice_state: 'notice_expired' } }],
  ])('never enables confirmation for %s in the server review', async (_label, reviewBody) => {
    const view = await direct(reviewBody)
    await view.findByRole('status')
    expect(view.queryByRole('button', { name: 'Close this contact task' })).toBeNull()
    expect(posts(view.calls)).toHaveLength(0)
    expect(view.onResolved).not.toHaveBeenCalled()
  })

  it.each([
    ['task_id', 'fictional-new-task'], ['member_ref', 'fictional-new-person'],
    ['notice_id', 'fictional-new-notice'], ['reason', 'channel_failed'],
    ['high_need', true], ['opened_at', '2026-09-13T00:00:00.000Z'],
    ['notice_owner_ref', 'fictional-new-owner'], ['notice_urgency', 'critical'],
    ['notice_harm_correction', true], ['notice_state', 'notice_expired'],
  ])('invalidates review when observed task %s changes, including change-and-restore', async (key, value) => {
    const view = await direct()
    const final = await view.findByRole('button', { name: 'Close this contact task' }) as HTMLButtonElement
    view.rerender(<main className="console"><ResolveAct e={{ ...task, [String(key)]: value }} seat={SEAT} onResolved={view.onResolved} /></main>)
    expect(final.disabled).toBe(true)
    view.rerender(<main className="console"><ResolveAct e={task} seat={SEAT} onResolved={view.onResolved} /></main>)
    expect(final.disabled).toBe(true)
    fireEvent.click(final)
    expect(posts(view.calls)).toHaveLength(0)
  })

  it.each([
    ['empty success', {}], ['wrong task', resolved({ task_id: 'fictional-wrong-task' })],
    ['wrong notice', resolved({ notice_id: 'fictional-wrong-notice' })],
    ['wrong person', resolved({ member_ref: 'fictional-wrong-person' })],
    ['wrong opening reason', resolved({ reason: 'channel_failed' })],
    ['wrong high-need flag', resolved({ high_need: true })],
    ['wrong actor', resolved({ resolved_by: 'fictional-other-operator' })],
    ['invalid closure time', resolved({ resolved_at: 'not-a-time' })],
    ['ambiguous closure time', resolved({ resolved_at: '1' })],
  ])('does not turn a 200 %s into a completed claim or reread', async (_label, body) => {
    const view = await withAct(SEAT, [body, 200])
    fireEvent.change(view.getByLabelText('How you reached them, in your words'), { target: { value: reason } })
    fireEvent.click(view.getByRole('button', { name: 'Review contact claim' }))
    fireEvent.click(await view.findByRole('button', { name: 'Close this contact task' }))
    await view.findByText(/The close request’s outcome is unknown/)
    expect(view.calls.filter(c => !c.init?.method)).toHaveLength(1)
    expect(posts(view.calls)).toHaveLength(1)
  })

  it.each([
    ['empty queue', { escalations: [] }, 200, 'The last inch has been reloaded.'],
    ['unreadable queue', { detail: 'Fictional reread failure.' }, 500, 'The last inch could not be reloaded.'],
    ['malformed queue', null, 200, 'The last inch could not be reloaded.'],
  ])('keeps success focus and attribution after an %s response', async (_label, body, status, suffix) => {
    const view = await withAct(SEAT, [resolved(), 200], [body, status as number])
    fireEvent.change(view.getByLabelText('How you reached them, in your words'), { target: { value: reason } })
    fireEvent.click(view.getByRole('button', { name: 'Review contact claim' }))
    fireEvent.click(await view.findByRole('button', { name: 'Close this contact task' }))
    await waitFor(() => expect(view.container.querySelector('.escactstatus')?.textContent).toContain(suffix))
    const result = view.container.querySelector('.escactstatus')!
    expect(document.activeElement).toBe(result)
    expect(result.getAttribute('role')).toBe('status')
    expect(result.textContent).toContain(`The contact task was closed by ${SEAT.display_name}.`)
    expect(result.textContent).not.toContain('delivered')
  })
})

describe('axe — the necessary layer, never the sufficient one', () => {
  it('finds no violation on the act on a queue row', async () => {
    const { container } = await withAct()
    const result = await axe.run(container, { resultTypes: ['violations'] })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })

  it('finds no violation on the last-inch surface', async () => {
    const { container } = await withEscalations({
      escalations: [esc({ member_ref: 'esc-hn', high_need: true })],
    })
    await waitFor(() =>
      expect(container.querySelector('.esccard')).toBeTruthy())
    const result = await axe.run(container, {
      resultTypes: ['violations', 'incomplete'],
    })
    if (result.incomplete.length) {
      console.log(`axe escalations: ${result.incomplete.length} rule(s) `
        + `INCOMPLETE (not passes): `
        + result.incomplete.map((r) => r.id).join(', '))
    }
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })
})

it.each([{detail:[{}]},null])('malformed error body %j never permits a second contact final', async body => {
  const ui=await withAct(SEAT,[body,422])
  fireEvent.change(ui.getByLabelText('How you reached them, in your words'),{target:{value:'Fictional contact account.'}})
  fireEvent.click(ui.getByRole('button',{name:'Review contact claim'}))
  fireEvent.click(await ui.findByRole('button',{name:'Close this contact task'}))
  await act(async()=>{await Promise.resolve()})
  fireEvent.click(ui.getByRole('button',{name:'Back to edit'}))
  const opener=ui.queryByRole('button',{name:'Review contact claim'}) as HTMLButtonElement|null
  if(opener&&!opener.disabled){fireEvent.click(opener);fireEvent.click(await ui.findByRole('button',{name:'Close this contact task'}))}
  await act(async()=>{await Promise.resolve()})
  expect(posts(ui.calls)).toHaveLength(1)
})

it('valid contact 422 retains the existing generic refusal and requires fresh review for retry', async () => {
  const body={detail:[{loc:['body','reason'],msg:'Value error',type:'value_error',input:'DO NOT RENDER RAW INPUT'}]}
  const ui=await withAct(SEAT,[body,422])
  fireEvent.change(ui.getByLabelText('How you reached them, in your words'),{target:{value:'Fictional contact account.'}})
  fireEvent.click(ui.getByRole('button',{name:'Review contact claim'}));fireEvent.click(await ui.findByRole('button',{name:'Close this contact task'}))
  await ui.findByText('the close was refused (422)')
  expect(ui.container.textContent).not.toContain('DO NOT RENDER RAW INPUT')
  fireEvent.click(ui.getByRole('button',{name:'Back to edit'}));fireEvent.click(ui.getByRole('button',{name:'Review contact claim'}))
  fireEvent.click(await ui.findByRole('button',{name:'Close this contact task'}));await waitFor(()=>expect(posts(ui.calls)).toHaveLength(2))
})
it('a malformed contact 401 immediately redacts the current action and does not restore it', async () => {
  const ui=await withAct(SEAT,[{detail:[]},401])
  fireEvent.change(ui.getByLabelText('How you reached them, in your words'),{target:{value:'Fictional contact account.'}})
  fireEvent.click(ui.getByRole('button',{name:'Review contact claim'}));fireEvent.click(await ui.findByRole('button',{name:'Close this contact task'}))
  await ui.findByText(/no operator is signed in/)
  expect(ui.queryAllByRole('button')).toHaveLength(0);expect(ui.container.textContent).not.toContain('esc-to-close')
  expect(posts(ui.calls)).toHaveLength(1)
})
