// Issue 679: an appeal's outcome that she cannot see in its own receipt's
// status is told beside that receipt and nowhere else. Each case drives the
// production router's report page the way a member does (typing, clicking,
// moving focus) with fictional replies held open by the case. The fictional
// server's words repeat what it was sent and for which receipt, so what she
// reads on the page shows which words went where.
import { act, cleanup, fireEvent, screen, within } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { at, deferred, response } from './FrontDoor.fixture'
import reviewResponseWords from './review_response_words.json'

const unconfirmedReview = reviewResponseWords.unconfirmed
const unconfirmedReviewFull = `${reviewResponseWords.unconfirmed} ${reviewResponseWords.retry}`

const A = 'fictional-ramp-receipt'
const B = 'fictional-sink-receipt'
const C = 'fictional-door-receipt'
const Z = 'fictional-gate-receipt'
const question = 'What is wrong with how this was handled?'
const statusLink = "Your report's status"
const heading = 'If someone may be in danger, call 911 now'
const REPORT_ID: Record<string, string> = { [A]: '10000000-0000-4000-8000-000000000051',
  [B]: '10000000-0000-4000-8000-000000000052', [C]: '10000000-0000-4000-8000-000000000053',
  [Z]: '10000000-0000-4000-8000-000000000054' }

afterEach(() => { cleanup(); vi.restoreAllMocks() })

type Held = { appeal: string | null; words: string; reply: ReturnType<typeof deferred> }

function report(receipt: string) {
  return { disposition: 'admitted', card_id: REPORT_ID[receipt].replace(/5(\d)$/, '6$1'),
    report_id: REPORT_ID[receipt], emergency_redirect: false, receipt, render_token: `${receipt}-render` }
}
const heard = (h: Held) => `Fictional review of ${h.appeal} received: ${h.words}`

// Every POST to the report door waits until the case releases its reply;
// with holdSeals, so does every render seal.
async function openPage(options: { elevate?: boolean; holdSeals?: boolean } = {}) {
  const held: Held[] = []
  const seals: string[] = []
  const heldSeals: ReturnType<typeof deferred>[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: options.elevate === true })
    if (url.endsWith('/deflection-rendered')) {
      seals.push(url)
      if (!options.holdSeals) return response({ sealed: true, already_sealed: false })
      const seal = deferred()
      heldSeals.push(seal)
      return seal.promise
    }
    if (url !== '/api/reports' || init?.method !== 'POST') return new Response(null, { status: 404 })
    const body = JSON.parse(String(init.body))
    const reply = deferred()
    held.push({ appeal: body.appeal?.receipt ?? null, words: body.content_text, reply })
    return reply.promise
  })
  await at('/')
  return { held, seals, heldSeals }
}

function sendReport(words: string) {
  fireEvent.change(screen.getByLabelText('What is happening, and where?'), { target: { value: words } })
  fireEvent.click(screen.getByRole('button', { name: 'Send report' }))
}
function appeal(words: string) {
  fireEvent.change(screen.getByLabelText(question), { target: { value: words } })
  fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
}
async function release(h: Held, outcome: 'success' | 'lost' | 'refused') {
  await act(async () => {
    if (outcome === 'success') h.reply.resolve(response({ words: heard(h) }))
    else if (outcome === 'lost') h.reply.reject(Error('fictional connection ended'))
    else h.reply.resolve(new Response('{}', { status: 503, headers: { 'Content-Type': 'application/json' } }))
  })
}
const status = () => document.getElementById('report-status')!
// What the page tells her about one receipt outside the receipt on screen.
function noticeFor(receipt: string) {
  const found = [...document.querySelectorAll('main .banner')].filter(el =>
    !el.closest('[id="report-status"]') && el.querySelector(`a[href="/r/${receipt}"]`))
  expect(found.length, `notices for ${receipt}`).toBeLessThanOrEqual(1)
  return found[0] as HTMLElement | undefined
}
function otherLinks(el: Element, receipt: string) {
  return [...el.querySelectorAll('a[href^="/r/"]')].map(a => a.getAttribute('href')).filter(h => h !== '/r/' + receipt)
}

