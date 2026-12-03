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
import { act, fireEvent, render, waitFor } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CaseRoom, HOLD_MS } from './CaseRoom'
import { LEXICON } from './lexicon'
import { SessionEnds } from './session'
import type { CardNotices, CardNotice, Seat } from './CaseRoom'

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
        honesty: 'confirmed', claims_read: true, why: null },
      { channel: 'sms', state: 'gateway_accepted', count: 140,
        honesty: 'presumed', claims_read: false, why: null },
      // issue 515: the wire serves one withheld rung per recorded reason
      { channel: 'sms', state: 'endpoint_suppressed', count: 1,
        honesty: 'did_not_go', claims_read: false, why: 'opted_out' },
      { channel: 'sms', state: 'endpoint_suppressed', count: 1,
        honesty: 'did_not_go', claims_read: false, why: 'no_endpoint' },
      { channel: 'email', state: 'failed', count: 1,
        honesty: 'did_not_go', claims_read: false, why: null },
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
    const helds = [...container.querySelectorAll('.fate.held')]
    // R8 — DON'T 5's reason is now HIS, verbatim off the rail he drew (L355:
    // "they texted STOP — honored ahead of the roster"). This line used to
    // carry a paraphrase written inline, which is the second home the one
    // map exists to close. The CHANNEL is his word too (L300/L393/L467).
    // Issue 515: his sentence is said only of the person who texted STOP;
    // the person with no phone on file reads the raw state word.
    const stops = helds.filter((h) => h.textContent!.includes('STOP'))
    expect(stops.length).toBe(1)
    const held = stops[0]
    expect(held.textContent).toBe(
      '◦ 1 SMS · they texted STOP — honored ahead of the roster')
    expect(helds.map((h) => h.textContent)).toContain(
      '◦ 1 SMS · endpoint_suppressed')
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

  it('says STOP only of an SMS opt-out; the other reasons fold to one row',
     async () => {
    // Issue 515: the read serves one rung per reason. Until his words for
    // the other reasons are seated, a channel's non-STOP rungs read as one
    // row with the raw state word, and an email opt-out never says "texted".
    const fate = (channel: string, why: string, count: number) => ({
      channel, state: 'endpoint_suppressed', count, why,
      honesty: 'did_not_go' as const, claims_read: false })
    const n = approved()
    n.deliveries = [
      fate('sms', 'opted_out', 1), fate('sms', 'no_endpoint', 1),
      fate('sms', 'notice_expired', 2), fate('email', 'opted_out', 1),
      fate('email', 'sibling_delivered', 1),
    ]
    const { container } = await withNotices(notices([n]))
    await waitFor(() =>
      expect(container.querySelector('.fate.held')).toBeTruthy())
    const helds = [...container.querySelectorAll('.fate.held')]
      .map((h) => h.textContent!)
    expect(new Set(helds)).toEqual(new Set([
      '◦ 1 SMS · they texted STOP — honored ahead of the roster',
      '◦ 3 SMS · endpoint_suppressed',
      '◦ 2 email · endpoint_suppressed',
    ]))
    expect(helds.length).toBe(3)
    for (const row of helds.filter((h) => h.includes('email'))) {
      expect(row).not.toContain('texted')
      expect(row).not.toContain('STOP')
    }
  })

  it('never says STOP of a withheld rung that carries no reason', async () => {
    const n = approved()
    n.deliveries = [
      { channel: 'sms', state: 'endpoint_suppressed', count: 2,
        honesty: 'did_not_go', claims_read: false },
    ]
    const { container } = await withNotices(notices([n]))
    const held = await waitFor(() => {
      const el = container.querySelector('.fate.held')
      expect(el).toBeTruthy()
      return el!
    })
    expect(held.textContent).toBe('◦ 2 SMS · endpoint_suppressed')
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
  // drafted. At that sitting, every state this room could be handed spoke
  // his sentence. EX1 (issue 483, 0148) later adds an unseated dispatch ending,
  // rendered raw.
  // The earlier pair `notice_resolved`/`expired` carries his discrimination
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

  it('shows the unseated dispatch ending as its wire term, with no live act',
     async () => {
    const n = approved()
    n.state = 'dispatch_expired'
    n.urgency = null
    n.deliveries = [] // the signed audience may have zero attempts
    const { container } = await withNotices(notices([n]))
    const kicker = await waitFor(() => {
      const el = container.querySelector('.casenote > .notekick')
      expect(el).toBeTruthy()
      return el!
    })
    expect(kicker.textContent).toBe('dispatch_expired')
    expect(kicker.textContent).not.toContain('live')
    expect(kicker.textContent).not.toContain('going out now')
    expect(kicker.textContent).not.toContain('ended on its clock')
    expect(container.querySelector('.theact')).toBeNull()
    expect(container.querySelector('.refuseact')).toBeNull()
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

// ── THE ACT: HOLD TO SIGN (§5.2's action row + §5.6's act panel + §7.5) ─────
//
// The properties the python witnesses cannot see: that the consequence reaches
// the SCREEN in people, that the signature needs a name and a typed reason and
// a 900ms hold, that an early release commits NOTHING, and that a notice
// already in flight is never offered a second ceremony.
const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }

/** issue 493: the digest the read serves for what an approval would seal now. */
const DIGEST = 'a'.repeat(64)

function draft(over: Partial<CardNotice> = {}): CardNotice {
  return { ...approved(), state: 'draft', approval: null, deliveries: [],
           words: UNSIGNED, reviewed_digest: DIGEST, ...over }
}

/** The wire, dispatching on URL so the POST is a real, separately-asserted
 *  call rather than an echo of the read's body. Returns the call log. */
function mockWire(body: unknown, status = 200) {
  const calls: Array<{ url: string; init?: RequestInit }> = []
  const json = (b: unknown, s: number) =>
    new Response(JSON.stringify(b), {
      status: s, headers: { 'Content-Type': 'application/json' },
    })
  vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string,
                                                     init?: RequestInit) => {
    calls.push({ url: String(url), init })
    return Promise.resolve(
      String(url).includes('/approve')
        ? json({ approval_id: 'ap-1', state: 'approved',
                 approved_by: SEAT.handle }, 200)
        : json(body, status))
  }) as typeof fetch)
  return calls
}

async function withAct(n: CardNotice, seat: Seat | null = SEAT) {
  const calls = mockWire(notices([n]))
  const view = render(
    <main className="console"><CaseRoom cardId={CARD} seat={seat} /></main>,
  )
  await waitFor(() =>
    expect(view.container.querySelector('.casenote')).toBeTruthy())
  return { ...view, calls }
}

