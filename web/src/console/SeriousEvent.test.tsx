/// <reference types="vite/client" />
import consoleShellCss from './console-shell.css?raw'
import './console-tokens.css'
import './console-shell.css'

import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import {
  DEFAULT_TTL_MINUTES,
  HOLD_MS,
  MAX_TTL_MINUTES,
  MIN_TTL_MINUTES,
  SeriousEvent,
  type Seat,
  type SeriousEventPosture,
} from './SeriousEvent'
import { Drafts, SeatMemoryScope, SessionEnds, useSeatMemory } from './session'
import type { ReactNode } from 'react'

function SeatDraftHarness({ seatHandle, children }: { seatHandle: string | null; children: ReactNode }) {
  const store = useSeatMemory(seatHandle)
  return <Drafts.Provider value={store}>{children}</Drafts.Provider>
}

const APPROVER: Seat = {
  handle: 'dean-rivera',
  display_name: 'Dean Rivera',
}

const FIXED_NOW = () => new Date('2026-12-14T10:30:00.000Z')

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

const ACTIVE_CAMPUS_POSTURE: SeriousEventPosture = {
  active: true,
  campus_wide_active: true,
  automation_suspended: true,
  episodes: [
    {
      mode_id: '11111111-2222-4333-8444-555555555501',
      activated_by: 'dean-rivera',
      reason: 'Gas odor reported in Halvorsen Hall; evacuating nearby buildings',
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
      mode_id: '11111111-2222-4333-8444-555555555502',
      activated_by: 'ops-lead',
      reason: 'Power outage in North Quad residence halls',
      scope_zone: 'north-quad',
      activated_at: '2026-12-14T10:15:00.000Z',
      ttl_minutes: 45,
      expires_at: '2026-12-14T11:00:00.000Z',
      supersedes_mode_id: null,
    },
    {
      mode_id: '11111111-2222-4333-8444-555555555503',
      activated_by: 'dean-rivera',
      reason: 'Steam line isolation near Cadwell Commons',
      scope_zone: 'cadwell-commons',
      activated_at: '2026-12-14T10:20:00.000Z',
      ttl_minutes: 30,
      expires_at: '2026-12-14T10:50:00.000Z',
      supersedes_mode_id: '11111111-2222-4333-8444-555555555500',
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

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('SeriousEvent — standing posture readout', () => {
  it('materializes nothing while reading is false', () => {
    const spy = vi.spyOn(globalThis, 'fetch')
    const { container } = render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading={false} now={FIXED_NOW} />
      </main>,
    )
    expect(spy).not.toHaveBeenCalled()
    expect(container.querySelector('.sebox')).toBeNull()
  })

  it('displays inactive standing posture and bounded ordinary-notice note', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(jsonResponse(INACTIVE_POSTURE))
    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    const value = await screen.findByText('inactive')
    expect(value).toBeTruthy()
    expect(screen.getByText(/ordinary notices stay bounded/i)).toBeTruthy()
    expect(screen.getByText(/5 to 240 minutes/i)).toBeTruthy()
    expect(screen.getByRole('button', { name: /activate serious-event mode/i })).toBeTruthy()
  })

  it('displays active campus-wide episode with bounds, expiry, remaining time, and automation suspension', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(jsonResponse(ACTIVE_CAMPUS_POSTURE))
    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    expect(await screen.findByText('active')).toBeTruthy()
    expect(screen.getByText(/automation suspended/i)).toBeTruthy()
    expect(screen.getByText('campus-wide')).toBeTruthy()
    expect(screen.getByText('11111111-2222-4333-8444-555555555501')).toBeTruthy()
    expect(screen.getByText('dean-rivera')).toBeTruthy()
    expect(screen.getByText(/Gas odor reported in Halvorsen Hall/)).toBeTruthy()
    expect(screen.getByText(/60 min/)).toBeTruthy()
    expect(screen.getByText(/30m left/)).toBeTruthy()
    expect(screen.getByText(/11:00 UTC/)).toBeTruthy()
  })

  it('displays multiple zoned episodes without claiming campus-wide automation suspension and keeps IDs unique', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(jsonResponse(ACTIVE_ZONED_POSTURE))
    const { container } = render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    expect(await screen.findByText('active')).toBeTruthy()
    expect(screen.queryByText(/campus automation suspended/i)).toBeNull()
    expect(screen.getByText('north-quad')).toBeTruthy()
    expect(screen.getByText('cadwell-commons')).toBeTruthy()
    expect(screen.getByText(/20m left/)).toBeTruthy()
    expect(screen.getByText('Supersedes')).toBeTruthy()
    expect(screen.queryByText('Chain')).toBeNull()
    expect(screen.getByText(/renews 11111111-2222-4333-8444-555555555500/i)).toBeTruthy()

    // Open both renew forms and verify no duplicate IDs in the DOM
    const renewButtons = screen.getAllByRole('button', { name: /renew/i })
    expect(renewButtons).toHaveLength(2)
    fireEvent.click(renewButtons[0])
    fireEvent.click(renewButtons[1])
    const ids = [...container.querySelectorAll('[id]')].map((el) => el.id)
    expect(new Set(ids).size).toBe(ids.length)
  })
})

