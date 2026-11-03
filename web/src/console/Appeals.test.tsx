/** THE APPEAL LANE's witnesses. Written first; each names a failure mode.
 *
 *  T6  `policy` is sent only for `record_expired`, and the should-have-been
 *      result names its next act without a promise.
 *  The server's order is kept, and nothing about who asked is on the row.
 */
import { act, fireEvent, render, waitFor } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Appeals, HOLD_MS, type Seat } from './Appeals'

const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const AP = '55555555-5555-4555-8555-555555555555'
const AP2 = '66666666-6666-4666-8666-666666666666'
const CARD = '22222222-2222-4222-8222-222222222222'
const READ = '/api/console/appeals'
const ANSWER = `${READ}/${AP}/answer`

/** `appeal.py::open_appeals`'s real keys. */
function appeal(over: Record<string, unknown> = {}) {
  return {
    appeal_id: AP, card_id: CARD, state: 'routed', held_by: 'r-okafor',
    concerns: { report_id: 'r-1', description: 'the notice never reached my hall' },
    opened_at: new Date().toISOString(), overlay: 'none', ...over,
  }
}
const list = (appeals: unknown[] = [appeal()]) => ({ appeals })
const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })
const ANSWERED = { appeal_id: AP, outcome: 'covered', answered_by: 'dean-rivera' }

type Call = { url: string; init?: RequestInit }
type Step = Response | Error | Promise<Response>

function wire(reads: Array<() => Step>, answers: Array<() => Step> = [() => json(ANSWERED)]) {
  const calls: Call[] = []
  let r = 0
  let a = 0
  vi.spyOn(globalThis, 'fetch').mockImplementation((async (
    input: RequestInfo | URL, init?: RequestInit,
  ) => {
    calls.push({ url: String(input), init })
    const step = init?.method === 'POST'
      ? answers[Math.min(a++, answers.length - 1)]()
      : reads[Math.min(r++, reads.length - 1)]()
    if (step instanceof Error) throw step
    return step
  }) as typeof fetch)
  return calls
}
const posts = (calls: Call[]) => calls.filter((c) => c.init?.method === 'POST')
const gets = (calls: Call[]) => calls.filter((c) => c.init?.method !== 'POST')

async function mounted(seat: Seat | null = SEAT) {
  const view = render(<main className="console"><Appeals seat={seat} /></main>)
  await waitFor(() => expect(view.container.querySelector('section.appeals')).toBeTruthy())
  return view
}
const opener = (c: HTMLElement) => [...c.querySelectorAll('button.quiet')].find(
  (b) => b.textContent === 'Answer this appeal') as HTMLButtonElement
const hold = (c: HTMLElement) => c.querySelector('.signhold') as HTMLButtonElement
const outcome = (c: HTMLElement) => c.querySelector(`[id="answer-outcome-${AP}"]`) as HTMLSelectElement
const reason = (c: HTMLElement) => c.querySelector(`[id="answer-reason-${AP}"]`) as HTMLInputElement
const policy = (c: HTMLElement) => c.querySelector(`[id="answer-policy-${AP}"]`) as HTMLInputElement
const refusal = (c: HTMLElement) => c.querySelector('p.refused') as HTMLElement
const result = (c: HTMLElement) => c.querySelector('p.esccalm[role="status"]') as HTMLElement
const set = (el: HTMLElement, value: string) => fireEvent.change(el, { target: { value } })

function fill(c: HTMLElement, word = 'covered', why = 'the notice reached the hall') {
  fireEvent.click(opener(c))
  set(outcome(c), word)
  set(reason(c), why)
}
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