describe('§5.2 — the consequence is stated IN PEOPLE, beside the button', () => {
  it('says how many phones will ring, from the WIRE\'s count', async () => {
    const { container } = await withAct(draft())
    const note = container.querySelector('.wnote')!
    expect(note.textContent).toContain('143 phones will ring')
    expect(note.textContent).toContain('The hold is the weight')
  })

  it('follows the count the read carries — never a number of its own',
     async () => {
    // The same surface with a DIFFERENT audience. A hardcoded consequence
    // passes the test above and fails this one; showing a wrong count is the
    // sabotage this pair exists to catch.
    const { container } = await withAct(draft({ recipient_count: 7 }))
    expect(container.querySelector('.wnote')!.textContent)
      .toContain('7 phones will ring')
    expect(container.textContent).not.toContain('143')
    // and the terms row states the same set the signature binds.
    expect(container.querySelector('.terms')!.textContent)
      .toContain('7 people')
  })

  it('is a TO-BE-REACHED count and never claims a delivery (DON\'T 4)',
     async () => {
    const { container } = await withAct(draft())
    expect(container.querySelector('.wnote')!.textContent)
      .toContain('never a delivery')
  })

  it('offers NO signature when the lineage has no assessed count', async () => {
    // DON'T 6 / the silent-zero law: `null` is not `0`. With no consequence to
    // state, §5.2's law cannot be kept — so there is no button, and the panel
    // says why (the server refuses the same case).
    //
    // **THE SELECTOR IS SCOPED, AND D-081 IS WHY.** Widening the refusal onto
    // `draft` put a SECOND `.signhold` on this exact page — the refusal's,
    // which is offered here ON PURPOSE (nobody is reached by a no, so a human
    // may refuse a notice the machine cannot count; witnessed below). An
    // unscoped `toBeNull()` reddened the moment the ruling landed, and the
    // honest reading is not that the ruling broke this law but that this
    // assertion had been naming the page when it meant the SIGNATURE.
    const { container } = await withAct(draft({ recipient_count: null }))
    expect(container.querySelector('.theact:not(.refuseact) .signhold'))
      .toBeNull()
    expect(container.textContent).toContain('cannot be stated')
    expect(container.textContent).not.toContain('0 phones will ring')
  })
})

describe('§5.6 — only a DRAFT is offered a signature', () => {
  it('shows NO signature on a notice already in flight or ended', async () => {
    for (const state of ['approved', 'dispatching', 'notice_active',
                         'withdrawn']) {
      const { container, unmount } = await withAct(draft({ state }))
      expect(container.querySelector('.signhold')).toBeNull()
      expect(container.textContent).not.toContain('Hold to sign')
      unmount()
    }
  })
})

describe('DON\'T 11 / §5.9 — asking is free; acting signs your name', () => {
  it('names the human who will sign, on the button itself', async () => {
    const { container } = await withAct(draft())
    expect(container.querySelector('.signhold small')!.textContent)
      .toContain('signs Dean Rivera')
    expect(container.querySelector('.signhold small')!.textContent)
      .toContain('reason required')
  })

  it('offers NO act at all when no one is at the seat', async () => {
    const { container } = await withAct(draft(), null)
    expect(container.querySelector('.signhold')).toBeNull()
    expect(container.querySelector('.reasonin')).toBeNull()
    expect(container.textContent).toContain('Asking is free')
  })
})

describe('§7.5 — the hold IS the ceremony', () => {
  it('refuses to arm without a typed reason', async () => {
    const { container } = await withAct(draft())
    const btn = container.querySelector('.signhold') as HTMLButtonElement
    expect(btn.disabled).toBe(true)
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'the outage affects Cadwell' } })
    expect((container.querySelector('.signhold') as HTMLButtonElement).disabled)
      .toBe(false)
  })

  it('commits NOTHING on an early release', async () => {
    const { container, calls } = await withAct(draft())
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'too quick' } })
    const btn = container.querySelector('.signhold')!
    fireEvent.pointerDown(btn)
    expect(btn.className).toContain('holding')
    fireEvent.pointerUp(btn)
    await new Promise((r) => setTimeout(r, HOLD_MS + 120))
    expect(calls.filter((c) => c.url.includes('/approve'))).toHaveLength(0)
  })

  it('a full hold POSTS a reason and NOTHING that names an approver',
     async () => {
    const { container, calls } = await withAct(draft())
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'the outage affects Cadwell Commons' } })
    fireEvent.pointerDown(container.querySelector('.signhold')!)
    const post = await waitFor(() => {
      const c = calls.find((x) => x.url.includes('/approve'))
      expect(c).toBeTruthy()
      return c!
    }, { timeout: HOLD_MS * 3 })
    expect(post.init!.method).toBe('POST')
    const body = JSON.parse(String(post.init!.body))
    expect(body).toEqual({ reason: 'the outage affects Cadwell Commons',
                           reviewed_digest: DIGEST })
    // THE LOAD-BEARING NEGATIVE: no approver rides the body. The name is the
    // session's, and the server FORBIDS a body that carries one.
    expect(Object.keys(body)).not.toContain('approver_ref')
    expect(JSON.stringify(body)).not.toContain(SEAT.handle)
  })

  it('never signs on Enter — pointer-hold or Space-hold only', async () => {
    const { container, calls } = await withAct(draft())
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'a reason' } })
    const btn = container.querySelector('.signhold')!
    fireEvent.keyDown(btn, { key: 'Enter' })
    await new Promise((r) => setTimeout(r, HOLD_MS + 120))
    expect(calls.filter((c) => c.url.includes('/approve'))).toHaveLength(0)
    expect(btn.className).not.toContain('holding')
  })

  it('keeps its SAFETY DURATION and marks itself for reduced motion',
     async () => {
    // §7.5's law: the sign-hold keeps its full duration under
    // `prefers-reduced-motion` — "it is safety, not decoration". The CSS half
    // is the `data-safety-motion` marker (§11-A10) that the reduced-motion
    // block excludes; the JS half is this clock. A re-hardcoded 1ms here would
    // land a signature on a twitch, and the token stays 900ms while it does —
    // which is why the number is asserted and not merely the marker.
    expect(HOLD_MS).toBe(900)
    const { container } = await withAct(draft())
    const ring = container.querySelector('.holdring')!
    expect(ring.hasAttribute('data-safety-motion')).toBe(true)
  })

  it('shows the server\'s refusal, quietly, and stays unsigned', async () => {
    const calls = mockWire(notices([draft()]))
    vi.mocked(globalThis.fetch).mockImplementation(((url: string,
                                                     init?: RequestInit) => {
      calls.push({ url: String(url), init })
      const detail = 'notice … is \'approved\': an approval MOVES a draft'
      return Promise.resolve(new Response(
        JSON.stringify(String(url).includes('/approve')
          ? { detail } : notices([draft()])),
        { status: String(url).includes('/approve') ? 409 : 200,
          headers: { 'Content-Type': 'application/json' } }))
    }) as typeof fetch)
    const { container } = render(
      <main className="console"><CaseRoom cardId={CARD} seat={SEAT} /></main>,
    )
    await waitFor(() =>
      expect(container.querySelector('.signhold')).toBeTruthy())
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'a reason' } })
    fireEvent.pointerDown(container.querySelector('.signhold')!)
    await waitFor(() =>
      expect(container.querySelector('.theact .refused')).toBeTruthy(),
                  { timeout: HOLD_MS * 3 })
    // the server's own sentence, not narrowed — and never the alarm register.
    expect(container.querySelector('.theact .refused')!.textContent)
      .toContain('an approval MOVES a draft')
    expect(container.querySelector('.breakage')).toBeNull()
  })
})

