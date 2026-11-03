/** THE HANDOFF LANE's witnesses. Written first; each row names a failure mode.
 *
 *  T1  a `{code, message}` refusal renders its message, never a bare fallback
 *      and never an object.
 *  T2  the claim is idempotent on its request id, and only this screen can
 *      keep it so: an unknown outcome keeps the id and locks the reason.
 *  T8  a short page is not the whole list.
 *  The failure table of the unit's item 3, the keyboard, the screen reader,
 *  axe per state. `end to end` lives in `web/e2e/`, against the real API.
 */
import { act, fireEvent, render, waitFor } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { HOLD_MS, Handoffs, type Seat } from './Handoffs'
import shell from './console-shell.css?raw'

const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const EP = '11111111-1111-4111-8111-111111111111'
const LIST = '/api/console/emergency-handoffs?scope=open&limit=50'
const CLAIM = `/api/console/emergency-handoffs/${EP}/claim`
const UUID4 = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/

/** `triage/handoff.py::_episode`'s real keys, every one. */
function episode(over: Record<string, unknown> = {}) {
  return {
    episode_id: EP, card_id: '22222222-2222-4222-8222-222222222222',
    origin_at: '2026-11-03T03:00:00+00:00', origin_basis: 'stage',
    first_due_at: '2026-11-03T03:01:00+00:00', predecessor: null,
    phase: 'manual_required', manual_reason: 'no_compatible_predecessor',
    artifact_id: null, artifact_sha256: null, contact_index: 0,
    next_due_at: '2026-11-03T03:02:00+00:00', owner_operator_id: null,
    page_id: null, page_status: 'not_due', first_attempt_at: null,
    first_deadline_missed_at: null, last_observed_at: null,
    recovery_pending: false, owner_handle: null,
    owner_status: 'unassigned', attempts: [], ...over,
  }
}

const claimed = () => episode({
  owner_handle: SEAT.handle, owner_status: 'active',
  owner_operator_id: '33333333-3333-4333-8333-333333333333',
})
const page = (items: unknown[] = [episode()], next_cursor: string | null = null) =>
  ({ items, next_cursor })
const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), {
    status, headers: { 'Content-Type': 'application/json' },
  })

type Call = { url: string; init?: RequestInit }
type Step = Response | Error | Promise<Response>

/** A wire of scripted answers: the reads and the claims each take theirs in
 *  order, a fresh Response per call, and the last one repeats. */
function wire(reads: Array<() => Step>, claims: Array<() => Step> = [() => json(claimed())]) {
  const calls: Call[] = []
  let r = 0
  let c = 0
  vi.spyOn(globalThis, 'fetch').mockImplementation((async (
    input: RequestInfo | URL, init?: RequestInit,
  ) => {
    calls.push({ url: String(input), init })
    const step = init?.method === 'POST'
      ? claims[Math.min(c++, claims.length - 1)]()
      : reads[Math.min(r++, reads.length - 1)]()
    if (step instanceof Error) throw step
    return step
  }) as typeof fetch)
  return calls
}

const posts = (calls: Call[]) => calls.filter((c) => c.init?.method === 'POST')
const bodyOf = (c: Call) => JSON.parse(String(c.init!.body))
const reads = (calls: Call[]) => calls.filter((c) => c.init?.method !== 'POST')

async function mounted(seat: Seat | null = SEAT) {
  const view = render(
    <main className="console"><Handoffs seat={seat} /></main>)
  await waitFor(() =>
    expect(view.container.querySelector('section.handoffs')).toBeTruthy())
  return view
}

const opener = (c: HTMLElement) => [...c.querySelectorAll('button.quiet')].find(
  (b) => b.textContent === 'Claim this handoff') as HTMLButtonElement
const holdOf = (c: HTMLElement) =>
  c.querySelector('.signhold') as HTMLButtonElement
const reasonOf = (c: HTMLElement) =>
  c.querySelector('.reasonin') as HTMLInputElement
const refusalOf = (c: HTMLElement) => c.querySelector('p.refused') as HTMLElement
const resultOf = (c: HTMLElement) =>
  c.querySelector('p.esccalm[role="status"]') as HTMLElement

function openFace(c: HTMLElement, reason = 'I am on the night desk') {
  fireEvent.click(opener(c))
  fireEvent.change(reasonOf(c), { target: { value: reason } })
}

