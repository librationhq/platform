// C5-8 — THE QUARANTINE'S CARD, CHECKED.
//
// **FOUNDER RULING C5-8 (THE FIFTH COUNCIL, 2026-08-14):** *"§11-A42: the
// quarantine gets A CARD IN THE ESCALATIONS GRAMMAR"* — reusing the last-inch
// surface's exact shape, inventing no visual language he did not draw.
//
// **NOT GATED, for the reason `Escalations.test.tsx` states**: `web/` sits
// outside every gate; the layer that IS gated over these files is
// `packages/spine/tests/test_console_design.py` (colour literals, a third
// font, a size that is not a rung, an inline style, the two hold clocks, and
// since this arc the MACHINE VOICE on the composed reason). The properties
// here are the ones the python witnesses cannot see:
//
//   1. **THE MACHINE-COMPOSED REASON IS RENDERED VERBATIM, IN THE MONO
//      SLOT** — it is free text outside all six of R8's registries, so no
//      lexicon can be total over it; the surface must show what the machine
//      CLAIMED, because judging whether that claim is FALSE about the payload
//      is the operator's whole job (the P1's own shape);
//   2. a `tripwire_lexicon` row lands LOUDLY (amber attention, never alarm) —
//      an EMERGENCY was destroyed — and an ordinary one does not;
//   3. the payload's claims are shown AS claims, and a missing one is SAID;
//   4. an empty dead-letter is §7.1's calm; a FAILED read and a 401 are amber
//      admissions and NEVER the calm — a false calm here says "nothing was
//      destroyed", the most dangerous lie this surface can tell;
//   5. the act is the SAME §7.5 ceremony (900ms, typed reason, no Enter, an
//      early release committing nothing), it names the human the SERVER will
//      record, and it is not offered at all to an empty seat;
//   6. a row the act REFUSES (`readmittable: false`) is still SHOWN and gets
//      no button — a face that offered it would tease a recovery that cannot
//      happen and would fabricate a report out of a staged event;
//   7. **`overflowed` IS NOT SMOOTHED INTO SUCCESS** — the route returns the
//      word deliberately, and "back in the queue" and "on the desk" are two
//      different facts.
import { act, fireEvent, render, waitFor, within } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { HOLD_MS, Quarantine } from './Quarantine'
import { Drafts, SeatMemoryScope, SessionEnds, useSeatMemory } from './session'
import type { OpenQuarantine, Quarantined, Seat } from './Quarantine'

const QID = 'cccccccc-0000-4000-8000-000000000001'
const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
/** The P1's own row, verbatim from `test_console_quarantine.py`'s fixture:
 *  a lawful emergency SMS filed under a reason FALSE about it. */
const P1_REASON = 'undrainable intake_overflow row: ValueError'

function row(over: Partial<Quarantined> = {}): Quarantined {
  return {
    quarantine_id: QID,
    reason: P1_REASON,
    quarantined_at: '2026-08-14T09:00:00.000Z',
    source: 'spine.intake_overflow',
    readmittable: true,
    claimed_channel: 'member_sms',
    claimed_tier: 'unverified',
    claimed_lane: 'normal',
    ...over,
  }
}

async function withQuarantine(body: unknown, status = 200) {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(
    new Response(JSON.stringify(body), {
      status,
      headers: { 'Content-Type': 'application/json' },
    }),
  )
  return render(
    <main className="console">
      <Quarantine />
    </main>,
  )
}

/** The wire for the ACT, dispatching on URL so the POST is a real,
 *  separately-asserted call rather than an echo of the read — the
 *  `Escalations.test.tsx` `mockWire` pattern, with a FRESH `Response` per
 *  call because the surface re-READS after an act. */
function mockWire(body: unknown, readmitWith: [unknown, number] = [
  { disposition: 'admitted' }, 200]) {
  const calls: Array<{ url: string; init?: RequestInit }> = []
  const json = (b: unknown, s: number) =>
    new Response(JSON.stringify(b), {
      status: s, headers: { 'Content-Type': 'application/json' },
    })
  vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string,
                                                     init?: RequestInit) => {
    calls.push({ url: String(url), init })
    return Promise.resolve(
      String(url).includes('/readmit')
        ? json(readmitWith[0], readmitWith[1])
        : json(body, 200))
  }) as typeof fetch)
  return calls
}