describe('issue 493 — she signs the notice she is shown, or nothing', () => {
  async function hold(container: HTMLElement, reason: string) {
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: reason } })
    fireEvent.pointerDown(container.querySelector('.signhold')!)
  }

  it('posts the digest of the notice it is SHOWING, never one of its own',
     async () => {
    // a different digest on the read: a constant in the panel passes the
    // hold test above and fails this one
    const shown = '0123456789abcdef'.repeat(4)
    const { container, calls } = await withAct(draft({ reviewed_digest: shown }))
    await hold(container, 'a reason')
    const post = await waitFor(() => {
      const c = calls.find((x) => x.url.includes('/approve'))
      expect(c).toBeTruthy()
      return c!
    }, { timeout: HOLD_MS * 3 })
    expect(JSON.parse(String(post.init!.body)).reviewed_digest).toBe(shown)
  })

  it('on a 409 shows the server\'s sentence AND re-reads, so the next hold '
     + 'signs what she now reads', async () => {
    const fresh = 'b'.repeat(64)
    const LINE = 'Use the east entrance until the opener is fixed.'
    const reads = [notices([draft()]),
                   notices([draft({ reviewed_digest: fresh,
                                    words: { ...UNSIGNED, instruction: LINE,
                                             body: `${UNSIGNED.body} ${LINE}` } })])]
    const calls: Array<{ url: string; init?: RequestInit }> = []
    let approves = 0
    const detail = 'This notice changed after you read it'
    // THE RE-READ TAKES TIME, as a read over a network does: the test opens
    // the gate, so the room is seen while the re-read is still out.
    let open = () => {}
    const gate = new Promise<void>((resolve) => { open = resolve })
    vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string,
                                                       init?: RequestInit) => {
      calls.push({ url: String(url), init })
      const approve = String(url).includes('/approve')
      if (approve) approves += 1
      const nth = calls.filter((c) => !c.url.includes('/approve')).length
      const [b, status] = approve
        ? (approves === 1 ? [{ detail }, 409]
          : [{ approval_id: 'ap-1', state: 'approved',
               approved_by: SEAT.handle }, 200])
        : [reads[Math.min(nth, reads.length) - 1], 200]
      const answer = () => new Response(JSON.stringify(b), {
        status: status as number,
        headers: { 'Content-Type': 'application/json' } })
      return !approve && nth === 2 ? gate.then(answer)
        : Promise.resolve(answer())
    }) as typeof fetch)
    const { container } = render(
      <main className="console"><CaseRoom cardId={CARD} seat={SEAT} /></main>,
    )
    await waitFor(() =>
      expect(container.querySelector('.signhold')).toBeTruthy())
    await hold(container, 'as I read it')
    await waitFor(() =>
      expect(container.querySelector('.theact .refused')).toBeTruthy(),
                  { timeout: HOLD_MS * 3 })
    // the server's own sentence, kept on screen through the re-read: while
    // the re-read is out, the room (and her sentence in it) stays
    await waitFor(() =>
      expect(calls.filter((c) => c.url.endsWith('/notices'))).toHaveLength(2))
    await act(async () => {})   // every render the re-read scheduled
    const kept = container.querySelector('.theact .refused')
    expect(kept, 'the room was emptied while the re-read was out, and '
                 + 'the server\'s sentence with it').not.toBeNull()
    expect(kept!.textContent).toContain(detail)
    open()
    await waitFor(() => expect(container.textContent).toContain(LINE))
    expect(calls.filter((c) => c.url.endsWith('/notices'))).toHaveLength(2)
    expect(container.querySelector('.theact .refused')!.textContent)
      .toContain(detail)
    const [first] = calls.filter((c) => c.url.includes('/approve'))
    expect(JSON.parse(String(first.init!.body)).reviewed_digest).toBe(DIGEST)

    await hold(container, 'as I read it now')
    await waitFor(() =>
      expect(calls.filter((c) => c.url.includes('/approve'))).toHaveLength(2),
                  { timeout: HOLD_MS * 3 })
    const [, second] = calls.filter((c) => c.url.includes('/approve'))
    expect(JSON.parse(String(second.init!.body)).reviewed_digest).toBe(fresh)
  })
})

// issue 493, round three: the audit's two console defects and its witness gaps.
// A scripted wire: each read answers the next entry of `reads` and each approval
// the next of `approves`, in order; an entry may be a promise the test settles,
// so the room can be seen while an answer is still out.
type Said = [unknown, number]
function scripted(reads: Array<Said | Promise<Said>>,
                  approves: Array<Said | Promise<Said>>) {
  const calls: Array<{ url: string; init?: RequestInit }> = []
  let r = 0
  let a = 0
  vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string,
                                                     init?: RequestInit) => {
    calls.push({ url: String(url), init })
    const next = String(url).includes('/approve') ? approves[a++] : reads[r++]
    return Promise.resolve(next).then(([b, s]) => new Response(
      JSON.stringify(b), { status: s,
                           headers: { 'Content-Type': 'application/json' } }))
  }) as typeof fetch)
  const isRead = (c: { url: string }) => c.url.endsWith('/notices')
  return { calls, reads: () => calls.filter(isRead).length,
           approves: () => calls.filter((c) => !isRead(c)).length }
}

/** The STALE_REVIEW sentence the server answers (compose.py), whole. */
const STALE = 'This notice changed after you read it, so nothing was signed: '
  + 'read it again and sign what it says now.'
/** The sentence `record_approval` answers when the notice already left draft
 *  (another seat signed it first), as the route serves it. */
const MOVED = `notice '${N1}' is 'approved', not 'draft': an approval MOVES a `
  + 'draft or a re-touched pending_approval, and re-signing something already '
  + 'in flight would record a ceremony that did not happen'

