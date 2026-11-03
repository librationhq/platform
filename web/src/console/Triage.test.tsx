/** RATIFY ON THE QUEUE ROW's witnesses, rendering the real `Storm`. Written
 *  first; each names a failure mode.
 *
 *  T4  nothing pre-selected: the hold will not arm until every required fact
 *      is a person's, and `safety_adjacent` is posted as a boolean.
 *  T5  `triaged` is two facts: the opener stays, and the face says a later
 *      ratification supersedes. The result claims no route.
 *  T11 / V11 / V12  the seat's changes never re-read the queue, and a loading
 *      or errored seat renders no opener and no unsigned sentence.
 *  The proposal: what the mind proposed is offered and fills nothing.
 */
import { act, fireEvent, render, waitFor } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Storm } from './Storm'
import { HOLD_MS, type Session } from './Triage'

const CARD = '22222222-2222-4222-8222-222222222222'
const QUEUE = '/api/console/queue'
const EVIDENCE = `/api/console/cards/${CARD}/evidence`
const RATIFY = `/api/console/cards/${CARD}/ratify`
const WHO = {
  tenant_id: 't-1', operator_id: 'op-1', handle: 'dean-rivera',
  display_name: 'Dean Rivera',
}
const IN: Session = { at: 'in', who: WHO }

/** `console/queue.py::QueueRow`'s real keys. */
function row(over: Record<string, unknown> = {}) {
  return {
    card_id: CARD, base: 'triage_review', resolve: 'none', protect: 'none',
    overlay: 'none', stale_pending: false, report_id: 'r-1',
    source_channel: 'member_web', verification_tier: 'unverified',
    intake_priority: 'normal', intake_rank: 3,
    received_at: new Date().toISOString(), occurred_at: null,
    content_withheld: false, content_text: 'the hallway light is out',
    assist_state: 'understood', floored: false,
    card_created_at: new Date().toISOString(), content_shredded: false,
    report_count: 1, ...over,
  }
}
const page = (rows: unknown[] = [row()]) => ({
  rows, total: rows.length, assist_banner: null,
  backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 },
})
/** `console/queue.py::EvidenceRow`'s real keys; the claim shapes are the
 *  pipeline's U2 (`leaf`) and U3 (`candidates`, ranked). */
const evidenceRow = (step: string, claim: unknown, withheld = false) => ({
  step, model_id: 'stub-model', model_version: 'v0', confidence: 0.9,
  latency_ms: 10, created_at: '2026-11-03T03:00:00+00:00',
  evidence_withheld: withheld, claim: withheld ? null : claim,
  prompt_hash: withheld ? null : 'ab',
})
const PROPOSED = [
  evidenceRow('u1', { campus_relevant: true }),
  evidenceRow('u2', { leaf: 'utility.electric_power', _prose: { rationale: 'because' } }),
  evidenceRow('u3', { candidates: [
    { entity_ref: 'fictional-hall', rank: 1, score: 0.55 },
    { entity_ref: 'fictional-annex', rank: 2, score: 0.5 },
  ] }),
]
const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })

type Call = { url: string; init?: RequestInit }
type Step = Response | Error | Promise<Response>

function wire(
  { queue = [() => json(page())], evidence = () => json(PROPOSED),
    ratify = [() => json({ ratified: true, card_id: CARD })] }:
  { queue?: Array<() => Step>; evidence?: () => Step; ratify?: Array<() => Step> } = {},
) {
  const calls: Call[] = []
  let q = 0
  let p = 0
  vi.spyOn(globalThis, 'fetch').mockImplementation((async (
    input: RequestInfo | URL, init?: RequestInit,
  ) => {
    const url = String(input)
    calls.push({ url, init })
    let step: Step
    if (init?.method === 'POST') step = ratify[Math.min(p++, ratify.length - 1)]()
    else if (url === EVIDENCE) step = evidence()
    else step = queue[Math.min(q++, queue.length - 1)]()
    if (step instanceof Error) throw step
    return step
  }) as typeof fetch)
  return calls
}
const posts = (calls: Call[]) => calls.filter((c) => c.init?.method === 'POST')
const queueReads = (calls: Call[]) => calls.filter((c) => c.url === QUEUE)

async function mounted(session: Session = IN) {
  const view = render(<main className="console"><Storm session={session} /></main>)
  await waitFor(() => expect(view.container.querySelector('section.storm')).toBeTruthy())
  return view
}