/** Space down, the drawn clock, and the commit. */
async function holdUntilPost(c: HTMLElement, calls: Call[], n = 1) {
  fireEvent.keyDown(holdOf(c), { key: ' ' })
  await waitFor(() => expect(posts(calls).length).toBe(n),
                { timeout: HOLD_MS * 3 })
}

const axeClean = async (c: HTMLElement) => {
  const out = await axe.run(c, { rules: { 'color-contrast': { enabled: false } } })
  // `incomplete` is printed and never counted as a pass.
  if (out.incomplete.length) console.log('axe incomplete', out.incomplete.map((i) => i.id))
  expect(out.violations.map((v) => v.id)).toEqual([])
}

afterEach(() => { vi.restoreAllMocks() })

describe('the lane read', () => {
  it('reads the open list, and renders nothing while the read is in flight', async () => {
    const calls = wire([() => new Promise<Response>(() => {})])
    const { container } = render(<main className="console"><Handoffs seat={SEAT} /></main>)
    expect(container.querySelector('section')).toBeNull()
    await waitFor(() => expect(calls.length).toBe(1))
    expect(calls[0].url).toBe(LIST)
  })

  it('a row shows the machine words raw, and no contact or receipt', async () => {
    wire([() => json(page([episode({
      phase: 'awaiting_human', owner_handle: 'r-okafor', owner_status: 'disabled',
      first_deadline_missed_at: '2026-11-03T03:01:30+00:00', recovery_pending: true,
      page_status: 'sent',
      attempts: [{ attempt_id: 'a', contact_index: 0, status: 'observed',
                   entry_at: null, observed_at: null, outcome: 'accepted',
                   receipt_sha256: 'fictional-receipt-digest', outbox_state: 'done',
                   contact_ref: 'fictional-safety-desk' }],
    })]))])
    const { container } = await mounted()
    const text = container.textContent!
    for (const raw of ['awaiting_human', 'r-okafor', 'disabled', 'no_compatible_predecessor',
                       '2026-11-03T03:01:00+00:00', '2026-11-03T03:02:00+00:00',
                       '2026-11-03T03:01:30+00:00', 'recovery_pending', 'sent']) {
      expect(text).toContain(raw)
    }
    expect(text).not.toContain('fictional-safety-desk')
    expect(text).not.toContain('fictional-receipt-digest')
  })

  it('the calm renders only on a successful read of nothing, with no cursor', async () => {
    wire([() => json(page([]))])
    const { container } = await mounted()
    expect(container.textContent).toContain('no emergency handoffs open')
  })

  it.each([
    ['a 401', () => json({ detail: 'x' }, 401),
     'no operator is signed in — an emergency handoff answers only to a witnessed seat'],
    ['a failed read', () => json({}, 500), 'the read failed (500)'],
    ['a refused read in the object shape',
     () => json({ detail: { code: 'temporarily_unavailable', message: 'The result is not confirmed.' } }, 503),
     'The result is not confirmed.'],
    ['a 200 of the wrong shape', () => json({ rows: [] }), 'the read answered with no record'],
    ['a row of the wrong shape', () => json({ items: [{}], next_cursor: null }),
     'the read answered with no record'],
    ['a rejected read', () => new Error('offline'), 'the read did not arrive'],
  ] as Array<[string, () => Step, string]>)('%s renders the amber admission, never the calm', async (_n, step, said) => {
    wire([step])
    const { container } = await mounted()
    const amber = container.querySelector('.escrefused')!
    expect(amber.textContent).toContain('the emergency handoffs could not be read')
    expect(amber.textContent).toContain(said)
    expect(container.textContent).not.toContain('no emergency handoffs open')
    expect(container.textContent).not.toContain('[object Object]')
  })

  it('T8 — a cursor is more waiting: the next page is read, and never read as the calm', async () => {
    const second = episode({ episode_id: '44444444-4444-4444-8444-444444444444' })
    const calls = wire([() => json(page([], 'c-u_rsor=')), () => json(page([second]))])
    const { container } = await mounted()
    expect(container.textContent).not.toContain('no emergency handoffs open')
    expect(container.textContent).toContain('more handoffs wait past this page')
    fireEvent.click([...container.querySelectorAll('button.quiet')].find(
      (b) => b.textContent === 'Read the next page')!)
    await waitFor(() => expect(container.querySelector('.esccard')).toBeTruthy())
    expect(calls[1].url).toBe(`${LIST}&cursor=c-u_rsor%3D`)
    expect(container.textContent).not.toContain('more handoffs wait past this page')
  })

  it('T8 — a failed next page keeps the list and says so', async () => {
    wire([() => json(page([episode()], 'more')), () => json({}, 500)])
    const { container } = await mounted()
    fireEvent.click([...container.querySelectorAll('button.quiet')].find(
      (b) => b.textContent === 'Read the next page')!)
    await waitFor(() => expect(container.querySelector('.escrefused')).toBeTruthy())
    expect(container.querySelector('.esccard')).toBeTruthy()
    expect(container.querySelector('.escrefused')!.textContent).toContain('the read failed (500)')
  })
})