describe('SeriousEvent — fail-closed read handling', () => {
  it.each([
    ['null payload', jsonResponse(null)],
    ['missing episodes array', jsonResponse({ active: false, campus_wide_active: false, automation_suspended: false })],
    ['active true with empty episodes', jsonResponse({ active: true, campus_wide_active: true, automation_suspended: true, episodes: [] })],
    ['active false with non-empty episodes', jsonResponse({ ...ACTIVE_CAMPUS_POSTURE, active: false })],
    ['malformed episode ttl', jsonResponse({ ...ACTIVE_CAMPUS_POSTURE, episodes: [{ ...ACTIVE_CAMPUS_POSTURE.episodes[0], ttl_minutes: 999 }] })],
    ['unparseable timestamp', jsonResponse({ ...ACTIVE_CAMPUS_POSTURE, episodes: [{ ...ACTIVE_CAMPUS_POSTURE.episodes[0], expires_at: 'not-a-date' }] })],
    ['automation_suspended false on campus-wide episode', jsonResponse({ ...ACTIVE_CAMPUS_POSTURE, automation_suspended: false })],
    ['automation_suspended true on zoned-only episodes', jsonResponse({ ...ACTIVE_ZONED_POSTURE, automation_suspended: true })],
    ['whitespace-only mode_id', jsonResponse({ ...ACTIVE_CAMPUS_POSTURE, episodes: [{ ...ACTIVE_CAMPUS_POSTURE.episodes[0], mode_id: '   ' }] })],
    ['duplicate mode_id across episodes', jsonResponse({
      ...ACTIVE_ZONED_POSTURE,
      episodes: [
        ACTIVE_ZONED_POSTURE.episodes[0],
        { ...ACTIVE_ZONED_POSTURE.episodes[1], mode_id: ACTIVE_ZONED_POSTURE.episodes[0].mode_id },
      ],
    })],
    ['500 non-JSON', new Response('upstream error', { status: 500 })],
    ['422 FastAPI list detail', jsonResponse({ detail: [{ loc: ['query'], msg: 'bad' }] }, 422)],
  ])('fails closed on %s without fabricating inactive or active state', async (_label, reply) => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(reply)
    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    const msg = await screen.findByText('could not read')
    expect(msg.className).toContain('warn')
    expect(screen.queryByText('inactive')).toBeNull()
    expect(screen.queryByText('active')).toBeNull()
    expect(document.body.textContent).not.toContain('[object Object]')
  })

  it('notifies SessionEnds when GET returns 401', async () => {
    const onEnd = vi.fn()
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      jsonResponse({ detail: 'this seat has no witnessed session' }, 401),
    )
    render(
      <main className="console">
        <SessionEnds.Provider value={onEnd}>
          <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
        </SessionEnds.Provider>
      </main>,
    )
    await screen.findByText('could not read')
    expect(onEnd).toHaveBeenCalledTimes(1)
  })
})

describe('SeriousEvent — client-side validation & Hold-to-Sign arming', () => {
  it('keeps Hold-to-Sign disarmed on invalid reasons, TTLs, and scope zones', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(jsonResponse(INACTIVE_POSTURE))
    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    fireEvent.click(await screen.findByRole('button', { name: /activate serious-event mode/i }))

    const reasonInput = screen.getByLabelText(/why serious-event mode is needed/i) as HTMLInputElement
    const ttlInput = screen.getByLabelText(/duration \(minutes\)/i) as HTMLInputElement
    const zoneInput = screen.getByLabelText(/zone scope/i) as HTMLInputElement
    const holdBtn = screen.getByRole('button', { name: /hold to activate serious-event mode/i }) as HTMLButtonElement

    expect(ttlInput.value).toBe(String(DEFAULT_TTL_MINUTES))
    expect(holdBtn.disabled).toBe(true)

    // Invisible / disallowed reasons must keep hold disarmed
    for (const badReason of [
      '   ',
      '\u200b',
      '\u200d\ufeff',
      '\u2800',
      '\ufe00',
      '\u3164',
      'line1\nline2',
      'spoof\u202etext',
      'a'.repeat(513),
    ]) {
      fireEvent.change(reasonInput, { target: { value: badReason } })
      expect(holdBtn.disabled).toBe(true)
    }

    // Valid reason arms with default TTL and empty (campus-wide) zone
    fireEvent.change(reasonInput, { target: { value: 'Confirmed gas leak at Halvorsen Hall' } })
    expect(holdBtn.disabled).toBe(false)

    // Invalid TTLs disarm
    for (const badTtl of ['', String(MIN_TTL_MINUTES - 1), String(MAX_TTL_MINUTES + 1), '60.5', '1e2', '-10', 'abc']) {
      fireEvent.change(ttlInput, { target: { value: badTtl } })
      expect(holdBtn.disabled).toBe(true)
    }
    fireEvent.change(ttlInput, { target: { value: '90' } })
    expect(holdBtn.disabled).toBe(false)

    // Invalid scope zones disarm
    for (const badZone of ['   ', 'north quad', 'bâtiment-1', 'z'.repeat(65)]) {
      fireEvent.change(zoneInput, { target: { value: badZone } })
      expect(holdBtn.disabled).toBe(true)
    }
    fireEvent.change(zoneInput, { target: { value: 'north-quad' } })
    expect(holdBtn.disabled).toBe(false)
  })
})

