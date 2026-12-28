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

import { Escalations, HOLD_MS } from './Escalations'
import { SessionEnds } from './session'
import type { Escalation, OpenEscalations, Seat } from './Escalations'

const N1 = 'aaaaaaaa-0000-4000-8000-000000000001'
const TASK = 'bbbbbbbb-0000-4000-8000-000000000001'
const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }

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
      <Escalations />
    </main>,
  )
}

/** The wire for the ACT (R4a), dispatching on URL so the POST is a real,
 *  separately-asserted call rather than an echo of the read — the `CaseRoom.
 *  test.tsx` `mockWire` pattern, and a FRESH `Response` per call because the
 *  surface re-READS after a close and a body may only be consumed once.
 *  Returns the call log. */
function mockWire(body: unknown, resolveWith: [unknown, number] = [{}, 200]) {
  const calls: Array<{ url: string; init?: RequestInit }> = []
  const json = (b: unknown, s: number) =>
    new Response(JSON.stringify(b), {
      status: s, headers: { 'Content-Type': 'application/json' },
    })
  vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string,
                                                     init?: RequestInit) => {
    calls.push({ url: String(url), init })
    return Promise.resolve(
      String(url).includes('/resolve')
        ? json(resolveWith[0], resolveWith[1])
        : json(body, 200))
  }) as typeof fetch)
  return calls
}

async function withAct(seat: Seat | null = SEAT,
                       resolveWith: [unknown, number] = [{}, 200]) {
  const calls = mockWire(
    { escalations: [esc({ member_ref: 'esc-to-close' })] } as OpenEscalations,
    resolveWith)
  const view = render(
    <main className="console"><Escalations seat={seat} /></main>,
  )
  await waitFor(() =>
    expect(view.container.querySelector('.esccard')).toBeTruthy())
  return { ...view, calls }
}

const posts = (calls: Array<{ url: string; init?: RequestInit }>) =>
  calls.filter((c) => c.url.includes('/resolve'))

afterEach(() => {
  vi.restoreAllMocks()
})

