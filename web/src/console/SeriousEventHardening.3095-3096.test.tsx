// Issues 3095 & 3096: SeriousEvent HoldToSign hardening (right-click/contextmenu,
// modifier+Space, stale onCommit, latched held.current, Issue-961 .confirmstep
// interlocks & WCAG/Quiet Cockpit palette classes) and SeriousEvent + ThisSeat
// posture lifecycle (404/409 refresh, Refresh button + countdown/expiry timer,
// clear stale posture on re-read & !reading toggle, refusal overlay & sibling
// refusal clearing, Ruling-140 403 structured detail on both rail GETs, and
// deterministic focus restoration + polite role="status" confirmation).
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { Profiler, useLayoutEffect, type ReactNode } from 'react'

import { ConsoleShell } from './ConsoleShell'
import {
  HOLD_MS,
  SeriousEvent,
  type Seat,
  type SeriousEventPosture,
} from './SeriousEvent'
import { Drafts, SeatMemoryScope, useRefusal, useSeatMemory } from './session'

function SeatDraftHarness({ seatHandle, children }: { seatHandle: string | null; children: ReactNode }) {
  const store = useSeatMemory(seatHandle)
  return <Drafts.Provider value={store}>{children}</Drafts.Provider>
}

const APPROVER: Seat = {
  handle: 'dean-rivera',
  display_name: 'Dean Rivera',
}
const SHIELD_WHO = {
  operator_id: '00000000-0000-4000-8000-0000000000cc',
  handle: 'shield-officer',
  display_name: 'Shield Officer',
  tenant_id: '00000000-0000-4000-8000-000000000001',
  seat: 'Meridian Ridge University (synthetic) · Shield Officer',
}
const SHIELD_MSG = 'A shield seat handles record requests only and cannot read operational send posture (Ruling 140).'

const FIXED_NOW_MS = Date.parse('2026-12-14T10:30:00.000Z')
const FIXED_NOW = () => new Date(FIXED_NOW_MS)

const CAMPUS_WIDE_SEAT = {
  posture_scope: 'campus_wide' as const,
  may_activate_campus_wide: true,
  allowed_zones: [],
}

const INACTIVE_POSTURE: SeriousEventPosture = {
  active: false,
  campus_wide_active: false,
  automation_suspended: false,
  episodes: [],
  this_seat: CAMPUS_WIDE_SEAT,
}

const EP1_ID = '11111111-2222-4333-8444-555555555501'
const EP2_ID = '11111111-2222-4333-8444-555555555502'
const EP1_RENEWED_ID = '11111111-2222-4333-8444-555555555599'

const ACTIVE_CAMPUS_POSTURE: SeriousEventPosture = {
  active: true,
  campus_wide_active: true,
  automation_suspended: true,
  episodes: [
    {
      mode_id: EP1_ID,
      activated_by: 'dean-rivera',
      reason: 'Gas odor reported in Halvorsen Hall',
      scope_zone: null,
      activated_at: '2026-12-14T10:00:00.000Z',
      ttl_minutes: 60,
      expires_at: '2026-12-14T11:00:00.000Z',
      supersedes_mode_id: null,
    },
  ],
  this_seat: CAMPUS_WIDE_SEAT,
}

