/** THE OPERATOR SCREENS, END TO END: the real components against the real API.
 *  Run only by `packages/spine/tests/test_operator_screens_e2e.py`, which starts
 *  the server and names one story. Every sentence asserted as a refusal is read
 *  back from the real answer on the wire; none is a fixture's. All fictional.
 */
import { cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import { afterEach, expect, it } from 'vitest'

import { Appeals } from '../src/console/Appeals'
import { Confessions } from '../src/console/Confessions'
import { HOLD_MS, Handoffs } from '../src/console/Handoffs'
import { Storm } from '../src/console/Storm'

const env = process.env as Record<string, string>
const ORIGIN = env.E2E_ORIGIN

type Wire = { url: string; method: string; body: unknown; status: number; answer: unknown }
const wire: Wire[] = []
let jar = ''

// THE SHIM: the origin and the session cookie, and nothing else. It answers
// nothing itself; the log reads a clone of the real response.
const real = globalThis.fetch
globalThis.fetch = (async (input: RequestInfo | URL, init?: RequestInit) => {
  const url = String(input)
  const r = await real(url.startsWith('/') ? ORIGIN + url : url, {
    ...init, headers: { ...(init?.headers as object), ...(jar ? { cookie: jar } : {}) },
  })
  wire.push({
    url, method: init?.method || 'GET',
    body: init?.body ? JSON.parse(String(init.body)) : null,
    status: r.status, answer: await r.clone().json().catch(() => null),
  })
  return r
}) as typeof fetch

type Who = { tenant_id: string; operator_id: string; handle: string; display_name: string }

/** The real login route; the cookie it sets is the jar the shim carries. */
async function login(handle: string): Promise<{ who: Who; cookie: string }> {
  const r = await real(`${ORIGIN}/api/console/session/login`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ handle, password: env.E2E_PASSWORD }),
  })
  expect(r.status).toBe(200)
  return { who: (await r.json()) as Who, cookie: r.headers.getSetCookie()[0].split(';')[0] }
}

const lastPost = () => wire.filter((w) => w.method === 'POST').at(-1)!
const set = (el: Element, value: string) => fireEvent.change(el, { target: { value } })

/** Space down on the real hold, and the drawn clock; the POST lands on the wire. */
async function hold(scope: HTMLElement) {
  const before = wire.filter((w) => w.method === 'POST').length
  const button = scope.querySelector('.signhold') as HTMLButtonElement
  expect(button.disabled).toBe(false)
  button.focus()
  fireEvent.keyDown(button, { key: ' ' })
  await waitFor(() => expect(wire.filter((w) => w.method === 'POST').length).toBe(before + 1),
                { timeout: HOLD_MS * 40 })
}

/** The row of one card, through its case-room door. */
async function rowOf(container: HTMLElement, card: string): Promise<HTMLElement> {
  return waitFor(() => {
    const row = [...container.querySelectorAll<HTMLElement>('.esccard')].find(
      (el) => el.querySelector(`a[href="/console?card=${card}"]`))
    expect(row).toBeTruthy()
    return row!
  }, { timeout: HOLD_MS * 40 })
}
const result = (c: HTMLElement) => c.querySelector('p.esccalm[role="status"]') as HTMLElement
const refusal = (c: HTMLElement) => c.querySelector('p.refused') as HTMLElement
const long = { timeout: HOLD_MS * 40 }

/** The sentence the store's answer carries, in either of its two shapes. */
function spoken(answer: unknown): string {
  const detail = (answer as { detail: unknown }).detail
  return typeof detail === 'string' ? detail : (detail as { message: string }).message
}