describe('SeriousEvent — Activate, Renew, Stand-down ceremonies & wire payloads', () => {
  it('activates via full HOLD_MS pointer hold, cancels on early release, and sends exact JSON body', async () => {
    const fetchMock = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/console/send-posture/serious-event' && !init?.method) {
        return jsonResponse(INACTIVE_POSTURE)
      }
      if (url === '/api/console/send-posture/serious-event/activate' && init?.method === 'POST') {
        return jsonResponse(ACTIVE_CAMPUS_POSTURE)
      }
      throw new Error(`unexpected fetch: ${init?.method || 'GET'} ${url}`)
    })

    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    fireEvent.click(await screen.findByRole('button', { name: /activate serious-event mode/i }))

    const reasonInput = screen.getByLabelText(/why serious-event mode is needed/i)
    const ttlInput = screen.getByLabelText(/duration \(minutes\)/i)
    const zoneInput = screen.getByLabelText(/zone scope/i)
    const holdBtn = screen.getByRole('button', { name: /hold to activate serious-event mode/i })

    // Keep exact text verbatim (including trailing space)
    fireEvent.change(reasonInput, { target: { value: 'Gas odor in Halvorsen Hall ' } })
    fireEvent.change(ttlInput, { target: { value: '60' } })
    fireEvent.change(zoneInput, { target: { value: '' } })

    vi.useFakeTimers()
    // Early release commits nothing
    fireEvent.pointerDown(holdBtn)
    act(() => { vi.advanceTimersByTime(HOLD_MS - 100) })
    fireEvent.pointerUp(holdBtn)
    expect(fetchMock).toHaveBeenCalledTimes(1)

    // Full hold commits POST
    fireEvent.pointerDown(holdBtn)
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    vi.useRealTimers()

    await screen.findByText('active')
    const postCall = fetchMock.mock.calls.find(
      ([u, i]) => String(u) === '/api/console/send-posture/serious-event/activate' && i?.method === 'POST',
    )
    expect(postCall).toBeTruthy()
    const [, init] = postCall!
    expect(init?.headers).toEqual({ 'Content-Type': 'application/json' })
    expect(JSON.parse(String(init?.body))).toEqual({
      reason: 'Gas odor in Halvorsen Hall ',
      ttl_minutes: 60,
      scope_zone: null,
    })
  })

  it('renews an active episode via Space-hold with exact { reason, ttl_minutes } payload', async () => {
    const modeId = ACTIVE_CAMPUS_POSTURE.episodes[0].mode_id
    const renewedPosture: SeriousEventPosture = {
      ...ACTIVE_CAMPUS_POSTURE,
      episodes: [
        {
          ...ACTIVE_CAMPUS_POSTURE.episodes[0],
          mode_id: '11111111-2222-4333-8444-555555555599',
          ttl_minutes: 90,
          activated_at: '2026-12-14T10:30:00.000Z',
          expires_at: '2026-12-14T12:00:00.000Z',
          reason: 'Evacuation perimeter still active per fire marshal',
          supersedes_mode_id: modeId,
        },
      ],
    }

    const fetchMock = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/console/send-posture/serious-event' && !init?.method) {
        return jsonResponse(ACTIVE_CAMPUS_POSTURE)
      }
      if (url === `/api/console/send-posture/serious-event/${modeId}/renew` && init?.method === 'POST') {
        return jsonResponse(renewedPosture)
      }
      throw new Error(`unexpected fetch: ${init?.method || 'GET'} ${url}`)
    })

    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    fireEvent.click(await screen.findByRole('button', { name: /renew/i }))

    const reasonInput = screen.getByLabelText(/why this window needs renewal/i)
    const ttlInput = screen.getByLabelText(/renewal duration \(minutes\)/i)
    const holdBtn = screen.getByRole('button', { name: /hold to renew serious-event mode/i })

    fireEvent.change(reasonInput, { target: { value: 'Evacuation perimeter still active per fire marshal' } })
    fireEvent.change(ttlInput, { target: { value: '90' } })

    vi.useFakeTimers()
    fireEvent.keyDown(holdBtn, { key: ' ' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    fireEvent.keyUp(holdBtn, { key: ' ' })
    vi.useRealTimers()

    expect(await screen.findByText('11111111-2222-4333-8444-555555555599')).toBeTruthy()
    expect(screen.getByText(/90m left/)).toBeTruthy()

    const postCall = fetchMock.mock.calls.find(
      ([u, i]) => String(u) === `/api/console/send-posture/serious-event/${modeId}/renew` && i?.method === 'POST',
    )
    expect(postCall).toBeTruthy()
    expect(JSON.parse(String(postCall![1]?.body))).toEqual({
      reason: 'Evacuation perimeter still active per fire marshal',
      ttl_minutes: 90,
    })
  })

  it('stands down an active episode via Enter two-press Confirm step (Escape cancels safely)', async () => {
    const modeId = ACTIVE_CAMPUS_POSTURE.episodes[0].mode_id
    const fetchMock = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/console/send-posture/serious-event' && !init?.method) {
        return jsonResponse(ACTIVE_CAMPUS_POSTURE)
      }
      if (url === `/api/console/send-posture/serious-event/${modeId}/stand-down` && init?.method === 'POST') {
        return jsonResponse(INACTIVE_POSTURE)
      }
      throw new Error(`unexpected fetch: ${init?.method || 'GET'} ${url}`)
    })

    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    fireEvent.click(await screen.findByRole('button', { name: /stand down/i }))

    const reasonInput = screen.getByLabelText(/why serious-event mode can stand down/i)
    const holdBtn = screen.getByRole('button', { name: /hold to stand down serious-event mode/i })
    fireEvent.change(reasonInput, { target: { value: 'Fire department cleared Halvorsen Hall' } })

    // Enter opens confirm step without committing
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const confirmGroup = screen.getByRole('group')
    expect(document.activeElement).toBe(confirmGroup)
    expect(fetchMock).toHaveBeenCalledTimes(1)

    // Escape closes confirm step and returns focus to hold button
    fireEvent.keyDown(confirmGroup, { key: 'Escape' })
    expect(screen.queryByRole('group')).toBeNull()
    expect(document.activeElement).toBe(holdBtn)
    expect(fetchMock).toHaveBeenCalledTimes(1)

    // Open again and click Confirm
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const confirmBtn = within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i })
    fireEvent.click(confirmBtn)

    await screen.findByText('inactive')
    const postCall = fetchMock.mock.calls.find(
      ([u, i]) => String(u) === `/api/console/send-posture/serious-event/${modeId}/stand-down` && i?.method === 'POST',
    )
    expect(postCall).toBeTruthy()
    expect(JSON.parse(String(postCall![1]?.body))).toEqual({
      reason: 'Fire department cleared Halvorsen Hall',
    })
  })
})

