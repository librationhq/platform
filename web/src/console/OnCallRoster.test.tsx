// Wave N (issue 3748 Group 2) — Quiet Cockpit PG-1 On-Call Roster & Live
// Manual-Required Controls witness (zero-DB, fail-first -> green).
//
// Fictional data only (`555-01xx`, `example.edu`). Clock is fixed via
// `now` prop or Vitest fake timers (never wall clock). No colour literals
// outside console-tokens.css; no hardcoded setTimeout waits.
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { createHoldToSignStore, type HoldToSignStore } from './holdToSign'
import {
  HOLD_MS,
  OnCallRoster,
  SHIFT_TOLERANCE_PX,
  type ManualRequiredListing,
  type OnCallRosterData,
} from './OnCallRoster'
import { Drafts, SeatMemoryScope, SessionEnds, useSeatMemory } from './session'

const FIXED_NOW = () => Date.parse('2026-12-20T18:00:00.000Z')

const SEAT_A = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const SEAT_B = { handle: 'ops-lead', display_name: 'Ops Lead' }

const PAGE_1 = '11111111-0000-4000-8000-000000000101'
const PAGE_2 = '22222222-0000-4000-8000-000000000202'

const PROMPT_TEXT =
  "These pages remain unacknowledged. Use your campus's manual path from its runbook now, "
  + 'then record what happened: attempted, reached or unreachable.'

const CONFIGURED_ROSTER: OnCallRosterData = {
  revision: 3,
  primary: { seat_ref: 'oncall-primary', endpoint_tail: '42' },
  backup: { seat_ref: 'oncall-backup', endpoint_tail: '43' },
}

const PRIMARY_ONLY_ROSTER: OnCallRosterData = {
  revision: 1,
  primary: { seat_ref: 'oncall-primary', endpoint_tail: '42' },
  backup: null,
}

const UNCONFIGURED_ROSTER: OnCallRosterData = {
  revision: null,
  primary: null,
  backup: null,
}

const EMPTY_MANUAL: ManualRequiredListing = {
  pages: [],
  prompt: PROMPT_TEXT,
}

const TWO_MANUAL_PAGES: ManualRequiredListing = {
  pages: [
    {
      page_id: PAGE_1,
      subject_kind: 'emergency_handoff',
      escalated_at: '2026-12-20T17:15:00.000Z',
      manual_required_at: '2026-12-20T17:45:00.000Z',
      cascade: 'backup',
    },
    {
      page_id: PAGE_2,
      subject_kind: 'escalation_task',
      escalated_at: '2026-12-20T17:30:00.000Z',
      manual_required_at: '2026-12-20T17:50:00.000Z',
      cascade: 'none_configured',
    },
  ],
  prompt: PROMPT_TEXT,
}

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function deferred() {
  let resolve!: (r: Response) => void
  let reject!: (err: unknown) => void
  const promise = new Promise<Response>((yes, no) => {
    resolve = yes
    reject = no
  })
  return { promise, resolve, reject }
}

function WithMemory({
  seatKey,
  onSessionEnd = () => {},
  children,
}: {
  seatKey: string | null
  onSessionEnd?: () => void
  children: React.ReactNode
}) {
  const store = useSeatMemory(seatKey)
  return (
    <SessionEnds.Provider value={onSessionEnd}>
      <Drafts.Provider value={store}>
        <main className="console">{children}</main>
      </Drafts.Provider>
    </SessionEnds.Provider>
  )
}

function renderPanel({
  seat = SEAT_A,
  seatKey = 'campus-a|op-1|dean-rivera',
  onSessionEnd = () => {},
}: {
  seat?: { handle: string; display_name?: string } | null
  seatKey?: string | null
  onSessionEnd?: () => void
} = {}) {
  return render(
    <SeatMemoryScope>
      <WithMemory seatKey={seatKey} onSessionEnd={onSessionEnd}>
        <OnCallRoster seat={seat} now={FIXED_NOW} />
      </WithMemory>
    </SeatMemoryScope>,
  )
}

function mockStandardReads({
  roster = CONFIGURED_ROSTER as OnCallRosterData | Response,
  manual = EMPTY_MANUAL as ManualRequiredListing | Response,
  onWrite,
}: {
  roster?: OnCallRosterData | Response | (() => Promise<Response>)
  manual?: ManualRequiredListing | Response | (() => Promise<Response>)
  onWrite?: (url: string, init: RequestInit) => Promise<Response>
} = {}) {
  return vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
    const url = String(input)
    const method = (init?.method || 'GET').toUpperCase()
    if (method !== 'GET' && onWrite) {
      return onWrite(url, init || {})
    }
    if (url === '/api/console/oncall/roster') {
      if (typeof roster === 'function') return roster()
      return Promise.resolve(roster instanceof Response ? roster : json(roster))
    }
    if (url === '/api/console/pages/manual-required') {
      if (typeof manual === 'function') return manual()
      return Promise.resolve(manual instanceof Response ? manual : json(manual))
    }
    return Promise.resolve(json({ detail: `unexpected ${method} ${url}` }, 404))
  })
}

async function openRosterForm() {
  const toggle = await screen.findByRole('button', { name: /(?:set|update) on-call roster/i })
  fireEvent.click(toggle)
}

function fillValidRoster({
  primaryRef = 'oncall-night',
  primaryEndpoint = '+12015550142',
  backupRef = '',
  backupEndpoint = '',
} = {}) {
  fireEvent.change(screen.getByLabelText(/primary seat ref/i), { target: { value: primaryRef } })
  fireEvent.change(screen.getByLabelText(/primary sms endpoint/i), { target: { value: primaryEndpoint } })
  if (backupRef !== '') {
    fireEvent.change(screen.getByLabelText(/backup seat ref/i), { target: { value: backupRef } })
  }
  if (backupEndpoint !== '') {
    fireEvent.change(screen.getByLabelText(/backup sms endpoint/i), { target: { value: backupEndpoint } })
  }
}

afterEach(() => {
  vi.useRealTimers()
  cleanup()
  vi.restoreAllMocks()
})

describe('OnCallRoster — GET /api/console/oncall/roster (read, unconfigured, failure, 403)', () => {
  it('renders revision, primary and backup seat refs with endpoint tails only, and single F5 DRAFT mark', async () => {
    mockStandardReads({ roster: CONFIGURED_ROSTER, manual: EMPTY_MANUAL })
    const { container } = renderPanel()

    await screen.findByText(/revision 3/i)
    expect(screen.getByText('oncall-primary')).toBeTruthy()
    expect(screen.getAllByText(/ending in/i)).toHaveLength(2)
    expect(screen.getByText('42')).toBeTruthy()
    expect(screen.getByText('oncall-backup')).toBeTruthy()
    expect(screen.getByText('43')).toBeTruthy()
    expect(screen.getAllByText('DRAFT, not locked')).toHaveLength(1)
    expect(container.querySelector('[style]')).toBeNull()
  })

  it('distinguishes primary-only roster from unconfigured roster cleanly', async () => {
    mockStandardReads({ roster: PRIMARY_ONLY_ROSTER, manual: EMPTY_MANUAL })
    renderPanel()

    await screen.findByText(/revision 1/i)
    expect(screen.getByText('oncall-primary')).toBeTruthy()
    expect(screen.getByText(/no backup seat configured/i)).toBeTruthy()
    expect(screen.getByRole('button', { name: /update on-call roster/i })).toBeTruthy()
  })

  it('renders unconfigured state cleanly for 200 {revision: null, primary: null, backup: null}', async () => {
    mockStandardReads({ roster: UNCONFIGURED_ROSTER, manual: EMPTY_MANUAL })
    renderPanel()

    await screen.findByText(/no on-call roster is set/i)
    expect(screen.getByRole('button', { name: /set on-call roster/i })).toBeTruthy()
    expect(screen.queryByText(/could not be read/i)).toBeNull()
  })

  it('DON\'T 6: shows amber .escrefused + Refresh on 500, 404, malformed JSON, or network error — never unconfigured calm', async () => {
    let attempt = 0
    mockStandardReads({
      roster: () => {
        attempt += 1
        if (attempt === 1) return Promise.resolve(json({ detail: 'db offline' }, 500))
        if (attempt === 2) return Promise.resolve(json({ detail: 'not found' }, 404))
        if (attempt === 3) return Promise.resolve(json({ revision: 2, primary: null, backup: null }, 200))
        if (attempt === 4) return Promise.reject(new Error(''))
        return Promise.resolve(json(CONFIGURED_ROSTER))
      },
      manual: EMPTY_MANUAL,
    })

    const { container } = renderPanel()

    // 1. 500
    await waitFor(() => {
      expect(container.querySelector('.escrefused')).toBeTruthy()
    })
    expect(screen.queryByText(/no on-call roster is set/i)).toBeNull()
    expect(screen.queryByRole('button', { name: /(?:set|update) on-call roster/i })).toBeNull()

    // 2. 404 -> still failed (never misreported as unconfigured!)
    fireEvent.click(screen.getByRole('button', { name: /refresh on-call roster/i }))
    await waitFor(() => expect(attempt).toBe(2))
    await waitFor(() => expect(container.querySelector('.escrefused')).toBeTruthy())
    expect(screen.queryByText(/no on-call roster is set/i)).toBeNull()

    // 3. Malformed 200 JSON (revision without primary) -> failed closed
    fireEvent.click(screen.getByRole('button', { name: /refresh on-call roster/i }))
    await waitFor(() => expect(attempt).toBe(3))
    await waitFor(() => expect(container.querySelector('.escrefused')).toBeTruthy())

    // 4. Network rejection with empty message -> failed closed
    fireEvent.click(screen.getByRole('button', { name: /refresh on-call roster/i }))
    await waitFor(() => expect(attempt).toBe(4))
    await waitFor(() => expect(container.querySelector('.escrefused')).toBeTruthy())

    // 5. Recovery on Refresh -> configured roster appears
    fireEvent.click(screen.getByRole('button', { name: /refresh on-call roster/i }))
    await screen.findByText(/revision 3/i)
    expect(screen.getByText('oncall-primary')).toBeTruthy()
  })

  it('degrades cleanly on 403 (non-campus/shield seat): surfaces restriction and offers no update form', async () => {
    mockStandardReads({
      roster: json({ detail: 'this seat does not belong to this campus' }, 403),
      manual: json({ detail: 'this seat does not belong to this campus' }, 403),
    })

    renderPanel()

    await waitFor(() => {
      expect(screen.getAllByText(/this seat does not belong to this campus/i).length).toBeGreaterThanOrEqual(1)
    })
    expect(screen.queryByRole('button', { name: /(?:set|update) on-call roster/i })).toBeNull()
    expect(screen.queryByText(/no on-call roster is set/i)).toBeNull()
    expect(screen.queryByText(/no pages are waiting/i)).toBeNull()
  })

  it('notifies SessionEnds on 401 from either GET read and never shows calm state', async () => {
    const ended = vi.fn()
    mockStandardReads({
      roster: json({ detail: 'no session' }, 401),
      manual: EMPTY_MANUAL,
    })

    const { container } = renderPanel({ onSessionEnd: ended })
    await waitFor(() => expect(ended).toHaveBeenCalledTimes(1))
    await waitFor(() => expect(container.querySelector('.escrefused')).toBeTruthy())
    expect(screen.queryByText(/no on-call roster is set/i)).toBeNull()
  })
})

