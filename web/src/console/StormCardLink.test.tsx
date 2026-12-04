/** Operator Journey Seam #3 — clicking a Storm row updates ?card=<id> and
 *  reactively mounts/switches CaseRoom, Holds, LateDisposition, and Ledger
 *  without remounting ConsoleShell or losing in-memory session/drafts.
 *  Fictional data only. */
import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { router } from '../router'
import { HOLD_MS } from './CaseRoom'
import { ConsoleShell } from './ConsoleShell'

const NOW = new Date('2026-11-30T12:00:00.000Z')
const AT = '2026-11-30T11:00:00.000Z'

const SEAT = {
  operator_id: '00000000-0000-4000-8000-0000000000aa',
  handle: 'dean-rivera',
  display_name: 'Dean Rivera',
  tenant_id: '00000000-0000-4000-8000-000000000001',
  seat: 'Meridian Ridge University (synthetic) · Dean Rivera',
}

const CARD_A = 'eeeeeeee-0000-4000-8000-0000000000a1'
const CARD_B = 'eeeeeeee-0000-4000-8000-0000000000b2'
const NOTICE_A = 'aaaaaaaa-0000-4000-8000-0000000000a1'
const NOTICE_B = 'aaaaaaaa-0000-4000-8000-0000000000b2'
const TASK_A = 'bbbbbbbb-0000-4000-8000-0000000000a1'
const TASK_B = 'bbbbbbbb-0000-4000-8000-0000000000b2'

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function queueRow(cardId: string, text: string) {
  return {
    card_id: cardId,
    base: 'triage_review',
    resolve: 'none',
    protect: 'none',
    overlay: 'none',
    stale_pending: false,
    report_id: `rep-${cardId}`,
    source_channel: 'member_web',
    verification_tier: 'unverified',
    intake_priority: 'normal',
    intake_rank: 3,
    received_at: AT,
    occurred_at: null,
    content_withheld: false,
    content_text: text,
    assist_state: 'understood',
    floored: false,
    card_created_at: AT,
    content_shredded: false,
    report_count: 1,
  }
}

function noticesFor(cardId: string, noticeId: string, ownerRef: string) {
  return {
    card_id: cardId,
    notices: [{
      notice_id: noticeId,
      state: 'notice_active',
      owner_ref: ownerRef,
      urgency: 'urgent',
      harm_correction: false,
      expiry: '2026-12-01T20:00:00.000Z',
      approval: {
        approver_ref: 'ops-lead',
        reason: `reason for ${cardId}`,
        approved_at: AT,
      },
      recipient_count: 12,
      deliveries: [],
      confession: null,
      words: {
        source: 'signed_artifact',
        body: `Notice body for ${cardId}`,
        refusal: null,
        instruction: null,
      },
    }],
  }
}

function holdsFor(cardId: string, taskId: string) {
  return {
    card_id: cardId,
    overlay: 'none',
    live_overlays: [],
    unserved: [],
    in_flight: [],
    open_tasks: [{ task_id: taskId, kind: 'waiting_card', opened_at: AT }],
    correction_holds: [],
    rest_holds: [],
  }
}

function lateFor(cardId: string, woId: string) {
  return {
    card_id: cardId,
    base: 'active',
    applicable: true,
    holds: holdsFor(cardId, cardId === CARD_A ? TASK_A : TASK_B),
    audiences: [],
    work_orders: [{
      wo_id: woId,
      state: 'open',
      created_at: AT,
      local_close_causes: [],
      abandoned: false,
      foreign_provenance: 'unknown',
    }],
    last_inch: [],
    capabilities: {
      finalizer: 'unavailable',
      reporter_return: 'unavailable',
      acceptance_transfer: 'unavailable',
      appeal: 'report_door',
      late_proof: 'not_evaluated',
      same_human_evaluation: 'not_evaluated',
    },
  }
}

function ledgerFor(cardId: string, eventId: string) {
  return {
    card_id: cardId,
    entries: [{
      event_id: eventId,
      seq: 1,
      literal: 'report.received',
      actor_type: 'system',
      actor_ref: `actor-${cardId}`,
      actor_kind: 'machine' as const,
      recorded_at: AT,
    }],
    chain: {
      entries: 1,
      breaks: 0,
      first_break: null,
      at: AT,
      checked: ['canonical', 'chain'],
      unchecked: ['merkle', 'timestamp', 'coverage'],
    },
  }
}

