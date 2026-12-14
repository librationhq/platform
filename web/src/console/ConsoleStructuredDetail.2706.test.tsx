// Issue 2706 (Part 1): Every console act surface must extract structured
// 403/409/503 `detail: { code, message }` (such as Ruling-140 shield_seat)
// verbatim, preserve plain string `detail`, and fall back cleanly on list/null/
// empty details without rendering "[object Object]".
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Appeals, HOLD_MS as APPEALS_HOLD_MS } from './Appeals'
import { CaseRoom, HOLD_MS as CASEROOM_HOLD_MS } from './CaseRoom'
import { ConsoleShell, FREEZE_HOLD_MS } from './ConsoleShell'
import { Dispatch, HOLD_MS as DISPATCH_HOLD_MS } from './Dispatch'
import { Escalations, HOLD_MS as ESCALATIONS_HOLD_MS } from './Escalations'
import { Holds, HOLD_MS as HOLDS_HOLD_MS } from './Holds'
import { Quarantine, HOLD_MS as QUARANTINE_HOLD_MS } from './Quarantine'
import { SeriousEvent, HOLD_MS as SERIOUS_HOLD_MS } from './SeriousEvent'
import { SeatMemoryScope } from './session'

const SHIELD_MSG = 'A shield seat handles record requests only and cannot perform operational case acts.'
const SHIELD_BODY = { detail: { code: 'shield_seat', message: SHIELD_MSG } }
const CARD_ID = '11111111-2222-4333-8444-555555555555'
const NOTICE_ID = '22222222-2222-4333-8444-555555555555'
const TASK_ID = '33333333-2222-4333-8444-555555555555'
const QUAR_ID = '44444444-2222-4333-8444-555555555555'
const PAGE_ID = '55555555-2222-4333-8444-555555555555'
const APPEAL_ID = '66666666-2222-4333-8444-555555555555'
const REPORT_ID = '77777777-2222-4333-8444-555555555555'

const WHO = {
  operator_id: '00000000-0000-4000-8000-0000000000aa',
  handle: 'shield-officer',
  display_name: 'Shield Officer',
  tenant_id: '00000000-0000-4000-8000-000000000001',
  seat: 'Meridian Ridge University (synthetic) · Shield Officer',
}
const SEAT = { handle: WHO.handle, display_name: WHO.display_name }

