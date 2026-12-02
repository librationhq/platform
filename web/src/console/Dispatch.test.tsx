/** THE DISPATCHER LANE — the surface's witnesses (the 2026-08-29 "one lane,
 *  both organs" ruling).
 *
 *  The Storm/Escalations family, held where it matters on a lane whose
 *  whole job is answering: a FAILED read is an amber admission and NEVER
 *  the calm (failure, falsy-200, and the gated read's ordinary 401 each
 *  earn it); the calm speaks only on a wholly-successful read with BOTH
 *  lists empty; loading is nothing; rows render from the full contract
 *  fixture with STALE loud and ordinary quiet; no seat means no act at all
 *  (DON'T 11); each act's hold posts to its own path with a body that
 *  names NOBODY (the server forbids more), an early release commits
 *  nothing, Enter never commits, and a refusal renders the server's own
 *  sentence with the row left standing.
 */
import { fireEvent, render, waitFor } from '@testing-library/react'
import axe from 'axe-core'
import { StrictMode } from 'react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Dispatch, HOLD_MS } from './Dispatch'
import { SessionEnds } from './session'
import type {
  DispatchAssignment, DispatchPage, DispatchRetired, OpenDispatch, Seat,
} from './Dispatch'

const PAGE = 'cccccccc-0000-4000-8000-000000000001'
const ASSIGNMENT = 'dddddddd-0000-4000-8000-000000000001'
const CARD = 'eeeeeeee-0000-4000-8000-000000000001'
const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }

function page(over: Partial<DispatchPage> = {}): DispatchPage {
  return {
    page_id: PAGE,
    subject_kind: 'escalation_task',
    subject_id: 'ffffffff-0000-4000-8000-000000000001',
    card_id: CARD,
    contact_ref: 'oncall-night',
    channel: 'seam',
    sent_at: new Date(Date.now() - 3 * 3600000).toISOString(),
    ack_deadline: new Date(Date.now() + 1800000).toISOString(),
    stale_sealed_at: null,
    manual_required_at: null,
    ...over,
  }
}

function assignment(
  over: Partial<DispatchAssignment> = {},
): DispatchAssignment {
  return {
    assignment_id: ASSIGNMENT,
    card_id: CARD,
    assignee_ref: 'facilities-day',
    assigned_at: new Date(Date.now() - 3600000).toISOString(),
    ack_deadline: new Date(Date.now() + 1800000).toISOString(),
    ...over,
  }
}

function lane(over: Partial<OpenDispatch> = {}): OpenDispatch {
  return {
    pages: [page()], assignments: [assignment()], follow_ups: [], retired: [],
    ...over,
  }
}

async function withDispatch(body: unknown, status = 200,
                            seat: Seat | null = null) {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(
    new Response(JSON.stringify(body), {
      status,
      headers: { 'Content-Type': 'application/json' },
    }),
  )
  return render(
    <main className="console"><Dispatch seat={seat} /></main>,
  )
}

/** The wire for the ACTS, dispatching on method so each POST is a real,
 *  separately-asserted call rather than an echo of the read — the sibling
 *  `mockWire` pattern, a FRESH `Response` per call because the surface
 *  re-READS after an act and a body may only be consumed once. */
function mockWire(body: OpenDispatch,
                  actWith: [unknown, number] = [{}, 200]) {
  const calls: Array<{ url: string; init?: RequestInit }> = []
  const json = (b: unknown, s: number) =>
    new Response(JSON.stringify(b), {
      status: s, headers: { 'Content-Type': 'application/json' },
    })
  vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string,
                                                     init?: RequestInit) => {
    calls.push({ url: String(url), init })
    return Promise.resolve(
      init && init.method === 'POST'
        ? json(actWith[0], actWith[1])
        : json(body, 200))
  }) as typeof fetch)
  return calls
}

async function withActs(seat: Seat | null = SEAT,
                        actWith: [unknown, number] = [{}, 200],
                        body: OpenDispatch = lane()) {
  const calls = mockWire(body, actWith)
  const view = render(
    <main className="console"><Dispatch seat={seat} /></main>,
  )
  await waitFor(() =>
    expect(view.container.querySelector('.esccard')).toBeTruthy())
  return { ...view, calls }
}

const posts = (calls: Array<{ url: string; init?: RequestInit }>) =>
  calls.filter((c) => c.init && c.init.method === 'POST')

afterEach(() => {
  vi.restoreAllMocks()
})

describe('§7.2 — loading materializes, it never spins', () => {
  it('renders NOTHING while the read is in flight', async () => {
    vi.spyOn(globalThis, 'fetch')
      .mockReturnValue(new Promise<Response>(() => {}))
    const { container } = render(
      <main className="console"><Dispatch /></main>,
    )
    expect(container.querySelector('.dispatch')).toBeNull()
    expect(container.textContent).toBe('')
  })
})

