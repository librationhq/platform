// Issue 652 (Founder Ruling F3 Phase 3B PR-1): Open appeals operator panel.
// Fail-first public-entry-point witnesses covering calm state, read failures,
// populated anchored & un-anchored appeals, hold ceremony (HOLD_MS = 900),
// issue 961 keyboard Enter confirm step, shared useInFlight single-flight guard,
// useDraft/useAct lifecycle, 403/404/409/422 refusal rendering, F5 DRAFT mark,
// issue 1090 row disambiguation, and WCAG 2.2 AA axe checks. Fictional data only.
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import axe from 'axe-core'
import { useLayoutEffect, useRef } from 'react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { router } from '../router'
import './ConsoleShell' // before the first test: /console loads it on demand
import { Appeals, HOLD_MS, type OpenAppeal } from './Appeals'
import { Drafts, SessionEnds, useSeatMemory } from './session'

const SEAT = { handle: 'walk-second-look', display_name: 'Walk Second Look' }
const NOW = new Date('2026-12-13T17:00:00.000Z')
const OPENED_1 = '2026-12-13T16:15:00.000Z'
const OPENED_2 = '2026-12-13T15:00:00.000Z'

const APPEAL_1 = '11111111-0000-4000-8000-000000000651'
const APPEAL_2 = '22222222-0000-4000-8000-000000000652'
const APPEAL_3 = '33333333-0000-4000-8000-000000000653'
const APPEAL_4 = '44444444-0000-4000-8000-000000000654'
const CARD_1 = 'aaaaaaaa-0000-4000-8000-000000000001'
const CARD_2 = 'bbbbbbbb-0000-4000-8000-000000000002'
const CARD_3 = 'cccccccc-0000-4000-8000-000000000003'
const CARD_4 = 'dddddddd-0000-4000-8000-000000000004'
const REPORT_1 = 'eeeeeeee-0000-4000-8000-000000000001'

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function anchoredHeldByMe(over: Partial<OpenAppeal> = {}): OpenAppeal {
  return {
    appeal_id: APPEAL_1,
    card_id: CARD_1,
    state: 'routed',
    held_by: SEAT.handle,
    concerns: {
      report_id: REPORT_1,
      description: 'Fictional contest: Aspen west door opener still stuck.',
    },
    opened_at: OPENED_1,
    overlay: 'none',
    emergency: false,
    this_seat: {
      may_answer: true,
      may_take_over: false,
      code: null,
      message: null,
    },
    ...over,
  }
}

function unanchoredHeldByMe(over: Partial<OpenAppeal> = {}): OpenAppeal {
  return {
    appeal_id: APPEAL_2,
    card_id: CARD_2,
    state: 'routed',
    held_by: SEAT.handle,
    concerns: {
      uncovered_claim: {
        description: 'Fictional question: should I have been told about Cadwell Commons?',
        where: 'Cadwell Commons north entry',
        when: 'Tuesday evening',
      },
    },
    opened_at: OPENED_2,
    overlay: 'none',
    emergency: false,
    this_seat: {
      may_answer: true,
      may_take_over: false,
      code: null,
      message: null,
    },
    ...over,
  }
}

function unheldAppeal(over: Partial<OpenAppeal> = {}): OpenAppeal {
  return {
    appeal_id: APPEAL_3,
    card_id: CARD_3,
    state: 'opened',
    held_by: null,
    concerns: {
      report_id: 'eeeeeeee-0000-4000-8000-000000000003',
      description: 'Fictional emergency contest: smoke near Hargrove Hall.',
    },
    opened_at: OPENED_1,
    overlay: 'engaged',
    emergency: true,
    this_seat: {
      may_answer: false,
      may_take_over: true,
      code: 'not_held',
      message: 'Nobody holds this appeal yet, so nobody can answer it. Take it over first, with your reason. Nothing was written.',
    },
    ...over,
  }
}

function contestedAppeal(over: Partial<OpenAppeal> = {}): OpenAppeal {
  return {
    appeal_id: APPEAL_4,
    card_id: CARD_4,
    state: 'routed',
    held_by: 'ops-lead',
    concerns: {
      report_id: 'eeeeeeee-0000-4000-8000-000000000004',
      description: 'Fictional contested report at Meridian Ridge.',
    },
    opened_at: OPENED_2,
    overlay: 'none',
    emergency: false,
    this_seat: {
      may_answer: false,
      may_take_over: false,
      code: 'contested',
      message: 'Your own act stands on the report she contests, so you cannot answer this appeal or take it over: another seat must. Nothing was written.',
    },
    ...over,
  }
}