describe('SeriousEvent — 403/409/422 refusals & seat gating', () => {
  it('displays server 403/409 detail verbatim and handles 422 array detail without [object Object]', async () => {
    const postReplies: Response[] = [
      jsonResponse({ detail: 'shield seats cannot activate serious-event mode (Ruling 140)' }, 403),
      jsonResponse({ detail: 'serious-event mode renewal chain reached its cap of 3 renewals' }, 409),
      jsonResponse({ detail: [{ loc: ['body', 'reason'], msg: 'too short' }] }, 422),
    ]
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (!init?.method && url === '/api/console/send-posture/serious-event') {
        return jsonResponse(INACTIVE_POSTURE)
      }
      if (init?.method === 'POST') {
        const next = postReplies.shift()
        if (!next) throw new Error('no more mock replies')
        return next
      }
      throw new Error(`unexpected fetch: ${init?.method || 'GET'} ${url}`)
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
    fireEvent.click(await screen.findByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Emergency water main break' },
    })

    const triggerConfirm = async () => {
      const holdBtn = await screen.findByRole('button', { name: /hold to activate serious-event mode/i })
      fireEvent.click(holdBtn)
      const confirmBtn = within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i })
      fireEvent.click(confirmBtn)
    }

    await triggerConfirm()
    expect(await screen.findByText('shield seats cannot activate serious-event mode (Ruling 140)')).toBeTruthy()
    // Draft preserved on refusal
    expect((screen.getByLabelText(/why serious-event mode is needed/i) as HTMLTextAreaElement).value)
      .toBe('Emergency water main break')

    await triggerConfirm()
    expect(await screen.findByText('serious-event mode renewal chain reached its cap of 3 renewals')).toBeTruthy()
    // Draft preserved across 409 posture refresh
    expect((screen.getByLabelText(/why serious-event mode is needed/i) as HTMLTextAreaElement).value)
      .toBe('Emergency water main break')

    await triggerConfirm()
    await waitFor(() => {
      expect(screen.getByText(/422/)).toBeTruthy()
    })
    expect(document.body.textContent).not.toContain('[object Object]')
  })

  it('withholds controls when seat is null and surfaces server-enforced 403 refusals for signed-in non-approver / shield seats', async () => {
    const fetchMock = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/console/send-posture/serious-event' && !init?.method) {
        return jsonResponse(INACTIVE_POSTURE)
      }
      if (url === '/api/console/send-posture/serious-event/activate' && init?.method === 'POST') {
        return jsonResponse({ detail: 'shield seats cannot activate serious-event mode (Ruling 140)' }, 403)
      }
      throw new Error(`unexpected fetch: ${init?.method || 'GET'} ${url}`)
    })
    const { rerender, container } = render(
      <main className="console">
        <SeriousEvent seat={null} reading now={FIXED_NOW} />
      </main>,
    )
    expect(await screen.findByText(/asking is free; acting signs your name/i)).toBeTruthy()
    expect(screen.queryByRole('button', { name: /activate serious-event mode/i })).toBeNull()

    // Real /api/console/session/whoami carries handle + display_name (no roles field):
    // server enforces approver/shield exclusion and panel surfaces the 403 in .sebox .refused.
    rerender(
      <main className="console">
        <SeriousEvent
          seat={{ handle: 'shield-officer', display_name: 'Shield Officer' }}
          reading
          now={FIXED_NOW}
        />
      </main>,
    )
    fireEvent.click(await screen.findByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Checking shield seat server refusal' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to activate serious-event mode/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))
    expect(await screen.findByText('shield seats cannot activate serious-event mode (Ruling 140)')).toBeTruthy()
    expect(container.querySelector('.sebox .refused')?.textContent).toBe(
      'shield seats cannot activate serious-event mode (Ruling 140)',
    )
    expect(fetchMock).toHaveBeenCalledWith(
      '/api/console/send-posture/serious-event/activate',
      expect.objectContaining({ method: 'POST' }),
    )
  })
})

