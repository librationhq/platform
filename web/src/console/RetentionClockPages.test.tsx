import axe from 'axe-core'
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { Retention, type RetentionClockItem, type RetentionListing } from './Retention'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

// The panel reads its clocks 100 at a time. The stand-in below pages the way
// packages/spine/retention.py `page_retention_clocks` does (its own tests are
// test_retention_clock_pages.py). Fictional data only.

const SHIELD = { handle: 'shield-officer', display_name: 'Shield Officer' }
const id = (kind: number, n: number) => `${kind}0000000-0000-4000-8000-${String(n).padStart(12, '0')}`
const day = (n: number) => new Date(Date.UTC(2027, 0, 1 + n)).toISOString()

function clock(n: number): RetentionClockItem {
  return {
    clock_id: id(1, n), card_id: id(2, n), report_id: id(3, n), subject_ref: `report:${id(3, n)}`,
    data_class: 'report_content', policy_ref: 'meridian-30d-v1', state: 'running',
    expires_at: day(n), shredded: false, open_pauses: [],
  }
}

let clocks: RetentionClockItem[]
let gets: string[]
let answerGet: (url: URL, normal: () => RetentionListing) => Response | Promise<Response>
let answerPost: (url: string) => Response

const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })
const place = (c: RetentionClockItem) => `${c.expires_at}_${c.clock_id}`

function listing(url: URL): RetentionListing {
  const order = [...clocks].sort((a, b) => (place(a) < place(b) ? -1 : 1))
  const after = url.searchParams.get('clocks_after') ?? ''
  const before = order.filter((c) => place(c) <= after).length
  const cut = order.slice(before, before + 100)
  const keep = url.searchParams.get('keep_clock')
  return {
    active_policy: null, policy_history: [], pending_proposals: [],
    legal_holds: [{ hold_id: id(9, 1), scope: { kind: 'tenant' }, placed_by: 'dean-rivera', placed_at: day(0), lifted_at: null }],
    clocks: cut,
    can_manage_policy: true, can_manage_holds: true, can_manage_person_holds: true,
    clocks_page: {
      readable: true, total: order.length, before,
      next_after: before + cut.length < order.length ? place(cut[cut.length - 1]) : null,
      kept: order.find((c) => c.clock_id === keep && !cut.includes(c)) ?? null,
    },
  }
}

function Scoped({ seat }: { seat: { handle: string; display_name?: string } }) {
  const drafts = useSeatMemory(seat.handle)
  return <Drafts.Provider value={drafts}><Retention seat={seat} /></Drafts.Provider>
}
const tree = (seat = SHIELD) => <SeatMemoryScope><Scoped seat={seat} /></SeatMemoryScope>

// Read from the DOM, not by role: a page holds 100 forms, and jsdom weighs the style of
// every element for a role query.
const shown = () => [...document.querySelectorAll<HTMLElement>('article')].filter((a) => /^Clock /.test(a.textContent!))
const shownIds = () => shown().map((a) => /report:(\S{36})/.exec(a.textContent!)![1])
const row = (n: number) => shown().find((a) => a.textContent!.includes(id(3, n)))!
const buttonsIn = (root: ParentNode, name: RegExp) =>
  [...root.querySelectorAll('button')].filter((b) => name.test(b.textContent!))
const buttons = (name: string) => buttonsIn(document, new RegExp(`^${name}$`))
const liftReason = () => document.getElementById(
  [...document.querySelectorAll('label')].find((l) => /Why this legal hold is lifted/.test(l.textContent!))!.htmlFor,
)!
const line = (text: string) => screen.findByText(text)

async function later(times = 1) {
  for (let i = 0; i < times; i += 1) {
    const from = gets.length
    fireEvent.click(buttons('Later clocks')[0])
    await waitFor(() => expect(gets.length).toBe(from + 1))
    await waitFor(() => expect(screen.queryByText('Refreshing retention clocks…')).toBeNull())
  }
}

function sign(article: HTMLElement, hold: RegExp, confirm: RegExp) {
  fireEvent.keyDown(buttonsIn(article, hold)[0], { key: 'Enter' })
  const yes = buttonsIn(article, confirm)[0]
  fireEvent.keyDown(yes.closest('.confirmstep')!, { key: 'Tab' })
  fireEvent.focus(yes)
  fireEvent.keyDown(yes, { key: 'Enter' })
  fireEvent.click(yes, { clientX: 0, clientY: 0 })
}

beforeEach(() => {
  clocks = Array.from({ length: 250 }, (_, n) => clock(n))
  gets = []
  answerGet = (_url, normal) => json(normal())
  answerPost = () => json({ ok: true })
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    if (init?.method === 'POST') return answerPost(String(input))
    const url = new URL(String(input), 'http://console.example.edu')
    gets.push(url.search)
    return answerGet(url, () => listing(url))
  })
})
afterEach(() => { cleanup(); vi.restoreAllMocks() })