async function withAct(seat: Seat | null = SEAT,
                       readmitWith: [unknown, number] = [
                         { disposition: 'admitted' }, 200]) {
  const calls = mockWire({ quarantined: [row()] } as OpenQuarantine,
                         readmitWith)
  const view = render(
    <main className="console"><Quarantine seat={seat} /></main>,
  )
  await waitFor(() =>
    expect(view.container.querySelector('.esccard')).toBeTruthy())
  return { ...view, calls }
}

const posts = (calls: Array<{ url: string; init?: RequestInit }>) =>
  calls.filter((c) => c.url.includes('/readmit'))

afterEach(() => {
  vi.restoreAllMocks()
})

describe('§7.2 — loading materializes, it never spins', () => {
  it('renders NOTHING while the read is in flight', async () => {
    vi.spyOn(globalThis, 'fetch')
      .mockReturnValue(new Promise<Response>(() => {}))
    const { container } = render(
      <main className="console"><Quarantine /></main>,
    )
    expect(container.querySelector('.quarantine')).toBeNull()
    expect(container.querySelector('[role="progressbar"]')).toBeNull()
    expect(container.textContent).toBe('')
  })
})

describe('THE MACHINE-COMPOSED REASON stays in the MACHINE VOICE (§3.1)',
         () => {
  it('renders the reason VERBATIM in the mono slot — never re-worded',
     async () => {
    // **THE DECISION §11-A42 LEFT OPEN, MADE AND HELD BY A TEST.** `reason`
    // is free text the machine composes at the moment of destruction, so it
    // is outside all six of R8's registries and NO lexicon entry can be made
    // total over it. Three readings were possible; only rendering it raw in
    // the machine's own voice is honest, because the operator's whole job is
    // to judge whether this sentence is FALSE about the payload it filed —
    // which is exactly what the P1 was.
    //
    // SABOTAGE — map it, gloss it, or move it out of `.escwho` — turns this
    // witness red.
    const { container } = await withQuarantine({ quarantined: [row()] })
    await waitFor(() =>
      expect(container.querySelector('.esccard')).toBeTruthy())
    const said = container.querySelector('.escwho')!
    expect(said.textContent).toBe(P1_REASON)
    // …and it is the MONO slot — the same atom the last inch gives the member
    // ref, because both are what the MACHINE produced (§3.1). The class IS
    // the voice; jsdom loads no CSS, so the class name is what can be held.
    expect(said.className).toBe('escwho')
  })

  it('renders an UNKNOWN reason exactly as well — the domain is unbounded',
     async () => {
    // The proof that no map could have worked: the next migration's exception
    // class is already in this domain. A surface that mapped what it knew
    // would render the unknown ones bare anyway, with the added lie that the
    // mapped ones looked authoritative.
    const odd = 'unfoldable staging row: SomeTypeNobodyHasWrittenYet'
    const { container } = await withQuarantine({
      quarantined: [row({ reason: odd })],
    })
    await waitFor(() =>
      expect(container.querySelector('.escwho')).toBeTruthy())
    expect(container.querySelector('.escwho')!.textContent).toBe(odd)
  })
})