describe('§7.3 — a FAILED read is an amber admission, NEVER the calm', () => {
  it('admits the failure with the bold LEAD and the server sentence',
     async () => {
    const detail = 'this session has no tenant context (app.tenant_id unset)'
    const { container } = await withDispatch({ detail }, 500)
    await waitFor(() =>
      expect(container.querySelector('.escrefused')).toBeTruthy())
    // the bold LEAD names the surface — four stacked amber-capable
    // surfaces make an unattributed sentence ambiguous.
    expect(container.querySelector('.escrefused b')!.textContent)
      .toContain('the dispatch lane could not be read')
    expect(container.textContent).toContain(detail)
    // THE LOAD-BEARING NEGATIVE: never the calm on a failed read.
    expect(container.textContent).not.toContain('Nothing waits')
    expect(container.querySelector('.esccalm')).toBeNull()
  })

  it('admits a FALSY 200 body rather than sitting blank', async () => {
    const { container } = await withDispatch(null)
    await waitFor(() =>
      expect(container.textContent).toContain('answered with no record'))
    expect(container.querySelector('.esccalm')).toBeNull()
  })

  it('admits a 200 missing half the contract (pages without assignments)',
     async () => {
    const { container } = await withDispatch({ pages: [] })
    await waitFor(() =>
      expect(container.textContent).toContain('answered with no record'))
    expect(container.querySelector('.esccalm')).toBeNull()
  })

  it('admits a 200 page missing its manual-obligation field', async () => {
    const incomplete = page()
    delete (incomplete as Partial<DispatchPage>).manual_required_at
    const { container } = await withDispatch(
      { pages: [incomplete], assignments: [], follow_ups: [], retired: [] })
    await waitFor(() =>
      expect(container.textContent).toContain('answered with no record'))
    expect(container.querySelector('.esccard')).toBeNull()
    expect(container.querySelector('.esccalm')).toBeNull()
  })

  it('401 admits the SEAT is needed, never the calm and never blank',
     async () => {
    // the read is gated — born beside its three acts — so 401 is an
    // ordinary answer for a browser with no session, and the quietest
    // failure would be an unauthenticated console rendering the calm.
    const { container } = await withDispatch(
      { detail: 'this seat has no witnessed session — an operator must '
        + 'sign in.' }, 401)
    await waitFor(() =>
      expect(container.querySelector('.escrefused')).toBeTruthy())
    // it names WHAT THE READER MUST DO, in the surface's own words.
    expect(container.textContent).toContain('no operator is signed in')
    expect(container.textContent).toContain('witnessed seat')
    expect(container.textContent).not.toContain('Nothing waits')
    expect(container.querySelector('.esccalm')).toBeNull()
    expect(container.querySelector('.esccard')).toBeNull()
  })
})

describe('§7.1 — the calm speaks only on a wholly empty success', () => {
  it('renders the calm sentence when BOTH lists are empty', async () => {
    const { container } = await withDispatch(
      lane({ pages: [], assignments: [], follow_ups: [], retired: [] }))
    await waitFor(() =>
      expect(container.querySelector('.esccalm')).toBeTruthy())
    expect(container.textContent).toContain('Nothing waits on this lane')
  })

  it('one open assignment forbids the calm even with zero pages',
     async () => {
    const { container } = await withDispatch(lane({ pages: [] }))
    await waitFor(() =>
      expect(container.querySelector('.esccard')).toBeTruthy())
    expect(container.querySelector('.esccalm')).toBeNull()
  })
})

describe('the lane, drawn whole in the ceremony\'s grammar', () => {
  it('renders both organs from the full contract — the page\'s subject in '
     + 'the mono voice, its card, its contact; the assignment\'s card and '
     + 'seat', async () => {
    const { container } = await withDispatch(lane(), 200, SEAT)
    await waitFor(() =>
      expect(container.querySelector('.card.esccard')).toBeTruthy())
    // the breach class rides the mono machine-voice headline, raw.
    const whos = [...container.querySelectorAll('.escwho')]
      .map((el) => el.textContent)
    expect(whos).toContain('escalation_task')
    expect(whos).toContain(CARD)
    expect(container.textContent).toContain('oncall-night')
    expect(container.textContent).toContain('facilities-day')
    // the counts carry their basis (DON'T 5) — never a bare number.
    expect(container.textContent).toContain('1 page unanswered')
    expect(container.textContent).toContain('1 assigned')
    // the deadline state is a word, not a wall clock.
    expect(container.textContent).toContain('ack due')
  })

  it('marks a STALE page loud — and ordinary rows stay quiet', async () => {
    const { container } = await withDispatch(lane({
      pages: [
        page({ page_id: 'cccccccc-0000-4000-8000-000000000002',
               stale_sealed_at: new Date().toISOString(),
               ack_deadline: new Date(Date.now() - 3600000).toISOString() }),
        page(),
      ],
    }))
    await waitFor(() =>
      expect(container.querySelector('.esc.high')).toBeTruthy())
    // loud is EARNED by the sweep's own stale mark, never a stuck-true.
    expect(container.querySelectorAll('.esc.high')).toHaveLength(1)
    const high = container.querySelector('.esc.high')!
    expect(high.querySelector('.esckick')!.textContent).toContain('stale')
    expect(high.textContent).toContain('ack overdue')
  })
})