describe('what is offered', () => {
  it.each([
    ['no owner', {}, true],
    ['a disabled owner', { owner_handle: 'r-okafor', owner_status: 'disabled' }, true],
    ['an active owner', { owner_handle: 'r-okafor', owner_status: 'active' }, false],
    ['a confirmed handoff', { phase: 'human_confirmed' }, false],
    ['a confirmed handoff whose recovery is pending',
     { phase: 'human_confirmed', recovery_pending: true }, true],
  ] as Array<[string, Record<string, unknown>, boolean]>)('%s', async (_n, over, offered) => {
    wire([() => json(page([episode(over)]))])
    const { container } = await mounted()
    expect(Boolean(opener(container))).toBe(offered)
  })

  it('an active owner is shown by name', async () => {
    wire([() => json(page([episode({ owner_handle: 'r-okafor', owner_status: 'active' })]))])
    const { container } = await mounted()
    expect(container.querySelector('.escwho')!.textContent).toContain('r-okafor')
    expect(container.querySelector('.esc.high')).toBeNull()
  })

  it('a disabled owner is said plainly, under the reserved marker', async () => {
    wire([() => json(page([episode({ owner_handle: 'r-okafor', owner_status: 'disabled' })]))])
    const { container } = await mounted()
    const said = [...container.querySelectorAll('.escwhy b')].find(
      (b) => b.textContent === 'The owner on record is disabled; a claim here takes over.')!
    expect(said.nextElementSibling!.textContent).toBe('DRAFT — not seated')
  })

  it('no seat, no ceremony: the unsigned sentence and no hold', async () => {
    wire([() => json(page())])
    const { container } = await mounted(null)
    expect(container.querySelector('.unsigned')!.textContent).toBe(
      'Asking is free; acting signs your name. Sign in to claim this handoff.')
    expect(container.querySelector('.signhold')).toBeNull()
    expect(opener(container)).toBeUndefined()
  })

  it('ruling 147 — the mark once, as text, first in the section', async () => {
    wire([() => json(page())])
    const { container } = await mounted()
    const marks = [...container.querySelectorAll('.exportnote')].filter(
      (m) => m.textContent === 'DRAFT, not locked')
    expect(marks).toHaveLength(1)
    expect(container.querySelector('section.handoffs')!.firstElementChild).toBe(marks[0])
    expect(marks[0].closest('[aria-hidden="true"], [hidden]')).toBeNull()
  })

  it('the case-room link carries the card and names its row', async () => {
    wire([() => json(page())])
    const { container } = await mounted()
    const link = container.querySelector('a.quiet')!
    expect(link.textContent).toBe('Open the case-room')
    expect(link.getAttribute('href')).toBe(`/console?card=${episode().card_id}`)
    for (const id of link.getAttribute('aria-describedby')!.split(' ')) {
      expect(container.querySelector(`[id="${id}"]`)).toBeTruthy()
    }
  })
})