describe('a DESTROYED EMERGENCY lands LOUDLY (the amber attention register)',
         () => {
  const data: OpenQuarantine = {
    quarantined: [
      row({ quarantine_id: 'q-emergency', claimed_lane: 'tripwire_lexicon' }),
      row({ quarantine_id: 'q-ordinary', claimed_lane: 'normal',
            reason: 'queue row names no usable source_channel' }),
    ],
  }

  it('flags the tripwire-lane row with the amber classification', async () => {
    const { container } = await withQuarantine(data)
    const high = await waitFor(() => {
      const el = container.querySelector('.esc.high')
      expect(el).toBeTruthy()
      return el!
    })
    expect(high.querySelector('.esckick')!.textContent!.toLowerCase())
      .toContain('emergency lane')
    expect(high.textContent).toContain('tripwire_lexicon')
  })

  it('does NOT flag an ordinary destroyed row — loud is EARNED', async () => {
    const { container } = await withQuarantine(data)
    await waitFor(() => expect(container.querySelector('.esc')).toBeTruthy())
    const ordinary = [...container.querySelectorAll('.esc')].find(
      (el) => el.textContent!.includes('no usable source_channel'))!
    expect(ordinary.className).not.toContain('high')
    // a surface where EVERY row were loud would pass a stuck-true just as
    // happily, so the negative is asserted beside the positive.
    expect(container.querySelectorAll('.esc.high')).toHaveLength(1)
  })

  it('NEVER takes the alarm register — §2.3 reserves it for breakage',
     async () => {
    const { container } = await withQuarantine(data)
    await waitFor(() =>
      expect(container.querySelector('.esc.high')).toBeTruthy())
    expect(container.querySelector('.breakage')).toBeNull()
  })

  it('shows the payload\'s CLAIMS as claims, and SAYS a missing one',
     async () => {
    const { container } = await withQuarantine({
      quarantined: [row({ claimed_channel: null, claimed_tier: null,
                          claimed_lane: null })],
    })
    await waitFor(() =>
      expect(container.querySelector('.escmeta')).toBeTruthy())
    // DON'T 6 — an absent claim is SAID, never faked and never blank. This is
    // the P1's own row: a payload whose channel the machine could not read.
    expect(container.querySelector('.escmeta')!.textContent)
      .toContain('the payload names no channel')
  })

  it('renders the destruction as an ELAPSED AGE, never a wall clock',
     async () => {
    // `Escalations.tsx`'s own reason: on a standing queue a bare HH:MM reads
    // like a time TODAY, so a three-day-old destruction would look minutes
    // old. And the word is `destroyed`, never `reported` — the enqueue moment
    // is not in the record at all (`quarantine_read.py`), so this clock is an
    // upper bound and the surface must not claim it is the person's moment.
    const stale = new Date(Date.now() - 3 * 86400000 - 31 * 60000).toISOString()
    const { container } = await withQuarantine({
      quarantined: [row({ quarantined_at: stale })],
    })
    await waitFor(() =>
      expect(container.querySelector('.escmeta')).toBeTruthy())
    const meta = container.querySelector('.escmeta')!.textContent!
    expect(meta).toMatch(/destroyed\s*3d\s*ago/)
    expect(meta).not.toMatch(/\d\d:\d\d/)
    expect(meta).not.toContain('reported')
  })
})

describe('§7.1 — an empty dead-letter is the calm best-state', () => {
  it('renders a calm sentence, no card, no alarm', async () => {
    const { container } = await withQuarantine(
      { quarantined: [] } satisfies OpenQuarantine)
    await waitFor(() =>
      expect(container.querySelector('.esccalm')).toBeTruthy())
    expect(container.textContent).toContain('destroyed nothing')
    expect(container.querySelector('.esccard')).toBeNull()
    expect(container.querySelector('.breakage')).toBeNull()
  })
})

describe('§7.3 — a FAILED read is an amber admission, NEVER the calm', () => {
  it('admits the failure and does NOT say the machine destroyed nothing',
     async () => {
    const detail = 'this session has no tenant context (app.tenant_id unset)'
    const { container } = await withQuarantine({ detail }, 500)
    await waitFor(() =>
      expect(container.querySelector('.escrefused')).toBeTruthy())
    expect(container.textContent).toContain('could not be read')
    expect(container.textContent).toContain(detail)
    // THE LOAD-BEARING NEGATIVE, and it is the sharpest one in the product: a
    // false calm on a dead-letter says "nothing was lost".
    expect(container.textContent).not.toContain('destroyed nothing')
    expect(container.querySelector('.esccalm')).toBeNull()
    expect(container.querySelector('.breakage')).toBeNull()
  })

  it('admits a 200 that PARSES TO A FALSY BODY rather than sitting blank',
     async () => {
    const { container } = await withQuarantine(null)
    await waitFor(() =>
      expect(container.textContent).toContain('answered with no record'))
    expect(container.querySelector('.esccalm')).toBeNull()
  })

  it('a 401 admits the SEAT is needed, never the calm and never blank',
     async () => {
    // C4-3 gated this read (*"behind require_operator"*), so a 401 is an
    // ordinary answer here. The failure this guards is the quietest one: an
    // unauthenticated console rendering the calm while the dead-letter fills.
    const { container } = await withQuarantine(
      { detail: 'this seat has no witnessed session' }, 401)
    await waitFor(() =>
      expect(container.querySelector('.escrefused')).toBeTruthy())
    expect(container.textContent).toContain('no operator is signed in')
    expect(container.textContent).toContain('witnessed seat')
    expect(container.textContent).not.toContain('destroyed nothing')
    expect(container.querySelector('.esccalm')).toBeNull()
    expect(container.querySelector('.breakage')).toBeNull()
    expect(container.querySelector('.esccard')).toBeNull()
  })
})

