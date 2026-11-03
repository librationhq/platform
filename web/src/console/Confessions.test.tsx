/** THE CONFESSION CARD's witnesses. Written first; each names a failure mode.
 *
 *  T3  the expiry carries its zone: it is `new Date(local).toISOString()`, ends
 *      in Z whatever the machine's zone, and has no default.
 *  T7  the signer is not the seat: the line and the result name both, from the
 *      record. No reason and no approver key is posted. No sentence says anyone
 *      was told.
 *  §7.1 the surface renders nothing when no act applies, except a live result.
 */
import { act, fireEvent, render, waitFor } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Confessions, HOLD_MS, type Seat } from './Confessions'

const SEAT: Seat = { handle: 'r-okafor', display_name: 'R Okafor' }
const CARD = '22222222-2222-4222-8222-222222222222'
const EVENT = '77777777-7777-4777-8777-777777777777'
const EVENT2 = '88888888-8888-4888-8888-888888888888'
const LEDGER = `/api/console/cards/${CARD}/ledger`
const CONFESS = `/api/console/cards/${CARD}/confessions`
const LOCAL = '2030-01-02T03:04'

/** `console/ledger.py::LedgerEntry`'s real keys. */
function entry(over: Record<string, unknown> = {}) {
  return {
    event_id: EVENT, seq: 41, literal: 'correction.issued', actor_type: 'human',
    actor_ref: 'dean-rivera', payload_keys: ['corrects_event_id', 'corrects_notice_id',
                                             'harmed_recipients', 'reason'],
    recorded_at: '2026-11-03T03:00:00+00:00', ...over,
  }
}
const chain = { entries: 41, breaks: 0, first_break: null, at: '2026-11-03T03:00:00+00:00', checked: [], unchecked: [] }
const ledger = (entries: unknown[] = [entry()]) => ({ card_id: CARD, entries, chain })
/** `console/notice_read.py::CardNotices`, the keys this surface reads and the
 *  rest of a real notice beside them. */
function notice(correction: string | null = null) {
  return {
    notice_id: '99999999-9999-4999-8999-999999999999', state: 'approved', owner_ref: 'dean-rivera',
    urgency: 'urgent', harm_correction: correction !== null, expiry: null, approval: null,
    recipient_count: 1, deliveries: [],
    confession: correction === null ? null
      : { correction_event_id: correction, corrected_literal: 'notice.approved', corrected_at: null },
    words: { source: 'instruction', text: 'fictional words' },
  }
}
const notices = (ns: unknown[] = [notice()]) => ({ card_id: CARD, notices: ns })
const AUTHORIZED = { notice_id: 'n-1', state: 'approved', approved_by: 'dean-rivera', authorized_by: 'r-okafor' }
const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })

type Call = { url: string; init?: RequestInit }
type Step = Response | Error | Promise<Response>

function wire(
  { ledgers = [() => json(ledger())], noticed = [() => json(notices())],
    confess = [() => json(AUTHORIZED)] }:
  { ledgers?: Array<() => Step>; noticed?: Array<() => Step>; confess?: Array<() => Step> } = {},
) {
  const calls: Call[] = []
  let l = 0
  let n = 0
  let c = 0
  vi.spyOn(globalThis, 'fetch').mockImplementation((async (
    input: RequestInfo | URL, init?: RequestInit,
  ) => {
    const url = String(input)
    calls.push({ url, init })
    let step: Step
    if (init?.method === 'POST') step = confess[Math.min(c++, confess.length - 1)]()
    else if (url === LEDGER) step = ledgers[Math.min(l++, ledgers.length - 1)]()
    else step = noticed[Math.min(n++, noticed.length - 1)]()
    if (step instanceof Error) throw step
    return step
  }) as typeof fetch)
  return calls
}
const posts = (calls: Call[]) => calls.filter((c) => c.init?.method === 'POST')
const ledgerReads = (calls: Call[]) => calls.filter((c) => c.url === LEDGER)