const opener = (c: HTMLElement) => [...c.querySelectorAll('button.quiet')].find(
  (b) => b.textContent === 'Ratify this card') as HTMLButtonElement
const hold = (c: HTMLElement) => c.querySelector('.signhold') as HTMLButtonElement
const field = (c: HTMLElement, name: string) =>
  c.querySelector(`[id="${name}-${CARD}"]`) as HTMLInputElement & HTMLSelectElement
const refusal = (c: HTMLElement) => c.querySelector('p.refused') as HTMLElement
const result = (c: HTMLElement) => c.querySelector('p.esccalm[role="status"]') as HTMLElement
const set = (el: HTMLElement, value: string) => fireEvent.change(el, { target: { value } })

function fill(c: HTMLElement, over: Record<string, string> = {}) {
  const v = { class: 'utility.electric_power', place: 'fictional-hall', urgency: 'elevated',
              safety: 'no', reason: 'the annex has its own feed', ...over }
  set(field(c, 'ratify-class'), v.class)
  set(field(c, 'ratify-place'), v.place)
  set(field(c, 'ratify-urgency'), v.urgency)
  set(field(c, 'ratify-safety'), v.safety)
  set(field(c, 'ratify-reason'), v.reason)
}
async function open(c: HTMLElement, calls: Call[]) {
  fireEvent.click(opener(c))
  await waitFor(() => expect(calls.some((k) => k.url === EVIDENCE)).toBe(true))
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

describe('what a row offers', () => {
  it.each([
    ['triage_review', true], ['triaged', true], ['received', false], ['understanding', false],
    ['routing_exception', false], ['active', false], ['resolved', false],
  ] as Array<[string, boolean]>)('base %s', async (base, offered) => {
    wire({ queue: [() => json(page([row({ base })]))] })
    const { container } = await mounted()
    expect(Boolean(opener(container))).toBe(offered)
    // every row keeps the mark and the door
    expect(container.querySelector('.escact .exportnote')!.textContent).toBe('DRAFT, not locked')
    expect(container.querySelector('.escact a.quiet')!.getAttribute('href')).toBe(`/console?card=${CARD}`)
  })

  it('ruling 147 — the mark is the first child of each row\'s region, once, as text', async () => {
    wire({ queue: [() => json(page([row(), row({ card_id: 'c-2' })]))] })
    const { container } = await mounted()
    const regions = container.querySelectorAll('.escact')
    expect(regions).toHaveLength(2)
    regions.forEach((r) => {
      expect(r.firstElementChild!.textContent).toBe('DRAFT, not locked')
      expect(r.firstElementChild!.closest('[aria-hidden="true"], [hidden]')).toBeNull()
      expect(r.querySelectorAll('.exportnote')).toHaveLength(1)
    })
  })

  it('the door and the opener name their row by aria-describedby', async () => {
    wire()
    const { container } = await mounted()
    for (const el of [container.querySelector('.escact a.quiet')!, opener(container)]) {
      const ids = el.getAttribute('aria-describedby')!.split(' ')
      expect(ids).toHaveLength(2)
      ids.forEach((id) => expect(container.querySelector(`[id="${id}"]`)).toBeTruthy())
    }
    expect(opener(container).getAttribute('aria-expanded')).toBe('false')
  })

  it.each([
    ['loading', { at: 'loading' }], ['errored', { at: 'error' }],
  ] as Array<[string, Session]>)('V12 — a %s seat: no opener, no unsigned sentence; mark and door present', async (_n, s) => {
    wire()
    const { container } = await mounted(s)
    expect(opener(container)).toBeUndefined()
    expect(container.querySelector('.unsigned')).toBeNull()
    expect(container.querySelector('.exportnote')).toBeTruthy()
    expect(container.querySelector('.escact a.quiet')).toBeTruthy()
  })

  it('no session prop at all reads as loading, so the locked read stands bare', async () => {
    wire()
    const { container } = render(<main className="console"><Storm /></main>)
    await waitFor(() => expect(container.querySelector('.esccard')).toBeTruthy())
    expect(opener(container)).toBeUndefined()
    expect(container.querySelector('.unsigned')).toBeNull()
  })

  it('signed out: the lead and the imperative, and no ceremony', async () => {
    wire()
    const { container } = await mounted({ at: 'out' })
    expect(container.querySelector('.unsigned')!.textContent).toBe(
      'Asking is free; acting signs your name. Sign in to act on this card.')
    expect(hold(container)).toBeNull()
  })
})

describe('T11 / V11 — the seat and the queue', () => {
  it('a changed identity closes an open face and reads no queue again', async () => {
    const calls = wire()
    const view = await mounted()
    await open(view.container, calls)
    fill(view.container)
    const before = queueReads(calls).length
    const node = view.container.querySelector('.storm')
    view.rerender(<main className="console"><Storm session={{ at: 'in', who: { ...WHO, handle: 'r-okafor', operator_id: 'op-2' } }} /></main>)
    expect(hold(view.container)).toBeNull()
    expect(opener(view.container).getAttribute('aria-expanded')).toBe('false')
    expect(queueReads(calls).length).toBe(before)
    expect(view.container.querySelector('.storm')).toBe(node)
  })

  it('the same identity keeps a draft through a parent render', async () => {
    const calls = wire()
    const view = await mounted()
    await open(view.container, calls)
    fill(view.container)
    view.rerender(<main className="console"><Storm session={{ at: 'in', who: { ...WHO } }} /></main>)
    expect(field(view.container, 'ratify-reason').value).toBe('the annex has its own feed')
  })
})

describe('T4 — nothing pre-selected, and the hold arms on every fact', () => {
  it('the selects start empty and the fields start empty', async () => {
    const calls = wire()
    const { container } = await mounted()
    await open(container, calls)
    for (const name of ['ratify-class', 'ratify-place', 'ratify-urgency', 'ratify-safety', 'ratify-reason']) {
      expect(field(container, name).value).toBe('')
    }
    expect([...field(container, 'ratify-urgency').options].map((o) => o.value))
      .toEqual(['', 'routine', 'elevated', 'urgent', 'critical'])
    expect([...field(container, 'ratify-safety').options].map((o) => o.value))
      .toEqual(['', 'yes', 'no'])
    expect(hold(container).disabled).toBe(true)
  })

  it.each([
    ['issue class', { class: '' }], ['an invisible issue class', { class: '​' }],
    ['place', { place: '' }], ['urgency', { urgency: '' }],
    ['safety-adjacent', { safety: '' }], ['reason', { reason: '' }],
    ['an invisible reason', { reason: '​  ' }],
  ] as Array<[string, Record<string, string>]>)('without %s the hold does not arm', async (_n, over) => {
    const calls = wire()
    const { container } = await mounted()
    await open(container, calls)
    fill(container, over)
    expect(hold(container).disabled).toBe(true)
  })

  it.each([['no', false], ['yes', true]] as Array<[string, boolean]>)('safety-adjacent %s posts the boolean %s', async (word, bool) => {
    const calls = wire()
    const { container } = await mounted()
    await open(container, calls)
    fill(container, { safety: word })
    expect(hold(container).disabled).toBe(false)
    await holdUntilPost(container, calls)
    const [p] = posts(calls)
    expect(p.url).toBe(RATIFY)
    expect(JSON.parse(String(p.init!.body))).toEqual({
      issue_class: 'utility.electric_power', entity_ref: 'fictional-hall',
      urgency: 'elevated', safety_adjacent: bool, reason: 'the annex has its own feed',
    })
    expect(String(p.init!.body)).not.toContain(WHO.handle)
    expect(String(p.init!.body)).not.toContain(WHO.display_name)
  })

  it('native bounds at the route', async () => {
    const calls = wire()
    const { container } = await mounted()
    await open(container, calls)
    expect(field(container, 'ratify-class').maxLength).toBe(200)
    expect(field(container, 'ratify-place').maxLength).toBe(200)
    expect(field(container, 'ratify-reason').maxLength).toBe(512)
  })
})

describe('what the mind proposed', () => {
  it('is shown raw, and offered through a datalist; nothing is filled in', async () => {
    const calls = wire()
    const { container } = await mounted()
    await open(container, calls)
    await waitFor(() => expect(container.textContent).toContain('utility.electric_power'))
    const options = (input: HTMLInputElement) => [...container.querySelectorAll(
      `datalist[id="${input.getAttribute('list')}"] option`)].map((o) => (o as HTMLOptionElement).value)
    expect(options(field(container, 'ratify-class'))).toEqual(['utility.electric_power'])
    expect(options(field(container, 'ratify-place'))).toEqual(['fictional-hall', 'fictional-annex'])
    expect(field(container, 'ratify-class').value).toBe('')
    expect(field(container, 'ratify-place').value).toBe('')
    expect(container.textContent).not.toContain('because')
    expect(hold(container).disabled).toBe(true)
  })

  it('a withheld row says it is withheld, under the reserved marker', async () => {
    const calls = wire({ evidence: () => json([evidenceRow('u2', null, true), evidenceRow('u3', null, true)]) })
    const { container } = await mounted()
    await open(container, calls)
    await waitFor(() => expect(container.textContent).toContain('withheld from this seat'))
    const said = [...container.querySelectorAll('.escact b')].find(
      (b) => b.textContent === "The mind's evidence for u2 and u3 is withheld from this seat.")!
    expect(said.nextElementSibling!.textContent).toBe('DRAFT — not seated')
  })

  it.each([
    ['no rows: the mind never ran', () => json([])],
    ['an abstention', () => json([evidenceRow('u2', { abstained: true, cause: 'low_confidence' }), evidenceRow('u3', { abstained: true })])],
    ['a claim of any other JSON shape', () => json([evidenceRow('u2', ['leaf']), evidenceRow('u3', { candidates: 'x' }), evidenceRow('u3', 7), evidenceRow('u3', { candidates: [{ rank: 1 }, null] })])],
  ] as Array<[string, () => Response]>)('%s leaves plain typing and says so', async (_n, evidence) => {
    const calls = wire({ evidence })
    const { container } = await mounted()
    await open(container, calls)
    await waitFor(() => expect(container.textContent).toContain('No proposal from the mind is on record.'))
    expect(container.querySelectorAll('datalist option')).toHaveLength(0)
    fill(container)
    expect(hold(container).disabled).toBe(false)
  })

  it.each([
    ['a failed read', () => json({}, 500), 'the read failed (500)'],
    ['a rejected read', () => new Error('offline'), 'the read did not arrive'],
    ['a 200 that is not a list', () => json({ rows: [] }), 'the read answered with no record'],
  ] as Array<[string, () => Step, string]>)('%s earns the amber admission, and the form still works', async (_n, evidence, said) => {
    const calls = wire({ evidence })
    const { container } = await mounted()
    await open(container, calls)
    await waitFor(() => expect(container.querySelector('.escact .escrefused')).toBeTruthy())
    const amber = container.querySelector('.escact .escrefused')!
    expect(amber.textContent).toContain('what the mind proposed could not be read')
    expect(amber.textContent).toContain(said)
    fill(container)
    await holdUntilPost(container, calls)
  })
})

describe('T5 — the act and its result', () => {
  it('the face says a later ratification supersedes, claims no route, and carries its reserved marks', async () => {
    const calls = wire({ queue: [() => json(page([row({ base: 'triaged' })]))] })
    const { container } = await mounted()
    await open(container, calls)
    const text = container.textContent!
    expect(text).toContain('a later ratification supersedes this one, and the record says so')
    expect(text).toContain("routing is the worker's beat, not this act")
    expect(text).toContain('an unknown class or place ends in routing_exception, whose act has no screen yet')
    const leads = [
      'Yes lets its notice reach people who opted out of routine notices.',
      'A named person owns these claims.',
    ]
    const bolds = [...container.querySelectorAll('.escact b')]
    for (const lead of leads) {
      const b = bolds.find((x) => x.textContent === lead)!
      expect(b.nextElementSibling!.tagName).toBe('SPAN')
      expect(b.nextElementSibling!.textContent).toBe('DRAFT — not seated')
    }
    expect(container.querySelectorAll('span.exportnote')).toHaveLength(leads.length)
  })

  it('success: the result takes focus, the queue is re-read, the row shows the record, the opener stays', async () => {
    const calls = wire({ queue: [() => json(page()), () => json(page([row({ base: 'triaged' })]))] })
    const { container } = await mounted()
    expect(container.querySelector('.escwho')!.textContent).toContain('triage_review')
    await open(container, calls)
    fill(container)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(result(container).textContent).toBe('Ratified by Dean Rivera.'))
    expect(document.activeElement).toBe(result(container))
    await waitFor(() => expect(container.querySelector('.escwho')!.textContent).toContain('triaged'))
    expect(queueReads(calls).length).toBe(2)
    expect(opener(container)).toBeTruthy()
    expect(hold(container)).toBeNull()
    expect(result(container).textContent).not.toMatch(/route|told|notified|delivered/i)
  })

  it('the previous page stays through the re-read, and the region is the same node through calm and refused', async () => {
    for (const after of [() => json(page([])), () => json({}, 500)]) {
      let release!: (r: Response) => void
      const calls = wire({ queue: [() => json(page()), () => new Promise<Response>((res) => { release = res })] })
      const { container, unmount } = await mounted()
      await open(container, calls)
      fill(container)
      await holdUntilPost(container, calls)
      await waitFor(() => expect(result(container).textContent).toBe('Ratified by Dean Rivera.'))
      expect(container.querySelector('.esccard')).toBeTruthy()
      const region = result(container)
      await act(async () => { release(after() as Response) })
      await waitFor(() => expect(container.querySelector('.esccard')).toBeNull())
      expect(result(container)).toBe(region)
      expect(document.activeElement).toBe(region)
      unmount()
      vi.restoreAllMocks()
    }
  })

  it('two presses while sending make one POST', async () => {
    let answer!: (r: Response) => void
    const calls = wire({ ratify: [() => new Promise<Response>((res) => { answer = res })] })
    const { container } = await mounted()
    await open(container, calls)
    fill(container)
    await holdUntilPost(container, calls)
    expect(hold(container).disabled).toBe(true)
    fireEvent.keyUp(hold(container), { key: ' ' })
    fireEvent.keyDown(hold(container), { key: ' ' })
    await act(async () => { await new Promise((r) => setTimeout(r, HOLD_MS + 120)) })
    expect(posts(calls).length).toBe(1)
    await act(async () => { answer(json({ ratified: true, card_id: CARD })) })
  })
})

