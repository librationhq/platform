// THE ATTACKER'S CASES AGAINST issue 534, ROUND TWO — her typed words kept
// in the page's memory (`session.ts::useDraft`, the shell's store).
//
// Each case drives the PRODUCTION router and shell, the way
// `ConsoleShell.test.tsx` and `ConsoleSession.test.tsx` do, with `fetch`
// answered by hand. Nothing waits on the machine's speed: the read that
// follows an act is a promise this file holds and releases itself, so the
// panel's "loading is nothing" render (it unmounts its rows while it reads
// again) happens by construction, as it does over any real network.
import { act, cleanup, fireEvent, render, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { HOLD_MS } from './Holds'
import type { CardHolds } from './Holds'
import { router } from '../router'
import './ConsoleShell' // before the first test: /console loads it on demand

const DEAN = {
  operator_id: '00000000-0000-4000-8000-0000000000aa',
  handle: 'dean-rivera',
  display_name: 'Dean Rivera',
  tenant_id: '00000000-0000-4000-8000-000000000001',
  seat: 'Meridian Ridge University (synthetic) · Dean Rivera',
}
const CARD = 'eeeeeeee-0000-4000-8000-000000000001'
/** What a named human tried, in her words (fictional). */
const ATTEMPT = 'rang back from the campus desk; no answer'

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status, headers: { 'Content-Type': 'application/json' },
  })
}

/** A texted emergency card: the read serves `sms_only` and `attempt_open`,
 *  so the attempt is offered at `engaged` AND again at `contact_attempted`
 *  (`Holds.test.tsx`'s H-1 and H-2 pin both). */
function texted(overlay: string): CardHolds {
  return {
    card_id: CARD, overlay, live_overlays: [overlay], unserved: [], in_flight: [],
    open_tasks: [], correction_holds: [], rest_holds: [], sms_only: true,
    attempt_open: true,
  } as CardHolds
}

/** What every other read the shell makes on a card answers a seat. */
function seated(url: string): Response {
  if (url.endsWith('/escalations')) return json({ escalations: [] })
  if (url.endsWith('/quarantine')) return json({ quarantined: [] })
  if (url.endsWith('/dispatch')) return json({ pages: [], assignments: [], follow_ups: [] })
  if (url.endsWith('/queue')) {
    return json({ rows: [], total: 0, assist_banner: null,
                  backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null,
                             waiting_deferred: 0 } })
  }
  if (url.endsWith('/notices')) return json({ card_id: CARD, notices: [] })
  if (url.endsWith('/late-disposition')) return json({ detail: 'no such card' }, 404)
  if (url.includes('/ledger')) {
    return json({ card_id: CARD, entries: [], chain: { entries: 0, breaks: 0, first_break: null,
      at: '2026-09-28T00:00:00Z', checked: ['canonical', 'chain'],
      unchecked: ['merkle', 'timestamp', 'coverage'] } })
  }
  return json({ sends_open: true, frozen_for_campus: false, thrown_by: null, reason: null, at: null })
}

async function at(path: string) {
  router.update({ history: createMemoryHistory({ initialEntries: [path] }) })
  const view = render(<RouterProvider router={router} />)
  await waitFor(() => expect(document.querySelector('main')).toBeTruthy())
  return view
}

function held() {
  let resolve!: (r: Response) => void
  const promise = new Promise<Response>((yes) => { resolve = yes })
  return { promise, resolve }
}

const attemptBox = (c: HTMLElement) =>
  c.querySelector(`#hold-attempt-${CARD}`) as HTMLInputElement | null
const attemptButton = (c: HTMLElement) =>
  [...c.querySelectorAll('.signhold')]
    .find((el) => el.textContent!.includes('record your attempt')) as HTMLButtonElement | undefined

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
  window.history.replaceState({}, '', '/')
})

describe('issue 534 attack r2 — her words in the page memory', () => {
  // FINDING BLOCKING (web/src/console/Holds.tsx, `ReleaseAct`: the reason is
  // `useDraft(`release:${id}`)` since round two, and `commit` never empties
  // it when the act succeeds; the same is true of every act panel except the
  // freeze switch and the assign form, which empty theirs). Every panel
  // reads again after an act and unmounts its rows while it does, so the
  // act's box is mounted afresh from the shell's store. Before round two it
  // started empty; now it starts with the words she has just SEALED. On a
  // texted emergency card the attempt is offered again at
  // `contact_attempted`, so the box she meets under "A named human recorded
  // an attempt to reach this person." holds her recorded attempt again,
  // armed: one more hold seals a second attempt, in her name and her words,
  // that nobody made.
  it('after an attempt is recorded, the attempt box does not hold the words '
     + 'that were just sealed', async () => {
    let recorded = false
    const sealed: Array<{ url: string; body: string }> = []
    const reread: Array<ReturnType<typeof held>> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (url.endsWith('/session/whoami')) return Promise.resolve(json(DEAN))
      if (init?.method === 'POST') {
        sealed.push({ url, body: String(init.body) })
        recorded = true
        return Promise.resolve(json({}))
      }
      if (url.endsWith('/holds')) {
        if (!recorded) return Promise.resolve(json(texted('engaged')))
        // the read after the act lands a moment later, as over any network
        const answer = held()
        reread.push(answer)
        return answer.promise
      }
      return Promise.resolve(seated(url))
    })
    window.history.replaceState({}, '', `/console?card=${CARD}`)
    const view = await at('/console')
    await waitFor(() => expect(attemptButton(view.container)).toBeTruthy())

    fireEvent.change(attemptBox(view.container)!, { target: { value: ATTEMPT } })
    fireEvent.pointerDown(attemptButton(view.container)!)
    await waitFor(() => expect(reread).toHaveLength(1), { timeout: HOLD_MS * 3 })
    // The control: the act was sealed once, with her words, and the panel
    // unmounted its rows while it reads again.
    expect(sealed).toEqual([{ url: `/api/console/cards/${CARD}/contact-attempted`,
                              body: JSON.stringify({ reason: ATTEMPT }) }])
    await act(async () => {})
    expect(attemptBox(view.container)).toBeNull()

    await act(async () => { reread[0].resolve(json(texted('contact_attempted'))) })
    await waitFor(() => expect(view.container.textContent)
      .toContain('A named human recorded an attempt to reach this person.'))
    // The attempt is offered again (a texted card), and its box is a new
    // attempt's box: it must not hold the attempt already sealed.
    expect(attemptButton(view.container)).toBeTruthy()
    expect(attemptBox(view.container)!.value,
      'the words of an attempt already recorded are back in the box, armed for a second seal')
      .toBe('')
  })
})