describe('DON\'T 11 / §5.9 — asking is free; acting signs your name', () => {
  it('names the human who will be recorded, on the button itself', async () => {
    const { container } = await withAct()
    const small = container.querySelector('.signhold small')!.textContent!
    expect(small).toContain('re-admitted by Dean Rivera')
    expect(small).toContain('reason required')
  })

  it('offers NO act at all when no one is at the seat', async () => {
    const { container } = await withAct(null)
    expect(container.querySelector('.signhold')).toBeNull()
    expect(container.querySelector('.reasonin')).toBeNull()
    expect(container.textContent).toContain('Asking is free')
    // the destroyed report is still SHOWN — the gate is on the act, never on
    // the truth that something was destroyed.
    expect(container.textContent).toContain(P1_REASON)
  })

  it('shows a row the act REFUSES, and offers no button on it', async () => {
    // `store/fold.py`'s unfoldable staged EVENT was never a report; putting
    // one through intake would FABRICATE one. It is still visible — it is
    // equally invisible everywhere else and equally a human's problem — and
    // the surface says why there is nothing to press.
    const { container } = await withQuarantine({
      quarantined: [row({ readmittable: false, source: null,
                          reason: 'unfoldable staging row: KeyError',
                          claimed_channel: null, claimed_tier: null,
                          claimed_lane: null })],
    })
    await waitFor(() =>
      expect(container.querySelector('.esccard')).toBeTruthy())
    expect(container.textContent).toContain('unfoldable staging row: KeyError')
    expect(container.querySelector('.signhold')).toBeNull()
    expect(container.querySelector('.reasonin')).toBeNull()
    expect(container.textContent).toContain('Not a queued report')
  })
})

describe('§7.5 — the hold IS the ceremony, on this queue row too', () => {
  it('refuses to arm without a typed reason', async () => {
    const { container } = await withAct()
    const btn = container.querySelector('.signhold') as HTMLButtonElement
    expect(btn.disabled).toBe(true)
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'the recorded reason was false' } })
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

  it('a full hold POSTS a reason and NOTHING that names an operator',
     async () => {
    const { container, calls } = await withAct()
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'the reason recorded was false' } })
    fireEvent.pointerDown(container.querySelector('.signhold')!)
    const post = await waitFor(() => {
      const c = posts(calls)[0]
      expect(c).toBeTruthy()
      return c!
    }, { timeout: HOLD_MS * 3 })
    expect(post.url).toContain(`/quarantine/${QID}/readmit`)
    expect(post.init!.method).toBe('POST')
    const body = JSON.parse(String(post.init!.body))
    expect(body).toEqual({ reason: 'the reason recorded was false' })
    // THE LOAD-BEARING NEGATIVE: no operator rides the body. The name is the
    // session's, and the server FORBIDS a body that carries one (422, never a
    // silent re-attribution) — this act is a human overruling the machine's
    // own judgment, so WHO is the whole accountability of it.
    expect(Object.keys(body)).not.toContain('readmitted_by')
    expect(JSON.stringify(body)).not.toContain(SEAT.handle)
  })

  it('never commits on Enter — pointer-hold or Space-hold only', async () => {
    const { container, calls } = await withAct()
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'a reason' } })
    const btn = container.querySelector('.signhold')!
    fireEvent.keyDown(btn, { key: 'Enter' })
    await new Promise((r) => setTimeout(r, HOLD_MS + 120))
    expect(posts(calls)).toHaveLength(0)
    expect(btn.className).not.toContain('holding')
  })

  it('keeps its SAFETY DURATION and marks itself for reduced motion',
     async () => {
    expect(HOLD_MS).toBe(900)
    const { container } = await withAct()
    const ring = container.querySelector('.holdring')!
    expect(ring.hasAttribute('data-safety-motion')).toBe(true)
  })

  it('re-READS after the act — the list is the record\'s answer', async () => {
    const { container, calls } = await withAct()
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'putting it back' } })
    fireEvent.pointerDown(container.querySelector('.signhold')!)
    await waitFor(() => {
      expect(calls.filter((c) => !c.url.includes('/readmit')).length)
        .toBeGreaterThan(1)
    }, { timeout: HOLD_MS * 4 })
    expect(container.querySelector('.breakage')).toBeNull()
  })

  it('shows the server\'s refusal quietly and leaves the row STANDING',
     async () => {
    const detail = 'quarantined row … was already re-admitted at '
      + '2026-08-14T09:00:00+00:00 by \'ops-lead\''
    const { container, calls } = await withAct(SEAT, [{ detail }, 409])
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'a reason' } })
    fireEvent.pointerDown(container.querySelector('.signhold')!)
    await waitFor(() =>
      expect(container.querySelector('.escact .refused')).toBeTruthy(),
                  { timeout: HOLD_MS * 3 })
    // the server's own sentence, not narrowed — a colleague already put it
    // back is the most useful thing this surface can say.
    expect(container.querySelector('.escact .refused')!.textContent)
      .toContain('already re-admitted')
    // NEVER alarm, and the destroyed report is STILL VISIBLE: a refused
    // re-admission must leave it exactly where it was.
    expect(container.querySelector('.breakage')).toBeNull()
    expect(container.textContent).toContain(P1_REASON)
    expect(posts(calls)).toHaveLength(1)
  })
})

