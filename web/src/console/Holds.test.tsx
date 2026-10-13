/** THE HOLDS — the surface's witnesses (THE LAST MILE · arc 1; the founder's
 *  "close the loop before deploying it", 2026-08-29).
 *
 *  The Storm / Escalations / Dispatch family, held where it matters on a
 *  lane whose whole job is naming what still stands: a FAILED read is an
 *  amber admission and NEVER the calm (failure, falsy-200, and the gated
 *  read's ordinary 401 each earn it); the calm speaks only on a wholly
 *  successful read with ALL FOUR clauses clear; loading is nothing; rows
 *  render from the full contract fixture; no seat means no act at all
 *  (DON'T 11); each of the four acts posts to its OWN path with a body
 *  carrying the reason and NOBODY'S NAME; an early release commits nothing;
 *  Enter never commits; a refusal renders the server's own sentence with the
 *  hold left standing.
 *
 *  AND TWO THAT ARE THIS LANE'S ALONE:
 *    * the overlay is a hold only when the READ says so — this file keeps no
 *      copy of `OVERLAY_LIVE`, and neither does the surface;
 *    * the two states with NO human act (`engaged`, `approved`/`dispatching`)
 *      render an honest sentence and NO ceremony, rather than a button the
 *      store would refuse.
 */
import { fireEvent, render, waitFor } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { HOLD_MS, Holds } from './Holds'
import type { CardHolds, Seat } from './Holds'

const CARD = 'eeeeeeee-0000-4000-8000-000000000001'
const NOTICE = 'aaaaaaaa-0000-4000-8000-000000000001'
const TASK = 'bbbbbbbb-0000-4000-8000-000000000001'
const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }

/** The whole contract, all four clauses holding — the fixture-honesty rule:
 *  every field here is one `console/holds.py` really serves.
 *
 *  **TWO AUDIENCE SLOTS, AND THAT IS THE DOOR'S F3 IN THE FIXTURE.** Slot 0
 *  carries no notice and is genuinely un-told, so the discharge is lawful on
 *  it; slot 1 carries the live notice, so the store would refuse a discharge
 *  there (`protect.py`'s in-flight predicate) and the surface must not offer
 *  one. The first cut of this file put ONE audience and the live notice on
 *  the SAME slot and armed the discharge anyway — the exact card the door
 *  named, green in CI, pointing a tired operator at the wrong ceremony. Both
 *  branches now render from one fixture, so neither can rot unseen. */
function holds(over: Partial<CardHolds> = {}): CardHolds {
  return {
    card_id: CARD,
    overlay: 'contact_attempted',
    live_overlays: ['contact_attempted', 'engaged'],
    unserved: [{ audience_idx: 0, status: 'unserved' },
               { audience_idx: 1, status: 'unserved' }],
    in_flight: [{ notice_id: NOTICE, audience_idx: 1, state: 'notice_active' }],
    open_tasks: [{
      task_id: TASK,
      kind: 'waiting_card',
      opened_at: new Date(Date.now() - 3 * 3600000).toISOString(),
    }],
    correction_holds: [],
    rest_holds: [],
    ...over,
  }
}

const CLEAR: Partial<CardHolds> = {
  overlay: 'none', unserved: [], in_flight: [], open_tasks: [],
}

async function withRead(body: unknown, status = 200,
                        seat: Seat | null = null) {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(
    new Response(JSON.stringify(body), {
      status,
      headers: { 'Content-Type': 'application/json' },
    }),
  )
  return render(
    <main className="console"><Holds cardId={CARD} seat={seat} /></main>,
  )
}

/** The wire for the ACTS, dispatching on method so each POST is a real,
 *  separately-asserted call — a FRESH `Response` per call because the
 *  surface re-READS after an act and a body may only be consumed once. */
function mockWire(body: CardHolds, actWith: [unknown, number] = [{}, 200]) {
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
                        body: CardHolds = holds()) {
  const calls = mockWire(body, actWith)
  const view = render(
    <main className="console"><Holds cardId={CARD} seat={seat} /></main>,
  )
  await waitFor(() =>
    expect(view.container.querySelector('.esccard')).toBeTruthy())
  return { ...view, calls }
}

const posts = (calls: Array<{ url: string; init?: RequestInit }>) =>
  calls.filter((c) => c.init && c.init.method === 'POST')

