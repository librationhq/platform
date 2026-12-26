// ISSUE 1043: each close control on the last-inch screen says, in the
// accessibility tree, whose follow-up it closes.
//
// A screen-reader user moving by form control hears a control's name and
// description, not the row's text above it. With several follow-ups listed,
// every reason field was named "How you reached them, in your words" and every
// button "Hold to close the last inch…", so an operator could close the wrong
// person's follow-up and that person would be recorded as followed up.
//
// The bodies follow the receiving-side trace of 30 November 2026: six people
// owed a follow-up on one notice (one of them high need, every one owned by
// the same seat), and a seventh row that is the SAME person owed again on a
// second notice, so a control tied to the person alone, or to the notice
// alone, cannot pass. Refs and ids are fictional.
//
// WHAT THIS CAN CHECK, AND NO MORE: the accessibility tree as testing library
// computes it (roles, names, descriptions), where each reference resolves,
// axe-core's rules, and the hold on the rendered controls. It is not a screen
// reader: speech output and browse-mode reading order are not checked here.
import { fireEvent, render, waitFor, within } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Escalations, HOLD_MS } from './Escalations'
import type { Escalation, Seat } from './Escalations'
import { fullHold, pass, testClock } from '../testClock.fixture'

testClock()

const NOTICE = 'dddddddd-0000-4000-8000-0000000000aa'
const SECOND = 'dddddddd-0000-4000-8000-0000000000ab'
const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const LABEL = 'How you reached them, in your words'
const ACT = 'Hold to close the last inch'

/** One follow-up as `GET /api/console/escalations` answers it. */
function owed(member: string, n: number, over: Partial<Escalation> = {}): Escalation {
  return {
    task_id: `dddddddd-1111-4000-8000-00000000000${n}`,
    member_ref: member,
    notice_id: NOTICE,
    reason: 'dispatch_expired',
    high_need: false,
    opened_at: '2026-11-30T08:47:51.000Z',
    notice_owner_ref: 'seat-access-coordinator',
    notice_urgency: 'elevated',
    notice_harm_correction: false,
    notice_state: 'dispatch_expired',
    ...over,
  }
}

// the server's order: high need first, then the longest waiting
const ROWS: Escalation[] = [
  owed('row-f-highneed', 5, { high_need: true }),
  owed('row-a-nophone', 1),
  owed('row-c-accepted', 2),
  owed('row-d-flight', 3),
  owed('row-e-never', 4),
  owed('row-g-stop', 6),
  // the same person, owed again on another notice with its own owner
  owed('row-c-accepted', 7, {
    notice_id: SECOND, reason: 'unreached_timeout',
    notice_owner_ref: 'ops-lead', notice_urgency: 'urgent',
    notice_state: 'notice_active', opened_at: '2026-11-29T22:10:00.000Z',
  }),
]

function wire() {
  const calls: Array<{ url: string; init?: RequestInit }> = []
  const json = (b: unknown) => new Response(JSON.stringify(b), {
    status: 200, headers: { 'Content-Type': 'application/json' } })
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
  const rows = Array.from(view.container.querySelectorAll('.esc')) as HTMLElement[]
  return { ...view, calls, rows }
}

/** The name and the description the accessibility tree gives one control,
 *  read through testing library's own computation (the query's matcher is
 *  handed the computed text). */
function heard(row: HTMLElement, role: 'textbox' | 'button') {
  let name = ''
  let description = ''
  within(row).getByRole(role, {
    name: (n) => { name = n; return true },
    description: (d) => { description = d; return true },
  })
  return { name, description }
}

/** Every element a control's name or description is built from must be inside
 *  that control's own row: an id shared with another row resolves to the first
 *  one in the document, and two rows on one notice read alike, so equal words
 *  alone would not show the tie. */
function referencesStayIn(row: HTMLElement, control: HTMLElement) {
  const ids = ['aria-labelledby', 'aria-describedby']
    .flatMap((a) => (control.getAttribute(a) ?? '').split(/\s+/))
    .filter((id) => id.length > 0)
  return ids.map((id) => {
    const target = control.ownerDocument.getElementById(id)
    return [id, target !== null && row.contains(target)]
  })
}

const flat = (s: string | null | undefined) => (s ?? '').replace(/\s+/g, ' ').trim()