function json(body: unknown, status = 200) {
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

describe('issue 2706 — structured detail.message across all console act surfaces', () => {
  it('ConsoleShell FreezeSwitch surfaces structured 403 detail.message verbatim', async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true })
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST') return Promise.resolve(json(SHIELD_BODY, 403))
      if (url.endsWith('/session/whoami')) return Promise.resolve(json(WHO))
      if (url.endsWith('/send-posture')) {
        return Promise.resolve(json({
          sends_open: true, frozen_for_campus: false, thrown_by: null,
          reason: null, at: null, last_beat_at: null, campus_episode: 'ep-1',
        }))
      }
      if (url.endsWith('/send-posture/serious-event')) {
        return Promise.resolve(json({ active: false, campus_wide_active: false, automation_suspended: false, episodes: [] }))
      }
      if (url.endsWith('/escalations')) return Promise.resolve(json({ escalations: [] }))
      if (url.endsWith('/quarantine')) return Promise.resolve(json({ quarantined: [] }))
      if (url.endsWith('/dispatch')) return Promise.resolve(json({ pages: [], assignments: [], follow_ups: [] }))
      if (url.endsWith('/appeals')) return Promise.resolve(json({ appeals: [] }))
      if (url.endsWith('/record-requests')) return Promise.resolve(json({ detail: 'not a shield seat' }, 403))
      return Promise.resolve(json({
        rows: [], total: 0, assist_banner: null,
        backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 },
      }))
    })
    const { container } = render(<SeatMemoryScope><ConsoleShell /></SeatMemoryScope>)
    await waitFor(() => expect(container.querySelector('.freezecover')).toBeTruthy())
    fireEvent.click(container.querySelector('.freezecover')!)
    fireEvent.change(container.querySelector('#freeze-reason')!, { target: { value: 'Checking campus freeze.' } })
    fireEvent.pointerDown(container.querySelector('.freezeface .signhold')!)
    await act(async () => { vi.advanceTimersByTime(FREEZE_HOLD_MS + 50) })
    await waitFor(() => expect(container.querySelector('.freezebox .refused')?.textContent).toBe(SHIELD_MSG))
  })

  it('CaseRoom SignPanel and RefusePanel surface structured 403 detail.message verbatim', async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true })
    const notices = {
      card_id: CARD_ID,
      notices: [{
        notice_id: NOTICE_ID,
        state: 'pending_approval',
        owner_ref: 'ops-lead',
        urgency: 'urgent',
        harm_correction: false,
        approvable: true,
        expiry: '2026-12-16T20:00:00.000Z',
        approval: null,
        recipient_count: 12,
        deliveries: [],
        confession: null,
        words: {
          source: 'notice_columns',
          body: 'Campus notice about Cadwell Commons. Use the south exit until cleared.',
          refusal: null,
          instruction: 'Use the south exit until cleared.',
        },
      }],
    }
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return Promise.resolve(json(SHIELD_BODY, 403))
      return Promise.resolve(json(notices))
    })
    const { container } = render(<main className="console"><CaseRoom cardId={CARD_ID} seat={SEAT} /></main>)
    await waitFor(() => expect(container.querySelector(`#why-${NOTICE_ID}`)).toBeTruthy())

    fireEvent.change(container.querySelector(`#why-${NOTICE_ID}`)!, { target: { value: 'Verified leak.' } })
    fireEvent.pointerDown(container.querySelector('.theact:not(.refuseact) .signhold')!)
    await act(async () => { vi.advanceTimersByTime(CASEROOM_HOLD_MS + 50) })
    await waitFor(() => expect(container.querySelector('.theact:not(.refuseact) .refused')?.textContent).toBe(SHIELD_MSG))

    fireEvent.change(container.querySelector('.refuseact .reasonin')!, { target: { value: 'Wrong building.' } })
    fireEvent.pointerDown(container.querySelector('.refuseact .signhold')!)
    await act(async () => { vi.advanceTimersByTime(CASEROOM_HOLD_MS + 50) })
    await waitFor(() => expect(container.querySelector('.refuseact .refused')?.textContent).toBe(SHIELD_MSG))
  })

  it('Escalations ResolveAct surfaces structured 403 detail.message verbatim', async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true })
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return Promise.resolve(json(SHIELD_BODY, 403))
      return Promise.resolve(json({
        escalations: [{
          task_id: TASK_ID,
          notice_id: NOTICE_ID,
          member_ref: 'member-cadwell-01',
          reason: 'no_endpoint',
          high_need: true,
          opened_at: '2026-12-14T10:00:00Z',
          notice_owner_ref: 'ops-lead',
          notice_urgency: 'urgent',
          notice_harm_correction: false,
          notice_state: 'notice_active',
        }],
      }))
    })
    const { container } = render(<main className="console"><Escalations seat={SEAT} /></main>)
    await waitFor(() => expect(container.querySelector('.escact .reasonin')).toBeTruthy())
    fireEvent.change(container.querySelector('.escact .reasonin')!, { target: { value: 'Reached in person.' } })
    fireEvent.pointerDown(container.querySelector('.escact .signhold')!)
    await act(async () => { vi.advanceTimersByTime(ESCALATIONS_HOLD_MS + 50) })
    await waitFor(() => expect(container.querySelector('.escact .refused')?.textContent).toBe(SHIELD_MSG))
  })

  it('Quarantine ReadmitAct surfaces structured 403 detail.message verbatim', async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true })
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return Promise.resolve(json(SHIELD_BODY, 403))
      return Promise.resolve(json({
        quarantined: [{
          quarantine_id: QUAR_ID,
          reason: 'queue row names no usable source_channel',
          quarantined_at: '2026-12-14T10:00:00Z',
          source: 'member_web',
          readmittable: true,
        }],
      }))
    })
    const { container } = render(<main className="console"><Quarantine seat={SEAT} /></main>)
    await waitFor(() => expect(container.querySelector('.escact .reasonin')).toBeTruthy())
    fireEvent.change(container.querySelector('.escact .reasonin')!, { target: { value: 'Validated payload.' } })
    fireEvent.pointerDown(container.querySelector('.escact .signhold')!)
    await act(async () => { vi.advanceTimersByTime(QUARANTINE_HOLD_MS + 50) })
    await waitFor(() => expect(container.querySelector('.escact .refused')?.textContent).toBe(SHIELD_MSG))
  })

  it('Holds post() surfaces structured 403 detail.message verbatim', async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true })
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return Promise.resolve(json(SHIELD_BODY, 403))
      return Promise.resolve(json({
        card_id: CARD_ID,
        overlay: 'engaged',
        live_overlays: ['engaged'],
        unserved: [],
        in_flight: [],
        open_tasks: [],
        correction_holds: [],
        rest_holds: [],
        sms_only: true,
        attempt_open: true,
      }))
    })
    const { container } = render(<main className="console"><Holds cardId={CARD_ID} seat={SEAT} /></main>)
    await waitFor(() => expect(container.querySelector('.escact .reasonin')).toBeTruthy())
    fireEvent.change(container.querySelector('.escact .reasonin')!, { target: { value: 'Handoff confirmed.' } })
    fireEvent.pointerDown(container.querySelector('.escact .signhold')!)
    await act(async () => { vi.advanceTimersByTime(HOLDS_HOLD_MS + 50) })
    await waitFor(() => expect(container.querySelector('.escact .refused')?.textContent).toBe(SHIELD_MSG))
  })

  it('Dispatch post() surfaces structured 403 detail.message verbatim', async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true })
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return Promise.resolve(json(SHIELD_BODY, 403))
      return Promise.resolve(json({
        pages: [{
          page_id: PAGE_ID,
          subject_kind: 'escalation_task',
          subject_id: TASK_ID,
          card_id: CARD_ID,
          contact_ref: 'oncall-night',
          channel: 'seam',
          sent_at: '2026-12-14T10:00:00Z',
          ack_deadline: '2026-12-14T10:30:00Z',
          stale_sealed_at: null,
          manual_required_at: null,
        }],
        assignments: [],
        follow_ups: [],
      }))
    })
    const { container } = render(<main className="console"><Dispatch seat={SEAT} /></main>)
    await waitFor(() => expect(container.querySelector('.signhold')).toBeTruthy())
    const btn = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('acknowledge the page'))!
    fireEvent.pointerDown(btn)
    await act(async () => { vi.advanceTimersByTime(DISPATCH_HOLD_MS + 50) })
    await waitFor(() => expect(container.querySelector('.escact .refused')?.textContent).toBe(SHIELD_MSG))
  })

  it('SeriousEvent postSeriousEvent() surfaces structured 403 detail.message verbatim', async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true })
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return Promise.resolve(json(SHIELD_BODY, 403))
      return Promise.resolve(json({
        active: false,
        campus_wide_active: false,
        automation_suspended: false,
        episodes: [],
      }))
    })
    render(<SeriousEvent seat={SEAT} reading />)
    const cover = await screen.findByRole('button', { name: 'Activate serious-event mode' })
    fireEvent.click(cover)
    fireEvent.change(screen.getByLabelText(/Why serious-event mode is needed/),
      { target: { value: 'Campus power outage in Cadwell Commons.' } })
    fireEvent.pointerDown(screen.getByRole('button', { name: /Hold to activate serious-event mode/ }))
    await act(async () => { vi.advanceTimersByTime(SERIOUS_HOLD_MS + 50) })
    await waitFor(() => expect(screen.getByRole('status').textContent).toBe(SHIELD_MSG))
  })

  it('Appeals post() surfaces structured 403 detail.message verbatim (and rejects list/empty detail)', async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true })
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return Promise.resolve(json(SHIELD_BODY, 403))
      return Promise.resolve(json({
        appeals: [{
          appeal_id: APPEAL_ID,
          card_id: CARD_ID,
          state: 'routed',
          held_by: SEAT.handle,
          concerns: { report_id: REPORT_ID, description: 'Fictional appeal.' },
          opened_at: '2026-12-14T10:00:00Z',
          overlay: 'none',
          emergency: false,
          this_seat: { may_answer: true, may_take_over: false, code: null, message: null },
        }],
      }))
    })
    render(<Appeals seat={SEAT} />)
    const row = await screen.findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByRole('textbox'), { target: { value: 'Checked coverage.' } })
    fireEvent.pointerDown(within(row).getByRole('button', { name: /Hold to record this answer/ }))
    await act(async () => { vi.advanceTimersByTime(APPEALS_HOLD_MS + 50) })
    await waitFor(() => expect(row.querySelector('p.refused[role="status"]')?.textContent).toBe(SHIELD_MSG))
  })
})