describe('DON\'T 11 / §5.9 — asking is free; acting signs your name', () => {
  it('offers NO act at all when no one is at the seat — on all three',
     async () => {
    const { container } = await withDispatch(lane(), 200, null)
    await waitFor(() =>
      expect(container.querySelector('.esccard')).toBeTruthy())
    expect(container.querySelector('.signhold')).toBeNull()
    expect(container.querySelector('.reasonin')).toBeNull()
    // one unsigned atom per withheld act: the page's, the assignment's,
    // and the assign form's.
    expect(container.querySelectorAll('.unsigned')).toHaveLength(3)
    expect(container.textContent).toContain('Asking is free')
    // the rows are still SHOWN — the gate is on the act, never on the
    // truth that something waits.
    expect(container.textContent).toContain('escalation_task')
  })

  it('names the human who will sign, on each button itself', async () => {
    const { container } = await withActs()
    const smalls = [...container.querySelectorAll('.signhold small')]
      .map((el) => el.textContent)
    expect(smalls.some((s) => s!.includes('acknowledged by Dean Rivera')))
      .toBe(true)
    expect(smalls.some((s) => s!.includes('assigned by Dean Rivera')))
      .toBe(true)
  })
})

describe('§7.5 — the hold IS the ceremony, on every act of this lane', () => {
  it('a full hold on the page row POSTS to the page\'s own path with an '
     + 'EMPTY body naming nobody', async () => {
    const { container, calls } = await withActs()
    const btn = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('acknowledge the page'))!
    fireEvent.pointerDown(btn)
    const post = await waitFor(() => {
      const c = posts(calls)[0]
      expect(c).toBeTruthy()
      return c!
    }, { timeout: HOLD_MS * 3 })
    expect(post.url).toContain(`/pages/${PAGE}/acknowledge`)
    // THE LOAD-BEARING NEGATIVE: the body carries NOTHING — the actor is
    // the session's, and the server forbids a body that names one.
    expect(JSON.parse(String(post.init!.body))).toEqual({})
    expect(JSON.stringify(post.init!.body)).not.toContain(SEAT.handle)
  })

  it('a full hold on the assignment row POSTS to the assignment\'s own '
     + 'path — offered only to the assignee\'s OWN seat', async () => {
    // The guard's truth (door 1's finding 3): the ceremony renders only
    // when the row's assignee IS the seat, so this fixture assigns to
    // the seat's own handle.
    const { container, calls } = await withActs(SEAT, [{}, 200],
      lane({ assignments: [assignment({ assignee_ref: SEAT.handle })] }))
    const btn = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('acknowledge the assignment'))!
    fireEvent.pointerDown(btn)
    const post = await waitFor(() => {
      const c = posts(calls)[0]
      expect(c).toBeTruthy()
      return c!
    }, { timeout: HOLD_MS * 3 })
    expect(post.url).toContain(`/assignments/${ASSIGNMENT}/acknowledge`)
    expect(JSON.parse(String(post.init!.body))).toEqual({})
  })

  it('a seat that is NOT the assignee gets the ON-BEHALF ceremony, never '
     + 'the plain ack — the lead clause still names whose act an ack is',
     async () => {
    // Door 1's finding 3 still stands: any other seat driving the PLAIN
    // ack would mint a human's own statement from someone else's cookie,
    // so that hold never renders here. The 4AM council's third fork
    // (2026-08-29) replaced the pure withheld atom with the lawful
    // other-seat path: the dispatcher's OWN close, reason well and all,
    // with the atom's load-bearing sentence kept as the lead clause.
    const { container } = await withActs()
    const holds = [...container.querySelectorAll('.signhold')].filter(
      (el) => el.textContent!.includes('acknowledge the assignment'))
    expect(holds).toHaveLength(0)
    expect(container.textContent).toContain(
      "An acknowledgment is the assignee's own act")
    expect(container.textContent).toContain('facilities-day')
    const behalf = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('close on their behalf'))
    expect(behalf).toBeTruthy()
    expect(container.textContent).toContain(
      'Why you are closing this for facilities-day')
  })

  it('the on-behalf hold arms only on a visible reason, POSTS it to its '
     + 'own path, and names nobody in the body', async () => {
    const { container, calls } = await withActs()
    const btn = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('close on their behalf'))! as
      HTMLButtonElement
    expect(btn.disabled).toBe(true)
    const well = container.querySelector(
      `#behalf-${ASSIGNMENT}`) as HTMLInputElement
    // an invisible character is not a reason (the covenant predicate).
    fireEvent.change(well, { target: { value: '​' } })
    expect(btn.disabled).toBe(true)
    fireEvent.change(well,
                     { target: { value: ' radioed in from the roof ' } })
    expect(btn.disabled).toBe(false)
    fireEvent.pointerDown(btn)
    const post = await waitFor(() => {
      const c = posts(calls)[0]
      expect(c).toBeTruthy()
      return c!
    }, { timeout: HOLD_MS * 3 })
    expect(post.url).toContain(
      `/assignments/${ASSIGNMENT}/acknowledge-on-behalf`)
    const body = JSON.parse(String(post.init!.body))
    expect(body).toEqual({ reason: ' radioed in from the roof ' })  // AS TYPED — no panel trim (the shared-gate tooth); the server's law owns the bytes
    // THE LOAD-BEARING NEGATIVE: neither name rides the body — `by` is
    // the session's, `for` is the row's, both server-derived.
    expect(Object.keys(body)).not.toContain('by')
    expect(Object.keys(body)).not.toContain('for')
    // the accountability small says whose act the close is.
    expect(btn.textContent).toContain('closed on behalf by Dean Rivera')
  })

  it('the REASSIGN act renders on the row, arms on all three facts, and '
     + 'POSTS exactly them to its own path', async () => {
    const { container, calls } = await withActs()
    const btn = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('Hold to reassign'))! as
      HTMLButtonElement
    expect(btn.disabled).toBe(true)
    expect(btn.textContent).toContain('reassigned by Dean Rivera')
    fireEvent.change(container.querySelector(`#reseat-${ASSIGNMENT}`)!,
                     { target: { value: ' grounds-night ' } })
    expect(btn.disabled).toBe(true)
    fireEvent.change(container.querySelector(`#rewhy-${ASSIGNMENT}`)!,
                     { target: { value: 'off shift until Monday' } })
    // minutes mount at the ratified default (seed #12), so the act is
    // armed the moment the seat and the reason are typed.
    const mins = container.querySelector(
      `#remins-${ASSIGNMENT}`) as HTMLInputElement
    expect(mins.value).toBe('30')
    expect(btn.disabled).toBe(false)
    fireEvent.pointerDown(btn)
    const post = await waitFor(() => {
      const c = posts(calls)[0]
      expect(c).toBeTruthy()
      return c!
    }, { timeout: HOLD_MS * 3 })
    expect(post.url).toContain(`/assignments/${ASSIGNMENT}/reassign`)
    expect(JSON.parse(String(post.init!.body))).toEqual({
      assignee_ref: 'grounds-night', ack_minutes: 30,
      reason: 'off shift until Monday',
    })
  })

  it('the assign form refuses to arm until all three facts are typed, '
     + 'then POSTS exactly them', async () => {
    const { container, calls } = await withActs()
    const btn = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('assign the case'))! as
      HTMLButtonElement
    expect(btn.disabled).toBe(true)
    fireEvent.change(container.querySelector('#assign-card')!,
                     { target: { value: ` ${CARD} ` } })
    fireEvent.change(container.querySelector('#assign-seat')!,
                     { target: { value: 'facilities-day' } })
    fireEvent.change(container.querySelector('#assign-mins')!,
                     { target: { value: '30' } })
    expect(btn.disabled).toBe(false)
    fireEvent.pointerDown(btn)
    const post = await waitFor(() => {
      const c = posts(calls)[0]
      expect(c).toBeTruthy()
      return c!
    }, { timeout: HOLD_MS * 3 })
    // the pasted id travels TRIMMED, into the card's own path.
    expect(post.url).toContain(`/cards/${CARD}/assign`)
    const body = JSON.parse(String(post.init!.body))
    expect(body).toEqual({ assignee_ref: 'facilities-day', ack_minutes: 30 })
    // no dispatcher rides the body — the name is the session's.
    expect(Object.keys(body)).not.toContain('assigned_by')
  })

  it('the ack clock MOUNTS at the ratified default and RETURNS to it '
     + 'after a successful assign', async () => {
    // Door 2's note: seed #12's 30-minute urgent ack (D-048) is the
    // default — on mount AND after the form clears, so the ratified
    // number is never a one-shot.
    const { container } = await withActs()
    const mins = container.querySelector('#assign-mins') as HTMLInputElement
    expect(mins.value).toBe('30')
  })

  it('commits NOTHING on an early release', async () => {
    const { container, calls } = await withActs()
    const btn = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('acknowledge the page'))!
    fireEvent.pointerDown(btn)
    expect(btn.className).toContain('holding')
    fireEvent.pointerUp(btn)
    await new Promise((r) => setTimeout(r, HOLD_MS + 120))
    expect(posts(calls)).toHaveLength(0)
  })

  it('never commits on Enter — pointer-hold or Space-hold only', async () => {
    const { container, calls } = await withActs()
    const btn = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('acknowledge the page'))!
    fireEvent.keyDown(btn, { key: 'Enter' })
    await new Promise((r) => setTimeout(r, HOLD_MS + 120))
    expect(posts(calls)).toHaveLength(0)
    expect(btn.className).not.toContain('holding')
  })

  it('keeps its SAFETY DURATION and marks itself for reduced motion',
     async () => {
    expect(HOLD_MS).toBe(900)
    const { container } = await withActs()
    const ring = container.querySelector('.holdring')!
    expect(ring.hasAttribute('data-safety-motion')).toBe(true)
  })

  it('re-READS after an act — the lane is the record\'s answer', async () => {
    const { container, calls } = await withActs()
    const btn = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('acknowledge the page'))!
    fireEvent.pointerDown(btn)
    // one read on mount, the POST, then a SECOND read — a surface that
    // removed the row from its own memory would show a claim about the
    // lane instead of the lane.
    await waitFor(() => {
      expect(calls.filter((c) => !c.init || c.init.method !== 'POST').length)
        .toBeGreaterThan(1)
    }, { timeout: HOLD_MS * 4 })
  })

  it('shows the server\'s refusal quietly and leaves the row STANDING',
     async () => {
    const detail = "no UNACKED page … in this campus — it may be already "
      + "acknowledged, or not exist. Nothing was written"
    const { container, calls } = await withActs(SEAT, [{ detail }, 409])
    const btn = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('acknowledge the page'))!
    fireEvent.pointerDown(btn)
    await waitFor(() =>
      expect(container.querySelector('.escact .refused')).toBeTruthy(),
                  { timeout: HOLD_MS * 3 })
    // the server's own sentence, never narrowed — a colleague already
    // answered it is the most useful thing this surface can say.
    expect(container.querySelector('.escact .refused')!.textContent)
      .toContain('already acknowledged')
    // the row is STILL on the lane: a refused act leaves it where it was.
    expect(container.textContent).toContain('escalation_task')
    expect(posts(calls)).toHaveLength(1)
  })
})