describe('the lane read', () => {
  it('renders nothing while the read is in flight', async () => {
    const calls = wire([() => new Promise<Response>(() => {})])
    const { container } = render(<main className="console"><Appeals seat={SEAT} /></main>)
    expect(container.querySelector('section')).toBeNull()
    await waitFor(() => expect(calls.length).toBe(1))
    expect(calls[0].url).toBe(READ)
  })

  it('a row is raw: state, concerns, who holds it, age, overlay; never who asked', async () => {
    wire([() => json(list([appeal({ overlay: 'engaged', opened_by: 'reporter-of:r-1' })]))])
    const { container } = await mounted()
    const text = container.textContent!
    for (const raw of ['routed', 'r-okafor', 'engaged', 'the notice never reached my hall', '0m']) {
      expect(text).toContain(raw)
    }
    expect(text).not.toContain('reporter-of')
    expect(container.querySelector('.esc.high')).toBeTruthy()
  })

  it('nobody holding it is said from the record', async () => {
    wire([() => json(list([appeal({ held_by: null, state: 'opened' })]))])
    const { container } = await mounted()
    expect(container.querySelector('.escwho')!.textContent).toContain('held by no one')
  })

  it("the server's order is kept, never re-sorted", async () => {
    wire([() => json(list([appeal({ appeal_id: AP2, state: 'routed' }), appeal({ overlay: 'engaged' })]))])
    const { container } = await mounted()
    const ids = [...container.querySelectorAll('.escact label')].length
    expect(ids).toBe(0)
    const kicks = [...container.querySelectorAll('.esckick')].map((k) => k.textContent)
    expect(kicks[0]).not.toContain('engaged')
    expect(kicks[1]).toContain('engaged')
  })

  it('the calm renders only on a successful empty read', async () => {
    wire([() => json(list([]))])
    const { container } = await mounted()
    expect(container.textContent).toContain('no appeals waiting')
    expect(container.querySelector('.escrefused')).toBeNull()
  })

  it.each([
    ['a 401', () => json({ detail: 'x' }, 401),
     'no operator is signed in — an appeal answers only to a witnessed seat'],
    ['a failed read', () => json({}, 500), 'the read failed (500)'],
    ['a string refusal', () => json({ detail: 'the store refused' }, 503), 'the store refused'],
    ['a 200 of the wrong shape', () => json({ rows: [] }), 'the read answered with no record'],
    ['a row of the wrong shape', () => json({ appeals: [{}] }), 'the read answered with no record'],
    ['a rejected read', () => new Error('offline'), 'the read did not arrive'],
  ] as Array<[string, () => Step, string]>)('%s renders the amber admission, never the calm', async (_n, step, said) => {
    wire([step])
    const { container } = await mounted()
    const amber = container.querySelector('.escrefused')!
    expect(amber.textContent).toContain('the appeals could not be read')
    expect(amber.textContent).toContain(said)
    expect(container.textContent).not.toContain('no appeals waiting')
  })

  it('ruling 147 — the mark once, as text, first in the section', async () => {
    wire([() => json(list([appeal(), appeal({ appeal_id: AP2 })]))])
    const { container } = await mounted()
    const marks = [...container.querySelectorAll('.exportnote')].filter((m) => m.textContent === 'DRAFT, not locked')
    expect(marks).toHaveLength(1)
    expect(container.querySelector('section.appeals')!.firstElementChild).toBe(marks[0])
  })

  it('the door carries the card and names its row; the opener is expanded by state', async () => {
    wire([() => json(list())])
    const { container } = await mounted()
    const door = container.querySelector('a.quiet')!
    expect(door.textContent).toBe('Open the case-room')
    expect(door.getAttribute('href')).toBe(`/console?card=${CARD}`)
    door.getAttribute('aria-describedby')!.split(' ').forEach(
      (id) => expect(container.querySelector(`[id="${id}"]`)).toBeTruthy())
    expect(opener(container).getAttribute('aria-expanded')).toBe('false')
    fireEvent.click(opener(container))
    expect(opener(container).getAttribute('aria-expanded')).toBe('true')
  })

  it('no seat, no ceremony', async () => {
    wire([() => json(list())])
    const { container } = await mounted(null)
    expect(container.querySelector('.unsigned')!.textContent).toBe(
      'Asking is free; acting signs your name. Sign in to answer this appeal.')
    expect(opener(container)).toBeUndefined()
    expect(hold(container)).toBeNull()
  })
})