describe('SeriousEvent — WCAG 2.2 AA & axe-core accessibility', () => {
  it('passes axe-core with zero violations across inactive, open activate form, and active episode views', async () => {
    const fetchMock = vi.spyOn(globalThis, 'fetch').mockResolvedValue(jsonResponse(INACTIVE_POSTURE))
    const { container, unmount } = render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    await screen.findByText('inactive')
    expect((await axe.run(container)).violations).toEqual([])

    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    expect((await axe.run(container)).violations).toEqual([])
    expect(container.querySelector('.holdring')?.hasAttribute('data-safety-motion')).toBe(true)
    unmount()

    fetchMock.mockResolvedValue(jsonResponse(ACTIVE_CAMPUS_POSTURE))
    const activeView = render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    await screen.findByText('active')
    fireEvent.click(screen.getByRole('button', { name: /renew/i }))
    expect((await axe.run(activeView.container)).violations).toEqual([])
  })
})

describe('SeriousEvent — Finding 1: draft persistence of TTL and zone across remount', () => {
  it('preserves ActivateForm zone and TTL across unmount/remount under SeatMemoryScope and clears all on 200 OK', async () => {
    const fetchMock = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/console/send-posture/serious-event' && !init?.method) {
        return jsonResponse(INACTIVE_POSTURE)
      }
      if (url === '/api/console/send-posture/serious-event/activate' && init?.method === 'POST') {
        return jsonResponse(ACTIVE_ZONED_POSTURE)
      }
      throw new Error(`unexpected fetch: ${init?.method || 'GET'} ${url}`)
    })

    const { rerender } = render(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={APPROVER.handle}>
          <main className="console">
            <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )

    fireEvent.click(await screen.findByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Power outage in North Quad' },
    })
    fireEvent.change(screen.getByLabelText(/duration \(minutes\)/i), {
      target: { value: '15' },
    })
    fireEvent.change(screen.getByLabelText(/zone scope/i), {
      target: { value: 'north-quad' },
    })

    // Simulate navigating away to /emergency-help (SeriousEvent unmounts while SeatMemoryScope lives)
    rerender(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={APPROVER.handle}>
          <main className="console"><p>Emergency help</p></main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )

    // Return to /console (SeriousEvent remounts)
    rerender(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={APPROVER.handle}>
          <main className="console">
            <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )

    fireEvent.click(await screen.findByRole('button', { name: /activate serious-event mode/i }))
    const reasonInput = screen.getByLabelText(/why serious-event mode is needed/i) as HTMLTextAreaElement
    const ttlInput = screen.getByLabelText(/duration \(minutes\)/i) as HTMLInputElement
    const zoneInput = screen.getByLabelText(/zone scope/i) as HTMLInputElement
    expect(reasonInput.value).toBe('Power outage in North Quad')
    expect(ttlInput.value).toBe('15')
    expect(zoneInput.value).toBe('north-quad')

    // Confirm sends the preserved scoped payload, never silently widened to campus-wide / 60
    fireEvent.click(screen.getByRole('button', { name: /hold to activate serious-event mode/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))
    await screen.findByText('active')

    const postCall = fetchMock.mock.calls.find(
      ([u, i]) => String(u) === '/api/console/send-posture/serious-event/activate' && i?.method === 'POST',
    )
    expect(JSON.parse(String(postCall![1]?.body))).toEqual({
      reason: 'Power outage in North Quad',
      ttl_minutes: 15,
      scope_zone: 'north-quad',
    })

    // After 200 OK, all drafts (reason, ttl, zone) are cleared back to defaults
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    expect((screen.getByLabelText(/why serious-event mode is needed/i) as HTMLTextAreaElement).value).toBe('')
    expect((screen.getByLabelText(/duration \(minutes\)/i) as HTMLInputElement).value).toBe(String(DEFAULT_TTL_MINUTES))
    expect((screen.getByLabelText(/zone scope/i) as HTMLInputElement).value).toBe('')
  })

  it('keeps an explicitly cleared TTL empty and disarmed across remount instead of snapping back to 60', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async () => jsonResponse(INACTIVE_POSTURE))
    const { rerender } = render(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={APPROVER.handle}>
          <main className="console">
            <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )

    fireEvent.click(await screen.findByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Checking cleared ttl' },
    })
    fireEvent.change(screen.getByLabelText(/duration \(minutes\)/i), {
      target: { value: '' },
    })
    expect((screen.getByRole('button', { name: /hold to activate serious-event mode/i }) as HTMLButtonElement).disabled).toBe(true)

    rerender(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={APPROVER.handle}>
          <main className="console"><p>Away</p></main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )
    rerender(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={APPROVER.handle}>
          <main className="console">
            <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )

    fireEvent.click(await screen.findByRole('button', { name: /activate serious-event mode/i }))
    expect((screen.getByLabelText(/duration \(minutes\)/i) as HTMLInputElement).value).toBe('')
    expect((screen.getByRole('button', { name: /hold to activate serious-event mode/i }) as HTMLButtonElement).disabled).toBe(true)
  })

  it('preserves RenewForm TTL across remount under SeatMemoryScope', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async () => jsonResponse(ACTIVE_CAMPUS_POSTURE))
    const { rerender } = render(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={APPROVER.handle}>
          <main className="console">
            <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )

    fireEvent.click(await screen.findByRole('button', { name: /renew/i }))
    fireEvent.change(screen.getByLabelText(/why this window needs renewal/i), {
      target: { value: 'Perimeter check ongoing' },
    })
    fireEvent.change(screen.getByLabelText(/renewal duration \(minutes\)/i), {
      target: { value: '25' },
    })

    rerender(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={APPROVER.handle}>
          <main className="console"><p>Away</p></main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )
    rerender(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={APPROVER.handle}>
          <main className="console">
            <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )

    fireEvent.click(await screen.findByRole('button', { name: /renew/i }))
    expect((screen.getByLabelText(/why this window needs renewal/i) as HTMLTextAreaElement).value).toBe('Perimeter check ongoing')
    expect((screen.getByLabelText(/renewal duration \(minutes\)/i) as HTMLInputElement).value).toBe('25')
  })
})