describe('the claim', () => {
  it('posts exactly its two keys, no name, a v4 id; re-reads; moves focus to the result', async () => {
    const calls = wire([() => json(page()), () => json(page([claimed()]))])
    const { container } = await mounted()
    expect(container.querySelector('.escwho')!.textContent).toContain('unassigned')
    openFace(container, 'I am on the night desk')
    await holdUntilPost(container, calls)
    const [post] = posts(calls)
    expect(post.url).toBe(CLAIM)
    const body = bodyOf(post)
    expect(body).toEqual({ request_id: expect.stringMatching(UUID4), reason: 'I am on the night desk' })
    expect(String(post.init!.body)).not.toContain(SEAT.handle)
    await waitFor(() => expect(resultOf(container).textContent).toBe('Claimed by dean-rivera.'))
    expect(document.activeElement).toBe(resultOf(container))
    // the after-state is the re-read's, never a local patch
    await waitFor(() => expect(reads(calls).length).toBe(2))
    await waitFor(() => expect(container.querySelector('.escwho')!.textContent).toContain('active'))
    expect(opener(container)).toBeUndefined()
    expect(document.activeElement).toBe(resultOf(container))
  })

  it('two presses while sending make one POST', async () => {
    let answer!: (r: Response) => void
    const calls = wire([() => json(page())], [() => new Promise<Response>((res) => { answer = res })])
    const { container } = await mounted()
    openFace(container)
    await holdUntilPost(container, calls)
    expect(holdOf(container).disabled).toBe(true)
    fireEvent.keyUp(holdOf(container), { key: ' ' })
    fireEvent.keyDown(holdOf(container), { key: ' ' })
    await act(async () => { await new Promise((r) => setTimeout(r, HOLD_MS + 120)) })
    expect(posts(calls).length).toBe(1)
    await act(async () => { answer(json(claimed())) })
  })

  it('the reason is bounded at the route and arms only on a visible character', async () => {
    wire([() => json(page())])
    const { container } = await mounted()
    fireEvent.click(opener(container))
    expect(reasonOf(container).maxLength).toBe(512)
    expect(holdOf(container).disabled).toBe(true)
    fireEvent.change(reasonOf(container), { target: { value: '​  ' } })
    expect(holdOf(container).disabled).toBe(true)
    fireEvent.change(reasonOf(container), { target: { value: 'x' } })
    expect(holdOf(container).disabled).toBe(false)
  })

  it('the accountability line names the seat, and the reserved sentence carries its marker', async () => {
    wire([() => json(page())])
    const { container } = await mounted()
    openFace(container)
    expect(holdOf(container).querySelector('small')!.textContent).toBe(
      'claimed by Dean Rivera · reason required')
    const lead = container.querySelector('.wnote b')!
    expect(lead.textContent).toBe(
      "Your name becomes this handoff's owner. It does not reach the person or confirm the handoff.")
    expect(lead.nextElementSibling!.tagName).toBe('SPAN')
    expect(lead.nextElementSibling!.textContent).toBe('DRAFT — not seated')
  })
})

describe('T1 — the handoff refusals do not speak like the others', () => {
  it.each([
    ['already_owned', 409, 'This handoff already has an active owner.'],
    ['invalid_transition', 409, 'This handoff no longer has an open task to claim.'],
    ['request_conflict', 409, 'The request identifier names another claim.'],
    ['owner_unavailable', 409, 'The witnessed fictional operator is unavailable.'],
    ['not_found', 404, 'No handoff record is available.'],
    ['invalid_body', 422, 'A visible reason is required.'],
  ] as Array<[string, number, string]>)('%s renders its message in the refusal region', async (code, status, message) => {
    const calls = wire([() => json(page())], [() => json({ detail: { code, message } }, status)])
    const { container } = await mounted()
    openFace(container, 'typed and kept')
    const region = refusalOf(container)
    expect(region.textContent).toBe('')
    await holdUntilPost(container, calls)
    await waitFor(() => expect(refusalOf(container).textContent).toBe(message))
    // the same node: a change inside an existing live region, not a mount
    expect(refusalOf(container)).toBe(region)
    expect(document.activeElement).toBe(region)
    expect(container.textContent).not.toContain('[object Object]')
    // the row stays open, and the typed fields stay (3.3.7)
    expect(reasonOf(container).value).toBe('typed and kept')
    expect(reasonOf(container).readOnly).toBe(false)
    expect(reads(calls).length).toBe(1)
  })

  it('a 401 from the guard speaks in its string; the act stays', async () => {
    const said = 'this seat has no witnessed session — an operator must sign in.'
    const calls = wire([() => json(page())], [() => json({ detail: said }, 401)])
    const { container } = await mounted()
    openFace(container)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(refusalOf(container).textContent).toBe(said))
    expect(holdOf(container)).toBeTruthy()
  })

  it.each([
    ['a list detail', () => json({ detail: [{ loc: ['body'], msg: 'x' }] }, 422), 'the act was refused (422)'],
    ['an object with no sentence', () => json({ detail: { code: 'x' } }, 409), 'the act was refused (409)'],
    ['a non-string message', () => json({ detail: { code: 'x', message: { a: 1 } } }, 409), 'the act was refused (409)'],
    ['a 500', () => json({}, 500), 'the act was refused (500)'],
    ['an unparseable body', () => new Response('<html>', { status: 502 }), 'the act was refused (502)'],
  ] as Array<[string, () => Response, string]>)('%s earns the fallback, never an object', async (_n, step, said) => {
    const calls = wire([() => json(page())], [step])
    const { container } = await mounted()
    openFace(container)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(refusalOf(container).textContent).toBe(said))
  })
})

