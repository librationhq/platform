// Batch 54U — Issue 3364: DON'T 6 blank refusal banner guard across all 12 sites
// in all 7 panels (Appeals, Dispatch, Escalations, Quarantine, Ledger, Storm,
// SeriousEvent). Whitespace-only ("   ") and invisible-Unicode ("\u200b",
// "\u2800", "\u3164") server detail/message strings MUST ALWAYS fall back
// cleanly to seated refusal copy instead of rendering blank banners.
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Appeals } from './Appeals'
import { Dispatch, HOLD_MS as DISPATCH_HOLD_MS } from './Dispatch'
import { Escalations, HOLD_MS as ESCALATIONS_HOLD_MS } from './Escalations'
import { Ledger } from './Ledger'
import { Quarantine, HOLD_MS as QUARANTINE_HOLD_MS } from './Quarantine'
import { SeriousEvent } from './SeriousEvent'
import { Storm } from './Storm'
import { hasGenuinelyVisibleGlyph, visibleOrFallback } from './visibleText'

const SEAT = { handle: 'ops-lead', display_name: 'Ops Lead' }
const CARD_ID = '11111111-2222-4333-8444-555555555555'
const NOTICE_ID = '22222222-2222-4333-8444-555555555555'
const TASK_ID = '33333333-2222-4333-8444-555555555555'
const QUAR_ID = '44444444-2222-4333-8444-555555555555'
const PAGE_ID = '55555555-2222-4333-8444-555555555555'
const APPEAL_ID = '66666666-2222-4333-8444-555555555555'
const REPORT_ID = '77777777-2222-4333-8444-555555555555'

const INVISIBLE_SAMPLES = ['   ', '\u200b', '\u2800', '\u3164'] as const
const EXTRA_SERVER_BLANK_FILLERS = [
  '\u{13441}', // EGYPTIAN HIEROGLYPH FULL BLANK
  '\u{13442}', // EGYPTIAN HIEROGLYPH HALF BLANK
  '\u{16fe4}', // KHITAN SMALL SCRIPT FILLER
  '\u{1bc9d}', // DUPLOYAN THICK LETTER SELECTOR
  '\u{1d159}', // MUSICAL SYMBOL NULL NOTEHEAD
] as const