afterEach(() => {
  vi.restoreAllMocks()
})

describe('issue 1043: each close control names the follow-up it closes', () => {
  it('each reason field is named for its own row\'s person and described by its own row\'s notice, and by no other row',
     async () => {
    const { rows } = await lastInch()
    rows.forEach((row, i) => {
      const r = ROWS[i]
      const { name, description } = heard(row, 'textbox')
      expect(name).toBe(`${r.member_ref} ${LABEL}`)
      const others = ROWS.filter((o) => o.member_ref !== r.member_ref)
      for (const o of others) expect(name).not.toContain(o.member_ref)
      expect(description).toBe(flat(row.querySelector('.escmeta')!.textContent))
      const field = within(row).getByRole('textbox')
      const refs = referencesStayIn(row, field)
      expect(refs.length).toBeGreaterThan(0)
      expect(refs.filter(([, inside]) => !inside)).toEqual([])
    })
  })

  it('each close button is named for its own row\'s person and described by its own row\'s notice and weight, and by no other row',
     async () => {
    const { rows } = await lastInch()
    rows.forEach((row, i) => {
      const r = ROWS[i]
      const { name, description } = heard(row, 'button')
      expect(name.startsWith(`${r.member_ref} `)).toBe(true)
      expect(name).toContain(ACT)
      expect(name).toContain(`closed by ${SEAT.display_name}`)
      const others = ROWS.filter((o) => o.member_ref !== r.member_ref)
      for (const o of others) expect(name).not.toContain(o.member_ref)
      expect(description).toBe(flat(
        `${row.querySelector('.escmeta')!.textContent} `
        + `${row.querySelector('.wnote')!.textContent}`))
      const button = within(row).getByRole('button')
      const refs = referencesStayIn(row, button)
      expect(refs.length).toBeGreaterThan(0)
      expect(refs.filter(([, inside]) => !inside)).toEqual([])
    })
  })

  it('the person owed twice is told apart by the notice each control describes',
     async () => {
    const { rows } = await lastInch()
    const twice = rows.filter((_, i) => ROWS[i].member_ref === 'row-c-accepted')
    expect(twice).toHaveLength(2)
    const [first, second] = twice.map((row) => ({
      field: heard(row, 'textbox'), button: heard(row, 'button') }))
    expect(first.field.name).toBe(second.field.name)
    expect(first.field.description).toContain('seat-access-coordinator')
    expect(second.field.description).toContain('ops-lead')
    expect(first.field.description).not.toBe(second.field.description)
    expect(first.button.description).not.toBe(second.button.description)
  })

  it('found by the person\'s name alone, a Space hold closes that person\'s follow-up and Enter closes nothing',
     async () => {
    const view = await lastInch()
    const d = ROWS.find((r) => r.member_ref === 'row-d-flight')!
    const field = view.getByRole('textbox', { name: new RegExp(`^${d.member_ref} `) })
    fireEvent.change(field, { target: { value: 'called his desk line' } })
    const button = view.getByRole('button', { name: new RegExp(`^${d.member_ref} `) })
    expect((button as HTMLButtonElement).disabled).toBe(false)
    button.focus()
    fireEvent.keyDown(button, { key: 'Enter' })
    await pass(HOLD_MS + 120)
    expect(view.calls.filter((c) => c.url.includes('/resolve'))).toHaveLength(0)
    fireEvent.keyDown(button, { key: ' ' })
    await fullHold(HOLD_MS)
    const post = await waitFor(() => {
      const c = view.calls.find((x) => x.url.includes('/resolve'))
      expect(c).toBeTruthy()
      return c!
    })
    expect(post.url).toBe(`/api/console/escalations/${d.task_id}/resolve`)
    expect(JSON.parse(String(post.init!.body)))
      .toEqual({ reason: 'called his desk line' })
  })

  it('adds no person data to the screen: each row shows its person once, as before',
     async () => {
    const { rows } = await lastInch()
    rows.forEach((row, i) => {
      const ref = ROWS[i].member_ref
      expect(row.textContent!.split(ref).length - 1).toBe(1)
      expect(row.querySelector('.escwho')!.textContent).toBe(ref)
    })
  })

  it('finds no axe violation over the seven rows and their acts', async () => {
    const view = await lastInch()
    const result = await axe.run(view.container, { resultTypes: ['violations'] })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })
})