async function mounted(seat: Seat | null = SEAT) {
  const view = render(<main className="console"><Confessions cardId={CARD} seat={seat} /></main>)
  await waitFor(() => expect(view.container.querySelector('section.confessions')).toBeTruthy())
  return view
}
const hold = (c: HTMLElement) => c.querySelector('.signhold') as HTMLButtonElement
const expiry = (c: HTMLElement) => c.querySelector(`[id="expiry-${EVENT}"]`) as HTMLInputElement
const refusal = (c: HTMLElement) => c.querySelector('p.refused') as HTMLElement
const result = (c: HTMLElement) => c.querySelector('p.esccalm[role="status"]') as HTMLElement
const set = (el: HTMLElement, value: string) => fireEvent.change(el, { target: { value } })
async function holdUntilPost(c: HTMLElement, calls: Call[], n = 1) {
  fireEvent.keyDown(hold(c), { key: ' ' })
  await waitFor(() => expect(posts(calls).length).toBe(n), { timeout: HOLD_MS * 3 })
}
const axeClean = async (c: HTMLElement) => {
  const out = await axe.run(c, { rules: { 'color-contrast': { enabled: false } } })
  if (out.incomplete.length) console.log('axe incomplete', out.incomplete.map((i) => i.id))
  expect(out.violations.map((v) => v.id)).toEqual([])
}

afterEach(() => { vi.restoreAllMocks() })

describe('when a card appears', () => {
  it('renders nothing while the reads are in flight', async () => {
    const pending = () => new Promise<Response>(() => {})
    const calls = wire({ ledgers: [pending], noticed: [pending] })
    const { container } = render(<main className="console"><Confessions cardId={CARD} seat={SEAT} /></main>)
    await waitFor(() => expect(calls.length).toBe(1))
    expect(container.querySelector('section')).toBeNull()
  })

  it('PR-34 — the open notices read is asked only when a correction stands', async () => {
    const calls = wire({ ledgers: [() => json(ledger([entry({ literal: 'report.received' })]))] })
    render(<main className="console"><Confessions cardId={CARD} seat={SEAT} /></main>)
    await waitFor(() => expect(calls.length).toBe(1))
    await act(async () => { await new Promise((r) => setTimeout(r, HOLD_MS + 120)) })
    expect(calls.length).toBe(1)
  })

  it('a correction naming a notice, and no notice carrying it, gets a card', async () => {
    wire()
    const { container } = await mounted()
    expect(container.querySelectorAll('.esccard')).toHaveLength(1)
  })

  it.each([
    ['no correction at all', { ledgers: [() => json(ledger([entry({ literal: 'report.received' })]))] }],
    ['a correction naming no notice', { ledgers: [() => json(ledger([entry({ payload_keys: ['reason'] })]))] }],
    ['a correction already carried by a notice', { noticed: [() => json(notices([notice(EVENT)]))] }],
  ] as Array<[string, Parameters<typeof wire>[0]]>)('§7.1 — %s renders nothing', async (_n, w) => {
    const calls = wire(w)
    const { container } = render(<main className="console"><Confessions cardId={CARD} seat={SEAT} /></main>)
    await waitFor(() => expect(ledgerReads(calls).length).toBe(1))
    await act(async () => { await new Promise((r) => setTimeout(r, HOLD_MS + 120)) })
    expect(container.querySelector('section')).toBeNull()
    expect(container.textContent).toBe('')
  })

  it('a correction with no harmed people still gets the card, because the read cannot tell', async () => {
    wire({ ledgers: [() => json(ledger([entry({ payload_keys: ['corrects_notice_id', 'harmed_recipients', 'reason'] })]))] })
    const { container } = await mounted()
    expect(hold(container)).toBeTruthy()
  })

  it('one card per unconfessed correction', async () => {
    wire({
      ledgers: [() => json(ledger([entry(), entry({ event_id: EVENT2, seq: 43, actor_ref: 'loop-night' })]))],
      noticed: [() => json(notices([notice(EVENT2)]))],
    })
    const { container } = await mounted()
    expect(container.querySelectorAll('.esccard')).toHaveLength(1)
    expect(container.querySelector('.esccard')!.textContent).toContain('dean-rivera')
  })

  it.each([
    ['a ledger 401', { ledgers: [() => json({ detail: 'x' }, 401)] },
     'no operator is signed in — a confession answers only to a witnessed seat'],
    ['a failed ledger', { ledgers: [() => json({}, 500)] }, 'the read failed (500)'],
    ['a failed notices read', { noticed: [() => json({}, 500)] }, 'the read failed (500)'],
    ['a ledger of the wrong shape', { ledgers: [() => json({ rows: [] })] }, 'the read answered with no record'],
    ['notices of the wrong shape', { noticed: [() => json({ rows: [] })] }, 'the read answered with no record'],
    ['a rejected read', { ledgers: [() => new Error('offline')] }, 'the read did not arrive'],
  ] as Array<[string, Parameters<typeof wire>[0], string]>)('%s renders the amber admission', async (_n, w, said) => {
    wire(w)
    const { container } = await mounted()
    const amber = container.querySelector('.escrefused')!
    expect(amber.textContent).toContain("this card's corrections could not be read")
    expect(amber.textContent).toContain(said)
    expect(hold(container)).toBeNull()
  })

  it('ruling 147 — the mark once, as text, first in the section', async () => {
    wire()
    const { container } = await mounted()
    const marks = [...container.querySelectorAll('.exportnote')].filter((m) => m.textContent === 'DRAFT, not locked')
    expect(marks).toHaveLength(1)
    expect(container.querySelector('section.confessions')!.firstElementChild).toBe(marks[0])
  })

  it('no seat, no ceremony', async () => {
    wire()
    const { container } = await mounted(null)
    expect(container.querySelector('.unsigned')!.textContent).toBe(
      'Asking is free; acting signs your name. Sign in to authorize this confession.')
    expect(hold(container)).toBeNull()
    expect(expiry(container)).toBeNull()
  })
})