function mockWorld() {
  const seen: string[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
    const url = String(input)
    seen.push(url)
    if (url.endsWith('/session/whoami')) return Promise.resolve(json(SEAT))
    if (url.endsWith('/send-posture')) {
      return Promise.resolve(json({
        sends_open: true,
        frozen_for_campus: false,
        thrown_by: null,
        reason: null,
        at: null,
        last_beat_at: null,
        campus_episode: null,
      }))
    }
    if (url.endsWith('/escalations')) return Promise.resolve(json({ escalations: [] }))
    if (url.endsWith('/quarantine')) return Promise.resolve(json({ quarantined: [] }))
    if (url.endsWith('/dispatch')) {
      return Promise.resolve(json({ pages: [], assignments: [], follow_ups: [] }))
    }
    if (url.endsWith('/record-requests')) {
      return Promise.resolve(json({ detail: 'no shield role' }, 403))
    }
    if (url.endsWith('/queue')) {
      return Promise.resolve(json({
        rows: [
          queueRow(CARD_A, 'Cadwell north stairwell dark'),
          queueRow(CARD_B, 'Hargrove east door jammed'),
        ],
        total: 2,
        assist_banner: null,
        backlog: {
          waiting: 0,
          waiting_tripwire: 0,
          oldest_enqueued_at: null,
          waiting_deferred: 0,
        },
      }))
    }
    if (url.endsWith(`/cards/${CARD_A}/notices`)) {
      return Promise.resolve(json(noticesFor(CARD_A, NOTICE_A, 'owner-alpha')))
    }
    if (url.endsWith(`/cards/${CARD_B}/notices`)) {
      return Promise.resolve(json(noticesFor(CARD_B, NOTICE_B, 'owner-beta')))
    }
    if (url.endsWith(`/cards/${CARD_A}/holds`)) {
      return Promise.resolve(json(holdsFor(CARD_A, TASK_A)))
    }
    if (url.endsWith(`/cards/${CARD_B}/holds`)) {
      return Promise.resolve(json(holdsFor(CARD_B, TASK_B)))
    }
    if (url.endsWith(`/cards/${CARD_A}/late-disposition`)) {
      return Promise.resolve(json(lateFor(CARD_A, 'wo-alpha-1')))
    }
    if (url.endsWith(`/cards/${CARD_B}/late-disposition`)) {
      return Promise.resolve(json(lateFor(CARD_B, 'wo-beta-2')))
    }
    if (url.includes(`/cards/${CARD_A}/ledger`)) {
      return Promise.resolve(json(ledgerFor(CARD_A, 'ev-alpha-1')))
    }
    if (url.includes(`/cards/${CARD_B}/ledger`)) {
      return Promise.resolve(json(ledgerFor(CARD_B, 'ev-beta-2')))
    }
    return Promise.resolve(json({ detail: `unserved ${url}` }, 404))
  })
  return seen
}

beforeEach(() => {
  vi.setSystemTime(NOW)
  window.history.replaceState({}, '', '/')
})

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
  window.history.replaceState({}, '', '/')
})

