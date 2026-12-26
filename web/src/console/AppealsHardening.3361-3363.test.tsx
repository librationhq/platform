// Batch 54U — Issues 3361 and 3363:
// issue 3361: Appeals 404 stale refresh (W6-3 retro-elevation), content_withheld
//        parsing + dignified withholding notice (even when may_take_over=true),
//        and Ruling 140 card-link suppression.
// issue 3363: Gate AppealRow rendering on listing.acted === acted during in-flight
//        re-reads, preserve post-act / stale refusal notices across failed
//        follow-up GET, restore keyboard focus via tabIndex={-1}, and offer
//        a working Refresh button in failed-read state preserving SeatMemoryScope.
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Appeals, type OpenAppeal } from './Appeals'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

const SEAT = { handle: 'ops-lead', display_name: 'Ops Lead' }
const SHIELD_BACKUP = { handle: 'shield-backup', display_name: 'Shield Backup' }
const NOW = new Date('2026-12-16T02:00:00Z')

const APPEAL_1 = '11111111-1111-4111-8111-111111111111'
const APPEAL_2 = '22222222-2222-4222-8222-222222222222'
const CARD_1 = 'aaaaaaaa-1111-4111-8111-111111111111'
const CARD_2 = 'bbbbbbbb-2222-4222-8222-222222222222'
const REPORT_1 = 'cccccccc-1111-4111-8111-111111111111'

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function deferred<T>() {
  let resolve!: (value: T) => void
  let reject!: (err: unknown) => void
  const promise = new Promise<T>((res, rej) => {
    resolve = res
    reject = rej
  })
  return { promise, resolve, reject }
}

function makeAppeal(over: Partial<OpenAppeal> = {}): OpenAppeal {
  return {
    appeal_id: APPEAL_1,
    card_id: CARD_1,
    state: 'routed',
    held_by: SEAT.handle,
    concerns: { report_id: REPORT_1, description: 'Fictional appeal narrative.' },
    opened_at: '2026-12-16T01:30:00Z',
    overlay: 'none',
    emergency: false,
    content_withheld: false,
    this_seat: { may_answer: true, may_take_over: false, code: null, message: null },
    ...over,
  }
}