describe('issue 493, round three — a refused signature never strands her', () => {
  async function holdBySpace(container: HTMLElement, reason: string) {
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: reason } })
    const btn = container.querySelector(
      '.theact:not(.refuseact) .signhold') as HTMLButtonElement
    btn.focus()
    fireEvent.keyDown(btn, { key: ' ' })
  }

  // Where a 409's sentence lives once the re-read lands, by the state the
  // notice is then in: the sign panel stays (and keeps it) on a state it is
  // offered on; on every other state the panel leaves and the ROOM keeps the
  // sentence in its place, with focus. One row per state the lexicon names, so
  // a state added later fails here until its row is decided.
  const AFTER_409: Record<string, 'panel' | 'room'> = {
    draft: 'panel', pending_approval: 'panel',
    approved: 'room', dispatching: 'room', dispatch_expired: 'room',
    expired: 'room', notice_active: 'room', notice_resolved: 'room',
    rejected: 'room', withdrawn: 'room',
  }
  it('every notice state the lexicon names has its row decided', () => {
    const named = Object.keys(LEXICON)
      .filter((k) => k.startsWith('notice_state:'))
      .map((k) => k.slice('notice_state:'.length)).sort()
    expect(Object.keys(AFTER_409).sort()).toEqual(named)
  })

  for (const [state, where] of Object.entries(AFTER_409)) {
    it(`a 409, then the re-read finds the notice ${state}: the server's `
       + `sentence stays whole, once, in the ${where}`, async () => {
      // a second notice on the card, never signed at here, must stay untouched
      const N2 = 'aaaaaaaa-0000-4000-8000-000000000002'
      const other = { ...approved(), notice_id: N2 }
      const after = where === 'panel'
        ? draft({ state, reviewed_digest: 'c'.repeat(64) })
        : { ...approved(), state, deliveries: [], reviewed_digest: null }
      const wire = scripted(
        [[notices([draft(), other]), 200], [notices([after, other]), 200]],
        [[{ detail: MOVED }, 409]])
      const { container } = render(
        <main className="console"><CaseRoom cardId={CARD} seat={SEAT} /></main>,
      )
      await waitFor(() =>
        expect(container.querySelector('.signhold')).toBeTruthy())
      await holdBySpace(container, 'as I read it')
      await waitFor(() => expect(wire.reads()).toBe(2),
                    { timeout: HOLD_MS * 3 })
      await act(async () => {})   // every render the re-read scheduled
      const [mine, theirs] = [...container.querySelectorAll('.casenote')]
      const said = await waitFor(() => {
        const all = [...container.querySelectorAll('.caseroom [role="status"]')]
        expect(all.map((p) => p.textContent),
               'the server\'s sentence is not on screen exactly once')
          .toEqual([MOVED])
        return all[0] as HTMLElement
      })
      expect(mine.contains(said)).toBe(true)
      expect(theirs.querySelector('.theact')).toBeNull()
      const panel = mine.querySelector('.theact:not(.refuseact) .signhold')
      if (where === 'panel') {
        expect(panel, 'the sign panel left a state it is offered on')
          .toBeTruthy()
        expect(said.closest('.theact')!.contains(panel)).toBe(true)
      } else {
        expect(panel, 'a sign panel is offered on a state it cannot sign')
          .toBeNull()
        expect(mine.textContent).not.toContain('Hold to sign')
        expect(document.activeElement,
               'focus was lost to the page when the sign panel left')
          .toBe(said)
      }
    })
  }

  it('two drafts on one card: each hold posts the digest of its OWN notice',
     async () => {
    const N2 = 'aaaaaaaa-0000-4000-8000-000000000002'
    const [dA, dB] = ['d'.repeat(64), 'e'.repeat(64)]
    const calls = mockWire(notices([draft({ reviewed_digest: dA }),
                                    draft({ notice_id: N2,
                                            reviewed_digest: dB })]))
    const { container } = render(
      <main className="console"><CaseRoom cardId={CARD} seat={SEAT} /></main>,
    )
    await waitFor(() =>
      expect(container.querySelectorAll('.theact:not(.refuseact) .signhold'))
        .toHaveLength(2))
    const panels = [...container.querySelectorAll('.theact:not(.refuseact)')]
    fireEvent.change(panels[1].querySelector('.reasonin')!,
                     { target: { value: 'the second, as read' } })
    fireEvent.pointerDown(panels[1].querySelector('.signhold')!)
    const post = await waitFor(() => {
      const c = calls.find((x) => x.url.includes('/approve'))
      expect(c).toBeTruthy()
      return c!
    }, { timeout: HOLD_MS * 3 })
    expect(post.url).toBe(`/api/console/notices/${N2}/approve`)
    expect(JSON.parse(String(post.init!.body)))
      .toEqual({ reason: 'the second, as read', reviewed_digest: dB })
  })

  it('a failed re-read is not left standing over the live notices once a '
     + 're-read succeeds', async () => {
    const fresh = 'c'.repeat(64)
    const wire = scripted(
      [[notices([draft()]), 200], [{}, 503],
       [notices([draft({ reviewed_digest: fresh })]), 200]],
      [[{ detail: STALE }, 409], [{ detail: STALE }, 409]])
    const { container } = render(
      <main className="console"><CaseRoom cardId={CARD} seat={SEAT} /></main>,
    )
    await waitFor(() =>
      expect(container.querySelector('.signhold')).toBeTruthy())
    await holdBySpace(container, 'as I read it')
    await waitFor(() =>
      expect(container.querySelector('.caseroom > .who')?.textContent)
        .toBe('✕ no case — the read failed (503)'), { timeout: HOLD_MS * 3 })
    // the room stays under the failed read, and she holds again
    fireEvent.keyUp(container.querySelector('.theact:not(.refuseact) .signhold')!,
                    { key: ' ' })
    await holdBySpace(container, 'as I read it')
    await waitFor(() => expect(wire.reads()).toBe(3), { timeout: HOLD_MS * 3 })
    await waitFor(() =>
      expect(container.querySelector('.caseroom > .who'),
             'the failed read\'s refusal still stands over live notices')
        .toBeNull())
    expect(container.querySelectorAll('.casenote')).toHaveLength(1)
    expect(container.querySelector('.theact .refused')!.textContent)
      .toBe(STALE)
    // and the hold she makes next sends the digest of what she now reads
    expect(wire.approves()).toBe(2)
  })

  it('a re-read for one card never keeps that card on screen once the room '
     + 'is asked for another', async () => {
    const OTHER = '99999999-2222-4333-8444-555555555555'
    let settle: (s: Said) => void = () => {}
    const approval = new Promise<Said>((resolve) => { settle = resolve })
    const never = new Promise<Said>(() => {})
    const wire = scripted([[notices([draft()]), 200], never, never],
                          [approval])
    const { container, rerender } = render(
      <main className="console"><CaseRoom cardId={CARD} seat={SEAT} /></main>,
    )
    await waitFor(() =>
      expect(container.querySelector('.signhold')).toBeTruthy())
    await holdBySpace(container, 'as I read it')
    await waitFor(() => expect(wire.approves()).toBe(1),
                  { timeout: HOLD_MS * 3 })
    // the 409 and the other card arrive in one batch
    await act(async () => {
      settle([{ detail: STALE }, 409])
      // the answer's own promise chain (the wire, its body, the panel's
      // catch) settles on microtasks, before the room is asked again
      for (let i = 0; i < 50; i++) await Promise.resolve()
      rerender(
        <main className="console"><CaseRoom cardId={OTHER} seat={SEAT} /></main>,
      )
    })
    expect(wire.calls.filter((c) => c.url.includes(OTHER))).toHaveLength(1)
    expect(container.querySelector('.casenote'),
           'the first card\'s notice is shown while the other card loads')
      .toBeNull()
    expect(container.textContent).not.toContain(UNSIGNED.body)
  })
})