/** One act's button, found by its own hold label. */
function holdFor(container: HTMLElement, label: string): HTMLElement {
  const btn = [...container.querySelectorAll('.signhold')].find(
    (el) => el.textContent!.includes(label))
  expect(btn).toBeTruthy()
  return btn as HTMLElement
}

/** Type the reason into the well that belongs to one act's button — the
 *  button arms only on a VISIBLE character, so no act commits without it. */
function typeReason(btn: HTMLElement, text: string) {
  const well = btn.closest('.escact')!.querySelector('.reasonin')!
  fireEvent.change(well, { target: { value: text } })
}

afterEach(() => {
  vi.restoreAllMocks()
})

describe('§7.2 — loading materializes, it never spins', () => {
  it('renders NOTHING while the read is in flight', async () => {
    vi.spyOn(globalThis, 'fetch')
      .mockReturnValue(new Promise<Response>(() => {}))
    const { container } = render(
      <main className="console"><Holds cardId={CARD} /></main>,
    )
    expect(container.querySelector('section')).toBeNull()
  })
})

describe('§7.1 / §7.3 — the calm is EARNED, the admission is AMBER', () => {
  it('speaks the calm only when all four clauses are clear', async () => {
    const { container } = await withRead(holds(CLEAR))
    await waitFor(() =>
      expect(container.querySelector('.esccalm')).toBeTruthy())
    expect(container.querySelector('.escrefused')).toBeNull()
    expect(container.querySelector('.esccard')).toBeNull()
  })

  it('a card held at REST or at its RETURN is never read as calm (door '
     + '4613 A1) — no calm line, whatever else the panel says', async () => {
    const rest = {
      notice_id: NOTICE, state: 'withdrawn', reason: 'recall_in_flight' }
    for (const held of [{ rest_holds: [rest] },
                        { correction_holds: [{ reason: 'last_inch_open' }] }]) {
      const { container, unmount } = await withRead(
        holds({ ...CLEAR, ...held }))
      await waitFor(() =>
        expect(container.querySelector('section.holds')).toBeTruthy())
      expect(container.querySelector('.esccalm')).toBeNull()
      unmount()
      vi.restoreAllMocks()
    }
    // …and a 200 without those lists is not the contract: admitted amber,
    // never read as calm (the lexicon guard's cure reads them as served).
    const { rest_holds: _r, correction_holds: _c, ...bare } = holds(CLEAR)
    const { container } = await withRead(bare)
    await waitFor(() =>
      expect(container.querySelector('.escrefused')).toBeTruthy())
    expect(container.querySelector('.esccalm')).toBeNull()
  })

  it('a FAILED read is an amber admission and never the calm', async () => {
    vi.spyOn(globalThis, 'fetch').mockRejectedValue(new Error('the wire'))
    const { container } = render(
      <main className="console"><Holds cardId={CARD} /></main>,
    )
    await waitFor(() =>
      expect(container.querySelector('.escrefused')).toBeTruthy())
    expect(container.querySelector('.esccalm')).toBeNull()
  })

  it('the gated read\'s ORDINARY 401 rides the amber branch, and the '
     + 'sentence says what to do', async () => {
    const { container } = await withRead({ detail: 'nope' }, 401)
    const said = await waitFor(() => {
      const el = container.querySelector('.escrefused')
      expect(el).toBeTruthy()
      return el!.textContent!
    })
    expect(said).toContain('no operator is signed in')
    expect(container.querySelector('.esccalm')).toBeNull()
  })

  it('a 200 that is NOT the contract is admitted, never read as calm',
     async () => {
       const { container } = await withRead({ unserved: [] })
       await waitFor(() =>
         expect(container.querySelector('.escrefused')).toBeTruthy())
       expect(container.querySelector('.esccalm')).toBeNull()
     })
})

