// SWEEP OF MAIN 4fd1705d — A NOTICE EXPIRES DURING DISPATCH, STEP 7: the
// operator's accessible route to the same distinctions.
//
// The bodies below are the ones the console's own reads answered in the sweep's
// Python journey (`packages/spine/tests/test_sweep_notice_expires_in_dispatch.py`):
// six people owed a follow-up under `dispatch_expired` on one notice, one of
// them high need, every one "owned" by the routed duty seat; and the case room's
// delivery ladder for that notice. Refs and ids are fictional.
//
// WHAT THIS CAN CHECK, AND NO MORE: jsdom's accessibility tree as testing
// library computes it (roles, names, descriptions), axe-core's rules, focus
// and key events on the rendered controls. It is not a screen reader: speech
// output, browse-mode reading order, a real browser's focus ring and the hold's
// feel are not checked here.
import { fireEvent, render, waitFor, within } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CaseRoom } from './CaseRoom'
import type { CardNotice } from './CaseRoom'
import { Escalations, HOLD_MS } from './Escalations'
import type { Escalation, Seat } from './Escalations'

const NOTICE = 'cccccccc-0000-4000-8000-0000000000aa'
const CARD = 'cccccccc-0000-4000-8000-0000000000bb'
const SEAT: Seat = { handle: 'sweep-backup', display_name: 'Sweep Backup' }
const EXPIRED = 'The notice expired before dispatch finished. The record does '
  + 'not confirm reach for this person. A human must check the last inch.'

/** One follow-up as `GET /api/console/escalations` answered it. */
function owed(member: string, n: number, highNeed = false): Escalation {
  return {
    task_id: `cccccccc-1111-4000-8000-00000000000${n}`,
    member_ref: member,
    notice_id: NOTICE,
    reason: 'dispatch_expired',
    high_need: highNeed,
    opened_at: '2026-11-30T08:47:51.000Z',
    notice_owner_ref: 'seat-access-coordinator',
    notice_urgency: 'elevated',
    notice_harm_correction: false,
    notice_state: 'dispatch_expired',
  }
}

// the server's order: high need first, then the longest waiting
const ROWS: Escalation[] = [
  owed('sweep-f-highneed', 5, true),
  owed('sweep-a-nophone', 1),
  owed('sweep-c-accepted', 2),
  owed('sweep-d-flight', 3),
  owed('sweep-e-never', 4),
  owed('sweep-g-stop', 6),
]

/** The case room's notice as `GET /api/console/cards/{card}/notices` answered
 *  it after the clock ended the dispatch. */
const ENDED: CardNotice = {
  notice_id: NOTICE,
  state: 'dispatch_expired',
  owner_ref: 'seat-access-coordinator',
  urgency: 'elevated',
  harm_correction: false,
  expiry: '2026-11-30T08:47:49.000Z',
  approval: {
    approver_ref: 'dean-rivera',
    reason: 'the people who use this entrance must be told',
    approved_at: '2026-11-30T08:47:48.000Z',
  },
  recipient_count: 7,
  deliveries: [
    { channel: 'email', state: 'dispatched', count: 1,
      honesty: 'presumed', claims_read: false },
    { channel: 'email', state: 'endpoint_suppressed', count: 6,
      honesty: 'did_not_go', claims_read: false },
    { channel: 'sms', state: 'dispatched', count: 2,
      honesty: 'presumed', claims_read: false },
    { channel: 'sms', state: 'endpoint_suppressed', count: 4,
      honesty: 'did_not_go', claims_read: false },
    { channel: 'sms', state: 'gateway_accepted', count: 1,
      honesty: 'presumed', claims_read: false },
  ],
  confession: null,
  words: {
    source: 'signed_artifact',
    body: 'Campus notice about Aspen west door opener. This is degrading '
      + 'someone\'s day, and it will get worse if it waits. Open the link in '
      + 'this message for what is known. — Meridian Ridge University '
      + '(synthetic)',
    refusal: null,
    instruction: null,
  },
}

function wire() {
  const calls: Array<{ url: string; init?: RequestInit }> = []
  const json = (b: unknown, s = 200) => new Response(JSON.stringify(b), {
    status: s, headers: { 'Content-Type': 'application/json' } })
  vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string,
                                                     init?: RequestInit) => {
    calls.push({ url: String(url), init })
    return Promise.resolve(String(url).includes('/resolve')
      ? json({}) : json({ escalations: ROWS }))
  }) as typeof fetch)
  return calls
}

async function lastInch() {
  const calls = wire()
  const view = render(
    <main className="console"><Escalations seat={SEAT} /></main>)
  await waitFor(() =>
    expect(view.container.querySelectorAll('.esc')).toHaveLength(ROWS.length))
  return { ...view, calls }
}