describe('T7 — the signer is not the seat', () => {
  it('the line names the correction\'s actor as signer and the seat as the clock', async () => {
    wire()
    const { container } = await mounted()
    expect(hold(container).querySelector('small')!.textContent).toBe(
      'signs dean-rivera · clock set by R Okafor · sealed')
  })

  it('the withheld sentence and the consequence each carry the reserved marker', async () => {
    wire()
    const { container } = await mounted()
    const bolds = [...container.querySelectorAll('.esccard b')]
    for (const lead of [
      'Its words, the people it names and its notice are withheld from this seat.',
      'Authorizes the apology to the people it named. A live STOP is not passed; that person becomes a last-inch task.',
    ]) {
      const b = bolds.find((x) => x.textContent === lead)!
      expect(b.nextElementSibling!.tagName).toBe('SPAN')
      expect(b.nextElementSibling!.textContent).toBe('DRAFT — not seated')
    }
    expect(container.querySelectorAll('span.exportnote')).toHaveLength(2)
    expect(container.textContent).toContain('an authorization through the fence, never a delivery')
  })

  it('no sentence says anyone was told', async () => {
    const calls = wire({ ledgers: [() => json(ledger()), () => json(ledger())], noticed: [() => json(notices()), () => json(notices([notice(EVENT)]))] })
    const { container } = await mounted()
    expect(container.textContent).not.toMatch(/\b(told|notified|delivered|reached)\b/i)
    set(expiry(container), LOCAL)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(result(container).textContent).toContain('signed by'))
    expect(result(container).textContent).not.toMatch(/\b(told|notified|delivered|reached)\b/i)
  })
})

describe('T3 — the expiry carries its zone', () => {
  it('starts empty, and the hold does not arm until it is chosen', async () => {
    wire()
    const { container } = await mounted()
    expect(expiry(container).value).toBe('')
    expect(expiry(container).type).toBe('datetime-local')
    expect(hold(container).disabled).toBe(true)
    set(expiry(container), LOCAL)
    expect(hold(container).disabled).toBe(false)
  })

  it('posts exactly its two keys: the id, and toISOString of the local time; no reason, no approver', async () => {
    const calls = wire()
    const { container } = await mounted()
    set(expiry(container), LOCAL)
    await holdUntilPost(container, calls)
    const [p] = posts(calls)
    expect(p.url).toBe(CONFESS)
    const body = JSON.parse(String(p.init!.body))
    expect(body).toEqual({ correction_event_id: EVENT, expiry: new Date(LOCAL).toISOString() })
    expect(body.expiry).toMatch(/Z$/)
    expect(String(p.init!.body)).not.toContain(SEAT.handle)
  })

  it('an unparseable value does not arm', async () => {
    wire()
    const { container } = await mounted()
    // jsdom sanitizes an impossible value to empty, the browser's own guard.
    set(expiry(container), 'not a date')
    expect(hold(container).disabled).toBe(true)
  })
})