describe('SeriousEvent — Finding 2: 200 OK with malformed body does not lie refused or keep stale posture', () => {
  it('re-reads authoritative posture on 200 OK malformed activate reply without claiming refusal', async () => {
    let getCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/console/send-posture/serious-event' && !init?.method) {
        getCount += 1
        return jsonResponse(getCount === 1 ? INACTIVE_POSTURE : ACTIVE_CAMPUS_POSTURE)
      }
      if (url === '/api/console/send-posture/serious-event/activate' && init?.method === 'POST') {
        return jsonResponse({ unexpected: true }, 200)
      }
      throw new Error(`unexpected fetch: ${init?.method || 'GET'} ${url}`)
    })

    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    fireEvent.click(await screen.findByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Gas odor confirmed' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to activate serious-event mode/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))

    expect(await screen.findByText('active')).toBeTruthy()
    expect(getCount).toBe(2)
    expect(document.body.textContent).not.toMatch(/was refused/i)
  })

  it('fails closed to could not read (never stale posture or refused) when follow-up GET after truncated 200 OK fails', async () => {
    const modeId = ACTIVE_CAMPUS_POSTURE.episodes[0].mode_id
    let getCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/console/send-posture/serious-event' && !init?.method) {
        getCount += 1
        if (getCount === 1) return jsonResponse(ACTIVE_CAMPUS_POSTURE)
        return new Response('upstream error', { status: 500 })
      }
      if (url === `/api/console/send-posture/serious-event/${modeId}/stand-down` && init?.method === 'POST') {
        return new Response('{"truncated":', { status: 200, headers: { 'Content-Type': 'application/json' } })
      }
      throw new Error(`unexpected fetch: ${init?.method || 'GET'} ${url}`)
    })

    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    fireEvent.click(await screen.findByRole('button', { name: /stand down/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode can stand down/i), {
      target: { value: 'All clear from fire marshal' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to stand down serious-event mode/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))

    expect(await screen.findByText('could not read')).toBeTruthy()
    expect(screen.queryByText('active')).toBeNull()
    expect(document.body.textContent).not.toMatch(/was refused/i)
  })
})