const stories: Record<string, () => Promise<void>> = {
  async handoff() {
    const first = await login(env.E2E_SEAT)
    const second = await login(env.E2E_SECOND_SEAT)
    // The second seat has the face open when the first seat takes it.
    jar = second.cookie
    const late = render(<main className="console"><Handoffs seat={second.who} /></main>)
    const lateRow = await rowOf(late.container, env.E2E_CARD)
    expect(lateRow.querySelector('.escwho')!.textContent).toContain('unassigned')
    fireEvent.click(within(lateRow).getByRole('button', { name: 'Claim this handoff' }))
    set(lateRow.querySelector('.reasonin')!, 'the second seat, a moment late')

    jar = first.cookie
    const view = render(<main className="console"><Handoffs seat={first.who} /></main>)
    const row = await rowOf(view.container, env.E2E_CARD)
    fireEvent.click(within(row).getByRole('button', { name: 'Claim this handoff' }))
    set(row.querySelector('.reasonin')!, 'I am on the night desk')
    await hold(row)
    const sent = lastPost()
    expect(sent.url).toBe(`/api/console/emergency-handoffs/${env.E2E_EPISODE}/claim`)
    expect(sent.status).toBe(200)
    expect(Object.keys(sent.body as object).sort()).toEqual(['reason', 'request_id'])
    expect(JSON.stringify(sent.body)).not.toContain(env.E2E_SEAT)
    expect((sent.answer as { owner_handle: string }).owner_handle).toBe(env.E2E_SEAT)
    await waitFor(() => expect(result(view.container).textContent).toBe(`Claimed by ${env.E2E_SEAT}.`), long)
    expect(document.activeElement).toBe(result(view.container))
    // the after-state, from the re-read
    await waitFor(async () => {
      const after = await rowOf(view.container, env.E2E_CARD)
      expect(after.querySelector('.escwho')!.textContent).toContain(`${env.E2E_SEAT} · active`)
      expect(within(after).queryByRole('button', { name: 'Claim this handoff' })).toBeNull()
    }, long)

    // T2's premise, against the real store: the same id and request replays.
    const replay = await fetch(sent.url, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(sent.body),
    })
    expect(replay.status).toBe(200)

    // THE REAL REFUSAL: a second seat's already_owned, its object shape spoken.
    jar = second.cookie
    await hold(lateRow)
    const refused = lastPost()
    expect(refused.status).toBe(409)
    expect((refused.answer as { detail: { code: string } }).detail.code).toBe('already_owned')
    await waitFor(() => expect(refusal(lateRow).textContent).toBe(spoken(refused.answer)), long)
    expect(document.activeElement).toBe(refusal(lateRow))
    expect((lateRow.querySelector('.reasonin') as HTMLInputElement).value).toBe('the second seat, a moment late')
  },

  async ratify() {
    const { who, cookie } = await login(env.E2E_SEAT)
    jar = cookie
    const view = render(<main className="console"><Storm session={{ at: 'in', who }} /></main>)
    const row = await rowOf(view.container, env.E2E_CARD)
    expect(row.querySelector('.escwho')!.textContent).toContain('triage_review')
    fireEvent.click(within(row).getByRole('button', { name: 'Ratify this card' }))
    // WHAT THE MIND REALLY PROPOSED, read from the real evidence.
    await waitFor(() => expect(row.textContent).toContain('the mind proposed'), long)
    const options = (id: string) => [...row.querySelectorAll(`datalist[id="${id}"] option`)]
      .map((o) => (o as HTMLOptionElement).value)
    expect(options(`ratify-classes-${env.E2E_CARD}`)).toEqual(['utility.electric_power'])
    expect(options(`ratify-places-${env.E2E_CARD}`)).toEqual([env.E2E_HALL, env.E2E_ANNEX])
    const field = (name: string) => row.querySelector(`[id="${name}-${env.E2E_CARD}"]`)!
    expect((field('ratify-class') as HTMLInputElement).value).toBe('')
    expect((row.querySelector('.signhold') as HTMLButtonElement).disabled).toBe(true)
    set(field('ratify-class'), 'utility.electric_power')
    set(field('ratify-place'), env.E2E_HALL)
    set(field('ratify-urgency'), 'elevated')
    set(field('ratify-safety'), 'no')
    set(field('ratify-reason'), 'the annex has its own feed; this is the hall')

    // THE REAL REFUSAL: the session gone while the page stood open.
    jar = ''
    await hold(row)
    const refused = lastPost()
    expect(refused.status).toBe(401)
    await waitFor(() => expect(refusal(row).textContent).toBe(spoken(refused.answer)), long)
    expect(document.activeElement).toBe(refusal(row))
    expect((field('ratify-reason') as HTMLInputElement).value).toBe('the annex has its own feed; this is the hall')

    jar = cookie
    await hold(row)
    const sent = lastPost()
    expect(sent.url).toBe(`/api/console/cards/${env.E2E_CARD}/ratify`)
    expect(sent.status).toBe(200)
    expect(sent.body).toEqual({
      issue_class: 'utility.electric_power', entity_ref: env.E2E_HALL, urgency: 'elevated',
      safety_adjacent: false, reason: 'the annex has its own feed; this is the hall',
    })
    expect(sent.answer).toEqual({ ratified: true, card_id: env.E2E_CARD })
    await waitFor(() => expect(result(view.container).textContent).toBe(`Ratified by ${who.display_name}.`), long)
    expect(document.activeElement).toBe(result(view.container))
    await waitFor(async () => {
      const after = await rowOf(view.container, env.E2E_CARD)
      expect(after.querySelector('.escwho')!.textContent).toContain('triaged')
    }, long)
    // T5: `triaged` is two facts, and the opener stays.
    within(await rowOf(view.container, env.E2E_CARD)).getByRole('button', { name: 'Ratify this card' })
  },

  async appeal() {
    const first = await login(env.E2E_SEAT)
    const second = await login(env.E2E_SECOND_SEAT)
    jar = second.cookie
    const late = render(<main className="console"><Appeals seat={second.who} /></main>)
    const lateRow = await rowOf(late.container, env.E2E_CARD)
    fireEvent.click(within(lateRow).getByRole('button', { name: 'Answer this appeal' }))
    set(lateRow.querySelector(`[id="answer-outcome-${env.E2E_APPEAL}"]`)!, 'correctly_not_covered')
    set(lateRow.querySelector(`[id="answer-reason-${env.E2E_APPEAL}"]`)!, 'the second seat, a moment late')

    jar = first.cookie
    const view = render(<main className="console"><Appeals seat={first.who} /></main>)
    const row = await rowOf(view.container, env.E2E_CARD)
    expect(row.querySelector('.esckick')!.textContent).toMatch(/opened|routed/)
    expect(row.textContent).toContain('the notice about the hall never reached me')
    expect(row.textContent).not.toContain('fictional@example.edu')
    fireEvent.click(within(row).getByRole('button', { name: 'Answer this appeal' }))
    const outcome = row.querySelector(`[id="answer-outcome-${env.E2E_APPEAL}"]`)!
    set(outcome, 'record_expired')
    const policy = () => row.querySelector(`[id="answer-policy-${env.E2E_APPEAL}"]`)!
    set(policy(), 'fictional-unknown-policy')
    set(row.querySelector(`[id="answer-reason-${env.E2E_APPEAL}"]`)!, 'the notice reached the hall')

    // THE REAL REFUSAL: an unknown policy, the store's sentence verbatim.
    await hold(row)
    const unknown = lastPost()
    expect(unknown.status).toBe(409)
    expect((unknown.body as { policy: string }).policy).toBe('fictional-unknown-policy')
    await waitFor(() => expect(refusal(row).textContent).toBe(spoken(unknown.answer)), long)
    expect(policy().getAttribute('aria-invalid')).toBe('true')
    expect(document.activeElement).toBe(refusal(row))

    set(outcome, 'covered')
    await hold(row)
    const sent = lastPost()
    expect(sent.url).toBe(`/api/console/appeals/${env.E2E_APPEAL}/answer`)
    expect(sent.status).toBe(200)
    expect(sent.body).toEqual({ outcome: 'covered', reason: 'the notice reached the hall' })
    const region = await waitFor(() => {
      expect(result(view.container).textContent).toBe(`Answered by ${env.E2E_SEAT}: covered.`)
      return result(view.container)
    }, long)
    expect(document.activeElement).toBe(region)
    await waitFor(() => expect(
      view.container.querySelector(`a[href="/console?card=${env.E2E_CARD}"]`)).toBeNull(), long)
    expect(result(view.container)).toBe(region)
    expect(document.activeElement).toBe(region)

    // THE REAL REFUSAL: an answered appeal, from the face still open.
    jar = second.cookie
    await hold(lateRow)
    const answered = lastPost()
    expect(answered.status).toBe(409)
    await waitFor(() => expect(refusal(lateRow).textContent).toBe(spoken(answered.answer)), long)
  },

  async confession() {
    const signer = await login(env.E2E_SEAT)
    const clock = await login(env.E2E_SECOND_SEAT)
    jar = clock.cookie
    const late = render(<main className="console"><Confessions cardId={env.E2E_CARD} seat={clock.who} /></main>)
    const view = render(<main className="console"><Confessions cardId={env.E2E_CARD} seat={clock.who} /></main>)
    const cardOf = async (c: HTMLElement, event: string) => waitFor(() => {
      const input = c.querySelector(`[id="expiry-${event}"]`)
      expect(input).toBeTruthy()
      return input!.closest('.esccard') as HTMLElement
    }, long)
    const local = '2030-01-02T03:04'

    // THE REAL REFUSAL: a correction naming nobody harmed still gets its card,
    // because the read cannot tell, and the store's sentence speaks.
    const nobody = await cardOf(view.container, env.E2E_NOBODY)
    expect(nobody.querySelector('small')!.textContent).toBe(
      `signs ${env.E2E_SEAT} · clock set by ${clock.who.display_name} · sealed`)
    set(nobody.querySelector('input')!, local)
    await hold(nobody)
    const harmless = lastPost()
    expect(harmless.status).toBe(409)
    await waitFor(() => expect(refusal(nobody).textContent).toBe(spoken(harmless.answer)), long)
    expect(document.activeElement).toBe(refusal(nobody))

    // The face still open on the other view, when this one authorizes.
    const lateCard = await cardOf(late.container, env.E2E_HARM)
    set(lateCard.querySelector('input')!, local)

    const harm = await cardOf(view.container, env.E2E_HARM)
    set(harm.querySelector('input')!, local)
    await hold(harm)
    const sent = lastPost()
    expect(sent.url).toBe(`/api/console/cards/${env.E2E_CARD}/confessions`)
    expect(sent.status).toBe(200)
    expect(sent.body).toEqual({ correction_event_id: env.E2E_HARM, expiry: new Date(local).toISOString() })
    const answer = sent.answer as { approved_by: string; authorized_by: string }
    expect(answer.approved_by).toBe(env.E2E_SEAT)
    expect(answer.authorized_by).toBe(env.E2E_SECOND_SEAT)
    expect(signer.who.handle).toBe(env.E2E_SEAT)
    const region = await waitFor(() => {
      expect(result(view.container).textContent).toBe(
        `Confession authorized. It is signed by ${env.E2E_SEAT}; the clock was set by ${env.E2E_SECOND_SEAT}.`)
      return result(view.container)
    }, long)
    expect(document.activeElement).toBe(region)
    // the after-state, from the re-read: the notice now carries this correction
    await waitFor(() => expect(view.container.querySelector(`[id="expiry-${env.E2E_HARM}"]`)).toBeNull(), long)
    expect(result(view.container)).toBe(region)

    // THE REAL REFUSAL: an already-confessed correction, from the face still open.
    await hold(lateCard)
    const again = lastPost()
    expect(again.status).toBe(409)
    await waitFor(() => expect(refusal(lateCard).textContent).toBe(spoken(again.answer)), long)
  },
}

afterEach(() => { cleanup() })

const story = env.E2E_STORY
if (!stories[story]) throw new Error(`no such story: ${story}`)

it(story, stories[story])
