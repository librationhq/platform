/** THE FOLLOW-UP ROWS, AS A FAMILY (issue 1041, the lane's half; DD-001).
 *
 *  Every state the lane declares a follow-up row can be served in
 *  (`FOLLOW_UP_STATES`, imported from the screen, never retyped here),
 *  crossed with who is looking: the seat the row names, another seat, and a
 *  browser with no witnessed seat (the read answers 401, and the lane gives
 *  what main gives it). For each, the WHOLE kicker and the WHOLE line.
 *
 *  Ways it can fail, named before the code:
 *    (F1) a row nobody holds now is told as one no seat CAN hold, which is
 *         untrue after her holder left while a backup exists, after the
 *         roster was set, and for a follow-up open before its holding was
 *         written (the third review's finding);
 *    (F2) a row says or implies that a seat was told, paged, or can answer
 *         the page (on main the page goes to the on-call seat and only a
 *         seat it was sent to may acknowledge it; the holder may be
 *         another seat);
 *    (F3) one row's words are reused for the next row in the same read;
 *    (F4) the calm line shows while a follow-up is open;
 *    (F5) "held by you" lands on a seat whose handle differs only in letter
 *         case (handles are exact: 0092's UNIQUE (tenant_id, handle));
 *    (F6) a long handle is cut;
 *    (F7) an older screen reading a newer read guesses: a row in no state
 *         this screen declares is shown as "nobody holds it", or crashes
 *         the lane; or a newer read's extra field makes the lane refuse
 *         rows it does understand;
 *    (F8) the words are colour or position only, or out of the read's
 *         order, for someone who hears the lane.
 *  A state added to `FOLLOW_UP_STATES` fails this file (the typed table
 *  below, and its runtime census) until someone decides its row.
 *  The clock is fixed; the read is stubbed in the wire's own shape.
 */
import { render, waitFor } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { Dispatch, FOLLOW_UP_STATES, followUpState } from './Dispatch'
import type {
  DispatchFollowUp, FollowUpState, OpenDispatch, Seat,
} from './Dispatch'

const NOW = new Date('2026-11-30T10:00:00Z')
const HOLDER: Seat = { handle: 'own-oncall', display_name: 'Own On-Call' }
const ANOTHER: Seat = { handle: 'own-backup', display_name: 'Own Backup' }
const CARD = 'eeeeeeee-0000-4000-8000-0000000000f1'
const NOTICE = 'ffffffff-0000-4000-8000-0000000000f1'
const ago = (minutes: number) =>
  new Date(NOW.getTime() - minutes * 60000).toISOString()

/** One served row in each state, as the read serves it
 *  (`console/dispatch_read.py`'s `_FOLLOW_UPS`): a live holding carries its
 *  id, instant and deadline whether or not its seat holds it now; no holding
 *  written carries none of them. Each its own task id, so a row's words
 *  cannot pass for another's. */
const SERVED: Record<FollowUpState, (n: number) => DispatchFollowUp> = {
  held: (n) => ({
    task_id: `aaaaaaaa-0000-4000-8000-00000000f00${n}`, notice_id: NOTICE,
    card_id: CARD, holding_id: `bbbbbbbb-0000-4000-8000-00000000f00${n}`,
    held_by: HOLDER.handle, held_since: ago(120), ack_due: ago(115),
  }),
  unheld: (n) => ({
    task_id: `aaaaaaaa-0000-4000-8000-00000000f00${n}`, notice_id: NOTICE,
    card_id: CARD, holding_id: `bbbbbbbb-0000-4000-8000-00000000f00${n}`,
    held_by: null, held_since: ago(20), ack_due: ago(15),
  }),
  unwritten: (n) => ({
    task_id: `aaaaaaaa-0000-4000-8000-00000000f00${n}`, notice_id: NOTICE,
    card_id: CARD, holding_id: null,
    held_by: null, held_since: null, ack_due: null,
  }),
}

type Viewer = 'the seat the row names' | 'another seat'
const VIEWERS: Record<Viewer, Seat> = {
  'the seat the row names': HOLDER,
  'another seat': ANOTHER,
}

const NOBODY = 'follow-up · nobody holds it now'
const meta = (task: string, holder: string) =>
  `notice ${NOTICE} · task ${task}${holder} · closed from the escalations list`
const HELD_LINE = ` → ${HOLDER.handle} · held 2h`
const NOBODY_LINE = ' · listed here until a seat holds it'