describe('T2 — the claim is the one idempotent act, and the screen uses it', () => {
  it('a rejected fetch says the answer did not arrive, re-reads, locks the reason; the next hold sends the same id', async () => {
    const calls = wire(
      [() => json(page())],
      [() => new Error('offline'), () => json(claimed())])
    const { container } = await mounted()
    openFace(container, 'first and only words')
    await holdUntilPost(container, calls)
    await waitFor(() => expect(resultOf(container).textContent).toBe(
      "The claim's answer did not arrive. It may have landed; the list is read again."))
    await waitFor(() => expect(reads(calls).length).toBe(2))
    expect(document.activeElement).toBe(resultOf(container))
    expect(reasonOf(container).readOnly).toBe(true)
    expect(reasonOf(container).value).toBe('first and only words')
    await waitFor(() => expect(holdOf(container).disabled).toBe(false))
    await holdUntilPost(container, calls, 2)
    const [first, second] = posts(calls).map(bodyOf)
    expect(second).toEqual(first)
  })

  it('a 503 speaks verbatim, keeps the id, locks the reason and re-reads', async () => {
    const message = 'The result is not confirmed. Read or replay this request identifier.'
    const calls = wire(
      [() => json(page())],
      [() => json({ detail: { code: 'temporarily_unavailable', message } }, 503),
       () => json(claimed())])
    const { container } = await mounted()
    openFace(container, 'first and only words')
    await holdUntilPost(container, calls)
    await waitFor(() => expect(refusalOf(container).textContent).toBe(message))
    expect(document.activeElement).toBe(refusalOf(container))
    await waitFor(() => expect(reads(calls).length).toBe(2))
    expect(reasonOf(container).readOnly).toBe(true)
    await waitFor(() => expect(holdOf(container).disabled).toBe(false))
    await holdUntilPost(container, calls, 2)
    const [first, second] = posts(calls).map(bodyOf)
    expect(second.request_id).toBe(first.request_id)
    expect(second.reason).toBe(first.reason)
  })

  it('the lock survives a failed re-read and the row coming back', async () => {
    const calls = wire(
      [() => json(page()), () => json({}, 500), () => json(page())],
      [() => new Error('offline'), () => json(claimed())])
    const { container } = await mounted()
    openFace(container, 'first and only words')
    await holdUntilPost(container, calls)
    await waitFor(() => expect(container.querySelector('.escrefused')).toBeTruthy())
    // the amber admission stands alone, and the screen offers the read again
    expect(container.querySelector('.esccard')).toBeNull()
    fireEvent.click([...container.querySelectorAll('button.quiet')].find(
      (b) => b.textContent === 'Read the list again')!)
    await waitFor(() => expect(container.querySelector('.esccard')).toBeTruthy())
    expect(opener(container).getAttribute('aria-expanded')).toBe('true')
    expect(reasonOf(container).readOnly).toBe(true)
    expect(reasonOf(container).value).toBe('first and only words')
    await holdUntilPost(container, calls, 2)
    const [first, second] = posts(calls).map(bodyOf)
    expect(second).toEqual(first)
  })

  it('a re-read that shows the seat as owner settles it: the claim landed', async () => {
    const calls = wire([() => json(page()), () => json(page([claimed()]))], [() => new Error('offline')])
    const { container } = await mounted()
    openFace(container)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(resultOf(container).textContent).toBe(
      'Claimed by dean-rivera. The re-read shows it.'))
    expect(opener(container)).toBeUndefined()
    expect(posts(calls).length).toBe(1)
  })

  it('a re-read that shows no owner: closing the face starts a new claim with a new id', async () => {
    const calls = wire([() => json(page())], [() => new Error('offline'), () => json(claimed())])
    const { container } = await mounted()
    openFace(container, 'first words')
    await holdUntilPost(container, calls)
    await waitFor(() => expect(container.querySelector('.wmeta')!.textContent).toContain(
      'The list shows no owner yet.'))
    fireEvent.click(opener(container))        // close
    expect(container.querySelector('.signhold')).toBeNull()
    openFace(container, 'better words')
    expect(reasonOf(container).readOnly).toBe(false)
    await holdUntilPost(container, calls, 2)
    const [first, second] = posts(calls).map(bodyOf)
    expect(second.request_id).not.toBe(first.request_id)
    expect(second.reason).toBe('better words')
  })

  it('closing the face before any re-read has answered keeps the lock', async () => {
    const calls = wire(
      [() => json(page()), () => new Promise<Response>(() => {})],
      [() => new Error('offline')])
    const { container } = await mounted()
    openFace(container, 'first words')
    await holdUntilPost(container, calls)
    await waitFor(() => expect(reads(calls).length).toBe(2))
    fireEvent.click(opener(container))
    fireEvent.click(opener(container))
    expect(reasonOf(container).readOnly).toBe(true)
    expect(reasonOf(container).value).toBe('first words')
  })

  it('a definite 409 then a new face mints a new id', async () => {
    const calls = wire(
      [() => json(page())],
      [() => json({ detail: { code: 'already_owned', message: 'owned' } }, 409), () => json(claimed())])
    const { container } = await mounted()
    openFace(container)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(refusalOf(container).textContent).toBe('owned'))
    fireEvent.click(opener(container))
    openFace(container)
    await holdUntilPost(container, calls, 2)
    const [first, second] = posts(calls).map(bodyOf)
    expect(second.request_id).not.toBe(first.request_id)
    expect(second.request_id).toMatch(UUID4)
  })

  it('a definite refusal ends that id on the same face too', async () => {
    const calls = wire(
      [() => json(page())],
      [() => json({ detail: { code: 'request_conflict', message: 'conflict' } }, 409), () => json(claimed())])
    const { container } = await mounted()
    openFace(container)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(refusalOf(container).textContent).toBe('conflict'))
    await holdUntilPost(container, calls, 2)
    const [first, second] = posts(calls).map(bodyOf)
    expect(second.request_id).not.toBe(first.request_id)
  })

  it('crypto.randomUUID is not needed: the id comes from getRandomValues', async () => {
    const spy = vi.spyOn(globalThis.crypto, 'getRandomValues')
    wire([() => json(page())])
    const { container } = await mounted()
    fireEvent.click(opener(container))
    expect(spy).toHaveBeenCalled()
  })
})