function MemoryHost({
  seatKey = 't-1|op-1|walk-second-look',
  onSessionEnd = () => {},
  children,
}: {
  seatKey?: string | null
  onSessionEnd?: () => void
  children: React.ReactNode
}) {
  const memory = useSeatMemory(seatKey)
  return (
    <main className="console">
      <SessionEnds.Provider value={onSessionEnd}>
        <Drafts.Provider value={memory}>{children}</Drafts.Provider>
      </SessionEnds.Provider>
    </main>
  )
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('Appeals panel (issue 652, F3 Phase 3B PR-1)', () => {
  it('renders calm empty state and exactly one F5 DRAFT mark when no appeals are open', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({ appeals: [] }))
    const { container } = render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const section = await screen.findByRole('region', { name: 'Open appeals' })
    expect(await within(section).findByText('No open appeals.')).toBeTruthy()
    const marks = [...container.querySelectorAll('p.exportnote')]
      .filter((el) => el.textContent === 'DRAFT, not locked')
    expect(marks).toHaveLength(1)
    expect(section.querySelectorAll('button')).toHaveLength(0)
  })

  it('renders amber admission (never calm) on read failure and notifies session seam on 401', async () => {
    const ended = vi.fn()
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({ detail: 'sign in required' }, 401))
    const { container } = render(
      <MemoryHost onSessionEnd={ended}>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    await waitFor(() => {
      const refusal = container.querySelector('p.escrefused[role="status"]')
      expect(refusal?.textContent).toContain('could not be read')
    })
    expect(ended).toHaveBeenCalledTimes(1)
    expect(container.querySelector('.esccalm')).toBeNull()
  })

  it('lists open appeals with distinct acts per seat permission and renders F5 DRAFT mark once', async () => {
    const appeals = [unheldAppeal(), anchoredHeldByMe(), unanchoredHeldByMe(), contestedAppeal()]
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({ appeals }))
    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const section = await screen.findByRole('region', { name: 'Open appeals' })
    await waitFor(() => expect(section.querySelectorAll('article.esc')).toHaveLength(4))

    // Exactly one DRAFT mark for the whole panel
    const marks = [...section.querySelectorAll('p.exportnote')]
      .filter((el) => el.textContent === 'DRAFT, not locked')
    expect(marks).toHaveLength(1)

    // Emergency/live-overlay row uses .esc.high (amber attention)
    const articles = [...section.querySelectorAll('article.esc')]
    expect(articles[0].classList.contains('high')).toBe(true)
    expect(articles[1].classList.contains('high')).toBe(false)

    // Unheld row offers take-over only (never answer)
    expect(within(articles[0] as HTMLElement).queryByRole('button', { name: /Hold to take over/ })).toBeTruthy()
    expect(within(articles[0] as HTMLElement).queryByRole('button', { name: /Hold to record this answer/ })).toBeNull()

    // Anchored held-by-me row offers answer with all 6 outcomes and NO checked-cards box
    const anchoredSelect = within(articles[1] as HTMLElement).getByRole('combobox')
    expect(within(anchoredSelect).getAllByRole('option').map((o) => (o as HTMLOptionElement).value)).toEqual([
      '', 'covered', 'should_have_been', 'correctly_not_covered', 'record_expired',
      'handling_stands', 'handling_was_wrong',
    ])
    expect(within(articles[1] as HTMLElement).queryByLabelText(/Checked card/i)).toBeNull()

    // Un-anchored held-by-me row offers ONLY the 4 coverage/expired outcomes (no handling outcomes)
    const unanchoredSelect = within(articles[2] as HTMLElement).getByRole('combobox')
    expect(within(unanchoredSelect).getAllByRole('option').map((o) => (o as HTMLOptionElement).value)).toEqual([
      '', 'covered', 'should_have_been', 'correctly_not_covered', 'record_expired',
    ])
    expect(articles[2].textContent).toContain('Cadwell Commons north entry')
    expect(articles[2].textContent).toContain('Tuesday evening')

    // Contested row renders server message and offers ZERO buttons
    expect(articles[3].textContent).toContain('Your own act stands on the report she contests')
    expect(within(articles[3] as HTMLElement).queryAllByRole('button')).toHaveLength(0)
  })

  it('arms strictly on hasVisibleCharacter (rejects whitespace and zero-width chars) and holds for HOLD_MS = 900', async () => {
    expect(HOLD_MS).toBe(900)
    const posts: Array<{ url: string; body: unknown }> = []
    let open = [anchoredHeldByMe()]
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        open = []
        return json({ appeal_id: APPEAL_1, outcome: 'handling_stands', answered_by: SEAT.handle })
      }
      return json({ appeals: open })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const article = await screen.findByRole('article')
    const select = within(article).getByRole('combobox')
    const reasonInput = within(article).getByRole('textbox')
    const holdBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    // Ring carries data-safety-motion
    const ring = holdBtn.querySelector('.holdring')
    expect(ring?.hasAttribute('data-safety-motion')).toBe(true)

    // Choose outcome, try invisible reasons: button stays disabled
    fireEvent.change(select, { target: { value: 'handling_stands' } })
    for (const bad of ['', '   ', '\u200b', '\ufeff', '\u200d\u3000']) {
      fireEvent.change(reasonInput, { target: { value: bad } })
      expect((holdBtn as HTMLButtonElement).disabled).toBe(true)
    }

    // Visible reason arms button
    fireEvent.change(reasonInput, { target: { value: 'Checked dispatch and notice record.' } })
    expect((holdBtn as HTMLButtonElement).disabled).toBe(false)

    // Hold ceremony: HOLD_MS - 1 commits nothing; early release cancels
    vi.useFakeTimers()
    fireEvent.pointerDown(holdBtn)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 1) })
    fireEvent.pointerUp(holdBtn)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(posts).toHaveLength(0)

    // Full hold commits once with exact body
    fireEvent.pointerDown(holdBtn)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    // Trailing click after hold must not open confirm step
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()
    expect(posts).toEqual([{
      url: `/api/console/appeals/${APPEAL_1}/answer`,
      body: { outcome: 'handling_stands', reason: 'Checked dispatch and notice record.' },
    }])
  })

  it('sends policy only for record_expired and checked_cards for un-anchored non-expired answers', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_2, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [unanchoredHeldByMe()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const article = await screen.findByRole('article')
    const select = within(article).getByRole('combobox')
    const reasonInput = within(article).getByLabelText(/Why this answer/i)
    const holdBtn = within(article).getByRole('button', { name: /Hold to record this answer/ })

    // 1. Un-anchored + covered: checked_cards defaults to [] when blank, or splits UUIDs
    fireEvent.change(select, { target: { value: 'covered' } })
    const cardsInput = within(article).getByLabelText(/Checked card IDs/i)
    fireEvent.change(cardsInput, { target: { value: `${CARD_1}, ${CARD_3}` } })
    fireEvent.change(reasonInput, { target: { value: 'Verified both cards for Cadwell Commons.' } })
    fireEvent.click(holdBtn)
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => expect(posts).toHaveLength(1))
    expect(posts[0]).toEqual({
      url: `/api/console/appeals/${APPEAL_2}/answer`,
      body: {
        outcome: 'covered',
        reason: 'Verified both cards for Cadwell Commons.',
        checked_cards: [CARD_1, CARD_3],
      },
    })

    // 2. Un-anchored + record_expired: policy is required, checked_cards is omitted
    const reloaded = await screen.findByRole('article')
    const select2 = within(reloaded).getByRole('combobox')
    const reasonInput2 = within(reloaded).getByLabelText(/Why this answer/i)
    const holdBtn2 = within(reloaded).getByRole('button', { name: /Hold to record this answer/ })
    fireEvent.change(select2, { target: { value: 'record_expired' } })
    expect(within(reloaded).queryByLabelText(/Checked card IDs/i)).toBeNull()
    const policyInput = within(reloaded).getByLabelText(/Retention policy/i)
    fireEvent.change(reasonInput2, { target: { value: 'Record aged past schedule.' } })
    expect((holdBtn2 as HTMLButtonElement).disabled).toBe(true)
    fireEvent.change(policyInput, { target: { value: 'retention-30d' } })
    expect((holdBtn2 as HTMLButtonElement).disabled).toBe(false)
    fireEvent.click(holdBtn2)
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => expect(posts).toHaveLength(2))
    expect(posts[1]).toEqual({
      url: `/api/console/appeals/${APPEAL_2}/answer`,
      body: {
        outcome: 'record_expired',
        reason: 'Record aged past schedule.',
        policy: 'retention-30d',
      },
    })
  })

  it('supports issue 961 keyboard Enter confirm step, Escape/Cancel focus restore, and blur dismissal without moving focus', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    let open = [unheldAppeal()]
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        open = []
        return json({ appeal_id: APPEAL_3, held_by: SEAT.handle, taken_from: null })
      }
      return json({ appeals: open })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const article = await screen.findByRole('article')
    const reasonInput = within(article).getByRole('textbox')
    const holdBtn = within(article).getByRole('button', { name: /Hold to take over/ })

    fireEvent.change(reasonInput, { target: { value: 'Covering overnight desk.' } })

    // Repeated Enter opens nothing
    fireEvent.keyDown(holdBtn, { key: 'Enter', repeat: true })
    expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()

    // Enter opens confirm step and focuses the group itself (not Confirm)
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step = screen.getByRole('group', { name: /Confirm:/ })
    expect(document.activeElement).toBe(step)

    // Second Enter on group commits nothing
    fireEvent.keyDown(step, { key: 'Enter' })
    expect(posts).toHaveLength(0)

    // Escape dismisses and restores focus to hold button
    fireEvent.keyDown(step, { key: 'Escape' })
    expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()
    expect(document.activeElement).toBe(holdBtn)

    // Cancel dismisses and restores focus to hold button
    fireEvent.click(holdBtn)
    const step2 = screen.getByRole('group', { name: /Confirm:/ })
    fireEvent.click(within(step2).getByRole('button', { name: 'Cancel' }))
    expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()
    expect(document.activeElement).toBe(holdBtn)

    // Blur leaving confirm step closes without moving focus back
    fireEvent.click(holdBtn)
    const step3 = screen.getByRole('group', { name: /Confirm:/ })
    fireEvent.blur(step3, { relatedTarget: reasonInput })
    expect(screen.queryByRole('group', { name: /Confirm:/ })).toBeNull()
    expect(document.activeElement).not.toBe(holdBtn)

    // Enter + click Confirm posts take-over once
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step4 = screen.getByRole('group', { name: /Confirm:/ })
    fireEvent.click(within(step4).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => expect(posts).toHaveLength(1))
    expect(posts[0]).toEqual({
      url: `/api/console/appeals/${APPEAL_3}/take-over`,
      body: { reason: 'Covering overnight desk.' },
    })
  })

  it('uses one shared useInFlight guard to disarm both hold and confirm paths while pending', async () => {
    let releasePost!: (r: Response) => void
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') {
        postCount++
        return new Promise<Response>((res) => { releasePost = res })
      }
      return Promise.resolve(json({ appeals: [unheldAppeal()] }))
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const article = await screen.findByRole('article')
    const reasonInput = within(article).getByRole('textbox')
    const holdBtn = within(article).getByRole('button', { name: /Hold to take over/ })

    fireEvent.change(reasonInput, { target: { value: 'Taking over while on shift.' } })
    fireEvent.click(holdBtn)
    const step = screen.getByRole('group', { name: /Confirm:/ })
    const confirmBtn = within(step).getByRole('button', { name: /Confirm:/ })

    fireEvent.click(confirmBtn)
    await waitFor(() => expect(postCount).toBe(1))
    expect((holdBtn as HTMLButtonElement).disabled).toBe(true)
    expect((reasonInput as HTMLInputElement).disabled).toBe(true)

    // Attempting hold or second confirm click while pending sends nothing
    fireEvent.pointerDown(holdBtn)
    fireEvent.click(confirmBtn)
    expect(postCount).toBe(1)

    await act(async () => {
      releasePost(json({ appeal_id: APPEAL_3, held_by: SEAT.handle, taken_from: null }))
    })
    await waitFor(() => {
      const reloaded = screen.getByRole('article')
      expect((within(reloaded).getByRole('textbox') as HTMLInputElement).value).toBe('')
    })
  })

  it('empties drafts on 200 acceptance and keeps drafts + surfaces string and structured dict detail on 403/404/409/422/503 refusals (P0-1)', async () => {
    let getCount = 0
    const refusals: Array<[number, unknown, string, boolean]> = [
      [403, { detail: { code: 'contested', message: 'Your own act stands on the report she contests.' } },
        'Your own act stands on the report she contests.', true],
      [404, { detail: 'no appeal is readable for that id from this seat' },
        'no appeal is readable for that id from this seat', true],
      [409, { detail: { code: 'already_yours', message: 'You already hold this appeal. Nothing was written.' } },
        'You already hold this appeal. Nothing was written.', true],
      [409, { detail: 'this appeal is answered already, and an answer is sealed (0112)' },
        'this appeal is answered already, and an answer is sealed (0112)', true],
      [422, { detail: 'an answer carries its reason' },
        'an answer carries its reason', false],
      [422, { detail: [{ loc: ['body', 'reason'], msg: 'Field required' }] },
        'the appeal answer was refused (422)', false],
      [503, { detail: { code: 'card_busy', message: 'Another transaction holds the card this appeal concerns.' } },
        'Another transaction holds the card this appeal concerns.', false],
    ]
    let nextReply: [number, unknown] = [403, refusals[0][1]]
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') return json(nextReply[1], nextReply[0])
      getCount++
      return json({ appeals: [anchoredHeldByMe()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const article = await screen.findByRole('article')
    const select = within(article).getByRole('combobox')
    const reasonInput = within(article).getByRole('textbox')

    fireEvent.change(select, { target: { value: 'covered' } })
    fireEvent.change(reasonInput, { target: { value: 'Draft reason that must survive refusal.' } })

    for (const [status, body, expected, shouldRefresh] of refusals) {
      const getsBefore = getCount
      nextReply = [status, body]
      const currentArticle = await screen.findByRole('article')
      fireEvent.click(within(currentArticle).getByRole('button', { name: /Hold to record this answer/ }))
      const step = screen.getByRole('group', { name: /Confirm:/ })
      fireEvent.click(within(step).getByRole('button', { name: /Confirm:/ }))
      if (shouldRefresh) {
        await waitFor(() => expect(getCount).toBe(getsBefore + 1))
      }
      await waitFor(() => {
        const refreshed = screen.getByRole('article')
        const refused = refreshed.querySelector('p.refused[role="status"]')
        expect(refused?.textContent).toBe(expected)
      })
      if (!shouldRefresh) {
        expect(getCount).toBe(getsBefore)
      }
      // Draft survives refusal
      const refreshed = screen.getByRole('article')
      expect((within(refreshed).getByRole('textbox') as HTMLInputElement).value).toBe('Draft reason that must survive refusal.')
      expect((within(refreshed).getByRole('combobox') as HTMLSelectElement).value).toBe('covered')
    }

    // Non-JSON 502 error body falls back cleanly without throwing TypeError
    nextReply = [502, null]
    vi.spyOn(globalThis, 'fetch').mockImplementationOnce(async () => new Response('bad gateway', { status: 502 }))
    const before502 = await screen.findByRole('article')
    fireEvent.click(within(before502).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => {
      const refreshed = screen.getByRole('article')
      const refused = refreshed.querySelector('p.refused[role="status"]')
      expect(refused?.textContent).toBe('the appeal answer was refused (502)')
    })

    // Now accept (200): draft is emptied
    nextReply = [200, { appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle }]
    const before200 = await screen.findByRole('article')
    fireEvent.click(within(before200).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => {
      const refreshed = screen.getByRole('article')
      expect((within(refreshed).getByRole('textbox') as HTMLInputElement).value).toBe('')
      expect((within(refreshed).getByRole('combobox') as HTMLSelectElement).value).toBe('')
    })
  })

  it('commits on Space-hold at HOLD_MS and preserves drafts and in-flight lock across remount under Drafts.Provider', async () => {
    let releasePost!: (r: Response) => void
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') {
        postCount++
        return new Promise<Response>((res) => { releasePost = res })
      }
      return Promise.resolve(json({ appeals: [anchoredHeldByMe(), unheldAppeal()] }))
    })

    function Host({ show }: { show: boolean }) {
      const memory = useSeatMemory('t-1|op-1|walk-second-look')
      return (
        <main className="console">
          <Drafts.Provider value={memory}>
            {show && <Appeals seat={SEAT} now={() => NOW.getTime()} />}
          </Drafts.Provider>
        </main>
      )
    }

    const view = render(<Host show />)
    await waitFor(() => expect(screen.getAllByRole('article')).toHaveLength(2))
    const articles = screen.getAllByRole('article')

    // Type distinct drafts in answer row and take-over row
    fireEvent.change(within(articles[0]).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(articles[0]).getByRole('textbox'), { target: { value: 'Answer draft survives remount.' } })
    fireEvent.change(within(articles[1]).getByRole('textbox'), { target: { value: 'Take-over draft survives remount.' } })

    // Unmount and remount under same seat memory: both drafts come back cleanly separated
    view.rerender(<Host show={false} />)
    view.rerender(<Host show />)
    await waitFor(() => expect(screen.getAllByRole('article')).toHaveLength(2))
    const remounted = screen.getAllByRole('article')
    expect((within(remounted[0]).getByRole('combobox') as HTMLSelectElement).value).toBe('covered')
    expect((within(remounted[0]).getByRole('textbox') as HTMLInputElement).value).toBe('Answer draft survives remount.')
    expect((within(remounted[1]).getByRole('textbox') as HTMLInputElement).value).toBe('Take-over draft survives remount.')

    // Space-hold on take-over button: early release cancels, full HOLD_MS sends once
    const takeOverBtn = within(remounted[1]).getByRole('button', { name: /Hold to take over/ })
    vi.useFakeTimers()
    fireEvent.keyDown(takeOverBtn, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 1) })
    fireEvent.keyUp(takeOverBtn, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(postCount).toBe(0)

    fireEvent.keyDown(takeOverBtn, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(postCount).toBe(1)
    vi.useRealTimers()

    // Remount while pending: take-over stays disarmed, answer row stays armed
    view.rerender(<Host show={false} />)
    view.rerender(<Host show />)
    await waitFor(() => expect(screen.getAllByRole('article')).toHaveLength(2))
    const duringPending = screen.getAllByRole('article')
    expect((within(duringPending[1]).getByRole('button', { name: /Hold to take over/ }) as HTMLButtonElement).disabled).toBe(true)
    expect((within(duringPending[0]).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement).disabled).toBe(false)

    // Settle pending request -> take-over draft empties
    await act(async () => {
      releasePost(json({ appeal_id: APPEAL_3, held_by: SEAT.handle, taken_from: null }))
    })
    await waitFor(() => {
      const reloaded = screen.getAllByRole('article')
      expect((within(reloaded[1]).getByRole('textbox') as HTMLInputElement).value).toBe('')
    })
    // Answer draft untouched
    const reloadedAfter = screen.getAllByRole('article')
    expect((within(reloadedAfter[0]).getByRole('textbox') as HTMLInputElement).value).toBe('Answer draft survives remount.')
  })

  it('disambiguates repeated row controls (issue 1090) and passes axe WCAG 2.2 AA', async () => {
    const appeals = [anchoredHeldByMe(), unanchoredHeldByMe(), unheldAppeal()]
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({ appeals }))
    const { container } = render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const section = await screen.findByRole('region', { name: 'Open appeals' })
    await waitFor(() => expect(section.querySelectorAll('article.esc')).toHaveLength(3))

    // No duplicate IDs anywhere in the panel
    const ids = [...section.querySelectorAll('[id]')].map((el) => el.id)
    expect(new Set(ids).size).toBe(ids.length)

    // Every repeated combobox, textbox, and hold button carries aria-labelledby + aria-describedby naming its own appeal ID
    const articles = [...section.querySelectorAll('article.esc')]
    const names = new Set<string>()
    for (const [idx, appeal] of appeals.entries()) {
      const row = articles[idx] as HTMLElement
      const controls = [...row.querySelectorAll('select, input, button.signhold')]
      expect(controls.length).toBeGreaterThan(0)
      for (const ctrl of controls) {
        const labelledBy = ctrl.getAttribute('aria-labelledby') ?? ''
        const describedBy = ctrl.getAttribute('aria-describedby') ?? ''
        expect(labelledBy).toContain(`appeal-who-${appeal.appeal_id}`)
        expect(describedBy).toContain(`appeal-meta-${appeal.appeal_id}`)
        const resolvedName = labelledBy
          .split(/\s+/)
          .map((id) => document.getElementById(id)?.textContent ?? '')
          .join(' ')
        expect(resolvedName).toContain(appeal.appeal_id)
        expect(resolvedName).not.toContain('Fictional')
        names.add(resolvedName)
      }
    }
    // Every control has a distinct accessible name
    expect(names.size).toBeGreaterThanOrEqual(7)

    // WCAG 2.2 AA axe scan
    const result = await axe.run(container, {
      runOnly: {
        type: 'tag',
        values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'],
      },
      resultTypes: ['violations'],
    })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })

  it('ignores out-of-order GET responses after handleActed so answered appeals cannot resurrect (P1)', async () => {
    const deferredPosts: Array<(r: Response) => void> = []
    const deferredGets: Array<(r: Response) => void> = []
    let getIndex = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') {
        return new Promise<Response>((resolve) => {
          deferredPosts.push(resolve)
        })
      }
      getIndex++
      if (getIndex === 1) {
        return Promise.resolve(json({ appeals: [anchoredHeldByMe(), unanchoredHeldByMe()] }))
      }
      return new Promise<Response>((resolve) => {
        deferredGets.push(resolve)
      })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    await waitFor(() => expect(screen.getAllByRole('article')).toHaveLength(2))
    const articles = screen.getAllByRole('article')

    // Start POST 1 on appeal 1 and POST 2 on appeal 2 concurrently
    fireEvent.change(within(articles[0]).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(articles[0]).getByRole('textbox'), { target: { value: 'First answer.' } })
    fireEvent.click(within(articles[0]).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(within(articles[0]).getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => expect(deferredPosts).toHaveLength(1))

    fireEvent.change(within(articles[1]).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(articles[1]).getByLabelText(/Why this answer/i), { target: { value: 'Second answer.' } })
    fireEvent.click(within(articles[1]).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(within(articles[1]).getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => expect(deferredPosts).toHaveLength(2))

    // POST 1 resolves -> fires GET #2 (stays pending); POST 2 resolves -> fires GET #3 (stays pending)
    await act(async () => {
      deferredPosts[0](json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle }))
    })
    await waitFor(() => expect(deferredGets).toHaveLength(1))

    await act(async () => {
      deferredPosts[1](json({ appeal_id: APPEAL_2, outcome: 'covered', answered_by: SEAT.handle }))
    })
    await waitFor(() => expect(deferredGets).toHaveLength(2))

    // Fast GET #3 resolves FIRST with empty list (both answered)
    await act(async () => {
      deferredGets[1](json({ appeals: [] }))
    })
    expect(await screen.findByText('No open appeals.')).toBeTruthy()

    // Slower GET #2 resolves LATER carrying stale appeal 2 -> MUST BE IGNORED
    await act(async () => {
      deferredGets[0](json({ appeals: [unanchoredHeldByMe()] }))
    })
    expect(screen.queryAllByRole('article')).toHaveLength(0)
    expect(screen.getByText('No open appeals.')).toBeTruthy()
  })

  it('cancels an active hold timer if ready flips false or draft changes mid-hold under shared Drafts.Provider (P1)', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push({ url: String(input), body: JSON.parse(String(init.body)) })
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      return json({ appeals: [anchoredHeldByMe()] })
    })

    // Two sibling mounts sharing one Drafts.Provider: mutating draft in mount B
    // flips mount A's ready to false (or changes its text) mid-hold.
    function SharedHost() {
      const memory = useSeatMemory('t-1|op-1|walk-second-look')
      return (
        <main className="console">
          <Drafts.Provider value={memory}>
            <div data-testid="mount-a"><Appeals seat={SEAT} now={() => NOW.getTime()} /></div>
            <div data-testid="mount-b"><Appeals seat={SEAT} now={() => NOW.getTime()} /></div>
          </Drafts.Provider>
        </main>
      )
    }

    render(<SharedHost />)
    const mountA = screen.getByTestId('mount-a')
    const mountB = screen.getByTestId('mount-b')
    await waitFor(() => {
      expect(within(mountA).queryByRole('article')).toBeTruthy()
      expect(within(mountB).queryByRole('article')).toBeTruthy()
    })

    const selectA = within(mountA).getByRole('combobox')
    const reasonA = within(mountA).getByRole('textbox')
    const holdA = within(mountA).getByRole('button', { name: /Hold to record this answer/ })
    const reasonB = within(mountB).getByRole('textbox')

    // Arm mount A
    fireEvent.change(selectA, { target: { value: 'covered' } })
    fireEvent.change(reasonA, { target: { value: 'Initial draft before clear.' } })
    expect((holdA as HTMLButtonElement).disabled).toBe(false)

    // Case 1: start hold on A, then mount B clears the shared draft mid-hold (ready flips false)
    vi.useFakeTimers()
    fireEvent.pointerDown(holdA)
    await act(async () => { await vi.advanceTimersByTimeAsync(Math.floor(HOLD_MS / 2)) })
    fireEvent.change(reasonB, { target: { value: '' } })
    expect((holdA as HTMLButtonElement).disabled).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(posts).toHaveLength(0)

    // Case 2: re-arm, start hold on A, then mount B mutates the reason text mid-hold
    fireEvent.change(reasonB, { target: { value: 'First text.' } })
    expect((holdA as HTMLButtonElement).disabled).toBe(false)
    fireEvent.pointerDown(holdA)
    await act(async () => { await vi.advanceTimersByTimeAsync(Math.floor(HOLD_MS / 2)) })
    fireEvent.change(reasonB, { target: { value: 'Different text written mid-hold.' } })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(posts).toHaveLength(0)
  })

  it('fails closed to amber read-failure admission when this_seat or emergency is missing/malformed (P2)', async () => {
    const missingSeat = { ...anchoredHeldByMe(), this_seat: undefined }
    const missingEmergency = { ...anchoredHeldByMe(), emergency: undefined }

    for (const badItem of [missingSeat, missingEmergency]) {
      vi.restoreAllMocks()
      vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({ appeals: [badItem] }))
      const { container, unmount } = render(
        <MemoryHost>
          <Appeals seat={SEAT} now={() => NOW.getTime()} />
        </MemoryHost>,
      )
      await waitFor(() => {
        const refusal = container.querySelector('p.escrefused[role="status"]')
        expect(refusal?.textContent).toContain('could not be read')
      })
      expect(container.querySelectorAll('article.esc')).toHaveLength(0)
      expect(container.querySelectorAll('button.signhold')).toHaveLength(0)
      expect(within(container).getByRole('button', { name: /Refresh/i })).toBeTruthy()
      unmount()
    }
  })

  it('does not let a keyboard Space-hold swallow the next short-click confirm step (P2)', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        postCount++
        return json({ detail: 'temporary refusal on first attempt' }, 503)
      }
      return json({ appeals: [unheldAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const article = await screen.findByRole('article')
    const reasonInput = within(article).getByRole('textbox')
    const holdBtn = within(article).getByRole('button', { name: /Hold to take over/ })

    fireEvent.change(reasonInput, { target: { value: 'Covering overnight desk.' } })

    // Complete a keyboard Space-hold that gets refused (503) — no click follows Space
    vi.useFakeTimers()
    fireEvent.keyDown(holdBtn, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.keyUp(holdBtn, { key: ' ' })
    vi.useRealTimers()
    await waitFor(() => expect(postCount).toBe(1))
    await waitFor(() => {
      expect(article.querySelector('p.refused[role="status"]')?.textContent)
        .toBe('temporary refusal on first attempt')
    })

    // Exact same HoldToSign instance stays mounted: immediate short click MUST open confirm step
    expect(holdBtn.isConnected).toBe(true)
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).not.toBeNull()
  })

  it('announces 409 refusal in top status region and refreshes when a colleague already answered the appeal (P0-1)', async () => {
    let open = [anchoredHeldByMe()]
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        open = []
        return json({ detail: 'this appeal is answered already, and an answer is sealed (0112)' }, 409)
      }
      return json({ appeals: open })
    })

    const { container } = render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(article).getByRole('textbox'), { target: { value: 'My stale answer.' } })
    fireEvent.click(within(article).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))

    // Row disappears on refresh, yet the refusal survives in the top status region
    await waitFor(() => expect(screen.queryByRole('article')).toBeNull())
    expect(screen.getByText('No open appeals.')).toBeTruthy()
    const topStatus = container.querySelector('section.holds > p[role="status"]')
    expect(topStatus?.textContent).toBe('this appeal is answered already, and an answer is sealed (0112)')
  })

  it('renders reporter-withheld line, emergency card links + hold-independence notice, and outcome caveats (P0-2)', async () => {
    const bornEmergencyCard = '99999999-0000-4000-8000-000000000999'
    const emergencyWithBorn = unheldAppeal({
      concerns: {
        report_id: 'eeeeeeee-0000-4000-8000-000000000003',
        description: 'Fictional emergency contest: smoke near Hargrove Hall.',
        emergency: { card_id: bornEmergencyCard, report_id: 'eeeeeeee-0000-4000-8000-000000000999' },
      },
    })
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({ appeals: [emergencyWithBorn, anchoredHeldByMe()] }))

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    await waitFor(() => expect(screen.getAllByRole('article')).toHaveLength(2))
    const [emergRow, calmRow] = screen.getAllByRole('article')

    // Explicit reporter-withheld line on every row
    expect(emergRow.textContent).toContain('Reporter identity is withheld on this surface to protect who asked.')
    expect(calmRow.textContent).toContain('Reporter identity is withheld on this surface to protect who asked.')

    // Emergency row links to both card_id and concerns.emergency.card_id with .ghost class and hold-independence notice
    const cardLink = within(emergRow).getByRole('link', { name: `Open card ${CARD_3}` })
    expect(cardLink.classList.contains('ghost')).toBe(true)
    expect(cardLink.getAttribute('href')).toBe(`/console?card=${encodeURIComponent(CARD_3)}`)
    const bornLink = within(emergRow).getByRole('link', { name: `Open emergency card ${bornEmergencyCard}` })
    expect(bornLink.classList.contains('ghost')).toBe(true)
    expect(bornLink.getAttribute('href')).toBe(`/console?card=${encodeURIComponent(bornEmergencyCard)}`)
    expect(emergRow.textContent).toContain('answering this appeal does not release the emergency hold')
    expect(emergRow.textContent).toContain('releasing the hold does not answer her appeal')

    // Calm row has no emergency hold-independence notice
    expect(calmRow.textContent).not.toContain('answering this appeal does not release the emergency hold')

    // Outcome caveats for should_have_been and handling_was_wrong (shown under select AND inside confirm step)
    const select = within(calmRow).getByRole('combobox')
    const reason = within(calmRow).getByRole('textbox')
    const holdBtn = within(calmRow).getByRole('button', { name: /Hold to record this answer/ })
    fireEvent.change(reason, { target: { value: 'Checking caveat text.' } })

    fireEvent.change(select, { target: { value: 'should_have_been' } })
    expect(calmRow.textContent).toContain('This answer sends no correction by itself.')
    fireEvent.click(holdBtn)
    const step1 = screen.getByRole('group', { name: /Confirm:/ })
    expect(step1.textContent).toContain('This answer sends no correction by itself.')
    fireEvent.click(within(step1).getByRole('button', { name: 'Cancel' }))

    fireEvent.change(select, { target: { value: 'handling_was_wrong' } })
    expect(calmRow.textContent).toContain('requires the report to be reopened for correction first')
    fireEvent.click(holdBtn)
    const step2 = screen.getByRole('group', { name: /Confirm:/ })
    expect(step2.textContent).toContain('requires the report to be reopened for correction first')
  })

  it('restores focus in standalone mount after confirm refusal (PROBE-2A) and never steals focus if operator tabbed away (PROBE-2B)', async () => {
    // PROBE-2A: standalone <Appeals /> (no Drafts.Provider) — focus returns to hold button after async setOwn(false)
    let releaseFirst!: (r: Response) => void
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return new Promise<Response>((res) => { releaseFirst = res })
      return Promise.resolve(json({ appeals: [anchoredHeldByMe(), unanchoredHeldByMe()] }))
    })

    render(<Appeals seat={SEAT} now={() => NOW.getTime()} />)
    await waitFor(() => expect(screen.getAllByRole('article')).toHaveLength(2))
    const [row1, row2] = screen.getAllByRole('article')
    fireEvent.change(within(row1).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row1).getByRole('textbox'), { target: { value: 'Standalone confirm test.' } })
    const hold1 = within(row1).getByRole('button', { name: /Hold to record this answer/ })

    fireEvent.click(hold1)
    const step1 = screen.getByRole('group', { name: /Confirm:/ })
    const confirm1 = within(step1).getByRole('button', { name: /Confirm:/ })
    confirm1.focus()
    fireEvent.click(confirm1)
    await act(async () => {
      releaseFirst(json({ detail: { code: 'card_busy', message: 'Card busy right now.' } }, 503))
    })
    await waitFor(() => expect(document.activeElement).toBe(hold1))

    // PROBE-2B: operator moves focus to row 2 while row 1 POST is pending -> row 1 settling MUST NOT steal focus
    let releaseSecond!: (r: Response) => void
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return new Promise<Response>((res) => { releaseSecond = res })
      return Promise.resolve(json({ appeals: [anchoredHeldByMe(), unanchoredHeldByMe()] }))
    })
    fireEvent.click(hold1)
    const step2 = screen.getByRole('group', { name: /Confirm:/ })
    const confirm2 = within(step2).getByRole('button', { name: /Confirm:/ })
    confirm2.focus()
    fireEvent.click(confirm2)

    const select2 = within(row2).getByRole('combobox')
    select2.focus()
    expect(document.activeElement).toBe(select2)

    await act(async () => {
      releaseSecond(json({ detail: { code: 'card_busy', message: 'Card busy again.' } }, 503))
    })
    await waitFor(() => {
      expect(row1.querySelector('p.refused[role="status"]')?.textContent).toBe('Card busy again.')
    })
    expect(document.activeElement).toBe(select2)
  })

  it('closes an open confirm step if draft mutates or becomes invalid under shared Drafts.Provider (PROBE-2C)', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async () => json({ appeals: [anchoredHeldByMe()] }))
    function SharedHost() {
      const memory = useSeatMemory('t-1|op-1|walk-second-look')
      return (
        <main className="console">
          <Drafts.Provider value={memory}>
            <div data-testid="mount-a"><Appeals seat={SEAT} now={() => NOW.getTime()} /></div>
            <div data-testid="mount-b"><Appeals seat={SEAT} now={() => NOW.getTime()} /></div>
          </Drafts.Provider>
        </main>
      )
    }

    render(<SharedHost />)
    const mountA = screen.getByTestId('mount-a')
    const mountB = screen.getByTestId('mount-b')
    await waitFor(() => {
      expect(within(mountA).queryByRole('article')).toBeTruthy()
      expect(within(mountB).queryByRole('article')).toBeTruthy()
    })

    fireEvent.change(within(mountA).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(mountA).getByRole('textbox'), { target: { value: 'Original draft.' } })
    const holdA = within(mountA).getByRole('button', { name: /Hold to record this answer/ })
    fireEvent.click(holdA)
    expect(within(mountA).queryByRole('group', { name: /Confirm:/ })).not.toBeNull()

    // Mutate draft from mount B -> confirm step on mount A MUST close
    fireEvent.change(within(mountB).getByRole('textbox'), { target: { value: 'Changed text.' } })
    await waitFor(() => expect(within(mountA).queryByRole('group', { name: /Confirm:/ })).toBeNull())
  })

  it('ignores non-primary pointer buttons (PROBE-2E) and clears held flag on leave/cancel/blur (PROBE-2D)', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        postCount++
        return json({ detail: { code: 'card_busy', message: 'Busy.' } }, 503)
      }
      return json({ appeals: [unheldAppeal()] })
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const article = await screen.findByRole('article')
    fireEvent.change(within(article).getByRole('textbox'), { target: { value: 'Pointer checks.' } })
    const holdBtn = within(article).getByRole('button', { name: /Hold to take over/ })

    // PROBE-2E: right-click (button: 2) and middle-click (button: 1) start no hold
    vi.useFakeTimers()
    fireEvent.pointerDown(holdBtn, { button: 2 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerDown(holdBtn, { button: 1 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(postCount).toBe(0)

    // PROBE-2D: primary pointer hold completes, pointer leaves without click -> held resets so next short click opens confirm
    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.pointerLeave(holdBtn)
    vi.useRealTimers()
    await waitFor(() => expect(postCount).toBe(1))
    await waitFor(() => expect((holdBtn as HTMLButtonElement).disabled).toBe(false))

    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /Confirm:/ })).not.toBeNull()
  })

  it('clears prior seat listing and status immediately when seat prop changes (PROBE-5) and fails closed on malformed nested concerns (PROBE-6)', async () => {
    // PROBE-5: direct seat prop switch clears prior seat data before new GET resolves
    let resolveSeatB!: (r: Response) => void
    let callNum = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(() => {
      callNum++
      if (callNum === 1) return Promise.resolve(json({ appeals: [anchoredHeldByMe()] }))
      return new Promise<Response>((res) => { resolveSeatB = res })
    })

    const view = render(<Appeals seat={SEAT} now={() => NOW.getTime()} />)
    expect(await screen.findByRole('article')).toBeTruthy()

    // Switch seat directly while seat B's GET is pending -> seat A's appeal MUST disappear immediately
    view.rerender(<Appeals seat={{ handle: 'ops-lead', display_name: 'Ops Lead' }} now={() => NOW.getTime()} />)
    expect(screen.queryByRole('article')).toBeNull()

    await act(async () => {
      resolveSeatB(json({ appeals: [] }))
    })
    expect(await screen.findByText('No open appeals.')).toBeTruthy()
    view.unmount()

    // PROBE-6: malformed nested concerns fail closed to amber admission instead of crashing render
    const badConcerns = [
      { ...anchoredHeldByMe(), concerns: { report_id: 42 } },
      { ...anchoredHeldByMe(), concerns: { description: ['not-a-string'] } },
      { ...anchoredHeldByMe(), concerns: { report_id: REPORT_1, emergency: [] } },
      { ...anchoredHeldByMe(), concerns: { report_id: REPORT_1, emergency: { card_id: 123, report_id: 'r' } } },
      { ...anchoredHeldByMe(), concerns: { uncovered_claim: 'not-an-object' } },
      { ...anchoredHeldByMe(), concerns: { uncovered_claim: { description: { bad: true } } } },
    ]
    for (const bad of badConcerns) {
      vi.restoreAllMocks()
      vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({ appeals: [bad] }))
      const { container, unmount } = render(
        <MemoryHost>
          <Appeals seat={SEAT} now={() => NOW.getTime()} />
        </MemoryHost>,
      )
      await waitFor(() => {
        expect(container.querySelector('p.escrefused[role="status"]')?.textContent)
          .toContain('could not be read')
      })
      expect(container.querySelectorAll('article.esc')).toHaveLength(0)
      unmount()
    }
  })

  it('drops in-flight handleActed GET across SEAT_A -> null -> SEAT_B and never commits a stale frame on direct seat switch', async () => {
    const SEAT_B = { handle: 'ops-lead', display_name: 'Ops Lead' }
    let getCount = 0
    let resolveActedGet!: (r: Response) => void
    let resolveSeatBGet!: (r: Response) => void

    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') {
        return Promise.resolve(json({ appeal_id: APPEAL_1, outcome: 'covered' }))
      }
      getCount++
      if (getCount === 1) return Promise.resolve(json({ appeals: [anchoredHeldByMe()] }))
      if (getCount === 2) return new Promise<Response>((res) => { resolveActedGet = res })
      return new Promise<Response>((res) => { resolveSeatBGet = res })
    })

    const leakedOnSeatB: string[] = []
    function FrameSpy({ seat }: { seat: typeof SEAT | null }) {
      const box = useRef<HTMLDivElement | null>(null)
      useLayoutEffect(() => {
        if (seat?.handle === SEAT_B.handle && box.current?.querySelector('article')) {
          leakedOnSeatB.push(box.current.textContent || '')
        }
      })
      return (
        <div ref={box}>
          <Appeals seat={seat} now={() => NOW.getTime()} />
        </div>
      )
    }

    const view = render(<FrameSpy seat={SEAT} />)
    const article = await screen.findByRole('article')

    // Trigger handleActed() -> launches in-flight GET #2 for SEAT
    fireEvent.change(within(article).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(article).getByRole('textbox'), { target: { value: 'Closing out.' } })
    fireEvent.click(within(article).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(article).getByRole('button', { name: /Confirm: record this answer/ }))
    await waitFor(() => expect(getCount).toBe(2))

    // Direct seat -> null while GET #2 is still in flight
    view.rerender(<FrameSpy seat={null} />)
    expect(screen.queryByRole('article')).toBeNull()

    // Stale GET #2 from SEAT resolves while seat === null -> MUST be ignored
    await act(async () => {
      resolveActedGet(json({ appeals: [anchoredHeldByMe()] }))
    })

    // Switch to SEAT_B while GET #3 is pending -> ZERO frames of SEAT's appeal may commit under SEAT_B
    view.rerender(<FrameSpy seat={SEAT_B} />)
    expect(leakedOnSeatB).toEqual([])
    expect(screen.queryByRole('article')).toBeNull()

    await act(async () => {
      resolveSeatBGet(json({ appeals: [unheldAppeal()] }))
    })
    expect(await screen.findByRole('article')).toBeTruthy()
    expect(screen.getByText(/smoke near Hargrove Hall/)).toBeTruthy()

    // Direct SEAT_B -> SEAT switch with no intermediate null -> ZERO frames of SEAT_B's listing under SEAT
    const leakedOnSeatA: string[] = []
    function DirectSwitchSpy({ seat }: { seat: typeof SEAT | null }) {
      const box = useRef<HTMLDivElement | null>(null)
      useLayoutEffect(() => {
        if (seat?.handle === SEAT.handle && box.current?.textContent?.includes('smoke near Hargrove Hall')) {
          leakedOnSeatA.push(box.current.textContent)
        }
      })
      return (
        <div ref={box}>
          <Appeals seat={seat} now={() => NOW.getTime()} />
        </div>
      )
    }
    view.unmount()

    let switchGet = 0
    vi.restoreAllMocks()
    vi.spyOn(globalThis, 'fetch').mockImplementation(() => {
      switchGet++
      if (switchGet === 1) return Promise.resolve(json({ appeals: [unheldAppeal()] }))
      return new Promise<Response>(() => {})
    })
    const direct = render(<DirectSwitchSpy seat={SEAT_B} />)
    expect(await screen.findByText(/smoke near Hargrove Hall/)).toBeTruthy()
    direct.rerender(<DirectSwitchSpy seat={SEAT} />)
    expect(leakedOnSeatA).toEqual([])
    direct.unmount()
  })

  it('integrates Appeals with SeatMemoryScope across route unmount/remount and isolates Seat A from Seat B on seat switch (PROBE-4)', async () => {
    const WHO_A = {
      operator_id: '00000000-0000-4000-8000-0000000000a1',
      handle: SEAT.handle,
      display_name: SEAT.display_name,
      tenant_id: '00000000-0000-4000-8000-000000000001',
      seat: 'Meridian Ridge University (synthetic) · Walk Second Look',
    }
    const WHO_B = {
      operator_id: '00000000-0000-4000-8000-0000000000b2',
      handle: 'ops-lead',
      display_name: 'Ops Lead',
      tenant_id: '00000000-0000-4000-8000-000000000001',
      seat: 'Meridian Ridge University (synthetic) · Ops Lead',
    }

    let currentWho = WHO_A
    let sessionEnded = false
    let currentAppeals: OpenAppeal[] = [anchoredHeldByMe()]
    const pendingPosts: Array<{ url: string; resolve: (r: Response) => void }> = []

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (url.endsWith('/session/login')) {
        sessionEnded = false
        return Promise.resolve(json(currentWho))
      }
      if (url.endsWith('/session/whoami')) {
        return Promise.resolve(sessionEnded ? json({ detail: 'sign in required' }, 401) : json(currentWho))
      }
      if (init?.method === 'POST') {
        return new Promise<Response>((resolve) => {
          pendingPosts.push({ url, resolve })
        })
      }
      if (url.endsWith('/api/console/appeals')) {
        return Promise.resolve(json({ appeals: currentAppeals }))
      }
      if (url.endsWith('/escalations')) return Promise.resolve(json({ escalations: [] }))
      if (url.endsWith('/quarantine')) return Promise.resolve(json({ quarantined: [] }))
      if (url.endsWith('/dispatch')) return Promise.resolve(json({ pages: [], assignments: [], follow_ups: [] }))
      if (url.endsWith('/record-requests')) return Promise.resolve(json({ detail: 'not a shield seat' }, 403))
      if (url.endsWith('/queue')) {
        return Promise.resolve(json({
          rows: [], total: 0, assist_banner: null,
          backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 },
        }))
      }
      if (url.endsWith('/send-posture')) {
        return Promise.resolve(json({
          sends_open: true, frozen_for_campus: false, thrown_by: null,
          reason: null, at: null, last_beat_at: null, campus_episode: 'ep-1',
        }))
      }
      return Promise.resolve(json({ detail: `unhandled ${url}` }, 404))
    })

    window.history.replaceState({}, '', '/console')
    router.update({ history: createMemoryHistory({ initialEntries: ['/console'] }) })
    const view = render(<RouterProvider router={router} />)

    const appealsSection = async () => screen.findByRole('region', { name: 'Open appeals' })
    const leaveAndReturn = async () => {
      await act(async () => { await router.navigate({ to: '/emergency-help' }) })
      await waitFor(() => expect(view.container.querySelector('main[data-emergency-help]')).toBeTruthy())
      expect(view.container.querySelector('.console')).toBeNull()
      await act(async () => { router.history.back() })
      await waitFor(() => expect(view.container.querySelector('.console')).toBeTruthy())
    }

    // 1. Seat A types draft & selects outcome, leaves /console -> /emergency-help -> Back: draft survives!
    let section = await appealsSection()
    let row = await within(section).findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByRole('textbox'), { target: { value: 'Seat A draft across route unmount.' } })

    await leaveAndReturn()
    section = await appealsSection()
    row = await within(section).findByRole('article')
    expect((within(row).getByRole('combobox') as HTMLSelectElement).value).toBe('covered')
    expect((within(row).getByRole('textbox') as HTMLInputElement).value).toBe('Seat A draft across route unmount.')

    // 2. Seat A submits answer, unmounts -> remounts while pending -> stays disarmed;
    //    when Mount #2's POST settles with 503 refusal, Mount #3 displays the refusal and keeps the draft!
    fireEvent.click(within(row).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => expect(pendingPosts).toHaveLength(1))

    await leaveAndReturn()
    section = await appealsSection()
    row = await within(section).findByRole('article')
    expect((within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement).disabled).toBe(true)

    await act(async () => {
      pendingPosts[0].resolve(json({ detail: { code: 'card_busy', message: 'Card held by another transaction.' } }, 503))
    })
    await waitFor(() => {
      expect(row.querySelector('p.refused[role="status"]')?.textContent).toBe('Card held by another transaction.')
    })
    expect((within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement).disabled).toBe(false)
    expect((within(row).getByRole('textbox') as HTMLInputElement).value).toBe('Seat A draft across route unmount.')

    // Editing clears the seat-memory refusal cleanly
    fireEvent.change(within(row).getByRole('textbox'), { target: { value: 'Seat A updated draft.' } })
    await waitFor(() => expect(row.querySelector('p.refused[role="status"]')).toBeNull())

    // 3. Seat A submits again, unmounts -> remounts while pending -> settles 200 OK:
    //    live Mount #4 refreshes /api/console/appeals, clears row to calm, empties draft, announces status!
    fireEvent.click(within(row).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => expect(pendingPosts).toHaveLength(2))

    await leaveAndReturn()
    section = await appealsSection()
    row = await within(section).findByRole('article')
    expect((within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement).disabled).toBe(true)

    currentAppeals = []
    await act(async () => {
      pendingPosts[1].resolve(json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: WHO_A.handle }))
    })
    await waitFor(() => expect(within(section).queryByText('No open appeals.')).toBeTruthy())
    expect(section.querySelectorAll('article.esc')).toHaveLength(0)
    const topStatus = section.querySelector('section.holds > p[role="status"]')
    expect(topStatus?.textContent).toContain(`Answer recorded for appeal ${APPEAL_1}.`)

    // 4. Seat A leaves a draft + refusal + in-flight POST on APPEAL_1 -> unmounts -> switches to Seat B -> mounts:
    //    NONE of Seat A's outcome selection, typed draft, refusal, listing, or late-settling POST may leak to Seat B!
    currentAppeals = [anchoredHeldByMe({ held_by: WHO_A.handle })]
    await leaveAndReturn()
    section = await appealsSection()
    row = await within(section).findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'should_have_been' } })
    fireEvent.change(within(row).getByRole('textbox'), { target: { value: 'Seat A private words must never leak.' } })
    fireEvent.click(within(row).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => expect(pendingPosts).toHaveLength(3))

    // Unmount console while Seat A's POST #3 is still in flight, then switch active cookie to Seat B
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(view.container.querySelector('main[data-emergency-help]')).toBeTruthy())
    currentWho = WHO_B
    currentAppeals = [
      anchoredHeldByMe({
        held_by: WHO_B.handle,
        concerns: { report_id: REPORT_1, description: 'Seat B fresh view of APPEAL_1.' },
      }),
    ]

    await act(async () => { router.history.back() })
    await waitFor(() => expect(view.container.querySelector('.console .mast .meta')?.textContent).toContain('Ops Lead'))
    section = await appealsSection()
    row = await within(section).findByRole('article')

    // Seat B sees Seat B's listing, empty selection, empty draft, no refusal, and armed/disarmed solely from Seat B
    expect(row.textContent).toContain('Seat B fresh view of APPEAL_1.')
    expect(row.textContent).not.toContain('Aspen west door opener')
    expect((within(row).getByRole('combobox') as HTMLSelectElement).value).toBe('')
    expect((within(row).getByRole('textbox') as HTMLInputElement).value).toBe('')
    expect(row.querySelector('p.refused[role="status"]')).toBeNull()
    expect(section.querySelector('section.holds > p[role="status"]')?.textContent).toBe('')

    // Seat A's stale POST #3 settles late with 401/409 refusal -> MUST NOT poison Seat B's UI or end Seat B's session!
    await act(async () => {
      pendingPosts[2].resolve(json({ detail: 'Seat A stale refusal must be dropped.' }, 401))
    })
    await act(async () => { await Promise.resolve() })
    expect(view.container.querySelector('.console .mast .meta')?.textContent).toContain('Ops Lead')
    expect(row.querySelector('p.refused[role="status"]')).toBeNull()
    expect(section.querySelector('section.holds > p[role="status"]')?.textContent).toBe('')
    expect((within(row).getByRole('textbox') as HTMLInputElement).value).toBe('')

    // 5. Same-seat 401 across unmount -> remount invokes live Mount's seam check (Ruling 213) and keeps Seat B's draft!
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'handling_stands' } })
    fireEvent.change(within(row).getByRole('textbox'), { target: { value: 'Seat B draft before session expiry.' } })
    fireEvent.click(within(row).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => expect(pendingPosts).toHaveLength(4))

    await leaveAndReturn()
    section = await appealsSection()
    row = await within(section).findByRole('article')
    expect((within(row).getByRole('button', { name: /Hold to record this answer/ }) as HTMLButtonElement).disabled).toBe(true)

    sessionEnded = true
    await act(async () => {
      pendingPosts[3].resolve(json({ detail: 'session expired' }, 401))
    })
    await waitFor(() => {
      expect(view.container.querySelector('.signin p.refused[role="alert"]')).toBeTruthy()
    })
    // Seat B signs back in -> Seat B's draft returns cleanly!
    fireEvent.change(view.container.querySelector('#op-handle')!, { target: { value: WHO_B.handle } })
    fireEvent.change(view.container.querySelector('#op-password')!, { target: { value: 'fictional-pass' } })
    fireEvent.submit(view.container.querySelector('.signin form')!)
    section = await appealsSection()
    row = await within(section).findByRole('article')
    expect((within(row).getByRole('combobox') as HTMLSelectElement).value).toBe('handling_stands')
    expect((within(row).getByRole('textbox') as HTMLInputElement).value).toBe('Seat B draft before session expiry.')
    expect(row.querySelector('p.refused[role="status"]')).toBeNull()

    // 6. Transient 401 on AnswerAct while /whoami confirms Seat B (200 OK) clears ONLY the 401 refusal
    //    (verifying tagAuthError / authEpochOf), while a concurrent 503 refusal on TakeOverAct survives unmount/remount!
    currentAppeals = [
      anchoredHeldByMe({ held_by: WHO_B.handle }),
      unheldAppeal(),
    ]
    await leaveAndReturn()
    section = await appealsSection()
    await waitFor(() => expect(within(section).getAllByRole('article')).toHaveLength(2))
    let [ansRow, takeRow] = within(section).getAllByRole('article')

    fireEvent.change(within(takeRow).getByRole('textbox'), { target: { value: 'Take-over draft for Seat B.' } })
    fireEvent.click(within(takeRow).getByRole('button', { name: /Hold to take over/ }))
    fireEvent.click(within(within(takeRow).getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => expect(pendingPosts).toHaveLength(5))

    fireEvent.click(within(ansRow).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(within(ansRow).getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => expect(pendingPosts).toHaveLength(6))

    await leaveAndReturn()
    section = await appealsSection()
    await waitFor(() => expect(within(section).getAllByRole('article')).toHaveLength(2))
    ;[ansRow, takeRow] = within(section).getAllByRole('article')

    // Settle TakeOverAct with 503 (non-401) AND AnswerAct with transient 401 while /whoami stays 200 OK
    await act(async () => {
      pendingPosts[4].resolve(json({ detail: { code: 'card_busy', message: 'Take-over card busy.' } }, 503))
      pendingPosts[5].resolve(json({ detail: 'transient auth hiccup' }, 401))
    })
    await waitFor(() => {
      expect(takeRow.querySelector('p.refused[role="status"]')?.textContent).toBe('Take-over card busy.')
    })
    // Transient 401 refusal is wiped by /whoami 200 OK confirmation; TakeOverAct 503 refusal survives!
    await waitFor(() => {
      expect(ansRow.querySelector('p.refused[role="status"]')).toBeNull()
    })
    expect(takeRow.querySelector('p.refused[role="status"]')?.textContent).toBe('Take-over card busy.')
  })

  it('clears stale sibling refusals across ownership flips and never duplicates role="status" on same-form 403/409 (PROBE-4 R3 / P1-2)', async () => {
    const WHO_A = {
      operator_id: '00000000-0000-4000-8000-0000000000a1',
      handle: SEAT.handle,
      display_name: SEAT.display_name,
      tenant_id: '00000000-0000-4000-8000-000000000001',
      seat: 'Meridian Ridge University (synthetic) · Walk Second Look',
    }
    let currentAppeals: OpenAppeal[] = [anchoredHeldByMe()]
    let nextPost!: () => Response

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (url.endsWith('/session/whoami')) return Promise.resolve(json(WHO_A))
      if (init?.method === 'POST') return Promise.resolve(nextPost())
      if (url.endsWith('/api/console/appeals')) return Promise.resolve(json({ appeals: currentAppeals }))
      if (url.endsWith('/escalations')) return Promise.resolve(json({ escalations: [] }))
      if (url.endsWith('/quarantine')) return Promise.resolve(json({ quarantined: [] }))
      if (url.endsWith('/dispatch')) return Promise.resolve(json({ pages: [], assignments: [], follow_ups: [] }))
      if (url.endsWith('/record-requests')) return Promise.resolve(json({ detail: 'not a shield seat' }, 403))
      if (url.endsWith('/queue')) {
        return Promise.resolve(json({
          rows: [], total: 0, assist_banner: null,
          backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 },
        }))
      }
      if (url.endsWith('/send-posture')) {
        return Promise.resolve(json({
          sends_open: true, frozen_for_campus: false, thrown_by: null,
          reason: null, at: null, last_beat_at: null, campus_episode: 'ep-1',
        }))
      }
      return Promise.resolve(json({ detail: `unhandled ${url}` }, 404))
    })

    window.history.replaceState({}, '', '/console')
    router.update({ history: createMemoryHistory({ initialEntries: ['/console'] }) })
    const view = render(<RouterProvider router={router} />)

    const appealsSection = async () => screen.findByRole('region', { name: 'Open appeals' })
    const leaveAndReturn = async () => {
      await act(async () => { await router.navigate({ to: '/emergency-help' }) })
      await waitFor(() => expect(view.container.querySelector('main[data-emergency-help]')).toBeTruthy())
      await act(async () => { router.history.back() })
      await waitFor(() => expect(view.container.querySelector('.console')).toBeTruthy())
    }

    // 1. Same-form 409 and 403 (form stays mounted): message appears in EXACTLY ONE role="status" element (never duplicated)
    let section = await appealsSection()
    let row = await within(section).findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'handling_was_wrong' } })
    fireEvent.change(within(row).getByRole('textbox'), { target: { value: 'Needs reopening first.' } })

    const stillClosedMsg = 'Recording that handling was wrong requires reopening the report first.'
    nextPost = () => json({ detail: stillClosedMsg }, 409)
    fireEvent.click(within(row).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => {
      row = within(section).getByRole('article')
      expect(row.querySelector('p.refused[role="status"]')?.textContent).toBe(stillClosedMsg)
    })
    const statusWith409 = [...section.querySelectorAll('[role="status"]')]
      .filter((el) => el.textContent?.includes(stillClosedMsg))
    expect(statusWith409).toHaveLength(1)
    expect(section.querySelector('section.holds > p[role="status"]')?.textContent).toBe('')

    const contestedCardMsg = 'Your seat is contested on a named card for this appeal.'
    nextPost = () => json({ detail: { code: 'contested_on_a_named_card', message: contestedCardMsg } }, 403)
    fireEvent.click(within(row).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => {
      row = within(section).getByRole('article')
      expect(row.querySelector('p.refused[role="status"]')?.textContent).toBe(contestedCardMsg)
    })
    const statusWith403 = [...section.querySelectorAll('[role="status"]')]
      .filter((el) => el.textContent?.includes(contestedCardMsg))
    expect(statusWith403).toHaveLength(1)
    expect(section.querySelector('section.holds > p[role="status"]')?.textContent).toBe('')

    // 2. AnswerAct 403 not_yours -> reload flips to TakeOverAct -> TakeOverAct 200 OK -> AnswerAct remounts:
    //    ZERO stale "Another seat holds this appeal." refusal under "held by you"!
    const notYoursMsg = 'Another seat holds this appeal.'
    nextPost = () => {
      currentAppeals = [anchoredHeldByMe({
        held_by: 'ops-lead',
        this_seat: { may_answer: false, may_take_over: true, code: 'not_yours', message: notYoursMsg },
      })]
      return json({ detail: { code: 'not_yours', message: notYoursMsg } }, 403)
    }
    fireEvent.click(within(row).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => {
      row = within(section).getByRole('article')
      expect(within(row).queryByRole('button', { name: /Hold to take over/ })).toBeTruthy()
    })
    // Top status announces why the form switched; row has no stale refusal
    expect(section.querySelector('section.holds > p[role="status"]')?.textContent).toBe(notYoursMsg)
    expect(row.querySelector('p.refused[role="status"]')).toBeNull()

    // Now take over (200 OK) -> AnswerAct remounts under "held by you" with ZERO stale refusal!
    nextPost = () => {
      currentAppeals = [anchoredHeldByMe({ held_by: WHO_A.handle })]
      return json({ appeal_id: APPEAL_1, held_by: WHO_A.handle, taken_from: 'ops-lead' })
    }
    fireEvent.change(within(row).getByRole('textbox'), { target: { value: 'Taking over on shift.' } })
    fireEvent.click(within(row).getByRole('button', { name: /Hold to take over/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => {
      row = within(section).getByRole('article')
      expect(within(row).queryByRole('button', { name: /Hold to record this answer/ })).toBeTruthy()
    })
    expect(section.querySelector('section.holds > p[role="status"]')?.textContent).toBe(`Took over appeal ${APPEAL_1}.`)
    expect(row.querySelector('p.refused[role="status"]')).toBeNull()

    // 3. Symmetric: TakeOverAct 409 already_yours -> AnswerAct mounts -> later another seat takes over ->
    //    TakeOverAct remounts with ZERO stale "You already hold this appeal." refusal!
    currentAppeals = [unheldAppeal({ held_by: 'ops-lead' })]
    await leaveAndReturn()
    section = await appealsSection()
    row = await within(section).findByRole('article')

    const alreadyYoursMsg = 'You already hold this appeal. Nothing was written.'
    nextPost = () => {
      currentAppeals = [unheldAppeal({
        held_by: WHO_A.handle,
        this_seat: { may_answer: true, may_take_over: false, code: null, message: null },
      })]
      return json({ detail: { code: 'already_yours', message: alreadyYoursMsg } }, 409)
    }
    fireEvent.change(within(row).getByRole('textbox'), { target: { value: 'Attempting stale take-over.' } })
    fireEvent.click(within(row).getByRole('button', { name: /Hold to take over/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => {
      row = within(section).getByRole('article')
      expect(within(row).queryByRole('button', { name: /Hold to record this answer/ })).toBeTruthy()
    })
    expect(section.querySelector('section.holds > p[role="status"]')?.textContent).toBe(alreadyYoursMsg)
    expect(row.querySelector('p.refused[role="status"]')).toBeNull()

    // Later another seat takes over (this seat never answered) -> route unmount -> remount shows TakeOverAct cleanly
    currentAppeals = [unheldAppeal({
      held_by: 'ops-lead',
      this_seat: { may_answer: false, may_take_over: true, code: 'not_yours', message: null },
    })]
    await leaveAndReturn()
    section = await appealsSection()
    row = await within(section).findByRole('article')
    expect(within(row).getByRole('button', { name: /Hold to take over/ })).toBeTruthy()
    expect(row.querySelector('p.refused[role="status"]')).toBeNull()
    expect(section.querySelector('section.holds > p[role="status"]')?.textContent).toBe('')
  })

  it('omits "Live emergency hold:" on post-handoff_confirmed rows while keeping .esc.high and card link (P2-4)', async () => {
    const bornCard = '88888888-0000-4000-8000-000000000888'
    const postHandoff = unheldAppeal({
      appeal_id: APPEAL_1,
      card_id: CARD_1,
      overlay: 'handoff_confirmed',
      emergency: true,
      concerns: {
        report_id: REPORT_1,
        description: 'Fictional post-handoff emergency appeal with no live hold.',
      },
    })
    const postHandoffWithBornEmergency = unheldAppeal({
      appeal_id: APPEAL_3,
      card_id: CARD_3,
      overlay: 'handoff_confirmed',
      emergency: true,
      concerns: {
        report_id: 'eeeeeeee-0000-4000-8000-000000000003',
        description: 'Fictional appeal with a separate born emergency card.',
        emergency: { card_id: bornCard, report_id: 'eeeeeeee-0000-4000-8000-000000000888' },
      },
    })
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({ appeals: [postHandoff, postHandoffWithBornEmergency] }))

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    await waitFor(() => expect(screen.getAllByRole('article')).toHaveLength(2))
    const [closedHoldRow, bornHoldRow] = screen.getAllByRole('article')

    // Post-handoff row with no live overlay and no concerns.emergency: keeps .esc.high, kicker, and card link,
    // but MUST NOT claim a "Live emergency hold"
    expect(closedHoldRow.classList.contains('high')).toBe(true)
    expect(closedHoldRow.querySelector('.esckick')?.textContent).toContain('emergency')
    const closedLink = within(closedHoldRow).getByRole('link', { name: `Open card ${CARD_1}` })
    expect(closedLink.classList.contains('ghost')).toBe(true)
    expect(closedLink.getAttribute('href')).toBe(`/console?card=${encodeURIComponent(CARD_1)}`)
    expect(closedHoldRow.textContent).not.toContain('Live emergency hold')
    expect(closedHoldRow.textContent).not.toContain('does not release the emergency hold')

    // Row with concerns.emergency still attached: DOES render the live emergency hold sentence and both links
    expect(bornHoldRow.classList.contains('high')).toBe(true)
    expect(bornHoldRow.textContent).toContain('Live emergency hold:')
    expect(within(bornHoldRow).getByRole('link', { name: `Open card ${CARD_3}` })).toBeTruthy()
    expect(within(bornHoldRow).getByRole('link', { name: `Open emergency card ${bornCard}` })).toBeTruthy()
  })

  it('issue 2830 (a): does not leak appeals:said across unmount/remount under the same seat onto a calm screen', async () => {
    let currentAppeals: OpenAppeal[] = [anchoredHeldByMe()]
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        currentAppeals = []
        return Promise.resolve(json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle }))
      }
      if (url.endsWith('/api/console/appeals')) {
        return Promise.resolve(json({ appeals: currentAppeals }))
      }
      return Promise.resolve(json({ detail: 'not found' }, 404))
    })

    function Harness({ show }: { show: boolean }) {
      return (
        <MemoryHost>
          {show ? <Appeals seat={SEAT} now={() => NOW.getTime()} /> : <p>away</p>}
        </MemoryHost>
      )
    }

    const { rerender, container } = render(<Harness show />)
    const row = await screen.findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByRole('textbox'), { target: { value: 'Verified notice.' } })
    fireEvent.click(within(row).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))

    await waitFor(() => expect(screen.queryByText('No open appeals.')).toBeTruthy())
    expect(container.querySelector('section.holds > p[role="status"]')?.textContent)
      .toContain(`Answer recorded for appeal ${APPEAL_1}.`)

    // Unmount and remount under the same seat -> calm screen MUST NOT leak prior announcement
    rerender(<Harness show={false} />)
    expect(screen.getByText('away')).toBeTruthy()
    rerender(<Harness show />)
    await waitFor(() => expect(screen.queryByText('No open appeals.')).toBeTruthy())
    expect(container.querySelector('section.holds > p[role="status"]')?.textContent).toBe('')
  })

  it('issue 2830 (b) + issue 3363: preserves post-act confirmation across failed follow-up GET with Refresh recovery', async () => {
    let failGet = false
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        failGet = true
        return Promise.resolve(json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle }))
      }
      if (url.endsWith('/api/console/appeals')) {
        if (failGet) return Promise.resolve(json({ detail: 'database unavailable' }, 500))
        return Promise.resolve(json({ appeals: [anchoredHeldByMe()] }))
      }
      return Promise.resolve(json({ detail: 'not found' }, 404))
    })

    const { container } = render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByRole('textbox'), { target: { value: 'Verified notice.' } })
    fireEvent.click(within(row).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))

    await waitFor(() => expect(screen.queryByText('Open appeals could not be read from this seat.')).toBeTruthy())
    expect(container.querySelector('section.holds > p[role="status"]')?.textContent)
      .toContain(`Answer recorded for appeal ${APPEAL_1}.`)
    expect(screen.getByRole('button', { name: /Refresh/i })).toBeTruthy()
  })

  it('issue 2830 (c): isolates sibling onEdit and preserves sequential stale refusals across two rows', async () => {
    const appealA = anchoredHeldByMe({ appeal_id: APPEAL_1 })
    const appealB = anchoredHeldByMe({
      appeal_id: APPEAL_2,
      card_id: CARD_2,
      concerns: { report_id: 'eeeeeeee-0000-4000-8000-000000000002', description: 'Second row appeal.' },
    })
    let currentAppeals: OpenAppeal[] = [appealA, appealB]
    const msgA = 'Appeal A was already answered by a colleague.'
    const msgB = 'Appeal B was already answered by another seat.'
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.includes(APPEAL_1)) {
        currentAppeals = currentAppeals.filter((a) => a.appeal_id !== APPEAL_1)
        return Promise.resolve(json({ detail: msgA }, 409))
      }
      if (init?.method === 'POST' && url.includes(APPEAL_2)) {
        currentAppeals = currentAppeals.filter((a) => a.appeal_id !== APPEAL_2)
        return Promise.resolve(json({ detail: msgB }, 409))
      }
      if (url.endsWith('/api/console/appeals')) {
        return Promise.resolve(json({ appeals: currentAppeals }))
      }
      return Promise.resolve(json({ detail: 'not found' }, 404))
    })

    const { container } = render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    await waitFor(() => expect(screen.getAllByRole('article')).toHaveLength(2))
    const [rowA] = screen.getAllByRole('article')

    // Row A gets 409 and vanishes -> msgA appears in top status
    fireEvent.change(within(rowA).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(rowA).getByRole('textbox'), { target: { value: 'Reason A.' } })
    fireEvent.click(within(rowA).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => expect(screen.getAllByRole('article')).toHaveLength(1))
    expect(container.querySelector('section.holds > p[role="status"]')?.textContent).toContain(msgA)

    // Editing sibling Row B MUST NOT wipe Row A's top-status announcement!
    const remainingRowB = screen.getByRole('article')
    fireEvent.change(within(remainingRowB).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(remainingRowB).getByRole('textbox'), { target: { value: 'Reason B.' } })
    expect(container.querySelector('section.holds > p[role="status"]')?.textContent).toContain(msgA)

    // Row B also gets 409 and vanishes -> BOTH msgA and msgB remain visible without colliding
    fireEvent.click(within(remainingRowB).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => expect(screen.queryByText('No open appeals.')).toBeTruthy())
    const topText = container.querySelector('section.holds > p[role="status"]')?.textContent || ''
    expect(topText).toContain(msgA)
    expect(topText).toContain(msgB)
  })

  it('issue 2830 (d): rejects blank appeal_id/report_id and encodes appeal_id in POST URLs', async () => {
    // 1. Blank appeal_id fails closed
    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(json({
      appeals: [anchoredHeldByMe({ appeal_id: '   ' })],
    }))
    const blankAppealView = render(<Appeals seat={SEAT} now={() => NOW.getTime()} />)
    await waitFor(() => expect(within(blankAppealView.container).queryByText('Open appeals could not be read from this seat.')).toBeTruthy())
    blankAppealView.unmount()

    // 2. Empty string report_id fails closed (must never flip anchored=true)
    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(json({
      appeals: [anchoredHeldByMe({ concerns: { report_id: '', description: 'blank report id' } })],
    }))
    const blankReportView = render(<Appeals seat={SEAT} now={() => NOW.getTime()} />)
    await waitFor(() => expect(within(blankReportView.container).queryByText('Open appeals could not be read from this seat.')).toBeTruthy())
    blankReportView.unmount()

    // 3. Special characters in appeal_id are encodeURIComponent-encoded in BOTH AnswerAct and TakeOverAct URLs
    const trickyA = 'appeal/with?chars#1'
    const trickyB = 'appeal/with?chars#2'
    const postUrls: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        postUrls.push(url)
        return Promise.resolve(json({ detail: 'refused for test' }, 422))
      }
      return Promise.resolve(json({
        appeals: [
          anchoredHeldByMe({ appeal_id: trickyA }),
          unheldAppeal({ appeal_id: trickyB }),
        ],
      }))
    })

    render(<Appeals seat={SEAT} now={() => NOW.getTime()} />)
    await waitFor(() => expect(screen.getAllByRole('article')).toHaveLength(2))
    const [ansRow, takeRow] = screen.getAllByRole('article')

    fireEvent.change(within(ansRow).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(ansRow).getByRole('textbox'), { target: { value: 'Encoded answer.' } })
    fireEvent.click(within(ansRow).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => expect(postUrls).toHaveLength(1))

    fireEvent.change(within(takeRow).getByRole('textbox'), { target: { value: 'Encoded takeover.' } })
    fireEvent.click(within(takeRow).getByRole('button', { name: /Hold to take over/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => expect(postUrls).toHaveLength(2))

    expect(postUrls).toEqual([
      `/api/console/appeals/${encodeURIComponent(trickyA)}/answer`,
      `/api/console/appeals/${encodeURIComponent(trickyB)}/take-over`,
    ])
  })

  it('issue 2831: accepts card_id: null and renders card link conditionally without failing closed', async () => {
    const cardlessEmergency = unheldAppeal({
      appeal_id: APPEAL_1,
      card_id: null,
      overlay: 'none',
      emergency: true,
      concerns: {
        uncovered_claim: {
          description: 'Fictional card-less emergency appeal.',
          where: 'Cadwell Commons',
          when: 'Tonight',
        },
      },
    })
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({ appeals: [cardlessEmergency] }))

    render(<Appeals seat={SEAT} now={() => NOW.getTime()} />)
    const row = await screen.findByRole('article')
    expect(row.textContent).toContain('Fictional card-less emergency appeal.')
    expect(row.textContent).toContain('no card')
    expect(row.textContent).not.toContain('Open card null')
    expect(within(row).queryByRole('link', { name: /Open card/ })).toBeNull()
  })

  it('rejects dot-segment appeal_id values (".", "..") in isAppeal()', async () => {
    for (const badId of ['.', '..', ' . ', ' .. ']) {
      vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(json({
        appeals: [anchoredHeldByMe({ appeal_id: badId })],
      }))
      const view = render(<Appeals seat={SEAT} now={() => NOW.getTime()} />)
      await waitFor(() =>
        expect(within(view.container).queryByText('Open appeals could not be read from this seat.')).toBeTruthy())
      view.unmount()
    }
  })

  it('hydrates unseen 409 settlement that landed while Appeals was unmounted onto Mount 2, then clears on Mount 2 unmount', async () => {
    const staleMsg = 'A colleague answered this appeal while you were away.'
    let currentAppeals: OpenAppeal[] = [anchoredHeldByMe()]
    let resolvePost!: (r: Response) => void
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        return new Promise<Response>((yes) => { resolvePost = yes })
      }
      if (url.endsWith('/api/console/appeals')) {
        return Promise.resolve(json({ appeals: currentAppeals }))
      }
      return Promise.resolve(json({ detail: 'not found' }, 404))
    })

    function Harness({ show }: { show: boolean }) {
      return (
        <MemoryHost>
          {show ? <Appeals seat={SEAT} now={() => NOW.getTime()} /> : <p>away</p>}
        </MemoryHost>
      )
    }

    const { rerender, container } = render(<Harness show />)
    const row = await screen.findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByRole('textbox'), { target: { value: 'In-flight before unmount.' } })
    fireEvent.click(within(row).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => expect(resolvePost).toBeTypeOf('function'))

    // Unmount Mount 1 while POST is still in flight
    rerender(<Harness show={false} />)
    expect(screen.getByText('away')).toBeTruthy()

    // POST settles 409 while Appeals is unmounted; colleague answered so next GET returns []
    currentAppeals = []
    await act(async () => {
      resolvePost(json({ detail: staleMsg }, 409))
      await Promise.resolve()
    })

    // Remount Mount 2 -> MUST display the unseen 409 notice on the calm screen
    rerender(<Harness show />)
    await waitFor(() => expect(screen.queryByText('No open appeals.')).toBeTruthy())
    expect(container.querySelector('section.holds > p[role="status"]')?.textContent).toBe(staleMsg)

    // Unmount Mount 2 (now that Mount 2 has presented the notice) -> Mount 3 starts calm & empty
    rerender(<Harness show={false} />)
    rerender(<Harness show />)
    await waitFor(() => expect(screen.queryByText('No open appeals.')).toBeTruthy())
    expect(container.querySelector('section.holds > p[role="status"]')?.textContent).toBe('')
  })

  it('W3 (issue 2830): clearNoticeFor clears presentedRef so an unseen repeat notice after retry + failed listing hydrates on Mount 2', async () => {
    const staleMsg = 'A colleague already answered this appeal.'
    let postCount = 0
    let getMode: 'row' | 'fail' | 'empty' = 'row'
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        postCount += 1
        if (postCount === 2) getMode = 'fail'
        return Promise.resolve(json({ detail: staleMsg }, 409))
      }
      if (url.endsWith('/api/console/appeals')) {
        if (getMode === 'fail') return Promise.resolve(json({ detail: 'temporary read error' }, 500))
        if (getMode === 'empty') return Promise.resolve(json({ appeals: [] }))
        return Promise.resolve(json({ appeals: [anchoredHeldByMe()] }))
      }
      return Promise.resolve(json({ detail: 'not found' }, 404))
    })

    function Harness({ show }: { show: boolean }) {
      return (
        <MemoryHost>
          {show ? <Appeals seat={SEAT} now={() => NOW.getTime()} /> : <p>away</p>}
        </MemoryHost>
      )
    }

    const { rerender, container } = render(<Harness show />)
    const row = await screen.findByRole('article')

    // Attempt 1: 409 staleMsg with healthy listing -> presentedRef records APPEAL_1 -> entry
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByRole('textbox'), { target: { value: 'First attempt.' } })
    fireEvent.click(within(row).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => expect(within(screen.getByRole('article')).getByText(staleMsg)).toBeTruthy())

    // Edit row -> calls clearNoticeFor(APPEAL_1), which MUST also delete APPEAL_1 from presentedRef
    const rowAfter1 = screen.getByRole('article')
    fireEvent.change(within(rowAfter1).getByRole('textbox'), { target: { value: 'Second attempt after edit.' } })
    await waitFor(() => expect(within(rowAfter1).queryByText(staleMsg)).toBeNull())

    // Attempt 2: repeat 409 with identical staleMsg, followed by GET /api/console/appeals 500
    // -> Mount 1 preserves staleMsg alongside the failed-read notice (issue 3363), AND does not
    // mark it presented against a healthy listing so Mount 2 still hydrates it cleanly
    fireEvent.click(within(rowAfter1).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => expect(screen.queryByText('Open appeals could not be read from this seat.')).toBeTruthy())
    expect(container.querySelector('section.holds > p[role="status"]')?.textContent).toBe(staleMsg)

    // Unmount Mount 1 and remount Mount 2 with healthy empty listing -> unseen repeat notice MUST hydrate!
    getMode = 'empty'
    rerender(<Harness show={false} />)
    expect(screen.getByText('away')).toBeTruthy()
    rerender(<Harness show />)
    await waitFor(() => expect(screen.queryByText('No open appeals.')).toBeTruthy())
    expect(container.querySelector('section.holds > p[role="status"]')?.textContent,
      'W3: clearNoticeFor left stale presentedRef entry and unmount cleanup dropped the unseen repeat notice')
      .toBe(staleMsg)

    // Once Mount 2 has presented the repeat notice, Mount 3 starts calm & empty
    rerender(<Harness show={false} />)
    rerender(<Harness show />)
    await waitFor(() => expect(screen.queryByText('No open appeals.')).toBeTruthy())
    expect(container.querySelector('section.holds > p[role="status"]')?.textContent).toBe('')
  })
})