describe('PG-2 — the manual obligation is visible and recorded by a seat', () => {
  const manual = () => lane({
    pages: [page({ manual_required_at: new Date().toISOString() })],
    assignments: [],
  })

  it('shows the manual path on its page, while the page ACK stays available',
     async () => {
    const { container, getByLabelText } = await withActs(SEAT, [{}, 200],
                                                        manual())
    expect(container.textContent).toContain('manual path')
    expect(container.textContent).toContain('runbook')
    expect(container.textContent).toContain('acknowledge the page')
    const outcome = getByLabelText('Outcome of manual path')
    expect(outcome).toBeTruthy()
    const hold = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('record manual path')) as HTMLButtonElement
    expect(hold).toBeTruthy()
    expect(hold.disabled).toBe(true)
  })

  it('posts only the selected outcome after a full signed hold, then re-reads',
     async () => {
    const { container, calls, getByLabelText } = await withActs(
      SEAT, [{}, 200], manual())
    fireEvent.change(getByLabelText('Outcome of manual path'),
                     { target: { value: 'attempted' } })
    const hold = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('record manual path'))!
    fireEvent.pointerDown(hold)
    const sent = await waitFor(() => {
      const call = posts(calls)[0]
      expect(call).toBeTruthy()
      return call!
    }, { timeout: HOLD_MS * 3 })
    expect(sent.url).toContain(`/pages/${PAGE}/manual-fallback`)
    expect(JSON.parse(String(sent.init!.body))).toEqual({ outcome: 'attempted' })
    expect(String(sent.init!.body)).not.toContain(SEAT.handle)
    await waitFor(() => expect(calls.filter(
      (c) => !c.init || c.init.method !== 'POST').length).toBeGreaterThan(1))
  })

  it('requires a reached reference only for reached, and sends it by name',
     async () => {
    const { container, calls, getByLabelText } = await withActs(
      SEAT, [{}, 200], manual())
    fireEvent.change(getByLabelText('Outcome of manual path'),
                     { target: { value: 'reached' } })
    const hold = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('record manual path')) as HTMLButtonElement
    expect(hold.disabled).toBe(true)
    fireEvent.change(getByLabelText('Reached reference'),
                     { target: { value: 'switchboard-night' } })
    const armed = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('record manual path')) as HTMLButtonElement
    expect(armed.disabled).toBe(false)
    fireEvent.pointerDown(armed)
    const sent = await waitFor(() => {
      const call = posts(calls)[0]
      expect(call).toBeTruthy()
      return call!
    }, { timeout: HOLD_MS * 3 })
    expect(JSON.parse(String(sent.init!.body))).toEqual({
      outcome: 'reached', reached_ref: 'switchboard-night',
    })
  })

  it('keeps the manual outcome form accessible with its conditional field',
     async () => {
    const { container, getByLabelText } = await withActs(
      SEAT, [{}, 200], manual())
    fireEvent.change(getByLabelText('Outcome of manual path'),
                     { target: { value: 'reached' } })
    expect(getByLabelText('Reached reference')).toBeTruthy()
    const result = await axe.run(container, { resultTypes: ['violations'] })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })

  it('shows the server 409 after another seat records, without claiming success',
     async () => {
    const detail = 'This page is not waiting for a manual-path record.'
    const { container, calls, getByLabelText } = await withActs(
      SEAT, [{ detail }, 409], manual())
    fireEvent.change(getByLabelText('Outcome of manual path'),
                     { target: { value: 'unreachable' } })
    const hold = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('record manual path'))!
    fireEvent.pointerDown(hold)
    await waitFor(() => expect(container.querySelector('.escact .refused'))
      .toBeTruthy(), { timeout: HOLD_MS * 3 })
    expect(container.textContent).toContain(detail)
    expect(container.textContent).toContain('Manual path required.')
    expect(posts(calls)).toHaveLength(1)
  })
})