describe('the four clauses, each named as its own standing card', () => {
  it('renders every hold from the full contract', async () => {
    const { container } = await withActs()
    const text = container.textContent!
    expect(container.querySelectorAll('.esccard').length).toBe(4)
    expect(text).toContain('emergency hold')
    expect(text).toContain('audience 0')
    expect(text).toContain(NOTICE)
    expect(text).toContain(TASK)
    // the emergency hold takes the AMBER attention register and nothing
    // else does — attention, never alarm (§2.3 / §7.3).
    expect(container.querySelectorAll('.esc.high').length).toBe(1)
  })

  it('THE OVERLAY IS A HOLD ONLY WHEN THE READ SAYS SO — this surface '
     + 'keeps no copy of OVERLAY_LIVE', async () => {
    // The same overlay word, with the statespec's set narrowed: the row
    // must vanish, because the surface asks the read and not itself.
    const { container } = await withRead(
      holds({ ...CLEAR, overlay: 'contact_attempted',
              live_overlays: ['engaged'] }))
    await waitFor(() =>
      expect(container.querySelector('.esccalm')).toBeTruthy())
    // Asserted on the ROW, not on the words: the calm sentence itself
    // contains the phrase "no emergency hold", so a text assertion here
    // would fail on the correct behaviour (measured — it did).
    expect(container.querySelector('.esc.high')).toBeNull()
    expect(container.querySelector('.esccard')).toBeNull()
  })

  it('an ENGAGED overlay says why there is no act, and offers none',
     async () => {
       const { container } = await withActs(SEAT, [{}, 200],
         holds({ ...CLEAR, overlay: 'engaged' }))
       expect(container.textContent)
         .toContain('has not been rendered to the person yet')
       expect(container.querySelector('.signhold')).toBeNull()
     })

  it('an APPROVED notice says which act owns it, and offers none',
     async () => {
       const { container } = await withActs(SEAT, [{}, 200],
         holds({ ...CLEAR,
                 in_flight: [{ notice_id: NOTICE, audience_idx: 0,
                               state: 'approved' }] }))
       expect(container.textContent).toContain('recalled')
       expect(container.querySelector('.signhold')).toBeNull()
     })

  it('the live notice row says its DISPATCH is live — never that a person '
     + 'is reading it', async () => {
    // THE DOOR'S F2. This read touches `spine.notices.state` and nothing
    // in `delivery_projections`, so it knows a dispatch-machinery row
    // state and cannot know that one person opened anything.
    const { container } = await withActs()
    expect(container.textContent).toContain('this notice\'s dispatch is live')
    expect(container.textContent).not.toContain('people are reading')
  })

  it('an audience whose slot carries a LIVE NOTICE offers NO discharge and '
     + 'points at the resolve', async () => {
    // **THE DOOR'S F3 — the finding that produced a WRONG CLICK.** The
    // audience row and the notice row describe the same people four inches
    // apart, and `unserved` is what the column reads for the whole live
    // window. The old row said "this campus has not told these people and
    // has not said why not" beside `Hold to discharge the obligation`;
    // `protect.py` now refuses that act, and this holds the screen to
    // agreeing with the store rather than steering into its refusal.
    const { container } = await withActs()
    const rows = [...container.querySelectorAll('.esc')]
    const live = rows.find((r) => r.textContent!.includes('audience 1'))!
    expect(live.textContent).toContain('a notice on this slot has not '
      + 'finished')
    expect(live.textContent).not.toContain('has not told these people')
    expect(live.querySelector('.signhold')).toBeNull()
    expect(live.querySelector('.unsigned')).toBeNull()
    // and the slot with NO notice keeps its lawful act, unchanged.
    const owed = rows.find((r) => r.textContent!.includes('audience 0'))!
    expect(owed.textContent).toContain('has not told these people')
    expect(owed.textContent).toContain('Hold to discharge the obligation')
    // the act it points at is one row down and really rendered.
    expect(container.textContent).toContain('Hold to resolve the notice')
  })

  it('the audience row is PER-SLOT — a live notice on one slot says '
     + 'nothing about another', async () => {
    // The coarse reading ("any notice in flight on this card") would put
    // the withheld sentence on every slot, which is the same class of
    // false sentence pointing the other way.
    const { container } = await withActs(SEAT, [{}, 200],
      holds({ in_flight: [] }))
    const rows = [...container.querySelectorAll('.esc')]
      .filter((r) => r.textContent!.includes('audience '))
    expect(rows.length).toBe(2)
    expect(rows.every((r) => r.querySelector('.signhold') !== null))
      .toBe(true)
  })

  it('the clock act PROMISES NOTHING about the card closing', async () => {
    // THE DOOR'S F10 — "the card clears only when its last open clock
    // closes" is a necessary condition that reads at 2 AM as a sufficient
    // one, against this screen's own "IT REPORTS, IT DOES NOT PROMISE".
    const { container } = await withActs()
    expect(container.textContent)
      .toContain('the task keeps your name and your sentence')
    expect(container.textContent).not.toContain('the card clears')
  })

  it('an ENGAGED overlay says the row will OFFER ITS ACT — never that it '
     + 'clears', async () => {
    // THE DOOR'S F5. `OVERLAY_LIVE` is {engaged, contact_attempted}, so
    // the member surface's write moves engaged → contact_attempted and the
    // row does not clear, it grows a button. An operator who read the old
    // words concluded there was nothing to do and left.
    const { container } = await withActs(SEAT, [{}, 200],
      holds({ ...CLEAR, overlay: 'engaged' }))
    expect(container.textContent)
      .toContain('this row will offer its act once the member surface '
        + 'records the attempt')
    expect(container.textContent).not.toContain('this row clears when')
  })
})

