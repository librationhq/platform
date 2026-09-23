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
    recipient_count: 143,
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
    // THE WORDS, AS AN APPROVED NOTICE REALLY CARRIES THEM (D-086 piece 3):
    // sourced from the SIGNED ARTIFACT, because this notice has an approval.
    // The body is `notice-templates/v2`'s `ordinary.urgent` row with an
    // operator's line in its `{instruction}` slot — the shape the wire
    // answers with, not a shape invented here (the fixture-honesty rule).
    words: {
      source: 'signed_artifact',
      body: 'Campus notice about Cadwell Commons. Someone is being harmed by '
        + 'this today. They cannot get in, get out, or get what they need. '
        + 'Use the Hargrove Hall entrance until this is cleared. Open the '
        + 'link in this message for what is known. If this is an emergency, '
        + 'call 911. — Meridian Ridge College',
      refusal: null,
      instruction: 'Use the Hargrove Hall entrance until this is cleared.',
    },
  }
}

/** The unsigned notice's words. **A DRAFT HAS NO ARTIFACT**, so the wire
 *  answers `notice_columns` — an approvable notice never carries an approval
 *  (`record_approval` writes the pointer as the notice LEAVES draft /
 *  pending_approval, and `reassess` clears it on the way back), and a fixture
 *  that claimed a seal on a draft would be testing a state the read cannot
 *  produce. */
const UNSIGNED = {
  source: 'notice_columns' as const,
  body: approved().words.body,
  refusal: null,
  instruction: approved().words.instruction,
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
    // …and its WORDS come from its own columns, because an unsigned notice
    // has no artifact to read them out of (the fixture-honesty rule).
    draft.words = UNSIGNED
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
    // **AND THE RUNG'S CHANNEL IS HIS WORD** (the 2026-08-21 re-door's R8-5).
    // `.said` is the human voice, so the rung asks the map exactly as the
    // fate row below does — `140 on SMS`, never `140 on sms`, one wire term
    // spelled one way on both rows. Nothing rendered asserted this before:
    // the call site could stop asking and no witness had a `??` to miss.
    expect(presumed.querySelector('.said')!.textContent).toBe('140 on SMS')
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
    // R8 — DON'T 5's reason is now HIS, verbatim off the rail he drew (L355:
    // "they texted STOP — honored ahead of the roster"). This line used to
    // carry a paraphrase written inline, which is the second home the one
    // map exists to close. The CHANNEL is his word too (L300/L393/L467).
    expect(held.textContent).toContain(
      'they texted STOP — honored ahead of the roster')
    expect(held.textContent).toContain('SMS')
    expect(held.textContent).not.toContain('sms')
    const gone = container.querySelector('.fate.gone')!
    // `A35-RAT 2026-08-14` row 12 — the other half of `_DID_NOT_GO` now
    // speaks too, and the WHOLE ROW is asserted rather than a substring: this
    // is the slot where the console's last build-authored sentence lived (the
    // fallback tail `· did not reach the channel`, outside the map, unmarked,
    // uncited), and an exact match is what proves the tail is gone rather
    // than merely joined by his words.
    expect(gone.textContent).toBe(
      '✕ 1 email · the carrier failed it — nothing reached them')
    // ✕ is INK, never alarm — a refusal that worked is the system behaving.
    expect(container.querySelector('.breakage')).toBeNull()
  })

  it('renders a fate with NO sentence as the wire\'s own word, never prose',
     async () => {
    // **THE RETIRED ORPHAN, HELD DOWN.** Both words `_DID_NOT_GO` admits are
    // ratified today, so this hands the row a state the map answers `null`
    // for — the contract is `honesty`, not the state name — to exercise the
    // fallback ITSELF. `null` means render the machine's term raw, the same
    // instruction every other slot on this console obeys. If prose is ever
    // composed here again, this goes RED on the sentence and
    // `test_console_lexicon.py`'s call-site scan goes RED on the source.
    const n = approved()
    n.deliveries = [
      { channel: 'sms', state: 'queued', count: 4,
        honesty: 'did_not_go', claims_read: false },
    ]
    const { container } = await withNotices(notices([n]))
    const gone = await waitFor(() => {
      const el = container.querySelector('.fate.gone')
      expect(el).toBeTruthy()
      return el!
    })
    expect(gone.textContent).toBe('✕ 4 SMS · queued')
    expect(gone.textContent).not.toContain('did not reach the channel')
  })
})