function MemoryHost({ seatHandle = SEAT.handle, children }: { seatHandle?: string; children: React.ReactNode }) {
  function Inner() {
    const store = useSeatMemory(seatHandle)
    return <Drafts.Provider value={store}>{children}</Drafts.Provider>
  }
  return (
    <SeatMemoryScope>
      <Inner />
    </SeatMemoryScope>
  )
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('issue 3361 — Appeals 404 stale refresh, content_withheld, and Ruling 140 card links', () => {
  it('treats HTTP 404 in AnswerAct as stale, re-reads GET /api/console/appeals, unmounts retro-elevated row, and preserves refusal + focus', async () => {
    let getCount = 0
    let currentAppeals: OpenAppeal[] = [makeAppeal()]
    const hiddenMsg = 'no appeal is readable for that id from this seat'

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.endsWith('/answer')) {
        currentAppeals = []
        return json({ detail: hiddenMsg }, 404)
      }
      if (url.endsWith('/api/console/appeals')) {
        getCount += 1
        return json({ appeals: currentAppeals })
      }
      throw new Error(`unexpected ${init?.method || 'GET'} ${url}`)
    })

    const { container } = render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    expect(getCount).toBe(1)

    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByRole('textbox'), { target: { value: 'Verified record.' } })
    fireEvent.click(within(row).getByRole('button', { name: /Hold to record this answer/ }))
    const confirmBtn = within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ })
    confirmBtn.focus()
    fireEvent.click(confirmBtn)

    await waitFor(() => expect(getCount).toBe(2))
    await waitFor(() => expect(screen.queryByRole('article')).toBeNull())
    expect(screen.getByText('No open appeals.')).toBeTruthy()
    const topStatus = container.querySelector('section.holds > p[role="status"]') as HTMLElement
    expect(topStatus.textContent).toContain(hiddenMsg)
    await waitFor(() => expect(document.activeElement).toBe(topStatus))
    expect(document.activeElement).not.toBe(document.body)
  })

  it('treats HTTP 404 in TakeOverAct as stale, re-reads GET /api/console/appeals, and unmounts retro-elevated row', async () => {
    let getCount = 0
    let currentAppeals: OpenAppeal[] = [
      makeAppeal({
        held_by: 'other-seat',
        this_seat: { may_answer: false, may_take_over: true, code: 'not_yours', message: 'Held by another seat.' },
      }),
    ]
    const hiddenMsg = 'appeal is no longer readable from this seat'

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.endsWith('/take-over')) {
        currentAppeals = []
        return json({ detail: hiddenMsg }, 404)
      }
      if (url.endsWith('/api/console/appeals')) {
        getCount += 1
        return json({ appeals: currentAppeals })
      }
      throw new Error(`unexpected ${init?.method || 'GET'} ${url}`)
    })

    const { container } = render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    expect(getCount).toBe(1)

    fireEvent.change(within(row).getByRole('textbox'), { target: { value: 'Taking over.' } })
    fireEvent.click(within(row).getByRole('button', { name: /Hold to take over/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))

    await waitFor(() => expect(getCount).toBe(2))
    await waitFor(() => expect(screen.queryByRole('article')).toBeNull())
    expect(container.querySelector('section.holds > p[role="status"]')?.textContent).toContain(hiddenMsg)
  })

  it('renders dignified elevated-shield withholding notice when content_withheld=true even if may_take_over=true, and suppresses unreachable /console?card= links', async () => {
    const backupWithheldEmergency = makeAppeal({
      appeal_id: APPEAL_1,
      card_id: CARD_1,
      held_by: 'shield-officer',
      overlay: 'engaged',
      emergency: true,
      content_withheld: true,
      concerns: { report_id: REPORT_1, emergency: { card_id: CARD_2, report_id: REPORT_1 } },
      this_seat: {
        may_answer: false,
        may_take_over: true,
        code: 'not_yours',
        message: 'Another seat holds this appeal.',
      },
    })
    const nonShieldElevated = makeAppeal({
      appeal_id: APPEAL_2,
      card_id: CARD_1,
      held_by: 'shield-officer',
      overlay: 'engaged',
      emergency: true,
      content_withheld: true,
      concerns: { report_id: REPORT_1 },
      this_seat: {
        may_answer: false,
        may_take_over: false,
        code: 'elevated_shield_only',
        message: 'Only an active shield seat may handle this elevated appeal.',
      },
    })
    const shieldNonElevatedEmergency = makeAppeal({
      appeal_id: '33333333-3333-4333-8333-333333333333',
      card_id: CARD_1,
      held_by: 'ops-lead',
      overlay: 'engaged',
      emergency: true,
      content_withheld: false,
      concerns: { report_id: REPORT_1, description: 'Routine emergency appeal.' },
      this_seat: {
        may_answer: false,
        may_take_over: false,
        code: 'shield_seat',
        message: 'A shield seat cannot handle non-elevated appeals.',
      },
    })

    vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      json({ appeals: [backupWithheldEmergency, nonShieldElevated, shieldNonElevatedEmergency] }),
    )

    render(
      <MemoryHost seatHandle={SHIELD_BACKUP.handle}>
        <Appeals seat={SHIELD_BACKUP} now={() => NOW.getTime()} />
      </MemoryHost>,
    )

    const rows = await screen.findAllByRole('article')
    expect(rows).toHaveLength(3)

    // Row 1: shield-backup with content_withheld=true & may_take_over=true
    // MUST display explicit elevated-shield withholding notice AND keep TakeOverAct AND suppress card links!
    expect(rows[0].textContent).toMatch(/withheld.*elevated shield/i)
    expect(within(rows[0]).getByRole('button', { name: /Hold to take over/ })).toBeTruthy()
    expect(within(rows[0]).queryByRole('link', { name: /Open card/i })).toBeNull()
    expect(within(rows[0]).queryByRole('link', { name: /Open emergency card/i })).toBeNull()

    // Row 2: non-shield on elevated appeal -> withholding notice + seat message + NO card links
    expect(rows[1].textContent).toMatch(/withheld.*elevated shield/i)
    expect(rows[1].textContent).toContain('Only an active shield seat may handle this elevated appeal.')
    expect(within(rows[1]).queryByRole('link', { name: /Open card/i })).toBeNull()

    // Row 3: shield seat on non-elevated emergency appeal -> NO card links under Ruling 140
    expect(within(rows[2]).queryByRole('link', { name: /Open card/i })).toBeNull()
  })

  it('fails closed in isAppeal() when content_withheld is non-boolean', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      json({ appeals: [{ ...makeAppeal(), content_withheld: 'yes' }] }),
    )

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    expect(await screen.findByText('Open appeals could not be read from this seat.')).toBeTruthy()
    expect(screen.queryByRole('article')).toBeNull()
  })

  it('suppresses /console?card= links via authoritative card_accessible=false for a holding shield seat (non-shield handle ombuds-chen), and renders links when card_accessible=true even for handle shield-officer (zero handle heuristic)', async () => {
    const holdingShieldElevated = makeAppeal({
      appeal_id: APPEAL_1,
      card_id: CARD_1,
      held_by: 'ombuds-chen',
      overlay: 'engaged',
      emergency: true,
      content_withheld: false,
      card_accessible: false,
      concerns: {
        report_id: REPORT_1,
        description: 'Elevated appeal narrative readable by holding shield seat.',
        emergency: { card_id: CARD_2, report_id: REPORT_1 },
      },
      this_seat: { may_answer: true, may_take_over: false, code: null, message: null },
    })

    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(json({ appeals: [holdingShieldElevated] }))

    const OMBUDS_CHEN = { handle: 'ombuds-chen', display_name: 'Ombuds Chen' }
    const shieldView = render(
      <MemoryHost seatHandle={OMBUDS_CHEN.handle}>
        <Appeals seat={OMBUDS_CHEN} now={() => NOW.getTime()} />
      </MemoryHost>,
    )

    const row = await within(shieldView.container).findByRole('article')
    expect(row.textContent).toContain('Elevated appeal narrative readable by holding shield seat.')
    expect(within(row).getByRole('button', { name: /Hold to record this answer/ })).toBeTruthy()
    expect(within(row).queryByRole('link', { name: /Open card/i })).toBeNull()
    expect(within(row).queryByRole('link', { name: /Open emergency card/i })).toBeNull()
    shieldView.unmount()

    // Positive control: a non-shield seat carrying handle 'shield-officer' with card_accessible=true
    // MUST still receive legitimate emergency card links (proving zero handle-name heuristic).
    const nonShieldWithShieldHandle = makeAppeal({
      appeal_id: APPEAL_2,
      card_id: CARD_1,
      held_by: 'shield-officer',
      overlay: 'engaged',
      emergency: true,
      content_withheld: false,
      card_accessible: true,
      concerns: {
        report_id: REPORT_1,
        description: 'Non-elevated emergency appeal for non-shield seat.',
        emergency: { card_id: CARD_2, report_id: REPORT_1 },
      },
      this_seat: { may_answer: true, may_take_over: false, code: null, message: null },
    })
    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(json({ appeals: [nonShieldWithShieldHandle] }))

    const NON_SHIELD_LABEL = { handle: 'shield-officer', display_name: 'Shield Officer Label' }
    const controlView = render(
      <MemoryHost seatHandle={NON_SHIELD_LABEL.handle}>
        <Appeals seat={NON_SHIELD_LABEL} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const controlRow = await within(controlView.container).findByRole('article')
    expect(within(controlRow).getByRole('link', { name: `Open card ${CARD_1}` })).toBeTruthy()
    expect(within(controlRow).getByRole('link', { name: `Open emergency card ${CARD_2}` })).toBeTruthy()
    controlView.unmount()

    // Malformed non-boolean card_accessible fails closed in isAppeal()
    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(
      json({ appeals: [{ ...makeAppeal(), card_accessible: 'no' }] }),
    )
    const badView = render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    expect(await within(badView.container).findByText('Open appeals could not be read from this seat.')).toBeTruthy()
    expect(within(badView.container).queryByRole('article')).toBeNull()
  })
})

