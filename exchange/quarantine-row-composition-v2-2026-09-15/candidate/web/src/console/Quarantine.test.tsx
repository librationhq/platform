// Maintained machine-voice, claims, classification, timing and read-status witnesses.
// Selected Q6 supersedes the old timer witnesses; the base snapshot preserves
// their original source. Native acts are checked in QuarantineReview.test.tsx.
import { render, waitFor } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Quarantine } from './Quarantine'
import type { OpenQuarantine, Quarantined, Seat } from './Quarantine'

const QID = 'cccccccc-0000-4000-8000-000000000001'
const SEAT: Seat = { operator_id:'bbbbbbbb-0000-4000-8000-000000000001', tenant_id:'cccccccc-0000-4000-8000-000000000001', seat:'Example Campus · Dean Rivera', handle: 'dean-rivera', display_name: 'Dean Rivera' }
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
      <Quarantine seat={SEAT} />
    </main>,
  )
}

/** The wire for the ACT, dispatching on URL so the POST is a real,
 *  separately-asserted call rather than an echo of the read — the
 *  `Escalations.test.tsx` `mockWire` pattern, with a FRESH `Response` per
 *  call because the surface re-READS after an act. */
afterEach(() => {
  vi.restoreAllMocks()
})

describe('§7.2 — loading materializes, it never spins', () => {
  it('renders NOTHING while the read is in flight', async () => {
    vi.spyOn(globalThis, 'fetch')
      .mockReturnValue(new Promise<Response>(() => {}))
    const { container } = render(
      <main className="console"><Quarantine seat={SEAT} /></main>,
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
      row({ quarantine_id: 'cccccccc-0000-4000-8000-000000000002', claimed_lane: 'tripwire_lexicon' }),
      row({ quarantine_id: 'cccccccc-0000-4000-8000-000000000003', claimed_lane: 'normal',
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
      expect(container.textContent).toContain('the response could not be verified'))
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
    expect(container.textContent).toContain('a verified operator identity is required')
    expect(container.textContent).toContain('required to read this record')
    expect(container.textContent).not.toContain('destroyed nothing')
    expect(container.querySelector('.esccalm')).toBeNull()
    expect(container.querySelector('.breakage')).toBeNull()
    expect(container.querySelector('.esccard')).toBeNull()
  })
})