describe('SeriousEvent — Finding 3: distinct episode-scoped accessible names (Issue 1090)', () => {
  it('gives every multi-episode toggle, input, hold, and confirm control a unique episode-scoped accessible name', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(jsonResponse(ACTIVE_ZONED_POSTURE))
    const { container } = render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    await screen.findByText('active')

    const ep1Id = ACTIVE_ZONED_POSTURE.episodes[0].mode_id
    const ep2Id = ACTIVE_ZONED_POSTURE.episodes[1].mode_id

    const renewEp1 = screen.getByRole('button', { name: new RegExp(`north-quad.*${ep1Id}.*renew`, 'i') })
    const renewEp2 = screen.getByRole('button', { name: new RegExp(`cadwell-commons.*${ep2Id}.*renew`, 'i') })
    const standDownEp1 = screen.getByRole('button', { name: new RegExp(`north-quad.*${ep1Id}.*stand down`, 'i') })
    const standDownEp2 = screen.getByRole('button', { name: new RegExp(`cadwell-commons.*${ep2Id}.*stand down`, 'i') })
    expect(renewEp1).not.toBe(renewEp2)
    expect(standDownEp1).not.toBe(standDownEp2)

    fireEvent.click(renewEp1)
    fireEvent.click(standDownEp2)

    const renewReason = screen.getByRole('textbox', {
      name: new RegExp(`north-quad.*${ep1Id}.*why this window needs renewal`, 'i'),
    })
    const renewTtl = screen.getByRole('textbox', {
      name: new RegExp(`north-quad.*${ep1Id}.*renewal duration \\(minutes\\)`, 'i'),
    })
    const standDownReason = screen.getByRole('textbox', {
      name: new RegExp(`cadwell-commons.*${ep2Id}.*why serious-event mode can stand down`, 'i'),
    })
    expect(renewTtl).toBeTruthy()

    // Typing into the textbox must not change its accessible name or leak typed text into its name
    fireEvent.change(renewReason, { target: { value: 'Secret operator rationale' } })
    expect(screen.getByRole('textbox', {
      name: new RegExp(`north-quad.*${ep1Id}.*why this window needs renewal`, 'i'),
    })).toBe(renewReason)

    fireEvent.change(standDownReason, { target: { value: 'Steam line repaired' } })

    const renewHold = screen.getByRole('button', {
      name: new RegExp(`north-quad.*${ep1Id}.*hold to renew serious-event mode`, 'i'),
    })
    const standDownHold = screen.getByRole('button', {
      name: new RegExp(`cadwell-commons.*${ep2Id}.*hold to stand down serious-event mode`, 'i'),
    })

    fireEvent.keyDown(renewHold, { key: 'Enter' })
    const renewGroup = screen.getByRole('group', {
      name: new RegExp(`north-quad.*${ep1Id}.*confirm: renew serious-event mode`, 'i'),
    })
    expect(within(renewGroup).getByRole('button', {
      name: new RegExp(`north-quad.*${ep1Id}.*confirm: renew serious-event mode`, 'i'),
    })).toBeTruthy()

    fireEvent.keyDown(standDownHold, { key: 'Enter' })
    const standDownGroup = screen.getByRole('group', {
      name: new RegExp(`cadwell-commons.*${ep2Id}.*confirm: stand down serious-event mode`, 'i'),
    })
    expect(within(standDownGroup).getByRole('button', {
      name: new RegExp(`cadwell-commons.*${ep2Id}.*confirm: stand down serious-event mode`, 'i'),
    })).toBeTruthy()

    const renewClose = screen.getByRole('button', {
      name: new RegExp(`north-quad.*${ep1Id}.*close form`, 'i'),
    })
    const standDownClose = screen.getByRole('button', {
      name: new RegExp(`cadwell-commons.*${ep2Id}.*close form`, 'i'),
    })
    expect(renewClose).not.toBe(standDownClose)

    const ids = [...container.querySelectorAll('[id]')].map((el) => el.id)
    expect(new Set(ids).size).toBe(ids.length)
    expect((await axe.run(container)).violations).toEqual([])
  })
})

describe('SeriousEvent — Finding 4: standing refusals across remount & episode in-flight mutex', () => {
  it('disables both Renew and Stand down toggles while either POST is in flight (including across remount)', async () => {
    const modeId = ACTIVE_CAMPUS_POSTURE.episodes[0].mode_id
    let resolveRenew!: (r: Response) => void
    const renewPending = new Promise<Response>((resolve) => { resolveRenew = resolve })

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/console/send-posture/serious-event' && !init?.method) {
        return jsonResponse(ACTIVE_CAMPUS_POSTURE)
      }
      if (url === `/api/console/send-posture/serious-event/${modeId}/renew` && init?.method === 'POST') {
        return renewPending
      }
      throw new Error(`unexpected fetch: ${init?.method || 'GET'} ${url}`)
    })

    const { rerender } = render(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={APPROVER.handle}>
          <main className="console">
            <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )

    fireEvent.click(await screen.findByRole('button', { name: /renew/i }))
    fireEvent.change(screen.getByLabelText(/why this window needs renewal/i), {
      target: { value: 'Still evacuating' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to renew serious-event mode/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))

    await waitFor(() => {
      expect((screen.getByRole('button', { name: /stand down$/i }) as HTMLButtonElement).disabled).toBe(true)
      expect((screen.getByRole('button', { name: /renew$/i }) as HTMLButtonElement).disabled).toBe(true)
    })

    // Unmount and remount while POST .../renew is still in flight
    rerender(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={APPROVER.handle}>
          <main className="console"><p>Away</p></main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )
    rerender(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={APPROVER.handle}>
          <main className="console">
            <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )

    await screen.findByText('active')
    expect((screen.getByRole('button', { name: /renew/i }) as HTMLButtonElement).disabled).toBe(true)
    expect((screen.getByRole('button', { name: /stand down/i }) as HTMLButtonElement).disabled).toBe(true)

    await act(async () => {
      resolveRenew(jsonResponse({ detail: 'serious-event mode renewal chain reached its cap of 3 renewals' }, 409))
      await Promise.resolve()
    })

    // Refusal surfaces visibly even with the Renew form collapsed!
    expect(await screen.findByText('serious-event mode renewal chain reached its cap of 3 renewals')).toBeTruthy()
    expect((screen.getByRole('button', { name: /renew/i }) as HTMLButtonElement).disabled).toBe(false)
    expect((screen.getByRole('button', { name: /stand down/i }) as HTMLButtonElement).disabled).toBe(false)
  })

  it('surfaces an Activate 403 refusal settled while unmounted without reopening the form', async () => {
    let resolveActivate!: (r: Response) => void
    const activatePending = new Promise<Response>((resolve) => { resolveActivate = resolve })

    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/console/send-posture/serious-event' && !init?.method) {
        return jsonResponse(INACTIVE_POSTURE)
      }
      if (url === '/api/console/send-posture/serious-event/activate' && init?.method === 'POST') {
        return activatePending
      }
      throw new Error(`unexpected fetch: ${init?.method || 'GET'} ${url}`)
    })

    const { rerender } = render(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={APPROVER.handle}>
          <main className="console">
            <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )

    fireEvent.click(await screen.findByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Gas leak at Halvorsen Hall' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to activate serious-event mode/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))

    // Unmount while POST /activate is in flight
    rerender(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={APPROVER.handle}>
          <main className="console"><p>Away</p></main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )

    await act(async () => {
      resolveActivate(jsonResponse({ detail: 'shield seats cannot activate serious-event mode (Ruling 140)' }, 403))
      await Promise.resolve()
    })

    // Return to /console — form is collapsed, yet refusal is immediately visible
    rerender(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={APPROVER.handle}>
          <main className="console">
            <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )

    expect(await screen.findByText('shield seats cannot activate serious-event mode (Ruling 140)')).toBeTruthy()
  })
})