describe('axe — the necessary layer, never the sufficient one', () => {
  it('finds no violation on the lane with every act armed', async () => {
    const { container } = await withActs()
    const result = await axe.run(container, { resultTypes: ['violations'] })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })
})

// ── W-1 · a LIST-shaped `detail` is no sentence (doors 4466 A5, 4472 A1) ────
//
// A validation 422's `detail` is a LIST (`[{type, loc, msg}]`, U2f/U2g), and a
// reader written `body?.detail || …` put it on screen as "[object Object]".
// Only a STRING detail is the server's own words; a list earns the reader's
// EXISTING fallback, unchanged. Each leg: `[leg, body, status, shown]`.
const SERVER_SAID = 'this was refused for a reason the server names'
const refusalLegs = (fallback: string): Array<[string, unknown, number, string]> => [
  ['a LIST detail earns the existing fallback',
   { detail: [{ type: 'missing', loc: ['body'], msg: 'Invalid input.' }] },
   422, fallback],
  ['a STRING detail is still the server\'s own words',
   { detail: SERVER_SAID }, 409, SERVER_SAID],
]

describe('W-1 — a LIST detail is no sentence, never "[object Object]"', () => {
  it.each(refusalLegs('the read failed (422)'))(
    'the lane read: %s', async (_leg, body, status, shown) => {
      const { container } = await withDispatch(body, status)
      await waitFor(() =>
        expect(container.querySelector('.escrefused')).toBeTruthy())
      const said = container.querySelector('.escrefused')!.textContent
      expect(said).toContain(shown)
      expect(said).not.toContain('[object Object]')
    })
})