describe('DON\'T 11 — asking is free; acting signs your name', () => {
  it('offers no ceremony at all when nobody is at the seat', async () => {
    const { container } = await withActs(null)
    expect(container.querySelector('.signhold')).toBeNull()
    expect(container.querySelectorAll('.unsigned').length).toBe(4)
  })

  it('names the human who will sign, on each button itself', async () => {
    const { container } = await withActs()
    const smalls = [...container.querySelectorAll('.signhold small')]
      .map((el) => el.textContent!)
    expect(smalls.length).toBe(4)
    expect(smalls.every((s) => s.includes('by Dean Rivera'))).toBe(true)
    expect(smalls.every((s) => s.includes('reason required'))).toBe(true)
  })
})

describe('§7.5 — the hold IS the ceremony, on all four acts', () => {
  const ACTS: Array<[string, string]> = [
    ['confirm the handoff', `/api/console/cards/${CARD}/handoff-confirmed`],
    ['discharge the obligation',
     `/api/console/cards/${CARD}/audiences/0/discharge`],
    ['resolve the notice', `/api/console/notices/${NOTICE}/resolve`],
    ['answer the clock', `/api/console/stale/${TASK}/resolve`],
  ]

  it.each(ACTS)('a full hold on "%s" POSTS to its own path with the '
                + 'reason and NOBODY\'S NAME', async (label, path) => {
    const { container, calls } = await withActs()
    const btn = holdFor(container, label)
    typeReason(btn, 'the matter is genuinely handled')
    fireEvent.pointerDown(btn)
    const post = await waitFor(() => {
      const c = posts(calls)[0]
      expect(c).toBeTruthy()
      return c!
    }, { timeout: HOLD_MS * 3 })
    expect(post.url).toBe(path)
    // THE LOAD-BEARING NEGATIVE: the body carries the reason and nothing
    // else — the human is the session's, and every one of these bodies
    // FORBIDS extras at the server.
    expect(JSON.parse(String(post.init!.body)))
      .toEqual({ reason: 'the matter is genuinely handled' })
    expect(String(post.init!.body)).not.toContain(SEAT.handle)
  })

  it('the reason travels AS TYPED — never a cleaned copy', async () => {
    const { container, calls } = await withActs()
    const btn = holdFor(container, 'discharge the obligation')
    typeReason(btn, '  the wing was empty  ')
    fireEvent.pointerDown(btn)
    const post = await waitFor(() => {
      const c = posts(calls)[0]
      expect(c).toBeTruthy()
      return c!
    }, { timeout: HOLD_MS * 3 })
    expect(JSON.parse(String(post.init!.body)).reason)
      .toBe('  the wing was empty  ')
  })

  it('a button with NO VISIBLE reason never arms — a ZWSP is not a '
     + 'reason', async () => {
    const { container, calls } = await withActs()
    const btn = holdFor(container, 'answer the clock')
    typeReason(btn, '​')
    fireEvent.pointerDown(btn)
    await new Promise((r) => setTimeout(r, HOLD_MS + 120))
    expect(posts(calls)).toEqual([])
  })

  it('an EARLY RELEASE commits nothing', async () => {
    const { container, calls } = await withActs()
    const btn = holdFor(container, 'confirm the handoff')
    typeReason(btn, 'she reached the line')
    fireEvent.pointerDown(btn)
    fireEvent.pointerUp(btn)
    await new Promise((r) => setTimeout(r, HOLD_MS + 120))
    expect(posts(calls)).toEqual([])
  })

  it('ENTER never commits — only a pointer-hold or a Space-hold does',
     async () => {
       const { container, calls } = await withActs()
       const btn = holdFor(container, 'resolve the notice')
       typeReason(btn, 'the outage is over')
       fireEvent.keyDown(btn, { key: 'Enter' })
       fireEvent.keyUp(btn, { key: 'Enter' })
       await new Promise((r) => setTimeout(r, HOLD_MS + 120))
       expect(posts(calls)).toEqual([])
       fireEvent.keyDown(btn, { key: ' ' })
       await waitFor(() => expect(posts(calls).length).toBe(1),
                     { timeout: HOLD_MS * 3 })
     })

  it('the ring is EXEMPT from reduced motion — deliberation is not '
     + 'decoration', async () => {
    const { container } = await withActs()
    expect(container.querySelectorAll('.holdring[data-safety-motion]')
      .length).toBe(4)
    expect(HOLD_MS).toBe(900)
  })
})