describe('issue 493, round three — no words or no digest, no hold to sign', () => {
  const UNWORDABLE = {
    source: 'notice_columns' as const, body: null,
    refusal: 'no lawful template answers this notice\'s shape',
    instruction: null,
  }
  const cases: Array<[string, CardNotice]> = [
    ['words that cannot be rendered (the read serves no digest)',
     draft({ words: UNWORDABLE, reviewed_digest: null })],
    ['words shown but no digest served',
     draft({ reviewed_digest: null })],
    ['a digest beside words that cannot be rendered',
     draft({ words: UNWORDABLE })],
  ]
  for (const [name, n] of cases) {
    it(`offers and arms no signature: ${name}`, async () => {
      const { container, calls } = await withAct(n)
      const act_ = container.querySelector('.theact:not(.refuseact)')!
      expect(act_.querySelector('.signhold')).toBeNull()
      expect(act_.querySelector('.reasonin')).toBeNull()
      expect(act_.textContent).not.toContain('Hold to sign')
      expect(act_.textContent).not.toContain('phones will ring')
      // what can be read stays: the words, or the server's reason they
      // cannot be rendered, whole
      if (n.words.body === null) {
        expect(act_.querySelector('.terms b.warn')!.textContent)
          .toBe(UNWORDABLE.refusal)
      } else {
        expect(act_.querySelector('.draftwell')!.textContent)
          .toBe(`“${n.words.body}”`)
      }
      // and the other exit, which reaches nobody, is still offered
      expect(container.querySelector('.refuseact .signhold')).toBeTruthy()
      await new Promise((r) => setTimeout(r, HOLD_MS + 120))
      expect(calls.filter((c) => c.url.includes('/approve'))).toHaveLength(0)
    })
  }

  it('the same draft WITH a digest is offered the hold (the control)',
     async () => {
    const { container } = await withAct(draft())
    expect(container.querySelector('.theact:not(.refuseact) .signhold'))
      .toBeTruthy()
  })
})

describe('axe — the necessary layer, never the sufficient one', () => {
  it('finds no violation on the act panel', async () => {
    const { container } = await withAct(draft())
    const result = await axe.run(container, {
      resultTypes: ['violations', 'incomplete'],
    })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })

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

// ── THE SEAT'S OTHER EXIT: HOLD TO REFUSE (D-078) ───────────────────────────
//
// The founder's ruling at THE SIXTH COUNCIL (2026-08-14): *"refusal is
// signing's EQUAL — the same 900ms hold weight, typed reason REQUIRED, sealed
// to the chain as the named human's NO."* Until it, `reject_notice` had no
// route and no console act: the approver could sign, or leave the notice
// sitting forever unrecorded, and there was no third thing.
//
// The properties the python witnesses cannot see: that the refusal reaches the
// SCREEN with the same ceremony as the signature, that it is offered ONLY
// where the schema will accept it (DESIGN.md L567), that its reason is its
// OWN — never the half-typed signature reason one panel up — and that nothing
// on it claims the drafter was told.

/** The wire, dispatching on URL like `mockWire` but answering the REFUSAL —
 *  its own helper rather than a widened one, so the sign witnesses above keep
 *  the exact wire they were written against. */
function mockRefuseWire(read: unknown, status = 200) {
  const calls: Array<{ url: string; init?: RequestInit }> = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string,
                                                     init?: RequestInit) => {
    calls.push({ url: String(url), init })
    const refusing = String(url).includes('/reject')
    return Promise.resolve(new Response(
      JSON.stringify(refusing
        ? { notice_id: N1, state: 'rejected', held_rows_withdrawn: 0,
            rejected_by: SEAT.handle }
        : read),
      { status: refusing ? 200 : status,
        headers: { 'Content-Type': 'application/json' } }))
  }) as typeof fetch)
  return calls
}

/** A notice at a state the statespec's `notice_reject_` edge leaves from —
 *  since D-081 there are TWO of them, `draft` ∪ `pending_approval`, the
 *  signature's own set. Both carry the signature too, so both exits render
 *  and every witness here runs against the real two-act panel. */
function pending(over: Partial<CardNotice> = {}): CardNotice {
  // issue 493: the read serves an approvable notice the digest of what an
  // approval would seal now, as `draft()` above does
  return { ...approved(), state: 'pending_approval', approval: null,
           deliveries: [], words: UNSIGNED, reviewed_digest: DIGEST, ...over }
}

async function withRefuse(n: CardNotice, seat: Seat | null = SEAT) {
  const calls = mockRefuseWire(notices([n]))
  const view = render(
    <main className="console"><CaseRoom cardId={CARD} seat={seat} /></main>,
  )
  await waitFor(() =>
    expect(view.container.querySelector('.casenote')).toBeTruthy())
  return { ...view, calls }
}