const ACTIVE_ZONED_POSTURE: SeriousEventPosture = {
  active: true,
  campus_wide_active: false,
  automation_suspended: false,
  episodes: [
    {
      mode_id: EP1_ID,
      activated_by: 'ops-lead',
      reason: 'Power outage in North Quad',
      scope_zone: 'north-quad',
      activated_at: '2026-12-14T10:15:00.000Z',
      ttl_minutes: 45,
      expires_at: '2026-12-14T11:00:00.000Z',
      supersedes_mode_id: null,
    },
    {
      mode_id: EP2_ID,
      activated_by: 'dean-rivera',
      reason: 'Steam line isolation near Cadwell Commons',
      scope_zone: 'cadwell-commons',
      activated_at: '2026-12-14T10:20:00.000Z',
      ttl_minutes: 30,
      expires_at: '2026-12-14T10:50:00.000Z',
      supersedes_mode_id: null,
    },
  ],
  this_seat: CAMPUS_WIDE_SEAT,
}

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function deferred<T>() {
  let resolve!: (v: T) => void
  let reject!: (e: unknown) => void
  const promise = new Promise<T>((res, rej) => {
    resolve = res
    reject = rej
  })
  return { promise, resolve, reject }
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('issue 3095 — SeriousEvent HoldToSign hardening', () => {
  it('ignores non-primary pointer buttons (right-click) and cancels active hold on contextmenu', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push(url)
        return jsonResponse(ACTIVE_CAMPUS_POSTURE)
      }
      return jsonResponse(INACTIVE_POSTURE)
    })

    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    fireEvent.click(await screen.findByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Checking right-click guard' },
    })
    const holdBtn = screen.getByRole('button', { name: /hold to activate serious-event mode/i })

    vi.useFakeTimers()
    // Right-click (button=2) must never arm hold timer
    fireEvent.pointerDown(holdBtn, { button: 2 })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS + 50); await Promise.resolve() })
    expect(posts).toHaveLength(0)

    // Left-click interrupted by contextmenu must cancel hold timer
    fireEvent.pointerDown(holdBtn, { button: 0 })
    act(() => { vi.advanceTimersByTime(HOLD_MS / 2) })
    fireEvent.contextMenu(holdBtn)
    await act(async () => { vi.advanceTimersByTime(HOLD_MS + 50); await Promise.resolve() })
    expect(posts).toHaveLength(0)
  })

  it('ignores modifier+Space (Ctrl/Alt/Meta/Shift) so shortcut chords never commit unattended', async () => {
    const posts: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push(url)
        return jsonResponse(ACTIVE_CAMPUS_POSTURE)
      }
      return jsonResponse(INACTIVE_POSTURE)
    })

    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    fireEvent.click(await screen.findByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Checking modifier space guard' },
    })
    const holdBtn = screen.getByRole('button', { name: /hold to activate serious-event mode/i })

    vi.useFakeTimers()
    for (const mod of [
      { ctrlKey: true },
      { altKey: true },
      { metaKey: true },
      { shiftKey: true },
    ]) {
      fireEvent.keyDown(holdBtn, { key: ' ', ...mod })
      await act(async () => { vi.advanceTimersByTime(HOLD_MS + 50); await Promise.resolve() })
      fireEvent.keyUp(holdBtn, { key: ' ' })
    }
    expect(posts).toHaveLength(0)
  })

  it('clears latched held.current on pointerLeave after a completed hold so next click immediately opens confirmstep', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        return jsonResponse({ detail: 'refused for test' }, 503)
      }
      if (url.endsWith('/serious-event')) return jsonResponse(INACTIVE_POSTURE)
      throw new Error(`unexpected ${url}`)
    })

    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    fireEvent.click(await screen.findByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Testing dragged-off hold' },
    })
    const holdBtn = screen.getByRole('button', { name: /hold to activate serious-event mode/i })

    vi.useFakeTimers()
    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
    })
    // User drags off the button without releasing on it (no click event fires)
    fireEvent.pointerLeave(holdBtn)
    vi.useRealTimers()

    expect(await screen.findByText('refused for test')).toBeTruthy()

    // First click must open .confirmstep immediately (never swallowed by stale held.current)
    fireEvent.click(holdBtn)
    expect(screen.getByRole('group')).toBeTruthy()
  })

  it('closes .confirmstep on draftKey edit or !ready, styles Confirm (.fill) & Cancel (.quiet) with aria-describedby & scoped Cancel names, and blocks mid-flight Escape', async () => {
    const pendingPost = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') return pendingPost.promise
      if (url.endsWith('/serious-event')) return jsonResponse(ACTIVE_ZONED_POSTURE)
      throw new Error(`unexpected ${url}`)
    })

    const { container } = render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    await screen.findByText('active')

    // 1. Open ActivateForm: verify .confirmstep closes on reason/ttl/zone edit and !ready
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    const reasonIn = screen.getByLabelText(/why serious-event mode is needed/i)
    const ttlIn = screen.getByLabelText(/duration \(minutes\)/i)
    const zoneIn = screen.getByLabelText(/zone scope/i)
    fireEvent.change(reasonIn, { target: { value: 'Initial reason' } })
    const actHold = screen.getByRole('button', { name: /hold to activate serious-event mode/i })

    // Open confirmstep and check WCAG/palette attributes
    fireEvent.keyDown(actHold, { key: 'Enter' })
    let group = screen.getByRole('group')
    const wnote = actHold.closest('.actrow')!.querySelector('.wnote')!
    expect(wnote.id).toBeTruthy()
    expect(group.getAttribute('aria-describedby')).toBe(wnote.id)
    const actConfirm = within(group).getByRole('button', { name: /confirm:/i })
    const actCancel = within(group).getByRole('button', { name: /cancel/i })
    expect(actConfirm.className).toContain('fill')
    expect(actConfirm.getAttribute('aria-describedby')).toBe(wnote.id)
    expect(actCancel.className).toContain('quiet')

    // Editing valid reason (draftKey change) MUST close .confirmstep
    fireEvent.change(reasonIn, { target: { value: 'Edited reason' } })
    expect(screen.queryByRole('group')).toBeNull()

    // Reopen and edit valid TTL -> MUST close .confirmstep
    fireEvent.keyDown(actHold, { key: 'Enter' })
    expect(screen.getByRole('group')).toBeTruthy()
    fireEvent.change(ttlIn, { target: { value: '90' } })
    expect(screen.queryByRole('group')).toBeNull()

    // Reopen and edit valid zone -> MUST close .confirmstep
    fireEvent.keyDown(actHold, { key: 'Enter' })
    expect(screen.getByRole('group')).toBeTruthy()
    fireEvent.change(zoneIn, { target: { value: 'south-quad' } })
    expect(screen.queryByRole('group')).toBeNull()

    // Reopen and make !ready -> MUST close .confirmstep
    fireEvent.keyDown(actHold, { key: 'Enter' })
    expect(screen.getByRole('group')).toBeTruthy()
    fireEvent.change(reasonIn, { target: { value: '' } })
    expect(screen.queryByRole('group')).toBeNull()

    fireEvent.click(screen.getByRole('button', { name: /close form/i }))

    // 2. Multi-episode RenewForm & StandDownForm: episode-scoped Cancel accessible names & draftKey close
    const renewEp1 = screen.getByRole('button', { name: new RegExp(`north-quad.*${EP1_ID}.*renew`, 'i') })
    const standDownEp2 = screen.getByRole('button', { name: new RegExp(`cadwell-commons.*${EP2_ID}.*stand down`, 'i') })
    fireEvent.click(renewEp1)
    fireEvent.click(standDownEp2)

    const renewReason = screen.getByRole('textbox', {
      name: new RegExp(`north-quad.*${EP1_ID}.*why this window needs renewal`, 'i'),
    })
    fireEvent.change(renewReason, { target: { value: 'Extending north quad window' } })
    const renewHold = screen.getByRole('button', {
      name: new RegExp(`north-quad.*${EP1_ID}.*hold to renew`, 'i'),
    })
    fireEvent.keyDown(renewHold, { key: 'Enter' })
    const renewGroup = screen.getByRole('group', {
      name: new RegExp(`north-quad.*${EP1_ID}.*confirm: renew`, 'i'),
    })
    const renewCancel = within(renewGroup).getByRole('button', {
      name: new RegExp(`north-quad.*${EP1_ID}.*cancel`, 'i'),
    })
    expect(renewCancel.className).toContain('quiet')

    // 3. Mid-flight Escape on .confirmstep must NOT dismiss or drop focus to document.body; Cancel disabled while sending
    const renewConfirm = within(renewGroup).getByRole('button', { name: /confirm:/i }) as HTMLButtonElement
    fireEvent.click(renewConfirm)
    await waitFor(() => {
      expect(renewConfirm.disabled).toBe(true)
      expect((renewCancel as HTMLButtonElement).disabled).toBe(true)
    })
    fireEvent.keyDown(renewGroup, { key: 'Escape' })
    expect(
      container.querySelector('.confirmstep'),
      'Escape mid-flight dismissed .confirmstep instead of blocking while inFlight',
    ).toBeTruthy()

    // Settle with transient 503 refusal -> .confirmstep closes and restores focus to renewHold
    await act(async () => {
      pendingPost.resolve(jsonResponse({ detail: 'refused mid-flight' }, 503))
      await Promise.resolve()
      await Promise.resolve()
    })
    await waitFor(() => {
      expect(screen.getByText('refused mid-flight')).toBeTruthy()
      expect(container.querySelector('.confirmstep')).toBeNull()
      expect(document.activeElement).toBe(renewHold)
    })
  })

  it('uses latest onCommit closure via ref and cancels hold if draft fields change mid-hold', async () => {
    const bodies: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        bodies.push(JSON.parse(String(init.body)))
        return jsonResponse(ACTIVE_CAMPUS_POSTURE)
      }
      if (url.endsWith('/serious-event')) return jsonResponse(INACTIVE_POSTURE)
      throw new Error(`unexpected ${url}`)
    })

    const { rerender } = render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    fireEvent.click(await screen.findByRole('button', { name: /activate serious-event mode/i }))
    const reasonIn = screen.getByLabelText(/why serious-event mode is needed/i)
    fireEvent.change(reasonIn, { target: { value: 'Initial mid-hold reason' } })
    const holdBtn = screen.getByRole('button', { name: /hold to activate serious-event mode/i })

    vi.useFakeTimers()
    // Start hold, then edit reason mid-hold -> draftKey changes and cancels hold (0 stale POSTs!)
    fireEvent.pointerDown(holdBtn, { button: 0 })
    act(() => { vi.advanceTimersByTime(HOLD_MS / 2) })
    fireEvent.change(reasonIn, { target: { value: 'Updated mid-hold reason' } })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await Promise.resolve() })
    expect(bodies).toHaveLength(0)

    // Start fresh hold, re-render parent with updated seat display_name mid-hold -> completes cleanly with latest closure
    fireEvent.pointerDown(holdBtn, { button: 0 })
    act(() => { vi.advanceTimersByTime(HOLD_MS / 2) })
    rerender(
      <main className="console">
        <SeriousEvent
          seat={{ handle: APPROVER.handle, display_name: 'Dean Rivera (Updated)' }}
          reading
          now={FIXED_NOW}
        />
      </main>,
    )
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS / 2 + 10)
      await Promise.resolve()
      await Promise.resolve()
    })
    vi.useRealTimers()

    expect(bodies).toEqual([{
      reason: 'Updated mid-hold reason',
      ttl_minutes: 60,
      scope_zone: null,
    }])
  })
})