describe('issue 3363 — Appeals in-flight row gating, failed-read notice preservation, focus, and Refresh', () => {
  it('hides stale armed AppealRow while post-act re-read is in flight so shownSaid never renders above a still-armed acted row', async () => {
    const secondGet = deferred<Response>()
    let getCount = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        return Promise.resolve(json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle }))
      }
      if (url.endsWith('/api/console/appeals')) {
        getCount += 1
        if (getCount === 1) return Promise.resolve(json({ appeals: [makeAppeal()] }))
        return secondGet.promise
      }
      throw new Error(`unexpected ${url}`)
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const row = await screen.findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByRole('textbox'), { target: { value: 'Handled.' } })
    fireEvent.click(within(row).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))

    // While GET #2 is in flight (listing.acted !== acted), stale armed AppealRow MUST NOT remain mounted!
    await waitFor(() => expect(getCount).toBe(2))
    expect(screen.queryByRole('article')).toBeNull()

    await act(async () => {
      secondGet.resolve(json({ appeals: [] }))
    })
    expect(await screen.findByText('No open appeals.')).toBeTruthy()
    expect(screen.getByText(`Answer recorded for appeal ${APPEAL_1}.`)).toBeTruthy()
  })

  it('preserves post-act confirmation across failed follow-up GET, restores focus to tabIndex=-1 status, and offers Refresh without losing SeatMemoryScope drafts', async () => {
    const rowA = makeAppeal({ appeal_id: APPEAL_1 })
    const rowB = makeAppeal({
      appeal_id: APPEAL_2,
      card_id: CARD_2,
      concerns: { report_id: 'dddddddd-2222-4222-8222-222222222222', description: 'Second open appeal.' },
    })
    let getCount = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        return json({ appeal_id: APPEAL_1, outcome: 'covered', answered_by: SEAT.handle })
      }
      if (url.endsWith('/api/console/appeals')) {
        getCount += 1
        if (getCount === 1) return json({ appeals: [rowA, rowB] })
        if (getCount === 2) return json({ detail: 'temporary db error' }, 500)
        return json({ appeals: [rowB] })
      }
      throw new Error(`unexpected ${url}`)
    })

    const { container } = render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const [firstRow, secondRow] = await screen.findAllByRole('article')

    // Draft a reason on rowB that must survive failed GET + Refresh recovery!
    fireEvent.change(within(secondRow).getByRole('textbox'), { target: { value: 'Unsent draft for appeal B.' } })

    // Commit answer on rowA -> POST 200, follow-up GET #2 fails 500
    fireEvent.change(within(firstRow).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(firstRow).getByRole('textbox'), { target: { value: 'Answer for appeal A.' } })
    fireEvent.click(within(firstRow).getByRole('button', { name: /Hold to record this answer/ }))
    const confirmBtn = within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ })
    confirmBtn.focus()
    fireEvent.click(confirmBtn)

    // Failed-read state MUST preserve post-act confirmation, NOT drop focus to document.body, AND render Refresh!
    const failedBanner = await screen.findByText('Open appeals could not be read from this seat.')
    expect(failedBanner).toBeTruthy()
    const topStatus = container.querySelector('section.holds > p[role="status"]') as HTMLElement
    expect(topStatus.textContent).toContain(`Answer recorded for appeal ${APPEAL_1}.`)
    await waitFor(() => expect(document.activeElement).not.toBe(document.body))

    const refreshBtn = screen.getByRole('button', { name: /refresh/i })
    refreshBtn.focus()
    fireEvent.click(refreshBtn)

    // After Refresh succeeds: rowB returns WITH its SeatMemoryScope draft intact, and focus is NOT on document.body!
    const recoveredRow = await screen.findByRole('article')
    expect((within(recoveredRow).getByRole('textbox') as HTMLInputElement).value).toBe('Unsent draft for appeal B.')
    await waitFor(() => expect(document.activeElement).not.toBe(document.body))
  })

  it('focuses tabIndex=-1 refusal heading on initial/refresh failed read when no act notice exists', async () => {
    let getCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async () => {
      getCount += 1
      return json({ detail: 'read failed' }, 500)
    })

    render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const failedBanner = await screen.findByText('Open appeals could not be read from this seat.')
    expect(failedBanner.getAttribute('tabindex')).toBe('-1')

    const refreshBtn = screen.getByRole('button', { name: /refresh/i })
    refreshBtn.focus()
    fireEvent.click(refreshBtn)

    await waitFor(() => expect(getCount).toBe(2))
    const failedAfterRefresh = await screen.findByText('Open appeals could not be read from this seat.')
    await waitFor(() => expect(document.activeElement).toBe(failedAfterRefresh))
    expect(document.activeElement).not.toBe(document.body)
  })

  it('does not resurface a previously suppressed sibling stale refusal onto a later failed GET, and targets row refusal focus by appeal_id', async () => {
    const rowA = makeAppeal({ appeal_id: APPEAL_1, card_id: CARD_1 })
    const rowB = makeAppeal({
      appeal_id: APPEAL_2,
      card_id: CARD_2,
      concerns: { report_id: 'dddddddd-2222-4222-8222-222222222222', description: 'Second row appeal.' },
    })
    let failNextGet = false
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.includes(APPEAL_1)) {
        return json({ detail: 'Row A same-form conflict.' }, 409)
      }
      if (init?.method === 'POST' && url.includes(APPEAL_2)) {
        if (url.endsWith('/answer') && !failNextGet) {
          return json({ detail: 'Row B same-form conflict.' }, 409)
        }
        return json({ appeal_id: APPEAL_2, outcome: 'covered', answered_by: SEAT.handle })
      }
      if (url.endsWith('/api/console/appeals')) {
        if (failNextGet) return json({ detail: 'db down' }, 500)
        return json({ appeals: [rowA, rowB] })
      }
      throw new Error(`unexpected ${url}`)
    })

    const { container } = render(
      <MemoryHost>
        <Appeals seat={SEAT} now={() => NOW.getTime()} />
      </MemoryHost>,
    )
    const [first] = await screen.findAllByRole('article')

    // 1. Row A gets same-form 409 -> rendered inline inside Row A, suppressed from top status
    fireEvent.change(within(first).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(first).getByRole('textbox'), { target: { value: 'Reason A' } })
    fireEvent.click(within(first).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => expect(screen.getByText('Row A same-form conflict.')).toBeTruthy())
    expect(container.querySelector('section.holds > p[role="status"]')?.textContent).toBe('')

    // 2. Row B gets same-form 409 -> focus MUST land on Row B's .refused (NOT Row A's .refused!)
    const rowsAfterA = await screen.findAllByRole('article')
    fireEvent.change(within(rowsAfterA[1]).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(rowsAfterA[1]).getByRole('textbox'), { target: { value: 'Reason B' } })
    fireEvent.click(within(rowsAfterA[1]).getByRole('button', { name: /Hold to record this answer/ }))
    const bConfirm = within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ })
    bConfirm.focus()
    fireEvent.click(bConfirm)
    const rowBRefused = await screen.findByText('Row B same-form conflict.')
    await waitFor(() => expect(document.activeElement).toBe(rowBRefused))

    // 3. Now Row B succeeds (200) and follow-up GET fails (500):
    //    top status MUST show Row B's confirmation and MUST NOT resurface Row A's old suppressed stale refusal!
    failNextGet = true
    const rowsAfterB = await screen.findAllByRole('article')
    fireEvent.click(within(rowsAfterB[1]).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group', { name: /Confirm:/ })).getByRole('button', { name: /Confirm:/ }))
    expect(await screen.findByText('Open appeals could not be read from this seat.')).toBeTruthy()
    const topText = container.querySelector('section.holds > p[role="status"]')?.textContent || ''
    expect(topText).toContain(`Answer recorded for appeal ${APPEAL_2}.`)
    expect(topText).not.toContain('Row A same-form conflict.')
  })
})
