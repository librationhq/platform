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
import { render, waitFor } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Escalations } from './Escalations'
import type { Escalation, OpenEscalations } from './Escalations'

const N1 = 'aaaaaaaa-0000-4000-8000-000000000001'

function esc(over: Partial<Escalation> = {}): Escalation {
  return {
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

describe('axe — the necessary layer, never the sufficient one', () => {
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