describe('Seam #3 — Storm card links and reactive ?card query in ConsoleShell', () => {
  it('clicking Storm rows mounts and switches CaseRoom, Holds, LateDisposition, and Ledger while preserving session and drafts', async () => {
    const seen = mockWorld()
    router.update({ history: createMemoryHistory({ initialEntries: ['/console'] }) })
    await router.load()
    const { container } = render(<RouterProvider router={router} />)

    // Storm renders both rows with unique accessible links carrying card_id.
    const linkA = await screen.findByRole('link', { name: CARD_A })
    const linkB = await screen.findByRole('link', { name: CARD_B })
    expect(linkA.getAttribute('href')).toBe(`/console?card=${CARD_A}`)
    expect(linkB.getAttribute('href')).toBe(`/console?card=${CARD_B}`)

    // Initially no ?card is selected: none of the four card-scoped surfaces mount.
    expect(container.querySelector('.caseroom')).toBeNull()
    expect(container.querySelector('section[aria-label="What holds this card open"]')).toBeNull()
    expect(container.querySelector('section[aria-label="Late disposition facts"]')).toBeNull()
    expect(container.querySelector('.ledgrid')).toBeNull()

    // Type an unsent draft into Dispatch's assign-case form before navigating.
    const assignInput = await screen.findByLabelText('The card to assign, by its id') as HTMLInputElement
    fireEvent.change(assignInput, { target: { value: 'draft-kept-in-memory' } })
    expect(assignInput.value).toBe('draft-kept-in-memory')

    const whoamiBefore = seen.filter((u) => u.endsWith('/session/whoami')).length

    // Click Storm row A: router updates ?card=CARD_A and mounts all four panels.
    fireEvent.click(linkA)

    await waitFor(() => {
      expect(router.state.location.searchStr).toBe(`?card=${CARD_A}`)
      expect(container.querySelector('.caseroom code.mono')?.textContent).toBe(CARD_A)
      expect(container.querySelector('.caseroom')?.textContent).toContain('owner-alpha')
      expect(container.querySelector('section[aria-label="What holds this card open"]')?.textContent)
        .toContain(TASK_A)
      expect(container.querySelector('section[aria-label="Late disposition facts"]')?.textContent)
        .toContain('wo-alpha-1')
      expect(container.querySelector('.ledgrid')?.textContent).toContain(`actor-${CARD_A}`)
    })

    // In-memory session and draft survived the SPA click.
    expect(seen.filter((u) => u.endsWith('/session/whoami')).length).toBe(whoamiBefore)
    expect((screen.getByLabelText('The card to assign, by its id') as HTMLInputElement).value)
      .toBe('draft-kept-in-memory')

    // Click Storm row B: all four card-scoped panels switch reactively to CARD_B.
    fireEvent.click(linkB)

    await waitFor(() => {
      expect(router.state.location.searchStr).toBe(`?card=${CARD_B}`)
      expect(container.querySelector('.caseroom code.mono')?.textContent).toBe(CARD_B)
      expect(container.querySelector('.caseroom')?.textContent).toContain('owner-beta')
      expect(container.querySelector('.caseroom')?.textContent).not.toContain('owner-alpha')
      expect(container.querySelector('section[aria-label="What holds this card open"]')?.textContent)
        .toContain(TASK_B)
      expect(container.querySelector('section[aria-label="What holds this card open"]')?.textContent)
        .not.toContain(TASK_A)
      expect(container.querySelector('section[aria-label="Late disposition facts"]')?.textContent)
        .toContain('wo-beta-2')
      expect(container.querySelector('section[aria-label="Late disposition facts"]')?.textContent)
        .not.toContain('wo-alpha-1')
      expect(container.querySelector('.ledgrid')?.textContent).toContain(`actor-${CARD_B}`)
      expect(container.querySelector('.ledgrid')?.textContent).not.toContain(`actor-${CARD_A}`)
    })

    // Clearing ?card via router unmounts all four card-scoped surfaces.
    await act(async () => {
      await router.navigate({ href: '/console' })
    })
    await waitFor(() => {
      expect(container.querySelector('.caseroom')).toBeNull()
      expect(container.querySelector('section[aria-label="What holds this card open"]')).toBeNull()
      expect(container.querySelector('section[aria-label="Late disposition facts"]')).toBeNull()
      expect(container.querySelector('.ledgrid')).toBeNull()
    })
  })

  it('falls back safely to window.location.search and popstate when ConsoleShell is mounted outside a router', async () => {
    mockWorld()
    window.history.replaceState({}, '', `/console?card=${CARD_A}`)
    const { container } = render(<ConsoleShell />)

    await waitFor(() => {
      expect(container.querySelector('.caseroom code.mono')?.textContent).toBe(CARD_A)
      expect(container.querySelector('.caseroom')?.textContent).toContain('owner-alpha')
    })

    // Updating window.location + popstate switches reactively outside a router too.
    act(() => {
      window.history.pushState({}, '', `/console?card=${CARD_B}`)
      window.dispatchEvent(new PopStateEvent('popstate'))
    })

    await waitFor(() => {
      expect(container.querySelector('.caseroom code.mono')?.textContent).toBe(CARD_B)
      expect(container.querySelector('.caseroom')?.textContent).toContain('owner-beta')
    })
  })

  it('reacts to history back/forward, respects modified clicks, and overrides legacy window.history.replaceState on SPA navigation', async () => {
    mockWorld()
    window.history.replaceState({}, '', `/console?card=${CARD_A}`)
    router.update({ history: createMemoryHistory({ initialEntries: ['/console'] }) })
    await router.load()
    const { container } = render(<RouterProvider router={router} />)

    // Legacy replaceState seeds CARD_A even when memory history starts at /console.
    await waitFor(() => {
      expect(container.querySelector('.caseroom code.mono')?.textContent).toBe(CARD_A)
      expect(container.querySelector('.caseroom')?.textContent).toContain('owner-alpha')
    })

    // Ctrl+click on Storm link B does not hijack SPA navigation.
    const linkB = await screen.findByRole('link', { name: CARD_B })
    fireEvent.click(linkB, { ctrlKey: true })
    expect(router.state.location.searchStr).toBe('')
    expect(container.querySelector('.caseroom code.mono')?.textContent).toBe(CARD_A)

    // Plain click switches to CARD_B.
    fireEvent.click(linkB)
    await waitFor(() => {
      expect(router.state.location.searchStr).toBe(`?card=${CARD_B}`)
      expect(container.querySelector('.caseroom code.mono')?.textContent).toBe(CARD_B)
      expect(container.querySelector('.caseroom')?.textContent).toContain('owner-beta')
    })

    // History back returns to /console and clears all card-scoped surfaces
    // without resurrecting stale window.location.search CARD_A.
    act(() => {
      router.history.back()
    })
    await waitFor(() => {
      expect(router.state.location.searchStr).toBe('')
      expect(container.querySelector('.caseroom')).toBeNull()
      expect(container.querySelector('section[aria-label="What holds this card open"]')).toBeNull()
      expect(container.querySelector('section[aria-label="Late disposition facts"]')).toBeNull()
      expect(container.querySelector('.ledgrid')).toBeNull()
    })
  })

  it('ignores whitespace-only ?card= query values without mounting card-scoped panels', async () => {
    const seen = mockWorld()
    router.update({ history: createMemoryHistory({ initialEntries: ['/console?card=%20%20%20'] }) })
    await router.load()
    const { container } = render(<RouterProvider router={router} />)

    await screen.findByRole('link', { name: CARD_A })
    expect(container.querySelector('.caseroom')).toBeNull()
    expect(container.querySelector('section[aria-label="What holds this card open"]')).toBeNull()
    expect(container.querySelector('section[aria-label="Late disposition facts"]')).toBeNull()
    expect(container.querySelector('.ledgrid')).toBeNull()
    expect(seen.some((u) => u.includes('/cards/'))).toBe(false)
  })

  it('encodes traversal/fragment ?card= in CaseRoom fetch and handles malformed 200 payloads without crashing into Stranded', async () => {
    const traversal = '../escalations#'
    const encoded = encodeURIComponent(traversal)
    const seen: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      seen.push(url)
      if (url.endsWith('/session/whoami')) return Promise.resolve(json(SEAT))
      if (url.endsWith('/send-posture')) {
        return Promise.resolve(json({
          sends_open: true,
          frozen_for_campus: false,
          thrown_by: null,
          reason: null,
          at: null,
          last_beat_at: null,
          campus_episode: null,
        }))
      }
      if (url.endsWith('/escalations')) return Promise.resolve(json({ escalations: [] }))
      if (url.endsWith('/quarantine')) return Promise.resolve(json({ quarantined: [] }))
      if (url.endsWith('/dispatch')) {
        return Promise.resolve(json({ pages: [], assignments: [], follow_ups: [] }))
      }
      if (url.endsWith('/record-requests')) {
        return Promise.resolve(json({ detail: 'no shield role' }, 403))
      }
      if (url.endsWith('/queue')) {
        return Promise.resolve(json({
          rows: [],
          total: 0,
          assist_banner: null,
          backlog: {
            waiting: 0,
            waiting_tripwire: 0,
            oldest_enqueued_at: null,
            waiting_deferred: 0,
          },
        }))
      }
      if (url === `/api/console/cards/${encoded}/notices`) {
        return Promise.resolve(json({ escalations: [] }, 200))
      }
      return Promise.resolve(json({ detail: 'not readable' }, 404))
    })

    router.update({ history: createMemoryHistory({ initialEntries: [`/console?card=${encoded}`] }) })
    await router.load()
    const { container } = render(<RouterProvider router={router} />)

    await waitFor(() => {
      expect(container.querySelector('.caseroom')?.textContent)
        .toContain('the read answered with no record')
    })
    expect(seen).toContain(`/api/console/cards/${encoded}/notices`)
    expect(seen).not.toContain(`/api/console/cards/${traversal}/notices`)
    expect(document.querySelector('[data-standing-safety-fallback]')).toBeNull()
  })

  it('reloads CaseRoom(A2) when an in-flight approval started on A1 settles 200 OK after switching A -> B -> A', async () => {
    let noticeAState: 'pending_approval' | 'approved' = 'pending_approval'
    let resolveApprove!: (r: Response) => void
    const approvePending = new Promise<Response>((resolve) => {
      resolveApprove = resolve
    })

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (url.endsWith('/session/whoami')) return Promise.resolve(json(SEAT))
      if (url.endsWith('/send-posture')) {
        return Promise.resolve(json({
          sends_open: true,
          frozen_for_campus: false,
          thrown_by: null,
          reason: null,
          at: null,
          last_beat_at: null,
          campus_episode: null,
        }))
      }
      if (url.endsWith('/escalations')) return Promise.resolve(json({ escalations: [] }))
      if (url.endsWith('/quarantine')) return Promise.resolve(json({ quarantined: [] }))
      if (url.endsWith('/dispatch')) {
        return Promise.resolve(json({ pages: [], assignments: [], follow_ups: [] }))
      }
      if (url.endsWith('/record-requests')) {
        return Promise.resolve(json({ detail: 'no shield role' }, 403))
      }
      if (url.endsWith('/queue')) {
        return Promise.resolve(json({
          rows: [
            queueRow(CARD_A, 'Cadwell north stairwell dark'),
            queueRow(CARD_B, 'Hargrove east door jammed'),
          ],
          total: 2,
          assist_banner: null,
          backlog: {
            waiting: 0,
            waiting_tripwire: 0,
            oldest_enqueued_at: null,
            waiting_deferred: 0,
          },
        }))
      }
      if (init?.method === 'POST' && url === `/api/console/notices/${NOTICE_A}/approve`) {
        return approvePending
      }
      if (url.endsWith(`/cards/${CARD_A}/notices`)) {
        return Promise.resolve(json({
          card_id: CARD_A,
          notices: [{
            notice_id: NOTICE_A,
            state: noticeAState,
            owner_ref: 'owner-alpha',
            urgency: 'urgent',
            harm_correction: false,
            expiry: '2026-12-01T20:00:00.000Z',
            approval: noticeAState === 'approved'
              ? { approver_ref: SEAT.handle, reason: 'confirmed stairwell outage', approved_at: AT }
              : null,
            recipient_count: 12,
            deliveries: [],
            confession: null,
            words: {
              source: noticeAState === 'approved' ? 'signed_artifact' : 'notice_columns',
              body: `Notice body for ${CARD_A}`,
              refusal: null,
              instruction: null,
            },
          }],
        }))
      }
      if (url.endsWith(`/cards/${CARD_B}/notices`)) {
        return Promise.resolve(json(noticesFor(CARD_B, NOTICE_B, 'owner-beta')))
      }
      if (url.endsWith(`/cards/${CARD_A}/holds`)) return Promise.resolve(json(holdsFor(CARD_A, TASK_A)))
      if (url.endsWith(`/cards/${CARD_B}/holds`)) return Promise.resolve(json(holdsFor(CARD_B, TASK_B)))
      if (url.endsWith(`/cards/${CARD_A}/late-disposition`)) return Promise.resolve(json(lateFor(CARD_A, 'wo-alpha-1')))
      if (url.endsWith(`/cards/${CARD_B}/late-disposition`)) return Promise.resolve(json(lateFor(CARD_B, 'wo-beta-2')))
      if (url.includes(`/cards/${CARD_A}/ledger`)) return Promise.resolve(json(ledgerFor(CARD_A, 'ev-alpha-1')))
      if (url.includes(`/cards/${CARD_B}/ledger`)) return Promise.resolve(json(ledgerFor(CARD_B, 'ev-beta-2')))
      return Promise.resolve(json({ detail: `unserved ${url}` }, 404))
    })

    router.update({ history: createMemoryHistory({ initialEntries: [`/console?card=${CARD_A}`] }) })
    await router.load()
    const { container } = render(<RouterProvider router={router} />)

    // A1 renders pending_approval with SignPanel ready once reason is typed.
    const reasonInput = await waitFor(() => {
      const el = container.querySelector<HTMLInputElement>(`#why-${NOTICE_A}`)
      expect(el).not.toBeNull()
      return el!
    })
    fireEvent.change(reasonInput, { target: { value: 'confirmed stairwell outage' } })
    const signBtn = container.querySelector<HTMLButtonElement>('.theact:not(.refuseact) .signhold')!
    expect(signBtn.disabled).toBe(false)

    // Hold to commit on A1; POST /approve stays in flight.
    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] })
    fireEvent.pointerDown(signBtn)
    await act(async () => {
      await vi.advanceTimersByTimeAsync(HOLD_MS)
    })
    vi.useRealTimers()
    vi.setSystemTime(NOW)

    // Switch A -> B (unmounts A1).
    const linkB = await screen.findByRole('link', { name: CARD_B })
    fireEvent.click(linkB)
    await waitFor(() => {
      expect(container.querySelector('.caseroom code.mono')?.textContent).toBe(CARD_B)
      expect(container.querySelector('.caseroom')?.textContent).toContain('owner-beta')
    })

    // Switch B -> A (mounts A2 while A1's approve POST is still in flight).
    const linkA = await screen.findByRole('link', { name: CARD_A })
    fireEvent.click(linkA)
    await waitFor(() => {
      expect(container.querySelector('.caseroom code.mono')?.textContent).toBe(CARD_A)
      expect(container.querySelector('.casenote > .notekick')?.textContent).toContain('awaiting signature')
      expect(container.querySelector<HTMLButtonElement>('.theact:not(.refuseact) .signhold')?.disabled).toBe(true)
    })

    // A1's approve POST settles 200 OK on the server.
    noticeAState = 'approved'
    await act(async () => {
      resolveApprove(json({ approval_id: 'ap-1', state: 'approved', approved_by: SEAT.handle }, 200))
      await Promise.resolve()
    })

    // A2 must reload and show the settled approved state, not stay stuck on pending_approval.
    await waitFor(() => {
      expect(container.querySelector('.casenote > .notekick')?.textContent).toContain('signed, not yet sent')
      expect(container.querySelector('.caseroom .signhold')).toBeNull()
      expect(container.querySelector('.caseroom')?.textContent).toContain(SEAT.handle)
    })
  })

  it('reloads Holds(A2) when an in-flight TaskRow answer started on Holds(A1) settles 200 OK after switching A -> B -> A', async () => {
    let taskAOpen = true
    let resolveTask!: (r: Response) => void
    const taskPending = new Promise<Response>((resolve) => {
      resolveTask = resolve
    })

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (url.endsWith('/session/whoami')) return Promise.resolve(json(SEAT))
      if (url.endsWith('/send-posture')) {
        return Promise.resolve(json({
          sends_open: true,
          frozen_for_campus: false,
          thrown_by: null,
          reason: null,
          at: null,
          last_beat_at: null,
          campus_episode: null,
        }))
      }
      if (url.endsWith('/escalations')) return Promise.resolve(json({ escalations: [] }))
      if (url.endsWith('/quarantine')) return Promise.resolve(json({ quarantined: [] }))
      if (url.endsWith('/dispatch')) {
        return Promise.resolve(json({ pages: [], assignments: [], follow_ups: [] }))
      }
      if (url.endsWith('/record-requests')) {
        return Promise.resolve(json({ detail: 'no shield role' }, 403))
      }
      if (url.endsWith('/queue')) {
        return Promise.resolve(json({
          rows: [
            queueRow(CARD_A, 'Cadwell north stairwell dark'),
            queueRow(CARD_B, 'Hargrove east door jammed'),
          ],
          total: 2,
          assist_banner: null,
          backlog: {
            waiting: 0,
            waiting_tripwire: 0,
            oldest_enqueued_at: null,
            waiting_deferred: 0,
          },
        }))
      }
      if (init?.method === 'POST' && url === `/api/console/stale/${TASK_A}/resolve`) {
        return taskPending
      }
      if (url.endsWith(`/cards/${CARD_A}/holds`)) {
        return Promise.resolve(json({
          card_id: CARD_A,
          overlay: 'none',
          live_overlays: [],
          unserved: [],
          in_flight: [],
          open_tasks: taskAOpen ? [{ task_id: TASK_A, kind: 'waiting_card', opened_at: AT }] : [],
          correction_holds: [],
          rest_holds: [],
        }))
      }
      if (url.endsWith(`/cards/${CARD_B}/holds`)) return Promise.resolve(json(holdsFor(CARD_B, TASK_B)))
      if (url.endsWith(`/cards/${CARD_A}/notices`)) return Promise.resolve(json(noticesFor(CARD_A, NOTICE_A, 'owner-alpha')))
      if (url.endsWith(`/cards/${CARD_B}/notices`)) return Promise.resolve(json(noticesFor(CARD_B, NOTICE_B, 'owner-beta')))
      if (url.endsWith(`/cards/${CARD_A}/late-disposition`)) return Promise.resolve(json(lateFor(CARD_A, 'wo-alpha-1')))
      if (url.endsWith(`/cards/${CARD_B}/late-disposition`)) return Promise.resolve(json(lateFor(CARD_B, 'wo-beta-2')))
      if (url.includes(`/cards/${CARD_A}/ledger`)) return Promise.resolve(json(ledgerFor(CARD_A, 'ev-alpha-1')))
      if (url.includes(`/cards/${CARD_B}/ledger`)) return Promise.resolve(json(ledgerFor(CARD_B, 'ev-beta-2')))
      return Promise.resolve(json({ detail: `unserved ${url}` }, 404))
    })

    router.update({ history: createMemoryHistory({ initialEntries: [`/console?card=${CARD_A}`] }) })
    await router.load()
    const { container } = render(<RouterProvider router={router} />)

    // Holds(A1) renders TASK_A with its answer input ready.
    const taskInput = await waitFor(() => {
      const el = container.querySelector<HTMLInputElement>(`#hold-task-${TASK_A}`)
      expect(el).not.toBeNull()
      return el!
    })
    fireEvent.change(taskInput, { target: { value: 'checked Cadwell stairwell and confirmed team on site' } })
    const holdBtn = taskInput.closest('.escact')!.querySelector<HTMLButtonElement>('.signhold')!
    expect(holdBtn.disabled).toBe(false)

    // Hold to commit on Holds(A1); POST /stale/{TASK_A}/resolve stays in flight.
    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] })
    fireEvent.pointerDown(holdBtn)
    await act(async () => {
      await vi.advanceTimersByTimeAsync(HOLD_MS)
    })
    vi.useRealTimers()
    vi.setSystemTime(NOW)

    // Switch A -> B (unmounts Holds(A1)).
    const linkB = await screen.findByRole('link', { name: CARD_B })
    fireEvent.click(linkB)
    await waitFor(() => {
      expect(container.querySelector('section[aria-label="What holds this card open"]')?.textContent)
        .toContain(TASK_B)
    })

    // Switch B -> A (mounts Holds(A2) while A1's resolve POST is still in flight).
    const linkA = await screen.findByRole('link', { name: CARD_A })
    fireEvent.click(linkA)
    await waitFor(() => {
      const inputA2 = container.querySelector<HTMLInputElement>(`#hold-task-${TASK_A}`)
      expect(inputA2).not.toBeNull()
      expect(inputA2!.disabled).toBe(true)
      expect(inputA2!.closest('.escact')!.querySelector<HTMLButtonElement>('.signhold')!.disabled).toBe(true)
    })

    // A1's resolve POST settles 200 OK on the server.
    taskAOpen = false
    await act(async () => {
      resolveTask(json({ task_id: TASK_A, resolved_by: SEAT.handle }, 200))
      await Promise.resolve()
    })

    // Holds(A2) must reload immediately and stop showing TASK_A open or an unlocked input.
    await waitFor(() => {
      const holdsEl = container.querySelector('section[aria-label="What holds this card open"]')
      expect(holdsEl?.textContent).toContain('Nothing holds this card open')
      expect(container.querySelector(`#hold-task-${TASK_A}`)).toBeNull()
    })
  })

  it('handles ?card=toString safely and isolates settlement reloads per signed-in seat', async () => {
    const OTHER_SEAT = {
      operator_id: '00000000-0000-4000-8000-0000000000bb',
      handle: 'ops-lead',
      display_name: 'Ops Lead',
      tenant_id: '00000000-0000-4000-8000-000000000002',
      seat: 'Northbrook College (synthetic) · Ops Lead',
    }
    let activeSeat = SEAT
    let noticeState: 'pending_approval' | 'approved' = 'pending_approval'
    let resolveApprove!: (r: Response) => void
    const approvePending = new Promise<Response>((resolve) => {
      resolveApprove = resolve
    })
    let seat2NoticeFetches = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (url.endsWith('/session/whoami')) return Promise.resolve(json(activeSeat))
      if (url.endsWith('/send-posture')) {
        return Promise.resolve(json({
          sends_open: true,
          frozen_for_campus: false,
          thrown_by: null,
          reason: null,
          at: null,
          last_beat_at: null,
          campus_episode: null,
        }))
      }
      if (url.endsWith('/escalations')) return Promise.resolve(json({ escalations: [] }))
      if (url.endsWith('/quarantine')) return Promise.resolve(json({ quarantined: [] }))
      if (url.endsWith('/dispatch')) {
        return Promise.resolve(json({ pages: [], assignments: [], follow_ups: [] }))
      }
      if (url.endsWith('/record-requests')) {
        return Promise.resolve(json({ detail: 'no shield role' }, 403))
      }
      if (url.endsWith('/queue')) {
        return Promise.resolve(json({
          rows: [],
          total: 0,
          assist_banner: null,
          backlog: {
            waiting: 0,
            waiting_tripwire: 0,
            oldest_enqueued_at: null,
            waiting_deferred: 0,
          },
        }))
      }
      if (init?.method === 'POST' && url === `/api/console/notices/${NOTICE_A}/approve`) {
        return approvePending
      }
      if (url === '/api/console/cards/toString/notices') {
        if (activeSeat.handle === OTHER_SEAT.handle) {
          seat2NoticeFetches += 1
          return Promise.resolve(json({ detail: 'no notice record is readable for that card from this seat' }, 404))
        }
        return Promise.resolve(json({
          card_id: 'toString',
          notices: [{
            notice_id: NOTICE_A,
            state: noticeState,
            owner_ref: 'owner-alpha',
            urgency: 'urgent',
            harm_correction: false,
            expiry: '2026-12-01T20:00:00.000Z',
            approval: null,
            recipient_count: 12,
            deliveries: [],
            confession: null,
            words: {
              source: 'notice_columns',
              body: 'Notice body for toString',
              refusal: null,
              instruction: null,
            },
          }],
        }))
      }
      if (url === '/api/console/cards/toString/holds') {
        return Promise.resolve(json({
          card_id: 'toString',
          overlay: 'none',
          live_overlays: [],
          unserved: [],
          in_flight: [],
          open_tasks: [],
          correction_holds: [],
          rest_holds: [],
        }))
      }
      if (url === '/api/console/cards/toString/late-disposition') {
        return Promise.resolve(json({ detail: 'not readable' }, 404))
      }
      if (url.includes('/api/console/cards/toString/ledger')) {
        return Promise.resolve(json(ledgerFor('toString', 'ev-proto-1')))
      }
      return Promise.resolve(json({ detail: `unserved ${url}` }, 404))
    })

    router.update({ history: createMemoryHistory({ initialEntries: ['/console?card=toString'] }) })
    await router.load()
    const { container } = render(<RouterProvider router={router} />)

    // Prototype key `toString` mounts cleanly for Seat 1 and accepts a hold-to-sign.
    const reasonInput = await waitFor(() => {
      const el = container.querySelector<HTMLInputElement>(`#why-${NOTICE_A}`)
      expect(el).not.toBeNull()
      return el!
    })
    expect(container.querySelector('.caseroom code.mono')?.textContent).toBe('toString')
    fireEvent.change(reasonInput, { target: { value: 'confirmed proto-key card' } })
    const signBtn = container.querySelector<HTMLButtonElement>('.theact:not(.refuseact) .signhold')!

    vi.useFakeTimers({ toFake: ['setTimeout', 'clearTimeout'] })
    fireEvent.pointerDown(signBtn)
    await act(async () => {
      await vi.advanceTimersByTimeAsync(HOLD_MS)
    })
    vi.useRealTimers()
    vi.setSystemTime(NOW)

    // Another tab switches the cookie to OTHER_SEAT; window focus recheck swaps seats.
    activeSeat = OTHER_SEAT
    fireEvent(window, new Event('focus'))
    await waitFor(() => {
      expect(container.querySelector('.mast .meta')?.textContent).toBe(OTHER_SEAT.seat)
      expect(container.querySelector('.caseroom')?.textContent).toContain('no notice record')
    })
    const fetchesBeforeSettle = seat2NoticeFetches
    expect(fetchesBeforeSettle).toBe(1)

    // Seat 1's earlier approve POST settles 200 OK; Seat 2 must NOT get a redundant 404 refetch.
    noticeState = 'approved'
    await act(async () => {
      resolveApprove(json({ approval_id: 'ap-proto', state: 'approved', approved_by: SEAT.handle }, 200))
      await Promise.resolve()
    })
    await waitFor(() => {
      expect(container.querySelector('.caseroom')?.textContent).toContain('no notice record')
    })
    expect(seat2NoticeFetches).toBe(fetchesBeforeSettle)
  })
})