describe('the result', () => {
  it('names approved_by and the clock from the response; the card leaves on the re-read; focus stays', async () => {
    const calls = wire({ noticed: [() => json(notices()), () => json(notices([notice(EVENT)]))] })
    const { container } = await mounted()
    set(expiry(container), LOCAL)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(result(container).textContent).toBe(
      'Confession authorized. It is signed by dean-rivera; the clock was set by r-okafor.'))
    const region = result(container)
    expect(document.activeElement).toBe(region)
    await waitFor(() => expect(container.querySelector('.esccard')).toBeNull())
    expect(ledgerReads(calls).length).toBe(2)
    // §7.1's nothing, except the live result
    expect(result(container)).toBe(region)
    expect(document.activeElement).toBe(region)
  })

  it('two presses while sending make one POST', async () => {
    let answer!: (r: Response) => void
    const calls = wire({ confess: [() => new Promise<Response>((res) => { answer = res })] })
    const { container } = await mounted()
    set(expiry(container), LOCAL)
    await holdUntilPost(container, calls)
    expect(hold(container).disabled).toBe(true)
    fireEvent.keyUp(hold(container), { key: ' ' })
    fireEvent.keyDown(hold(container), { key: ' ' })
    await act(async () => { await new Promise((r) => setTimeout(r, HOLD_MS + 120)) })
    expect(posts(calls).length).toBe(1)
    await act(async () => { answer(json(AUTHORIZED)) })
  })
})

describe('the failure table', () => {
  it.each([
    ['already confessed', 409, 'this correction has already been confessed'],
    ['a live freeze', 409, 'a live send-freeze refuses this act'],
    ['nobody harmed', 409, 'a correction naming nobody harmed is not a confession'],
    ['off the live span', 409, 'this card has left active; reopen it first'],
    ['the flat 404', 404, 'no correction is readable for that id from this seat.'],
    ['a 401', 401, 'this seat has no witnessed session — an operator must sign in.'],
  ] as Array<[string, number, string]>)('%s verbatim; the act and its value stay', async (_n, status, said) => {
    const calls = wire({ confess: [() => json({ detail: said }, status)] })
    const { container } = await mounted()
    set(expiry(container), LOCAL)
    const region = refusal(container)
    expect(region.textContent).toBe('')
    await holdUntilPost(container, calls)
    await waitFor(() => expect(refusal(container).textContent).toBe(said))
    expect(refusal(container)).toBe(region)
    expect(document.activeElement).toBe(region)
    expect(expiry(container).value).toBe(LOCAL)
    expect(ledgerReads(calls).length).toBe(1)
  })

  it("a past expiry's 422 sentence speaks, marks the field invalid, and ties it to the refusal", async () => {
    const said = "a confession's expiry is when this apology stops being in effect, and it cannot already have passed"
    const calls = wire({ confess: [() => json({ detail: said }, 422)] })
    const { container } = await mounted()
    set(expiry(container), '2020-01-02T03:04')
    expect(expiry(container).getAttribute('aria-invalid')).toBe('false')
    await holdUntilPost(container, calls)
    await waitFor(() => expect(refusal(container).textContent).toBe(said))
    expect(expiry(container).getAttribute('aria-invalid')).toBe('true')
    expect(expiry(container).getAttribute('aria-describedby')).toBe(refusal(container).id)
    set(expiry(container), LOCAL)
    expect(expiry(container).getAttribute('aria-invalid')).toBe('false')
  })

  it.each([
    ['a 422 list', () => json({ detail: [{ loc: ['body', 'expiry'], msg: 'x' }] }, 422), 'the act was refused (422)'],
    ['a 500', () => json({}, 500), 'the act was refused (500)'],
    ['an unparseable body', () => new Response('<html>', { status: 502 }), 'the act was refused (502)'],
  ] as Array<[string, () => Response, string]>)('%s falls back with the status', async (_n, step, said) => {
    const calls = wire({ confess: [step] })
    const { container } = await mounted()
    set(expiry(container), LOCAL)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(refusal(container).textContent).toBe(said))
    expect(container.textContent).not.toContain('[object Object]')
  })

  it('a rejected fetch says the answer did not arrive and re-reads; a read, never a replay', async () => {
    const calls = wire({ confess: [() => new Error('offline')] })
    const { container } = await mounted()
    set(expiry(container), LOCAL)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(result(container).textContent).toBe(
      "The act's answer did not arrive. It may have landed; this card is read again."))
    await waitFor(() => expect(ledgerReads(calls).length).toBe(2))
    await act(async () => { await new Promise((r) => setTimeout(r, HOLD_MS + 120)) })
    expect(posts(calls).length).toBe(1)
    expect(document.activeElement).toBe(result(container))
  })
})

