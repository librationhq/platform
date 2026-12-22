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
 *      (2026-09-30, EM-1, the founder's ruling 126: for a TEXTED card
 *      `engaged` HAS a human act — a named human's own recorded contact
 *      attempt — witnessed by H-1 and H-2 at this file's foot; a web card
 *      keeps the sentence above.)
 */
import { fireEvent, render, waitFor } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { HOLD_MS, Holds } from './Holds'
import { SessionEnds } from './session'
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
     + '4613 A1) — renders an explicit hold card', async () => {
    const rest = {
      notice_id: NOTICE, state: 'withdrawn', reason: 'recall_in_flight' }
    const corr = {
      correction_event_id: null, notice_id: NOTICE,
      reason: 'last_inch_open', people: 2 }
    for (const held of [{ rest_holds: [rest] },
                        { correction_holds: [corr] }]) {
      const { container, unmount } = await withRead(
        holds({ ...CLEAR, ...held }))
      await waitFor(() =>
        expect(container.querySelector('section.holds')).toBeTruthy())
      expect(container.querySelector('.esccalm')).toBeNull()
      expect(container.querySelector('.esccard')).toBeTruthy()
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

  it('a card a member\'s waiting alarm holds is never read as calm '
     + '(issue 690, R4) — renders an explicit waiting-alarm card', async () => {
    // The read says her alarm waits in the web door's queue and the seat's
    // close is refused for it; the panel renders an explicit amber status
    // card (never calm, never an emergency-overlay hold, never an admission).
    const { container } = await withRead(
      holds({ ...CLEAR, alarm_waiting: true }))
    await waitFor(() =>
      expect(container.querySelector('section.holds')).toBeTruthy())
    expect(container.querySelector('.esccalm')).toBeNull()
    expect(container.querySelector('.esccard')).toBeTruthy()
    expect(container.querySelector('.escrefused')).toBeNull()
    expect(container.textContent).toContain('alarm_waiting')
    expect(container.textContent).not.toContain('emergency overlay · the hold is live')
    expect(container.textContent).not.toMatch(/Nothing holds this card open/)
  })

  it('with no alarm waiting the panel is as it was: calm over a clear read',
     async () => {
    for (const read of [holds({ ...CLEAR, alarm_waiting: false }),
                        holds(CLEAR)]) {
      const { container, unmount } = await withRead(read)
      await waitFor(() =>
        expect(container.querySelector('.esccalm')).toBeTruthy())
      expect(container.querySelector('.esccard')).toBeNull()
      expect(container.querySelector('.escrefused')).toBeNull()
      unmount()
      vi.restoreAllMocks()
    }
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
       // (J6 round 2: the fixture gains `unrendered_web: true` — the row's
       // attempt promise is now for a web report alone, and this case's
       // card was always one.)
       const { container } = await withActs(SEAT, [{}, 200],
         { ...holds({ ...CLEAR, overlay: 'engaged' }), unrendered_web: true,
           unrendered_minutes: 2 })
       // ~~.toContain('has not been rendered to the person yet')~~ —
       // re-pinned 2026-10-11 (J6, ruling 246): that sentence is false once
       // a named human's attempt can move a never-rendered web card; the
       // minimum true one replaces it, and the act stays absent while the
       // read does not open it.
       // (re-pinned 2026-10-12, J6 round 4, door 5042's round-3 A3: his
       // ratified "Shown a better door" (lexicon.ts, A35-RAT) names the
       // render; ~~'The page has not confirmed the guidance'~~.)
       expect(container.textContent)
         .toContain('The page has not confirmed it showed a better door.')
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
    // (J6 round 2: the fixture gains `unrendered_web: true`, as above.)
    const { container } = await withActs(SEAT, [{}, 200],
      { ...holds({ ...CLEAR, overlay: 'engaged' }), unrendered_web: true,
        unrendered_minutes: 2 })
    // ~~.toContain('this row will offer its act once the member surface '
    // + 'records the attempt')~~ — re-pinned 2026-10-11 (J6, ruling 246):
    // false for a web card whose page never confirms; the row now says when
    // a named human's own attempt opens, and still never that it clears.
    // ~~.toContain('after 2 minutes a named human may record their own '
    // + 'attempt here')~~ — re-pinned 2026-10-12 (J6 round 3, door 5042's
    // A3): the sentence now says from when the minutes run.
    // (re-pinned 2026-10-12, J6 round 4, door 5042's round-3 A5: the
    // anchor is his Ledger word; ~~'From 2 minutes after the report arrived,
    // a named human may record their own attempt here.'~~)
    expect(container.textContent)
      .toContain('From 2 minutes after this case opened, a named human '
        + 'may record their own attempt here.')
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

// ── EM-1 · a TEXTED emergency's human act (the founder's ruling 126; the
// witness maker 4765, 2026-09-30; EM-1 plan v2 §5.5) ─────────────────────────
//
// A person who TEXTED a danger word has no deflection any surface can
// render, so on her card both incumbent sentences of the overlay row are
// false: at `engaged` no member surface will ever record the attempt, and
// at `contact_attempted` no deflection was rendered. Ruling 126 gives a
// named human their OWN recorded attempt, after which the incumbent
// confirmation applies unchanged. The read says the card is texted
// (`sms_only`, plan v2 §1.7), and these two hold the row to it. Each fails
// first at `holdFor` (no "record your attempt" button) before the build.
// The sabotage the builder runs: the texted branch of `OverlayRow` removed.
const TEXTED = (overlay: string) =>
  ({ ...holds({ ...CLEAR, overlay }), sms_only: true }) as CardHolds

describe('a TEXTED emergency — a named person logs an attempt of their own', () => {
  it('H-1 at ENGAGED: the attempt is the one act, and it posts the reason '
     + 'alone to its own path', async () => {
    const { container, calls } = await withActs(SEAT, [{}, 200],
      TEXTED('engaged'))
    const btn = holdFor(container, 'record your attempt')
    const acts = [...container.querySelectorAll('.signhold')]
      .map((el) => el.textContent!)
    expect(acts.some((t) => t.includes('confirm the handoff'))).toBe(false)
    expect(container.textContent)
      .not.toContain('member surface records the attempt')
    // ~~expect(container.textContent!.split('DRAFT, not locked').length
    // - 1).toBe(1)~~ — 2026-10-13: the founder's ruling 267 seated W-1
    // to W-8 as rendered and took the mark off them at this landing, so
    // the texted row at `engaged` carries NO "DRAFT, not locked".
    expect(container.textContent!.split('DRAFT, not locked').length - 1)
      .toBe(0)
    // 2026-10-12 (door 5078's A1, A2 and A3): W-1 asks for the operator's
    // OWN attempt, keeps its two scope claims in their exact scope ("this
    // panel", "this console"), and runs no sentence past 20 words; W-7 is
    // split at its semicolon. Each is the row's whole text, verbatim.
    expect([...container.querySelectorAll('.escmeta')]
      .map((el) => el.textContent)).toContain(
      'This person reported by text. This panel shows no number for them, '
      + 'and nothing on this console can call or text them. If you try to '
      + 'reach them by your campus\'s own means, record here what you tried '
      + 'and what happened. Then the handoff can be confirmed.')
    expect([...container.querySelectorAll('.wmeta')]
      .map((el) => el.textContent)).toContain(
      'your record of what was tried — never a claim that anyone was '
      + 'reached. The emergency hold stays until a named human confirms '
      + 'the handoff')
    typeReason(btn, 'rang back from the campus desk; no answer')
    fireEvent.pointerDown(btn)
    const post = await waitFor(() => {
      const c = posts(calls)[0]
      expect(c).toBeTruthy()
      return c!
    }, { timeout: HOLD_MS * 3 })
    expect(post.url).toBe(`/api/console/cards/${CARD}/contact-attempted`)
    expect(JSON.parse(String(post.init!.body)))
      .toEqual({ reason: 'rang back from the campus desk; no answer' })
  })

  it('H-2 at CONTACT_ATTEMPTED: both acts, and no word of a rendered '
     + 'deflection', async () => {
    const { container, queryAllByText } = await withActs(SEAT, [{}, 200],
      TEXTED('contact_attempted'))
    holdFor(container, 'record your attempt')
    holdFor(container, 'confirm the handoff')
    expect(container.textContent).not.toContain('the deflection was rendered')
    // ~~2026-10-12 (door 5078's A5): at `contact_attempted` the row's draft
    // sentence W-2 renders, and so does ruling 147's mark, once — a mark
    // gated to `engaged` alone would leave W-2 and both acts unmarked.~~
    // (struck 2026-10-13, door 5079's A3: superseded by the lines below.)
    // ~~expect(queryAllByText('DRAFT, not locked')).toHaveLength(1)~~ —
    // 2026-10-13: seated by his ruling 267, W-2 renders with NO mark at
    // `contact_attempted` either, in any text node of the panel.
    expect(queryAllByText('DRAFT, not locked')).toHaveLength(0)
    expect(container.textContent).not.toContain('DRAFT, not locked')
    expect(container.textContent).toContain(
      'A named human recorded an attempt to reach this person.')
  })

  // 2026-10-13 (doors 5077's and 5078's A1, round 3): the founder's ruling
  // 267 seated W-1 to W-8 as rendered. Each is pinned WHOLE here, as the
  // row renders it (W-5 with the fixture seat's name, W-8 inside the
  // `Unsigned` act's own words), on the one state that renders it — so a
  // drift of any word of a seated sentence reds. Door 5078's round-3
  // captures are the bytes these strings were copied from.
  const SEATED = {
    W1: 'This person reported by text. This panel shows no number for '
      + 'them, and nothing on this console can call or text them. If you '
      + 'try to reach them by your campus\'s own means, record here what '
      + 'you tried and what happened. Then the handoff can be confirmed.',
    W2: 'A named human recorded an attempt to reach this person. A named '
      + 'human confirms the person reached the emergency channel — or '
      + 'records another attempt.',
    W3: 'What was tried, by what means, and what happened — in your '
      + 'words. Not their number or name.',
    W4: 'Hold to record your attempt',
    W5: 'recorded by Dean Rivera · reason required · sealed',
    W6: 'Your attempt is sealed in your name.',
    W7: 'your record of what was tried — never a claim that anyone was '
      + 'reached. The emergency hold stays until a named human confirms '
      + 'the handoff',
    W8: 'Asking is free; acting signs your name. Sign in to record a '
      + 'contact attempt.',
  }

  it('S-1 at ENGAGED with a seat: W-1 and W-3 to W-7, each whole as '
     + 'rendered', async () => {
    const { container } = await withActs(SEAT, [{}, 200], TEXTED('engaged'))
    const btn = holdFor(container, 'record your attempt')
    const weight = container.querySelector(`#weight-attempt-${CARD}`)!
    expect(container.querySelector('.esc .escmeta')!.textContent)
      .toBe(SEATED.W1)
    expect(container.querySelector(`label[for="hold-attempt-${CARD}"]`)!
      .textContent).toBe(SEATED.W3)
    expect(btn.childNodes[0].textContent).toBe(SEATED.W4)
    expect(btn.querySelector('small')!.textContent).toBe(SEATED.W5)
    expect(weight.querySelector('b')!.textContent).toBe(SEATED.W6)
    expect(weight.querySelector('.wmeta')!.textContent).toBe(SEATED.W7)
  })

  it('S-2 at CONTACT_ATTEMPTED: W-2 whole as rendered', async () => {
    const { container } = await withActs(SEAT, [{}, 200],
      TEXTED('contact_attempted'))
    expect(container.querySelector('.esc .escmeta')!.textContent)
      .toBe(SEATED.W2)
  })

  it('S-3 at ENGAGED with no seat: W-8 whole as rendered', async () => {
    const { container } = await withActs(null, [{}, 200],
      TEXTED('engaged'))
    expect([...container.querySelectorAll('p.unsigned')]
      .map((el) => el.textContent)).toEqual([SEATED.W8])
  })
})

// ── J6 · a WEB card with no render confirmation from its page (the founder's
// ruling 246; maker 4956, 2026-10-11) ───────────────────────────────────────
//
// Past the provisional clock the read opens a named human's own attempt on
// such a card (`attempt_open`, `sms_only` false), and the row must offer it
// exactly as on a texted card — never the texted card's words, never a
// rendered deflection that did not happen. Written before the row's web
// branch; the sabotage the builder names: `attemptable` read as `smsOnly`
// alone (both fail at `holdFor`). NOT RUN by its maker: the brief allowed
// no web test run, and this worktree carries no `node_modules`.
const UNRENDERED = (overlay: string) =>
  ({ ...holds({ ...CLEAR, overlay }), attempt_open: true,
     unrendered_web: true, unrendered_minutes: 2 }) as CardHolds

describe('a WEB card whose page never confirmed — a named human records '
         + 'their own attempt', () => {
  it('J6-H1 at ENGAGED: the attempt is the one act, the mark once, and no '
     + 'word that she texted', async () => {
    const { container, calls } = await withActs(SEAT, [{}, 200],
      UNRENDERED('engaged'))
    const btn = holdFor(container, 'record your attempt')
    const acts = [...container.querySelectorAll('.signhold')]
      .map((el) => el.textContent!)
    expect(acts.some((t) => t.includes('confirm the handoff'))).toBe(false)
    // (re-pinned 2026-10-12, J6 round 4, door 5042's round-3 A3: his
    // ratified "Shown a better door" (lexicon.ts, A35-RAT) names the
    // render; ~~'The page has not confirmed the guidance'~~.)
    expect(container.textContent)
      .toContain('The page has not confirmed it showed a better door.')
    expect(container.textContent).not.toContain('reported by text')
    expect(container.textContent!.split('DRAFT, not locked').length - 1)
      .toBe(1)
    typeReason(btn, 'rang the campus desk line back; no answer')
    fireEvent.pointerDown(btn)
    const post = await waitFor(() => {
      const c = posts(calls)[0]
      expect(c).toBeTruthy()
      return c!
    }, { timeout: HOLD_MS * 3 })
    expect(post.url).toBe(`/api/console/cards/${CARD}/contact-attempted`)
  })

  it('J6-H2 at CONTACT_ATTEMPTED: both acts, the recorded attempt named, '
     + 'and no word of a rendered deflection', async () => {
    const { container, queryAllByText } = await withActs(SEAT, [{}, 200],
      UNRENDERED('contact_attempted'))
    holdFor(container, 'record your attempt')
    holdFor(container, 'confirm the handoff')
    // (J6 round 4, door 5042's round-3 A2: the mark at contact_attempted
    // with the attempt open, ruling 147's failure mode; EM-1's H-2 holds it
    // for a texted card.)
    expect(queryAllByText('DRAFT, not locked')).toHaveLength(1)
    expect(container.textContent)
      .toContain('A named human recorded an attempt to reach this person')
    expect(container.textContent).not.toContain('the deflection was rendered')
  })
})

// ── J6 round 2 · the render that comes after the attempt (doors 4992 A1 and
// 4993 A4; maker 4956, 2026-10-11) — NOT RUN by its maker, as above ─────────
describe('a WEB card whose page confirmed AFTER the recorded attempt', () => {
  it('J6-H3 says the render came after the attempt, marked, with the '
     + 'confirmation and no attempt', async () => {
    const { container } = await withActs(SEAT, [{}, 200],
      { ...holds({ ...CLEAR, overlay: 'contact_attempted' }),
        rendered_after_attempt: true } as CardHolds)
    // (re-pinned 2026-10-12, J6 round 4, door 5042's round-3 A3: his
    // ratified "Shown a better door" (lexicon.ts, A35-RAT) names the
    // render; ~~the earlier pin, which said the page 'confirmed' it after the attempt~~.)
    expect(container.textContent)
      .toContain('The page showed a better door after the attempt was '
        + 'recorded.')
    expect(container.textContent!.split('DRAFT, not locked').length - 1)
      .toBe(1)
    holdFor(container, 'confirm the handoff')
    const acts = [...container.querySelectorAll('.signhold')]
      .map((el) => el.textContent!)
    expect(acts.some((t) => t.includes('record your attempt'))).toBe(false)
  })
})

// ── J6 round 2 · a card of another channel (doors 4992 A3 and 4993 A7;
// maker 4956) — NOT RUN by its maker, as above ─────────────────────────────
describe('an ENGAGED card that is neither texted nor a web report', () => {
  it('J6-H4 says no attempt can be recorded for its channel, marked, and '
     + 'offers none', async () => {
    const { container } = await withActs(SEAT, [{}, 200],
      holds({ ...CLEAR, overlay: 'engaged' }))
    expect(container.textContent)
      .toContain('No attempt can be recorded here for this channel.')
    expect(container.textContent)
      .not.toContain('may record their own attempt here')
    expect(container.textContent!.split('DRAFT, not locked').length - 1)
      .toBe(1)
    expect(container.querySelector('.signhold')).toBeNull()
  })
})

// ── J6 round 2 · the minutes are the read's (door 4992 A5; maker 4956) —
// NOT RUN by its maker, as above ────────────────────────────────────────────
describe('the engaged web row reads its minutes from the holds read', () => {
  it('J6-H5 renders the served minutes, never a literal', async () => {
    const { container } = await withActs(SEAT, [{}, 200],
      { ...holds({ ...CLEAR, overlay: 'engaged' }), unrendered_web: true,
        unrendered_minutes: 7 } as CardHolds)
    // (re-pinned 2026-10-12, J6 round 3, door 5042's A3: the anchored
    // sentence; ~~'after 7 minutes a named human may record their own
    // attempt here'~~ and ~~'after 2 minutes'~~.)
    // (re-pinned 2026-10-12, J6 round 4, door 5042's round-3 A5;
    // ~~'From 7 minutes after the report arrived, …'~~)
    expect(container.textContent)
      .toContain('From 7 minutes after this case opened, a named human '
        + 'may record their own attempt here.')
    expect(container.textContent).not.toContain('From 2 minutes')
  })
})

// ── J6 round 3 · the web row's counterpart to the texted row's W-1 (door
// 5042's A3; maker 4956, 2026-10-12) ────────────────────────────────────────
describe('an ENGAGED web card whose page has not confirmed', () => {
  it('J6-H6 says how anyone could reach the person, never that she texted',
     async () => {
       const { container } = await withActs(SEAT, [{}, 200],
         { ...holds({ ...CLEAR, overlay: 'engaged' }), unrendered_web: true,
           unrendered_minutes: 2 } as CardHolds)
       expect(container.textContent)
         .toContain('This person reported on the web. This panel shows no way '
           + 'to reach them, and nothing on this console can call, text or '
           + 'write to them.')
       // (J6 round 4, door 5042's round-3 A1 and door 5078's A2: the third
       // sentence follows W-1's tightening — the operator's OWN attempt.)
       expect(container.textContent)
         .toContain('If you try to reach them by your campus\'s own means, '
           + 'record here what you tried and what happened.')
       expect(container.textContent).not.toContain('reported by text')
     })
})

// ── J6 round 3 · the minutes are never "undefined" (door 5041's A5; maker
// 4956, 2026-10-12) ─────────────────────────────────────────────────────────
describe('an engaged web row whose read carries no minutes', () => {
  it('J6-H7 never prints "undefined", and keeps the true half', async () => {
    const { container } = await withActs(SEAT, [{}, 200],
      { ...holds({ ...CLEAR, overlay: 'engaged' }),
        unrendered_web: true } as CardHolds)
    expect(container.textContent).not.toContain('undefined')
    // (re-pinned 2026-10-12, J6 round 4, door 5042's round-3 A3: his
    // ratified "Shown a better door" (lexicon.ts, A35-RAT) names the
    // render; ~~'The page has not confirmed the guidance.'~~.)
    expect(container.textContent)
      .toContain('The page has not confirmed it showed a better door.')
  })
})

// ── J6 round 4 · the clock task's kicker is true of a handoff task (door
// 5042's round-3 A8; maker 4956, 2026-10-12) ────────────────────────────────
describe('an open handoff_unconfirmed task', () => {
  it('J6-H8 says the handoff went unconfirmed past its clock, marked; other '
     + 'clocks keep their kicker', async () => {
    const { container, queryAllByText } = await withActs(SEAT, [{}, 200],
      holds({ ...CLEAR, open_tasks: [
        { task_id: TASK, kind: 'handoff_unconfirmed',
          opened_at: new Date(Date.now() - 3 * 60000).toISOString() },
        { task_id: 'bbbbbbbb-0000-4000-8000-000000000002', kind: 'waiting_card',
          opened_at: new Date(Date.now() - 3 * 3600000).toISOString() }] }))
    const kicks = [...container.querySelectorAll('.esckick')]
      .map((el) => el.textContent!)
    // (re-pinned 2026-10-12, J6 round 5, door 5042's round-4 B1: the row
    // cannot read whether the handoff was confirmed since, so the kicker
    // says only what opened the task, in the past tense; ~~'escalation · the
    // handoff is unconfirmed past its clock'~~.)
    expect(kicks).toContain('escalation · the handoff went unconfirmed past '
      + 'its clock')
    expect(kicks).toContain('escalation · the clock noticed silence')
    expect(queryAllByText('DRAFT, not locked')).toHaveLength(1)
    // (J6 round 5, door 5042's round-4 A2: the answer's reason box is true
    // of this kind too; other clocks keep the incumbent question.)
    const wells = [...container.querySelectorAll('.reasonlabel')]
      .map((el) => el.textContent!)
    expect(wells).toContain('What you did after the handoff went unconfirmed, '
      + 'in your words')
    expect(wells).toContain('What you did about the silence, in your words')
    // (J6 round 5, door 5042's round-4 A3: one placement for the mark —
    // after the row's lines, as in the overlay row.)
    const mark = container.querySelector('.esc .exportnote')!
    expect(mark.previousElementSibling!.className).toBe('escmeta')
  })
})

// ── J6 round 5 · the task outlives the confirmation (door 5042's round-4 B1;
// maker 4956, 2026-10-12) ────────────────────────────────────────────────────
// confirm_handoff closes no task, and only a named human's answer resolves
// one, so an open handoff_unconfirmed task can stand beside a confirmed
// handoff. Its kicker must not say the handoff "is unconfirmed".
describe('an open handoff_unconfirmed task after the handoff was confirmed', () => {
  it('J6-H9 never says the handoff is unconfirmed now', async () => {
    const { container } = await withActs(SEAT, [{}, 200],
      holds({ ...CLEAR, overlay: 'handoff_confirmed', open_tasks: [
        { task_id: TASK, kind: 'handoff_unconfirmed',
          opened_at: new Date(Date.now() - 3 * 60000).toISOString() }] }))
    expect(container.querySelector('.esc.high')).toBeNull()
    const kick = container.querySelector('.esckick')!.textContent!
    expect(kick).not.toContain('is unconfirmed')
    // (J6 round 6, door 5042's round-5 A3: the whole kicker, so a drift to
    // another present tense, "remains unconfirmed", reds here too.)
    expect(kick).toBe('escalation · the handoff went unconfirmed past its clock')
  })
})

// ── J6 round 5 · the composed panel: a live hold and a handoff task (door
// 5040's round-4 A3; maker 4956, 2026-10-12) ────────────────────────────────
describe('a texted card still engaged with an open handoff_unconfirmed task', () => {
  // (re-pinned 2026-10-13, J6 round 7, door 5078's round-3 A2: the
  // founder's ruling 267 (exchange/RULINGS_2026-10-13.md:27) seated W-1 to
  // W-8, the texted row's only words, so that row carries no mark; the
  // task row's kicker is J6's and stays marked. ~~2 marks~~ and ~~[1, 1]~~;
  // the two-unlocked-rows composition moves to J6-H12, below.)
  it('J6-H10 marks the task row and leaves the seated texted row unmarked, '
     + 'with both kickers', async () => {
    const { container, queryAllByText } = await withActs(SEAT, [{}, 200],
      { ...holds({ ...CLEAR, overlay: 'engaged', open_tasks: [
        { task_id: TASK, kind: 'handoff_unconfirmed',
          opened_at: new Date(Date.now() - 3 * 60000).toISOString() }] }),
        sms_only: true, attempt_open: true } as CardHolds)
    expect(queryAllByText('DRAFT, not locked')).toHaveLength(1)
    const rows = [...container.querySelectorAll('.esc')]
    expect(rows.map((r) => r.querySelectorAll('.exportnote').length))
      .toEqual([0, 1])
    const kicks = [...container.querySelectorAll('.esckick')]
      .map((el) => el.textContent!)
    expect(kicks).toEqual(['emergency overlay · the hold is live',
      'escalation · the handoff went unconfirmed past its clock'])
  })
})

// ── J6 round 7 · the composed panel with two unlocked rows (door 5040's
// round-4 A3, moved here from J6-H10; door 5078's round-3 A2; maker 4956,
// 2026-10-13) ───────────────────────────────────────────────────────────────
describe('a web card still engaged with an open handoff_unconfirmed task', () => {
  it('J6-H12 carries one mark in each row, and both kickers', async () => {
    const { container, queryAllByText } = await withActs(SEAT, [{}, 200],
      { ...holds({ ...CLEAR, overlay: 'engaged', open_tasks: [
        { task_id: TASK, kind: 'handoff_unconfirmed',
          opened_at: new Date(Date.now() - 3 * 60000).toISOString() }] }),
        attempt_open: true, unrendered_web: true,
        unrendered_minutes: 2 } as CardHolds)
    expect(queryAllByText('DRAFT, not locked')).toHaveLength(2)
    const rows = [...container.querySelectorAll('.esc')]
    expect(rows.map((r) => r.querySelectorAll('.exportnote').length))
      .toEqual([1, 1])
    const kicks = [...container.querySelectorAll('.esckick')]
      .map((el) => el.textContent!)
    expect(kicks).toEqual(['emergency overlay · the hold is live',
      'escalation · the handoff went unconfirmed past its clock'])
  })
})

// ── J6 round 9 · a texted card at contact_attempted as the read serves it
// (doors 5041's and 5040's round-7 A1; maker 4956, 2026-10-14) ─────────────
// The read serves `attempt_open` true for every texted card; EM-1's
// `TEXTED` fixture leaves it unset, so H-2 cannot see the `!smsOnly` term
// of `showsUnlockedJ6Words`. This is that state, as served: no mark.
describe('a texted card at contact_attempted with the attempt open', () => {
  it('J6-H13 carries no mark', async () => {
    const { queryAllByText } = await withActs(SEAT, [{}, 200],
      { ...TEXTED('contact_attempted'), attempt_open: true } as CardHolds)
    // (2026-10-14, J6 round 10, door 5042's round-8 A1: the row is there —
    // W-2's first sentence, which the texted branch renders at
    // `contact_attempted` (`Holds.tsx:459`, `ATTEMPT_RECORDED` at `:403`) —
    // so the absence below cannot pass on a row that failed to render.)
    expect(queryAllByText(
      /^A named human recorded an attempt to reach this person\. /))
      .toHaveLength(1)
    expect(queryAllByText('DRAFT, not locked')).toHaveLength(0)
  })
})

// ── J6 round 5 · the incumbent rendered row keeps its own sentence (door
// 5041's round-4 A1, σT; maker 4956, 2026-10-12) ─────────────────────────────
describe('a rendered card at contact_attempted with no recorded attempt', () => {
  it('J6-H11 keeps the incumbent sentence and never says "after the '
     + 'attempt was recorded"', async () => {
    const { container, queryAllByText } = await withActs(SEAT, [{}, 200],
      holds({ ...CLEAR, overlay: 'contact_attempted' }))
    expect(container.textContent)
      .toContain('the deflection was rendered — a named human confirms the '
        + 'person reached the emergency channel')
    expect(container.textContent)
      .not.toContain('after the attempt was recorded')
    // (J6 round 6, door 5041's round-5 A1, σD: the incumbent row carries
    // no draft words, so it carries no mark.)
    expect(queryAllByText('DRAFT, not locked')).toHaveLength(0)
  })
})

// ── bare-appeal-end · the card an un-anchored appeal births (the hand's decision; maker 7158, 2026-11-04) ──────────────────────────────
// The read serves `attempt_open` true with `sms_only` and `unrendered_web`
// false for this card and no other, as W-BA-END's holds leg reads it. The act
// accepts the attempt at both overlays and refuses the confirmation at
// `engaged`; the row must offer exactly those. The sabotage the builder names:
// the row's branch removed, so `engaged` falls to "No attempt can be recorded".
const BARE = (overlay: string) =>
  ({ ...holds({ ...CLEAR, overlay }), attempt_open: true, sms_only: false,
     unrendered_web: false, unrendered_minutes: 2 }) as CardHolds

describe('an appeal\'s bare card — the seat records what it tried',
  () => {
    it('BA-H1 at ENGAGED: the attempt is the one act, the mark once, and each '
       + 'word true of this panel', async () => {
      const { container, calls } = await withActs(SEAT, [{}, 200],
        BARE('engaged'))
      const btn = holdFor(container, 'record your attempt')
      const acts = [...container.querySelectorAll('.signhold')]
        .map((el) => el.textContent!)
      expect(acts.some((t) => t.includes('confirm the handoff'))).toBe(false)
      expect(container.textContent)
        .toContain('This person appealed on the web, and this case holds no '
          + 'report. This panel shows no way to reach them. Nothing on this '
          + 'console can call, text or write to them.')
      expect(container.textContent)
        .toContain('If you try to reach them by your campus\'s own means, '
          + 'record here what you tried and what happened.')
      for (const never of ['No attempt can be recorded', 'reported by text',
        'reported on the web', 'better door']) {
        expect(container.textContent).not.toContain(never)
      }
      expect(container.textContent!.split('DRAFT, not locked').length - 1)
        .toBe(1)
      typeReason(btn, 'rang the campus desk line back; no answer')
      fireEvent.pointerDown(btn)
      const post = await waitFor(() => {
        const c = posts(calls)[0]
        expect(c).toBeTruthy()
        return c!
      }, { timeout: HOLD_MS * 3 })
      expect(post.url).toBe(`/api/console/cards/${CARD}/contact-attempted`)
    })

    it('BA-H2 at CONTACT_ATTEMPTED: both acts, the recorded attempt named, '
       + 'the mark once', async () => {
      const { container, queryAllByText } = await withActs(SEAT, [{}, 200],
        BARE('contact_attempted'))
      holdFor(container, 'record your attempt')
      holdFor(container, 'confirm the handoff')
      expect(queryAllByText('DRAFT, not locked')).toHaveLength(1)
      expect(container.textContent)
        .toContain('A named human recorded an attempt to reach this person')
      expect(container.textContent).not.toContain('the deflection was rendered')
    })
  })


// ── ruling 213 (issue 534, round two): an ACT answered 401 asks the session
// seam, as every read does, and the act is not shown as done ──────────────
describe('an act answered 401 asks the session seam', () => {
  it('a release through the holds\' poster, refused for want of a session, '
     + 'asks the seam once and leaves the hold standing', async () => {
    const asked = vi.fn()
    const calls = mockWire(holds(), [{ detail: 'this seat has no witnessed session — an operator must sign in.' }, 401])
    const { container } = render(
      <SessionEnds.Provider value={asked}>
        <main className="console"><Holds cardId={CARD} seat={SEAT} /></main>
      </SessionEnds.Provider>)
    await waitFor(() => expect(container.querySelector('.esccard')).toBeTruthy())
    const btn = holdFor(container, 'discharge the obligation')
    typeReason(btn, 'nobody in the building')
    fireEvent.pointerDown(btn)
    await waitFor(() => expect(asked).toHaveBeenCalledTimes(1),
                  { timeout: HOLD_MS * 3 })
    expect(container.querySelector('.escact .refused')).toBeTruthy()
    expect(container.textContent).toContain('audience 0')
    expect(posts(calls)).toHaveLength(1)
  })
})

describe('issue 844 — unreadable_audience_holds renders, silences calm, fails closed, and passes axe', () => {
  it('renders UnreadableAudienceHoldRow, silences .esccalm, and has zero axe violations', async () => {
    mockWire(holds({
      ...CLEAR,
      unreadable_audience_holds: [{
        notice_id: NOTICE,
        audience_idx: 0,
        state: 'dispatch_expired',
        reason: 'signed_audience_unreadable',
      }],
    }))
    const { container } = render(
      <main className="console"><Holds cardId={CARD} seat={SEAT} /></main>,
    )
    await waitFor(() => expect(container.textContent).toContain(NOTICE))
    expect(container.textContent).toContain('unreadable audience · blocks closure')
    expect(container.textContent).toContain('signed_audience_unreadable')
    expect(container.textContent).toContain('dispatch_expired')
    expect(container.querySelector('.esccalm')).toBeNull()
    const result = await axe.run(container, { resultTypes: ['violations'] })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })

  it('fails closed on a malformed unreadable_audience_holds entry without showing .esccalm', async () => {
    mockWire({
      ...holds(CLEAR),
      unreadable_audience_holds: [{
        notice_id: NOTICE,
        audience_idx: -1,
        state: 'dispatch_expired',
        reason: '',
      }],
    } as unknown as CardHolds)
    const { container } = render(
      <main className="console"><Holds cardId={CARD} seat={SEAT} /></main>,
    )
    await waitFor(() => expect(container.querySelector('.escrefused')).toBeTruthy())
    expect(container.querySelector('.esccalm')).toBeNull()
  })

  it('renders unknown_suppression_reason and duplicate notice_id entries with zero duplicate-key console.error and zero axe violations', async () => {
    const errSpy = vi.spyOn(console, 'error').mockImplementation(() => {})
    mockWire(holds({
      ...CLEAR,
      unreadable_audience_holds: [
        {
          notice_id: NOTICE,
          audience_idx: 0,
          state: 'dispatch_expired',
          reason: 'unknown_suppression_reason',
        },
        {
          notice_id: NOTICE,
          audience_idx: 0,
          state: 'dispatch_expired',
          reason: 'unknown_suppression_reason',
        },
      ],
    }))
    const { container } = render(
      <main className="console"><Holds cardId={CARD} seat={SEAT} /></main>,
    )
    await waitFor(() => expect(container.querySelectorAll('.esc.high').length).toBe(2))
    expect(container.textContent).toContain('2 unreadable audience holds')
    expect(container.textContent).toContain('unknown_suppression_reason')
    expect(container.querySelector('.esccalm')).toBeNull()
    const keyErrors = errSpy.mock.calls.filter((args) =>
      args.some((a) => typeof a === 'string' && a.includes('same key')),
    )
    expect(keyErrors).toEqual([])
    const result = await axe.run(container, { resultTypes: ['violations'] })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })
})