describe('Retention clocks, a page at a time', () => {
  it('shows the true total with the first 100, and every clock on exactly one page', async () => {
    render(tree())
    await line('Clocks 1 to 100 of 250')
    const seen = [...shownIds()]
    await later()
    await line('Clocks 101 to 200 of 250')
    seen.push(...shownIds())
    await later()
    await line('Clocks 201 to 250 of 250')
    seen.push(...shownIds())
    expect(seen).toEqual(clocks.map((c) => c.report_id))
    expect(buttons('Later clocks')[0].getAttribute('aria-disabled')).toBe('true')
    fireEvent.click(buttons('Earlier clocks')[0])
    await line('Clocks 101 to 200 of 250')
    fireEvent.click(buttons('Earlier clocks')[0])
    await line('Clocks 1 to 100 of 250')
    expect(gets).toHaveLength(5)
  })

  it('says the total of a list that fits on one page, and offers no other page', async () => {
    clocks = clocks.slice(0, 45)
    render(tree())
    await line('Clocks 1 to 45 of 45')
    expect(buttons('Later clocks')).toEqual([])
  })

  it('keeps the focus on the pressed button, and takes it to the count from the buttons below the list', async () => {
    render(tree())
    await line('Clocks 1 to 100 of 250')
    const top = buttons('Later clocks')[0]
    top.focus()
    await later(2)
    expect(document.activeElement).toBe(top)
    const below = buttons('Earlier clocks')[1]
    below.focus()
    fireEvent.click(below)
    await line('Clocks 101 to 200 of 250')
    expect(document.activeElement?.textContent).toBe('Clocks 101 to 200 of 250')
  })

  it('still shows a resumed clock that left its page, after one read of that page', async () => {
    clocks[220] = { ...clocks[220], state: 'paused', open_pauses: [
      { pause_id: id(5, 1), cause: 'hold', paused_by: 'dean-rivera', paused_at: day(0), is_worker_pause: false },
    ] }
    clocks.push(...Array.from({ length: 200 }, (_, n) => clock(300 + n)))
    render(tree())
    await line('Clocks 1 to 100 of 450')
    await later(2)
    const from = gets.length
    answerPost = () => {
      clocks[220] = { ...clocks[220], state: 'running', expires_at: day(900), open_pauses: [] }
      return json({ ok: true })
    }
    fireEvent.change(within(row(220)).getByLabelText(/Why this clock is resumed/), { target: { value: 'Review ended' } })
    sign(row(220), /Hold to resume clock/, /Confirm: resume clock/)
    await screen.findByText(`Resumed retention clock ${id(1, 220)}.`)
    await line('Clocks 201 to 300 of 450')
    expect(shown()).toHaveLength(101)
    expect(within(row(220)).getByText('This clock now stands on another page of the list.')).toBeTruthy()
    expect(gets.slice(from)).toHaveLength(1)
    expect(gets[from]).toContain(`keep_clock=${id(1, 220)}`)
    await later()
    expect(shown()).toHaveLength(100)
    expect(gets[gets.length - 1]).not.toContain('keep_clock')
  })

  it('shows a refusal beside its clock on a later page, also when that clock has left the page', async () => {
    render(tree())
    await line('Clocks 1 to 100 of 250')
    await later()
    answerPost = () => {
      clocks[120] = { ...clocks[120], expires_at: day(900) }
      return json({ detail: 'conflict' }, 409)
    }
    fireEvent.change(within(row(120)).getByLabelText(/Why this clock is paused/), { target: { value: 'Discovery' } })
    sign(row(120), /Hold to pause clock/, /Confirm: pause clock/)
    await waitFor(() => expect(within(row(120)).getByText(/conflicts with the current state/)).toBeTruthy())
    expect(screen.getAllByText(/conflicts with the current state/)).toHaveLength(1)
    expect(screen.getByText('Clocks 101 to 200 of 250')).toBeTruthy()
  })

  it('never shows a refusal nowhere, and keeps unsent words, when the page is turned', async () => {
    answerPost = () => json({ detail: [] }, 422)
    render(tree())
    await line('Clocks 1 to 100 of 250')
    fireEvent.change(within(row(7)).getByLabelText(/Why this clock is paused/), { target: { value: 'Words not yet sent' } })
    sign(row(7), /Hold to pause clock/, /Confirm: pause clock/)
    await waitFor(() => expect(within(row(7)).getByText(/Check the entered values/)).toBeTruthy())
    fireEvent.click(buttons('Later clocks')[0])
    expect(shown()).toHaveLength(0)
    expect(screen.getAllByText(/Check the entered values/)).toHaveLength(1)
    await line('Clocks 101 to 200 of 250')
    expect(screen.getAllByText(/Check the entered values/)).toHaveLength(1)
    fireEvent.click(buttons('Earlier clocks')[0])
    await line('Clocks 1 to 100 of 250')
    expect(within(row(7)).getByText(/Check the entered values/)).toBeTruthy()
    expect(within(row(7)).getByLabelText<HTMLInputElement>(/Why this clock is paused/).value).toBe('Words not yet sent')
  })

  it('leaves the rest of the panel mounted while a page is read, and no form of the page that goes', async () => {
    render(tree())
    await line('Clocks 1 to 100 of 250')
    const lift = liftReason()
    lift.focus()
    let release = () => {}
    answerGet = (_url, normal) => new Promise((r) => { release = () => r(json(normal())) })
    fireEvent.click(buttons('Later clocks')[0])
    await line('Refreshing retention clocks…')
    expect(shown()).toHaveLength(0)
    await act(async () => release())
    await line('Clocks 101 to 200 of 250')
    expect(liftReason()).toBe(lift)
    expect(document.activeElement).toBe(lift)
  })

  it('keeps legal holds and their forms when the clocks cannot be read, and says which part is missing', async () => {
    const sentence = 'Retention clocks could not be read from the server. Refresh before acting.'
    const broken: Array<[string, (l: RetentionListing) => unknown]> = [
      ['the server could not read them', (l) => ({ ...l, clocks: [], clocks_page: { readable: false, total: null, before: null, next_after: null, kept: null } })],
      ['a clock is malformed', (l) => ({ ...l, clocks: [{ ...l.clocks[0], clock_id: ' x ' }, ...l.clocks.slice(1)] })],
      ['a clock is there twice', (l) => ({ ...l, clocks: [l.clocks[1], ...l.clocks.slice(1)] })],
      ['a clock is missing and the counts do not say so', (l) => ({ ...l, clocks: l.clocks.slice(1), clocks_page: { ...l.clocks_page!, next_after: null } })],
      ['no total', (l) => ({ ...l, clocks_page: { ...l.clocks_page!, total: undefined } })],
      ['the page is null', (l) => ({ ...l, clocks_page: null })],
    ]
    for (const [label, damage] of broken) {
      answerGet = (_url, normal) => json(damage(normal()))
      render(tree())
      expect(await line(sentence), label).toBeTruthy()
      expect(shown(), label).toHaveLength(0)
      expect(screen.queryByText(/No report retention clocks/), label).toBeNull()
      expect(buttonsIn(document, /Hold to lift legal hold/), label).toHaveLength(1)
      expect(buttonsIn(document, /Hold to place legal hold/), label).toHaveLength(1)
      cleanup()
    }
  })

  it('a page that fails to load takes no hold with it, and the way back works', async () => {
    render(tree())
    await line('Clocks 1 to 100 of 250')
    const normal = answerGet
    answerGet = () => json({ detail: 'down' }, 500)
    fireEvent.click(buttons('Later clocks')[0])
    await line('Retention clocks could not be read from the server. Refresh before acting.')
    expect(buttonsIn(document, /Hold to lift legal hold/)).toHaveLength(1)
    answerGet = normal
    fireEvent.click(buttons('Refresh')[0])
    await line('Clocks 101 to 200 of 250')
    fireEvent.click(buttons('Earlier clocks')[0])
    await line('Clocks 1 to 100 of 250')
  })

  it('shows every clock of an answer that knows no pages', async () => {
    answerGet = (_url, normal) => json({ ...normal(), clocks, clocks_page: undefined })
    render(tree())
    await waitFor(() => expect(shown()).toHaveLength(250))
    expect(screen.queryByText(/^Clocks /)).toBeNull()
  })

  it('starts another seat on the first page', async () => {
    const { rerender } = render(tree())
    await line('Clocks 1 to 100 of 250')
    await later()
    rerender(tree({ handle: 'dean-rivera', display_name: 'Dean Rivera' }))
    await line('Clocks 1 to 100 of 250')
    expect(gets[gets.length - 1]).toBe('?clocks_after=')
  })

  it('has no accessibility violation with both sets of page buttons on screen', async () => {
    clocks = clocks.slice(0, 101)
    answerGet = (_url, normal) => {
      const l = normal()
      const cut = l.clocks.slice(0, 3)
      return json({ ...l, clocks: cut, clocks_page: { ...l.clocks_page!, next_after: place(cut[2]) } })
    }
    const { container } = render(tree())
    await line('Clocks 1 to 3 of 101')
    expect(screen.getAllByRole('group', { name: 'Clocks 1 to 3 of 101' })).toHaveLength(2)
    const found = await axe.run(container, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa', 'best-practice'], rules: { region: { enabled: false }, 'color-contrast': { enabled: false } } })
    expect(found.violations.map((v) => v.id)).toEqual([])
  })
})