// She reports A, asks for review of A, then reports B before A's reply is back.
async function appealOnAThenB(why = 'The fictional ramp is still closed.') {
  const page = await openPage()
  sendReport('The fictional ramp needs repair.')
  await act(async () => page.held[0].reply.resolve(response(report(A))))
  appeal(why)
  sendReport('The fictional sink needs repair.')
  await act(async () => page.held[2].reply.resolve(response(report(B))))
  expect(screen.getByRole('link', { name: statusLink }).getAttribute('href')).toBe('/r/' + B)
  return page
}

it('tells her that her appeal on A was received when its reply comes after B, beside A only and without moving her', async () => {
  const { held } = await appealOnAThenB()
  const why = screen.getByLabelText<HTMLTextAreaElement>(question)
  why.focus()
  fireEvent.change(why, { target: { value: 'The fictional sink was closed wrongly.' } })
  await release(held[1], 'success')
  const told = noticeFor(A)!
  // The mark belongs to the server's sentence itself, not to the receipt link's.
  const said = [...told.querySelectorAll('p')].find(p => p.textContent?.includes(heard(held[1])))!
  expect(said.querySelector('small')?.textContent).toBe('DRAFT — not seated')
  expect(told.textContent).not.toContain(unconfirmedReview)
  expect(otherLinks(told, A)).toEqual([])
  expect(told.closest('main')).not.toBeNull()
  expect(told.closest('[aria-live="polite"]')).not.toBeNull()
  expect(status().textContent).not.toContain(heard(held[1]))
  expect(document.activeElement).toBe(why)
  expect(why.value).toBe('The fictional sink was closed wrongly.')
})

// Three receipts, an appeal held on each, the replies released in every
// order, each receipt given each outcome in turn.
const outcomes = [['success', 'lost', 'refused'], ['lost', 'refused', 'success'], ['refused', 'success', 'lost']] as const
const orders = [[0, 1, 2], [0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0]]
const cases = outcomes.flatMap(given => orders.map(order => [given.join('/'), order.join(''), given, order] as const))
it.each(cases)('three receipts (A/B/C %s), replies in order %s: each outcome stays with its own receipt', async (_g, _o, given, order) => {
  const { held } = await openPage()
  const receipts = [A, B, C]
  const appeals: Held[] = []
  for (const [i, receipt] of receipts.entries()) {
    sendReport(`Fictional report ${i + 1}.`)
    await act(async () => held[held.length - 1].reply.resolve(response(report(receipt))))
    appeal(`Fictional appeal ${i + 1}.`)
    appeals.push(held[held.length - 1])
  }
  const onC = screen.getByRole('link', { name: statusLink })
  expect(onC.getAttribute('href')).toBe('/r/' + C)
  onC.focus()
  for (const i of order) await release(appeals[i], given[i])
  expect(appeals.map(h => h.appeal)).toEqual(receipts)
  expect(document.activeElement).toBe(onC)
  // A and B: told beside their own receipt, never beside another.
  for (const i of [0, 1]) {
    const told = noticeFor(receipts[i])!
    expect(told, `nothing tells her about ${receipts[i]}`).toBeDefined()
    expect(otherLinks(told, receipts[i])).toEqual([])
    if (given[i] === 'success') {
      expect(told.textContent).toContain(heard(appeals[i]))
      expect(told.textContent).not.toContain(unconfirmedReview)
    } else {
      expect(told.textContent).toContain(unconfirmedReview)
      expect(within(told).getByRole('button', { name: 'Say this is wrong' })).toBeTruthy()
    }
  }
  // C, on screen: its own status, as before, and nothing about A or B in it.
  expect(noticeFor(C)).toBeUndefined()
  if (given[2] === 'success') {
    expect(status().textContent).toContain(heard(appeals[2]))
    expect(screen.queryByLabelText(question)).toBeNull()
  } else {
    expect(status().textContent).toContain(unconfirmedReview)
    expect(screen.getByLabelText<HTMLTextAreaElement>(question).value).toBe('Fictional appeal 3.')
  }
  for (const i of [0, 1]) expect(status().textContent).not.toContain(heard(appeals[i]))
})