describe('the failure table', () => {
  it.each([
    ['401', 401, 'this seat has no witnessed session — an operator must sign in.'],
    ['404', 404, 'no card is readable for that id from this seat.'],
    ['409', 409, 'this card is not in a base this act allows.'],
    ['a 422 string', 422, 'a blank claim is not a claim.'],
  ] as Array<[string, number, string]>)('%s verbatim in the pre-mounted region; the act and its fields stay', async (_n, status, said) => {
    const calls = wire({ ratify: [() => json({ detail: said }, status)] })
    const { container } = await mounted()
    await open(container, calls)
    fill(container)
    const region = refusal(container)
    expect(region.textContent).toBe('')
    await holdUntilPost(container, calls)
    await waitFor(() => expect(refusal(container).textContent).toBe(said))
    expect(refusal(container)).toBe(region)
    expect(document.activeElement).toBe(region)
    expect(field(container, 'ratify-class').value).toBe('utility.electric_power')
    expect(field(container, 'ratify-safety').value).toBe('no')
    expect(field(container, 'ratify-reason').value).toBe('the annex has its own feed')
    expect(queueReads(calls).length).toBe(1)
  })

  it.each([
    ['a 422 list', () => json({ detail: [{ loc: ['body'], msg: 'x' }] }, 422), 'the act was refused (422)'],
    ['a 500', () => json({}, 500), 'the act was refused (500)'],
    ['an unparseable body', () => new Response('<html>', { status: 502 }), 'the act was refused (502)'],
  ] as Array<[string, () => Response, string]>)('%s falls back with the status', async (_n, step, said) => {
    const calls = wire({ ratify: [step] })
    const { container } = await mounted()
    await open(container, calls)
    fill(container)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(refusal(container).textContent).toBe(said))
    expect(container.textContent).not.toContain('[object Object]')
  })

  it('a rejected fetch says the answer did not arrive and re-reads; a read, never a replay', async () => {
    const calls = wire({ ratify: [() => new Error('offline')] })
    const { container } = await mounted()
    await open(container, calls)
    fill(container)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(result(container).textContent).toBe(
      "The act's answer did not arrive. It may have landed; the queue is read again."))
    await waitFor(() => expect(queueReads(calls).length).toBe(2))
    expect(document.activeElement).toBe(result(container))
    await act(async () => { await new Promise((r) => setTimeout(r, HOLD_MS + 120)) })
    expect(posts(calls).length).toBe(1)
    expect(field(container, 'ratify-reason').value).toBe('the annex has its own feed')
  })
})