describe('OVERFLOWED is not smoothed into success (§5.6a, one law over)',
         () => {
  it('says the report went back into the QUEUE, not onto the desk',
     async () => {
    // `submit_report` answers `admitted` or `overflowed` and the route
    // RETURNS the word rather than smoothing it — because "put back in the
    // queue" and "landed on the desk" are two different facts. The row drops
    // off this surface either way, so a card that swallowed the word would
    // leave the operator to assume the better of the two.
    //
    // SABOTAGE — ignore `disposition` in `onReadmitted` — turns this red.
    const { container } = await withAct(SEAT, [
      { disposition: 'overflowed', overflow_id: 'o-1' }, 200])
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'the reason recorded was false' } })
    fireEvent.pointerDown(container.querySelector('.signhold')!)
    await waitFor(() =>
      expect(container.querySelector('.qqueued')).toBeTruthy(),
                  { timeout: HOLD_MS * 4 })
    expect(container.querySelector('.qqueued')!.textContent)
      .toContain('not onto the desk')
    // it is a LIMIT ADMITTED, never breakage and never a refusal-shaped lie.
    expect(container.querySelector('.breakage')).toBeNull()
  })

  it('says NOTHING of the kind when the report ADMITTED', async () => {
    // The negative control: a stuck-true note would tell every operator their
    // report is still queued when it is on the desk.
    const { container, calls } = await withAct(SEAT, [
      { disposition: 'admitted', card_id: 'c-1' }, 200])
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'the reason recorded was false' } })
    fireEvent.pointerDown(container.querySelector('.signhold')!)
    // wait until the act has actually landed AND the re-read has gone out,
    // so this is not merely asserting that nothing has happened yet.
    await waitFor(() => {
      expect(posts(calls)).toHaveLength(1)
      expect(calls.filter((c) => !c.url.includes('/readmit')).length)
        .toBeGreaterThan(1)
    }, { timeout: HOLD_MS * 4 })
    expect(container.querySelector('.qqueued')).toBeNull()
  })
})