describe('the keyboard — the whole act, no pointer', () => {
  /** DOM order is Tab order here: no positive tabindex exists in this file,
   *  and jsdom has no Tab of its own. The real key is the browser leg's. */
  function tabTo(c: HTMLElement, wanted: HTMLElement) {
    const stops = [...c.querySelectorAll<HTMLElement>(
      'a[href], button:not(:disabled), input:not(:disabled), select:not(:disabled)')]
    const from = stops.indexOf(document.activeElement as HTMLElement)
    const next = stops.indexOf(wanted)
    expect(next).toBeGreaterThan(from)
    wanted.focus()
  }

  it('Tab to the opener, type, Tab to the hold, Space-hold; focus lands on the result', async () => {
    const calls = wire([() => json(page()), () => json(page([claimed()]))])
    const { container } = await mounted()
    tabTo(container, container.querySelector('a.quiet') as HTMLElement)
    tabTo(container, opener(container))
    fireEvent.click(opener(container))        // Enter or Space on a native button
    expect(opener(container).getAttribute('aria-expanded')).toBe('true')
    tabTo(container, reasonOf(container))
    fireEvent.change(reasonOf(container), { target: { value: 'by keyboard' } })
    tabTo(container, holdOf(container))
    await holdUntilPost(container, calls)
    await waitFor(() => expect(document.activeElement).toBe(resultOf(container)))
  })

  it('Enter on the hold commits nothing; Enter in the input commits nothing', async () => {
    const calls = wire([() => json(page())])
    const { container } = await mounted()
    openFace(container)
    fireEvent.keyDown(reasonOf(container), { key: 'Enter' })
    fireEvent.keyDown(holdOf(container), { key: 'Enter' })
    await act(async () => { await new Promise((r) => setTimeout(r, HOLD_MS + 120)) })
    expect(posts(calls).length).toBe(0)
    expect(container.querySelector('form')).toBeNull()
  })

  it('an early Space release commits nothing', async () => {
    const calls = wire([() => json(page())])
    const { container } = await mounted()
    openFace(container)
    fireEvent.keyDown(holdOf(container), { key: ' ' })
    fireEvent.keyUp(holdOf(container), { key: ' ' })
    await act(async () => { await new Promise((r) => setTimeout(r, HOLD_MS + 120)) })
    expect(posts(calls).length).toBe(0)
  })

  it('focus lands on the refusal after a refusal', async () => {
    const calls = wire([() => json(page())], [() => json({ detail: { code: 'x', message: 'no' } }, 409)])
    const { container } = await mounted()
    openFace(container)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(document.activeElement).toBe(refusalOf(container)))
  })
})