describe('the keyboard — the whole act, no pointer', () => {
  function tabTo(c: HTMLElement, wanted: HTMLElement) {
    const stops = [...c.querySelectorAll<HTMLElement>(
      'a[href], button:not(:disabled), input:not(:disabled), select:not(:disabled)')]
    expect(stops.indexOf(wanted)).toBeGreaterThan(stops.indexOf(document.activeElement as HTMLElement))
    wanted.focus()
  }

  it('Tab through the door, the opener, the five fields, the hold; focus lands on the result', async () => {
    const calls = wire()
    const { container } = await mounted()
    tabTo(container, container.querySelector('.escact a.quiet') as HTMLElement)
    tabTo(container, opener(container))
    fireEvent.click(opener(container))
    await waitFor(() => expect(calls.some((k) => k.url === EVIDENCE)).toBe(true))
    for (const [name, value] of [
      ['ratify-class', 'utility.electric_power'], ['ratify-place', 'fictional-hall'],
      ['ratify-urgency', 'urgent'], ['ratify-safety', 'yes'], ['ratify-reason', 'by keyboard'],
    ]) {
      tabTo(container, field(container, name))
      set(field(container, name), value)
    }
    tabTo(container, hold(container))
    await holdUntilPost(container, calls)
    await waitFor(() => expect(document.activeElement).toBe(result(container)))
  })

  it('Enter on the hold and in a field commits nothing; an early Space release commits nothing', async () => {
    const calls = wire()
    const { container } = await mounted()
    await open(container, calls)
    fill(container)
    fireEvent.keyDown(field(container, 'ratify-reason'), { key: 'Enter' })
    fireEvent.keyDown(hold(container), { key: 'Enter' })
    await act(async () => { await new Promise((r) => setTimeout(r, HOLD_MS + 120)) })
    fireEvent.keyDown(hold(container), { key: ' ' })
    fireEvent.keyUp(hold(container), { key: ' ' })
    await act(async () => { await new Promise((r) => setTimeout(r, HOLD_MS + 120)) })
    expect(posts(calls).length).toBe(0)
    expect(container.querySelector('form')).toBeNull()
  })

  it('focus lands on the refusal after a refusal', async () => {
    const calls = wire({ ratify: [() => json({ detail: 'no' }, 409)] })
    const { container } = await mounted()
    await open(container, calls)
    fill(container)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(document.activeElement).toBe(refusal(container)))
  })
})