describe('D-078 — the refusal is offered only where the schema accepts it', () => {
  it('offers the refusal on pending_approval', async () => {
    const { container } = await withRefuse(pending())
    expect(container.querySelector('.refuseact .signhold')).toBeTruthy()
    expect(container.textContent).toContain('Hold to refuse')
    // …and the SIGNATURE is still there. The seat's two exits are EQUAL and
    // both are offered: a refusal that replaced the signature would be a
    // different ruling than the one he made.
    expect(container.querySelector('.theact:not(.refuseact) .signhold'))
      .toBeTruthy()
  })

  it('offers the refusal on a DRAFT — D-081, the state a beat really makes',
     async () => {
    // **THE RULING ON THE SURFACE** (founder D-081, 2026-08-14: *"WIDEN
    // REFUSE TO MATCH SIGN"*). Until it, this panel appeared only on
    // `pending_approval` — a state whose only non-test writer has no caller —
    // so an operator looking at the notice the machine actually drafted could
    // SIGN it and had no way to say no. Both exits render here, side by side,
    // on the state `assess_and_draft` produces.
    const { container } = await withRefuse(pending({ state: 'draft' }))
    expect(container.querySelector('.refuseact .signhold')).toBeTruthy()
    expect(container.textContent).toContain('Hold to refuse')
    expect(container.querySelector('.theact:not(.refuseact) .signhold'))
      .toBeTruthy()
  })

  it('offers NO refusal on any state the schema refuses — approved and after',
     async () => {
    // `lifecycle._ACTS` quotes the statespec: reject leaves draft ∪
    // pending_approval and NOWHERE ELSE. DESIGN.md L567: *"the surface must
    // not offer a path that the schema will refuse."* D-081 moved the edge one
    // state EARLIER, never one later — `approved` is the boundary, and a
    // refusal offered on anything from there on is a button that answers 409.
    for (const state of ['approved', 'dispatching', 'notice_active',
                         'withdrawn', 'rejected', 'notice_resolved']) {
      const { container, unmount } = await withRefuse(pending({ state }))
      expect(container.querySelector('.refuseact')).toBeNull()
      expect(container.textContent).not.toContain('Hold to refuse')
      unmount()
    }
  })

  it('offers the refusal even when the consequence CANNOT be counted',
     async () => {
    // THE ASYMMETRY, and it runs the honest way: §5.2 forbids SIGNING what
    // cannot be stated in people, so the signature disappears — but nobody is
    // reached by a no, and a human may refuse a notice the machine cannot
    // even count. A refusal gated on the count would let an uncountable
    // notice sit forever, which is the exact defect D-078 names.
    const { container } = await withRefuse(pending({ recipient_count: null }))
    expect(container.querySelector('.theact:not(.refuseact) .signhold'))
      .toBeNull()
    expect(container.querySelector('.refuseact .signhold')).toBeTruthy()
  })
})