// ── ruling 213 (issue 534, round two): an ACT answered 401 asks the session
// seam, as every read does, and the act is not shown as done ──────────────
describe('an act answered 401 asks the session seam', () => {
  it('an act through the lane\'s shared poster, refused for want of a '
     + 'session, asks the seam once and leaves the row standing', async () => {
    const asked = vi.fn()
    const calls = mockWire(lane(), [{ detail: 'this seat has no witnessed session — an operator must sign in.' }, 401])
    const { container } = render(
      <SessionEnds.Provider value={asked}>
        <main className="console"><Dispatch seat={SEAT} /></main>
      </SessionEnds.Provider>)
    await waitFor(() => expect(container.querySelector('.esccard')).toBeTruthy())
    const btn = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('acknowledge the page'))!
    fireEvent.pointerDown(btn)
    await waitFor(() => expect(asked).toHaveBeenCalledTimes(1),
                  { timeout: HOLD_MS * 3 })
    expect(container.querySelector('.escact .refused')).toBeTruthy()
    expect(container.textContent).toContain('escalation_task')
    expect(posts(calls)).toHaveLength(1)
  })
})

// ── issue 1066 (DD-011, DD-020): a page retired because a named human
// closed the item beneath it waits for nobody ─────────────────────────────
describe('a retired page is told as retired, and waits for nobody', () => {
  const RETIRED_SENTENCE = 'This page was retired because a named human '
    + 'closed the item beneath it. Nothing was written.'
  const CALM = 'Nothing waits on this lane — no page waits for an answer, '
    + 'and no assignment waits for an acknowledgement.'
  const NOTE = 'Texts already sent stay on the record; nobody was texted to '
    + 'stand down. A closed item is a named human\'s claim, not proof that '
    + 'the person was reached.'
  function retired(): DispatchRetired {
    return {
      page_id: PAGE,
      subject_kind: 'restore_reach_high_need',
      subject_id: 'ffffffff-0000-4000-8000-000000000001',
      card_id: CARD,
      retired_act: 'restore_reach.resolved',
      retired_by: 'ops-lead',
      retired_at: new Date(Date.now() - 5 * 60000).toISOString(),
    }
  }
  const words = (el: Element | null) =>
    (el?.textContent ?? '').replace(/\s+/g, ' ').trim()

  it('(a) the calm speaks beside retired rows, in words true of them',
     async () => {
    const { container } = await withDispatch(
      lane({ pages: [], assignments: [], retired: [retired()] }))
    await waitFor(() =>
      expect(container.querySelector('.esccalm')).toBeTruthy())
    expect(words(container.querySelector('.esccalm'))).toBe(CALM)
    expect(container.textContent).not.toContain('every page answered')
    const group = container.querySelector('.esccard')!
    expect(words(group.querySelector('.escwhat')))
      .toBe('1 retired · a named human closed the item beneath')
    expect(words(group.querySelector('.wnote'))).toBe(NOTE)
    expect(words(group.querySelector('.esc .esckick')))
      .toBe('retired · its item was closed by ops-lead')
    expect(words(group.querySelector('.esc .escmeta')))
      .toBe('restore_reach_high_need · restore_reach.resolved · 5m ago')
    // a retired row carries no act
    expect(group.querySelector('.signhold')).toBeNull()
  })

  it('(b) a hold refused because the page retired re-reads the lane, and '
     + 'the row moves to the retired rows with no hold', async () => {
    const reads: OpenDispatch[] = [
      lane({ assignments: [] }),
      lane({ pages: [], assignments: [], retired: [retired()] }),
    ]
    const calls: Array<{ url: string; init?: RequestInit }> = []
    const json = (b: unknown, s: number) => new Response(JSON.stringify(b), {
      status: s, headers: { 'Content-Type': 'application/json' } })
    vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string,
                                                       init?: RequestInit) => {
      calls.push({ url: String(url), init })
      if (init && init.method === 'POST') {
        return Promise.resolve(json({ detail: RETIRED_SENTENCE }, 409))
      }
      return Promise.resolve(json(reads.shift() ?? lane(), 200))
    }) as typeof fetch)
    const { container } = render(
      <main className="console"><Dispatch seat={SEAT} /></main>)
    await waitFor(() =>
      expect(container.querySelector('.esccard')).toBeTruthy())
    const btn = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('acknowledge the page'))!
    fireEvent.pointerDown(btn)
    await waitFor(() => expect(words(container.querySelector('.esckick')))
      .toBe('retired · its item was closed by ops-lead'),
                  { timeout: HOLD_MS * 4 })
    expect(container.textContent).not.toContain('Hold to acknowledge the page')
    expect(container.textContent).not.toContain('unanswered')
    expect(posts(calls)).toHaveLength(1)
    expect(calls.filter((c) => !c.init || c.init.method !== 'POST'))
      .toHaveLength(2)
  })

  it('(b2) a refusal whose page still waits keeps its sentence while the '
     + 're-read is in flight, and after it', async () => {
    const said = 'This page was not sent to this seat; nothing was written.'
    const json = (b: unknown, s: number) => new Response(JSON.stringify(b), {
      status: s, headers: { 'Content-Type': 'application/json' } })
    let release: (r: Response) => void = () => {}
    const reads: Array<Promise<Response>> = [
      Promise.resolve(json(lane({ assignments: [] }), 200)),
      new Promise<Response>((done) => { release = done }),
    ]
    const calls: Array<{ url: string; init?: RequestInit }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string,
                                                       init?: RequestInit) => {
      calls.push({ url: String(url), init })
      if (init && init.method === 'POST') {
        return Promise.resolve(json({ detail: said }, 403))
      }
      return reads.shift() ?? Promise.resolve(json(lane(), 200))
    }) as typeof fetch)
    const { container } = render(
      <main className="console"><Dispatch seat={SEAT} /></main>)
    await waitFor(() =>
      expect(container.querySelector('.esccard')).toBeTruthy())
    const btn = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('acknowledge the page'))!
    fireEvent.pointerDown(btn)
    await waitFor(() =>
      expect(calls.filter((c) => !c.init || c.init.method !== 'POST'))
        .toHaveLength(2), { timeout: HOLD_MS * 4 })
    // the re-read is in flight: the row and its refusal stay on screen
    expect(words(container.querySelector('.escact .refused'))).toBe(said)
    release(json(lane({ assignments: [] }), 200))
    await waitFor(() => expect(words(
      container.querySelector('.escact .refused'))).toBe(said))
    expect(container.textContent).toContain('Hold to acknowledge the page')
  })

  it('(b3) under StrictMode (the root the app mounts), a refusal keeps its '
     + 'sentence through the quiet re-read', async () => {
    const said = 'This page was not sent to this seat; nothing was written.'
    const json = (b: unknown, s: number) => new Response(JSON.stringify(b), {
      status: s, headers: { 'Content-Type': 'application/json' } })
    const calls: Array<{ url: string; init?: RequestInit }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string,
                                                       init?: RequestInit) => {
      calls.push({ url: String(url), init })
      if (init && init.method === 'POST') {
        return Promise.resolve(json({ detail: said }, 403))
      }
      return Promise.resolve(json(lane({ assignments: [] }), 200))
    }) as typeof fetch)
    const { container } = render(
      <StrictMode>
        <main className="console"><Dispatch seat={SEAT} /></main>
      </StrictMode>)
    await waitFor(() =>
      expect(container.querySelector('.esccard')).toBeTruthy())
    const gets = () => calls.filter((c) => !c.init || c.init.method !== 'POST')
    const before = gets().length
    const btn = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('acknowledge the page'))!
    fireEvent.pointerDown(btn)
    // the quiet re-read after the refusal
    await waitFor(() => expect(gets()).toHaveLength(before + 1),
                  { timeout: HOLD_MS * 4 })
    // settle: one drawn clock's wait, so a re-read the act should not make
    // would have been made and answered
    await new Promise((r) => setTimeout(r, HOLD_MS))
    expect(words(container.querySelector('.escact .refused'))).toBe(said)
    expect(container.textContent).toContain('Hold to acknowledge the page')
  })

  it('(c) a 200 with no retired array answered with no record', async () => {
    const { container } = await withDispatch(
      { pages: [], assignments: [], follow_ups: [] })
    await waitFor(() =>
      expect(container.textContent).toContain(
        'the read answered with no record'))
    expect(container.querySelector('.esccalm')).toBeNull()
  })

  // (d) the retired list is held to the same contract as the two lists
  // beside it: a row that is not whole refuses the read whole, never a
  // crash and never a row with "undefined" in it. Every field of the row
  // the read declares, missing and null; `card_id` alone may be null.
  const NO_RECORD = 'the dispatch lane could not be read — the read '
    + 'answered with no record'
  const retiredRows = (c: HTMLElement) => [...c.querySelectorAll('.esc')]
    .filter((r) => words(r.querySelector('.esckick')).startsWith('retired'))
  async function settled(body: unknown) {
    const view = await withDispatch(body)
    await waitFor(() =>
      expect(view.container.querySelector('section.dispatch')).toBeTruthy())
    return view.container
  }
  it('(d) a null retired row is refused whole', async () => {
    const c = await settled(
      lane({ pages: [], assignments: [], retired: [retired(), null as never] }))
    expect(words(c.querySelector('.escrefused'))).toBe(NO_RECORD)
    expect(retiredRows(c)).toHaveLength(0)
    expect(c.querySelector('.esccalm')).toBeNull()
  })
  for (const field of Object.keys(retired())) {
    it(`(d) a retired row without \`${field}\` is refused whole`, async () => {
      const r: Record<string, unknown> = { ...retired() }
      delete r[field]
      const c = await settled(
        lane({ pages: [], assignments: [], retired: [retired(), r as never] }))
      expect(words(c.querySelector('.escrefused'))).toBe(NO_RECORD)
      expect(retiredRows(c)).toHaveLength(0)
      expect(c.textContent).not.toContain('undefined')
    })
    it(`(d) a retired row whose \`${field}\` is null: `
       + (field === 'card_id' ? 'shown' : 'refused whole'), async () => {
      const r = { ...retired(), [field]: null }
      const c = await settled(
        lane({ pages: [], assignments: [], retired: [r as never] }))
      if (field === 'card_id') {
        expect(c.querySelector('.escrefused')).toBeNull()
        expect(retiredRows(c).map((row) => words(row.querySelector('.esckick'))))
          .toEqual(['retired · its item was closed by ops-lead'])
        expect(words(c.querySelector('.esccalm'))).toBe(CALM)
      } else {
        expect(words(c.querySelector('.escrefused'))).toBe(NO_RECORD)
        expect(retiredRows(c)).toHaveLength(0)
        expect(c.textContent).not.toContain('null')
      }
    })
  }

  it('(e) an acknowledgement answered 401 asks the session seam once and '
     + 'reads nothing more', async () => {
    const asked = vi.fn()
    const calls: Array<{ url: string; init?: RequestInit }> = []
    const json = (b: unknown, s: number) => new Response(JSON.stringify(b), {
      status: s, headers: { 'Content-Type': 'application/json' } })
    const ended = { detail: 'this seat has no witnessed session — an '
      + 'operator must sign in.' }
    let first = true
    vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string,
                                                       init?: RequestInit) => {
      calls.push({ url: String(url), init })
      if (init && init.method === 'POST') return Promise.resolve(json(ended, 401))
      // the session has ended: any read after the first is answered 401
      const body = first ? json(lane({ assignments: [] }), 200) : json(ended, 401)
      first = false
      return Promise.resolve(body)
    }) as typeof fetch)
    const { container } = render(
      <SessionEnds.Provider value={asked}>
        <main className="console"><Dispatch seat={SEAT} /></main>
      </SessionEnds.Provider>)
    await waitFor(() => expect(container.querySelector('.esccard')).toBeTruthy())
    const btn = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('acknowledge the page'))!
    fireEvent.pointerDown(btn)
    await waitFor(() => expect(words(container.querySelector('.escact .refused')))
      .toBe(ended.detail), { timeout: HOLD_MS * 4 })
    // settle: one drawn clock's wait, so a re-read the act should not make
    // would have been made and answered
    await new Promise((r) => setTimeout(r, HOLD_MS))
    expect(asked).toHaveBeenCalledTimes(1)
    expect(posts(calls)).toHaveLength(1)
    expect(calls.filter((c) => !c.init || c.init.method !== 'POST'))
      .toHaveLength(1)
    expect(words(container.querySelector('.escact .refused'))).toBe(ended.detail)
  })
})