function json(body: unknown, status = 200): Response {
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

describe('issue 3364 — DON\'T 6 blank refusal fallback across all 7 panels (12 sites)', () => {
  it.each(INVISIBLE_SAMPLES)('Storm GET read-fail falls back on invisible detail %j', async (bad) => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({ detail: bad }, 503))
    const { container } = render(<main className="console"><Storm /></main>)
    await waitFor(() => {
      expect(container.querySelector('.escrefused')?.textContent).toContain('the read failed (503)')
    })
  })

  it.each(INVISIBLE_SAMPLES)('Ledger GET read-fail falls back on invisible detail %j', async (bad) => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({ detail: bad }, 500))
    const { container } = render(<main className="console"><Ledger cardId={CARD_ID} /></main>)
    await waitFor(() => {
      expect(container.querySelector('div.who')?.textContent).toContain('the read failed (500)')
    })
  })

  it.each(INVISIBLE_SAMPLES)('Dispatch GET read-fail falls back on invisible detail %j', async (bad) => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({ detail: bad }, 502))
    const { container } = render(<main className="console"><Dispatch seat={SEAT} /></main>)
    await waitFor(() => {
      expect(container.querySelector('.escrefused')?.textContent).toContain('the read failed (502)')
    })
  })

  it.each(INVISIBLE_SAMPLES)('Dispatch POST refusal falls back on invisible string and structured detail %j', async (bad) => {
    vi.useFakeTimers({ shouldAdvanceTime: true })
    let call = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        call += 1
        return call === 1
          ? json({ detail: bad }, 409)
          : json({ detail: { code: 'conflict', message: bad } }, 409)
      }
      return json({
        pages: [{
          page_id: PAGE_ID,
          subject_kind: 'escalation_task',
          subject_id: TASK_ID,
          card_id: CARD_ID,
          contact_ref: 'oncall-night',
          channel: 'seam',
          sent_at: '2026-12-16T01:00:00Z',
          ack_deadline: '2026-12-16T01:30:00Z',
          stale_sealed_at: null,
          manual_required_at: null,
        }],
        assignments: [],
        follow_ups: [],
      })
    })
    const { container } = render(<main className="console"><Dispatch seat={SEAT} /></main>)
    await waitFor(() => expect(container.querySelector('.signhold')).toBeTruthy())
    const btn = [...container.querySelectorAll('.signhold')].find(
      (el) => el.textContent!.includes('acknowledge the page'),
    )!
    // 1. Plain string invisible detail
    fireEvent.pointerDown(btn)
    await act(async () => { vi.advanceTimersByTime(DISPATCH_HOLD_MS + 50) })
    await waitFor(() => {
      expect(container.querySelector('.escact .refused')?.textContent).toContain('(409)')
    })
    // 2. Structured { message: bad }
    fireEvent.pointerDown(btn)
    await act(async () => { vi.advanceTimersByTime(DISPATCH_HOLD_MS + 50) })
    await waitFor(() => {
      expect(container.querySelector('.escact .refused')?.textContent).toContain('(409)')
    })
  })

  it.each(INVISIBLE_SAMPLES)('Escalations GET read-fail and POST refusal fall back on invisible detail %j', async (bad) => {
    vi.useFakeTimers({ shouldAdvanceTime: true })
    // 1. GET read-fail
    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(json({ detail: bad }, 500))
    const getView = render(<main className="console"><Escalations seat={SEAT} /></main>)
    await waitFor(() => {
      expect(getView.container.querySelector('.escrefused')?.textContent).toContain('the read failed (500)')
    })
    getView.unmount()

    // 2. POST close refusal (structured invisible message)
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') return json({ detail: { code: 'err', message: bad } }, 409)
      return json({
        escalations: [{
          task_id: TASK_ID,
          notice_id: NOTICE_ID,
          member_ref: 'member-cadwell-01',
          reason: 'no_endpoint',
          high_need: true,
          opened_at: '2026-12-16T01:00:00Z',
          notice_owner_ref: 'ops-lead',
          notice_urgency: 'urgent',
          notice_harm_correction: false,
          notice_state: 'notice_active',
        }],
      })
    })
    const { container } = render(<main className="console"><Escalations seat={SEAT} /></main>)
    await waitFor(() => expect(container.querySelector('.escact .reasonin')).toBeTruthy())
    fireEvent.change(container.querySelector('.escact .reasonin')!, { target: { value: 'Reached in person.' } })
    fireEvent.pointerDown(container.querySelector('.escact .signhold')!)
    await act(async () => { vi.advanceTimersByTime(ESCALATIONS_HOLD_MS + 50) })
    await waitFor(() => {
      expect(container.querySelector('.escact .refused')?.textContent).toContain('the close was refused (409)')
    })
  })

  it.each(INVISIBLE_SAMPLES)('Quarantine GET read-fail and POST refusal fall back on invisible detail %j', async (bad) => {
    vi.useFakeTimers({ shouldAdvanceTime: true })
    // 1. GET read-fail
    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(json({ detail: bad }, 500))
    const getView = render(<main className="console"><Quarantine seat={SEAT} /></main>)
    await waitFor(() => {
      expect(getView.container.querySelector('.escrefused')?.textContent).toContain('the read failed (500)')
    })
    getView.unmount()

    // 2. POST re-admit refusal (structured invisible message)
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') return json({ detail: { code: 'err', message: bad } }, 409)
      return json({
        quarantined: [{
          quarantine_id: QUAR_ID,
          reason: 'queue row names no usable source_channel',
          quarantined_at: '2026-12-16T01:00:00Z',
          source: 'member_web',
          readmittable: true,
        }],
      })
    })
    const { container } = render(<main className="console"><Quarantine seat={SEAT} /></main>)
    await waitFor(() => expect(container.querySelector('.escact .reasonin')).toBeTruthy())
    fireEvent.change(container.querySelector('.escact .reasonin')!, { target: { value: 'Validated payload.' } })
    fireEvent.pointerDown(container.querySelector('.escact .signhold')!)
    await act(async () => { vi.advanceTimersByTime(QUARANTINE_HOLD_MS + 50) })
    await waitFor(() => {
      expect(container.querySelector('.escact .refused')?.textContent).toContain('the re-admission was refused (409)')
    })
  })

  it.each(INVISIBLE_SAMPLES)('Appeals POST refusal falls back on invisible string and structured detail %j', async (bad) => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') return json({ detail: { code: 'err', message: bad } }, 422)
      return json({
        appeals: [{
          appeal_id: APPEAL_ID,
          card_id: CARD_ID,
          state: 'routed',
          held_by: SEAT.handle,
          concerns: { report_id: REPORT_ID, description: 'Fictional appeal.' },
          opened_at: '2026-12-16T01:00:00Z',
          overlay: 'none',
          emergency: false,
          content_withheld: false,
          this_seat: { may_answer: true, may_take_over: false, code: null, message: null },
        }],
      })
    })
    render(<Appeals seat={SEAT} />)
    const row = await screen.findByRole('article')
    fireEvent.change(within(row).getByRole('combobox'), { target: { value: 'covered' } })
    fireEvent.change(within(row).getByRole('textbox'), { target: { value: 'Checked.' } })
    fireEvent.click(within(row).getByRole('button', { name: /Hold to record this answer/ }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /Confirm:/ }))
    await waitFor(() => {
      expect(row.querySelector('p.refused[role="status"]')?.textContent).toBe('the appeal answer was refused (422)')
    })
  })

  it.each(INVISIBLE_SAMPLES)('SeriousEvent POST refusal and GET 403 refusal fall back cleanly on invisible detail %j and keep Refresh available', async (bad) => {
    // 1. GET 403 with invisible detail MUST NOT render a blank dead-end — falls back to "could not read" with Refresh!
    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(json({ detail: { code: 'shield_seat', message: bad } }, 403))
    const getView = render(<main className="console"><SeriousEvent seat={SEAT} reading /></main>)
    expect(await screen.findByText('could not read')).toBeTruthy()
    expect(screen.getByRole('button', { name: /refresh/i })).toBeTruthy()
    getView.unmount()

    // 2. GET 403 with visible detail STILL shows the server's words AND offers Refresh!
    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(
      json({ detail: { code: 'shield_seat', message: 'Shield seats cannot read serious-event mode.' } }, 403),
    )
    const visible403View = render(<main className="console"><SeriousEvent seat={SEAT} reading /></main>)
    expect(await screen.findByText('Shield seats cannot read serious-event mode.')).toBeTruthy()
    expect(screen.getByRole('button', { name: /refresh/i })).toBeTruthy()
    visible403View.unmount()

    // 3. POST activate with invisible detail falls back to seated refusal copy
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') return json({ detail: { code: 'err', message: bad } }, 422)
      return json({
        active: false,
        campus_wide_active: false,
        automation_suspended: false,
        episodes: [],
        this_seat: { posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] },
      })
    })
    render(<main className="console"><SeriousEvent seat={SEAT} reading /></main>)
    fireEvent.click(await screen.findByRole('button', { name: /activate serious-event mode/i }))
    fireEvent.change(screen.getByLabelText(/why serious-event mode is needed/i), {
      target: { value: 'Checking blank refusal fallback.' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to activate/i }))
    fireEvent.click(within(screen.getByRole('group')).getByRole('button', { name: /confirm:/i }))
    await waitFor(() => {
      expect(screen.getByRole('status').textContent).toBe('serious-event activation was refused (422)')
    })
  })

  it.each(EXTRA_SERVER_BLANK_FILLERS)('rejects server _NON_VISIBLE_EXTRA blank filler %j in visibleText and refusal banners', async (filler) => {
    expect(hasGenuinelyVisibleGlyph(filler)).toBe(false)
    expect(visibleOrFallback(filler, 'fallback (403)')).toBe('fallback (403)')
    expect(hasGenuinelyVisibleGlyph(`${filler}A`)).toBe(true)

    // Verify end-to-end on SeriousEvent GET 403 and Storm GET 503
    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(json({ detail: { code: 'shield_seat', message: filler } }, 403))
    const seView = render(<main className="console"><SeriousEvent seat={SEAT} reading /></main>)
    expect(await screen.findByText('could not read')).toBeTruthy()
    expect(screen.getByRole('button', { name: /refresh/i })).toBeTruthy()
    seView.unmount()

    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(json({ detail: filler }, 503))
    const { container } = render(<main className="console"><Storm /></main>)
    await waitFor(() => {
      expect(container.querySelector('.escrefused')?.textContent).toContain('the read failed (503)')
    })
  })

  it('rejects lone combining marks (U+0301) while allowing composed visible text, and falls back on blank Appeals this_seat.message (Site 12)', async () => {
    expect(hasGenuinelyVisibleGlyph('\u0301')).toBe(false)
    expect(hasGenuinelyVisibleGlyph('\u0301\u0308')).toBe(false)
    expect(visibleOrFallback('\u0301', 'fallback (403)')).toBe('fallback (403)')
    expect(hasGenuinelyVisibleGlyph('e\u0301')).toBe(true)

    for (const bad of [...INVISIBLE_SAMPLES, '\u0301']) {
      vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(json({
        appeals: [{
          appeal_id: APPEAL_ID,
          card_id: CARD_ID,
          state: 'routed',
          held_by: 'other-seat',
          concerns: { report_id: REPORT_ID, description: 'Fictional appeal.' },
          opened_at: '2026-12-16T01:00:00Z',
          overlay: 'none',
          emergency: false,
          content_withheld: false,
          this_seat: { may_answer: false, may_take_over: false, code: 'contested', message: bad },
        }],
      }))
      const view = render(<Appeals seat={SEAT} />)
      const row = await within(view.container).findByRole('article')
      expect(row.querySelector('p.unsigned')?.textContent).toBe('This seat cannot act on this appeal.')
      view.unmount()
    }
  })
})