describe('D-078 — refusal is signing\'s EQUAL (§7.5\'s ceremony, twice)', () => {
  it('refuses to arm without a typed reason', async () => {
    const { container } = await withRefuse(pending())
    const btn = container.querySelector('.refuseact .signhold') as HTMLButtonElement
    expect(btn.disabled).toBe(true)
    fireEvent.change(container.querySelector('.refuseact .reasonin')!,
                     { target: { value: 'the draft names the wrong building' } })
    expect((container.querySelector('.refuseact .signhold') as HTMLButtonElement)
      .disabled).toBe(false)
  })

  it('keeps its own reason — the signature\'s words never become the NO\'s',
     async () => {
    // **THE COVENANT POINT ON THE SURFACE.** The reason the record seals is
    // the reason the drafter is owed for the REFUSAL. One shared input would
    // let a half-typed approval reason ("the outage affects Cadwell Commons")
    // become the sealed sentence explaining why the notice was refused — a
    // false record composed out of a UI convenience.
    const { container } = await withRefuse(pending())
    fireEvent.change(container.querySelector('.theact:not(.refuseact) .reasonin')!,
                     { target: { value: 'the outage affects Cadwell Commons' } })
    const no = container.querySelector('.refuseact .reasonin') as HTMLInputElement
    expect(no.value).toBe('')
    expect((container.querySelector('.refuseact .signhold') as HTMLButtonElement)
      .disabled).toBe(true)
  })

  it('commits NOTHING on an early release', async () => {
    const { container, calls } = await withRefuse(pending())
    fireEvent.change(container.querySelector('.refuseact .reasonin')!,
                     { target: { value: 'too quick' } })
    const btn = container.querySelector('.refuseact .signhold')!
    fireEvent.pointerDown(btn)
    expect(btn.className).toContain('holding')
    fireEvent.pointerUp(btn)
    await new Promise((r) => setTimeout(r, HOLD_MS + 120))
    expect(calls.filter((c) => c.url.includes('/reject'))).toHaveLength(0)
  })

  it('a full hold POSTS a reason and NOTHING that names a refuser', async () => {
    const { container, calls } = await withRefuse(pending())
    fireEvent.change(container.querySelector('.refuseact .reasonin')!,
                     { target: { value: 'the draft names the wrong building' } })
    fireEvent.pointerDown(container.querySelector('.refuseact .signhold')!)
    const post = await waitFor(() => {
      const c = calls.find((x) => x.url.includes('/reject'))
      expect(c).toBeTruthy()
      return c!
    }, { timeout: HOLD_MS * 3 })
    expect(post.url).toContain(`/notices/${N1}/reject`)
    expect(post.init!.method).toBe('POST')
    const body = JSON.parse(String(post.init!.body))
    expect(body).toEqual({ reason: 'the draft names the wrong building' })
    // THE LOAD-BEARING NEGATIVE: no refuser rides the body. The name is the
    // session's, and the server FORBIDS a body that carries one.
    expect(JSON.stringify(body)).not.toContain(SEAT.handle)
  })

  it('never refuses on Enter — pointer-hold or Space-hold only', async () => {
    const { container, calls } = await withRefuse(pending())
    fireEvent.change(container.querySelector('.refuseact .reasonin')!,
                     { target: { value: 'a reason' } })
    const btn = container.querySelector('.refuseact .signhold')!
    fireEvent.keyDown(btn, { key: 'Enter' })
    await new Promise((r) => setTimeout(r, HOLD_MS + 120))
    expect(calls.filter((c) => c.url.includes('/reject'))).toHaveLength(0)
    expect(btn.className).not.toContain('holding')
  })

  it('carries the SAME safety ring and the SAME 900ms clock', async () => {
    // §7.5's law reaches the refusal because the founder said EQUAL: the ring
    // is marked `data-safety-motion` so the reduced-motion block cannot cut
    // it, and the clock that commits is the one constant the drawn-clock
    // guard holds to `--dur-hold-sign`.
    const { container } = await withRefuse(pending())
    const ring = container.querySelector('.refuseact .holdring')!
    expect(ring.hasAttribute('data-safety-motion')).toBe(true)
    expect(HOLD_MS).toBe(900)
  })

  it('names the human who will refuse, on the button itself', async () => {
    const { container } = await withRefuse(pending())
    const small = container.querySelector('.refuseact .signhold small')!
    expect(small.textContent).toContain('Dean Rivera')
    expect(small.textContent).toContain('reason required')
    expect(small.textContent).toContain('sealed')
  })

  it('offers NO refusal at all when no one is at the seat', async () => {
    const { container } = await withRefuse(pending(), null)
    // the PANEL is still there and says why (SignPanel's shape) — asserted so
    // this negative cannot pass by the whole act having been deleted.
    const panel = container.querySelector('.refuseact')!
    expect(panel).toBeTruthy()
    expect(panel.querySelector('.signhold')).toBeNull()
    expect(panel.querySelector('.reasonin')).toBeNull()
    expect(panel.textContent).toContain('Asking is free')
  })

  it('CLAIMS NO DELIVERY — the record carries the reason, not the drafter',
     async () => {
    // DON'T 4, on the other exit. `reject_notice` seals the reason into the
    // chain; NOTHING in the product tells the drafter. A weight-note reading
    // "the drafter is told why" would be this surface inventing a
    // notification that does not exist.
    const { container } = await withRefuse(pending())
    const note = container.querySelector('.refuseact .wnote')!
    expect(note.textContent).toContain('The hold is the weight')
    expect(note.textContent).toContain('on the record')
    expect(note.textContent).not.toContain('told')
  })

  it('shows the server\'s refusal, quietly, and the notice stays', async () => {
    const calls: Array<{ url: string }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string) => {
      calls.push({ url: String(url) })
      const refusing = String(url).includes('/reject')
      const detail = 'notice … is \'approved\' and reject moves only from '
        + 'pending_approval — the statespec\'s own edge, not a preference'
      return Promise.resolve(new Response(
        JSON.stringify(refusing ? { detail } : notices([pending()])),
        { status: refusing ? 409 : 200,
          headers: { 'Content-Type': 'application/json' } }))
    }) as typeof fetch)
    const { container } = render(
      <main className="console"><CaseRoom cardId={CARD} seat={SEAT} /></main>,
    )
    await waitFor(() =>
      expect(container.querySelector('.refuseact .signhold')).toBeTruthy())
    fireEvent.change(container.querySelector('.refuseact .reasonin')!,
                     { target: { value: 'a reason' } })
    fireEvent.pointerDown(container.querySelector('.refuseact .signhold')!)
    await waitFor(() =>
      expect(container.querySelector('.refuseact .refused')).toBeTruthy(),
                  { timeout: HOLD_MS * 3 })
    // the server's own sentence, not narrowed — and never the alarm register.
    expect(container.querySelector('.refuseact .refused')!.textContent)
      .toContain('the statespec')
    expect(container.querySelector('.breakage')).toBeNull()
    expect(container.querySelector('.refuseact .signhold')).toBeTruthy()
  })

  it('gives the second act its OWN ids — one label, one input', async () => {
    // **THE TWO ACTS SHARE EVERY ATOM, SO THEY SHARE EVERY `id` SHAPE**, and
    // a refusal reusing the signature's `htmlFor`/`aria-describedby` ships a
    // page where one label names two inputs and one weight-note describes two
    // buttons — on the panel where the operator must know which act they are
    // about to take.
    //
    // **AND AXE DOES NOT CATCH IT. THAT IS DRIVEN, NOT ASSUMED.** The
    // sabotage was applied (both panels re-pointed at `why-`/`weight-`) and
    // axe-core 4.12.1 stayed GREEN: `duplicate-id` and `duplicate-id-active`
    // are deprecated and ship `enabled: false`, and `duplicate-id-aria` did
    // not run on the rendered panel at all (a probe found it in neither
    // `passes` nor `inapplicable`). The axe witness below is real and it is
    // NOT this property's guard — this is.
    const { container } = await withRefuse(pending())
    const ids = [...container.querySelectorAll('.reasonin')]
      .map((i) => i.id)
    expect(ids).toHaveLength(2)
    expect(new Set(ids).size).toBe(2)
    const labels = [...container.querySelectorAll('label.reasonlabel')]
      .map((l) => l.getAttribute('for'))
    expect(new Set(labels)).toEqual(new Set(ids))
    const described = [...container.querySelectorAll('.signhold')]
      .map((b) => b.getAttribute('aria-describedby'))
    expect(described).toHaveLength(2)
    expect(new Set(described).size).toBe(2)
    // …and each really points at a note that is on the page: distinct ids
    // pointing at nothing would satisfy the counts above and help nobody.
    for (const id of described) {
      expect(container.querySelector(`#${id}`)).toBeTruthy()
    }
  })

  it('finds no axe violation with BOTH exits on the panel', async () => {
    // The necessary layer, never the sufficient one — the second act adds a
    // second labelled input, a second button and a second describedby, and
    // none of them introduces a violation the first did not have.
    const { container } = await withRefuse(pending())
    const result = await axe.run(container, {
      resultTypes: ['violations', 'incomplete'],
    })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })
})

