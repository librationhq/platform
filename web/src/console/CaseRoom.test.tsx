// PILOT ARC A · phase 2b — THE CASE-ROOM SURFACE, CHECKED (DESIGN.md §5.6).
//
// **NOT GATED, for the reason `Ledger.test.tsx` states**: `web/` sits outside
// every gate; the layer that IS gated over these files is
// `packages/spine/tests/test_console_design.py` (colour literals, a third
// font, a size that is not a rung, an inline style). The properties here are
// the ones the python witnesses cannot see — that presumed ≠ confirmed
// reaches the SCREEN as three signals, that a gateway_accepted rung never
// wears the confirmed style, that the named human is always shown, and that a
// refusal is quiet rather than alarming.
import { render, waitFor } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CaseRoom } from './CaseRoom'
import type { CardNotices, CardNotice } from './CaseRoom'

const CARD = '11111111-2222-4333-8444-555555555555'
const N1 = 'aaaaaaaa-0000-4000-8000-000000000001'
const CE = 'eeeeeeee-0000-4000-8000-000000000099'

/** An approved, active notice with the full delivery ladder — one confirmed
 *  read (the only rung that is a read), a presumed ceiling, a suppression and
 *  a failure. Typed against the component's own wire contract. */
function approved(): CardNotice {
  return {
    notice_id: N1,
    state: 'notice_active',
    owner_ref: 'ops-lead',
    urgency: 'urgent',
    harm_correction: false,
    expiry: '2026-08-14T20:00:00.000Z',
    approval: {
      approver_ref: 'dean-okonkwo',
      reason: 'the outage affects Cadwell Commons',
      approved_at: '2026-08-12T20:14:41.000Z',
    },
    deliveries: [
      { channel: 'in_app', state: 'confirmed_read', count: 3,
        honesty: 'confirmed', claims_read: true },
      { channel: 'sms', state: 'gateway_accepted', count: 140,
        honesty: 'presumed', claims_read: false },
      { channel: 'sms', state: 'endpoint_suppressed', count: 2,
        honesty: 'did_not_go', claims_read: false },
      { channel: 'email', state: 'failed', count: 1,
        honesty: 'did_not_go', claims_read: false },
    ],
    confession: null,
  }
}

function notices(list: CardNotice[]): CardNotices {
  return { card_id: CARD, notices: list }
}

async function withNotices(body: unknown, status = 200) {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(
    new Response(JSON.stringify(body), {
      status,
      headers: { 'Content-Type': 'application/json' },
    }),
  )
  return render(
    <main className="console">
      <CaseRoom cardId={CARD} />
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
      <main className="console"><CaseRoom cardId={CARD} /></main>,
    )
    expect(container.querySelector('.caseroom')).toBeNull()
    expect(container.querySelector('[role="progressbar"]')).toBeNull()
    expect(container.textContent).toBe('')
  })
})

describe('§5.6 — the triad, and the named human (DON\'T 11)', () => {
  it('shows owner · the NAMED approver + reason + time · expiry', async () => {
    const { container } = await withNotices(notices([approved()]))
    const rows = await waitFor(() => {
      const kv = container.querySelectorAll('.casenote .kv')
      expect(kv.length).toBeGreaterThan(0)
      return kv
    })
    const text = container.textContent!
    expect(text).toContain('ops-lead')            // owner
    expect(text).toContain('dean-okonkwo')         // the named approver
    expect(text).toContain('Cadwell Commons')      // the reason
    // the approver is a HUMAN — Switzer, not mono (the machine voice is for
    // machine-minted strings only).
    const approver = [...rows].find(
      (r) => r.querySelector('.k')!.textContent === 'Approved by')!
    expect(approver.querySelector('.v')!.className).not.toContain('mono')
    expect(approver.querySelector('.v')!.textContent).toBe('dean-okonkwo')
  })

  it('a DRAFT says no human has signed — never an anonymous gravity',
     async () => {
    const draft = approved()
    draft.approval = null
    draft.state = 'draft'
    const { container } = await withNotices(notices([draft]))
    await waitFor(() =>
      expect(container.querySelector('.casenote')).toBeTruthy())
    expect(container.textContent).toContain('no human has signed this notice')
    expect(container.textContent).not.toContain('dean-okonkwo')
  })

  it('never renders "valid until None" for a notice with no expiry',
     async () => {
    const n = approved()
    n.expiry = null
    const { container } = await withNotices(notices([n]))
    await waitFor(() =>
      expect(container.querySelector('.casenote')).toBeTruthy())
    expect(container.textContent).not.toContain('None')
    expect(container.textContent).toContain('none recorded')
  })
})