describe('§5.3 — the kicker speaks his sentence for the state (R8)', () => {
  it('reads "awaiting signature", not the column\'s word', async () => {
    // L295 `Awaiting signature · urgent · overrides quiet hours, recorded`
    // and L339 `Urgent · awaiting signature` — the one notice state he drew.
    // The URGENCY beside it stays raw: he writes `urgent` and `critical`
    // himself, in his own mono kicker, and that is a drawn decision, not a gap.
    const n = approved()
    n.state = 'pending_approval'
    n.urgency = 'urgent'
    const { container } = await withNotices(notices([n]))
    const k = await waitFor(() => {
      const el = container.querySelector('.notekick')
      expect(el).toBeTruthy()
      return el!
    })
    expect(k.textContent).toContain('awaiting signature')
    expect(k.textContent).not.toContain('pending_approval')
    expect(k.textContent).toContain('urgent')
  })

  it('the ACT card asks the SAME home — one state, one sentence', async () => {
    // **A44 row 2, `A44-RAT 2026-08-16` — THE SITTING'S ONE DECLARED
    // BEHAVIOUR CHANGE, WITNESSED.** The act card's kicker hard-coded
    // *Awaiting signature* while this card's asked the lexicon, and
    // `APPROVABLE` renders that panel on BOTH `draft` and `pending_approval`
    // — so on a DRAFT the room said two different things about one state,
    // ten pixels apart: *drafted, unsigned* here and *AWAITING SIGNATURE*
    // ten pixels down. Both his sentences; neither wrong; a second home is
    // how the two-voices drift starts. The words did not change — the SLOT
    // changed where it gets them, and this is the assertion that the two
    // kickers now answer from one home rather than from two.
    const n = approved()
    n.state = 'draft'
    n.urgency = null
    const { container } = await withNotices(notices([n]))
    const act = await waitFor(() => {
      const el = container.querySelector('.theact:not(.refuseact) .notekick')
      expect(el).toBeTruthy()
      return el!
    })
    expect(act.textContent).toBe('drafted, unsigned')
    expect(act.textContent).not.toContain('Awaiting signature')
    // THE RULING ITSELF: one state, one sentence, on both kickers.
    expect(container.querySelector('.casenote > .notekick')!.textContent)
      .toBe(act.textContent)
  })

  // `A35-RAT 2026-08-14` — the other EIGHT notice states, ratified as
  // drafted. Every state this room can be handed now speaks his sentence, so
  // there is no longer a notice state that renders as the column's word: the
  // pair `notice_resolved`/`expired` carries his own ledger discrimination
  // onto the kicker (a named human's act vs the clock's), and the kicker is
  // where an operator meets that distinction FIRST.
  const RATIFIED: [string, string][] = [
    ['draft', 'drafted, unsigned'],
    ['approved', 'signed, not yet sent'],
    ['dispatching', 'going out now'],
    ['notice_active', 'live'],
    ['notice_resolved', 'ended by a human'],
    ['expired', 'ended on its clock'],
    ['withdrawn', 'withdrawn before it flew'],
    ['rejected', 'refused signature'],
  ]
  it.each(RATIFIED)('speaks his ratified sentence for %s', async (st, said) => {
    const n = approved()
    n.state = st
    n.urgency = null
    const { container } = await withNotices(notices([n]))
    const k = await waitFor(() => {
      const el = container.querySelector('.notekick')
      expect(el).toBeTruthy()
      return el!
    })
    // EXACT, not `toContain` plus a `not.toContain(state)`: two of his
    // sentences carry the wire word inside them — `draft` inside *drafted,
    // unsigned*, `withdrawn` inside *withdrawn before it flew* — which is the
    // same substring trap `test_console_lexicon.py`'s word-bounded cite check
    // names. The whole textContent equalling his sentence already proves the
    // column's word does not render as itself, and it proves it in the one
    // form a substring cannot fake.
    expect(k.textContent).toBe(said)
  })

  it('keeps the URGENCY raw — the axis he ruled, not a gap', async () => {
    // `A35-RAT 2026-08-14`, rows 10-11: he ruled `urgency:*` RAW as an AXIS
    // ("the two you never drew match the two you did"), so `routine` and
    // `elevated` are not keys in the map at all — the kicker asks, gets
    // `null` for an unknown key, and renders the wire's own word, exactly as
    // it always has for the `urgent`/`critical` he wrote raw himself.
    const n = approved()
    n.state = 'notice_active'
    n.urgency = 'routine'
    const { container } = await withNotices(notices([n]))
    const k = await waitFor(() => {
      const el = container.querySelector('.notekick')
      expect(el).toBeTruthy()
      return el!
    })
    expect(k.textContent).toBe('live · routine')
    // and a ruled-raw urgency earns NO attention register — the amber is the
    // state's to earn (§5.3), never the sentence's or the lack of one.
    expect(k.className).not.toContain('attn')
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
    // R8 — the corrected word is read through `lexicon.ts` like the ledger's
    // own headline, so this human-voice line says HIS sentence (L438) and not
    // the column's term. The literal must be GONE from the rendered text:
    // showing both would be the two-homes drift the one map exists to end.
    expect(c.textContent).toContain('Correction issued')
    expect(c.textContent).not.toContain('correction.issued')
    expect(c.textContent).toContain('same audience')
  })

  it('keeps a literal he never drew RAW, rather than inventing one', async () => {
    // The other half of R8's law, on the same line: 72 of the 81 event words
    // still have no sentence of his, and this surface renders those as
    // themselves — `notice.dispatched` is one, and its producer is live.
    const n = approved()
    n.harm_correction = true
    n.confession = {
      correction_event_id: CE,
      corrected_literal: 'notice.dispatched',
      corrected_at: '2026-08-11T18:22:40.000Z',
    }
    const { container } = await withNotices(notices([n]))
    const c = await waitFor(() => {
      const el = container.querySelector('.confession')
      expect(el).toBeTruthy()
      return el!
    })
    expect(c.textContent).toContain('notice.dispatched')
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


// Read-only regression coverage is retained above without changing assertions.
// Timer-dependent action witnesses remain in the baseline capture. Q6 action
// successors are in NoticeActions.test.tsx and ApprovalReview.test.tsx.
describe('axe — the necessary layer, never the sufficient one', () => {
  it('finds no violation on the case-room', async () => {
    const { container } = await withNotices(notices([approved()]))
    await waitFor(() => expect(container.querySelector('.casenote')).toBeTruthy())
    const result = await axe.run(container, { resultTypes: ['violations', 'incomplete'] })
    console.log('CaseRoom axe incomplete (not passes):', result.incomplete.map(r => r.id))
    expect(result.violations.map(v => `${v.id}: ${v.help}`)).toEqual([])
  })
})