describe('§7.3 — a refused act shows the SERVER\'s sentence and the hold '
         + 'STAYS', () => {
  it('renders the refusal whole and leaves the row standing', async () => {
    const { container, calls } = await withActs(
      SEAT,
      [{ detail: 'audience 0 is already \'served\'' }, 409])
    const btn = holdFor(container, 'discharge the obligation')
    typeReason(btn, 'nobody in the building')
    fireEvent.pointerDown(btn)
    await waitFor(() => expect(posts(calls).length).toBe(1),
                  { timeout: HOLD_MS * 3 })
    const said = await waitFor(() => {
      const el = container.querySelector('.escact .refused')
      expect(el).toBeTruthy()
      return el!.textContent!
    })
    expect(said).toContain('already')
    expect(container.textContent).toContain('audience 0')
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
    'the holds read: %s', async (_leg, body, status, shown) => {
      const { container } = await withRead(body, status)
      await waitFor(() =>
        expect(container.querySelector('.escrefused')).toBeTruthy())
      const said = container.querySelector('.escrefused')!.textContent
      expect(said).toContain(shown)
      expect(said).not.toContain('[object Object]')
    })
})

// ── G-LS-1 · the ride-back ask's hold (maker 4696, 2026-09-30) ──────────────
//
// The holds read gains a seventh list, `ride_back` (plan v2 §3; PR-135): the
// ask that holds the card's attestation, in raw codes. This surface renders
// no row for it yet — its words are the founder's to seat (FF-D) — so, as
// with `rest_holds` and `correction_holds` (door 4613 A1), a card it holds
// is never read as calm: the panel stays SILENT. It fails first, before the build:
// the read's shape check ignores the list, `clear` omits it, and the calm
// sentence renders. σ: `ride_back.length` dropped from `clear`.
describe('the ride-back ask — a holding ask is never read as calm', () => {
  it('a card whose ride_back list is NOT empty renders no calm sentence',
     async () => {
       const { container } = await withRead({
         ...holds(CLEAR),
         ride_back: [{
           ask_id: 'cccccccc-0000-4000-8000-000000000001',
           state: 'sent',
           answer: null,
           why: null,
           unsent_until: null,
           window_ends_at: new Date(Date.now() + 72 * 3600000).toISOString(),
         }],
       })
       await waitFor(() =>
         expect(container.querySelector('section.holds')).toBeTruthy())
       expect(container.querySelector('.escrefused')).toBeNull()
       expect(container.querySelector('.esccalm')).toBeNull()
     })
})

// ── TERM-1 · a correction hold is SAID (doors 5060 and 5061 A4, 2026-10-12) ──
//
// Since TERM-1 the read carries correction holds on ANY base, and the
// terminal organ holds a card on them. The panel used to stay silent there:
// never calm, but never saying why. One line now names the hold, in the
// console's voice and marked "DRAFT, not locked" (ruling 147) until he locks
// or strikes it; no id, no person, no count. A card going back to triage
// (`returns_to_triage`) owes no confession through it, so it says nothing.
// σ: the line removed — the first case reds at its text.
//
// ROUND 3 (doors 5060 A1 / 5061 A4): the line was shown for every hold, and
// it is untrue once the confession has ended — a reach-stage hold waits for a
// PERSON — and untrue on a reopened card before any correction is issued (an
// id-less `awaiting_confession`, or `reopen_not_sealed`). The confession line
// now shows only for the confession-stage words with a correction behind
// them; a second DRAFT line names the reach stage; a pre-correction reopen
// stays silent, never calm. The first case's fixture gains the correction id
// the read really serves. σ: the stage filter dropped — the reach case reds.
const CORRECTION = 'dddddddd-0000-4000-8000-000000000001'
// ROUND 4 (door 5084 A4): every hold this read counts is a HARM correction.
const CONFESSION_LINE =
  'A harm correction on this card waits for its confession.'
const REACH_LINE =
  'A harm correction on this card waits for a person to be reached.'
// ROUND 4 (door 5084 B1, B2): two words no stage line is true of — a
// correction the record cannot read (no confession can clear it) and a
// confession whose harmed set cannot be read (no person to reach) — take the
// stage-neutral line, the 409's own clause. σ: either word back in a stage set.
const NEUTRAL_LINE = 'A harm correction on this card is not yet made right.'
// ROUND 6 (ruling 267, 2026-10-13): the founder LOCKED the three lines as
// rendered, so they carry no DRAFT mark any more. Every count of the mark on
// a card showing only these lines is 0 (it was 1); the face case asserts the
// mark is gone. A new DRAFT sentence an act adds carries its own mark.
// σ: the mark put back beside the seated lines.
describe('TERM-1 — a correction hold says why the card holds', () => {
  it('names the hold in one seated line, with no DRAFT mark, never calm',
     async () => {
       const { container, findByText, queryAllByText } = await withRead(
         holds({ ...CLEAR,
                 correction_holds: [{ reason: 'awaiting_confession',
                                      correction_event_id: CORRECTION }] }))
       expect(await findByText(
         'A harm correction on this card waits for its confession.'))
         .toBeTruthy()
       expect(queryAllByText('DRAFT, not locked')).toHaveLength(0)
       expect(container.querySelector('.esccalm')).toBeNull()
       expect(container.querySelector('.escrefused')).toBeNull()
     })

  it('a card going back to TRIAGE owes no confession: no line, no calm',
     async () => {
       const { container, queryByText, queryAllByText } = await withRead(
         holds({ ...CLEAR,
                 correction_holds: [{ reason: 'returns_to_triage' }] }))
       await waitFor(() =>
         expect(container.querySelector('section.holds')).toBeTruthy())
       expect(queryByText(
         'A harm correction on this card waits for its confession.'))
         .toBeNull()
       // round 5 (door 5084 r2 A1): no neutral line and no mark either
       expect(queryByText(NEUTRAL_LINE)).toBeNull()
       expect(queryAllByText('DRAFT, not locked')).toHaveLength(0)
       expect(container.querySelector('.esccalm')).toBeNull()
     })

  it('a REACH-stage hold says a person waits to be reached, never the '
     + 'confession', async () => {
       const { container, findByText, queryByText, queryAllByText } =
         await withRead(holds({ ...CLEAR, correction_holds: [
           { reason: 'last_inch_open', correction_event_id: CORRECTION }] }))
       expect(await findByText(REACH_LINE)).toBeTruthy()
       expect(queryByText(CONFESSION_LINE)).toBeNull()
       expect(queryAllByText('DRAFT, not locked')).toHaveLength(0)
       expect(container.querySelector('.esccalm')).toBeNull()
     })

  it('a reopen with NO correction yet asserts none: no line, no calm',
     async () => {
       for (const held of [
         [{ reason: 'awaiting_confession', correction_event_id: null }],
         [{ reason: 'reopen_not_sealed', correction_event_id: null }]]) {
         const { container, queryByText, queryAllByText, unmount } =
           await withRead(holds({ ...CLEAR, correction_holds: held }))
         await waitFor(() =>
           expect(container.querySelector('section.holds')).toBeTruthy())
         expect(queryByText(CONFESSION_LINE)).toBeNull()
         expect(queryByText(REACH_LINE)).toBeNull()
         // round 5 (door 5084 r2 A1): no neutral line and no mark either
         expect(queryByText(NEUTRAL_LINE)).toBeNull()
         expect(queryAllByText('DRAFT, not locked')).toHaveLength(0)
         expect(container.querySelector('.esccalm')).toBeNull()
         unmount()
         vi.restoreAllMocks()
       }
     })

  for (const word of ['correction_unreadable', 'reach_unreadable']) {
    it(`${word} alone says the stage-neutral line, no stage line, no mark`,
       async () => {
         const { container, findByText, queryByText, queryAllByText } =
           await withRead(holds({ ...CLEAR, correction_holds: [
             { reason: word, correction_event_id: null }] }))
         expect(await findByText(NEUTRAL_LINE)).toBeTruthy()
         expect(queryByText(CONFESSION_LINE)).toBeNull()
         expect(queryByText(REACH_LINE)).toBeNull()
         expect(queryAllByText('DRAFT, not locked')).toHaveLength(0)
         expect(container.querySelector('.esccalm')).toBeNull()
       })
  }

  // ROUND 4 (door 5084 A1): a human sentence is never uppercased
  // (DESIGN.md §3.2, §3.1 L5). Each line sits in `div.escmeta` inside an
  // `.esc` row, as this panel's sibling rows do, never in the machine-voice
  // `.escwhat`; the mark is `p.exportnote`, as `Ledger.tsx` wears it.
  // σ: a line back in `.escwhat`, or the mark back in a `div`.
  it('each line wears the sibling rows\' face, and carries no mark',
     async () => {
       const { findByText, queryAllByText } = await withRead(
         holds({ ...CLEAR, correction_holds: [
           { reason: 'awaiting_confession', correction_event_id: CORRECTION },
           { reason: 'last_inch_open', correction_event_id: CORRECTION },
           { reason: 'correction_unreadable', correction_event_id: null }] }))
       for (const line of [CONFESSION_LINE, REACH_LINE, NEUTRAL_LINE]) {
         const el = await findByText(line)
         expect(el.tagName).toBe('DIV')
         expect(el.className).toBe('escmeta')
         expect(el.closest('.esc')).toBeTruthy()
         expect(el.closest('.escwhat')).toBeNull()
       }
       expect(queryAllByText('DRAFT, not locked')).toHaveLength(0)
     })

  // ROUND 4 (door 5084 A2): the both-lines state carries ONE mark, never
  // none and never two. σ: the mark gated on a contrived condition.
  it('a confession-stage and a reach-stage hold together: both lines, no '
     + 'mark', async () => {
       const { findByText, queryAllByText } = await withRead(
         holds({ ...CLEAR, correction_holds: [
           { reason: 'correction_not_sealed', correction_event_id: null },
           { reason: 'unreached', correction_event_id: CORRECTION }] }))
       expect(await findByText(CONFESSION_LINE)).toBeTruthy()
       expect(await findByText(REACH_LINE)).toBeTruthy()
       expect(queryAllByText('DRAFT, not locked')).toHaveLength(0)
     })

  // Door 5060 A6 (P3): the panel reads `h.reason` off each item, and the
  // shape check looked only at the list. σ: the item check dropped.
  it('a correction hold that is not an OBJECT is admitted amber, never '
     + 'thrown at render', async () => {
       const { container } = await withRead(
         { ...holds(CLEAR), correction_holds: [null] })
       await waitFor(() =>
         expect(container.querySelector('.escrefused')).toBeTruthy())
       expect(container.querySelector('.esccalm')).toBeNull()
     })
})

// ── TERM-1 round 6 · a seat opens the last inch (item 42; ruling 265) ──────
//
// `never_sent`, `no_last_inch` and `reach_unreadable` hold people the machine
// never tasks; since round 6 a seat opens their last inch from this card,
// posting a reason to `/notices/{id}/last-inch/{word}`, and walks each
// person on the escalations surface. The act's words are build-authored and
// DRAFT (ruling 259 class 3): its row carries the mark, once. A hold with its
// own performer (`last_inch_open`, `unreached`) or with no notice offers no
// act; no seat, no ceremony. σ: the act dropped — the first case reds.
describe('TERM-1 round 6 — a seat opens the last inch the machine never will',
         () => {
  const OPEN = (reason: string, notice: string | null = NOTICE) =>
    holds({ ...CLEAR, correction_holds: [
      { reason, correction_event_id: CORRECTION, notice_id: notice,
        people: 1 }] })

  it('a never_sent hold offers the act, marked DRAFT once, and POSTS the '
     + 'reason to its own path', async () => {
       const { container, calls, queryAllByText } =
         await withActs(SEAT, [{ opened: 1 }, 200], OPEN('never_sent'))
       expect(queryAllByText('DRAFT, not locked')).toHaveLength(1)
       const btn = holdFor(container, 'open the last inch')
       typeReason(btn, 'I will walk to them at the hall desk')
       fireEvent.pointerDown(btn)
       const post = await waitFor(() => {
         const c = posts(calls)[0]
         expect(c).toBeTruthy()
         return c!
       }, { timeout: HOLD_MS * 3 })
       expect(post.url)
         .toBe(`/api/console/notices/${NOTICE}/last-inch/never_sent`)
       expect(JSON.parse(String(post.init!.body)))
         .toEqual({ reason: 'I will walk to them at the hall desk' })
     })

  it('no act where the hold has its own performer, or no notice', async () => {
    for (const body of [OPEN('last_inch_open'), OPEN('unreached'),
                        OPEN('no_last_inch', null)]) {
      const { container, queryAllByText, unmount } =
        await withActs(SEAT, [{}, 200], body)
      expect([...container.querySelectorAll('.signhold')]
        .some((el) => el.textContent!.includes('open the last inch')))
        .toBe(false)
      expect(queryAllByText('DRAFT, not locked')).toHaveLength(0)
      unmount()
      vi.restoreAllMocks()
    }
  })

  it('no seat, no ceremony: the row asks the seat to sign in', async () => {
    const { container } = await withActs(null, [{}, 200],
                                         OPEN('reach_unreadable'))
    expect(container.querySelector('.signhold')).toBeNull()
    expect([...container.querySelectorAll('.unsigned')]
      .some((el) => el.textContent!.includes('open the last inch')))
      .toBe(true)
  })
})

// ── TERM-1 round 7 · the act row says what it does (door 5084 r4) ──────────
//
// B2: the lead promised "each person this confession never reached"; the act
// opens only the people its own hold stands on, and a tied `reach_unreadable`
// cannot say they were never reached. Each row now leads with what is true of
// it and says, in DRAFT words, which hold it answers, so two rows differ. A1:
// the mark is pinned once per row, with a seat or without. A3: the opener's
// name and sentence live in the record's seal, not on the task. A5: a hold
// with no one behind it offers no act the store would refuse.
describe('TERM-1 round 7 — the last-inch row says which hold it answers',
         () => {
  const ROWS = (...hs: [string, number][]) =>
    holds({ ...CLEAR, correction_holds: hs.map(([reason, people]) => (
      { reason, correction_event_id: CORRECTION, notice_id: NOTICE,
        people })) })
  const WHICH = {
    never_sent: 'For the people whose notice was withdrawn before it was sent.',
    no_last_inch: 'For the people with no delivery of this notice on record.',
    reach_unreadable: 'For the people the correction names; the record '
      + 'cannot say whether they were reached.',
  }

  it('leads with what is true of the row, and keeps the record\'s word',
     async () => {
       const { container } = await withActs(SEAT, [{}, 200],
                                            ROWS(['never_sent', 1]))
       const text = container.textContent!
       expect(text).toContain(
         'Opens one task for each person this hold stands on.')
       expect(text).not.toContain('never reached')
       expect(text).toContain('the record keeps your name and your sentence')
       expect(text).not.toContain('the tasks keep')
     })

  it('two holds, two rows, each naming its own hold and marked once',
     async () => {
       const { container, queryAllByText } = await withActs(
         SEAT, [{}, 200], ROWS(['never_sent', 1], ['no_last_inch', 2]))
       expect(queryAllByText('DRAFT, not locked')).toHaveLength(2)
       const rows = [...container.querySelectorAll('.esc')]
         .filter((el) => el.textContent!.includes('open the last inch'))
       expect(rows).toHaveLength(2)
       expect(rows[0].textContent).toContain(WHICH.never_sent)
       expect(rows[0].textContent).not.toContain(WHICH.no_last_inch)
       expect(rows[1].textContent).toContain(WHICH.no_last_inch)
       expect(rows[1].textContent).not.toContain(WHICH.never_sent)
     })

  it('a reach_unreadable row says the record cannot say who was reached',
     async () => {
       const { container } = await withActs(SEAT, [{}, 200],
                                            ROWS(['reach_unreadable', 1]))
       expect(container.textContent).toContain(WHICH.reach_unreadable)
     })

  it('no seat: the sign-in row still carries the mark, once', async () => {
    const { queryAllByText } = await withActs(null, [{}, 200],
                                              ROWS(['reach_unreadable', 1]))
    expect(queryAllByText('DRAFT, not locked')).toHaveLength(1)
  })

  it('a hold with no one behind it offers no act', async () => {
    const { container, queryAllByText } = await withActs(
      SEAT, [{}, 200], ROWS(['reach_unreadable', 0]))
    expect([...container.querySelectorAll('.signhold')]
      .some((el) => el.textContent!.includes('open the last inch')))
      .toBe(false)
    expect(queryAllByText('DRAFT, not locked')).toHaveLength(0)
  })
})