describe('the screen reader', () => {
  it('every control has its name; the weight note and the required fact are reachable', async () => {
    wire([() => json(page())])
    const { container, getByRole, getByLabelText } = await mounted()
    getByRole('button', { name: 'Claim this handoff' })
    getByRole('link', { name: 'Open the case-room' })
    fireEvent.click(opener(container))
    const input = getByLabelText('Why you are taking this, in your words') as HTMLInputElement
    expect(input.required).toBe(true)
    const hold = getByRole('button', { name: /Hold to claim this handoff/ })
    const weight = container.querySelector(`[id="${hold.getAttribute('aria-describedby')}"]`)!
    expect(weight.textContent).toContain('The hold is the weight.')
  })

  it('the result region exists before its text changes, and is the same node after', async () => {
    let answer!: (r: Response) => void
    const calls = wire(
      [() => json(page()), () => json(page([claimed()]))],
      [() => new Promise<Response>((res) => { answer = res })])
    const { container } = await mounted()
    openFace(container)
    await holdUntilPost(container, calls)
    const region = resultOf(container)
    expect(region.getAttribute('aria-live')).toBe('polite')
    expect(region.textContent).toBe('')
    await act(async () => { answer(json(claimed())) })
    await waitFor(() => expect(resultOf(container).textContent).toBe('Claimed by dean-rivera.'))
    expect(resultOf(container)).toBe(region)
  })

  it('the result region survives the re-read going calm and going refused', async () => {
    for (const after of [() => json(page([])), () => json({}, 500)]) {
      const calls = wire([() => json(page()), after])
      const { container, unmount } = await mounted()
      openFace(container)
      await holdUntilPost(container, calls)
      await waitFor(() => expect(resultOf(container).textContent).toBe('Claimed by dean-rivera.'))
      const region = resultOf(container)
      await waitFor(() => expect(reads(calls).length).toBe(2))
      await waitFor(() => expect(container.querySelector('.esccard')).toBeNull())
      expect(resultOf(container)).toBe(region)
      expect(document.activeElement).toBe(region)
      unmount()
      vi.restoreAllMocks()
    }
  })
})

describe('the room keeps its sections where they stood', () => {
  it('each new lane spans the grid row, so a locked screen does not change column', () => {
    // `.room` is a two-column grid placed by source order. A real browser showed
    // a new first child pushing the queue into the 288px column. jsdom has no
    // layout, so the source rule is what this file can hold; the screenshots
    // hold the rest.
    for (const lane of ['handoffs', 'appeals', 'confessions']) {
      expect(shell).toMatch(new RegExp(`\\.console \\.${lane}[^{]*\\{[^}]*grid-column: 1 / -1`))
    }
  })
})

describe('axe — zero violations over each state', () => {
  it('idle, open, refused, result', async () => {
    const calls = wire(
      [() => json(page()), () => json(page([claimed()]))],
      [() => json({ detail: { code: 'x', message: 'no' } }, 409), () => json(claimed())])
    const { container } = await mounted()
    await axeClean(container)
    openFace(container)
    await axeClean(container)
    await holdUntilPost(container, calls)
    await waitFor(() => expect(refusalOf(container).textContent).toBe('no'))
    await axeClean(container)
    await holdUntilPost(container, calls, 2)
    await waitFor(() => expect(resultOf(container).textContent).toBe('Claimed by dean-rivera.'))
    await axeClean(container)
  }, HOLD_MS * 40) // four axe runs and two holds; a loaded host is not a defect
})