describe('issue 3096 — SeriousEvent & ThisSeat lifecycle, 403/404/409, timers, and focus', () => {
  it('triggers fresh posture GET on HTTP 404/409 across Activate, Renew, and Stand-down while preserving refusal message', async () => {
    let getCount = 0
    let currentPosture: SeriousEventPosture = ACTIVE_CAMPUS_POSTURE
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (!init?.method && url.endsWith('/serious-event')) {
        getCount += 1
        return jsonResponse(currentPosture)
      }
      if (init?.method === 'POST' && url.endsWith('/activate')) {
        return jsonResponse({ detail: 'campus-wide episode already active' }, 409)
      }
      if (init?.method === 'POST' && url.endsWith('/renew')) {
        // Episode disappeared on server (404)
        currentPosture = INACTIVE_POSTURE
        return jsonResponse({ detail: 'episode already stood down before renew' }, 404)
      }
      if (init?.method === 'POST' && url.endsWith('/stand-down')) {
        currentPosture = INACTIVE_POSTURE
        return jsonResponse({ detail: 'episode already expired before stand-down' }, 409)
      }
      throw new Error(`unexpected ${init?.method || 'GET'} ${url}`)
    })

    render(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={APPROVER.handle}>
          <main className="console">
            <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )
    await screen.findByText('active')
    expect(getCount).toBe(1)

    // Activate 409 -> triggers GET #2 and preserves refusal message
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Checking 409 refresh' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to activate/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))
    await waitFor(() => expect(getCount).toBe(2))
    expect(await screen.findByText('campus-wide episode already active')).toBeTruthy()

    // Renew 404 (episode gone) -> triggers GET #3 (transitions to inactive!) AND preserves 404 refusal!
    fireEvent.click(screen.getByRole('button', { name: /renew$/i }))
    fireEvent.change(screen.getByLabelText(/why this window needs renewal/i), {
      target: { value: 'Checking 404 refresh' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to renew/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))
    await waitFor(() => expect(getCount).toBe(3))
    expect(await screen.findByText('inactive')).toBeTruthy()
    expect(screen.getByText('episode already stood down before renew')).toBeTruthy()
  })

  it('triggers fresh posture GET on StandDown 409 while preserving refusal message', async () => {
    let getCount = 0
    let currentPosture: SeriousEventPosture = ACTIVE_CAMPUS_POSTURE
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (!init?.method && url.endsWith('/serious-event')) {
        getCount += 1
        return jsonResponse(currentPosture)
      }
      if (init?.method === 'POST' && url.endsWith('/stand-down')) {
        currentPosture = INACTIVE_POSTURE
        return jsonResponse({ detail: 'episode already stood down by another seat' }, 409)
      }
      throw new Error(`unexpected ${init?.method || 'GET'} ${url}`)
    })

    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    await screen.findByText('active')
    expect(getCount).toBe(1)

    fireEvent.click(screen.getByRole('button', { name: /stand down$/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode can stand down/i), {
      target: { value: 'Checking stand-down 409 refresh' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to stand down/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))

    await waitFor(() => expect(getCount).toBe(2))
    expect(await screen.findByText('inactive')).toBeTruthy()
    expect(screen.getByText('episode already stood down by another seat')).toBeTruthy()
  })

  it('provides a quiet Refresh button, ticks remaining minutes live, auto-refreshes on expiry, and cleans up timers on unmount', async () => {
    vi.useFakeTimers({ now: FIXED_NOW_MS })
    let getCount = 0
    const shortEpisode: SeriousEventPosture = {
      active: true,
      campus_wide_active: true,
      automation_suspended: true,
      episodes: [
        {
          ...ACTIVE_CAMPUS_POSTURE.episodes[0],
          ttl_minutes: 5,
          activated_at: '2026-12-14T10:28:00.000Z',
          expires_at: '2026-12-14T10:33:00.000Z', // 3 minutes from FIXED_NOW
        },
      ],
      this_seat: CAMPUS_WIDE_SEAT,
    }
    vi.spyOn(globalThis, 'fetch').mockImplementation(async () => {
      getCount += 1
      if (getCount <= 2) return jsonResponse(shortEpisode)
      return jsonResponse(INACTIVE_POSTURE)
    })

    const { unmount } = render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading />
      </main>,
    )
    await act(async () => { await Promise.resolve(); await Promise.resolve() })
    expect(screen.getByText(/3m left/)).toBeTruthy()
    expect(getCount).toBe(1)

    // Quiet Refresh button triggers a fresh GET
    const refreshBtn = screen.getByRole('button', { name: /refresh/i })
    expect(refreshBtn.className).toContain('quiet')
    fireEvent.click(refreshBtn)
    await act(async () => { await Promise.resolve(); await Promise.resolve() })
    expect(getCount).toBe(2)

    // Advance 1 minute -> countdown updates live from 3m left to 2m left
    await act(async () => { vi.advanceTimersByTime(60_000) })
    expect(screen.getByText(/2m left/)).toBeTruthy()

    // Advance past expiry (another 2m+) -> automatically re-reads posture and transitions to inactive!
    await act(async () => {
      vi.advanceTimersByTime(135_000)
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(getCount).toBe(3)
    expect(screen.getByText('inactive')).toBeTruthy()

    // Zero leaked timers on unmount
    unmount()
    expect(vi.getTimerCount()).toBe(0)
  })

  it('clears stale armed episodes during re-read and resets state cleanly when reading toggles false', async () => {
    const secondGet = deferred<Response>()
    let getCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async () => {
      getCount += 1
      if (getCount === 1) return jsonResponse(ACTIVE_CAMPUS_POSTURE)
      if (getCount === 2) return secondGet.promise
      return jsonResponse(INACTIVE_POSTURE)
    })

    const { rerender } = render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    expect(await screen.findByText(EP1_ID)).toBeTruthy()

    // Click Refresh -> while second GET is pending, stale armed episode MUST be cleared immediately
    fireEvent.click(screen.getByRole('button', { name: /refresh/i }))
    expect(screen.queryByText(EP1_ID)).toBeNull()
    expect(screen.queryByRole('button', { name: /renew/i })).toBeNull()

    await act(async () => {
      secondGet.resolve(jsonResponse(ACTIVE_CAMPUS_POSTURE))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(await screen.findByText(EP1_ID)).toBeTruthy()

    // Open ActivateForm, then toggle reading -> false -> true: activating must reset cleanly
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    expect(screen.getByLabelText(/why serious-event mode is needed/i)).toBeTruthy()

    rerender(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading={false} now={FIXED_NOW} />
      </main>,
    )
    rerender(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    expect(await screen.findByText('inactive')).toBeTruthy()
    expect(screen.queryByLabelText(/why serious-event mode is needed/i)).toBeNull()
  })

  it('scopes activateRefused inside posture, clears it on Close form, and clears sibling EpisodeItem refusals when toggling or closing', async () => {
    let getFail = false
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (!init?.method && url.endsWith('/serious-event')) {
        return getFail
          ? new Response('server error', { status: 500 })
          : jsonResponse(ACTIVE_CAMPUS_POSTURE)
      }
      if (init?.method === 'POST' && url.endsWith('/activate')) {
        return jsonResponse({ detail: 'activate refused detail' }, 503)
      }
      if (init?.method === 'POST' && url.endsWith('/renew')) {
        return jsonResponse({ detail: 'renew refused detail' }, 503)
      }
      if (init?.method === 'POST' && url.endsWith('/stand-down')) {
        return jsonResponse({ detail: 'stand-down refused detail' }, 503)
      }
      throw new Error(`unexpected ${url}`)
    })

    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    await screen.findByText('active')

    // 1. Trigger renewRefused, then switch to Stand down -> renewRefused MUST clear (no stacking!)
    fireEvent.click(screen.getByRole('button', { name: /renew$/i }))
    fireEvent.change(screen.getByLabelText(/why this window needs renewal/i), {
      target: { value: 'Renew attempt' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to renew/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))
    expect(await screen.findByText('renew refused detail')).toBeTruthy()

    fireEvent.click(screen.getByRole('button', { name: /stand down$/i }))
    expect(screen.queryByText('renew refused detail')).toBeNull()

    // Trigger standDownRefused, then click Close form -> standDownRefused MUST clear
    fireEvent.change(screen.getByLabelText(/why serious-event mode can stand down/i), {
      target: { value: 'Stand down attempt' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to stand down/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))
    expect(await screen.findByText('stand-down refused detail')).toBeTruthy()

    fireEvent.click(screen.getByRole('button', { name: /close form/i }))
    expect(screen.queryByText('stand-down refused detail')).toBeNull()

    // 2. Trigger activateRefused -> closing ActivateForm clears it
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Activate attempt' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to activate/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))
    expect(await screen.findByText('activate refused detail')).toBeTruthy()

    fireEvent.click(screen.getByRole('button', { name: /close form/i }))
    expect(screen.queryByText('activate refused detail')).toBeNull()

    // 3. Trigger activateRefused again, then Refresh fails 500 -> activateRefused must NOT overlay could not read
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Activate attempt two' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to activate/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))
    expect(await screen.findByText('activate refused detail')).toBeTruthy()

    getFail = true
    fireEvent.click(screen.getByRole('button', { name: /refresh/i }))
    expect(await screen.findByText('could not read')).toBeTruthy()
    expect(screen.queryByText('activate refused detail')).toBeNull()
  })

  it('records presented activateRefused and staleRefusal synchronously on DOM commit so Refresh in the commit-to-passive-effect window clears them without prematurely clearing on seat switch', async () => {
    const ACTIVATE_ROUTE = '/api/console/send-posture/serious-event/activate'
    let getFail = false
    let getDeferred: ((r: Response) => void) | null = null
    let holdGet = false
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (!init?.method && url.endsWith('/serious-event')) {
        if (holdGet) {
          return await new Promise<Response>((resolve) => { getDeferred = resolve })
        }
        return getFail
          ? new Response('server error', { status: 500 })
          : jsonResponse(ACTIVE_CAMPUS_POSTURE)
      }
      if (init?.method === 'POST' && url.endsWith('/activate')) {
        return jsonResponse({ detail: 'activate refused detail' }, 503)
      }
      if (init?.method === 'POST' && url.endsWith('/renew')) {
        return jsonResponse({ detail: 'episode already closed' }, 409)
      }
      throw new Error(`unexpected ${url}`)
    })

    // Leg 1: Refresh clicked in commit-to-passive-effect window right after activateRefused commits
    let armActivateClick = false
    function ActivateCommitProbe() {
      const [activateRefused] = useRefusal(ACTIVATE_ROUTE)
      useLayoutEffect(() => {
        if (armActivateClick && activateRefused === 'activate refused detail') {
          armActivateClick = false
          getFail = true
          const refreshBtn = screen.getByRole('button', { name: /refresh/i })
          refreshBtn.click()
        }
      }, [activateRefused])
      return null
    }

    const view = render(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={APPROVER.handle}>
          <main className="console">
            <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
            <ActivateCommitProbe />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )
    await screen.findByText('active')

    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Commit-window activate refusal check' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to activate/i }))
    armActivateClick = true
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))
    expect(await screen.findByText('could not read')).toBeTruthy()
    expect(screen.queryByText('activate refused detail')).toBeNull()
    view.unmount()

    // Leg 2: Refresh clicked on DOM-commit MutationObserver microtask right after staleRefusal renders on re-read
    getFail = false
    let staleClicked = false
    const view2 = render(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={APPROVER.handle}>
          <main className="console">
            <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )
    await screen.findByText('active')
    const observer = new MutationObserver(() => {
      if (!staleClicked && view2.container.textContent?.includes('episode already closed')) {
        staleClicked = true
        observer.disconnect()
        getFail = true
        screen.getByRole('button', { name: /refresh/i }).click()
      }
    })
    observer.observe(view2.container, { childList: true, subtree: true, characterData: true })
    fireEvent.click(screen.getByRole('button', { name: /renew$/i }))
    fireEvent.change(screen.getByLabelText(/why this window needs renewal/i), {
      target: { value: 'Commit-window stale refusal check' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to renew/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))
    await waitFor(() => expect(staleClicked).toBe(true))
    expect(await screen.findByText('could not read')).toBeTruthy()
    expect(screen.queryByText('episode already closed')).toBeNull()
    observer.disconnect()
    view2.unmount()

    // Leg 3 (negative control): switching seats while previous seat's posture is still committed
    // must NOT prematurely mark the incoming seat's persisted refusal as presented before its GET resolves
    getFail = false
    holdGet = false
    const SEAT_B: Seat = { handle: 'r-okafor', display_name: 'R. Okafor' }
    let seatBStore: ReturnType<typeof useSeatMemory> = null
    function CaptureSeatBStore() {
      seatBStore = useSeatMemory(SEAT_B.handle)
      return null
    }
    const storeHost = render(
      <SeatMemoryScope>
        <CaptureSeatBStore />
      </SeatMemoryScope>,
    )
    expect(seatBStore).not.toBeNull()
    seatBStore!.setRefusal(
      'serious-event:stale-refusal',
      JSON.stringify({ modeId: EP1_ID, kind: 'renew', message: 'seat-b persisted refusal' }),
    )

    const view3 = render(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={APPROVER.handle}>
          <main className="console">
            <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )
    await screen.findByText('active')

    // Switch to SEAT_B with SEAT_B's GET held in flight, then unmount before SEAT_B's posture loads:
    // SEAT_B's unseen staleRefusal must NOT have been marked presented and wiped on unmount!
    holdGet = true
    view3.rerender(
      <Drafts.Provider value={seatBStore}>
        <main className="console">
          <SeriousEvent seat={SEAT_B} reading now={FIXED_NOW} />
        </main>
      </Drafts.Provider>,
    )
    await waitFor(() => expect(getDeferred).not.toBeNull())
    view3.unmount()
    expect(seatBStore!.refusal('serious-event:stale-refusal')).toContain('seat-b persisted refusal')

    // Re-mounting SEAT_B and settling GET displays SEAT_B's refusal intact
    holdGet = false
    getDeferred = null
    const view4 = render(
      <Drafts.Provider value={seatBStore}>
        <main className="console">
          <SeriousEvent seat={SEAT_B} reading now={FIXED_NOW} />
        </main>
      </Drafts.Provider>,
    )
    expect(await screen.findByText('seat-b persisted refusal')).toBeTruthy()
    view4.unmount()
    storeHost.unmount()
  })

  it('takes focus to the posture heading for a Refresh pressed at the commit that shows the posture, before its passive effects', async () => {
    const secondRead = deferred<Response>()
    const fetchSpy = vi.spyOn(globalThis, 'fetch')
      .mockResolvedValueOnce(jsonResponse(INACTIVE_POSTURE))
      .mockReturnValueOnce(secondRead.promise)

    // The Profiler reports inside the commit, before its passive effects.
    let pressed = false
    function pressAtCommit() {
      const button = screen.queryByRole<HTMLButtonElement>('button', { name: 'Refresh' })
      if (pressed || !button || button.disabled) return
      pressed = true
      button.focus()
      button.click()
    }
    await act(async () => {
      render(
        <Profiler id="posture" onRender={pressAtCommit}>
          <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
        </Profiler>,
      )
    })
    expect(pressed).toBe(true)
    expect(fetchSpy).toHaveBeenCalledTimes(2)
    expect(screen.queryByText('inactive')).toBeNull()

    await act(async () => { secondRead.resolve(jsonResponse(INACTIVE_POSTURE)) })
    expect(screen.getByText('inactive')).toBeTruthy()
    expect(document.activeElement).toBe(screen.getByText('Serious-event mode').closest('.kv'))
  })

  it('surfaces Ruling-140 403 structured detail.message with role="status" on BOTH SeriousEvent GET and ThisSeat GET instead of bare could not read', async () => {
    // 1. Standalone SeriousEvent GET 403 structured detail
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      jsonResponse({ detail: { code: 'shield_seat', message: SHIELD_MSG } }, 403),
    )
    const { unmount } = render(
      <main className="console">
        <SeriousEvent seat={{ handle: SHIELD_WHO.handle, display_name: SHIELD_WHO.display_name }} reading now={FIXED_NOW} />
      </main>,
    )
    const status = await screen.findByRole('status')
    expect(status.textContent).toBe(SHIELD_MSG)
    expect(screen.queryByText('could not read')).toBeNull()
    unmount()
    vi.restoreAllMocks()

    // 2. Full ConsoleShell ThisSeat: BOTH /send-posture and /send-posture/serious-event return 403 shield_seat
    const sendsMsg = 'Shield seats handle record requests only and cannot read campus send posture.'
    const seMsg = 'Shield seats handle record requests only and cannot read serious-event mode posture.'
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      if (url.endsWith('/session/whoami')) return jsonResponse(SHIELD_WHO)
      if (url.endsWith('/send-posture')) {
        return jsonResponse({ detail: { code: 'shield_seat', message: sendsMsg } }, 403)
      }
      if (url.endsWith('/send-posture/serious-event')) {
        return jsonResponse({ detail: { code: 'shield_seat', message: seMsg } }, 403)
      }
      if (url.endsWith('/escalations')) return jsonResponse({ escalations: [] })
      if (url.endsWith('/quarantine')) return jsonResponse({ quarantined: [] })
      if (url.endsWith('/dispatch')) return jsonResponse({ pages: [], assignments: [], follow_ups: [] })
      if (url.endsWith('/appeals')) return jsonResponse({ appeals: [] })
      if (url.endsWith('/record-requests')) {
        return jsonResponse({ requests: [], floods: [], second_seat: true, reference_is: 'fictional' })
      }
      return jsonResponse({
        rows: [],
        total: 0,
        assist_banner: null,
        backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 },
      })
    })

    const { container } = render(
      <SeatMemoryScope>
        <ConsoleShell />
      </SeatMemoryScope>,
    )
    await waitFor(() => {
      const rail = container.querySelector('.railcard') as HTMLElement
      expect(rail).toBeTruthy()
      const statuses = [...rail.querySelectorAll('[role="status"]')].map((el) => el.textContent)
      expect(statuses).toContain(sendsMsg)
      expect(statuses).toContain(seMsg)
    })
    const rail = container.querySelector('.railcard') as HTMLElement
    expect(within(rail).queryByText('could not read')).toBeNull()
  })

  it('returns focus deterministically when closing Activate/Renew/StandDown forms and emits polite role="status" confirmation on commit', async () => {
    const renewedPosture: SeriousEventPosture = {
      ...ACTIVE_CAMPUS_POSTURE,
      episodes: [
        {
          ...ACTIVE_CAMPUS_POSTURE.episodes[0],
          mode_id: EP1_RENEWED_ID,
          supersedes_mode_id: EP1_ID,
          reason: 'Renewed window reason',
        },
      ],
    }

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (!init?.method && url.endsWith('/serious-event')) return jsonResponse(INACTIVE_POSTURE)
      if (init?.method === 'POST' && url.endsWith('/activate')) return jsonResponse(ACTIVE_CAMPUS_POSTURE)
      if (init?.method === 'POST' && url.endsWith('/renew')) return jsonResponse(renewedPosture)
      if (init?.method === 'POST' && url.endsWith('/stand-down')) return jsonResponse(INACTIVE_POSTURE)
      throw new Error(`unexpected ${url}`)
    })

    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    await screen.findByText('inactive')

    // 1. Open and Close ActivateForm -> focus returns to Activate toggle button (never document.body)
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.click(screen.getByRole('button', { name: /close form/i }))
    const activateToggle = screen.getByRole('button', { name: /activate serious-event mode/i })
    expect(document.activeElement).toBe(activateToggle)

    // 2. Commit Activate -> polite role="status" confirmation + focus not on document.body
    fireEvent.click(activateToggle)
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Gas odor confirmed' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to activate/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))
    await screen.findByText('active')
    const actStatus = await screen.findByRole('status')
    expect(actStatus.textContent).toMatch(/activated/i)
    expect(document.activeElement).not.toBe(document.body)

    // 3. Open and Close RenewForm -> focus returns to Renew toggle button
    const renewToggle = screen.getByRole('button', { name: /renew$/i })
    fireEvent.click(renewToggle)
    fireEvent.click(screen.getByRole('button', { name: /close form/i }))
    expect(document.activeElement).toBe(renewToggle)

    // 4. Open and Close StandDownForm -> focus returns to Stand down toggle button
    const standDownToggle = screen.getByRole('button', { name: /stand down$/i })
    fireEvent.click(standDownToggle)
    fireEvent.click(screen.getByRole('button', { name: /close form/i }))
    expect(document.activeElement).toBe(standDownToggle)

    // 5. Commit Renew -> polite role="status" confirmation + focus not on document.body
    fireEvent.click(renewToggle)
    fireEvent.change(screen.getByLabelText(/why this window needs renewal/i), {
      target: { value: 'Renewed window reason' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to renew/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))
    await screen.findByText(EP1_RENEWED_ID)
    const renewStatus = await screen.findByRole('status')
    expect(renewStatus.textContent).toMatch(/renewed/i)
    expect(document.activeElement).not.toBe(document.body)

    // 6. Commit Stand-down (episode disappears) -> polite role="status" confirmation + focus lands on status region (never document.body)
    fireEvent.click(screen.getByRole('button', { name: /stand down$/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode can stand down/i), {
      target: { value: 'All clear' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to stand down/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))
    await screen.findByText('inactive')
    const standDownStatus = await screen.findByRole('status')
    expect(standDownStatus.textContent).toMatch(/stood down/i)
    expect(document.activeElement).toBe(standDownStatus)
    expect(document.activeElement).not.toBe(document.body)
  })
})