describe('§5.6 — presumed ≠ confirmed, on the surface (DON\'T 4)', () => {
  it('renders a gateway_accepted rung with ALL THREE presumption signals',
     async () => {
    const { container } = await withNotices(notices([approved()]))
    const presumed = await waitFor(() => {
      const el = container.querySelector('.entry.presumed')
      expect(el).toBeTruthy()
      return el!
    })
    // SIGNAL ONE + TWO — the `presumed` class the sheet italicises and dots
    // (§5.6 L161-163). Dropping the class drops both.
    expect(presumed.className).toContain('presumed')
    // SIGNAL THREE-a — the amber word `presumed`.
    const bolds = [...presumed.querySelectorAll('.prov b')]
      .map((b) => b.textContent)
    expect(bolds).toContain('presumed')
    // SIGNAL THREE-b — the sentence that no human has confirmed it.
    expect(bolds).toContain('no human has confirmed it')
  })

  it('a gateway_accepted rung NEVER claims a read; confirmed_read does',
     async () => {
    const { container } = await withNotices(notices([approved()]))
    await waitFor(() =>
      expect(container.querySelector('.entry.presumed')).toBeTruthy())
    // the presumed rung wears the presumed style, not the confirmed one, and
    // it does not carry the first-party claim.
    const presumed = container.querySelector('.entry.presumed')!
    expect(presumed.className).not.toContain('confirmed')
    expect(presumed.textContent).toContain('never a read')
    expect(presumed.textContent).not.toContain('first-party receipt')
    // the ONE rung that IS a read wears the confirmed style and says so —
    // proving the variant is gated on the wire's `claims_read`, not on taste.
    const confirmed = container.querySelector('.entry.confirmed')!
    expect(confirmed.className).not.toContain('presumed')
    expect(confirmed.textContent).toContain('first-party receipt')
  })

  it('renders the withheld variant — the audience\'s people, not shown',
     async () => {
    const { container } = await withNotices(notices([approved()]))
    const withheld = await waitFor(() => {
      const el = container.querySelector('.entry.withheld')
      expect(el).toBeTruthy()
      return el!
    })
    expect(withheld.textContent).toContain('withheld')
    expect(withheld.textContent).toContain('you act on the audience, not the person')
  })
})

describe('§7.3 — the fates that did not go carry their reason', () => {
  it('shows a suppression (◦, held) and a failure (✕, gone), each with why',
     async () => {
    const { container } = await withNotices(notices([approved()]))
    await waitFor(() =>
      expect(container.querySelector('.fate')).toBeTruthy())
    const held = container.querySelector('.fate.held')!
    expect(held.textContent).toContain('◦')
    expect(held.textContent).toContain('STOP')          // DON'T 5 — the reason
    const gone = container.querySelector('.fate.gone')!
    expect(gone.textContent).toContain('✕')
    // ✕ is INK, never alarm — a refusal that worked is the system behaving.
    expect(container.querySelector('.breakage')).toBeNull()
  })
})

describe('§5.6/§5.7 — the confession linkage points back', () => {
  it('names the corrected event and its same-audience reach', async () => {
    const n = approved()
    n.harm_correction = true
    n.confession = {
      correction_event_id: CE,
      corrected_literal: 'correction.issued',
      corrected_at: '2026-08-11T18:22:40.000Z',
    }
    const { container } = await withNotices(notices([n]))
    const c = await waitFor(() => {
      const el = container.querySelector('.confession')
      expect(el).toBeTruthy()
      return el!
    })
    expect(c.textContent).toContain(CE)
    expect(c.textContent).toContain('correction.issued')
    expect(c.textContent).toContain('same audience')
  })

  it('says so honestly when the corrected event is not readable', async () => {
    const n = approved()
    n.confession = {
      correction_event_id: CE, corrected_literal: null, corrected_at: null,
    }
    const { container } = await withNotices(notices([n]))
    await waitFor(() =>
      expect(container.querySelector('.confession')).toBeTruthy())
    expect(container.querySelector('.confession')!.textContent)
      .toContain('not readable from this seat')
  })
})

describe('§7.3 — a refusal is quiet, and it carries its reason', () => {
  it('shows the API\'s FLAT refusal without narrowing it', async () => {
    const detail = 'no notice record is readable for that card from this seat'
    const { container } = await withNotices({ detail }, 404)
    await waitFor(() => expect(container.textContent).toContain(detail))
    expect(container.querySelector('.breakage')).toBeNull()
    expect(container.textContent).toContain('✕ no case')
  })

  it('admits a 200 that PARSES TO A FALSY BODY rather than sitting blank',
     async () => {
    const { container } = await withNotices(null)
    await waitFor(() =>
      expect(container.textContent).toContain('answered with no record'))
  })
})

describe('axe — the necessary layer, never the sufficient one', () => {
  it('finds no violation on the case-room', async () => {
    const { container } = await withNotices(notices([approved()]))
    await waitFor(() =>
      expect(container.querySelector('.casenote')).toBeTruthy())
    const result = await axe.run(container, {
      resultTypes: ['violations', 'incomplete'],
    })
    if (result.incomplete.length) {
      console.log(`axe case-room: ${result.incomplete.length} rule(s) `
        + `INCOMPLETE (not passes): `
        + result.incomplete.map((r) => r.id).join(', '))
    }
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })
})