describe('the answer', () => {
  it('the outcome starts empty; four raw words; the hold does not arm until chosen', async () => {
    wire([() => json(list())])
    const { container } = await mounted()
    fireEvent.click(opener(container))
    expect(outcome(container).value).toBe('')
    expect([...outcome(container).options].map((o) => o.value)).toEqual(
      ['', 'covered', 'should_have_been', 'correctly_not_covered', 'record_expired'])
    set(reason(container), 'typed first')
    expect(hold(container).disabled).toBe(true)
    set(outcome(container), 'covered')
    expect(hold(container).disabled).toBe(false)
    set(reason(container), '​ ')
    expect(hold(container).disabled).toBe(true)
    expect(reason(container).maxLength).toBe(2000)
  })

  it.each(['covered', 'should_have_been', 'correctly_not_covered'])('T6 — %s posts no policy key, and offers no policy field', async (word) => {
    const calls = wire([() => json(list())], [() => json({ ...ANSWERED, outcome: word })])
    const { container } = await mounted()
    fill(container, word)
    expect(policy(container)).toBeNull()
    await holdUntilPost(container, calls)
    const [p] = posts(calls)
    expect(p.url).toBe(ANSWER)
    expect(JSON.parse(String(p.init!.body))).toEqual({ outcome: word, reason: 'the notice reached the hall' })
    expect(String(p.init!.body)).not.toContain(SEAT.handle)
  })

  it('T6 — record_expired shows the policy field, will not arm without it, and posts it', async () => {
    const calls = wire([() => json(list())], [() => json({ ...ANSWERED, outcome: 'record_expired' })])
    const { container } = await mounted()
    fill(container, 'record_expired')
    expect(policy(container)).toBeTruthy()
    expect(policy(container).maxLength).toBe(200)
    expect(hold(container).disabled).toBe(true)
    set(policy(container), 'fictional-retention-30d')
    expect(hold(container).disabled).toBe(false)
    await holdUntilPost(container, calls)
    expect(JSON.parse(String(posts(calls)[0].init!.body))).toEqual({
      outcome: 'record_expired', reason: 'the notice reached the hall',
      policy: 'fictional-retention-30d',
    })
  })

  it('a typed policy does not ride on a changed outcome', async () => {
    const calls = wire([() => json(list())])
    const { container } = await mounted()
    fill(container, 'record_expired')
    set(policy(container), 'fictional-retention-30d')
    set(outcome(container), 'covered')
    await holdUntilPost(container, calls)
    expect(JSON.parse(String(posts(calls)[0].init!.body))).toEqual({
      outcome: 'covered', reason: 'the notice reached the hall' })
  })

  it('the result names who answered and the outcome; the row leaves on the re-read; focus stays', async () => {
    const calls = wire([() => json(list()), () => json(list([]))])
    const { container } = await mounted()
    expect(container.querySelector('.esckick')!.textContent).toContain('routed')
    fill(container)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(result(container).textContent).toBe('Answered by dean-rivera: covered.'))
    const region = result(container)
    expect(document.activeElement).toBe(region)
    await waitFor(() => expect(container.querySelector('.esccard')).toBeNull())
    expect(gets(calls).length).toBe(2)
    expect(result(container)).toBe(region)
    expect(document.activeElement).toBe(region)
    expect(container.textContent).toContain('no appeals waiting')
    expect(region.textContent).not.toMatch(/told|notified|delivered|will be/i)
  })

  it('T6 — should_have_been says its correction has no screen yet, and promises nothing', async () => {
    const calls = wire([() => json(list()), () => json(list([]))],
                       [() => json({ ...ANSWERED, outcome: 'should_have_been' })])
    const { container } = await mounted()
    fill(container, 'should_have_been')
    await holdUntilPost(container, calls)
    await waitFor(() => expect(result(container).textContent).toBe(
      'Answered by dean-rivera: should_have_been. Its correction is this seat\'s next act, and that act has no screen yet.'))
    expect(result(container).textContent).not.toMatch(/follows|will/i)
  })

  it('the reserved sentence carries its marker', async () => {
    wire([() => json(list())])
    const { container } = await mounted()
    fireEvent.click(opener(container))
    const lead = container.querySelector('.wnote b')!
    expect(lead.textContent).toBe("The person who asked reads this outcome's own sentence. Your typed reason stays on the record.")
    expect(lead.nextElementSibling!.textContent).toBe('DRAFT — not seated')
    expect(hold(container).querySelector('small')!.textContent).toBe('answered by Dean Rivera · reason required · sealed')
  })

  it('two presses while sending make one POST', async () => {
    let answer!: (r: Response) => void
    const calls = wire([() => json(list())], [() => new Promise<Response>((res) => { answer = res })])
    const { container } = await mounted()
    fill(container)
    await holdUntilPost(container, calls)
    expect(hold(container).disabled).toBe(true)
    fireEvent.keyUp(hold(container), { key: ' ' })
    fireEvent.keyDown(hold(container), { key: ' ' })
    await act(async () => { await new Promise((r) => setTimeout(r, HOLD_MS + 120)) })
    expect(posts(calls).length).toBe(1)
    await act(async () => { answer(json(ANSWERED)) })
  })
})