describe('the screen reader', () => {
  it('every control has its name; the required facts and weight are reachable', async () => {
    const calls = wire()
    const { container, getByLabelText, getByRole } = await mounted()
    getByRole('link', { name: 'Open the case-room' })
    await open(container, calls)
    for (const label of ['Issue class', 'The one place it is about, by its ref', 'Urgency',
                         'Safety-adjacent', 'Why these claims are right, in your words']) {
      expect((getByLabelText(label) as HTMLInputElement).required).toBe(true)
    }
    const b = getByRole('button', { name: /Hold to ratify/ })
    const weight = container.querySelector(`[id="${b.getAttribute('aria-describedby')}"]`)!
    expect(weight.textContent).toContain('The hold is the weight.')
    const safety = field(container, 'ratify-safety')
    const note = container.querySelector(`[id="${safety.getAttribute('aria-describedby')}"]`)!
    expect(note.textContent).toContain('opted out of routine notices')
  })

  it('the result region exists before its text changes, and is the same node after', async () => {
    let answer!: (r: Response) => void
    const calls = wire({ ratify: [() => new Promise<Response>((res) => { answer = res })] })
    const { container } = await mounted()
    expect(result(container)).toBeNull()
    await open(container, calls)
    fill(container)
    await holdUntilPost(container, calls)
    const region = result(container)
    expect(region.getAttribute('aria-live')).toBe('polite')
    expect(region.textContent).toBe('')
    await act(async () => { answer(json({ ratified: true, card_id: CARD })) })
    await waitFor(() => expect(result(container).textContent).toBe('Ratified by Dean Rivera.'))
    expect(result(container)).toBe(region)
  })
})

describe('axe — zero violations over each state', () => {
  it('idle, open, refused, result', async () => {
    const calls = wire({ ratify: [() => json({ detail: 'no' }, 409), () => json({ ratified: true, card_id: CARD })] })
    const { container } = await mounted()
    await axeClean(container)
    await open(container, calls)
    await waitFor(() => expect(container.textContent).toContain('utility.electric_power'))
    fill(container)
    await axeClean(container)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(refusal(container).textContent).toBe('no'))
    await axeClean(container)
    await holdUntilPost(container, calls, 2)
    await waitFor(() => expect(result(container).textContent).toBe('Ratified by Dean Rivera.'))
    await axeClean(container)
  }, HOLD_MS * 40) // four axe runs and two holds; a loaded host is not a defect
})