describe('the keyboard — the whole act, no pointer', () => {
  function tabTo(c: HTMLElement, wanted: HTMLElement) {
    const stops = [...c.querySelectorAll<HTMLElement>(
      'a[href], button:not(:disabled), input:not(:disabled), select:not(:disabled)')]
    expect(stops.indexOf(wanted)).toBeGreaterThan(stops.indexOf(document.activeElement as HTMLElement))
    wanted.focus()
  }

  it('Tab to the field, Tab to the hold, Space-hold; focus lands on the result', async () => {
    const calls = wire()
    const { container } = await mounted()
    tabTo(container, expiry(container))
    set(expiry(container), LOCAL)
    tabTo(container, hold(container))
    await holdUntilPost(container, calls)
    await waitFor(() => expect(document.activeElement).toBe(result(container)))
  })

  it('Enter on the hold and in the field commits nothing; an early Space release commits nothing', async () => {
    const calls = wire()
    const { container } = await mounted()
    set(expiry(container), LOCAL)
    fireEvent.keyDown(expiry(container), { key: 'Enter' })
    fireEvent.keyDown(hold(container), { key: 'Enter' })
    await act(async () => { await new Promise((r) => setTimeout(r, HOLD_MS + 120)) })
    fireEvent.keyDown(hold(container), { key: ' ' })
    fireEvent.keyUp(hold(container), { key: ' ' })
    await act(async () => { await new Promise((r) => setTimeout(r, HOLD_MS + 120)) })
    expect(posts(calls).length).toBe(0)
    expect(container.querySelector('form')).toBeNull()
  })
})

describe('the screen reader', () => {
  it('every control has its name; the required fact and the weight are reachable', async () => {
    wire()
    const { container, getByLabelText, getByRole } = await mounted()
    expect((getByLabelText('When this apology stops being in effect') as HTMLInputElement).required).toBe(true)
    const b = getByRole('button', { name: /Hold to authorize the confession/ })
    const weight = container.querySelector(`[id="${b.getAttribute('aria-describedby')}"]`)!
    expect(weight.textContent).toContain('The hold is the weight.')
  })

  it('the result region exists before its text changes, and is the same node after', async () => {
    let answer!: (r: Response) => void
    const calls = wire({ confess: [() => new Promise<Response>((res) => { answer = res })] })
    const { container } = await mounted()
    set(expiry(container), LOCAL)
    await holdUntilPost(container, calls)
    const region = result(container)
    expect(region.getAttribute('aria-live')).toBe('polite')
    expect(region.textContent).toBe('')
    await act(async () => { answer(json(AUTHORIZED)) })
    await waitFor(() => expect(result(container).textContent).toContain('signed by'))
    expect(result(container)).toBe(region)
  })

  it('the result region survives a re-read that fails', async () => {
    const calls = wire({ ledgers: [() => json(ledger()), () => json({}, 500)] })
    const { container } = await mounted()
    set(expiry(container), LOCAL)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(container.querySelector('.escrefused')).toBeTruthy())
    expect(result(container).textContent).toContain('signed by')
    expect(document.activeElement).toBe(result(container))
  })
})

describe('axe — zero violations over each state', () => {
  it('idle, open, refused, result', async () => {
    const calls = wire({ confess: [() => json({ detail: 'no' }, 409), () => json(AUTHORIZED)],
                         noticed: [() => json(notices()), () => json(notices([notice(EVENT)]))] })
    const { container } = await mounted()
    await axeClean(container)
    set(expiry(container), LOCAL)
    await axeClean(container)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(refusal(container).textContent).toBe('no'))
    await axeClean(container)
    await holdUntilPost(container, calls, 2)
    await waitFor(() => expect(result(container).textContent).toContain('signed by'))
    await axeClean(container)
  }, HOLD_MS * 40) // four axe runs and two holds; a loaded host is not a defect
})
