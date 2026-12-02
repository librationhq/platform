/** WITNESSES, ISSUE 1041, THE LANE'S HALF (pull request 1136): the gaps its
 *  review found, written by that reviewer on the judged head (f11d53aa).
 *
 *  Each test here PASSES on main. Each kills a break of a rule main keeps
 *  that the change's own tests stay green under. Not a finding.
 *
 *    (G1) a newer read that OMITS or renames a declared field (held_by,
 *         holding_id, ...) is refused whole, never told "nobody holds it":
 *         kills `f.held_by == null` (loose) in `followUpState`.
 *    (G2) what a screen reader is told of a follow-up row is its text: no
 *         element in it carries a role, name or description that replaces
 *         or adds to that text, and no attribute says a seat was told,
 *         paged or acknowledged: kills an aria-label on the kicker.
 *    (G3) the escalations list, handed rows carrying the holder fields the
 *         server half serves, renders exactly as without them: the deleted
 *         split witness's escalations half, still true on the head.
 *  Fictional handles and ids only. The clock is fixed.
 */
import { cleanup, render, waitFor } from '@testing-library/react'
import type { ReactElement } from 'react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { Dispatch, FOLLOW_UP_STATES } from './Dispatch'
import type { DispatchFollowUp, FollowUpState, Seat } from './Dispatch'
import { Escalations } from './Escalations'
import type { Escalation } from './Escalations'

const NOW = new Date('2026-11-30T10:00:00Z')
const HOLDER: Seat = { handle: 'own-oncall', display_name: 'Own On-Call' }
const CARD = 'eeeeeeee-0000-4000-8000-0000000000c1'
const NOTICE = 'ffffffff-0000-4000-8000-0000000000c1'
const ago = (m: number) => new Date(NOW.getTime() - m * 60000).toISOString()

const SERVED: Record<FollowUpState, DispatchFollowUp> = {
  held: {
    task_id: 'aaaaaaaa-0000-4000-8000-0000000000c1', notice_id: NOTICE,
    card_id: CARD, holding_id: 'bbbbbbbb-0000-4000-8000-0000000000c1',
    held_by: HOLDER.handle, held_since: ago(120), ack_due: ago(115) },
  unheld: {
    task_id: 'aaaaaaaa-0000-4000-8000-0000000000c2', notice_id: NOTICE,
    card_id: CARD, holding_id: 'bbbbbbbb-0000-4000-8000-0000000000c2',
    held_by: null, held_since: ago(20), ack_due: ago(15) },
  unwritten: {
    task_id: 'aaaaaaaa-0000-4000-8000-0000000000c3', notice_id: NOTICE,
    card_id: CARD, holding_id: null, held_by: null, held_since: null,
    ack_due: null },
}

/** The dispatch read's other lists, empty. Every lane body below is built
 *  from it, so a list the read gains is one line here. */
const LANE = { pages: [], assignments: [], retired: [] }

const TOLD = /\b(told|tell\w*|pag(e|ed|es|ing)|acknowledg\w*|ack\w*|notif\w*|alert\w*|answer\w*|reach\w*|call(ed)?|sent|contact\w*)\b/i

function serve(body: unknown, status = 200) {
  vi.spyOn(globalThis, 'fetch').mockImplementation((() =>
    Promise.resolve(new Response(JSON.stringify(body), {
      status, headers: { 'Content-Type': 'application/json' },
    }))) as typeof fetch)
}

const followUpRows = (c: HTMLElement) =>
  [...c.querySelectorAll('.esc')].filter((r) =>
    (r.querySelector('.esckick')?.textContent ?? '').startsWith('follow-up'))

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'] })
  vi.setSystemTime(NOW)
})

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('(G1) a newer read that omits a declared field is refused whole', () => {
  for (const state of FOLLOW_UP_STATES) {
    for (const field of Object.keys(SERVED[state])) {
      it(`${state} without \`${field}\``, async () => {
        const f: Record<string, unknown> = { ...SERVED[state] }
        delete f[field]
        serve({ ...LANE, follow_ups: [SERVED.held, f] })
        const { container } = render(
          <main className="console"><Dispatch seat={HOLDER} /></main>)
        await waitFor(() =>
          expect(container.querySelector('section.dispatch')).toBeTruthy())
        expect(container.querySelector('.escrefused')?.textContent)
          .toBe('the dispatch lane could not be read — the read answered '
                + 'with no record')
        expect(followUpRows(container)).toHaveLength(0)
        expect(container.textContent).not.toMatch(/nobody holds|until a seat/)
      })
    }
  }
})

describe('(G2) what a screen reader is told of each row is its text', () => {
  it('every element of every follow-up row, in every state', async () => {
    serve({ ...LANE, follow_ups: FOLLOW_UP_STATES.map((s) => SERVED[s]) })
    const { container } = render(
      <main className="console"><Dispatch seat={HOLDER} /></main>)
    await waitFor(() =>
      expect(followUpRows(container)).toHaveLength(FOLLOW_UP_STATES.length))
    // what replaces or adds to an element's text for a screen reader
    const SPOKEN = ['role', 'aria-label', 'aria-labelledby',
                    'aria-describedby', 'aria-description',
                    'aria-roledescription', 'title', 'alt']
    for (const row of followUpRows(container)) {
      for (const el of [row, ...row.querySelectorAll('*')]) {
        for (const a of [...el.attributes]) {
          expect(SPOKEN.includes(a.name) || a.name.startsWith('aria-'),
                 `<${el.tagName.toLowerCase()} class="${el.className}"> `
                 + `${a.name}="${a.value}"`).toBe(false)
          expect(a.value).not.toMatch(TOLD)
        }
      }
    }
  })
})

describe('(G3) the escalations list is as on main under the holder fields',
  () => {
    const row: Escalation = {
      task_id: SERVED.held.task_id, member_ref: 'esc-plain',
      notice_id: NOTICE, reason: 'unreached_timeout', high_need: false,
      opened_at: ago(25), notice_owner_ref: 'ops-lead',
      notice_urgency: 'urgent', notice_harm_correction: false,
      notice_state: 'notice_active',
    }
    const holders: Record<string, Record<string, string | null>> = {
      'held by a seat': {
        holding_id: SERVED.held.holding_id, held_by: HOLDER.handle,
        holder_basis: 'on_call_contact', held_since: ago(20),
        ack_due: ago(15) },
      'no holding': {
        holding_id: null, held_by: null, holder_basis: null,
        held_since: null, ack_due: null },
      'its holder left': {
        holding_id: SERVED.unheld.holding_id, held_by: null,
        holder_basis: null, held_since: ago(20), ack_due: ago(15) },
    }
    async function settled(surface: ReactElement, body: unknown) {
      vi.restoreAllMocks()
      serve(body)
      const view = render(<main className="console">{surface}</main>)
      await waitFor(() =>
        expect(view.container.querySelector('.esccard')).toBeTruthy())
      const html = view.container.innerHTML
      view.unmount()
      return html
    }
    for (const [name, holder] of Object.entries(holders)) {
      it(`${name}: the same markup as without the fields`, async () => {
        const asOnMain = await settled(
          <Escalations seat={HOLDER} />, { escalations: [row] })
        const served = await settled(
          <Escalations seat={HOLDER} />,
          { escalations: [{ ...row, ...holder }] })
        expect(served).toBe(asOnMain)
        expect(served).not.toContain('escrefused')
      })
    }
  })
