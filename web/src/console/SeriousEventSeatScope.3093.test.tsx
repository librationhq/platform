// Issue 3093 (Batch 49C-2): SeriousEvent honest seat-scope visibility
// (DESIGN.md §4) and never offering guaranteed-403 acts (Appeals.tsx:16-17 /
// Holds.tsx:85) across campus_wide, zone_scoped (1 zone & multi-zone), and
// none (non-approver) seats, mid-session demotion, and fail-closed validation.
import './console-tokens.css'
import './console-shell.css'

import { cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { ReactNode } from 'react'

import {
  SeriousEvent,
  type Seat,
  type SeriousEventPosture,
} from './SeriousEvent'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

function SeatDraftHarness({ seatHandle, children }: { seatHandle: string | null; children: ReactNode }) {
  const store = useSeatMemory(seatHandle)
  return <Drafts.Provider value={store}>{children}</Drafts.Provider>
}

const DEAN_SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const OPS_SEAT: Seat = { handle: 'ops-lead', display_name: 'Operations Lead' }
const ONCALL_SEAT: Seat = { handle: 'r-okafor', display_name: 'R. Okafor' }
const FIXED_NOW = () => new Date('2026-12-15T10:30:00.000Z')

const CAMPUS_INACTIVE: SeriousEventPosture = {
  active: false,
  campus_wide_active: false,
  automation_suspended: false,
  episodes: [],
  this_seat: {
    posture_scope: 'campus_wide',
    may_activate_campus_wide: true,
    allowed_zones: [],
  },
}

const CAMPUS_ACTIVE: SeriousEventPosture = {
  active: true,
  campus_wide_active: true,
  automation_suspended: true,
  episodes: [
    {
      mode_id: '55555555-1111-4111-8111-555555555501',
      activated_by: 'dean-rivera',
      reason: 'Gas odor reported in Halvorsen Hall',
      scope_zone: null,
      activated_at: '2026-12-15T10:00:00.000Z',
      ttl_minutes: 60,
      expires_at: '2026-12-15T11:00:00.000Z',
      supersedes_mode_id: null,
    },
  ],
  this_seat: {
    posture_scope: 'campus_wide',
    may_activate_campus_wide: true,
    allowed_zones: [],
  },
}

const SINGLE_ZONE_QUIET: SeriousEventPosture = {
  active: false,
  campus_wide_active: false,
  automation_suspended: false,
  episodes: [],
  this_seat: {
    posture_scope: 'zone_scoped',
    may_activate_campus_wide: false,
    allowed_zones: ['zone-north'],
  },
}

const SINGLE_ZONE_ACTIVE: SeriousEventPosture = {
  active: true,
  campus_wide_active: false,
  automation_suspended: false,
  episodes: [
    {
      mode_id: '55555555-1111-4111-8111-555555555502',
      activated_by: 'ops-lead',
      reason: 'North quad power isolation',
      scope_zone: 'zone-north',
      activated_at: '2026-12-15T10:15:00.000Z',
      ttl_minutes: 45,
      expires_at: '2026-12-15T11:00:00.000Z',
      supersedes_mode_id: null,
    },
  ],
  this_seat: {
    posture_scope: 'zone_scoped',
    may_activate_campus_wide: false,
    allowed_zones: ['zone-north'],
  },
}

const MULTI_ZONE_QUIET: SeriousEventPosture = {
  active: false,
  campus_wide_active: false,
  automation_suspended: false,
  episodes: [],
  this_seat: {
    posture_scope: 'zone_scoped',
    may_activate_campus_wide: false,
    allowed_zones: ['bldg-aspen', 'zone-north'],
  },
}

const NON_APPROVER_POSTURE: SeriousEventPosture = {
  active: false,
  campus_wide_active: false,
  automation_suspended: false,
  episodes: [],
  this_seat: {
    posture_scope: 'none',
    may_activate_campus_wide: false,
    allowed_zones: [],
  },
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

describe('issue 3093 — honest visibility & scope gating in SeriousEvent', () => {
  it('non-approver (posture_scope=none) never displays false calm inactive and never renders Activate button', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(jsonResponse(NON_APPROVER_POSTURE))
    const { container } = render(
      <main className="console">
        <SeriousEvent seat={ONCALL_SEAT} reading now={FIXED_NOW} />
      </main>,
    )

    expect(await screen.findByText('not shown for this seat')).toBeTruthy()
    expect(screen.queryByText('inactive')).toBeNull()
    expect(screen.queryByText('active')).toBeNull()
    expect(screen.getByText(/does not hold a serious-event approver role/i)).toBeTruthy()
    expect(screen.queryByRole('button', { name: /activate serious-event mode/i })).toBeNull()
    expect(screen.getByRole('button', { name: /refresh/i })).toBeTruthy()
    expect((await axe.run(container)).violations).toEqual([])
  })

  it('zone-scoped single-zone approver displays honest zone-scoped readout (never plain inactive) and locks ActivateForm to sole zone', async () => {
    const postedBodies: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/serious-event') && !init?.method) {
        return jsonResponse(SINGLE_ZONE_QUIET)
      }
      if (url.endsWith('/serious-event/activate') && init?.method === 'POST') {
        postedBodies.push(JSON.parse(String(init.body)))
        return jsonResponse(SINGLE_ZONE_ACTIVE)
      }
      throw new Error(`unexpected fetch: ${init?.method || 'GET'} ${url}`)
    })

    const { container } = render(
      <main className="console">
        <SeriousEvent seat={OPS_SEAT} reading now={FIXED_NOW} />
      </main>,
    )

    expect(await screen.findByText('Serious-event mode (your zones)')).toBeTruthy()
    expect(screen.getByText('none active in your zones')).toBeTruthy()
    expect(screen.queryByText('inactive')).toBeNull()
    expect(screen.getByText(/sees only its authorized zones \(zone-north\)/i)).toBeTruthy()
    expect(screen.getByText(/campus-wide status and other zones are not shown here/i)).toBeTruthy()

    // Open ActivateForm -> zone is locked to zone-north (NO blank campus-wide default!)
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    expect(screen.queryByText(/leave blank for campus-wide/i)).toBeNull()
    const zoneField = screen.getByLabelText(/^zone scope$/i) as HTMLInputElement
    expect(zoneField.value).toBe('zone-north')
    expect(zoneField.readOnly).toBe(true)
    expect((await axe.run(container)).violations).toEqual([])

    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'North quad power isolation' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to activate serious-event mode/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))

    expect(await screen.findByText('active in your zones')).toBeTruthy()
    expect(postedBodies).toEqual([{
      reason: 'North quad power isolation',
      ttl_minutes: 60,
      scope_zone: 'zone-north',
    }])
    expect(screen.getByRole('button', { name: /renew/i })).toBeTruthy()
    expect(screen.getByRole('button', { name: /stand down/i })).toBeTruthy()
  })

  it('zone-scoped multi-zone approver restricts ActivateForm to <select> of allowed_zones (no blank campus-wide option) and resets selection on refresh', async () => {
    const postedBodies: unknown[] = []
    let currentPosture: SeriousEventPosture = MULTI_ZONE_QUIET
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/serious-event') && !init?.method) {
        return jsonResponse(currentPosture)
      }
      if (url.endsWith('/serious-event/activate') && init?.method === 'POST') {
        postedBodies.push(JSON.parse(String(init.body)))
        return jsonResponse({
          active: true,
          campus_wide_active: false,
          automation_suspended: false,
          episodes: [
            {
              mode_id: '55555555-1111-4111-8111-555555555503',
              activated_by: 'ops-lead',
              reason: 'Water line shutoff in floor-aspen-2',
              scope_zone: 'floor-aspen-2',
              activated_at: '2026-12-15T10:15:00.000Z',
              ttl_minutes: 60,
              expires_at: '2026-12-15T11:15:00.000Z',
              supersedes_mode_id: null,
            },
          ],
          this_seat: {
            posture_scope: 'zone_scoped',
            may_activate_campus_wide: false,
            allowed_zones: ['floor-aspen-2', 'zone-north'],
          },
        })
      }
      throw new Error(`unexpected fetch: ${init?.method || 'GET'} ${url}`)
    })

    const { container } = render(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={OPS_SEAT.handle}>
          <main className="console">
            <SeriousEvent seat={OPS_SEAT} reading now={FIXED_NOW} />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )

    expect(await screen.findByText(/sees only its authorized zones \(bldg-aspen, zone-north\)/i)).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))

    const select = screen.getByLabelText(/^zone scope$/i) as HTMLSelectElement
    expect(select.tagName).toBe('SELECT')
    const optionValues = [...select.options].map((o) => o.value)
    expect(optionValues).toEqual(['bldg-aspen', 'zone-north'])
    expect(select.value).toBe('bldg-aspen')
    expect((await axe.run(container)).violations).toEqual([])

    // Refresh with updated allowed_zones dropping 'bldg-aspen' -> resets selection cleanly to 'floor-aspen-2'
    currentPosture = {
      active: false,
      campus_wide_active: false,
      automation_suspended: false,
      episodes: [],
      this_seat: {
        posture_scope: 'zone_scoped',
        may_activate_campus_wide: false,
        allowed_zones: ['floor-aspen-2', 'zone-north'],
      },
    }
    fireEvent.click(screen.getByRole('button', { name: /refresh/i }))
    expect(await screen.findByText(/sees only its authorized zones \(floor-aspen-2, zone-north\)/i)).toBeTruthy()
    const refreshedSelect = screen.getByLabelText(/^zone scope$/i) as HTMLSelectElement
    expect([...refreshedSelect.options].map((o) => o.value)).toEqual(['floor-aspen-2', 'zone-north'])
    expect(refreshedSelect.value).toBe('floor-aspen-2')

    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Water line shutoff in floor-aspen-2' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to activate serious-event mode/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))

    expect(await screen.findByText('active in your zones')).toBeTruthy()
    expect(postedBodies).toEqual([{
      reason: 'Water line shutoff in floor-aspen-2',
      ttl_minutes: 60,
      scope_zone: 'floor-aspen-2',
    }])
  })

  it('closes ActivateForm automatically on mid-session demotion to posture_scope=none', async () => {
    let posture: SeriousEventPosture = CAMPUS_INACTIVE
    vi.spyOn(globalThis, 'fetch').mockImplementation(async () => jsonResponse(posture))

    render(
      <main className="console">
        <SeriousEvent seat={DEAN_SEAT} reading now={FIXED_NOW} />
      </main>,
    )

    fireEvent.click(await screen.findByRole('button', { name: /activate serious-event mode/i }))
    expect(screen.getByLabelText(/why serious-event mode is needed/i)).toBeTruthy()

    // Mid-session demotion: refreshed posture returns posture_scope: 'none'
    posture = NON_APPROVER_POSTURE
    fireEvent.click(screen.getByRole('button', { name: /refresh/i }))

    expect(await screen.findByText('not shown for this seat')).toBeTruthy()
    expect(screen.queryByLabelText(/why serious-event mode is needed/i)).toBeNull()
    expect(screen.queryByRole('button', { name: /activate serious-event mode/i })).toBeNull()
  })

  it('campus-wide approver sees active + campus automation suspended and can submit blank campus-wide scope', async () => {
    const postedBodies: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (url.endsWith('/serious-event') && !init?.method) {
        return jsonResponse(CAMPUS_INACTIVE)
      }
      if (url.endsWith('/serious-event/activate') && init?.method === 'POST') {
        postedBodies.push(JSON.parse(String(init.body)))
        return jsonResponse(CAMPUS_ACTIVE)
      }
      throw new Error(`unexpected fetch: ${init?.method || 'GET'} ${url}`)
    })

    render(
      <main className="console">
        <SeriousEvent seat={DEAN_SEAT} reading now={FIXED_NOW} />
      </main>,
    )

    expect(await screen.findByText('inactive')).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: /activate serious-event mode/i }))
    expect(screen.getByLabelText(/zone scope \(leave blank for campus-wide\)/i)).toBeTruthy()
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Gas odor reported in Halvorsen Hall' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to activate serious-event mode/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))

    expect(await screen.findByText('active')).toBeTruthy()
    expect(screen.getByText('campus automation suspended')).toBeTruthy()
    expect(postedBodies).toEqual([{
      reason: 'Gas odor reported in Halvorsen Hall',
      ttl_minutes: 60,
      scope_zone: null,
    }])
  })

  it.each([
    ['missing this_seat', { active: false, campus_wide_active: false, automation_suspended: false, episodes: [] }],
    ['null this_seat', { active: false, campus_wide_active: false, automation_suspended: false, episodes: [], this_seat: null }],
    ['array this_seat', { active: false, campus_wide_active: false, automation_suspended: false, episodes: [], this_seat: [] }],
    ['unknown posture_scope', {
      active: false, campus_wide_active: false, automation_suspended: false, episodes: [],
      this_seat: { posture_scope: 'global', may_activate_campus_wide: true, allowed_zones: [] },
    }],
    ['campus_wide with may_activate_campus_wide=false', {
      active: false, campus_wide_active: false, automation_suspended: false, episodes: [],
      this_seat: { posture_scope: 'campus_wide', may_activate_campus_wide: false, allowed_zones: [] },
    }],
    ['campus_wide with non-empty allowed_zones', {
      active: false, campus_wide_active: false, automation_suspended: false, episodes: [],
      this_seat: { posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: ['zone-north'] },
    }],
    ['zone_scoped with may_activate_campus_wide=true', {
      active: false, campus_wide_active: false, automation_suspended: false, episodes: [],
      this_seat: { posture_scope: 'zone_scoped', may_activate_campus_wide: true, allowed_zones: ['zone-north'] },
    }],
    ['zone_scoped with empty allowed_zones', {
      active: false, campus_wide_active: false, automation_suspended: false, episodes: [],
      this_seat: { posture_scope: 'zone_scoped', may_activate_campus_wide: false, allowed_zones: [] },
    }],
    ['none with may_activate_campus_wide=true', {
      active: false, campus_wide_active: false, automation_suspended: false, episodes: [],
      this_seat: { posture_scope: 'none', may_activate_campus_wide: true, allowed_zones: [] },
    }],
    ['none with non-empty allowed_zones', {
      active: false, campus_wide_active: false, automation_suspended: false, episodes: [],
      this_seat: { posture_scope: 'none', may_activate_campus_wide: false, allowed_zones: ['zone-north'] },
    }],
    ['duplicate allowed_zones', {
      active: false, campus_wide_active: false, automation_suspended: false, episodes: [],
      this_seat: { posture_scope: 'zone_scoped', may_activate_campus_wide: false, allowed_zones: ['zone-north', 'zone-north'] },
    }],
    ['empty string in allowed_zones', {
      active: false, campus_wide_active: false, automation_suspended: false, episodes: [],
      this_seat: { posture_scope: 'zone_scoped', may_activate_campus_wide: false, allowed_zones: [''] },
    }],
    ['untrimmed zone in allowed_zones', {
      active: false, campus_wide_active: false, automation_suspended: false, episodes: [],
      this_seat: { posture_scope: 'zone_scoped', may_activate_campus_wide: false, allowed_zones: [' zone-north '] },
    }],
    ['control char in allowed_zones', {
      active: false, campus_wide_active: false, automation_suspended: false, episodes: [],
      this_seat: { posture_scope: 'zone_scoped', may_activate_campus_wide: false, allowed_zones: ['zone\x00north'] },
    }],
    ['posture_scope=none carrying live episode', {
      ...SINGLE_ZONE_ACTIVE,
      this_seat: { posture_scope: 'none', may_activate_campus_wide: false, allowed_zones: [] },
    }],
    ['posture_scope=zone_scoped carrying campus-wide episode', {
      ...CAMPUS_ACTIVE,
      this_seat: { posture_scope: 'zone_scoped', may_activate_campus_wide: false, allowed_zones: ['zone-north'] },
    }],
    ['posture_scope=zone_scoped carrying unauthorized zone episode', {
      ...SINGLE_ZONE_ACTIVE,
      this_seat: { posture_scope: 'zone_scoped', may_activate_campus_wide: false, allowed_zones: ['zone-south'] },
    }],
  ])('fails closed to could not read on malformed/inconsistent this_seat (%s)', async (_label, badPayload) => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(jsonResponse(badPayload))
    render(
      <main className="console">
        <SeriousEvent seat={DEAN_SEAT} reading now={FIXED_NOW} />
      </main>,
    )

    const msg = await screen.findByText('could not read')
    expect(msg.className).toContain('warn')
    expect(screen.queryByText('inactive')).toBeNull()
    expect(screen.queryByText('active')).toBeNull()
    expect(screen.queryByRole('button', { name: /activate serious-event mode/i })).toBeNull()
    expect(screen.getByRole('button', { name: /refresh/i })).toBeTruthy()
  })
})