describe('OnCallRoster — PUT /api/console/oncall/roster (validation, HoldToSign, refusals, drafts)', () => {
  it('enforces all-or-none backup validation, distinct backup ref, seat-ref rules, and dialable fictional phone format', async () => {
    mockStandardReads({ roster: UNCONFIGURED_ROSTER, manual: EMPTY_MANUAL })
    renderPanel()
    await openRosterForm()

    const holdBtn = screen.getByRole('button', { name: /hold to save on-call roster/i }) as HTMLButtonElement
    expect(holdBtn.disabled).toBe(true)

    // Primary only valid -> armed
    fillValidRoster({ primaryRef: 'oncall-night', primaryEndpoint: '+12015550142' })
    expect(holdBtn.disabled).toBe(false)

    // Email as seat ref -> disarmed + aria-invalid
    const primaryRefInput = screen.getByLabelText(/primary seat ref/i)
    fireEvent.change(primaryRefInput, { target: { value: 'ops@example.edu' } })
    expect(holdBtn.disabled).toBe(true)
    expect(primaryRefInput.getAttribute('aria-invalid')).toBe('true')

    // >4 digits in seat ref -> disarmed
    fireEvent.change(primaryRefInput, { target: { value: 'seat-12345' } })
    expect(holdBtn.disabled).toBe(true)

    // Dialling URI in seat ref -> disarmed
    fireEvent.change(primaryRefInput, { target: { value: 'tel:555-0142' } })
    expect(holdBtn.disabled).toBe(true)

    // Restore valid primary ref
    fireEvent.change(primaryRefInput, { target: { value: 'oncall-night' } })
    expect(holdBtn.disabled).toBe(false)

    // Invalid NANP area code (000) -> disarmed
    const primaryEpInput = screen.getByLabelText(/primary sms endpoint/i)
    fireEvent.change(primaryEpInput, { target: { value: '+10005550142' } })
    expect(holdBtn.disabled).toBe(true)
    expect(primaryEpInput.getAttribute('aria-invalid')).toBe('true')

    // Email as SMS endpoint -> disarmed
    fireEvent.change(primaryEpInput, { target: { value: 'ops@example.edu' } })
    expect(holdBtn.disabled).toBe(true)

    // Non-dialable fictional phone (missing +1 / area code) -> disarmed
    fireEvent.change(primaryEpInput, { target: { value: '555-0142' } })
    expect(holdBtn.disabled).toBe(true)

    // Restore valid dialable fictional endpoint
    fireEvent.change(primaryEpInput, { target: { value: '+12015550142' } })
    expect(holdBtn.disabled).toBe(false)

    // Backup ref WITHOUT backup endpoint -> disarmed (all-or-none)
    const backupRefInput = screen.getByLabelText(/backup seat ref/i)
    const backupEpInput = screen.getByLabelText(/backup sms endpoint/i)
    fireEvent.change(backupRefInput, { target: { value: 'oncall-backup' } })
    expect(holdBtn.disabled).toBe(true)
    expect(backupEpInput.getAttribute('aria-invalid')).toBe('true')

    // Backup endpoint WITHOUT backup ref -> disarmed (all-or-none)
    fireEvent.change(backupRefInput, { target: { value: '' } })
    fireEvent.change(backupEpInput, { target: { value: '+12015550143' } })
    expect(holdBtn.disabled).toBe(true)
    expect(backupRefInput.getAttribute('aria-invalid')).toBe('true')

    // Backup ref SAME as primary ref -> disarmed
    fireEvent.change(backupRefInput, { target: { value: 'oncall-night' } })
    expect(holdBtn.disabled).toBe(true)

    // Distinct valid backup ref + valid dialable fictional backup endpoint -> armed
    fireEvent.change(backupRefInput, { target: { value: 'oncall-backup' } })
    expect(holdBtn.disabled).toBe(false)
  })

  it('sends exact PUT /api/console/oncall/roster payload (primary+backup and primary-only), updates readout, empties drafts, and focuses top status', async () => {
    const writes: Array<{ url: string; method: string; body: unknown }> = []
    let currentRoster: OnCallRosterData = UNCONFIGURED_ROSTER
    mockStandardReads({
      roster: () => Promise.resolve(json(currentRoster)),
      manual: EMPTY_MANUAL,
      onWrite: async (url, init) => {
        const parsed = JSON.parse(String(init.body))
        writes.push({ url, method: String(init.method), body: parsed })
        currentRoster = {
          revision: 1,
          primary: { seat_ref: parsed.primary_ref, endpoint_tail: parsed.primary_endpoint.slice(-2) },
          backup: parsed.backup_ref
            ? { seat_ref: parsed.backup_ref, endpoint_tail: parsed.backup_endpoint.slice(-2) }
            : null,
        }
        return json(currentRoster, 200)
      },
    })

    renderPanel()
    await openRosterForm()
    vi.useFakeTimers()

    fillValidRoster({
      primaryRef: 'oncall-night',
      primaryEndpoint: '+12015550142',
      backupRef: 'oncall-backup',
      backupEndpoint: '+12015550143',
    })

    const holdBtn = screen.getByRole('button', { name: /hold to save on-call roster/i })
    // Early release before HOLD_MS commits nothing
    fireEvent.pointerDown(holdBtn, { button: 0 })
    act(() => { vi.advanceTimersByTime(HOLD_MS - 100) })
    fireEvent.pointerUp(holdBtn)
    expect(writes).toHaveLength(0)

    // Full 900ms hold commits once
    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
    })

    expect(writes).toEqual([
      {
        url: '/api/console/oncall/roster',
        method: 'PUT',
        body: {
          primary_ref: 'oncall-night',
          primary_endpoint: '+12015550142',
          backup_ref: 'oncall-backup',
          backup_endpoint: '+12015550143',
        },
      },
    ])

    // Top status announced & focused, new revision shown
    const status = screen.getAllByRole('status')[0]
    expect(status.textContent).toMatch(/revision 1/i)
    expect(document.activeElement).toBe(status)
    expect(screen.getByText('oncall-night')).toBeTruthy()
    expect(screen.getByText('42')).toBeTruthy()
    expect(screen.getByText('oncall-backup')).toBeTruthy()
    expect(screen.getByText('43')).toBeTruthy()

    // Reopening form shows all drafts emptied by useAct
    fireEvent.click(screen.getByRole('button', { name: /update on-call roster/i }))
    expect((screen.getByLabelText(/primary seat ref/i) as HTMLInputElement).value).toBe('')
    expect((screen.getByLabelText(/primary sms endpoint/i) as HTMLInputElement).value).toBe('')
    expect((screen.getByLabelText(/backup seat ref/i) as HTMLInputElement).value).toBe('')
    expect((screen.getByLabelText(/backup sms endpoint/i) as HTMLInputElement).value).toBe('')

    // Primary-only PUT omits backup_ref and backup_endpoint keys
    fillValidRoster({ primaryRef: 'oncall-day', primaryEndpoint: '+14155550188' })
    const holdBtn2 = screen.getByRole('button', { name: /hold to save on-call roster/i })
    fireEvent.pointerDown(holdBtn2, { button: 0 })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(writes[1].body).toEqual({
      primary_ref: 'oncall-day',
      primary_endpoint: '+14155550188',
    })
  })

  it('hardened HoldToSign: contextmenu, modifier keys, issue 3095 draft-change cancel, mid-flight lock, 450ms compat-click drain & post-409 fresh tap', async () => {
    const writes: Array<ReturnType<typeof deferred>> = []
    mockStandardReads({
      roster: UNCONFIGURED_ROSTER,
      manual: EMPTY_MANUAL,
      onWrite: () => {
        const d = deferred()
        writes.push(d)
        return d.promise
      },
    })

    const { container } = renderPanel()
    await openRosterForm()
    vi.useFakeTimers()

    fillValidRoster({ primaryRef: 'oncall-night', primaryEndpoint: '+12015550142' })
    const holdBtn = screen.getByRole('button', { name: /hold to save on-call roster/i })

    // 1. Modifier keys + non-primary button never start hold or open confirmstep
    fireEvent.pointerDown(holdBtn, { button: 2 })
    fireEvent.pointerDown(holdBtn, { button: 0, ctrlKey: true })
    fireEvent.keyDown(holdBtn, { key: 'Enter', ctrlKey: true })
    fireEvent.keyDown(holdBtn, { key: 'Enter', shiftKey: true })
    fireEvent.keyDown(holdBtn, { key: ' ', metaKey: true })
    fireEvent.keyDown(holdBtn, { key: ' ', altKey: true })
    act(() => { vi.advanceTimersByTime(HOLD_MS + 100) })
    expect(writes).toHaveLength(0)
    expect(container.querySelector('.confirmstep')).toBeNull()

    // 2. On-button contextmenu prevents default, aborts pointer hold, and suppresses trailing compat click
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, isPrimary: true })
    act(() => { vi.advanceTimersByTime(400) })
    fireEvent.contextMenu(holdBtn)
    expect(holdBtn.className).not.toContain('holding')
    fireEvent.click(holdBtn) // trailing compat click while pointer still held / suppressed
    expect(container.querySelector('.confirmstep')).toBeNull()
    fireEvent.pointerUp(holdBtn, { pointerId: 1, isPrimary: true })
    act(() => { vi.advanceTimersByTime(HOLD_MS) })
    expect(writes).toHaveLength(0)

    // 3. issue 3095 draft-change cancels open confirmstep
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.change(screen.getByLabelText(/primary seat ref/i), { target: { value: 'oncall-day' } })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // 4. Separate sending from ready: confirmstep stays mounted while in flight,
    //    Cancel/Escape/blur blocked mid-flight, and 409 returns focus to hold button
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step = container.querySelector('.confirmstep') as HTMLElement
    expect(step).toBeTruthy()
    const confirmBtn = within(step).getByRole('button', { name: /confirm: save on-call roster/i }) as HTMLButtonElement
    const cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement

    fireEvent.click(confirmBtn)
    expect(writes).toHaveLength(1)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    expect(confirmBtn.disabled).toBe(true)
    expect(cancelBtn.disabled).toBe(true)
    // Escape / blur / Cancel while sending cannot close confirmstep
    fireEvent.keyDown(step, { key: 'Escape' })
    fireEvent.blur(step, { relatedTarget: null })
    fireEvent.click(cancelBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()

    // Resolve 409 ROSTER_FICTIONAL_ONLY -> confirmstep closes, refusal shown, focus returns to holdBtn
    await act(async () => {
      writes[0].resolve(
        json(
          {
            detail: {
              code: 'ROSTER_FICTIONAL_ONLY',
              message: 'Pager contacts can be set only on a fictional campus in this phase.',
            },
          },
          409,
        ),
      )
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(container.querySelector('.confirmstep')).toBeNull()
    expect(screen.getByText(/fictional campus in this phase/i)).toBeTruthy()
    expect(document.activeElement).toBe(holdBtn)

    // 5. Pointer hold commit -> fast 409 -> trailing compat click within 450ms suppressed;
    //    then fresh pointerDown+pointerUp+click immediately opens confirmstep!
    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(writes).toHaveLength(2)
    await act(async () => {
      writes[1].resolve(
        json(
          {
            detail: {
              code: 'ROSTER_ENDPOINT_NOT_DIALABLE',
              message: 'A pager number must be in the dialable fictional form.',
            },
          },
          422,
        ),
      )
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(screen.getByText(/dialable fictional form/i)).toBeTruthy()

    // Trailing compat click 50ms after pointer hold commit MUST NOT open confirmstep
    act(() => { vi.advanceTimersByTime(50) })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Fresh tap (pointerDown -> pointerUp -> click) IMMEDIATELY after 422 IS NOT swallowed!
    fireEvent.pointerDown(holdBtn, { button: 0 })
    fireEvent.pointerUp(holdBtn)
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()

    // Dismiss confirmstep, run another touch pointer hold commit -> 422 -> lift finger, then wait >= 450ms:
    // even a synthetic click with no pointerDown is NOT swallowed after 450ms!
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, isPrimary: true, pointerType: 'touch' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(writes).toHaveLength(3)
    await act(async () => {
      writes[2].resolve(json({ detail: 'still refused' }, 422))
      await Promise.resolve()
      await Promise.resolve()
    })
    fireEvent.pointerUp(holdBtn, { pointerId: 1, isPrimary: true, pointerType: 'touch' })
    act(() => { vi.advanceTimersByTime(500) })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
  })

  it('Space-hold commits at HOLD_MS (early Space release commits nothing) and preserves drafts across unmount/remount', async () => {
    let putCalls = 0
    mockStandardReads({
      roster: UNCONFIGURED_ROSTER,
      manual: EMPTY_MANUAL,
      onWrite: async () => {
        putCalls += 1
        return json({ detail: 'no session' }, 401)
      },
    })

    const view = render(
      <SeatMemoryScope>
        <WithMemory seatKey="campus-a|op-1|dean-rivera">
          <OnCallRoster seat={SEAT_A} now={FIXED_NOW} />
        </WithMemory>
      </SeatMemoryScope>,
    )

    await openRosterForm()
    vi.useFakeTimers()

    fillValidRoster({ primaryRef: 'oncall-space', primaryEndpoint: '+12015550142' })
    const holdBtn = screen.getByRole('button', { name: /hold to save on-call roster/i })

    // Early Space release commits nothing
    fireEvent.keyDown(holdBtn, { key: ' ' })
    act(() => { vi.advanceTimersByTime(HOLD_MS - 100) })
    fireEvent.keyUp(holdBtn, { key: ' ' })
    expect(putCalls).toBe(0)

    // Full Space hold commits once (returns 401 -> draft must survive)
    fireEvent.keyDown(holdBtn, { key: ' ' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(putCalls).toBe(1)

    // Unmount panel (simulating session end), then remount same seat under same SeatMemoryScope
    view.rerender(
      <SeatMemoryScope>
        <WithMemory seatKey="campus-a|op-1|dean-rivera">
          <p>signed out</p>
        </WithMemory>
      </SeatMemoryScope>,
    )
    expect(screen.getByText('signed out')).toBeTruthy()

    vi.useRealTimers()
    view.rerender(
      <SeatMemoryScope>
        <WithMemory seatKey="campus-a|op-1|dean-rivera">
          <OnCallRoster seat={SEAT_A} now={FIXED_NOW} />
        </WithMemory>
      </SeatMemoryScope>,
    )

    // Form auto-reopens with preserved drafts!
    const restoredRef = await screen.findByLabelText(/primary seat ref/i) as HTMLInputElement
    expect(restoredRef.value).toBe('oncall-space')
    expect((screen.getByLabelText(/primary sms endpoint/i) as HTMLInputElement).value).toBe('+12015550142')
  })

  it('surfaces 422 validation list, 403 refusal, blank/invisible server detail, and empty network error through visibleOrFallback', async () => {
    const responses: Array<() => Promise<Response>> = [
      () => Promise.resolve(json({ detail: [{ loc: ['body', 'primary_endpoint'], msg: 'bad' }] }, 422)),
      () => Promise.resolve(json({ detail: 'this seat does not belong to this campus' }, 403)),
      () => Promise.resolve(json({ detail: '\u200b\u2800' }, 409)),
      () => Promise.reject(new Error('\u200b')),
    ]
    mockStandardReads({
      roster: UNCONFIGURED_ROSTER,
      manual: EMPTY_MANUAL,
      onWrite: () => responses.shift()!(),
    })

    renderPanel()
    await openRosterForm()
    fillValidRoster({ primaryRef: 'oncall-night', primaryEndpoint: '+12015550142' })
    const holdBtn = screen.getByRole('button', { name: /hold to save on-call roster/i })

    // 1. Pydantic 422 list -> fallback (NEVER "[object Object]")
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    fireEvent.click(screen.getByRole('button', { name: /confirm: save on-call roster/i }))
    await screen.findByText(/on-call roster update was refused \(422\)/i)
    expect(screen.queryByText(/\[object Object\]/i)).toBeNull()

    // 2. 403 string detail -> verbatim
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    fireEvent.click(screen.getByRole('button', { name: /confirm: save on-call roster/i }))
    await screen.findByText(/this seat does not belong to this campus/i)

    // 3. Invisible detail U+200B/U+2800 -> fallback (NEVER blank banner)
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    fireEvent.click(screen.getByRole('button', { name: /confirm: save on-call roster/i }))
    await screen.findByText(/on-call roster update was refused \(409\)/i)

    // 4. Network rejection with invisible error message -> visible fallback
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    fireEvent.click(screen.getByRole('button', { name: /confirm: save on-call roster/i }))
    await screen.findByText(/could not reach the server/i)
  })

  it('leads a refused roster with "Nothing was saved.", names each seat on its own line, once, and keeps what was typed', async () => {
    // The server's two messages, whole (`ROSTER_SEAT_NOT_PAGEABLE`, `ROSTER_SAME_NUMBER` in api/oncall_roster.py),
    // with the longest names a seat may have.
    const primary = 'P'.repeat(64)
    const backup = 'b'.repeat(64)
    const seats = `Nothing was saved.\nPrimary: ${primary}\nBackup: ${backup}\n`
    const refusals = [
      {
        code: 'ROSTER_SEAT_NOT_PAGEABLE',
        message: seats + "A seat listed here cannot be on call on this campus. Each seat needs an active operator's sign-in "
          + 'name, typed exactly, capital letters included.',
      },
      {
        code: 'ROSTER_SAME_NUMBER',
        message: seats + 'The two seats need different pager numbers, so that a page the primary does not answer rings '
          + 'another phone.',
      },
    ]
    const answers = refusals.map((detail) => json({ detail }, 422))
    mockStandardReads({
      roster: CONFIGURED_ROSTER,
      manual: EMPTY_MANUAL,
      onWrite: () => Promise.resolve(answers.shift()!),
    })

    renderPanel()
    await openRosterForm()
    // Both hints give the rule, and neither offers a roster without a backup.
    for (const [field, hint] of [
      [/primary seat ref/i, /^The primary seat needs an active operator who can be on call on this campus\./],
      [/backup seat ref/i, /^The backup seat needs a different active operator .* with a different pager number\./],
    ] as const) {
      const described = document.getElementById(screen.getByLabelText(field).getAttribute('aria-describedby')!)!
      expect(described.textContent).toMatch(hint)
      expect(described.textContent).not.toMatch(/empty|shield/i)
    }
    fillValidRoster({
      primaryRef: primary,
      primaryEndpoint: '+12015550142',
      backupRef: backup,
      backupEndpoint: '+12015550142',
    })
    for (const { message } of refusals) {
      fireEvent.keyDown(screen.getByRole('button', { name: /hold to save on-call roster/i }), { key: 'Enter' })
      fireEvent.click(screen.getByRole('button', { name: /confirm: save on-call roster/i }))
      // One announcement: a single status holds the whole message, line breaks included.
      await waitFor(() => {
        expect(screen.getAllByRole('status').filter((el) => el.textContent!.includes('Nothing was saved.'))
          .map((el) => el.textContent)).toEqual([message])
      })
      expect(screen.queryByText(/on-call roster saved/i)).toBeNull()
      expect(screen.getByText(/revision 3/i)).toBeTruthy()
      expect((screen.getByLabelText(/primary seat ref/i) as HTMLInputElement).value).toBe(primary)
      expect((screen.getByLabelText(/backup sms endpoint/i) as HTMLInputElement).value).toBe('+12015550142')
    }
  })
})

describe('OnCallRoster — GET /api/console/pages/manual-required & POST manual-fallback', () => {
  it('renders live manual-required pages with factual metadata, prompt, issue 1090 unique row names, and Refresh', async () => {
    mockStandardReads({ roster: CONFIGURED_ROSTER, manual: TWO_MANUAL_PAGES })
    const { container } = renderPanel()

    await screen.findByText(/2 pages waiting for a manual path/i)
    expect(screen.getByText(PROMPT_TEXT)).toBeTruthy()
    expect(screen.getByText(/emergency_handoff/i)).toBeTruthy()
    expect(screen.getByText(new RegExp(PAGE_1))).toBeTruthy()
    expect(screen.getByText(/backup window expired/i)).toBeTruthy()
    expect(screen.getByText(/escalation_task/i)).toBeTruthy()
    expect(screen.getByText(new RegExp(PAGE_2))).toBeTruthy()
    expect(screen.getByText(/no backup configured/i)).toBeTruthy()

    // issue 1090 multi-row accessible names: each row's select and hold button uniquely name their page!
    const selects = screen.getAllByRole('combobox')
    expect(selects).toHaveLength(2)
    const selectNames = selects.map((el) =>
      `${el.getAttribute('aria-labelledby')}`,
    )
    expect(new Set(selectNames).size).toBe(2)
    expect(screen.getByRole('combobox', { name: new RegExp(PAGE_1) })).toBeTruthy()
    expect(screen.getByRole('combobox', { name: new RegExp(PAGE_2) })).toBeTruthy()
    expect(screen.getByRole('button', { name: new RegExp(`${PAGE_1}.*hold to record manual path`, 'i') })).toBeTruthy()
    expect(screen.getByRole('button', { name: new RegExp(`${PAGE_2}.*hold to record manual path`, 'i') })).toBeTruthy()

    // Zero duplicate IDs in document
    const ids = [...container.querySelectorAll('[id]')].map((el) => el.id)
    expect(new Set(ids).size).toBe(ids.length)
  })

  it('DON\'T 6: shows amber .escrefused + Refresh when manual-required fails (500/network) without hiding roster', async () => {
    let manualCalls = 0
    mockStandardReads({
      roster: CONFIGURED_ROSTER,
      manual: () => {
        manualCalls += 1
        if (manualCalls === 1) return Promise.resolve(json({ detail: 'boom' }, 500))
        return Promise.resolve(json(TWO_MANUAL_PAGES))
      },
    })

    const { container } = renderPanel()

    // Roster still renders cleanly!
    await screen.findByText(/revision 3/i)
    // Manual-required shows amber admission, NEVER calm "no pages waiting"
    const refused = await waitFor(() => {
      const el = container.querySelector('.escrefused')
      expect(el).toBeTruthy()
      return el as HTMLElement
    })
    expect(refused.textContent).toMatch(/manual-required pages could not be read/i)
    expect(screen.queryByText(/no pages are waiting/i)).toBeNull()

    // Refresh recovers live pages
    fireEvent.click(screen.getByRole('button', { name: /refresh manual-required pages/i }))
    await screen.findByText(/2 pages waiting for a manual path/i)
  })

  it('posts exact manual-fallback payload (attempted & reached with reached_ref), re-reads live list, and surfaces 409', async () => {
    const posts: Array<{ url: string; method: string; body: unknown }> = []
    let pages = [...TWO_MANUAL_PAGES.pages]
    mockStandardReads({
      roster: CONFIGURED_ROSTER,
      manual: () => Promise.resolve(json({ pages, prompt: PROMPT_TEXT })),
      onWrite: async (url, init) => {
        const body = JSON.parse(String(init.body))
        posts.push({ url, method: String(init.method), body })
        if (url.includes(PAGE_2)) {
          return json(
            {
              detail: 'This page is not waiting for a manual-path record: it is still with a pager, already acknowledged, or already recorded. Nothing was written.',
            },
            409,
          )
        }
        pages = pages.filter((p) => p.page_id !== PAGE_1)
        return json({ page_id: PAGE_1, outcome: body.outcome, recorded_by: SEAT_A.handle, reached_ref: body.reached_ref })
      },
    })

    renderPanel()
    await screen.findByText(/2 pages waiting for a manual path/i)

    // Page 1: select 'reached' -> reached_ref required & validated
    const select1 = screen.getByRole('combobox', { name: new RegExp(PAGE_1) })
    const hold1 = screen.getByRole('button', { name: new RegExp(`${PAGE_1}.*hold to record manual path`, 'i') }) as HTMLButtonElement
    expect(hold1.disabled).toBe(true)

    fireEvent.change(select1, { target: { value: 'reached' } })
    expect(hold1.disabled).toBe(true)

    const reachedInput = screen.getByRole('textbox', { name: new RegExp(PAGE_1) })
    // Reject email / >4 digits in reached_ref
    fireEvent.change(reachedInput, { target: { value: 'user@example.edu' } })
    expect(hold1.disabled).toBe(true)
    fireEvent.change(reachedInput, { target: { value: 'desk-12345' } })
    expect(hold1.disabled).toBe(true)

    // Valid reached_ref arms hold
    fireEvent.change(reachedInput, { target: { value: 'desk-2026' } })
    expect(hold1.disabled).toBe(false)

    // Confirm via issue 961 confirm step
    fireEvent.keyDown(hold1, { key: 'Enter' })
    fireEvent.click(screen.getByRole('button', { name: new RegExp(`${PAGE_1}.*confirm: record manual path`, 'i') }))

    await waitFor(() => expect(posts).toHaveLength(1))
    expect(posts[0]).toEqual({
      url: `/api/console/pages/${PAGE_1}/manual-fallback`,
      method: 'POST',
      body: { outcome: 'reached', reached_ref: 'desk-2026' },
    })

    // Re-read removes Page 1 and announces top status
    await screen.findByText(/1 page waiting for a manual path/i)
    expect(screen.getAllByRole('status')[0].textContent).toMatch(/manual path recorded/i)

    // Page 2: select 'attempted' (omits reached_ref!) -> 409 refusal surfaced verbatim
    const select2 = screen.getByRole('combobox', { name: new RegExp(PAGE_2) })
    const hold2 = screen.getByRole('button', { name: new RegExp(`${PAGE_2}.*hold to record manual path`, 'i') }) as HTMLButtonElement
    fireEvent.change(select2, { target: { value: 'attempted' } })
    expect(hold2.disabled).toBe(false)
    fireEvent.keyDown(hold2, { key: 'Enter' })
    fireEvent.click(screen.getByRole('button', { name: new RegExp(`${PAGE_2}.*confirm: record manual path`, 'i') }))

    await waitFor(() => expect(posts).toHaveLength(2))
    expect(posts[1]).toEqual({
      url: `/api/console/pages/${PAGE_2}/manual-fallback`,
      method: 'POST',
      body: { outcome: 'attempted' },
    })
    await screen.findByText(/not waiting for a manual-path record/i)
  })
})

describe('OnCallRoster — seat switch isolation & WCAG 2.2 AA (axe-core)', () => {
  it('clears previous seat data on seat switch and ignores stale responses', async () => {
    const slowSeatA = deferred()
    let calls = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      if (url === '/api/console/oncall/roster') {
        calls += 1
        if (calls === 1) return slowSeatA.promise
        return Promise.resolve(json(PRIMARY_ONLY_ROSTER))
      }
      if (url === '/api/console/pages/manual-required') {
        return Promise.resolve(json(EMPTY_MANUAL))
      }
      return Promise.resolve(json({}, 404))
    })

    const view = render(
      <SeatMemoryScope>
        <WithMemory seatKey="campus-a|op-1|dean-rivera">
          <OnCallRoster seat={SEAT_A} now={FIXED_NOW} />
        </WithMemory>
      </SeatMemoryScope>,
    )

    // Switch to Seat B before Seat A's slow read resolves
    view.rerender(
      <SeatMemoryScope>
        <WithMemory seatKey="campus-a|op-2|ops-lead">
          <OnCallRoster seat={SEAT_B} now={FIXED_NOW} />
        </WithMemory>
      </SeatMemoryScope>,
    )

    await screen.findByText(/revision 1/i)

    // Now Seat A's stale revision 3 resolves -> MUST BE IGNORED
    await act(async () => {
      slowSeatA.resolve(json(CONFIGURED_ROSTER))
      await Promise.resolve()
      await Promise.resolve()
    })

    expect(screen.getByText(/revision 1/i)).toBeTruthy()
    expect(screen.queryByText(/revision 3/i)).toBeNull()
  })

  it('passes axe-core WCAG 2.2 AA with populated roster, open edit form, and two live manual-required pages', async () => {
    mockStandardReads({ roster: CONFIGURED_ROSTER, manual: TWO_MANUAL_PAGES })
    const { container } = renderPanel()

    await screen.findByText(/revision 3/i)
    await screen.findByText(/2 pages waiting for a manual path/i)
    await openRosterForm()

    const results = await axe.run(container, { resultTypes: ['violations'] })
    expect(results.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })
})

describe('OnCallRoster — R2 attacker hardening (P1-1..P1-4, P2-1..P2-3)', () => {
  it('P1-1: cross-mount in-flight PUT settling 200 refreshes Mount #2 via useActed and closes empty edit form', async () => {
    const putReq = deferred()
    let currentRoster: OnCallRosterData = PRIMARY_ONLY_ROSTER
    let rosterGetCount = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      const method = (init?.method || 'GET').toUpperCase()
      if (url === '/api/console/oncall/roster' && method === 'PUT') {
        return putReq.promise
      }
      if (url === '/api/console/oncall/roster') {
        rosterGetCount += 1
        return Promise.resolve(json(currentRoster))
      }
      if (url === '/api/console/pages/manual-required') {
        return Promise.resolve(json(EMPTY_MANUAL))
      }
      return Promise.resolve(json({}, 404))
    })

    function Host({ show }: { show: boolean }) {
      return (
        <WithMemory seatKey="campus-a|op-1|dean-rivera">
          {show ? <OnCallRoster seat={SEAT_A} now={FIXED_NOW} /> : <p>away</p>}
        </WithMemory>
      )
    }

    const view = render(
      <SeatMemoryScope>
        <Host show />
      </SeatMemoryScope>,
    )

    await screen.findByText(/revision 1/i)
    await openRosterForm()
    fillValidRoster({ primaryRef: 'oncall-updated', primaryEndpoint: '+12015550142' })

    // Start PUT on Mount #1 via confirm step
    const holdBtn = screen.getByRole('button', { name: /hold to save on-call roster/i })
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    fireEvent.click(screen.getByRole('button', { name: /confirm: save on-call roster/i }))

    // Unmount Mount #1 and remount Mount #2 while PUT is still in flight
    view.rerender(
      <SeatMemoryScope>
        <Host show={false} />
      </SeatMemoryScope>,
    )
    expect(screen.getByText('away')).toBeTruthy()

    view.rerender(
      <SeatMemoryScope>
        <Host show />
      </SeatMemoryScope>,
    )

    // Mount #2 reads stale rev 1 and re-opens the in-flight form disabled
    await screen.findByText(/revision 1/i)
    const getsBeforeSettle = rosterGetCount
    expect(screen.getByLabelText(/primary seat ref/i)).toBeTruthy()

    // Now Mount #1's PUT resolves 200 OK with revision 2!
    currentRoster = {
      revision: 2,
      primary: { seat_ref: 'oncall-updated', endpoint_tail: '42' },
      backup: null,
    }
    await act(async () => {
      putReq.resolve(json(currentRoster, 200))
      await Promise.resolve()
      await Promise.resolve()
    })

    // Mount #2 MUST re-read GET /api/console/oncall/roster, show rev 2, and close empty form!
    await screen.findByText(/revision 2/i)
    expect(rosterGetCount).toBeGreaterThan(getsBeforeSettle)
    expect(screen.getByText('oncall-updated')).toBeTruthy()
    expect(screen.queryByLabelText(/primary seat ref/i)).toBeNull()
  })

  it('P1-2: late 200 OK from Seat A after switching to Seat B does not wipe Seat B roster, leak status, or steal focus', async () => {
    const seatAPut = deferred()
    let activeSeat = SEAT_A.handle

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      const method = (init?.method || 'GET').toUpperCase()
      if (url === '/api/console/oncall/roster' && method === 'PUT') {
        return seatAPut.promise
      }
      if (url === '/api/console/oncall/roster') {
        return Promise.resolve(
          json(activeSeat === SEAT_A.handle ? UNCONFIGURED_ROSTER : PRIMARY_ONLY_ROSTER),
        )
      }
      if (url === '/api/console/pages/manual-required') {
        return Promise.resolve(json(EMPTY_MANUAL))
      }
      return Promise.resolve(json({}, 404))
    })

    function Host({ seat, seatKey }: { seat: { handle: string; display_name: string }; seatKey: string }) {
      return (
        <WithMemory seatKey={seatKey}>
          <OnCallRoster seat={seat} now={FIXED_NOW} />
        </WithMemory>
      )
    }

    const view = render(
      <SeatMemoryScope>
        <Host seat={SEAT_A} seatKey="campus-a|op-1|dean-rivera" />
      </SeatMemoryScope>,
    )

    await openRosterForm()
    fillValidRoster({ primaryRef: 'seat-a-ref', primaryEndpoint: '+12015550142' })
    const holdBtn = screen.getByRole('button', { name: /hold to save on-call roster/i })
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    fireEvent.click(screen.getByRole('button', { name: /confirm: save on-call roster/i }))

    // Switch to Seat B in-place while Seat A's PUT is still in flight
    activeSeat = SEAT_B.handle
    view.rerender(
      <SeatMemoryScope>
        <Host seat={SEAT_B} seatKey="campus-a|op-2|ops-lead" />
      </SeatMemoryScope>,
    )

    await screen.findByText(/revision 1/i)
    const seatBUpdateBtn = screen.getByRole('button', { name: /update on-call roster/i })
    seatBUpdateBtn.focus()
    expect(document.activeElement).toBe(seatBUpdateBtn)

    // Seat A's late PUT resolves 200 OK
    await act(async () => {
      seatAPut.resolve(
        json({
          revision: 9,
          primary: { seat_ref: 'seat-a-ref', endpoint_tail: '42' },
          backup: null,
        }),
      )
      await Promise.resolve()
      await Promise.resolve()
    })

    // Seat B's roster card MUST remain intact (rev 1), zero Seat A status leak, focus preserved!
    expect(screen.getByText(/revision 1/i)).toBeTruthy()
    expect(screen.getByText('oncall-primary')).toBeTruthy()
    expect(screen.queryByText(/revision 9/i)).toBeNull()
    expect(screen.getAllByRole('status')[0].textContent).toBe('')
    expect(document.activeElement).toBe(seatBUpdateBtn)
  })

  it('P1-3: HoldToSign handles Order B (release after >=450ms 409), Order A (release while disabled + immediate AT click), and secondary pointer isolation', async () => {
    const writes: Array<ReturnType<typeof deferred>> = []
    mockStandardReads({
      roster: UNCONFIGURED_ROSTER,
      manual: EMPTY_MANUAL,
      onWrite: () => {
        const d = deferred()
        writes.push(d)
        return d.promise
      },
    })

    const { container } = renderPanel()
    await openRosterForm()
    vi.useFakeTimers()

    fillValidRoster({ primaryRef: 'oncall-night', primaryEndpoint: '+12015550142' })
    const holdBtn = screen.getByRole('button', { name: /hold to save on-call roster/i })

    // Secondary pointer (pointerId=2) up/cancel/leave MUST NOT disrupt primary pointerId=1 hold
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, isPrimary: true })
    act(() => { vi.advanceTimersByTime(400) })
    fireEvent.pointerUp(holdBtn, { pointerId: 2 })
    fireEvent.pointerCancel(holdBtn, { pointerId: 2 })
    fireEvent.pointerLeave(holdBtn, { pointerId: 2 })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS - 400)
      await Promise.resolve()
    })
    expect(writes).toHaveLength(1)

    // Order B: slow 409 settles AFTER 500ms (>= 450ms) while original pointerId=1 is STILL down,
    // then user lifts pointerId=1 and browser fires trailing compat click -> MUST NOT open confirmstep!
    act(() => { vi.advanceTimersByTime(500) })
    await act(async () => {
      writes[0].resolve(json({ detail: 'conflict slow' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(screen.getByText('conflict slow')).toBeTruthy()
    act(() => { vi.advanceTimersByTime(50) })
    fireEvent.pointerUp(holdBtn, { pointerId: 1, isPrimary: true })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Order A: pointer hold commits -> user lifts pointerId=3 WHILE button is disabled (in-flight)
    // -> fast 409 re-enables button -> immediate bare AT click (no pointerDown!) MUST open confirmstep!
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 3, isPrimary: true })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(writes).toHaveLength(2)
    // Release while disabled (in-flight)
    act(() => { vi.advanceTimersByTime(20) })
    fireEvent.pointerUp(holdBtn, { pointerId: 3, isPrimary: true })
    // Fast 409 resolves 30ms later
    act(() => { vi.advanceTimersByTime(30) })
    await act(async () => {
      writes[1].resolve(json({ detail: 'conflict fast' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(screen.getByText('conflict fast')).toBeTruthy()
    // Immediate bare AT click 10ms later -> MUST NOT be swallowed!
    act(() => { vi.advanceTimersByTime(10) })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
  })

  it('P1-4: HoldToSign onClick ignores modifier keys and Space repeat keydown calls preventDefault()', async () => {
    mockStandardReads({ roster: UNCONFIGURED_ROSTER, manual: EMPTY_MANUAL })
    const { container } = renderPanel()
    await openRosterForm()

    fillValidRoster({ primaryRef: 'oncall-night', primaryEndpoint: '+12015550142' })
    const holdBtn = screen.getByRole('button', { name: /hold to save on-call roster/i })

    // Modified clicks MUST NOT open confirmstep
    fireEvent.click(holdBtn, { ctrlKey: true })
    fireEvent.click(holdBtn, { altKey: true })
    fireEvent.click(holdBtn, { metaKey: true })
    fireEvent.click(holdBtn, { shiftKey: true })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Repeat Space keydown MUST call preventDefault() so page never scrolls during Space hold
    const repeatEv = new KeyboardEvent('keydown', { key: ' ', repeat: true, bubbles: true, cancelable: true })
    holdBtn.dispatchEvent(repeatEv)
    expect(repeatEv.defaultPrevented).toBe(true)
  })

  it('P2-1: isValidManualListing fails closed on duplicate page_id entries', async () => {
    mockStandardReads({
      roster: CONFIGURED_ROSTER,
      manual: {
        pages: [
          TWO_MANUAL_PAGES.pages[0],
          { ...TWO_MANUAL_PAGES.pages[0], subject_kind: 'escalation_task' },
        ],
        prompt: PROMPT_TEXT,
      },
    })

    const { container } = renderPanel()
    await screen.findByText(/revision 3/i)
    await waitFor(() => {
      expect(container.querySelector('.escrefused')).toBeTruthy()
    })
    expect(screen.getByText(/manual-required pages could not be read/i)).toBeTruthy()
    expect(screen.queryByRole('combobox')).toBeNull()
  })

  it('P2-2: transient 500 on GET /api/console/oncall/roster does not wipe open editing state upon Refresh recovery', async () => {
    let rosterCalls = 0
    mockStandardReads({
      roster: () => {
        rosterCalls += 1
        if (rosterCalls === 1) return Promise.resolve(json(PRIMARY_ONLY_ROSTER))
        if (rosterCalls === 2) return Promise.resolve(json({ detail: 'transient 500' }, 500))
        return Promise.resolve(json(PRIMARY_ONLY_ROSTER))
      },
      manual: EMPTY_MANUAL,
    })

    const view = render(
      <SeatMemoryScope>
        <WithMemory seatKey="campus-a|op-1|dean-rivera">
          <OnCallRoster seat={SEAT_A} now={FIXED_NOW} />
        </WithMemory>
      </SeatMemoryScope>,
    )

    await screen.findByText(/revision 1/i)
    await openRosterForm()
    // Keep form open with empty inputs, trigger a failed roster refresh via 401/re-mount OR
    // simulate a transient 500 by clicking Refresh on manual? Wait: roster reloads on rosterActed or Refresh.
    // Type a draft, verify it survives a transient 500 read, and also verify open form stays open when Refresh succeeds!
    fireEvent.change(screen.getByLabelText(/primary seat ref/i), { target: { value: 'oncall-draft' } })
    fireEvent.click(screen.getByRole('button', { name: /close roster form/i }))
    fireEvent.click(screen.getByRole('button', { name: /update on-call roster/i }))
    expect(screen.getByLabelText(/primary seat ref/i)).toBeTruthy()

    // Force a failed GET by starting a PUT that returns 200 with malformed body (triggering rosterReload)
    vi.restoreAllMocks()
    let reads = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      const method = (init?.method || 'GET').toUpperCase()
      if (url === '/api/console/oncall/roster' && method === 'PUT') {
        return Promise.resolve(json({ malformed: true }, 200))
      }
      if (url === '/api/console/oncall/roster') {
        reads += 1
        if (reads === 1) return Promise.resolve(json({ detail: 'transient' }, 500))
        return Promise.resolve(json(PRIMARY_ONLY_ROSTER))
      }
      if (url === '/api/console/pages/manual-required') {
        return Promise.resolve(json(EMPTY_MANUAL))
      }
      return Promise.resolve(json({}, 404))
    })

    // Re-render fresh instance where initial GET fails 500 while draft exists in SeatMemoryScope
    view.rerender(
      <SeatMemoryScope>
        <WithMemory seatKey="campus-a|op-1|dean-rivera">
          <p>reset</p>
        </WithMemory>
      </SeatMemoryScope>,
    )
    view.rerender(
      <SeatMemoryScope>
        <WithMemory seatKey="campus-a|op-1|dean-rivera">
          <OnCallRoster seat={SEAT_A} now={FIXED_NOW} />
        </WithMemory>
      </SeatMemoryScope>,
    )

    // Initial GET fails 500 -> shows .escrefused + Refresh
    await screen.findByText(/on-call roster could not be read/i)
    // Click Refresh -> recovers 200 -> open edit form MUST still be open with preserved draft!
    fireEvent.click(screen.getByRole('button', { name: /refresh on-call roster/i }))
    const restored = await screen.findByLabelText(/primary seat ref/i) as HTMLInputElement
    expect(restored.value).toBe('oncall-draft')
  })

  it('P2-3: settling act in one card or page row does not steal focus from a sibling card or sibling page row input', async () => {
    const page1Post = deferred()
    let pages = [...TWO_MANUAL_PAGES.pages]
    mockStandardReads({
      roster: CONFIGURED_ROSTER,
      manual: () => Promise.resolve(json({ pages, prompt: PROMPT_TEXT })),
      onWrite: () => page1Post.promise,
    })

    renderPanel()
    await screen.findByText(/2 pages waiting for a manual path/i)

    // Start manual-fallback on Page 1
    fireEvent.change(screen.getByRole('combobox', { name: new RegExp(PAGE_1) }), { target: { value: 'attempted' } })
    const hold1 = screen.getByRole('button', { name: new RegExp(`${PAGE_1}.*hold to record manual path`, 'i') })
    fireEvent.keyDown(hold1, { key: 'Enter' })
    fireEvent.click(screen.getByRole('button', { name: new RegExp(`${PAGE_1}.*confirm: record manual path`, 'i') }))

    // While Page 1 POST is in flight, operator moves focus to Page 2's select!
    const select2 = screen.getByRole('combobox', { name: new RegExp(PAGE_2) })
    select2.focus()
    expect(document.activeElement).toBe(select2)

    // Page 1 POST resolves 200 OK -> MUST NOT yank focus away from Page 2's select!
    pages = [TWO_MANUAL_PAGES.pages[1]]
    await act(async () => {
      page1Post.resolve(json({ page_id: PAGE_1, outcome: 'attempted', recorded_by: SEAT_A.handle }, 200))
      await Promise.resolve()
      await Promise.resolve()
    })

    await screen.findByText(/1 page waiting for a manual path/i)
    expect(document.activeElement).toBe(select2)

    // Direction 2: Roster PUT settling while operator is focused on sibling manual-required card
    const rosterPut = deferred()
    vi.restoreAllMocks()
    mockStandardReads({
      roster: CONFIGURED_ROSTER,
      manual: { pages, prompt: PROMPT_TEXT },
      onWrite: () => rosterPut.promise,
    })
    await openRosterForm()
    fillValidRoster({ primaryRef: 'oncall-cross', primaryEndpoint: '+12015550142' })
    const rosterHold = screen.getByRole('button', { name: /hold to save on-call roster/i })
    fireEvent.keyDown(rosterHold, { key: 'Enter' })
    fireEvent.click(screen.getByRole('button', { name: /confirm: save on-call roster/i }))

    // Move focus to Page 2's select in the sibling manual-required card
    select2.focus()
    expect(document.activeElement).toBe(select2)

    await act(async () => {
      rosterPut.resolve(
        json({
          revision: 4,
          primary: { seat_ref: 'oncall-cross', endpoint_tail: '42' },
          backup: null,
        }),
      )
      await Promise.resolve()
      await Promise.resolve()
    })

    await screen.findByText(/on-call roster saved \(revision 4\)/i)
    expect(screen.getByText('oncall-cross')).toBeTruthy()
    expect(document.activeElement).toBe(select2)
  })
})

describe('OnCallRoster — R3 attacker hardening (R2-P1-1..R2-P1-3)', () => {
  it('R2-P1-1: cross-mount 409 refusals survive unmount and remount under SeatMemoryScope for both roster PUT and manual-fallback POST', async () => {
    const putReq = deferred()
    const postReq = deferred()

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      const method = (init?.method || 'GET').toUpperCase()
      if (url === '/api/console/oncall/roster' && method === 'PUT') {
        return putReq.promise
      }
      if (url.endsWith('/manual-fallback') && method === 'POST') {
        return postReq.promise
      }
      if (url === '/api/console/oncall/roster') {
        return Promise.resolve(json(PRIMARY_ONLY_ROSTER))
      }
      if (url === '/api/console/pages/manual-required') {
        return Promise.resolve(
          json({ pages: [TWO_MANUAL_PAGES.pages[0]], prompt: PROMPT_TEXT }),
        )
      }
      return Promise.resolve(json({}, 404))
    })

    function Host({ show }: { show: boolean }) {
      return (
        <WithMemory seatKey="campus-a|op-1|dean-rivera">
          {show ? <OnCallRoster seat={SEAT_A} now={FIXED_NOW} /> : <p>away</p>}
        </WithMemory>
      )
    }

    const view = render(
      <SeatMemoryScope>
        <Host show />
      </SeatMemoryScope>,
    )

    await screen.findByText(/revision 1/i)
    await screen.findByText(/1 page waiting for a manual path/i)

    // Start in-flight roster PUT on Mount #1
    await openRosterForm()
    fillValidRoster({ primaryRef: 'oncall-cross-ref', primaryEndpoint: '+12015550142' })
    const rosterHold = screen.getByRole('button', { name: /hold to save on-call roster/i })
    fireEvent.keyDown(rosterHold, { key: 'Enter' })
    fireEvent.click(screen.getByRole('button', { name: /confirm: save on-call roster/i }))

    // Start in-flight manual-fallback POST on Mount #1
    fireEvent.change(screen.getByRole('combobox', { name: new RegExp(PAGE_1) }), {
      target: { value: 'attempted' },
    })
    const manualHold = screen.getByRole('button', {
      name: new RegExp(`${PAGE_1}.*hold to record manual path`, 'i'),
    })
    fireEvent.keyDown(manualHold, { key: 'Enter' })
    fireEvent.click(
      screen.getByRole('button', {
        name: new RegExp(`${PAGE_1}.*confirm: record manual path`, 'i'),
      }),
    )

    // Unmount Mount #1 and remount Mount #2 under the same SeatMemoryScope while both writes are in flight
    view.rerender(
      <SeatMemoryScope>
        <Host show={false} />
      </SeatMemoryScope>,
    )
    expect(screen.getByText('away')).toBeTruthy()

    view.rerender(
      <SeatMemoryScope>
        <Host show />
      </SeatMemoryScope>,
    )
    await screen.findByText(/revision 1/i)
    await screen.findByText(/1 page waiting for a manual path/i)

    // Both Mount #1 writes reject with 409 -> Mount #2 MUST surface BOTH refusals!
    await act(async () => {
      putReq.resolve(
        json({ detail: { code: 'ROSTER_FICTIONAL_ONLY', message: 'Roster requires fictional campus.' } }, 409),
      )
      postReq.resolve(
        json({ detail: { code: 'MANUAL_FALLBACK_NOT_WAITING', message: 'Page is no longer waiting for manual path.' } }, 409),
      )
      await Promise.resolve()
      await Promise.resolve()
    })

    await screen.findByText('Roster requires fictional campus.')
    await screen.findByText('Page is no longer waiting for manual path.')
  })

  it('R2-P1-1a: cross-mount 409 manual-fallback refusal renders amber .escrefused on Mount #2 even when GET returns { pages: [] }, then clears after presentation on unmount', async () => {
    const postReq = deferred()
    let manualGetCount = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      const method = (init?.method || 'GET').toUpperCase()
      if (url.endsWith('/manual-fallback') && method === 'POST') {
        return postReq.promise
      }
      if (url === '/api/console/oncall/roster') {
        return Promise.resolve(json(PRIMARY_ONLY_ROSTER))
      }
      if (url === '/api/console/pages/manual-required') {
        manualGetCount += 1
        // Mount #1 sees PAGE_1; Mount #2 sees { pages: [] } (another seat already handled it).
        return Promise.resolve(
          json(
            manualGetCount === 1
              ? { pages: [TWO_MANUAL_PAGES.pages[0]], prompt: PROMPT_TEXT }
              : EMPTY_MANUAL,
          ),
        )
      }
      return Promise.resolve(json({}, 404))
    })

    const stableSessionEnd = () => {}
    function Host({ show }: { show: boolean }) {
      return (
        <WithMemory seatKey="campus-a|op-1|dean-rivera" onSessionEnd={stableSessionEnd}>
          {show ? <OnCallRoster seat={SEAT_A} now={FIXED_NOW} /> : <p>away</p>}
        </WithMemory>
      )
    }

    const view = render(
      <SeatMemoryScope>
        <Host show />
      </SeatMemoryScope>,
    )

    await screen.findByText(/1 page waiting for a manual path/i)

    fireEvent.change(screen.getByRole('combobox', { name: new RegExp(PAGE_1) }), {
      target: { value: 'attempted' },
    })
    const manualHold = screen.getByRole('button', {
      name: new RegExp(`${PAGE_1}.*hold to record manual path`, 'i'),
    })
    fireEvent.keyDown(manualHold, { key: 'Enter' })
    fireEvent.click(
      screen.getByRole('button', {
        name: new RegExp(`${PAGE_1}.*confirm: record manual path`, 'i'),
      }),
    )

    // Unmount Mount #1 while POST is in flight, then settle 409 while unmounted.
    view.rerender(
      <SeatMemoryScope>
        <Host show={false} />
      </SeatMemoryScope>,
    )
    expect(screen.getByText('away')).toBeTruthy()

    await act(async () => {
      postReq.resolve(
        json(
          {
            detail: {
              code: 'MANUAL_FALLBACK_NOT_WAITING',
              message: 'Page was already handled by another seat.',
            },
          },
          409,
        ),
      )
      await Promise.resolve()
      await Promise.resolve()
    })

    // Mount #2 mounts and reads { pages: [] } -> MUST render amber .escrefused refusal (never silent calm)!
    view.rerender(
      <SeatMemoryScope>
        <Host show />
      </SeatMemoryScope>,
    )
    await screen.findByText(/no pages are waiting for a manual path/i)
    const banner = view.container.querySelector('.escrefused')
    expect(banner).toBeTruthy()
    expect(banner?.textContent).toBe('Page was already handled by another seat.')

    // After presentation on a settled healthy listing, unmount + Mount #3 starts calm without stale refusal.
    view.rerender(
      <SeatMemoryScope>
        <Host show={false} />
      </SeatMemoryScope>,
    )
    view.rerender(
      <SeatMemoryScope>
        <Host show />
      </SeatMemoryScope>,
    )
    await screen.findByText(/no pages are waiting for a manual path/i)
    expect(view.container.querySelector('.escrefused')).toBeNull()
  })

  it('R2-P1-1b: cross-mount 409 settling while stale-list Mount #2 is mounted triggers follow-up GET via markDispatchActed(), removes stale page, and displays amber .escrefused', async () => {
    const postReq = deferred()
    let manualGetCount = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      const method = (init?.method || 'GET').toUpperCase()
      if (url.endsWith('/manual-fallback') && method === 'POST') {
        return postReq.promise
      }
      if (url === '/api/console/oncall/roster') {
        return Promise.resolve(json(PRIMARY_ONLY_ROSTER))
      }
      if (url === '/api/console/pages/manual-required') {
        manualGetCount += 1
        // GET #1 (Mount #1) and GET #2 (Mount #2 initial read before rival commit) return PAGE_1;
        // GET #3 (follow-up refresh triggered by Mount #1's 409 via markDispatchActed) returns { pages: [] }.
        return Promise.resolve(
          json(
            manualGetCount <= 2
              ? { pages: [TWO_MANUAL_PAGES.pages[0]], prompt: PROMPT_TEXT }
              : EMPTY_MANUAL,
          ),
        )
      }
      return Promise.resolve(json({}, 404))
    })

    const stableSessionEnd = () => {}
    function Host({ show }: { show: boolean }) {
      return (
        <WithMemory seatKey="campus-a|op-1|dean-rivera" onSessionEnd={stableSessionEnd}>
          {show ? <OnCallRoster seat={SEAT_A} now={FIXED_NOW} /> : <p>away</p>}
        </WithMemory>
      )
    }

    const view = render(
      <SeatMemoryScope>
        <Host show />
      </SeatMemoryScope>,
    )

    await screen.findByText(/1 page waiting for a manual path/i)
    expect(manualGetCount).toBe(1)

    fireEvent.change(screen.getByRole('combobox', { name: new RegExp(PAGE_1) }), {
      target: { value: 'attempted' },
    })
    const manualHold = screen.getByRole('button', {
      name: new RegExp(`${PAGE_1}.*hold to record manual path`, 'i'),
    })
    fireEvent.keyDown(manualHold, { key: 'Enter' })
    fireEvent.click(
      screen.getByRole('button', {
        name: new RegExp(`${PAGE_1}.*confirm: record manual path`, 'i'),
      }),
    )

    // Unmount Mount #1 and remount Mount #2 while POST is still in flight; Mount #2 reads stale PAGE_1.
    view.rerender(
      <SeatMemoryScope>
        <Host show={false} />
      </SeatMemoryScope>,
    )
    view.rerender(
      <SeatMemoryScope>
        <Host show />
      </SeatMemoryScope>,
    )
    await screen.findByText(/1 page waiting for a manual path/i)
    expect(manualGetCount).toBe(2)

    // Mount #1's 409 settles -> MUST trigger GET #3 via markDispatchActed(), remove stale PAGE_1, and surface amber refusal!
    await act(async () => {
      postReq.resolve(
        json(
          {
            detail: {
              code: 'MANUAL_FALLBACK_NOT_WAITING',
              message: 'Stale page already answered elsewhere.',
            },
          },
          409,
        ),
      )
      await Promise.resolve()
      await Promise.resolve()
    })

    await waitFor(() => expect(manualGetCount).toBe(3))
    await screen.findByText(/no pages are waiting for a manual path/i)
    expect(screen.queryByRole('combobox', { name: new RegExp(PAGE_1) })).toBeNull()
    const banner = view.container.querySelector('.escrefused')
    expect(banner).toBeTruthy()
    expect(banner?.textContent).toBe('Stale page already answered elsewhere.')
  })

  it('R2-P1-2: off-window release (window blur and hidden visibilitychange) detaches committed pointer watcher and capture listeners without arming suppressClickUntil', async () => {
    const writes: Array<ReturnType<typeof deferred>> = []
    mockStandardReads({
      roster: UNCONFIGURED_ROSTER,
      manual: EMPTY_MANUAL,
      onWrite: () => {
        const d = deferred()
        writes.push(d)
        return d.promise
      },
    })

    const removeWindowSpy = vi.spyOn(window, 'removeEventListener')
    const { container } = renderPanel()
    await openRosterForm()
    vi.useFakeTimers()

    fillValidRoster({ primaryRef: 'oncall-blur', primaryEndpoint: '+12015550142' })
    const holdBtn = screen.getByRole('button', { name: /hold to save on-call roster/i })

    // Case A: window blur (off-window pointer release) after fast 409
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, isPrimary: true, pointerType: 'mouse' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(writes).toHaveLength(1)

    act(() => { vi.advanceTimersByTime(100) })
    await act(async () => {
      writes[0].resolve(json({ detail: 'conflict blur' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(screen.getByText('conflict blur')).toBeTruthy()

    removeWindowSpy.mockClear()
    // Pointer released off-window -> window blur fires instead of pointerup
    act(() => {
      window.dispatchEvent(new Event('blur'))
    })
    expect(
      removeWindowSpy.mock.calls.some(([type, , capture]) => type === 'pointerup' && capture === true),
    ).toBe(true)

    // Within SUPPRESS_CLICK_MS (150ms since commit), immediate bare AT click MUST open confirmstep
    act(() => { vi.advanceTimersByTime(50) })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: /^cancel$/i }))
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Case B: document visibilitychange (document.hidden === true) detaches cleanly too
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 2, isPrimary: true, pointerType: 'mouse' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(writes).toHaveLength(2)

    act(() => { vi.advanceTimersByTime(100) })
    await act(async () => {
      writes[1].resolve(json({ detail: 'conflict hidden' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(screen.getByText('conflict hidden')).toBeTruthy()

    removeWindowSpy.mockClear()
    const origHidden = Object.getOwnPropertyDescriptor(document, 'hidden')
    try {
      Object.defineProperty(document, 'hidden', { configurable: true, get: () => true })
      act(() => {
        document.dispatchEvent(new Event('visibilitychange'))
      })
    } finally {
      if (origHidden) Object.defineProperty(document, 'hidden', origHidden)
      else Object.defineProperty(document, 'hidden', { configurable: true, get: () => false })
    }
    expect(
      removeWindowSpy.mock.calls.some(([type, , capture]) => type === 'pointerup' && capture === true),
    ).toBe(true)

    act(() => { vi.advanceTimersByTime(50) })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
  })

  it('R2-P1-3: secondary pointer (isPrimary: false) cannot start a hold when idle or sabotage primary Order-B watcher', async () => {
    const writes: Array<ReturnType<typeof deferred>> = []
    mockStandardReads({
      roster: UNCONFIGURED_ROSTER,
      manual: EMPTY_MANUAL,
      onWrite: () => {
        const d = deferred()
        writes.push(d)
        return d.promise
      },
    })

    const { container } = renderPanel()
    await openRosterForm()
    vi.useFakeTimers()

    fillValidRoster({ primaryRef: 'oncall-touch', primaryEndpoint: '+12015550142' })
    const holdBtn = screen.getByRole('button', { name: /hold to save on-call roster/i })

    // Subcase A (idle): secondary touch pointer MUST be ignored
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 2, isPrimary: false, pointerType: 'touch' })
    expect(holdBtn.className).not.toContain('holding')
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS + 50)
      await Promise.resolve()
    })
    expect(writes).toHaveLength(0)

    // Subcase B (Order B watcher): primary pointer commits, slow 409 (>=450ms) re-enables button
    // while primary pointerId=1 is STILL down; secondary finger touches button -> MUST NOT detach
    // primary's Order B watcher or start a new hold!
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, isPrimary: true, pointerType: 'touch' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(writes).toHaveLength(1)

    act(() => { vi.advanceTimersByTime(500) })
    await act(async () => {
      writes[0].resolve(json({ detail: 'conflict order-b' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(screen.getByText('conflict order-b')).toBeTruthy()

    // Secondary touch while primary finger is still down
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 2, isPrimary: false, pointerType: 'touch' })
    expect(holdBtn.className).not.toContain('holding')

    // Primary finger finally lifts and emits trailing compat click -> MUST still be absorbed!
    act(() => { vi.advanceTimersByTime(50) })
    fireEvent.pointerUp(holdBtn, { pointerId: 1, isPrimary: true, pointerType: 'touch' })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()
    expect(writes).toHaveLength(1)
  })
})

describe('OnCallRoster — proactive F1–F4 hardening (settled-read gating, failed re-read survival, >450ms release, viewport/nav hold cancel)', () => {
  it('F1: withholds stale pre-act controls and premature calm during in-flight follow-up GET after 200 OK', async () => {
    const manualFollowUp = deferred()
    const rosterFollowUp = deferred()
    let manualGets = 0
    let rosterGets = 0
    mockStandardReads({
      roster: () => {
        rosterGets += 1
        if (rosterGets === 1) return Promise.resolve(json(PRIMARY_ONLY_ROSTER))
        return rosterFollowUp.promise
      },
      manual: () => {
        manualGets += 1
        if (manualGets === 1) {
          return Promise.resolve(json({ pages: [TWO_MANUAL_PAGES.pages[0]], prompt: PROMPT_TEXT }))
        }
        return manualFollowUp.promise
      },
      onWrite: async (_url, init) => {
        if (init.method === 'PUT') {
          // 200 OK without inline roster payload forces a follow-up GET /oncall/roster
          return json({ ok: true }, 200)
        }
        return json({ page_id: PAGE_1, outcome: 'attempted', recorded_by: SEAT_A.handle }, 200)
      },
    })

    const { container } = renderPanel()
    await screen.findByText(/revision 1/i)
    await screen.findByText(/1 page waiting for a manual path/i)

    // 1. Record manual-fallback on PAGE_1 -> follow-up GET is still in flight
    fireEvent.change(screen.getByRole('combobox', { name: new RegExp(PAGE_1) }), {
      target: { value: 'attempted' },
    })
    const manualHold = screen.getByRole('button', {
      name: new RegExp(`${PAGE_1}.*hold to record manual path`, 'i'),
    })
    fireEvent.keyDown(manualHold, { key: 'Enter' })
    fireEvent.click(
      screen.getByRole('button', {
        name: new RegExp(`${PAGE_1}.*confirm: record manual path`, 'i'),
      }),
    )

    await waitFor(() => expect(manualGets).toBe(2))
    // Confirmation is shown, stale pre-act PAGE_1 controls MUST NOT render beneath it,
    // and premature calm MUST NOT render before follow-up GET settles!
    expect(screen.getAllByRole('status')[0].textContent).toMatch(/manual path recorded/i)
    expect(screen.queryByRole('combobox', { name: new RegExp(PAGE_1) })).toBeNull()
    expect(screen.queryByRole('button', { name: new RegExp(`${PAGE_1}.*hold to record`, 'i') })).toBeNull()
    expect(container.querySelector('.esccalm')).toBeNull()

    // Settle follow-up GET -> calm now renders truthfully
    await act(async () => {
      manualFollowUp.resolve(json(EMPTY_MANUAL))
      await Promise.resolve()
      await Promise.resolve()
    })
    await screen.findByText(/no pages are waiting for a manual path/i)

    // 2. PUT roster returning 200 without roster body -> follow-up GET is in flight
    await openRosterForm()
    fillValidRoster({ primaryRef: 'oncall-next', primaryEndpoint: '+12015550142' })
    const rosterHold = screen.getByRole('button', { name: /hold to save on-call roster/i })
    fireEvent.keyDown(rosterHold, { key: 'Enter' })
    fireEvent.click(screen.getByRole('button', { name: /confirm: save on-call roster/i }))

    await waitFor(() => expect(rosterGets).toBe(2))
    expect(screen.getAllByRole('status')[0].textContent).toMatch(/on-call roster saved/i)
    // Stale Revision 1 readout & pre-act button MUST NOT render while follow-up GET is pending!
    expect(screen.queryByText(/revision 1/i)).toBeNull()
    expect(screen.queryByRole('button', { name: /update on-call roster/i })).toBeNull()

    await act(async () => {
      rosterFollowUp.resolve(json(CONFIGURED_ROSTER))
      await Promise.resolve()
      await Promise.resolve()
    })
    await screen.findByText(/revision 3/i)
  })

  it('F2: preserves confirmed 200 OK confirmation and 409 stale refusal across failed follow-up GET', async () => {
    let manualGets = 0
    mockStandardReads({
      roster: CONFIGURED_ROSTER,
      manual: () => {
        manualGets += 1
        if (manualGets === 1) {
          return Promise.resolve(json({ pages: [TWO_MANUAL_PAGES.pages[0]], prompt: PROMPT_TEXT }))
        }
        return Promise.resolve(json({ detail: 'backend unavailable' }, 500))
      },
      onWrite: async () => json({ page_id: PAGE_1, outcome: 'attempted', recorded_by: SEAT_A.handle }, 200),
    })

    const view1 = renderPanel()
    await screen.findByText(/1 page waiting for a manual path/i)
    fireEvent.change(screen.getByRole('combobox', { name: new RegExp(PAGE_1) }), {
      target: { value: 'attempted' },
    })
    fireEvent.keyDown(
      screen.getByRole('button', { name: new RegExp(`${PAGE_1}.*hold to record`, 'i') }),
      { key: 'Enter' },
    )
    fireEvent.click(
      screen.getByRole('button', { name: new RegExp(`${PAGE_1}.*confirm: record manual path`, 'i') }),
    )

    // Failed follow-up GET shows .escrefused WITHOUT erasing confirmed 200 OK confirmation!
    await screen.findByText(/manual-required pages could not be read from this seat/i)
    expect(screen.getByText(new RegExp(`Manual path recorded for page ${PAGE_1}`, 'i'))).toBeTruthy()
    view1.unmount()

    // Part B: 409 stale refusal survives failed follow-up GET!
    vi.restoreAllMocks()
    let conflictGets = 0
    mockStandardReads({
      roster: CONFIGURED_ROSTER,
      manual: () => {
        conflictGets += 1
        if (conflictGets === 1) {
          return Promise.resolve(json({ pages: [TWO_MANUAL_PAGES.pages[1]], prompt: PROMPT_TEXT }))
        }
        return Promise.resolve(json({ detail: 'backend down on re-read' }, 500))
      },
      onWrite: async () => json({ detail: 'Page already answered by another seat.' }, 409),
    })

    renderPanel()
    await screen.findByText(/1 page waiting for a manual path/i)
    fireEvent.change(screen.getByRole('combobox', { name: new RegExp(PAGE_2) }), {
      target: { value: 'attempted' },
    })
    fireEvent.keyDown(
      screen.getByRole('button', { name: new RegExp(`${PAGE_2}.*hold to record`, 'i') }),
      { key: 'Enter' },
    )
    fireEvent.click(
      screen.getByRole('button', { name: new RegExp(`${PAGE_2}.*confirm: record manual path`, 'i') }),
    )

    await screen.findByText(/manual-required pages could not be read from this seat/i)
    expect(screen.getByText('Page already answered by another seat.')).toBeTruthy()
  })

  it('F3: >450ms slow-refusal pointer/Space release and pre-pointerup click never open .confirmstep, while fresh assistive click afterward opens it', async () => {
    const writes: Array<ReturnType<typeof deferred>> = []
    mockStandardReads({
      roster: UNCONFIGURED_ROSTER,
      manual: EMPTY_MANUAL,
      onWrite: () => {
        const d = deferred()
        writes.push(d)
        return d.promise
      },
    })

    const { container } = renderPanel()
    await openRosterForm()
    vi.useFakeTimers()

    fillValidRoster({ primaryRef: 'oncall-slow', primaryEndpoint: '+12015550142' })
    const holdBtn = screen.getByRole('button', { name: /hold to save on-call roster/i })

    // Subcase A: >450ms slow 409 -> pointerUp + trailing compat click MUST NOT open .confirmstep,
    // and immediate fresh assistive click 10ms right after MUST open .confirmstep!
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, isPrimary: true })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(writes).toHaveLength(1)
    act(() => { vi.advanceTimersByTime(600) })
    await act(async () => {
      writes[0].resolve(json({ detail: 'slow 409 pointer release' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })
    fireEvent.pointerUp(holdBtn, { pointerId: 1, isPrimary: true })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Immediate fresh assistive click 10ms right after MUST open .confirmstep!
    act(() => { vi.advanceTimersByTime(10) })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: /^cancel$/i }))
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Subcase B: Space hold commit -> >450ms 409 -> Space keyup + Firefox synthetic click MUST NOT open .confirmstep,
    // and immediate fresh assistive click afterward MUST open .confirmstep!
    holdBtn.focus()
    fireEvent.keyDown(holdBtn, { key: ' ' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(writes).toHaveLength(2)
    act(() => { vi.advanceTimersByTime(600) })
    await act(async () => {
      writes[1].resolve(json({ detail: 'slow 409 space' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })
    fireEvent.keyUp(holdBtn, { key: ' ' })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()

    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
  })

  it('F4: cancels armed 900ms hold on visibilitychange, pagehide, popstate, capture scroll, and resize with deterministic cleanup', async () => {
    let writes = 0
    mockStandardReads({
      roster: UNCONFIGURED_ROSTER,
      manual: EMPTY_MANUAL,
      onWrite: async () => {
        writes += 1
        return json(CONFIGURED_ROSTER)
      },
    })

    const removeWindowSpy = vi.spyOn(window, 'removeEventListener')
    const removeDocSpy = vi.spyOn(document, 'removeEventListener')
    const { container } = renderPanel()
    await openRosterForm()
    vi.useFakeTimers()

    fillValidRoster({ primaryRef: 'oncall-cancel', primaryEndpoint: '+12015550142' })
    const holdBtn = screen.getByRole('button', { name: /hold to save on-call roster/i })

    const triggerCases: Array<{ name: string; fire: () => void }> = [
      {
        name: 'visibilitychange',
        fire: () => {
          const origHidden = Object.getOwnPropertyDescriptor(document, 'hidden')
          const origVis = Object.getOwnPropertyDescriptor(document, 'visibilityState')
          try {
            Object.defineProperty(document, 'hidden', { configurable: true, get: () => true })
            Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' })
            document.dispatchEvent(new Event('visibilitychange'))
          } finally {
            if (origHidden) Object.defineProperty(document, 'hidden', origHidden)
            else Object.defineProperty(document, 'hidden', { configurable: true, get: () => false })
            if (origVis) Object.defineProperty(document, 'visibilityState', origVis)
            else Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'visible' })
          }
        },
      },
      { name: 'pagehide', fire: () => { window.dispatchEvent(new Event('pagehide')) } },
      { name: 'popstate', fire: () => { window.dispatchEvent(new Event('popstate')) } },
      { name: 'scroll', fire: () => { container.dispatchEvent(new Event('scroll', { bubbles: false })) } },
      { name: 'resize', fire: () => { window.dispatchEvent(new Event('resize')) } },
    ]

    for (const [idx, tc] of triggerCases.entries()) {
      removeWindowSpy.mockClear()
      removeDocSpy.mockClear()
      fireEvent.pointerDown(holdBtn, { button: 0, pointerId: idx + 20, isPrimary: true })
      expect(holdBtn.className).toContain('holding')
      act(() => { vi.advanceTimersByTime(400) })
      act(() => { tc.fire() })
      expect(holdBtn.className).not.toContain('holding')

      expect(removeDocSpy.mock.calls.some(([type]) => type === 'visibilitychange')).toBe(true)
      expect(removeWindowSpy.mock.calls.some(([type]) => type === 'pagehide')).toBe(true)
      expect(removeWindowSpy.mock.calls.some(([type]) => type === 'popstate')).toBe(true)
      expect(removeWindowSpy.mock.calls.some(([type, , capture]) => (
        type === 'scroll'
        && (capture === true || (typeof capture === 'object' && capture !== null && (capture as { capture?: boolean }).capture === true))
      ))).toBe(true)
      expect(removeWindowSpy.mock.calls.some(([type]) => type === 'resize')).toBe(true)

      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await Promise.resolve()
      })
      expect(writes).toBe(0)
    }
  })
})

describe('OnCallRoster — Round-1 proactive ceremony hardening (Classes 1–7)', () => {
  it('Class 1: guards every .contains() with instanceof Node, preserves 100% capture-flag symmetry, and tears down leak-free on unmount', async () => {
    const writes: Array<ReturnType<typeof deferred>> = []
    mockStandardReads({
      roster: UNCONFIGURED_ROSTER,
      manual: EMPTY_MANUAL,
      onWrite: () => {
        const d = deferred()
        writes.push(d)
        return d.promise
      },
    })

    const activeWindow = new Map<string, number>()
    const activeDoc = new Map<string, number>()
    const keyOf = (type: string, fn: unknown, opts: unknown) => {
      const cap = typeof opts === 'boolean'
        ? opts
        : Boolean(opts && typeof opts === 'object' && (opts as { capture?: boolean }).capture)
      return `${type}::${cap ? 'cap' : 'bub'}::${String(fn)}`
    }
    const origWinAdd = window.addEventListener.bind(window)
    const origWinRem = window.removeEventListener.bind(window)
    const origDocAdd = document.addEventListener.bind(document)
    const origDocRem = document.removeEventListener.bind(document)

    const winAddSpy = vi.spyOn(window, 'addEventListener').mockImplementation((type, fn, opts) => {
      const k = keyOf(type, fn, opts)
      activeWindow.set(k, (activeWindow.get(k) || 0) + 1)
      return origWinAdd(type, fn as EventListenerOrEventListenerObject, opts)
    })
    const winRemSpy = vi.spyOn(window, 'removeEventListener').mockImplementation((type, fn, opts) => {
      const k = keyOf(type, fn, opts)
      const prev = activeWindow.get(k) || 0
      if (prev <= 1) activeWindow.delete(k)
      else activeWindow.set(k, prev - 1)
      return origWinRem(type, fn as EventListenerOrEventListenerObject, opts)
    })
    const docAddSpy = vi.spyOn(document, 'addEventListener').mockImplementation((type, fn, opts) => {
      const k = keyOf(type, fn, opts)
      activeDoc.set(k, (activeDoc.get(k) || 0) + 1)
      return origDocAdd(type, fn as EventListenerOrEventListenerObject, opts)
    })
    const docRemSpy = vi.spyOn(document, 'removeEventListener').mockImplementation((type, fn, opts) => {
      const k = keyOf(type, fn, opts)
      const prev = activeDoc.get(k) || 0
      if (prev <= 1) activeDoc.delete(k)
      else activeDoc.set(k, prev - 1)
      return origDocRem(type, fn as EventListenerOrEventListenerObject, opts)
    })

    const { container, unmount } = renderPanel()
    await openRosterForm()
    vi.useFakeTimers()

    fillValidRoster({ primaryRef: 'oncall-c1', primaryEndpoint: '+12015550142' })
    const holdBtn = screen.getByRole('button', { name: /hold to save on-call roster/i })

    // Non-Node EventTarget relatedTarget on .confirmstep blur MUST NOT throw and MUST close cleanly
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step = container.querySelector('.confirmstep') as HTMLElement
    expect(step).toBeTruthy()
    const nonNodeTarget = new EventTarget()
    expect(nonNodeTarget instanceof Node).toBe(false)
    const blurEv = new FocusEvent('focusout', { bubbles: true, relatedTarget: nonNodeTarget })
    expect(() => {
      act(() => { step.dispatchEvent(blurEv) })
    }).not.toThrow()
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Track listeners added by HoldToSign during active hold + committed release + unmount
    activeWindow.clear()
    activeDoc.clear()
    winAddSpy.mockClear()
    winRemSpy.mockClear()
    docAddSpy.mockClear()
    docRemSpy.mockClear()

    const cancelRafSpy = vi.spyOn(globalThis, 'cancelAnimationFrame')

    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 11, isPrimary: true })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(writes).toHaveLength(1)

    // Non-Node target (window) pointerup while unified watcher is armed MUST NOT throw
    expect(() => {
      act(() => {
        window.dispatchEvent(new PointerEvent('pointerup', { pointerId: 11, isPrimary: true }))
      })
    }).not.toThrow()

    // Also open a fresh hold on unmount after 409 settles so unmount tears down active hold + rAF
    await act(async () => {
      writes[0].resolve(json({ detail: 'c1 refusal' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 12, isPrimary: true })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    fireEvent.pointerUp(holdBtn, { pointerId: 12, isPrimary: true })

    unmount()
    expect(cancelRafSpy).toHaveBeenCalled()
    expect([...activeWindow.keys()]).toEqual([])
    expect([...activeDoc.keys()]).toEqual([])
  })

  it('Class 2: single unified pointer-release watcher treats disabled-button ancestor-retargeted pointerup as on-button within 12px fuzz (and off-button beyond 12px) and handles aborted holds', async () => {
    const writes: Array<ReturnType<typeof deferred>> = []
    mockStandardReads({
      roster: UNCONFIGURED_ROSTER,
      manual: EMPTY_MANUAL,
      onWrite: () => {
        const d = deferred()
        writes.push(d)
        return d.promise
      },
    })

    const { container } = renderPanel()
    await openRosterForm()
    vi.useFakeTimers()

    fillValidRoster({ primaryRef: 'oncall-c2', primaryEndpoint: '+12015550142' })
    const holdBtn = screen.getByRole('button', { name: /hold to save on-call roster/i }) as HTMLButtonElement
    const actRow = holdBtn.closest('.actrow') as HTMLElement
    expect(actRow).toBeTruthy()
    expect(actRow.contains(holdBtn)).toBe(true)

    vi.spyOn(holdBtn, 'getBoundingClientRect').mockReturnValue({
      left: 100, top: 100, right: 220, bottom: 144, width: 120, height: 44, x: 100, y: 100,
      toJSON: () => ({}),
    } as DOMRect)

    // Subcase A: disabled-button ancestor-retargeted pointerup WITHIN 12px fuzz (230 = right + 10 <= 12)
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 21, isPrimary: true, clientX: 150, clientY: 120 })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(writes).toHaveLength(1)
    expect(holdBtn.disabled).toBe(true)

    fireEvent.pointerUp(actRow, { pointerId: 21, isPrimary: true, clientX: 230, clientY: 140 })
    // Fast 409 settles in same frame (0ms timer advance — rAF has not fired yet)
    await act(async () => {
      writes[0].resolve(json({ detail: 'c2 retarget inside fuzz' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(holdBtn.disabled).toBe(false)
    // Same-frame trailing compat click MUST be absorbed
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()
    // Next-frame assistive click MUST open .confirmstep
    act(() => { vi.advanceTimersByTime(20) })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: /^cancel$/i }))
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Subcase B: disabled-button ancestor-retargeted pointerup BEYOND 12px fuzz (250 = right + 30 > 12)
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 22, isPrimary: true, clientX: 150, clientY: 120 })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(writes).toHaveLength(2)
    expect(holdBtn.disabled).toBe(true)

    fireEvent.pointerUp(actRow, { pointerId: 22, isPrimary: true, clientX: 250, clientY: 140 })
    await act(async () => {
      writes[1].resolve(json({ detail: 'c2 retarget outside fuzz' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })
    // Off-button release armed NO suppression -> even same-frame click opens .confirmstep immediately
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: /^cancel$/i }))
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Subcase C: aborted hold (draft change mid-hold while finger stays down) uses the SAME unified watcher
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 23, isPrimary: true, clientX: 150, clientY: 120 })
    act(() => { vi.advanceTimersByTime(300) })
    fireEvent.change(screen.getByLabelText(/primary seat ref/i), { target: { value: 'oncall-c2b' } })
    expect(holdBtn.className).not.toContain('holding')
    // Finger lifts > 450ms later on enabled button -> trailing compat click absorbed
    act(() => { vi.advanceTimersByTime(600) })
    fireEvent.pointerUp(holdBtn, { pointerId: 23, isPrimary: true, clientX: 150, clientY: 120 })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()
  })

  it('Class 3: gates .confirmstep dismissal strictly on instance inFlight and closes pre-flight .confirmstep immediately when peer sending becomes true', async () => {
    const writes: Array<ReturnType<typeof deferred>> = []
    mockStandardReads({
      roster: UNCONFIGURED_ROSTER,
      manual: EMPTY_MANUAL,
      onWrite: () => {
        const d = deferred()
        writes.push(d)
        return d.promise
      },
    })

    function DualScopeHarness() {
      const store = useSeatMemory('dean-rivera')
      return (
        <Drafts.Provider value={store}>
          <div data-testid="peer-a"><OnCallRoster seat={SEAT_A} now={FIXED_NOW} /></div>
          <div data-testid="peer-b"><OnCallRoster seat={SEAT_A} now={FIXED_NOW} /></div>
        </Drafts.Provider>
      )
    }

    render(<DualScopeHarness />)
    const peerA = screen.getByTestId('peer-a')
    const peerB = screen.getByTestId('peer-b')

    await within(peerA).findByRole('button', { name: /set on-call roster/i })
    await within(peerB).findByRole('button', { name: /set on-call roster/i })
    fireEvent.click(within(peerA).getByRole('button', { name: /set on-call roster/i }))
    fireEvent.click(within(peerB).getByRole('button', { name: /set on-call roster/i }))

    // Shared drafts fill both forms
    fireEvent.change(within(peerA).getByLabelText(/primary seat ref/i), { target: { value: 'oncall-c3' } })
    fireEvent.change(within(peerA).getByLabelText(/primary sms endpoint/i), { target: { value: '+12015550142' } })
    vi.useFakeTimers()

    // Open pre-flight .confirmstep on Peer A (keeping focus in Peer A)
    fireEvent.keyDown(within(peerA).getByRole('button', { name: /hold to save on-call roster/i }), { key: 'Enter' })
    expect(peerA.querySelector('.confirmstep')).toBeTruthy()

    // Peer B commits via 900ms pointer hold (does not blur Peer A's .confirmstep):
    // shared `sending` becomes true while Peer A's own `inFlight` is false ->
    // Peer A's pre-flight .confirmstep MUST close immediately!
    const peerBHold = within(peerB).getByRole('button', { name: /hold to save on-call roster/i })
    fireEvent.pointerDown(peerBHold, { button: 0, pointerId: 31, isPrimary: true })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(writes).toHaveLength(1)
    expect(peerA.querySelector('.confirmstep')).toBeNull()

    await act(async () => {
      writes[0].resolve(json({ detail: 'peer conflict 1' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })

    // Meanwhile, Peer B's OWN in-flight .confirmstep stays mounted and blocks Escape/blur/Cancel mid-flight
    fireEvent.keyDown(peerBHold, { key: 'Enter' })
    const peerBStep = peerB.querySelector('.confirmstep') as HTMLElement
    expect(peerBStep).toBeTruthy()
    const peerBConfirm = within(peerBStep).getByRole('button', { name: /confirm: save on-call roster/i })
    fireEvent.click(peerBConfirm)
    expect(writes).toHaveLength(2)
    expect(peerB.querySelector('.confirmstep')).toBeTruthy()

    fireEvent.keyDown(peerBStep, { key: 'Escape' })
    fireEvent.blur(peerBStep, { relatedTarget: null })
    expect(peerB.querySelector('.confirmstep')).toBeTruthy()

    await act(async () => {
      writes[1].resolve(json({ detail: 'peer conflict 2' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(peerB.querySelector('.confirmstep')).toBeNull()
  })

  it('Class 4: preserves BOTH timed 450ms COMPAT_CLICK_MS AND active single-frame rAF suppression (suppressClickUntil === 0) across draftKey, seatEpoch, and remount without leaking', async () => {
    const writes: Array<ReturnType<typeof deferred>> = []
    mockStandardReads({
      roster: UNCONFIGURED_ROSTER,
      manual: EMPTY_MANUAL,
      onWrite: () => {
        const d = deferred()
        writes.push(d)
        return d.promise
      },
    })

    const holdStore = createHoldToSignStore()
    function RemountHarness({ seat, show, storeOverride }: { seat: typeof SEAT_A; show: boolean; storeOverride: HoldToSignStore }) {
      const store = useSeatMemory('shared-c4')
      return (
        <Drafts.Provider value={store}>
          {show ? <OnCallRoster seat={seat} holdStore={storeOverride} now={FIXED_NOW} /> : null}
        </Drafts.Provider>
      )
    }

    const { container, rerender } = render(<RemountHarness seat={SEAT_A} show={true} storeOverride={holdStore} />)
    await openRosterForm()
    vi.useFakeTimers()

    fillValidRoster({ primaryRef: 'oncall-c4', primaryEndpoint: '+12015550142' })
    let holdBtn = screen.getByRole('button', { name: /hold to save on-call roster/i })

    // Subcase A: timed 450ms touch suppression preserved across draftKey change AND remount
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 41, isPrimary: true, pointerType: 'touch' })
    act(() => { vi.advanceTimersByTime(300) })
    fireEvent.pointerUp(holdBtn, { pointerId: 41, isPrimary: true, pointerType: 'touch' }) // aborted >=250ms hold arms timed 450ms suppression
    // Change draftKey immediately
    fireEvent.change(screen.getByLabelText(/primary seat ref/i), { target: { value: 'oncall-c4-edit' } })
    act(() => { vi.advanceTimersByTime(50) })
    // Remount under same parent HoldToSignStore within 450ms
    rerender(<RemountHarness seat={SEAT_A} show={false} storeOverride={holdStore} />)
    rerender(<RemountHarness seat={SEAT_A} show={true} storeOverride={holdStore} />)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    holdBtn = screen.getByRole('button', { name: /hold to save on-call roster/i })
    // Trailing compat click within 450ms MUST STILL be absorbed after draftKey + remount!
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Subcase B: active single-frame rAF suppression (suppressClickUntil === 0) preserved across
    // draftKey change AND remount (with cancelAnimationFrame on click consumption / dispose -> zero rAF leak!)
    const cancelRafSpy = vi.spyOn(globalThis, 'cancelAnimationFrame')
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 42, isPrimary: true, pointerType: 'mouse' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(writes).toHaveLength(1)
    // Pointer lifts on disabled button -> arms single-frame rAF suppression (suppressClickUntil === 0)
    fireEvent.pointerUp(holdBtn, { pointerId: 42, isPrimary: true, pointerType: 'mouse' })
    await act(async () => {
      writes[0].resolve(json({ detail: 'c4 fast 409' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })
    // Mutate draftKey AND unmount+remount in the same frame (before rAF fires!)
    fireEvent.change(screen.getByLabelText(/primary seat ref/i), { target: { value: 'oncall-c4-raf' } })
    cancelRafSpy.mockClear()
    rerender(<RemountHarness seat={SEAT_A} show={false} storeOverride={holdStore} />)
    rerender(<RemountHarness seat={SEAT_A} show={true} storeOverride={holdStore} />)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    holdBtn = screen.getByRole('button', { name: /hold to save on-call roster/i })
    // Same-frame trailing compat click MUST be absorbed after remount and cancel the pending rAF!
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()
    expect(cancelRafSpy).toHaveBeenCalled()

    // Subcase C: single-frame rAF suppression preserved across seatEpoch switch (Seat A -> Seat B)
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 43, isPrimary: true, pointerType: 'mouse' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(writes).toHaveLength(2)
    fireEvent.pointerUp(holdBtn, { pointerId: 43, isPrimary: true, pointerType: 'mouse' })
    await act(async () => {
      writes[1].resolve(json({ detail: 'c4 seat switch 409' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })
    // Switch seatEpoch (Seat A -> Seat B) in the same frame
    rerender(<RemountHarness seat={SEAT_B} show={true} storeOverride={holdStore} />)
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
    })
    holdBtn = screen.getByRole('button', { name: /hold to save on-call roster/i })
    // Same-frame trailing compat click MUST be absorbed on Seat B!
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()
    // After next frame (rAF clears), fresh assistive click opens .confirmstep cleanly
    act(() => { vi.advanceTimersByTime(20) })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    holdStore.dispose()
  })

  it('Class 5: checks rectShifted/pointMoved (> 4px SHIFT_TOLERANCE_PX) on < 250ms release (window pointerup, button pointerup, touchEnd) and enforces multi-touch primary/secondary isolation', async () => {
    let writes = 0
    mockStandardReads({
      roster: UNCONFIGURED_ROSTER,
      manual: EMPTY_MANUAL,
      onWrite: async () => {
        writes += 1
        return json(CONFIGURED_ROSTER)
      },
    })

    const { container } = renderPanel()
    await openRosterForm()
    vi.useFakeTimers()

    fillValidRoster({ primaryRef: 'oncall-c5', primaryEndpoint: '+12015550142' })
    const holdBtn = screen.getByRole('button', { name: /hold to save on-call roster/i })

    let currentRect = { left: 100, top: 100, right: 220, bottom: 144, width: 120, height: 44 }
    vi.spyOn(holdBtn, 'getBoundingClientRect').mockImplementation(() => ({
      ...currentRect, x: currentRect.left, y: currentRect.top, toJSON: () => ({}),
    } as DOMRect))

    // 1. < 250ms button.onPointerUp with rectShifted (+5px > SHIFT_TOLERANCE_PX=4) -> click absorbed
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 51, isPrimary: true, clientX: 150, clientY: 120 })
    act(() => { vi.advanceTimersByTime(80) })
    currentRect = { ...currentRect, top: currentRect.top + SHIFT_TOLERANCE_PX + 1, bottom: currentRect.bottom + SHIFT_TOLERANCE_PX + 1 }
    fireEvent.pointerUp(holdBtn, { pointerId: 51, isPrimary: true, clientX: 150, clientY: 120 })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()

    // 2. < 250ms onWindowPointerUp with pointMoved (+5px > 4px) -> click absorbed
    currentRect = { left: 100, top: 100, right: 220, bottom: 144, width: 120, height: 44 }
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 52, isPrimary: true, clientX: 150, clientY: 120 })
    act(() => { vi.advanceTimersByTime(80) })
    act(() => {
      window.dispatchEvent(new PointerEvent('pointerup', {
        pointerId: 52, isPrimary: true, clientX: 150 + SHIFT_TOLERANCE_PX + 1, clientY: 120, bubbles: true,
      }))
    })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()

    // 3. < 250ms button.onTouchEnd with pointMoved (+5px > 4px) -> click absorbed
    fireEvent.touchStart(holdBtn, {
      touches: [{ identifier: 53, clientX: 150, clientY: 120 }],
      changedTouches: [{ identifier: 53, clientX: 150, clientY: 120 }],
    })
    act(() => { vi.advanceTimersByTime(80) })
    fireEvent.touchEnd(holdBtn, {
      touches: [],
      changedTouches: [{ identifier: 53, clientX: 150, clientY: 120 + SHIFT_TOLERANCE_PX + 1 }],
    })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()

    // 4. < 250ms release within tolerance (<= 4px) -> click OPENS .confirmstep!
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 54, isPrimary: true, clientX: 150, clientY: 120 })
    act(() => { vi.advanceTimersByTime(80) })
    fireEvent.pointerUp(holdBtn, { pointerId: 54, isPrimary: true, clientX: 150 + SHIFT_TOLERANCE_PX, clientY: 120 })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: /^cancel$/i }))
    expect(container.querySelector('.confirmstep')).toBeNull()

    // 5. Multi-touch: primary finger lift ends primary hold EVEN IF secondary finger remains down
    fireEvent.touchStart(holdBtn, {
      touches: [{ identifier: 61, clientX: 150, clientY: 120 }],
      changedTouches: [{ identifier: 61, clientX: 150, clientY: 120 }],
    })
    expect(holdBtn.className).toContain('holding')
    fireEvent.touchStart(holdBtn, {
      touches: [{ identifier: 61, clientX: 150, clientY: 120 }, { identifier: 62, clientX: 170, clientY: 120 }],
      changedTouches: [{ identifier: 62, clientX: 170, clientY: 120 }],
    })
    act(() => { vi.advanceTimersByTime(400) })
    // Primary finger 61 lifts while secondary finger 62 stays in touches -> MUST end primary hold!
    fireEvent.touchEnd(holdBtn, {
      touches: [{ identifier: 62, clientX: 170, clientY: 120 }],
      changedTouches: [{ identifier: 61, clientX: 150, clientY: 120 }],
    })
    expect(holdBtn.className).not.toContain('holding')
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(writes).toBe(0)

    // 6. Multi-touch: secondary finger lift/cancel keeps primary hold ALIVE until HOLD_MS commits
    fireEvent.touchStart(holdBtn, {
      touches: [{ identifier: 71, clientX: 150, clientY: 120 }],
      changedTouches: [{ identifier: 71, clientX: 150, clientY: 120 }],
    })
    fireEvent.touchStart(holdBtn, {
      touches: [{ identifier: 71, clientX: 150, clientY: 120 }, { identifier: 72, clientX: 170, clientY: 120 }],
      changedTouches: [{ identifier: 72, clientX: 170, clientY: 120 }],
    })
    act(() => { vi.advanceTimersByTime(300) })
    fireEvent.touchEnd(holdBtn, {
      touches: [{ identifier: 71, clientX: 150, clientY: 120 }],
      changedTouches: [{ identifier: 72, clientX: 170, clientY: 120 }],
    })
    fireEvent.touchCancel(holdBtn, {
      touches: [{ identifier: 71, clientX: 150, clientY: 120 }],
      changedTouches: [{ identifier: 72, clientX: 170, clientY: 120 }],
    })
    expect(holdBtn.className).toContain('holding')
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS - 300)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(writes).toBe(1)
  })

  it('Class 6: .confirmstep onContextMenu clears step-pointer state and calls closeStep(false), while stray pointerCancel/touchCancel without stepPointerDown are ignored', async () => {
    mockStandardReads({ roster: UNCONFIGURED_ROSTER, manual: EMPTY_MANUAL })
    const { container } = renderPanel()
    await openRosterForm()

    fillValidRoster({ primaryRef: 'oncall-c6', primaryEndpoint: '+12015550142' })
    const holdBtn = screen.getByRole('button', { name: /hold to save on-call roster/i })

    // Open .confirmstep -> stray pointerCancel and touchCancel when !stepPointerDown MUST be ignored
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    let step = container.querySelector('.confirmstep') as HTMLElement
    expect(step).toBeTruthy()
    fireEvent.pointerCancel(step, { pointerId: 1, isPrimary: true })
    fireEvent.touchCancel(step, { changedTouches: [{ identifier: 1 }] })
    expect(container.querySelector('.confirmstep')).toBeTruthy()

    // Real pointerDown then pointerCancel inside .confirmstep closes step
    fireEvent.pointerDown(step, { button: 0, pointerId: 81, isPrimary: true })
    fireEvent.pointerCancel(step, { pointerId: 81, isPrimary: true })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Real touchStart then touchCancel inside .confirmstep closes step
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    step = container.querySelector('.confirmstep') as HTMLElement
    fireEvent.touchStart(step, { changedTouches: [{ identifier: 82 }] })
    fireEvent.touchCancel(step, { changedTouches: [{ identifier: 82 }] })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // onContextMenu on .confirmstep clears step-pointer state and closes step (without stealing focus)
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    step = container.querySelector('.confirmstep') as HTMLElement
    fireEvent.pointerDown(step, { button: 0, pointerId: 83, isPrimary: true })
    fireEvent.contextMenu(step)
    expect(container.querySelector('.confirmstep')).toBeNull()
  })

  it('Class 7: symmetric isEnterKey/isSpaceKey (Enter, NumpadEnter, Space, Spacebar, macOS NBSP) call preventDefault() on both holdBtn and Confirm', async () => {
    const writes: Array<ReturnType<typeof deferred>> = []
    mockStandardReads({
      roster: UNCONFIGURED_ROSTER,
      manual: EMPTY_MANUAL,
      onWrite: () => {
        const d = deferred()
        writes.push(d)
        return d.promise
      },
    })

    const { container } = renderPanel()
    await openRosterForm()
    vi.useFakeTimers()

    fillValidRoster({ primaryRef: 'oncall-c7', primaryEndpoint: '+12015550142' })
    const holdBtn = screen.getByRole('button', { name: /hold to save on-call roster/i })

    // 1. NumpadEnter on holdBtn calls preventDefault() and opens .confirmstep
    const numpadOnHold = new KeyboardEvent('keydown', { key: 'Enter', code: 'NumpadEnter', bubbles: true, cancelable: true })
    act(() => { holdBtn.dispatchEvent(numpadOnHold) })
    expect(numpadOnHold.defaultPrevented).toBe(true)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: /^cancel$/i }))
    expect(container.querySelector('.confirmstep')).toBeNull()

    // 2. Spacebar, Space & macOS NBSP (\u00a0) on holdBtn call preventDefault() and start/commit hold
    for (const evInit of [
      { key: 'Spacebar', code: 'Space' },
      { key: '\u00a0', code: 'Space' },
      { key: 'Space', code: 'Space' },
    ]) {
      const before = writes.length
      const downEv = new KeyboardEvent('keydown', { ...evInit, bubbles: true, cancelable: true })
      act(() => { holdBtn.dispatchEvent(downEv) })
      expect(downEv.defaultPrevented).toBe(true)
      expect(holdBtn.className).toContain('holding')
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await Promise.resolve()
      })
      expect(writes).toHaveLength(before + 1)
      const upEv = new KeyboardEvent('keyup', { ...evInit, bubbles: true, cancelable: true })
      act(() => { holdBtn.dispatchEvent(upEv) })
      expect(upEv.defaultPrevented).toBe(true)
      await act(async () => {
        writes[before].resolve(json({ detail: 'c7 refusal to stay open' }, 409))
        await Promise.resolve()
        await Promise.resolve()
      })
    }

    // 3. Enter & NumpadEnter commit on keydown; Space, Spacebar, and macOS NBSP preventDefault on
    //    both keydown and keyup and commit on keyup (native button semantics in holdToSign.ts)
    for (const evInit of [
      { key: 'Enter', code: 'Enter' },
      { key: 'Enter', code: 'NumpadEnter' },
    ]) {
      fireEvent.keyDown(holdBtn, { key: 'Enter' })
      const confirmBtn = within(container.querySelector('.confirmstep') as HTMLElement)
        .getByRole('button', { name: /confirm: save on-call roster/i })
      const before = writes.length
      const downEv = new KeyboardEvent('keydown', { ...evInit, bubbles: true, cancelable: true })
      act(() => { confirmBtn.dispatchEvent(downEv) })
      expect(downEv.defaultPrevented).toBe(true)
      expect(writes).toHaveLength(before + 1)
      await act(async () => {
        writes[before].resolve(json({ detail: 'c7 confirm refusal' }, 409))
        await Promise.resolve()
        await Promise.resolve()
      })
      expect(container.querySelector('.confirmstep')).toBeNull()
    }
    for (const evInit of [
      { key: ' ', code: 'Space' },
      { key: 'Spacebar', code: 'Space' },
      { key: '\u00a0', code: 'Space' },
    ]) {
      fireEvent.keyDown(holdBtn, { key: 'Enter' })
      const confirmBtn = within(container.querySelector('.confirmstep') as HTMLElement)
        .getByRole('button', { name: /confirm: save on-call roster/i })
      const before = writes.length
      const downEv = new KeyboardEvent('keydown', { ...evInit, bubbles: true, cancelable: true })
      act(() => { confirmBtn.dispatchEvent(downEv) })
      expect(downEv.defaultPrevented).toBe(true)
      expect(writes).toHaveLength(before)
      const upEv = new KeyboardEvent('keyup', { ...evInit, bubbles: true, cancelable: true })
      act(() => { confirmBtn.dispatchEvent(upEv) })
      expect(upEv.defaultPrevented).toBe(true)
      expect(writes).toHaveLength(before + 1)
      await act(async () => {
        writes[before].resolve(json({ detail: 'c7 confirm refusal' }, 409))
        await Promise.resolve()
        await Promise.resolve()
      })
      expect(container.querySelector('.confirmstep')).toBeNull()
    }
  })
})

