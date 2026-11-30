// Issue 679: an appeal's outcome that she cannot see in its own receipt's
// status is told beside that receipt and nowhere else. Each case drives the
// production router's report page the way a member does (typing, clicking,
// moving focus) with fictional replies held open by the case. The fictional
// server's words repeat what it was sent and for which receipt, so what she
// reads on the page shows which words went where.
import { act, cleanup, fireEvent, screen, within } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { at, deferred, response } from './FrontDoor.fixture'

const A = 'fictional-ramp-receipt'
const B = 'fictional-sink-receipt'
const C = 'fictional-door-receipt'
const question = 'What is wrong with how this was handled?'
const statusLink = "Your report's status"
const heading = 'If someone may be in danger, call 911 now'
const REPORT_ID: Record<string, string> = { [A]: '10000000-0000-4000-8000-000000000051',
  [B]: '10000000-0000-4000-8000-000000000052', [C]: '10000000-0000-4000-8000-000000000053' }

afterEach(() => { cleanup(); vi.restoreAllMocks() })

type Held = { appeal: string | null; words: string; reply: ReturnType<typeof deferred> }

function report(receipt: string) {
  return { disposition: 'admitted', card_id: REPORT_ID[receipt].replace(/5(\d)$/, '6$1'),
    report_id: REPORT_ID[receipt], emergency_redirect: false, receipt, render_token: `${receipt}-render` }
}
const heard = (h: Held) => `Fictional review of ${h.appeal} received: ${h.words}`

// Every POST to the report door waits until the case releases its reply.
async function openPage() {
  const held: Held[] = []
  const seals: string[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (url === '/api/intake/safety-posture') return response({ elevate_safety_line: false })
    if (url.endsWith('/deflection-rendered')) { seals.push(url); return response({ sealed: true, already_sealed: false }) }
    if (url !== '/api/reports' || init?.method !== 'POST') return new Response(null, { status: 404 })
    const body = JSON.parse(String(init.body))
    const reply = deferred()
    held.push({ appeal: body.appeal?.receipt ?? null, words: body.content_text, reply })
    return reply.promise
  })
  await at('/')
  return { held, seals }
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
  expect(told.textContent).toContain(heard(held[1]))
  expect(told.textContent).toContain('DRAFT — not seated')
  expect(told.textContent).not.toContain('Not received.')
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
      expect(told.textContent).not.toContain('Not received.')
    } else {
      expect(told.textContent).toContain('Not received.')
      expect(within(told).getByRole('button', { name: 'Say this is wrong' })).toBeTruthy()
    }
  }
  // C, on screen: its own status, as before, and nothing about A or B in it.
  expect(noticeFor(C)).toBeUndefined()
  if (given[2] === 'success') {
    expect(status().textContent).toContain(heard(appeals[2]))
    expect(screen.queryByLabelText(question)).toBeNull()
  } else {
    expect(status().textContent).toContain('Not received.')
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
  expect(noticeFor(A)!.textContent).not.toContain('Not received.')
  await release(held[3], outcome === 'received' ? 'success' : 'lost')
  const told = noticeFor(A)!
  if (outcome === 'received') {
    expect(told.textContent).toContain(`Fictional review of ${A} received: The fictional ramp is still closed.`)
    expect(told.textContent).not.toContain('A fictional draft about the sink.')
    expect(told.textContent).not.toContain('Not received.')
  } else {
    expect(told.textContent).toContain('Not received.')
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
  expect(document.body.textContent).not.toContain('Not received.')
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
  expect(status().textContent).toContain('Not received.')
  fireEvent.click(screen.getByRole('button', { name: 'Say this is wrong' }))
  await release(held[2], 'success')
  expect(status().textContent).toContain(heard(held[2]))
  sendReport('The fictional sink needs repair.')
  await act(async () => held[3].reply.resolve(response(report(B))))
  expect(document.body.textContent).not.toContain('Not received.')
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
