// Letting go of Space ends a hold, also when Option is down and a Mac reports
// that release as U+00A0. One case for each screen with its own hold button;
// CaseRoom's is in CaseRoom.961.test.tsx.
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import type { ReactElement } from 'react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Appeals } from './Appeals'
import { ConsoleShell, FREEZE_HOLD_MS } from './ConsoleShell'
import { Dispatch } from './Dispatch'
import { Escalations } from './Escalations'
import { HOLD_MS, Holds } from './Holds'
import { Quarantine } from './Quarantine'
import { RecordRequests } from './RecordRequests'
import { SeriousEvent } from './SeriousEvent'

const SEAT = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const ID = 'aaaaaaaa-0000-4000-8000-000000000001'
const CARD = 'bbbbbbbb-0000-4000-8000-000000000001'
const AT = '2026-12-14T10:00:00.000Z'

const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), {
  status, headers: { 'Content-Type': 'application/json' },
})
const typeReason = async (label = /in your words$/) => fireEvent.change(
  await screen.findByLabelText(label), { target: { value: 'Reached at Cadwell Commons.' } })

type Screen = {
  name: string
  view: ReactElement
  read: unknown
  reads?: Record<string, unknown>
  hold: RegExp
  ms?: number
  arm: () => Promise<unknown>
}

const SCREENS: Screen[] = [
  {
    name: 'Holds',
    view: <Holds cardId={CARD} seat={SEAT} />,
    read: {
      card_id: CARD, overlay: 'contact_attempted', live_overlays: ['contact_attempted'],
      unserved: [], in_flight: [], open_tasks: [], correction_holds: [], rest_holds: [],
    },
    hold: /Hold to confirm the handoff/,
    arm: () => typeReason(),
  },
  {
    name: 'SeriousEvent',
    view: <SeriousEvent seat={SEAT} />,
    read: {
      active: false, campus_wide_active: false, automation_suspended: false, episodes: [],
      this_seat: { posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] },
    },
    hold: /Hold to activate serious-event mode/,
    arm: async () => {
      fireEvent.click(await screen.findByRole('button', { name: /^activate serious-event mode/i }))
      await typeReason(/why serious-event mode is needed/i)
    },
  },
  {
    name: 'Appeals',
    view: <Appeals seat={SEAT} />,
    read: {
      appeals: [{
        appeal_id: ID, card_id: CARD, state: 'opened', held_by: null,
        concerns: { report_id: ID, description: 'Fictional appeal.' },
        opened_at: AT, overlay: 'none', emergency: false,
        this_seat: { may_answer: false, may_take_over: true, code: 'not_held', message: 'Nobody holds it.' },
      }],
    },
    hold: /Hold to take over this appeal/,
    arm: () => typeReason(),
  },
  {
    name: 'Dispatch',
    view: <Dispatch seat={SEAT} />,
    read: {
      pages: [{
        page_id: ID, subject_kind: 'escalation_task', subject_id: ID, card_id: CARD,
        contact_ref: 'oncall-night', channel: 'seam', sent_at: AT, ack_deadline: AT,
        stale_sealed_at: null, manual_required_at: null, item_count: null,
      }],
      assignments: [],
      follow_ups: [],
    },
    hold: /Hold to acknowledge the page/,
    arm: async () => {},
  },
  {
    name: 'RecordRequests',
    view: <RecordRequests seat={SEAT} />,
    read: {
      requests: [{
        request_id: ID, reference: 'aaaaaaaa', created_at: AT, age_minutes: 30,
        state: 'waiting', routed_to: 'shield_officer', escalated: false, passed_by: null,
        pass_reason: null, interim_class: null, interim_by: null, final_class: null,
        final_by: null, words: 'What do you hold?', words_removed: false, tripwire: false,
        flood: null, folded_count: 0, folded: [],
      }],
      floods: [],
      reference_is: 'a reference for finding the request, never proof of identity',
    },
    hold: /Hold to record this answer/,
    arm: async () => fireEvent.change(
      await screen.findByLabelText('Answer'), { target: { value: 'proofing_needed' } }),
  },
  {
    name: 'Escalations',
    view: <Escalations seat={SEAT} />,
    read: {
      escalations: [{
        task_id: ID, member_ref: 'member-cadwell-01', notice_id: ID,
        reason: 'unreached_timeout', high_need: false, opened_at: AT,
        notice_owner_ref: 'ops-lead', notice_urgency: 'urgent',
        notice_harm_correction: false, notice_state: 'notice_active',
      }],
    },
    hold: /Hold to close the last inch/,
    arm: () => typeReason(),
  },
  {
    name: 'Quarantine',
    view: <Quarantine seat={SEAT} />,
    read: {
      quarantined: [{
        quarantine_id: ID, reason: 'undrainable intake_overflow row: ValueError',
        quarantined_at: AT, source: 'spine.intake_overflow', readmittable: true,
        claimed_channel: 'member_sms', claimed_tier: 'unverified', claimed_lane: 'normal',
      }],
    },
    hold: /Hold to put it back/,
    arm: () => typeReason(),
  },
  {
    name: 'ConsoleShell',
    view: <ConsoleShell />,
    read: {},
    reads: {
      '/api/console/session/whoami': { ...SEAT, operator_id: ID, tenant_id: CARD, seat: 'dean' },
      '/api/console/send-posture': {
        sends_open: true, frozen_for_campus: false,
        thrown_by: null, reason: null, at: null, campus_episode: null,
      },
    },
    hold: /Hold to stop every send/,
    ms: FREEZE_HOLD_MS,
    arm: async () => {
      fireEvent.click(await screen.findByRole('button', { name: 'Lift the cover' }))
      await typeReason(/^Why this campus stops/)
    },
  },
]

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('a Space hold let go with Option down', () => {
  it.each(SCREENS)('sends nothing on $name, and a full hold still sends', async ({ view, read, reads, hold, ms = HOLD_MS, arm }) => {
    const wire = vi.spyOn(globalThis, 'fetch').mockImplementation(async (url, init) =>
      init?.method === 'POST' ? json({ detail: 'refused' }, 409) : json(reads?.[String(url)] ?? read))
    const posts = () => wire.mock.calls.filter(([, init]) => init?.method === 'POST').length
    const wait = (time: number) => act(async () => { await vi.advanceTimersByTimeAsync(time) })

    render(<main className="console">{view}</main>)
    await arm()
    const button = await screen.findByText(hold, { selector: '.signhold' })

    vi.useFakeTimers()
    for (const code of ['Space', '']) {
      fireEvent.keyDown(button, { key: ' ', code: 'Space' })
      await wait(400)
      fireEvent.keyDown(button, { key: 'Alt', code: 'AltLeft', altKey: true })
      fireEvent.keyUp(button, { key: '\u00a0', code, altKey: true })
      await wait(ms)
      expect(posts()).toBe(0)
    }

    fireEvent.keyDown(button, { key: ' ', code: 'Space' })
    await wait(ms)
    expect(posts()).toBe(1)
  })
})