describe('OnCallRoster — Pre-Attack cures (P1 store-change manual re-fetch, P2 safeId hardening)', () => {
  it('P1: rerendering with a new DraftStore for the same seat.handle re-fetches /api/console/pages/manual-required and renders live pages', async () => {
    let manualFetches = 0
    mockStandardReads({
      roster: CONFIGURED_ROSTER,
      manual: () => {
        manualFetches += 1
        return Promise.resolve(
          json({
            pages: [
              manualFetches === 1
                ? TWO_MANUAL_PAGES.pages[0]
                : TWO_MANUAL_PAGES.pages[1],
            ],
            prompt: PROMPT_TEXT,
          }),
        )
      },
    })

    const stableSessionEnd = () => {}
    function Host({ seatKey }: { seatKey: string }) {
      return (
        <WithMemory seatKey={seatKey} onSessionEnd={stableSessionEnd}>
          <OnCallRoster seat={SEAT_A} now={FIXED_NOW} />
        </WithMemory>
      )
    }

    const view = render(
      <SeatMemoryScope>
        <Host seatKey="campus-a|op-1|dean-rivera" />
      </SeatMemoryScope>,
    )

    await screen.findByText(new RegExp(PAGE_1))
    expect(manualFetches).toBe(1)

    // Switch DraftStore (new seatKey / tenant or session) while keeping the same seat.handle!
    view.rerender(
      <SeatMemoryScope>
        <Host seatKey="campus-b|op-1|dean-rivera" />
      </SeatMemoryScope>,
    )

    await waitFor(() => expect(manualFetches).toBe(2))
    await screen.findByText(new RegExp(PAGE_2))
    expect(screen.queryByText(new RegExp(PAGE_1))).toBeNull()
  })

  it('P2: safeId rejects whitespace ("page 1") and invisible-only ("\\u200b") page_id values closed', async () => {
    for (const badId of ['page 1', '\u200b']) {
      vi.restoreAllMocks()
      mockStandardReads({
        roster: CONFIGURED_ROSTER,
        manual: {
          pages: [
            {
              ...TWO_MANUAL_PAGES.pages[0],
              page_id: badId,
            },
          ],
          prompt: PROMPT_TEXT,
        },
      })

      const { container, unmount } = renderPanel()
      await screen.findByText(/revision 3/i)
      await waitFor(() => {
        expect(container.querySelector('.escrefused')).toBeTruthy()
      })
      expect(screen.getByText(/manual-required pages could not be read/i)).toBeTruthy()
      expect(screen.queryByRole('combobox')).toBeNull()
      unmount()
    }
  })

  it('dual-mount OnCallRoster panels rendering identical manual-required pages emit zero duplicate DOM IDs', async () => {
    mockStandardReads({ roster: CONFIGURED_ROSTER, manual: TWO_MANUAL_PAGES })

    function DualManualHarness() {
      const store = useSeatMemory('campus-a|op-1|dean-rivera')
      return (
        <Drafts.Provider value={store}>
          <div data-testid="mount-a"><OnCallRoster seat={SEAT_A} now={FIXED_NOW} /></div>
          <div data-testid="mount-b"><OnCallRoster seat={SEAT_A} now={FIXED_NOW} /></div>
        </Drafts.Provider>
      )
    }

    const { container } = render(
      <SeatMemoryScope>
        <DualManualHarness />
      </SeatMemoryScope>,
    )

    const mountA = screen.getByTestId('mount-a')
    const mountB = screen.getByTestId('mount-b')
    await within(mountA).findByText(/2 pages waiting for a manual path/i)
    await within(mountB).findByText(/2 pages waiting for a manual path/i)

    // Open reached input on both mounts so reachedId/reachedLabelId/reachedHintId are also rendered
    fireEvent.change(within(mountA).getByRole('combobox', { name: new RegExp(PAGE_1) }), {
      target: { value: 'reached' },
    })

    const ids = [...container.querySelectorAll('[id]')].map((el) => el.id)
    expect(ids.length).toBeGreaterThan(0)
    expect(new Set(ids).size).toBe(ids.length)
  })
})