/** THE TABLE: for each state and each seat looking, the whole kicker and
 *  the whole holder part of the line. Typed over `FollowUpState`, so a state
 *  added to the screen's declaration does not compile here until its row is
 *  decided. */
const EXPECTED: Record<FollowUpState,
                       Record<Viewer, { kicker: string; line: string }>> = {
  held: {
    'the seat the row names': {
      kicker: 'follow-up · held by you', line: HELD_LINE },
    'another seat': { kicker: 'follow-up', line: HELD_LINE },
  },
  unheld: {
    'the seat the row names': { kicker: NOBODY, line: NOBODY_LINE },
    'another seat': { kicker: NOBODY, line: NOBODY_LINE },
  },
  unwritten: {
    'the seat the row names': { kicker: NOBODY, line: NOBODY_LINE },
    'another seat': { kicker: NOBODY, line: NOBODY_LINE },
  },
}

/** Words that would say a seat was told, paged, or can answer the page. */
const TOLD = /\b(told|tell\w*|pag(e|ed|es|ing)|acknowledg\w*|ack\w*|notif\w*|alert\w*|answer\w*|reach\w*|call(ed)?|sent|contact\w*)\b/i

/** What a screen reader hears of an element: its text, minus anything
 *  hidden from the accessibility tree. */
function heard(el: Element): string {
  const h = el as HTMLElement
  if (el.getAttribute('aria-hidden') === 'true' || h.hidden) return ''
  const look = getComputedStyle(h)
  if (look.display === 'none' || look.visibility === 'hidden') return ''
  let out = ''
  for (const n of [...el.childNodes]) {
    if (n.nodeType === Node.TEXT_NODE) out += n.nodeValue ?? ''
    else if (n.nodeType === Node.ELEMENT_NODE) out += heard(n as Element)
  }
  return out
}

async function mount(body: unknown, seat: Seat | null, status = 200) {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(
    new Response(JSON.stringify(body), {
      status, headers: { 'Content-Type': 'application/json' },
    }))
  const view = render(
    <main className="console"><Dispatch seat={seat} /></main>)
  await waitFor(() =>
    expect(view.container.querySelector('section.dispatch')).toBeTruthy())
  return view
}

const lane = (follow_ups: DispatchFollowUp[]): OpenDispatch =>
  ({ pages: [], assignments: [], follow_ups, retired: [] })

/** The follow-up rows, in document order. */
const followUpRows = (c: HTMLElement) =>
  [...c.querySelectorAll('.esc')].filter((r) =>
    (r.querySelector('.esckick')?.textContent ?? '').startsWith('follow-up'))

function expectRow(row: Element, task: string,
                   want: { kicker: string; line: string }) {
  expect(row.querySelector('.esckick')?.textContent).toBe(want.kicker)
  expect(row.querySelector('.escwho')?.textContent).toBe(CARD)
  expect(row.querySelector('.escmeta')?.textContent)
    .toBe(meta(task, want.line))
  // nothing else is said on the row, and all of it is heard
  const whole = want.kicker + CARD + meta(task, want.line)
  expect(row.textContent).toBe(whole)
  expect(heard(row)).toBe(whole)
  expect(row.textContent).not.toMatch(TOLD)
}

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'] })
  vi.setSystemTime(NOW)
})