describe('axe — the necessary layer, never the sufficient one', () => {
  it('finds no violation on the act on a destroyed row', async () => {
    const { container } = await withAct()
    const result = await axe.run(container, { resultTypes: ['violations'] })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })

  it('finds no violation on the dead-letter surface', async () => {
    const { container } = await withQuarantine({
      quarantined: [row({ claimed_lane: 'tripwire_lexicon' })],
    })
    await waitFor(() =>
      expect(container.querySelector('.esccard')).toBeTruthy())
    const result = await axe.run(container, {
      resultTypes: ['violations', 'incomplete'],
    })
    if (result.incomplete.length) {
      console.log(`axe quarantine: ${result.incomplete.length} rule(s) `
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
    'the dead-letter read: %s', async (_leg, body, status, shown) => {
      const { container } = await withQuarantine(body, status)
      await waitFor(() =>
        expect(container.querySelector('.escrefused')).toBeTruthy())
      const said = container.querySelector('.escrefused')!.textContent
      expect(said).toContain(shown)
      expect(said).not.toContain('[object Object]')
    })

  it.each(refusalLegs('the re-admission was refused (422)'))(
    'the re-admission: %s', async (_leg, body, status, shown) => {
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
  it('the re-admission, refused for want of a session, asks the seam once '
     + 'and stays undone', async () => {
    const asked = vi.fn()
    const calls = mockWire({ quarantined: [row()] } as OpenQuarantine,
                           [{ detail: 'this seat has no witnessed session — an operator must sign in.' }, 401])
    const { container } = render(
      <SessionEnds.Provider value={asked}>
        <main className="console"><Quarantine seat={SEAT} /></main>
      </SessionEnds.Provider>)
    await waitFor(() => expect(container.querySelector('.esccard')).toBeTruthy())
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'a person wrote this' } })
    fireEvent.pointerDown(container.querySelector('.signhold')!)
    await waitFor(() => expect(asked).toHaveBeenCalledTimes(1),
                  { timeout: HOLD_MS * 3 })
    expect(container.querySelector('.escact .refused')).toBeTruthy()
    expect(posts(calls)).toHaveLength(1)
  })
})

describe('PR 3835 R3 — non-Node target and macOS Alt+Space hardening', () => {
  it('dismisses .confirmstep cleanly without TypeError on window pointerdown or non-Node blur relatedTarget', async () => {
    const { container } = await withAct()
    const input = container.querySelector('.reasonin')!
    const holdBtn = container.querySelector('.signhold') as HTMLButtonElement
    fireEvent.change(input, { target: { value: 'non-node target check' } })

    const errors: unknown[] = []
    const onErr = (ev: ErrorEvent) => {
      ev.preventDefault()
      errors.push(ev.error || ev.message)
    }
    window.addEventListener('error', onErr)
    try {
      fireEvent.keyDown(holdBtn, { key: 'Enter' })
      expect(container.querySelector('.confirmstep')).toBeTruthy()
      act(() => {
        fireEvent.pointerDown(window, {
          button: 0, isPrimary: true, pointerId: 71, pointerType: 'mouse',
        })
      })
      expect(container.querySelector('.confirmstep')).toBeNull()
      expect(errors).toEqual([])

      fireEvent.keyDown(holdBtn, { key: 'Enter' })
      const step = container.querySelector('.confirmstep') as HTMLElement
      expect(step).toBeTruthy()
      fireEvent.blur(step, { relatedTarget: new EventTarget() })
      expect(container.querySelector('.confirmstep')).toBeNull()
      expect(errors).toEqual([])
    } finally {
      window.removeEventListener('error', onErr)
    }
  })

  it('prevents macOS Alt+Space (NBSP + code Space) on hold button without starting a hold', async () => {
    const { container } = await withAct()
    const input = container.querySelector('.reasonin')!
    const holdBtn = container.querySelector('.signhold') as HTMLButtonElement
    fireEvent.change(input, { target: { value: 'alt-space chord check' } })

    const down = new KeyboardEvent('keydown', {
      key: '\u00a0', code: 'Space', altKey: true, bubbles: true, cancelable: true,
    })
    act(() => { holdBtn.dispatchEvent(down) })
    expect(down.defaultPrevented).toBe(true)
    expect(holdBtn.classList.contains('holding')).toBe(false)
  })

  it('dismisses .confirmstep on contextmenu during a step pointer press after blur', async () => {
    const { container } = await withAct()
    const input = container.querySelector('.reasonin')!
    const holdBtn = container.querySelector('.signhold') as HTMLButtonElement
    fireEvent.change(input, { target: { value: 'contextmenu during step press' } })

    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step = container.querySelector('.confirmstep') as HTMLElement
    const confirmBtn = container.querySelector('.confirmstep button.fill') as HTMLButtonElement
    expect(step).toBeTruthy()
    expect(confirmBtn).toBeTruthy()

    fireEvent.pointerDown(confirmBtn, {
      button: 0, isPrimary: true, pointerId: 81, pointerType: 'mouse',
    })
    fireEvent.blur(step, { relatedTarget: null })
    expect(container.querySelector('.confirmstep')).toBeTruthy()

    fireEvent.contextMenu(confirmBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()
  })

  it('ignores stray pointercancel on document.body when .confirmstep was opened by keyboard', async () => {
    const { container } = await withAct()
    const input = container.querySelector('.reasonin')!
    const holdBtn = container.querySelector('.signhold') as HTMLButtonElement
    fireEvent.change(input, { target: { value: 'stray pointercancel check' } })

    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    expect(container.querySelector('.confirmstep')).toBeTruthy()

    act(() => {
      fireEvent.pointerCancel(document.body, {
        button: 0, isPrimary: true, pointerId: 82, pointerType: 'touch',
      })
    })
    expect(container.querySelector('.confirmstep')).toBeTruthy()
  })

  it('prevents modified Enter keyup on hold button symmetrically with Confirm.onKeyUp', async () => {
    const { container } = await withAct()
    const input = container.querySelector('.reasonin')!
    const holdBtn = container.querySelector('.signhold') as HTMLButtonElement
    fireEvent.change(input, { target: { value: 'modified enter keyup check' } })

    const up = new KeyboardEvent('keyup', {
      key: 'Enter', ctrlKey: true, bubbles: true, cancelable: true,
    })
    act(() => { holdBtn.dispatchEvent(up) })
    expect(up.defaultPrevented).toBe(true)
  })

  it('Class A: disabled-button parent-retargeted pointerup suppresses delayed touch compat click while far drag-off clears suppression', async () => {
    const replies: Array<{ resolve: (r: Response) => void }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init && init.method === 'POST') {
        return new Promise<Response>((resolve) => {
          replies.push({ resolve })
        })
      }
      return Promise.resolve(new Response(JSON.stringify({ quarantined: [row()] }), {
        status: 200,
        headers: { 'Content-Type': 'application/json' },
      }))
    })

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID}`)).toBeTruthy())

    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(new Date('2026-12-22T02:00:00.000Z'))
    try {
      const input = container.querySelector(`#put-${QID}`)!
      const holdBtn = container.querySelector(`#readmit-${QID}`) as HTMLButtonElement
      const actrow = container.querySelector('.actrow') as HTMLElement
      fireEvent.change(input, { target: { value: 'disabled retargeted pointerup check' } })

      const rect = {
        left: 200, top: 200, right: 360, bottom: 248,
        width: 160, height: 48, x: 200, y: 200, toJSON: () => ({}),
      } as DOMRect
      vi.spyOn(holdBtn, 'getBoundingClientRect').mockReturnValue(rect)

      // Leg 1: Completed hold disables holdBtn -> real browser retargets pointerup onto parent .actrow
      // at the button's coordinates (within 12px fuzz) -> fast 20ms 409 re-enables holdBtn ->
      // delayed touch compat click at +150ms MUST NOT spuriously open .confirmstep.
      fireEvent.pointerDown(holdBtn, {
        button: 0, isPrimary: true, pointerId: 91, pointerType: 'touch',
        clientX: 250, clientY: 220,
      })
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
      expect(replies).toHaveLength(1)
      expect(holdBtn.disabled).toBe(true)

      await act(async () => { await vi.advanceTimersByTimeAsync(10) })
      fireEvent.pointerUp(actrow, {
        button: 0, isPrimary: true, pointerId: 91, pointerType: 'touch',
        clientX: 250, clientY: 220,
      })

      await act(async () => { await vi.advanceTimersByTimeAsync(20) })
      await act(async () => {
        replies[0].resolve(new Response(JSON.stringify({ detail: 'colleague already re-admitted' }), {
          status: 409,
          headers: { 'Content-Type': 'application/json' },
        }))
      })
      expect(holdBtn.disabled).toBe(false)

      await act(async () => { await vi.advanceTimersByTimeAsync(130) })
      fireEvent.click(holdBtn)
      expect(container.querySelector('.confirmstep')).toBeNull()

      // Positive control: Dragging far off to (10, 10) on document.body while disabled clears
      // suppression immediately so a subsequent bare assistive click opens .confirmstep.
      fireEvent.pointerDown(holdBtn, {
        button: 0, isPrimary: true, pointerId: 92, pointerType: 'touch',
        clientX: 250, clientY: 220,
      })
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
      expect(replies).toHaveLength(2)
      expect(holdBtn.disabled).toBe(true)

      fireEvent.pointerUp(document.body, {
        button: 0, isPrimary: true, pointerId: 92, pointerType: 'touch',
        clientX: 10, clientY: 10,
      })

      await act(async () => { await vi.advanceTimersByTimeAsync(20) })
      await act(async () => {
        replies[1].resolve(new Response(JSON.stringify({ detail: 'kept standing' }), {
          status: 409,
          headers: { 'Content-Type': 'application/json' },
        }))
      })
      expect(holdBtn.disabled).toBe(false)

      fireEvent.click(holdBtn)
      expect(container.querySelector('.confirmstep')).toBeTruthy()
    } finally {
      vi.useRealTimers()
    }
  })

  it('Class B: dual-mount SeatMemoryScope peer hold closes pre-flight .confirmstep immediately while own Confirm locks until settlement', async () => {
    const replies: Array<{ resolve: (r: Response) => void }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init && init.method === 'POST') {
        return new Promise<Response>((resolve) => {
          replies.push({ resolve })
        })
      }
      return Promise.resolve(new Response(JSON.stringify({ quarantined: [row()] }), {
        status: 200,
        headers: { 'Content-Type': 'application/json' },
      }))
    })

    function DualHost({ seat }: { seat: Seat }) {
      const drafts = useSeatMemory(seat.handle)
      return (
        <Drafts.Provider value={drafts}>
          <div data-testid="mount-1"><Quarantine seat={seat} /></div>
          <div data-testid="mount-2"><Quarantine seat={seat} /></div>
        </Drafts.Provider>
      )
    }

    const { getByTestId } = render(
      <SeatMemoryScope>
        <DualHost seat={SEAT} />
      </SeatMemoryScope>,
    )
    const m1 = getByTestId('mount-1')
    const m2 = getByTestId('mount-2')
    await waitFor(() => {
      expect(m1.querySelector(`#put-${QID}`)).toBeTruthy()
      expect(m2.querySelector(`#put-${QID}`)).toBeTruthy()
    })

    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(new Date('2026-12-22T02:00:00.000Z'))
    try {
      const input1 = m1.querySelector(`#put-${QID}`) as HTMLInputElement
      const hold1 = m1.querySelector(`#readmit-${QID}`) as HTMLButtonElement
      const hold2 = m2.querySelector(`#readmit-${QID}`) as HTMLButtonElement

      fireEvent.change(input1, { target: { value: 'dual-mount peer sending check' } })
      expect(hold1.disabled).toBe(false)
      expect(hold2.disabled).toBe(false)

      // Open Mount #1 pre-flight .confirmstep
      fireEvent.keyDown(hold1, { key: 'Enter' })
      expect(m1.querySelector('.confirmstep')).toBeTruthy()

      // Peer Mount #2 completes a 900ms hold on the same route -> shared useInFlight sending=true
      fireEvent.pointerDown(hold2, {
        button: 0, isPrimary: true, pointerId: 95, pointerType: 'mouse',
      })
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
      expect(replies).toHaveLength(1)

      // Mount #1's pre-flight .confirmstep must close immediately (never stuck open / un-dismissable)
      expect(m1.querySelector('.confirmstep')).toBeNull()

      // Resolve Mount #2's POST with 409: Mount #1's .confirmstep must stay closed (never re-armed)
      await act(async () => {
        replies[0].resolve(new Response(JSON.stringify({ detail: 'colleague already re-admitted' }), {
          status: 409,
          headers: { 'Content-Type': 'application/json' },
        }))
      })
      expect(m1.querySelector('.confirmstep')).toBeNull()
      expect(hold1.disabled).toBe(false)

      // Positive control: Mount #1's OWN Confirm submission keeps .confirmstep locked until settlement
      fireEvent.keyDown(hold1, { key: 'Enter' })
      const step1 = m1.querySelector('.confirmstep') as HTMLElement
      expect(step1).toBeTruthy()
      const confirm1 = within(step1).getByRole('button', { name: /Confirm: put it back/ }) as HTMLButtonElement
      const cancel1 = within(step1).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement
      fireEvent.click(confirm1)
      expect(replies).toHaveLength(2)

      // While Mount #1's own POST is in flight, .confirmstep stays mounted and locked against dismissal
      expect(m1.querySelector('.confirmstep')).toBeTruthy()
      expect(cancel1.disabled).toBe(true)
      fireEvent.keyDown(step1, { key: 'Escape' })
      fireEvent.pointerDown(document.body, {
        button: 0, isPrimary: true, pointerId: 96, pointerType: 'mouse',
      })
      fireEvent.blur(step1, { relatedTarget: null })
      expect(m1.querySelector('.confirmstep')).toBeTruthy()

      // Settlement closes .confirmstep cleanly
      await act(async () => {
        replies[1].resolve(new Response(JSON.stringify({ detail: 'kept standing' }), {
          status: 409,
          headers: { 'Content-Type': 'application/json' },
        }))
      })
      expect(m1.querySelector('.confirmstep')).toBeNull()
    } finally {
      vi.useRealTimers()
    }
  })
})