// ── §5.3's DRAFT WELL — "YOU APPROVE WHAT YOU ARE LOOKING AT" (D-086 piece 3)
//
// §11-A44's F-D: *"§5.3's fixed order is kicker → title → DRAFT WELL → terms →
// action row, AND THERE IS NO DRAFT WELL … the operator signs a notice whose
// text is not on the card."* These are the properties the python witnesses
// cannot see — that the words reach the SCREEN, in the drawn place, and that
// this surface adds not one character to them.
describe('§5.3 — the draft well shows the words, and composes none of them',
         () => {
  it('renders the notice\'s own body in `.well.draftwell`, in typographic '
     + 'quotes', async () => {
    const n = draft()
    const { container } = await withAct(n)
    const well = container.querySelector('.theact .well.draftwell')!
    expect(well).toBeTruthy()
    // THE WHOLE TEXT, CHARACTER FOR CHARACTER: the wire's body between the
    // two quotes §5.3 draws, and nothing else. A surface that added a lead-in
    // ("the machine proposes:"), a truncation, or a trailing note would fail
    // here — which is the point, because the words a frightened person reads
    // are the founder's and this component is not allowed to join them.
    expect(well.textContent).toBe(`“${n.words.body}”`)
  })

  it('shows whatever the WIRE says — nothing in this file is the body',
     async () => {
    // A body no template on this tree renders: if the well can show it, the
    // well is showing the record and not a fixture baked into the component.
    const other = 'Halvorsen Hall is closed until Thursday. — Meridian Ridge'
    const n = draft({ words: { ...UNSIGNED, body: other } })
    const { container } = await withAct(n)
    expect(container.querySelector('.theact .well.draftwell')!.textContent)
      .toBe(`“${other}”`)
  })

  it('sits in §5.3\'s fixed order — kicker → title → draft well → terms',
     async () => {
    const { container } = await withAct(draft())
    const act = container.querySelector('.theact')!
    const at = (sel: string) =>
      [...act.children].findIndex((el) => el.matches(sel))
    expect(at('.kicker')).toBe(0)
    expect(at('h4')).toBe(1)
    expect(at('.well.draftwell')).toBe(2)
    expect(at('.terms')).toBe(3)
    // …and the action row is still last of the five the section names.
    expect(at('.actrow')).toBeGreaterThan(at('.terms'))
  })

  it('carries the operator\'s typed line inside the words it shows',
     async () => {
    // A45 Q1(a): the `{instruction}` slot is the ONE clause in a member-facing
    // notice a human wrote. The well shows it where it really renders — inside
    // the founder's sentence — never as a field of its own beside it.
    const n = draft()
    const { container } = await withAct(n)
    const well = container.querySelector('.theact .well.draftwell')!
    expect(well.textContent).toContain(n.words.instruction!)
  })

  it('shows the SERVER\'s reason, never a blank well, when there are no '
     + 'lawful words', async () => {
    const refusal = "template 'ordinary.urgent' of 'notice-templates/v0' is "
      + "'BUILD_AUTHORED': these words are the BUILD's, not the founder's"
    const n = draft({ words: { source: 'notice_columns', body: null,
                               refusal, instruction: null } })
    const { container } = await withAct(n)
    expect(container.querySelector('.theact .well.draftwell')).toBeNull()
    // AMBER, and the server's own sentence — a limit the machine is admitting
    // (Voice 3), in the atom the panel already uses for one.
    const warn = container.querySelector('.theact .terms b.warn')!
    expect(warn.textContent).toBe(refusal)
  })

  it('FLAGGED, NOT RULED — a SIGNED notice is shown no well at all',
     async () => {
    // **THE OPEN FORK, PINNED SO IT CANNOT BE CLOSED BY ACCIDENT.** §5.3
    // draws the well `--ink-soft` in typographic quotes because the words are
    // *"visibly not yet the operator's"* — a PRE-signature treatment. After
    // the hold-to-sign they ARE the operator's, and the drawing does not say
    // what they should then look like or where they should sit. The READ
    // carries them (`source: 'signed_artifact'`); this surface gives them no
    // slot, because inventing one would be deciding his question. A future
    // ruling turns this test red, which is exactly when it should be read.
    const { container } = await withAct(approved())
    expect(container.querySelector('.casenote')).toBeTruthy()
    expect(container.querySelector('.theact')).toBeNull()
    expect(container.querySelector('.well.draftwell')).toBeNull()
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

/** The wire, answering ONE act's path with `[body, status]` and every read
 *  with `read` — a fresh `Response` per call. */
function actRefusedWith(act: string, read: unknown, body: unknown,
                        status: number) {
  vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string) => {
    const acting = String(url).includes(act)
    return Promise.resolve(new Response(
      JSON.stringify(acting ? body : read),
      { status: acting ? status : 200,
        headers: { 'Content-Type': 'application/json' } }))
  }) as typeof fetch)
}

describe('W-1 — a LIST detail is no sentence, never "[object Object]"', () => {
  it.each(refusalLegs('the read failed (422)'))(
    'the case read: %s', async (_leg, body, status, shown) => {
      const { container } = await withNotices(body, status)
      await waitFor(() => expect(container.textContent).toContain(shown))
      expect(container.textContent).not.toContain('[object Object]')
    })

  it.each(refusalLegs('the approval was refused (422)'))(
    'the signature: %s', async (_leg, body, status, shown) => {
      actRefusedWith('/approve', notices([draft()]), body, status)
      const { container } = render(
        <main className="console"><CaseRoom cardId={CARD} seat={SEAT} /></main>,
      )
      await waitFor(() =>
        expect(container.querySelector('.signhold')).toBeTruthy())
      fireEvent.change(container.querySelector('.reasonin')!,
                       { target: { value: 'a reason' } })
      fireEvent.pointerDown(container.querySelector('.signhold')!)
      await waitFor(() =>
        expect(container.querySelector('.theact .refused')).toBeTruthy(),
                    { timeout: HOLD_MS * 3 })
      const said = container.querySelector('.theact .refused')!.textContent
      expect(said).toContain(shown)
      expect(said).not.toContain('[object Object]')
    })

  it.each(refusalLegs('the refusal was refused (422)'))(
    'the refusal: %s', async (_leg, body, status, shown) => {
      actRefusedWith('/reject', notices([pending()]), body, status)
      const { container } = render(
        <main className="console"><CaseRoom cardId={CARD} seat={SEAT} /></main>,
      )
      await waitFor(() =>
        expect(container.querySelector('.refuseact .signhold')).toBeTruthy())
      fireEvent.change(container.querySelector('.refuseact .reasonin')!,
                       { target: { value: 'a reason' } })
      fireEvent.pointerDown(container.querySelector('.refuseact .signhold')!)
      await waitFor(() =>
        expect(container.querySelector('.refuseact .refused')).toBeTruthy(),
                    { timeout: HOLD_MS * 3 })
      const said = container.querySelector('.refuseact .refused')!.textContent
      expect(said).toContain(shown)
      expect(said).not.toContain('[object Object]')
    })
})


// ── ruling 213 (issue 534, round two): an ACT answered 401 asks the session
// seam, as every read does, and the act is not shown as done ──────────────
describe('an act answered 401 asks the session seam', () => {
  it.each([
    ['the signature', '/approve', () => notices([draft()]), ''],
    ['the refusal', '/reject', () => notices([pending()]), '.refuseact '],
  ] as const)('%s, refused for want of a session, asks the seam once and '
              + 'stays undone', async (_name, path, read, scope) => {
    const asked = vi.fn()
    actRefusedWith(path, read(), { detail: 'this seat has no witnessed session — an operator must sign in.' }, 401)
    const { container } = render(
      <SessionEnds.Provider value={asked}>
        <main className="console"><CaseRoom cardId={CARD} seat={SEAT} /></main>
      </SessionEnds.Provider>)
    await waitFor(() =>
      expect(container.querySelector(`${scope}.signhold`)).toBeTruthy())
    fireEvent.change(container.querySelector(`${scope}.reasonin`)!,
                     { target: { value: 'a reason' } })
    fireEvent.pointerDown(container.querySelector(`${scope}.signhold`)!)
    await waitFor(() => expect(asked).toHaveBeenCalledTimes(1),
                  { timeout: HOLD_MS * 3 })
    expect(container.querySelector(`${scope}.refused`)).toBeTruthy()
  })
})