// Her retry from A's notice: her words as she sent them, for A, and only A.
it.each(['received', 'lost again'])('her retry on A from its notice sends her words as sent, for A only (%s)', async outcome => {
  const { held } = await appealOnAThenB('The fictional ramp is still closed.')
  await release(held[1], 'refused')
  const why = screen.getByLabelText<HTMLTextAreaElement>(question)
  why.focus()
  fireEvent.change(why, { target: { value: 'A fictional draft about the sink.' } })
  const bStatus = status().textContent
  fireEvent.click(within(noticeFor(A)!).getByRole('button', { name: 'Say this is wrong' }))
  expect(noticeFor(A)!.textContent).not.toContain(unconfirmedReview)
  await release(held[3], outcome === 'received' ? 'success' : 'lost')
  const told = noticeFor(A)!
  if (outcome === 'received') {
    expect(told.textContent).toContain(`Fictional review of ${A} received: The fictional ramp is still closed.`)
    expect(told.textContent).not.toContain('A fictional draft about the sink.')
    expect(told.textContent).not.toContain(unconfirmedReview)
  } else {
    expect(told.textContent).toContain(unconfirmedReview)
  }
  expect(otherLinks(told, A)).toEqual([])
  expect(noticeFor(B)).toBeUndefined()
  expect(status().textContent).toBe(bStatus)
  expect(why.value).toBe('A fictional draft about the sink.')
})