describe('the failure table', () => {
  it.each([
    ['answered already', 409, 'this appeal is answered already, and an answer is sealed (0112)'],
    ['no such policy', 409, 'this campus runs no retention policy by that name, so no record expired under it'],
    ['a policy on the wrong answer', 409, 'record-expired cites the retention policy the record lawfully expired under, and no other answer cites one'],
    ['the flat 404', 404, 'no appeal is readable for that id from this seat — it may not exist or may belong to another campus. This refusal does not say which, deliberately.'],
    ['a 401', 401, 'this seat has no witnessed session — an operator must sign in.'],
    ['a 422 string', 422, 'an answer carries its reason'],
  ] as Array<[string, number, string]>)('%s verbatim; the act and its fields stay', async (_n, status, said) => {
    const calls = wire([() => json(list())], [() => json({ detail: said }, status)])
    const { container } = await mounted()
    fill(container)
    const region = refusal(container)
    expect(region.textContent).toBe('')
    await holdUntilPost(container, calls)
    await waitFor(() => expect(refusal(container).textContent).toBe(said))
    expect(refusal(container)).toBe(region)
    expect(document.activeElement).toBe(region)
    expect(reason(container).value).toBe('the notice reached the hall')
    expect(outcome(container).value).toBe('covered')
    expect(gets(calls).length).toBe(1)
  })

  it('a refused policy marks its field invalid and ties it to the refusal', async () => {
    const said = 'this campus runs no retention policy by that name, so no record expired under it'
    const calls = wire([() => json(list())], [() => json({ detail: said }, 409)])
    const { container } = await mounted()
    fill(container, 'record_expired')
    set(policy(container), 'fictional-unknown')
    expect(policy(container).getAttribute('aria-invalid')).toBe('false')
    await holdUntilPost(container, calls)
    await waitFor(() => expect(refusal(container).textContent).toBe(said))
    expect(policy(container).getAttribute('aria-invalid')).toBe('true')
    expect(policy(container).getAttribute('aria-describedby')).toBe(refusal(container).id)
    expect(policy(container).value).toBe('fictional-unknown')
    set(policy(container), 'fictional-other')
    expect(policy(container).getAttribute('aria-invalid')).toBe('false')
  })

  it.each([
    ['a 422 list (a control character)', () => json({ detail: [{ loc: ['body', 'reason'], msg: 'x' }] }, 422), 'the act was refused (422)'],
    ['a 500', () => json({}, 500), 'the act was refused (500)'],
    ['an unparseable body', () => new Response('<html>', { status: 502 }), 'the act was refused (502)'],
  ] as Array<[string, () => Response, string]>)('%s falls back with the status', async (_n, step, said) => {
    const calls = wire([() => json(list())], [step])
    const { container } = await mounted()
    fill(container)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(refusal(container).textContent).toBe(said))
    expect(container.textContent).not.toContain('[object Object]')
  })

  it('a rejected fetch says the answer did not arrive and re-reads; a read, never a replay', async () => {
    const calls = wire([() => json(list())], [() => new Error('offline')])
    const { container } = await mounted()
    fill(container)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(result(container).textContent).toBe(
      "The act's answer did not arrive. It may have landed; the appeals are read again."))
    await waitFor(() => expect(gets(calls).length).toBe(2))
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

  it('Tab through the opener and the fields to the hold; focus lands on the result', async () => {
    const calls = wire([() => json(list()), () => json(list([]))],
                       [() => json({ ...ANSWERED, outcome: 'record_expired' })])
    const { container } = await mounted()
    tabTo(container, container.querySelector('a.quiet') as HTMLElement)
    tabTo(container, opener(container))
    fireEvent.click(opener(container))
    tabTo(container, outcome(container))
    set(outcome(container), 'record_expired')
    tabTo(container, policy(container))
    set(policy(container), 'fictional-retention-30d')
    tabTo(container, reason(container))
    set(reason(container), 'by keyboard')
    tabTo(container, hold(container))
    await holdUntilPost(container, calls)
    await waitFor(() => expect(document.activeElement).toBe(result(container)))
  })

  it('Enter on the hold and in a field commits nothing; an early Space release commits nothing', async () => {
    const calls = wire([() => json(list())])
    const { container } = await mounted()
    fill(container)
    fireEvent.keyDown(reason(container), { key: 'Enter' })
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
  it('every control has its name; the required facts and weight are reachable', async () => {
    wire([() => json(list())])
    const { container, getByLabelText, getByRole } = await mounted()
    getByRole('button', { name: 'Answer this appeal' })
    fireEvent.click(opener(container))
    expect((getByLabelText('Outcome') as HTMLSelectElement).required).toBe(true)
    expect((getByLabelText('Why this is the answer, in your words') as HTMLInputElement).required).toBe(true)
    set(outcome(container), 'record_expired')
    expect((getByLabelText('The retention policy it expired under') as HTMLInputElement).required).toBe(true)
    const b = getByRole('button', { name: /Hold to answer this appeal/ })
    const weight = container.querySelector(`[id="${b.getAttribute('aria-describedby')}"]`)!
    expect(weight.textContent).toContain('The hold is the weight.')
  })

  it('the result region exists before its text changes, and is the same node after', async () => {
    let answer!: (r: Response) => void
    const calls = wire([() => json(list()), () => json(list([]))],
                       [() => new Promise<Response>((res) => { answer = res })])
    const { container } = await mounted()
    fill(container)
    await holdUntilPost(container, calls)
    const region = result(container)
    expect(region.getAttribute('aria-live')).toBe('polite')
    expect(region.textContent).toBe('')
    await act(async () => { answer(json(ANSWERED)) })
    await waitFor(() => expect(result(container).textContent).toBe('Answered by dean-rivera: covered.'))
    expect(result(container)).toBe(region)
  })

  it('the result region survives a re-read that fails', async () => {
    const calls = wire([() => json(list()), () => json({}, 500)])
    const { container } = await mounted()
    fill(container)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(container.querySelector('.escrefused')).toBeTruthy())
    expect(result(container).textContent).toBe('Answered by dean-rivera: covered.')
    expect(document.activeElement).toBe(result(container))
  })
})

describe('axe — zero violations over each state', () => {
  it('idle, open, refused, result', async () => {
    const calls = wire([() => json(list()), () => json(list([]))],
                       [() => json({ detail: 'no' }, 409), () => json(ANSWERED)])
    const { container } = await mounted()
    await axeClean(container)
    fill(container, 'record_expired')
    set(policy(container), 'fictional-unknown')
    await axeClean(container)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(refusal(container).textContent).toBe('no'))
    await axeClean(container)
    await holdUntilPost(container, calls, 2)
    await waitFor(() => expect(result(container).textContent).toContain('Answered by'))
    await axeClean(container)
  }, HOLD_MS * 40) // four axe runs and two holds; a loaded host is not a defect
})