describe('SeriousEvent — Finding 5: HoldToSign Space-hold click & ready=false timer cancellation', () => {
  it('does not swallow the next mouse click to open Confirm after a refused Space-hold', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/console/send-posture/serious-event' && !init?.method) {
        return jsonResponse(INACTIVE_POSTURE)
      }
      if (url === '/api/console/send-posture/serious-event/activate' && init?.method === 'POST') {
        return jsonResponse({ detail: 'shield seats cannot activate serious-event mode (Ruling 140)' }, 403)
      }
      throw new Error(`unexpected fetch: ${init?.method || 'GET'} ${url}`)
    })

    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    fireEvent.click(await screen.findByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Power outage in North Quad' },
    })

    const holdBtn = screen.getByRole('button', { name: /hold to activate serious-event mode/i })
    vi.useFakeTimers()
    fireEvent.keyDown(holdBtn, { key: ' ' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    fireEvent.keyUp(holdBtn, { key: ' ' })
    vi.useRealTimers()

    expect(await screen.findByText('shield seats cannot activate serious-event mode (Ruling 140)')).toBeTruthy()

    // First click immediately opens the Confirm step instead of being swallowed
    fireEvent.click(holdBtn)
    expect(screen.getByRole('group')).toBeTruthy()
  })

  it('cancels an armed hold timer if ready flips false before HOLD_MS elapses', async () => {
    const fetchMock = vi.spyOn(globalThis, 'fetch').mockResolvedValue(jsonResponse(INACTIVE_POSTURE))
    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    fireEvent.click(await screen.findByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Gas leak in Halvorsen Hall' },
    })

    const ttlInput = screen.getByLabelText(/duration \(minutes\)/i)
    const holdBtn = screen.getByRole('button', { name: /hold to activate serious-event mode/i })

    vi.useFakeTimers()
    fireEvent.pointerDown(holdBtn)
    act(() => { vi.advanceTimersByTime(HOLD_MS - 200) })

    // Flip ready -> false while hold timer is armed
    fireEvent.change(ttlInput, { target: { value: '0' } })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    vi.useRealTimers()

    // Only the initial GET was called — no POST fired
    expect(fetchMock).toHaveBeenCalledTimes(1)
  })
})

describe('SeriousEvent — Side-Kick Round 1 regressions (CSS refusal voice & stale activate refusal clear)', () => {
  it('wires .console .sebox .refused into the shared amber refusal rule in console-shell.css', () => {
    const match = consoleShellCss.match(/\.console\s+\.sebox\s+\.refused\s*\{([^}]*)\}/s)
    expect(match).toBeTruthy()
    const body = match![1]
    expect(body).toContain('color: var(--warn-text)')
    expect(body).toContain('var(--fs-caption)')
  })

  it('clears a standing activate refusal once an active episode is stood down', async () => {
    const modeId = ACTIVE_CAMPUS_POSTURE.episodes[0].mode_id
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url === '/api/console/send-posture/serious-event' && !init?.method) {
        return jsonResponse(ACTIVE_CAMPUS_POSTURE)
      }
      if (url === '/api/console/send-posture/serious-event/activate' && init?.method === 'POST') {
        return jsonResponse({ detail: 'campus already has an active campus-wide episode' }, 409)
      }
      if (url === `/api/console/send-posture/serious-event/${modeId}/stand-down` && init?.method === 'POST') {
        return jsonResponse(INACTIVE_POSTURE)
      }
      throw new Error(`unexpected fetch: ${init?.method || 'GET'} ${url}`)
    })

    render(
      <main className="console">
        <SeriousEvent seat={APPROVER} reading now={FIXED_NOW} />
      </main>,
    )
    fireEvent.click(await screen.findByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Duplicate campus-wide activation attempt' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to activate serious-event mode/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))
    expect(await screen.findByText('campus already has an active campus-wide episode')).toBeTruthy()

    // Now stand down the active episode — stale activate refusal must clear immediately
    fireEvent.click(screen.getByRole('button', { name: /stand down$/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode can stand down/i), {
      target: { value: 'Fire department cleared Halvorsen Hall' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to stand down serious-event mode/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))

    await screen.findByText('inactive')
    expect(screen.queryByText('campus already has an active campus-wide episode')).toBeNull()
  })
})