it('an emergency answer to her retry replaces A’s notice with A’s own direction, first and sealed once', async () => {
  const { held, seals } = await appealOnAThenB('Someone is trapped at the fictional ramp.')
  await release(held[1], 'lost')
  fireEvent.click(within(noticeFor(A)!).getByRole('button', { name: 'Say this is wrong' }))
  await act(async () => held[3].reply.resolve(response({ disposition: 'appealed',
    report_id: REPORT_ID[A], words: null, emergency_redirect: true })))
  expect(noticeFor(A)).toBeUndefined()
  expect(document.body.textContent).not.toContain(unconfirmedReview)
  const direction = screen.getByRole('region', { name: heading })
  expect(within(direction).getByRole('link', { name: statusLink }).getAttribute('href')).toBe('/r/' + A)
  expect(direction.compareDocumentPosition(status()) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
  expect(direction.textContent).toContain('This guidance was recorded.')
  expect(seals).toEqual([`/api/reports/${REPORT_ID[A]}/deflection-rendered`])
})

it('a new appeal on A clears A’s notice: once received, nothing says it was not', async () => {
  const { held } = await openPage()
  sendReport('The fictional ramp needs repair.')
  await act(async () => held[0].reply.resolve(response(report(A))))
  appeal('The fictional ramp is still closed.')
  await release(held[1], 'lost')
  expect(status().textContent).toContain(unconfirmedReview)
  fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
  await release(held[2], 'success')
  expect(status().textContent).toContain(heard(held[2]))
  sendReport('The fictional sink needs repair.')
  await act(async () => held[3].reply.resolve(response(report(B))))
  expect(document.body.textContent).not.toContain(unconfirmedReview)
  expect(noticeFor(A)).toBeUndefined()
})

it('A’s direction keeps its recorded line, sealed once, when B’s own emergency replaces the page', async () => {
  const { held, seals } = await openPage()
  sendReport('The fictional ramp needs repair.')
  await act(async () => held[0].reply.resolve(response(report(A))))
  appeal('Someone is trapped at the fictional ramp.')
  sendReport('Someone needs help at the fictional sink.')
  await act(async () => held[1].reply.resolve(response({ disposition: 'appealed',
    report_id: REPORT_ID[A], words: null, emergency_redirect: true })))
  expect(screen.getByRole('region', { name: heading }).textContent).toContain('This guidance was recorded.')
  await act(async () => held[2].reply.resolve(response({ ...report(B), emergency_redirect: true })))
  const moved = screen.getByRole('region', { name: heading })
  expect(within(moved).getByRole('link', { name: statusLink }).getAttribute('href')).toBe('/r/' + A)
  expect(moved.textContent).toContain('This guidance was recorded.')
  expect(seals.filter(s => s.includes(REPORT_ID[A]))).toHaveLength(1)
  expect(seals.filter(s => s.includes(REPORT_ID[B]))).toHaveLength(1)
})

const emergencyFor = (receipt: string) => response({ disposition: 'appealed',
  report_id: REPORT_ID[receipt], words: null, emergency_redirect: true })

it('a render seal still pending when its direction moves is confirmed on the moved direction, once', async () => {
  const { held, seals, heldSeals } = await openPage({ holdSeals: true })
  sendReport('The fictional ramp needs repair.')
  await act(async () => held[0].reply.resolve(response(report(A))))
  appeal('Someone is trapped at the fictional ramp.')
  sendReport('Someone needs help at the fictional sink.')
  await act(async () => held[1].reply.resolve(emergencyFor(A)))
  expect(heldSeals).toHaveLength(1)
  await act(async () => held[2].reply.resolve(response({ ...report(B), emergency_redirect: true })))
  const moved = screen.getByRole('region', { name: heading })
  expect(within(moved).getByRole('link', { name: statusLink }).getAttribute('href')).toBe('/r/' + A)
  expect(moved.textContent).not.toContain('This guidance was recorded.')
  await act(async () => heldSeals[0].resolve(response({ sealed: true, already_sealed: false })))
  expect(moved.textContent).toContain('This guidance was recorded.')
  expect(seals.filter(s => s.includes(REPORT_ID[A]))).toHaveLength(1)
})

it('an earlier receipt’s direction is read before any notice', async () => {
  const { held } = await openPage()
  sendReport('The fictional gate needs repair.')
  await act(async () => held[0].reply.resolve(response(report(Z))))
  appeal('Someone is trapped at the fictional gate.')
  sendReport('The fictional ramp needs repair.')
  await act(async () => held[2].reply.resolve(response(report(A))))
  appeal('The fictional ramp is still closed.')
  sendReport('The fictional sink needs repair.')
  await act(async () => held[4].reply.resolve(response(report(B))))
  await release(held[3], 'lost')
  await act(async () => held[1].reply.resolve(emergencyFor(Z)))
  const direction = screen.getByRole('region', { name: heading })
  const told = noticeFor(A)!
  expect(direction.closest('main')).toBe(told.closest('main'))
  expect(direction.compareDocumentPosition(told) & Node.DOCUMENT_POSITION_FOLLOWING,
    'a notice is read before the direction').toBeTruthy()
})

it('a failure she saw in A’s own status is told again beside A’s link once A leaves the screen', async () => {
  const { held } = await openPage()
  sendReport('The fictional ramp needs repair.')
  await act(async () => held[0].reply.resolve(response(report(A))))
  appeal('The fictional ramp is still closed.')
  await release(held[1], 'lost')
  expect(status().textContent).toContain(unconfirmedReview)
  expect(noticeFor(A)).toBeUndefined()
  sendReport('The fictional sink needs repair.')
  // While B is out, A's receipt is no longer on screen: the notice says it.
  expect(noticeFor(A)!.textContent).toContain(unconfirmedReviewFull)
  await act(async () => held[2].reply.resolve(response(report(B))))
  const told = noticeFor(A)!
  expect(told.textContent).toContain(unconfirmedReviewFull)
  expect(within(told).getByRole('button', { name: 'Say this is wrong' })).toBeTruthy()
  expect(otherLinks(told, A)).toEqual([])
  expect(status().textContent).not.toContain(unconfirmedReview)
})

it('notices stay on the page that her own report’s emergency direction replaces', async () => {
  const { held } = await openPage()
  sendReport('The fictional ramp needs repair.')
  await act(async () => held[0].reply.resolve(response(report(A))))
  appeal('The fictional ramp is still closed.')
  sendReport('Someone needs help at the fictional sink.')
  await release(held[1], 'lost')
  await act(async () => held[2].reply.resolve(response({ ...report(B), emergency_redirect: true })))
  const primary = screen.getByRole('main')
  expect(within(primary).getByRole('link', { name: statusLink }).getAttribute('href')).toBe('/r/' + B)
  const told = [...document.querySelectorAll('.banner')].filter(el => el.querySelector(`a[href="/r/${A}"]`))
  expect(told).toHaveLength(1)
  expect(told[0].textContent).toContain(unconfirmedReviewFull)
  expect(within(told[0] as HTMLElement).getByRole('button', { name: 'Say this is wrong' })).toBeTruthy()
  expect(otherLinks(told[0], A)).toEqual([])
})

// THE RULE, over the page's states: the page never moves her focus off a
// telephone link. For every telephone link the page shows in each state
// (B pending, failed, queued or received; with and without an earlier
// receipt's direction on the page; with and without the in-form guidance),
// her focus is put on it and one late event is delivered; her focus must
// still be on a telephone link with the same number, in the document.
type Late = 'late emergency' | 'late success' | 'late failure' | 'retry received' | 'retry lost'
  | 'retry emergency' | 'completion admitted' | 'completion queued' | 'completion failed' | 'completion emergency'
type BState = 'pending' | 'failed' | 'queued' | 'received'
const lateEvents: Late[] = ['late emergency', 'late success', 'late failure', 'retry received', 'retry lost', 'retry emergency']
const completions: Late[] = ['completion admitted', 'completion queued', 'completion failed', 'completion emergency']

function whereIs(link: Element) {
  if (link.closest('.intake-emergency-guidance')) return 'in-form guidance'
  if (link.closest('.deflection')) return 'direction'
  if (link.closest('[id="report-status"]')) return 'status'
  if (link.closest('.safety-line')) return 'standing line'
  return 'elsewhere'
}
// Excluded, by name: a completion replaces B's pending banner, and neither
// "Received." nor her own report's emergency direction carries Campus
// Facilities' number, so there is no link with that number to keep her on
// (main and pull request 681 do the same).
function excluded(where: string, href: string | null, late: Late) {
  if (where === 'status' && href === 'tel:555-0100' && (late === 'completion admitted' || late === 'completion emergency')) {
    return 'the pending banner is replaced by content without that number'
  }
  return null
}

async function reach(bState: BState, direction: boolean, elevate: boolean, retry: boolean) {
  const { held } = await openPage({ elevate })
  const last = () => held[held.length - 1]
  let z: Held | undefined
  if (direction) {
    sendReport('The fictional gate needs repair.')
    await act(async () => last().reply.resolve(response(report(Z))))
    appeal('Someone is trapped at the fictional gate.')
    z = last()
  }
  sendReport('The fictional ramp needs repair.')
  await act(async () => last().reply.resolve(response(report(A))))
  appeal('The fictional ramp is still closed.')
  const a = last()
  if (retry) await release(a, 'lost')
  sendReport('The fictional sink needs repair.')
  const b = last()
  let r: Held | undefined
  if (retry) {
    fireEvent.click(within(noticeFor(A)!).getByRole('button', { name: 'Say this is wrong' }))
    r = last()
  }
  if (z) await act(async () => z.reply.resolve(emergencyFor(Z)))
  await act(async () => {
    if (bState === 'failed') b.reply.reject(Error('fictional connection ended'))
    else if (bState === 'queued') b.reply.resolve(response({ disposition: 'queued', card_id: null,
      report_id: null, emergency_redirect: false, receipt: null, render_token: null }))
    else if (bState === 'received') b.reply.resolve(response(report(B)))
  })
  return { a, b, r: r! }
}

async function deliver(late: Late, { a, b, r }: { a: Held; b: Held; r: Held }) {
  await act(async () => {
    if (late === 'late emergency') a.reply.resolve(emergencyFor(A))
    else if (late === 'late success') a.reply.resolve(response({ words: heard(a) }))
    else if (late === 'late failure') a.reply.reject(Error('fictional connection ended'))
    else if (late === 'retry received') r.reply.resolve(response({ words: heard(r) }))
    else if (late === 'retry lost') r.reply.reject(Error('fictional connection ended'))
    else if (late === 'retry emergency') r.reply.resolve(emergencyFor(A))
    else if (late === 'completion admitted') b.reply.resolve(response(report(B)))
    else if (late === 'completion queued') b.reply.resolve(response({ disposition: 'queued', card_id: null,
      report_id: null, emergency_redirect: false, receipt: null, render_token: null }))
    else if (late === 'completion failed') b.reply.reject(Error('fictional report reply lost'))
    else b.reply.resolve(response({ ...report(B), emergency_redirect: true }))
  })
}

const table = (['pending', 'failed', 'queued', 'received'] as BState[]).flatMap(bState =>
  [false, true].flatMap(direction => [false, true].flatMap(elevate =>
    [...lateEvents, ...(bState === 'pending' ? completions : [])].map(late =>
      [bState, direction ? 'with' : 'without', elevate ? 'shown' : 'hidden', late, direction, elevate] as const))))

it.each(table)('B %s, %s an earlier direction, in-form guidance %s: %s keeps her on the telephone link she is on',
  async (bState, _d, _e, late, direction, elevate) => {
    const retry = late.startsWith('retry')
    let steps = await reach(bState, direction, elevate, retry)
    const count = document.querySelectorAll('a[href^="tel:"]').length
    expect(count).toBeGreaterThanOrEqual(2)
    let checked = 0
    for (let i = 0; i < count; i++) {
      // A fresh page for each link: one late event per page.
      if (i > 0) {
        cleanup(); vi.restoreAllMocks()
        steps = await reach(bState, direction, elevate, retry)
      }
      const link = document.querySelectorAll<HTMLElement>('a[href^="tel:"]')[i]
      const where = whereIs(link)
      const href = link.getAttribute('href')
      if (excluded(where, href, late)) continue
      link.focus()
      expect(document.activeElement).toBe(link)
      await deliver(late, steps)
      const now = document.activeElement
      expect(now?.matches('a[href^="tel:"]'), `${late} took her off ${where} ${href}`).toBe(true)
      expect(now?.isConnected).toBe(true)
      expect(now?.getAttribute('href')).toBe(href)
      // Issue 1038: her own emergency replaces the page that held the in-form
      // guidance; the nearest link with her number is in the direction.
      const part = where === 'in-form guidance' && late === 'completion emergency' ? 'direction' : where
      expect(whereIs(now!), 'she was moved to another part of the page').toBe(part)
      checked++
    }
    expect(checked).toBeGreaterThan(0)
  }, 60_000)

// What a completion and a late direction spared before this rule, besides
// telephone links: the standing line's other control, and an earlier
// direction's own controls.
it.each([
  ['the standing line’s emergency-help link', 'completion'],
  ['the standing line’s emergency-help link', 'late emergency'],
  ['an earlier direction’s own status link', 'completion'],
  ['an earlier direction’s own status link', 'late emergency'],
] as const)('leaves her on %s when a %s arrives', async (control, late) => {
  const { held } = await openPage()
  sendReport('The fictional gate needs repair.')
  await act(async () => held[0].reply.resolve(response(report(Z))))
  appeal('Someone is trapped at the fictional gate.')
  sendReport('The fictional ramp needs repair.')
  await act(async () => held[2].reply.resolve(response(report(A))))
  appeal('Someone is trapped at the fictional ramp.')
  sendReport('The fictional sink needs repair.')
  await act(async () => held[1].reply.resolve(emergencyFor(Z)))
  const target = control.startsWith('the standing line')
    ? within(screen.getAllByRole('note', { name: 'Emergency guidance' })[0]).getByRole('link', { name: 'Is this an emergency?' })
    : within(screen.getByRole('region', { name: heading })).getByRole('link', { name: statusLink })
  target.focus()
  await act(async () => {
    if (late === 'completion') held[4].reply.resolve(response(report(B)))
    else held[3].reply.resolve(emergencyFor(A))
  })
  expect(target.isConnected).toBe(true)
  expect(document.activeElement).toBe(target)
})

it('a telephone link she left herself is not given back to her when B’s status is drawn anew', async () => {
  const { held } = await openPage()
  sendReport('The fictional sink needs repair.')
  const pending = within(status()).getByRole('link', { name: '555-0100 (demo)' })
  pending.focus()
  await act(async () => { pending.blur() })
  expect(document.activeElement).toBe(document.body)
  await act(async () => held[0].reply.resolve(response({ disposition: 'queued', card_id: null,
    report_id: null, emergency_redirect: false, receipt: null, render_token: null })))
  expect(document.activeElement).toBe(status())
})