afterEach(() => {
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('the family: every declared state, crossed with who is looking',
  () => {
    it('the table has one row for each state the screen declares, and '
       + 'each fixture is served in the state it is named for', () => {
      expect(Object.keys(EXPECTED).sort())
        .toEqual([...FOLLOW_UP_STATES].sort())
      expect(Object.keys(SERVED).sort())
        .toEqual([...FOLLOW_UP_STATES].sort())
      for (const state of FOLLOW_UP_STATES) {
        expect(followUpState(SERVED[state](1))).toBe(state)
      }
    })

    for (const [viewer, seat] of Object.entries(VIEWERS) as
         [Viewer, Seat][]) {
      for (const state of FOLLOW_UP_STATES) {
        it(`(F1, F2, F4) ${state}, seen by ${viewer}: the whole kicker and `
           + 'line, no calm', async () => {
          const f = SERVED[state](1)
          const { container } = await mount(lane([f]), seat)
          const listed = followUpRows(container)
          expect(listed).toHaveLength(1)
          expectRow(listed[0], f.task_id, EXPECTED[state][viewer])
          expect(container.querySelector('.esccalm')).toBeNull()
          expect(container.querySelector('.escwhat')?.textContent)
            .toBe('1 follow-up open')
        })
      }

      it(`(F3, F8) every state in one read, seen by ${viewer}: each row its `
         + 'own words, in the read\'s order', async () => {
        // served in the declaration's REVERSE order, so a screen that sorts
        // by state or reuses the first row's words is caught
        const served = [...FOLLOW_UP_STATES].reverse()
          .map((state, i) => ({ state, f: SERVED[state](i + 1) }))
        const { container } = await mount(lane(served.map((s) => s.f)),
                                          seat)
        const listed = followUpRows(container)
        expect(listed).toHaveLength(served.length)
        served.forEach(({ state, f }, i) =>
          expectRow(listed[i], f.task_id, EXPECTED[state][viewer]))
        expect(container.querySelector('.esccalm')).toBeNull()
        expect(container.querySelector('.escwhat')?.textContent)
          .toBe(`${served.length} follow-ups open`)
      })
    }

    for (const state of FOLLOW_UP_STATES) {
      it(`(F2) ${state}, from a browser with no witnessed seat: what main `
         + 'gives it, and no row', async () => {
        const { container } = await mount(
          { detail: 'this seat has no witnessed session — an operator must '
              + 'sign in. This refusal does not say whether a session was '
              + 'absent, expired, or forged, deliberately.' },
          null, 401)
        expect(container.querySelector('.escrefused')?.textContent)
          .toBe('the dispatch lane could not be read — no operator is '
                + 'signed in — pages and assignments answer only to a '
                + 'witnessed seat')
        expect(followUpRows(container)).toHaveLength(0)
        expect(container.querySelector('.esccalm')).toBeNull()
        // the state is not served to this browser at all: the fixture
        // exists only so the table names this row for every state
        expect(followUpState(SERVED[state](1))).toBe(state)
      })
    }
  })

describe('the holder is named exactly', () => {
  it('(F5) a holder whose handle differs only in letter case is another '
     + 'seat', async () => {
    const upper = 'OWN-ONCALL'
    const f = { ...SERVED.held(1), held_by: upper }
    const { container } = await mount(lane([f]), HOLDER)
    const [row] = followUpRows(container)
    expect(row.querySelector('.esckick')?.textContent).toBe('follow-up')
    expect(row.querySelector('.escmeta')?.textContent)
      .toBe(meta(f.task_id, ` → ${upper} · held 2h`))
  })

  it('(F6) a 64-character handle is named whole, and is "you" only for '
     + 'that exact seat', async () => {
    const long = 'own-' + 'r'.repeat(58) + '-1'
    expect(long).toHaveLength(64)
    const longSeat: Seat = { handle: long, display_name: 'Long Handle' }
    const mine = { ...SERVED.held(1), held_by: long }
    const cut = { ...SERVED.held(2), held_by: long.slice(0, 63) }
    const { container } = await mount(lane([mine, cut]), longSeat)
    const [first, second] = followUpRows(container)
    expect(first.querySelector('.esckick')?.textContent)
      .toBe('follow-up · held by you')
    expect(first.querySelector('.escmeta')?.textContent)
      .toBe(meta(mine.task_id, ` → ${long} · held 2h`))
    expect(second.querySelector('.esckick')?.textContent).toBe('follow-up')
    expect(second.querySelector('.escmeta')?.textContent)
      .toBe(meta(cut.task_id, ` → ${long.slice(0, 63)} · held 2h`))
  })

  it('(F3) two held rows in one read: "held by you" on the viewer\'s '
     + 'alone', async () => {
    const theirs = { ...SERVED.held(1), held_by: ANOTHER.handle }
    const mine = SERVED.held(2)
    const { container } = await mount(lane([theirs, mine]), HOLDER)
    const [first, second] = followUpRows(container)
    expectRow(first, theirs.task_id,
              { kicker: 'follow-up', line: ` → ${ANOTHER.handle} · held 2h` })
    expectRow(second, mine.task_id,
              EXPECTED.held['the seat the row names'])
  })
})

describe('the list beside the other organs', () => {
  it('an empty follow-up list beside a page and an assignment shows no '
     + 'follow-up card and no calm', async () => {
    const { container } = await mount({
      pages: [{
        page_id: 'cccccccc-0000-4000-8000-0000000000f1',
        subject_kind: 'last_inch_task',
        subject_id: 'aaaaaaaa-0000-4000-8000-0000000000f9',
        card_id: CARD, contact_ref: ANOTHER.handle, channel: 'sms',
        sent_at: ago(10), ack_deadline: ago(-5),
        stale_sealed_at: null, manual_required_at: null,
      }],
      assignments: [{
        assignment_id: 'dddddddd-0000-4000-8000-0000000000f1',
        card_id: CARD, assignee_ref: ANOTHER.handle,
        assigned_at: ago(10), ack_deadline: ago(-5),
      }],
      follow_ups: [],
      retired: [],
    }, HOLDER)
    expect(followUpRows(container)).toHaveLength(0)
    expect([...container.querySelectorAll('.escwhat')]
      .map((e) => e.textContent))
      .toEqual(['1 page unanswered · a named answer is owed',
                '1 assigned · awaiting acknowledgment',
                'assign a case'])
    expect(container.querySelector('.esccalm')).toBeNull()
  })
})

describe('an older screen reading a newer read', () => {
  const REFUSED = 'the dispatch lane could not be read — the read answered '
    + 'with no record'

  it('(F7) a field this screen does not know is ignored: each row is '
     + 'still told by its declared state', async () => {
    const served = FOLLOW_UP_STATES.map((state, i) => ({
      state,
      f: { ...SERVED[state](i + 1), holder_basis: 'a_newer_basis',
           a_newer_field: { nested: true } } as DispatchFollowUp,
    }))
    const { container } = await mount(lane(served.map((s) => s.f)), HOLDER)
    const listed = followUpRows(container)
    expect(listed).toHaveLength(served.length)
    served.forEach(({ state, f }, i) => expectRow(
      listed[i], f.task_id, EXPECTED[state]['the seat the row names']))
  })

  // Every field of the row, taken from a served row's own keys (never a
  // retyped list), given a value of a shape no state declares.
  for (const field of Object.keys(SERVED.held(1))) {
    for (const state of FOLLOW_UP_STATES) {
      it(`(F7) ${state} with \`${field}\` in a shape no state declares: the `
         + 'lane is refused whole, never told as nobody holding it',
         async () => {
        const f = { ...SERVED[state](1),
                    [field]: { handle: HOLDER.handle } } as unknown
        expect(followUpState(f as DispatchFollowUp)).toBeNull()
        const { container } = await mount(lane([f as DispatchFollowUp]),
                                          HOLDER)
        expect(container.querySelector('.escrefused')?.textContent)
          .toBe(REFUSED)
        expect(followUpRows(container)).toHaveLength(0)
        expect(container.querySelector('.esccalm')).toBeNull()
        expect(container.textContent).not.toMatch(/nobody holds|until a seat/)
      })
    }
  }

  it('(F7) a holder with no holding (a pairing the read does not serve) '
     + 'is refused whole, beside a row it does understand', async () => {
    const odd = { ...SERVED.unwritten(1), held_by: HOLDER.handle }
    expect(followUpState(odd)).toBeNull()
    const { container } = await mount(lane([SERVED.held(2), odd]), HOLDER)
    expect(container.querySelector('.escrefused')?.textContent)
      .toBe(REFUSED)
    expect(followUpRows(container)).toHaveLength(0)
    expect(container.textContent).not.toMatch(/nobody holds|until a seat/)
  })

  it('(F7) a row that is not an object is refused whole', async () => {
    const { container } = await mount(
      { pages: [], assignments: [], follow_ups: [null], retired: [] },
      HOLDER)
    expect(container.querySelector('.escrefused')?.textContent)
      .toBe(REFUSED)
    expect(followUpRows(container)).toHaveLength(0)
  })
})

describe('the accessible route', () => {
  it('(F8) the rows add no tab stop and offer no act; each is in the read\'s '
     + 'order, its kicker and line in the text a screen reader hears',
     async () => {
    const served = FOLLOW_UP_STATES.map((state, i) => SERVED[state](i + 1))
    const { container } = await mount(lane(served), HOLDER)
    const listed = followUpRows(container)
    expect(listed.map((r) => r.querySelectorAll('.escmeta .mono')[1]
      ?.textContent)).toEqual(served.map((f) => f.task_id))
    const FOCUSABLE = 'button, a, input, select, textarea, [tabindex]'
    for (const row of listed) {
      expect(row.matches(FOCUSABLE)).toBe(false)
      expect(row.querySelectorAll(FOCUSABLE)).toHaveLength(0)
      expect(heard(row)).toBe(row.textContent)
      expect(heard(row)).toContain(
        row.querySelector('.esckick')?.textContent ?? '\u0000')
    }
    const card = listed[0].closest('.card')
    expect(card && heard(card)).toBe(card?.textContent)
  })
})