describe('§7.2 — loading materializes, it never spins', () => {
  it('renders NOTHING while the read is in flight', async () => {
    vi.spyOn(globalThis, 'fetch')
      .mockReturnValue(new Promise<Response>(() => {}))
    const { container } = render(
      <main className="console"><Escalations /></main>,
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
      esc({ member_ref: 'esc-ordinary', high_need: false }),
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

  it('shows the approved expired-dispatch reason beside the named high-need person',
     async () => {
    const { container } = await withEscalations({ escalations: [esc({
      member_ref: 'esc-expired-high', high_need: true,
      reason: 'dispatch_expired', notice_state: 'dispatch_expired',
    })] } satisfies OpenEscalations)
    const row = await waitFor(() => {
      const el = container.querySelector('.esc.high')
      expect(el).toBeTruthy()
      return el!
    })
    expect(row.querySelector('.escwho')!.textContent).toBe('esc-expired-high')
    expect(row.querySelector('.esckick')!.textContent).toContain('high need')
    const why = row.querySelector('.escwhy')!.textContent!
    expect(why).toBe(
      'The notice expired before dispatch finished. The record does not confirm '
      + 'reach for this person. A human must check the last inch.')
    expect(why).not.toContain('DRAFT')
    expect(why).not.toContain('dispatch_expired')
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
      expect(container.textContent).toContain('answered with no record'))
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

// ── R4a · THE RESOLVE ACT — a named human closes the last inch ─────────────
//
// The properties the python witnesses cannot see: that the ceremony on a queue
// row IS the approve ceremony (900ms, a typed reason, no Enter, an early
// release committing nothing, the safety duration marked for reduced motion),
// that the button names the human who signs, that no session means no act at
// all, and that a refused close is shown quietly with the row left standing.
describe('DON\'T 11 / §5.9 — asking is free; acting signs your name', () => {
  it('names the human who will close it, on the button itself', async () => {
    const { container } = await withAct()
    const small = container.querySelector('.signhold small')!.textContent!
    // THE PIN MOVED WITH THE RULING (`A43-RAT 2026-08-15`, Round 1): the
    // three acts he did not draw unify on `<past-participle> by {name}`, so
    // this read `closes as Dean Rivera` until the sitting settled the class.
    expect(small).toContain('closed by Dean Rivera')
    expect(small).toContain('reason required')
  })

  it('offers NO act at all when no one is at the seat', async () => {
    const { container } = await withAct(null)
    expect(container.querySelector('.signhold')).toBeNull()
    expect(container.querySelector('.reasonin')).toBeNull()
    expect(container.textContent).toContain('Asking is free')
    // the person is still SHOWN — the gate is on the act, never on the truth
    // that somebody is unreached.
    expect(container.textContent).toContain('esc-to-close')
  })
})

describe('§7.5 — the hold IS the ceremony, on the last inch too', () => {
  it('refuses to arm without a typed reason', async () => {
    const { container } = await withAct()
    const btn = container.querySelector('.signhold') as HTMLButtonElement
    expect(btn.disabled).toBe(true)
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'called them at the front desk' } })
    expect((container.querySelector('.signhold') as HTMLButtonElement).disabled)
      .toBe(false)
  })

  it('commits NOTHING on an early release', async () => {
    const { container, calls } = await withAct()
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'too quick' } })
    const btn = container.querySelector('.signhold')!
    fireEvent.pointerDown(btn)
    expect(btn.className).toContain('holding')
    fireEvent.pointerUp(btn)
    await new Promise((r) => setTimeout(r, HOLD_MS + 120))
    expect(posts(calls)).toHaveLength(0)
  })

  it('a full hold POSTS a reason and NOTHING that names a resolver',
     async () => {
    const { container, calls } = await withAct()
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'reached them at Reach Hall' } })
    fireEvent.pointerDown(container.querySelector('.signhold')!)
    const post = await waitFor(() => {
      const c = posts(calls)[0]
      expect(c).toBeTruthy()
      return c!
    }, { timeout: HOLD_MS * 3 })
    // the ACT'S OWN id — the task, not the (notice, member) pair the row is
    // rendered by. Closing the wrong row is the failure this asserts against.
    expect(post.url).toContain(`/escalations/${TASK}/resolve`)
    expect(post.init!.method).toBe('POST')
    const body = JSON.parse(String(post.init!.body))
    expect(body).toEqual({ reason: 'reached them at Reach Hall' })
    // THE LOAD-BEARING NEGATIVE: no resolver rides the body. The name is the
    // session's, and the server FORBIDS a body that carries one.
    expect(Object.keys(body)).not.toContain('resolved_by')
    expect(JSON.stringify(body)).not.toContain(SEAT.handle)
  })

  it('never closes on Enter — pointer-hold or Space-hold only', async () => {
    const { container, calls } = await withAct()
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'a reason' } })
    const btn = container.querySelector('.signhold')!
    fireEvent.keyDown(btn, { key: 'Enter' })
    await new Promise((r) => setTimeout(r, HOLD_MS + 120))
    expect(posts(calls)).toHaveLength(0)
    expect(btn.className).not.toContain('holding')
  })

  it.each([
    ['a control-click, the Mac right-click', { ctrlKey: true }, 0],
    ['a right-click', { button: 2, buttons: 2 }, 0],
    ['a plain press', {}, 1],
    ['a finger', { pointerType: 'touch' }, 1],
    ['a pen', { pointerType: 'pen' }, 1],
  ])('only a plain press closes the last inch: %s held for the full 900ms',
     async (_name, press, sent) => {
    // The browser's own menu can take the release of a control-click; a hold
    // it started would then record a person as reached by itself.
    const { container, calls } = await withAct()
    const btn = container.querySelector('.signhold') as HTMLButtonElement
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'called the hall desk' } })
    vi.useFakeTimers()
    try {
      fireEvent.pointerDown(btn, {
        pointerId: 1, pointerType: 'mouse', isPrimary: true, button: 0, buttons: 1, ...press,
      })
      const started = btn.classList.contains('holding')
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 200) })
      expect(posts(calls)).toHaveLength(sent)
      expect(started).toBe(sent === 1)
    } finally {
      vi.useRealTimers()
    }
  })

  it('keeps its SAFETY DURATION and marks itself for reduced motion',
     async () => {
    // §7.5's law: the hold keeps its full duration under
    // `prefers-reduced-motion` — "it is safety, not decoration". The CSS half
    // is the `data-safety-motion` marker (§11-A10) the reduced-motion block
    // excludes; the JS half is this clock. `test_console_design.py` holds
    // EVERY console `HOLD_MS` equal to `--dur-hold-sign`, which is why this
    // file's constant cannot drift from the case-room's.
    expect(HOLD_MS).toBe(900)
    const { container } = await withAct()
    const ring = container.querySelector('.holdring')!
    expect(ring.hasAttribute('data-safety-motion')).toBe(true)
  })

  it('re-READS after a close — the queue is the record\'s answer', async () => {
    const { container, calls } = await withAct()
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'reached by phone' } })
    fireEvent.pointerDown(container.querySelector('.signhold')!)
    // one read on mount, the POST, then a SECOND read — a surface that
    // removed the row from its own memory would show a claim about the last
    // inch instead of the last inch.
    await waitFor(() => {
      expect(calls.filter((c) => !c.url.includes('/resolve')).length)
        .toBeGreaterThan(1)
    }, { timeout: HOLD_MS * 4 })
    expect(container.querySelector('.breakage')).toBeNull()
  })

  it('shows the server\'s refusal quietly and leaves the person STANDING',
     async () => {
    const detail = 'restore-reach task … was already closed at 2026-08-13T09:'
      + '00:00+00:00 by \'ops-lead\''
    const { container, calls } = await withAct(SEAT, [{ detail }, 409])
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'a reason' } })
    fireEvent.pointerDown(container.querySelector('.signhold')!)
    await waitFor(() =>
      expect(container.querySelector('.escact .refused')).toBeTruthy(),
                  { timeout: HOLD_MS * 3 })
    // the server's own sentence, not narrowed — a colleague already walked it
    // is the most useful thing this surface can say.
    expect(container.querySelector('.escact .refused')!.textContent)
      .toContain('already closed')
    // NEVER alarm, and the person is STILL ON THE QUEUE: a refused close must
    // leave them exactly where they were.
    expect(container.querySelector('.breakage')).toBeNull()
    expect(container.textContent).toContain('esc-to-close')
    expect(posts(calls)).toHaveLength(1)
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
    'the last-inch read: %s', async (_leg, body, status, shown) => {
      const { container } = await withEscalations(body, status)
      await waitFor(() =>
        expect(container.querySelector('.escrefused')).toBeTruthy())
      const said = container.querySelector('.escrefused')!.textContent
      expect(said).toContain(shown)
      expect(said).not.toContain('[object Object]')
    })

  it.each(refusalLegs('the close was refused (422)'))(
    'the close: %s', async (_leg, body, status, shown) => {
      const { container } = await withAct(SEAT, [body, status])
      fireEvent.change(container.querySelector('.reasonin')!,
                       { target: { value: 'a reason' } })
      fireEvent.pointerDown(container.querySelector('.signhold')!)
      await waitFor(() =>
        expect(container.querySelector('.escact .refused')).toBeTruthy(),
                    { timeout: HOLD_MS * 3 })
      const said = container.querySelector('.escact .refused')!.textContent
      expect(said).toContain(shown)
      expect(said).not.toContain('[object Object]')
    })
})


// ── ruling 213 (issue 534, round two): an ACT answered 401 asks the session
// seam, as every read does, and the act is not shown as done ──────────────
describe('an act answered 401 asks the session seam', () => {
  it('the close, refused for want of a session, asks the seam once and stays '
     + 'undone', async () => {
    const asked = vi.fn()
    const calls = mockWire(
      { escalations: [esc({ member_ref: 'esc-to-close' })] } as OpenEscalations,
      [{ detail: 'this seat has no witnessed session — an operator must sign in.' }, 401])
    const { container } = render(
      <SessionEnds.Provider value={asked}>
        <main className="console"><Escalations seat={SEAT} /></main>
      </SessionEnds.Provider>)
    await waitFor(() => expect(container.querySelector('.esccard')).toBeTruthy())
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'reached her by phone' } })
    fireEvent.pointerDown(container.querySelector('.signhold')!)
    await waitFor(() => expect(asked).toHaveBeenCalledTimes(1),
                  { timeout: HOLD_MS * 3 })
    expect(container.querySelector('.escact .refused')).toBeTruthy()
    expect(posts(calls)).toHaveLength(1)
    expect(container.textContent).toContain('esc-to-close')
  })
})