afterEach(() => {
  vi.restoreAllMocks()
})

describe('the last inch after a dispatch the clock ended, in the accessibility tree', () => {
  it('names the surface and says, in text, who is high need and why each person is owed',
     async () => {
    const view = await lastInch()
    const region = view.getByRole('region', { name: 'Unreached — the last inch' })
    expect(region.textContent).toContain('6 unreached · a named human is owed')
    const rows = Array.from(region.querySelectorAll('.esc'))
    expect(rows.map((r) => r.querySelector('.escwho')!.textContent))
      .toEqual(ROWS.map((r) => r.member_ref))
    // the distinction is in the words, not the colour alone
    expect(rows.map((r) => r.querySelector('.esckick')!.textContent))
      .toEqual(['high need · unreached', 'unreached', 'unreached', 'unreached',
                'unreached', 'unreached'])
    for (const r of rows) {
      expect(r.textContent).toContain(EXPIRED)
      expect(r.textContent).toContain('notice owned by seat-access-coordinator')
    }
  })

  it('finds no axe violation over the six rows and their acts', async () => {
    const view = await lastInch()
    const result = await axe.run(view.container, { resultTypes: ['violations'] })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })

  it('by keyboard alone: the reason, then the button, then a Space hold closes the high-need person, never Enter',
     async () => {
    const { container, calls } = await lastInch()
    const first = container.querySelector('.esc')!
    const field = within(first as HTMLElement).getByRole('textbox')
    field.focus()
    expect(document.activeElement).toBe(field)
    fireEvent.change(field, { target: { value: 'called her desk line' } })
    const button = within(first as HTMLElement).getByRole('button')
    expect((button as HTMLButtonElement).disabled).toBe(false)
    button.focus()
    expect(document.activeElement).toBe(button)
    fireEvent.keyDown(button, { key: 'Enter' })
    await new Promise((r) => setTimeout(r, HOLD_MS + 120))
    expect(calls.filter((c) => c.url.includes('/resolve'))).toHaveLength(0)
    fireEvent.keyDown(button, { key: ' ' })
    const post = await waitFor(() => {
      const c = calls.find((x) => x.url.includes('/resolve'))
      expect(c).toBeTruthy()
      return c!
    }, { timeout: HOLD_MS * 3 })
    expect(post.url).toContain(`/escalations/${ROWS[0].task_id}/resolve`)
    expect(JSON.parse(String(post.init!.body)))
      .toEqual({ reason: 'called her desk line' })
  })

  // A screen-reader user moving by form control hears each control's name and
  // description, not the row's text above it. Six rows give six fields named
  // "How you reached them, in your words" and six buttons named "Hold to close
  // the last inch…", none naming the person, so a follow-up can be closed for
  // the wrong person with nothing said.
  // EXPECTED_FAILURE: issue 1043: each row's reason field and close button carry, in the accessibility tree, the person whose follow-up they close
  // EXPECTED_FAILURE_PATH: web/src/console/Escalations.tsx
  it.fails('each reason field and each close button names, in its accessible name or description, the person it closes',
           async () => {
    const view = await lastInch()
    for (const r of ROWS) {
      const ref = new RegExp(r.member_ref)
      const fields = [
        ...view.queryAllByRole('textbox', { name: ref }),
        ...view.queryAllByRole('textbox', { description: ref }),
      ]
      const buttons = [
        ...view.queryAllByRole('button', { name: ref }),
        ...view.queryAllByRole('button', { description: ref }),
      ]
      expect([r.member_ref, new Set(fields).size, new Set(buttons).size])
        .toEqual([r.member_ref, 1, 1])
    }
  })
})

describe('the case room ladder after the clock ended the dispatch', () => {
  it('tells the carrier-reported rung from the handed-over rungs and claims no read; axe finds no violation',
     async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation((() => Promise.resolve(
      new Response(JSON.stringify({ card_id: CARD, notices: [ENDED] }), {
        status: 200, headers: { 'Content-Type': 'application/json' } }))
    ) as typeof fetch)
    const view = render(
      <main className="console"><CaseRoom cardId={CARD} /></main>)
    const panel = await waitFor(() => {
      const p = view.container.querySelector('.deliverypanel')
      expect(p).toBeTruthy()
      return p!
    })
    const text = panel.textContent!
    expect(text).toContain('Delivery honesty')
    expect(text).toContain('1 on SMS')
    expect(text).toContain('the wire proves gateway_accepted, no more — never a read')
    expect(text).toContain('2 on SMS')
    expect(text).toContain('the wire proves dispatched, no more — never a read')
    expect(text).toContain('1 on email')
    expect(text).not.toContain('the one rung that is a read')
    const result = await axe.run(view.container, { resultTypes: ['violations'] })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })
})
