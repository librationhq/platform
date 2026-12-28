// Wave O — issue 3748 Group 3 Quiet Cockpit Governed Emergency Handoff Controls.
// Covers all 6 governed emergency-handoff endpoints, client UUID request_id
// idempotency & rotation, HoldToSign hardening (900ms hold, contextmenu,
// modifier guard, 450ms cancel drain, post-409 fresh tap, draft-change cancel,
// mid-flight .confirmstep interlock, focus recovery), DON'T 6 visible fallback,
// Ruling 140 shield-seat 403 silent degrade, issue 1090 multi-row accessible names,
// card-switch isolation, and axe-core WCAG 2.2 AA compliance (collapsed & expanded).
import { act, cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import axe from 'axe-core'
import { Profiler, type ReactNode } from 'react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { router } from '../router'
import {
  EmergencyHandoff,
  HOLD_MS,
  type CardHandoffRead,
  type HandoffEpisode,
  type InspectedArtifact,
  type Seat,
} from './EmergencyHandoff'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const SEAT_B: Seat = { handle: 'ops-patel', display_name: 'Ops Patel' }

const CARD_1 = '11111111-1111-4111-8111-111111111101'
const CARD_2 = '11111111-1111-4111-8111-111111111102'
const EP_1 = '22222222-2222-4222-8222-222222222201'
const EP_2 = '22222222-2222-4222-8222-222222222202'
const EP_3 = '22222222-2222-4222-8222-222222222203'
const ART_1 = '33333333-3333-4333-8333-333333333301'
const ART_2 = '33333333-3333-4333-8333-333333333302'
const REQ_SEED = '44444444-4444-4444-8444-444444444401'
const ATTEMPT_1 = '55555555-5555-4555-8555-555555555501'
const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/
const CURSOR_1 = 'eyJlcGlzb2RlX2lkIjoiMjIyMjIyMjItMjIyMi00MjIyLTgyMjItMjIyMjIyMjIyMjAxIn0='

const WCAG22_RUN_ONLY = {
  type: 'tag' as const,
  values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'],
}

function makeEpisode(overrides: Partial<HandoffEpisode> = {}): HandoffEpisode {
  return {
    episode_id: EP_1,
    card_id: CARD_1,
    origin_at: '2026-12-20T18:00:00.000Z',
    origin_basis: 'callback_stage',
    first_due_at: '2026-12-20T18:01:00.000Z',
    predecessor: { seq: 12 },
    phase: 'manual_required',
    manual_reason: 'shadow_relay',
    artifact_id: ART_1,
    artifact_sha256: 'a'.repeat(64),
    contact_index: 0,
    next_due_at: null,
    owner_operator_id: null,
    owner_handle: null,
    owner_status: 'unassigned',
    page_id: null,
    page_status: 'not_due',
    first_attempt_at: null,
    first_deadline_missed_at: null,
    last_observed_at: '2026-12-20T18:02:00.000Z',
    recovery_pending: false,
    attempts: [
      {
        attempt_id: ATTEMPT_1,
        contact_index: 0,
        status: 'prepared',
        entry_at: null,
        observed_at: null,
        outcome: null,
        receipt_sha256: null,
        outbox_state: 'pending',
        contact_ref: 'oncall-primary',
      },
    ],
    ...overrides,
  }
}

function makeArtifact(overrides: Partial<InspectedArtifact> = {}): InspectedArtifact {
  return {
    artifact_id: ART_1,
    request_id: REQ_SEED,
    mode: 'human_relay',
    revision: 1,
    artifact_sha256: 'b'.repeat(64),
    ratified_by: 'dean-rivera',
    owner_handle: 'ops-lead',
    valid_from: '2026-12-20T18:00:00.000Z',
    expires_at: '2026-12-27T18:00:00.000Z',
    settings_version: 1,
    replaces_artifact_id: null,
    graph_release_ref: 'graph-rel-01',
    class: 'emergency_handoff',
    simulation: true,
    contacts: [
      { contact_ref: 'oncall-primary', endpoint: '555-0101' },
      { contact_ref: 'oncall-backup', endpoint: '555-0102' },
    ],
    template_text: 'Fictional emergency handoff for card {card_id}; report {report_id}. Use the campus manual safety protocol.',
    slot_types: { card_id: 'uuid', report_id: 'uuid' },
    revocation: null,
    effective_status: 'valid',
    proof_status: 'sealed',
    runtime_reason: null,
    ...overrides,
  }
}

function makeCardHandoff(overrides: Partial<CardHandoffRead> = {}): CardHandoffRead {
  return {
    card_id: CARD_1,
    overlay: 'contact_attempted',
    episode: makeEpisode(),
    eligibility: 'eligible',
    reason_code: 'eligible',
    ...overrides,
  }
}

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function deferred<T>() {
  let resolve!: (value: T) => void
  let reject!: (reason?: unknown) => void
  const promise = new Promise<T>((res, rej) => {
    resolve = res
    reject = rej
  })
  return { promise, resolve, reject }
}

function SeatDraftHarness({ seatHandle, children }: { seatHandle: string; children: ReactNode }) {
  const store = useSeatMemory(seatHandle)
  return <Drafts.Provider value={store}>{children}</Drafts.Provider>
}

function renderPanel(props: {
  seat?: Seat | null
  cardId?: string | null
  defaultOpen?: boolean
} = {}) {
  const seat = props.seat === undefined ? SEAT : props.seat
  return render(
    <SeatMemoryScope>
      <SeatDraftHarness seatHandle={seat ? seat.handle : ''}>
        <main className="console">
          <EmergencyHandoff
            seat={seat}
            cardId={props.cardId === undefined ? null : props.cardId}
            defaultOpen={props.defaultOpen}
          />
        </main>
      </SeatDraftHarness>
    </SeatMemoryScope>,
  )
}

function expandDisclosure(container: HTMLElement) {
  const summary = container.querySelector('details.card.esccard > summary')
  expect(summary).toBeTruthy()
  fireEvent.click(summary!)
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
  window.history.replaceState(null, '', '/')
})

describe('EmergencyHandoff — collapsed disclosure & mount lifecycle', () => {
  it('starts collapsed with zero fetches and zero form controls until expanded, then shows F5 DRAFT mark and reads open handoffs', async () => {
    const urls: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      urls.push(url)
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return jsonResponse({ items: [], next_cursor: null })
      }
      if (url === `/api/console/cards/${CARD_1}/emergency-handoff`) {
        return jsonResponse(makeCardHandoff({ episode: null, eligibility: 'no_compatible_predecessor', reason_code: 'no_compatible_predecessor' }))
      }
      throw new Error(`unexpected GET ${url}`)
    })

    const { container } = renderPanel({ cardId: CARD_1 })
    const details = container.querySelector('details.card.esccard') as HTMLDetailsElement | null
    expect(details).toBeTruthy()
    expect(details!.open).toBe(false)
    expect(urls).toEqual([])
    expect(container.querySelectorAll('button, input, select, textarea')).toHaveLength(0)

    expandDisclosure(container)
    expect(details!.open).toBe(true)

    await waitFor(() => {
      expect(urls).toContain('/api/console/emergency-handoffs?scope=open&limit=50')
      expect(urls).toContain(`/api/console/cards/${CARD_1}/emergency-handoff`)
    })
    expect(screen.getAllByText('DRAFT, not locked')).toHaveLength(1)
    expect(await screen.findByText(/no open emergency handoff episodes/i)).toBeTruthy()
  })
})

describe('EmergencyHandoff — Control 1: ratify / replace artifact', () => {
  it('posts exact 7-key schema with canonical client UUID request_id, replays identically on 503 retry, rotates on edit and after 201, and focuses top status', async () => {
    const posts: Array<{ url: string; body: Record<string, unknown> }> = []
    let postAttempt = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url === '/api/console/emergency-handoff/artifacts') {
        const parsed = JSON.parse(String(init.body)) as Record<string, unknown>
        posts.push({ url, body: parsed })
        postAttempt += 1
        if (postAttempt === 1) {
          return jsonResponse(
            { detail: { code: 'temporarily_unavailable', message: 'The result is not confirmed. Read or replay this request identifier.' } },
            503,
          )
        }
        return jsonResponse({
          artifact_id: ART_2,
          request_id: parsed.request_id,
          mode: parsed.mode,
          revision: 2,
          artifact_sha256: 'c'.repeat(64),
          ratified_by: SEAT.handle,
          owner_handle: parsed.owner_handle,
          valid_from: '2026-12-20T19:00:00.000Z',
          expires_at: '2026-12-27T19:00:00.000Z',
          settings_version: 1,
          replaces_artifact_id: parsed.replaces_artifact_id,
          graph_release_ref: 'graph-rel-01',
          class: 'emergency_handoff',
          simulation: true,
        }, 201)
      }
      if (url === `/api/console/emergency-handoff/artifacts/${ART_2}`) {
        return jsonResponse(makeArtifact({ artifact_id: ART_2, revision: 2, replaces_artifact_id: ART_1 }))
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return jsonResponse({ items: [], next_cursor: null })
      }
      throw new Error(`unexpected ${init?.method || 'GET'} ${url}`)
    })

    const { container } = renderPanel({ defaultOpen: true })
    await screen.findByText(/no open emergency handoff episodes/i)

    const ownerInput = screen.getByLabelText(/owner handle/i)
    const replacesInput = screen.getByLabelText(/replaces artifact id/i)
    const modeSelect = screen.getByLabelText(/handoff mode/i)
    const c1Ref = screen.getByLabelText(/contact 1 ref/i)
    const c1Endpoint = screen.getByLabelText(/contact 1 endpoint/i)
    const reasonInput = screen.getByLabelText(/why you are ratifying this handoff artifact/i)
    const holdBtn = screen.getByRole('button', { name: /hold to ratify handoff artifact/i }) as HTMLButtonElement

    expect(holdBtn.disabled).toBe(true)

    fireEvent.change(ownerInput, { target: { value: 'ops-lead' } })
    fireEvent.change(replacesInput, { target: { value: ART_1 } })
    fireEvent.change(modeSelect, { target: { value: 'fake_auto' } })
    fireEvent.change(c1Ref, { target: { value: 'oncall-primary' } })
    // Reject non-555-01xx fictional endpoint
    fireEvent.change(c1Endpoint, { target: { value: '555-0299' } })
    fireEvent.change(reasonInput, { target: { value: 'Quarterly drill update.' } })
    expect(holdBtn.disabled).toBe(true)
    expect(c1Endpoint.getAttribute('aria-invalid')).toBe('true')

    // Fix endpoint to reserved fictional 555-0101 and add a second contact
    fireEvent.change(c1Endpoint, { target: { value: '555-0101' } })
    fireEvent.click(screen.getByRole('button', { name: /add contact/i }))
    fireEvent.change(screen.getByLabelText(/contact 2 ref/i), { target: { value: 'oncall-backup' } })
    fireEvent.change(screen.getByLabelText(/contact 2 endpoint/i), { target: { value: '555-0102' } })

    // ZWSP-only reason must refuse to arm
    fireEvent.change(reasonInput, { target: { value: '\u200b' } })
    expect(holdBtn.disabled).toBe(true)

    // Visible reason arms
    fireEvent.change(reasonInput, { target: { value: 'Standing ladder update for winter term.' } })
    expect(holdBtn.disabled).toBe(false)

    // Attempt 1 via confirmstep -> 503 uncertain ACK
    fireEvent.click(holdBtn)
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))
    expect(await screen.findByText(/The result is not confirmed/i)).toBeTruthy()
    expect(posts).toHaveLength(1)
    const firstReqId = String(posts[0].body.request_id)
    expect(firstReqId).toMatch(UUID_RE)
    expect(Object.keys(posts[0].body).sort()).toEqual([
      'contacts', 'mode', 'owner_handle', 'reason', 'replaces_artifact_id', 'request_id', 'template_id',
    ])
    expect(posts[0].body).toEqual({
      request_id: firstReqId,
      replaces_artifact_id: ART_1,
      reason: 'Standing ladder update for winter term.',
      owner_handle: 'ops-lead',
      contacts: [
        { contact_ref: 'oncall-primary', endpoint: '555-0101' },
        { contact_ref: 'oncall-backup', endpoint: '555-0102' },
      ],
      template_id: 'fictional_referral_v1',
      mode: 'fake_auto',
    })

    // Attempt 2 WITHOUT editing -> MUST replay IDENTICAL request_id idempotently!
    fireEvent.click(holdBtn)
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))
    await waitFor(() => expect(posts).toHaveLength(2))
    expect(posts[1].body.request_id).toBe(firstReqId)

    // Drafts cleared on 201 and focus lands on top status!
    const topStatus = container.querySelector('p[role="status"][tabindex="-1"]') as HTMLElement
    await waitFor(() => {
      expect(topStatus.textContent).toContain(ART_2)
      expect(document.activeElement).toBe(topStatus)
    })
    expect((reasonInput as HTMLInputElement).value).toBe('')

    // Subsequent submission MUST rotate to a fresh client UUID request_id!
    fireEvent.change(ownerInput, { target: { value: 'ops-lead' } })
    fireEvent.change(screen.getByLabelText(/contact 1 ref/i), { target: { value: 'oncall-primary' } })
    fireEvent.change(screen.getByLabelText(/contact 1 endpoint/i), { target: { value: '555-0103' } })
    fireEvent.change(reasonInput, { target: { value: 'Fresh ratification after previous commit.' } })
    fireEvent.click(holdBtn)
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))
    await waitFor(() => expect(posts).toHaveLength(3))
    expect(String(posts[2].body.request_id)).toMatch(UUID_RE)
    expect(posts[2].body.request_id).not.toBe(firstReqId)
    expect(posts[2].body.replaces_artifact_id).toBeNull()
  })

  it('rotates request_id when operator edits the draft after a refusal before retrying', async () => {
    const seenIds: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url === '/api/console/emergency-handoff/artifacts') {
        const body = JSON.parse(String(init.body)) as { request_id: string }
        seenIds.push(body.request_id)
        if (seenIds.length === 1) {
          return jsonResponse({ detail: { code: 'owner_unavailable', message: 'Owner is inactive.' } }, 409)
        }
        return jsonResponse({
          artifact_id: ART_1,
          request_id: body.request_id,
          mode: 'human_relay',
          revision: 1,
          artifact_sha256: 'd'.repeat(64),
          ratified_by: SEAT.handle,
          owner_handle: 'ops-backup',
          valid_from: '2026-12-20T19:00:00.000Z',
          expires_at: '2026-12-27T19:00:00.000Z',
          settings_version: 1,
          replaces_artifact_id: null,
          graph_release_ref: 'graph-rel-01',
          class: 'emergency_handoff',
          simulation: true,
        }, 201)
      }
      if (url === `/api/console/emergency-handoff/artifacts/${ART_1}`) {
        return jsonResponse(makeArtifact({ artifact_id: ART_1, owner_handle: 'ops-backup' }))
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return jsonResponse({ items: [], next_cursor: null })
      }
      throw new Error(`unexpected ${url}`)
    })

    renderPanel({ defaultOpen: true })
    await screen.findByText(/no open emergency handoff episodes/i)

    fireEvent.change(screen.getByLabelText(/owner handle/i), { target: { value: 'ops-retired' } })
    fireEvent.change(screen.getByLabelText(/contact 1 ref/i), { target: { value: 'oncall-primary' } })
    fireEvent.change(screen.getByLabelText(/contact 1 endpoint/i), { target: { value: '555-0101' } })
    fireEvent.change(screen.getByLabelText(/why you are ratifying this handoff artifact/i), {
      target: { value: 'Initial draft' },
    })
    const holdBtn = screen.getByRole('button', { name: /hold to ratify handoff artifact/i })
    fireEvent.click(holdBtn)
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))
    expect(await screen.findByText('Owner is inactive.')).toBeTruthy()
    expect(seenIds).toHaveLength(1)

    // Edit owner handle -> request_id MUST rotate!
    fireEvent.change(screen.getByLabelText(/owner handle/i), { target: { value: 'ops-backup' } })
    fireEvent.click(holdBtn)
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))
    await waitFor(() => expect(seenIds).toHaveLength(2))
    expect(seenIds[1]).not.toBe(seenIds[0])
  })
})

describe('EmergencyHandoff — Controls 2 & 3: inspect artifact (200/404/403/500) & revoke artifact', () => {
  it('inspects artifact by ID, handles 404/403/500 with Refresh, and revokes with exact reason_body + HoldToSign', async () => {
    let inspectMode: 'ok' | 'revoked' | '404' | '403' | '500' = '404'
    const revokePosts: Array<{ url: string; body: Record<string, unknown> }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url === `/api/console/emergency-handoff/artifacts/${ART_1}/revoke`) {
        const parsed = JSON.parse(String(init.body)) as Record<string, unknown>
        revokePosts.push({ url, body: parsed })
        inspectMode = 'revoked'
        return jsonResponse({
          artifact_id: ART_1,
          request_id: parsed.request_id,
          revoked_at: '2026-12-20T19:15:00.000Z',
          revoked_by: SEAT.handle,
          already_recorded: false,
        })
      }
      if (url === `/api/console/emergency-handoff/artifacts/${ART_1}`) {
        if (inspectMode === '404') {
          return jsonResponse({ detail: { code: 'not_found', message: 'No handoff record is available.' } }, 404)
        }
        if (inspectMode === '403') {
          return jsonResponse({ detail: { code: 'shield_seat', message: 'Shield seats cannot inspect handoff artifacts.' } }, 403)
        }
        if (inspectMode === '500') {
          return new Response('internal failure', { status: 500 })
        }
        if (inspectMode === 'revoked') {
          return jsonResponse(makeArtifact({
            effective_status: 'revoked',
            runtime_reason: 'artifact_revoked',
            revocation: {
              by: SEAT.handle,
              reason: 'Rotation complete.',
              at: '2026-12-20T19:15:00.000Z',
              replacement_artifact_id: null,
            },
          }))
        }
        return jsonResponse(makeArtifact())
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return jsonResponse({ items: [], next_cursor: null })
      }
      throw new Error(`unexpected ${init?.method || 'GET'} ${url}`)
    })

    const { container } = renderPanel({ defaultOpen: true })
    await screen.findByText(/no open emergency handoff episodes/i)

    const idInput = screen.getByLabelText(/artifact id \(uuid\)/i)
    const inspectBtn = screen.getByRole('button', { name: /^inspect artifact$/i })

    // 404
    fireEvent.change(idInput, { target: { value: ART_1 } })
    fireEvent.click(inspectBtn)
    expect(await screen.findByText('No handoff record is available.')).toBeTruthy()

    // 500 via Refresh (DON'T 6 amber error + Refresh)
    const inspectRegion = idInput.closest('div.card') as HTMLElement
    inspectMode = '500'
    fireEvent.click(within(inspectRegion).getByRole('button', { name: /refresh/i }))
    expect(await screen.findByText(/artifact could not be read/i)).toBeTruthy()

    // 200 OK -> shows contacts, status, proof_status, and Revoke form
    inspectMode = 'ok'
    fireEvent.click(within(inspectRegion).getByRole('button', { name: /refresh/i }))
    expect(await within(inspectRegion).findByText(/oncall-primary · 555-0101/)).toBeTruthy()
    expect(within(inspectRegion).getByText('sealed')).toBeTruthy()

    const revokeReason = screen.getByLabelText(/why you are revoking this artifact/i)
    const revokeHold = screen.getByRole('button', { name: /hold to revoke artifact/i }) as HTMLButtonElement
    expect(revokeHold.disabled).toBe(true)

    // ZWSP refused
    fireEvent.change(revokeReason, { target: { value: '\u200b' } })
    expect(revokeHold.disabled).toBe(true)

    fireEvent.change(revokeReason, { target: { value: 'Rotation complete.' } })
    expect(revokeHold.disabled).toBe(false)

    fireEvent.click(revokeHold)
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))
    await waitFor(() => expect(revokePosts).toHaveLength(1))
    expect(Object.keys(revokePosts[0].body).sort()).toEqual(['reason', 'request_id'])
    expect(String(revokePosts[0].body.request_id)).toMatch(UUID_RE)
    expect(revokePosts[0].body.reason).toBe('Rotation complete.')

    // Focus lands on top status and artifact refreshes as revoked (no revoke form left)
    const topStatus = container.querySelector('p[role="status"][tabindex="-1"]') as HTMLElement
    await waitFor(() => {
      expect(topStatus.textContent).toContain(ART_1)
      expect(document.activeElement).toBe(topStatus)
    })
    expect(await screen.findByText(/Rotation complete\./)).toBeTruthy()
    expect(screen.queryByRole('button', { name: /hold to revoke artifact/i })).toBeNull()
  })
})

describe('EmergencyHandoff — Control 4: campus handoffs list (scope, cursor pagination, 403 shield degrade, 500 DON\'T 6)', () => {
  it('switches scope open/all, loads next page via cursor pagination, and inspects episode artifact on click', async () => {
    const requested: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      requested.push(url)
      if (url === '/api/console/emergency-handoffs?scope=open&limit=50') {
        return jsonResponse({ items: [makeEpisode({ episode_id: EP_1 })], next_cursor: CURSOR_1 })
      }
      if (url === `/api/console/emergency-handoffs?scope=open&limit=50&cursor=${encodeURIComponent(CURSOR_1)}`) {
        return jsonResponse({ items: [makeEpisode({ episode_id: EP_2, card_id: CARD_2 })], next_cursor: null })
      }
      if (url === '/api/console/emergency-handoffs?scope=all&limit=50') {
        return jsonResponse({
          items: [makeEpisode({ episode_id: EP_3, phase: 'human_confirmed', owner_operator_id: 'op-1', owner_handle: 'ops-lead', owner_status: 'active' })],
          next_cursor: null,
        })
      }
      if (url === `/api/console/emergency-handoff/artifacts/${ART_1}`) {
        return jsonResponse(makeArtifact())
      }
      throw new Error(`unexpected GET ${url}`)
    })

    renderPanel({ defaultOpen: true })
    expect(await screen.findByText(EP_1)).toBeTruthy()
    const loadMore = screen.getByRole('button', { name: /load next page/i })
    fireEvent.click(loadMore)
    expect(await screen.findByText(EP_2)).toBeTruthy()
    expect(screen.getByText(EP_1)).toBeTruthy()
    expect(screen.queryByRole('button', { name: /load next page/i })).toBeNull()

    // Click Inspect artifact shortcut on episode row
    const inspectShortcuts = screen.getAllByRole('button', { name: new RegExp(`inspect artifact ${ART_1}`, 'i') })
    fireEvent.click(inspectShortcuts[0])
    expect(await screen.findByText(/oncall-primary · 555-0101/)).toBeTruthy()

    // Switch scope to all
    fireEvent.click(screen.getByRole('button', { name: /^all handoffs$/i }))
    expect(await screen.findByText(EP_3)).toBeTruthy()
    expect(screen.queryByText(EP_1)).toBeNull()
    expect(requested).toContain('/api/console/emergency-handoffs?scope=all&limit=50')
  })

  it('degrades silently to empty DOM on HTTP 403 for shield seats (Ruling 140)', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async () =>
      jsonResponse({ detail: { code: 'shield_seat', message: 'Shield seats cannot access operational handoffs.' } }, 403),
    )

    const { container } = renderPanel({ defaultOpen: true })
    await waitFor(() => {
      expect(container.querySelector('section[aria-label="Emergency handoff"]')).toBeNull()
    })
    expect(container.textContent).toBe('')
  })

  it('shows amber .escrefused with visible fallback and Refresh on 500 or blank network rejection (DON\'T 6)', async () => {
    let mode: '500' | 'blank_reject' | 'ok' = '500'
    vi.spyOn(globalThis, 'fetch').mockImplementation(async () => {
      if (mode === '500') return new Response('down', { status: 500 })
      if (mode === 'blank_reject') throw new Error('\u200b   ')
      return jsonResponse({ items: [makeEpisode()], next_cursor: null })
    })

    const { container } = renderPanel({ defaultOpen: true })
    await waitFor(() => {
      const err = container.querySelector('.escrefused')
      expect(err).toBeTruthy()
      expect(err!.textContent!.trim().length).toBeGreaterThan(0)
    })

    // Blank/ZWSP network rejection MUST still render visible fallback (DON'T 6)
    mode = 'blank_reject'
    fireEvent.click(screen.getByRole('button', { name: /^refresh$/i }))
    await waitFor(() => {
      const err = container.querySelector('.escrefused')
      expect(err).toBeTruthy()
      expect(err!.textContent).toMatch(/could not be read/i)
    })

    // Refresh recovers
    mode = 'ok'
    fireEvent.click(screen.getByRole('button', { name: /^refresh$/i }))
    expect(await screen.findByText(EP_1)).toBeTruthy()
  })
})

describe('EmergencyHandoff — Control 5: per-card handoff episode (200/404/500 & card-switch isolation)', () => {
  it('renders 200 episode, distinguishes 404 from 500+Refresh, and isolates state across card switches', async () => {
    const slowCard1 = deferred<Response>()
    let card2Mode: '404' | '500' | 'ok' = '404'
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return Promise.resolve(jsonResponse({ items: [], next_cursor: null }))
      }
      if (url === `/api/console/cards/${CARD_1}/emergency-handoff`) {
        return slowCard1.promise
      }
      if (url === `/api/console/cards/${CARD_2}/emergency-handoff`) {
        if (card2Mode === '404') {
          return Promise.resolve(jsonResponse({ detail: { code: 'not_found', message: 'No handoff record is available.' } }, 404))
        }
        if (card2Mode === '500') {
          return Promise.resolve(new Response('db error', { status: 500 }))
        }
        return Promise.resolve(jsonResponse(makeCardHandoff({
          card_id: CARD_2,
          episode: makeEpisode({ episode_id: EP_2, card_id: CARD_2 }),
        })))
      }
      throw new Error(`unexpected ${url}`)
    })

    const { rerender } = render(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={SEAT.handle}>
          <main className="console">
            <EmergencyHandoff seat={SEAT} cardId={CARD_1} defaultOpen />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )
    await screen.findByText(/no open emergency handoff episodes/i)

    // Switch to CARD_2 before CARD_1 settles -> CARD_2 returns 404 (distinct from 500, direct wording)
    rerender(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={SEAT.handle}>
          <main className="console">
            <EmergencyHandoff seat={SEAT} cardId={CARD_2} defaultOpen />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )
    expect(await screen.findByText('No handoff record is available.')).toBeTruthy()

    // Late CARD_1 response settles -> MUST be discarded!
    await act(async () => {
      slowCard1.resolve(jsonResponse(makeCardHandoff({ card_id: CARD_1, episode: makeEpisode({ episode_id: EP_1, card_id: CARD_1 }) })))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(screen.queryByText(EP_1)).toBeNull()

    // CARD_2 500 -> amber .escrefused + Refresh -> 200 episode
    card2Mode = '500'
    const cardSection = screen.getByRole('heading', { name: /this card/i }).closest('div.card') as HTMLElement
    fireEvent.click(within(cardSection).getByRole('button', { name: /refresh/i }))
    await waitFor(() => expect(cardSection.querySelector('.escrefused')).toBeTruthy())

    card2Mode = 'ok'
    fireEvent.click(within(cardSection).getByRole('button', { name: /refresh/i }))
    expect(await screen.findByText(EP_2)).toBeTruthy()
  })
})

describe('EmergencyHandoff — Control 6: claim episode, hardened HoldToSign & issue 1090 multi-row names', () => {
  it('refuses ZWSP, enforces 900ms hold + contextmenu/modifier/450ms cancel drain + post-409 fresh tap + mid-flight confirmstep + focus + issue 1090 names', async () => {
    const claimPosts: Array<{ url: string; body: Record<string, unknown> }> = []
    const slowClaim = deferred<Response>()
    let ep1ClaimMode: '409' | 'slow' | '200' = '409'

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url === `/api/console/emergency-handoffs/${EP_1}/claim`) {
        const body = JSON.parse(String(init.body)) as Record<string, unknown>
        claimPosts.push({ url, body })
        if (ep1ClaimMode === '409') {
          return Promise.resolve(jsonResponse({ detail: { code: 'already_owned', message: 'Temporary claim conflict.' } }, 409))
        }
        if (ep1ClaimMode === 'slow') {
          return slowClaim.promise
        }
        return Promise.resolve(jsonResponse(makeEpisode({
          episode_id: EP_1,
          owner_operator_id: 'op-dean',
          owner_handle: SEAT.handle,
          owner_status: 'active',
        })))
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return Promise.resolve(jsonResponse({
          items: [
            makeEpisode({ episode_id: EP_1, card_id: CARD_1 }),
            makeEpisode({ episode_id: EP_2, card_id: CARD_2 }),
          ],
          next_cursor: null,
        }))
      }
      throw new Error(`unexpected ${init?.method || 'GET'} ${url}`)
    })

    const { container } = renderPanel({ defaultOpen: true })
    expect(await screen.findByText(EP_1)).toBeTruthy()
    expect(screen.getByText(EP_2)).toBeTruthy()

    // issue 1090 multi-row disambiguation: distinct accessible names containing each episode_id
    const ep1Reason = screen.getByRole('textbox', { name: new RegExp(`${EP_1}.*why you are claiming`, 'i') })
    const ep2Reason = screen.getByRole('textbox', { name: new RegExp(`${EP_2}.*why you are claiming`, 'i') })
    expect(ep1Reason).not.toBe(ep2Reason)
    const ep1Hold = screen.getByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') }) as HTMLButtonElement
    const ep2Hold = screen.getByRole('button', { name: new RegExp(`${EP_2}.*hold to claim`, 'i') }) as HTMLButtonElement
    expect(ep1Hold).not.toBe(ep2Hold)

    // ZWSP / BOM / Braille blank refuse to arm
    for (const bad of ['', '   ', '\u200b', '\u200d', '\ufeff', '\u2800']) {
      fireEvent.change(ep1Reason, { target: { value: bad } })
      expect(ep1Hold.disabled).toBe(true)
    }

    fireEvent.change(ep1Reason, { target: { value: 'Taking manual follow-up for EP1.' } })
    expect(ep1Hold.disabled).toBe(false)

    vi.useFakeTimers()

    // Modifier+Space and right-click must never commit
    fireEvent.pointerDown(ep1Hold, { button: 2 })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS + 50); await Promise.resolve() })
    for (const mod of [{ ctrlKey: true }, { altKey: true }, { metaKey: true }, { shiftKey: true }]) {
      fireEvent.keyDown(ep1Hold, { key: ' ', ...mod })
      await act(async () => { vi.advanceTimersByTime(HOLD_MS + 50); await Promise.resolve() })
      fireEvent.keyUp(ep1Hold, { key: ' ' })
    }
    expect(claimPosts).toHaveLength(0)

    // On-button prevented contextmenu aborts active pointer hold and suppresses trailing click on lift
    fireEvent.pointerDown(ep1Hold, { button: 0, pointerId: 7, isPrimary: true, pointerType: 'touch' })
    act(() => { vi.advanceTimersByTime(HOLD_MS / 2) })
    const ctxEv = new MouseEvent('contextmenu', { bubbles: true, cancelable: true })
    fireEvent(ep1Hold, ctxEv)
    expect(ctxEv.defaultPrevented).toBe(true)
    fireEvent.pointerUp(ep1Hold, { button: 0, pointerId: 7, isPrimary: true, pointerType: 'touch' })
    fireEvent.click(ep1Hold)
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()
    act(() => { vi.advanceTimersByTime(HOLD_MS) })
    await act(async () => { await Promise.resolve() })
    expect(claimPosts).toHaveLength(0)

    // Aborted touch hold (>= 250ms) suppresses trailing compatibility click within 450ms window
    fireEvent.pointerDown(ep1Hold, { button: 0, pointerId: 8, isPrimary: true, pointerType: 'touch' })
    act(() => { vi.advanceTimersByTime(HOLD_MS / 2) })
    fireEvent.pointerUp(ep1Hold, { button: 0, pointerId: 8, isPrimary: true, pointerType: 'touch' })
    act(() => { vi.advanceTimersByTime(449) })
    fireEvent.click(ep1Hold)
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()
    act(() => { vi.advanceTimersByTime(2) })
    await act(async () => { await Promise.resolve() })
    expect(claimPosts).toHaveLength(0)

    // After 450ms cancel drain, bare click opens .confirmstep cleanly
    fireEvent.click(ep1Hold)
    expect(screen.getByRole('group', { name: /confirm:/i })).toBeTruthy()

    // Editing draft closes .confirmstep (issue 3095)
    fireEvent.change(ep1Reason, { target: { value: 'Taking manual follow-up for EP1 (updated).' } })
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()

    // 900ms pointer hold commits -> 409 -> focus returns to hold button
    ep1Hold.focus()
    fireEvent.pointerDown(ep1Hold, { button: 0 })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(claimPosts).toHaveLength(1)
    expect(Object.keys(claimPosts[0].body).sort()).toEqual(['reason', 'request_id'])
    expect(String(claimPosts[0].body.request_id)).toMatch(UUID_RE)
    expect(screen.getByText('Temporary claim conflict.')).toBeTruthy()
    expect(document.activeElement).toBe(ep1Hold)

    // Trailing synthetic click right after pointer commit is suppressed (<450ms)
    fireEvent.click(ep1Hold)
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()

    // Post-409 FRESH tap (pointerDown -> pointerUp -> click) IMMEDIATELY opens .confirmstep!
    fireEvent.pointerDown(ep1Hold, { button: 0 })
    fireEvent.pointerUp(ep1Hold, { button: 0 })
    fireEvent.click(ep1Hold)
    const stepGroup = screen.getByRole('group', { name: /confirm:/i })
    expect(stepGroup).toBeTruthy()

    // Mid-flight sending keeps .confirmstep mounted and blocks Cancel / Escape / blur
    ep1ClaimMode = 'slow'
    const confirmBtn = within(stepGroup).getByRole('button', { name: /confirm:/i })
    const cancelBtn = within(stepGroup).getByRole('button', { name: /cancel/i }) as HTMLButtonElement
    fireEvent.click(confirmBtn)
    expect(cancelBtn.disabled).toBe(true)
    fireEvent.keyDown(stepGroup, { key: 'Escape' })
    fireEvent.blur(stepGroup, { relatedTarget: null })
    fireEvent.click(cancelBtn)
    expect(screen.getByRole('group', { name: /confirm:/i })).toBeTruthy()

    // Settle 200 OK -> closes confirmstep, clears draft, focuses top status!
    await act(async () => {
      slowClaim.resolve(jsonResponse(makeEpisode({
        episode_id: EP_1,
        owner_operator_id: 'op-dean',
        owner_handle: SEAT.handle,
        owner_status: 'active',
      })))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    const topStatus = container.querySelector('p[role="status"][tabindex="-1"]') as HTMLElement
    expect(topStatus.textContent).toContain(EP_1)
    expect(document.activeElement).toBe(topStatus)
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()
  })
})

describe('EmergencyHandoff — WCAG 2.2 AA axe-core compliance', () => {
  it('has zero axe-core WCAG 2.2 AA violations both collapsed and expanded with all controls & duplicate-safe IDs', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return jsonResponse({
          items: [
            makeEpisode({ episode_id: EP_1, card_id: CARD_1 }),
            makeEpisode({ episode_id: EP_2, card_id: CARD_2 }),
          ],
          next_cursor: CURSOR_1,
        })
      }
      if (url === `/api/console/cards/${CARD_1}/emergency-handoff`) {
        return jsonResponse(makeCardHandoff({ episode: makeEpisode({ episode_id: EP_1, card_id: CARD_1 }) }))
      }
      if (url === `/api/console/emergency-handoff/artifacts/${ART_1}`) {
        return jsonResponse(makeArtifact())
      }
      throw new Error(`unexpected ${url}`)
    })

    const { container } = renderPanel({ cardId: CARD_1 })

    // 1. Collapsed axe check
    const collapsedAxe = await axe.run(container, {
      runOnly: WCAG22_RUN_ONLY,
      resultTypes: ['violations', 'incomplete'],
    })
    expect(collapsedAxe.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])

    // 2. Expanded populated axe check (including inspected artifact & no duplicate IDs)
    expandDisclosure(container)
    expect(await screen.findByText(EP_2)).toBeTruthy()
    fireEvent.click(screen.getAllByRole('button', { name: new RegExp(`inspect artifact ${ART_1}`, 'i') })[0])
    expect(await screen.findByText(/oncall-primary · 555-0101/)).toBeTruthy()

    // Ensure zero duplicate element IDs even when EP_1 appears in BOTH per-card & campus list
    const ids = [...container.querySelectorAll('[id]')].map((el) => el.id)
    expect(new Set(ids).size).toBe(ids.length)

    const expandedAxe = await axe.run(container, {
      runOnly: WCAG22_RUN_ONLY,
      resultTypes: ['violations', 'incomplete'],
    })
    expect(expandedAxe.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })
})

describe('EmergencyHandoff — additional safety & validation invariants', () => {
  it('refuses duplicate contact refs/endpoints, supports Replace-this-artifact prefill, wraps blank POST rejections, handles malformed 200 list JSON, and returns focus on 422', async () => {
    let listBroken = true
    let postMode: '422' | 'blank_net_err' = '422'
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url === '/api/console/emergency-handoff/artifacts') {
        if (postMode === '422') {
          return jsonResponse({ detail: [{ msg: 'validation list' }] }, 422)
        }
        throw new Error('\u200b')
      }
      if (url === `/api/console/emergency-handoff/artifacts/${ART_1}`) {
        return jsonResponse(makeArtifact())
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        if (listBroken) return jsonResponse(null, 200)
        return jsonResponse({ items: [], next_cursor: null })
      }
      throw new Error(`unexpected ${init?.method || 'GET'} ${url}`)
    })

    const { container } = renderPanel({ defaultOpen: true })

    // Malformed 200 JSON (null) MUST render amber .escrefused (DON'T 6), never calm empty
    await waitFor(() => {
      expect(container.querySelector('.escrefused')?.textContent).toMatch(/incomplete record/i)
    })
    listBroken = false
    fireEvent.click(screen.getByRole('button', { name: /^refresh$/i }))
    expect(await screen.findByText(/no open emergency handoff episodes/i)).toBeTruthy()

    // Inspect artifact & click Replace this artifact -> prefills replaces_artifact_id
    fireEvent.change(screen.getByLabelText(/artifact id \(uuid\)/i), { target: { value: ART_1 } })
    fireEvent.click(screen.getByRole('button', { name: /^inspect artifact$/i }))
    expect(await screen.findByText(/oncall-primary · 555-0101/)).toBeTruthy()
    fireEvent.click(screen.getByRole('button', { name: /replace this artifact/i }))
    expect((screen.getByLabelText(/replaces artifact id/i) as HTMLInputElement).value).toBe(ART_1)

    // Duplicate contacts refuse to arm
    fireEvent.change(screen.getByLabelText(/owner handle/i), { target: { value: 'ops-lead' } })
    fireEvent.change(screen.getByLabelText(/contact 1 ref/i), { target: { value: 'oncall-a' } })
    fireEvent.change(screen.getByLabelText(/contact 1 endpoint/i), { target: { value: '555-0101' } })
    fireEvent.click(screen.getByRole('button', { name: /add contact/i }))
    fireEvent.change(screen.getByLabelText(/contact 2 ref/i), { target: { value: 'oncall-a' } })
    fireEvent.change(screen.getByLabelText(/contact 2 endpoint/i), { target: { value: '555-0101' } })
    fireEvent.change(screen.getByLabelText(/why you are ratifying this handoff artifact/i), {
      target: { value: 'Testing duplicate ladder rejection.' },
    })
    const holdBtn = screen.getByRole('button', { name: /hold to ratify handoff artifact/i }) as HTMLButtonElement
    expect(holdBtn.disabled).toBe(true)
    expect(screen.getByText(/must be unique/i)).toBeTruthy()

    // Fix duplicate -> arm -> 422 list detail falls back cleanly AND returns focus to hold button
    fireEvent.change(screen.getByLabelText(/contact 2 ref/i), { target: { value: 'oncall-b' } })
    fireEvent.change(screen.getByLabelText(/contact 2 endpoint/i), { target: { value: '555-0102' } })
    expect(holdBtn.disabled).toBe(false)

    fireEvent.click(holdBtn)
    const confirmBtn = within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i })
    confirmBtn.focus()
    fireEvent.click(confirmBtn)
    expect(await screen.findByText(/ratifying the handoff artifact was refused \(422\)/i)).toBeTruthy()
    expect(document.body.textContent).not.toContain('[object Object]')
    await waitFor(() => expect(document.activeElement).toBe(holdBtn))

    // Blank/ZWSP network rejection on POST wraps through visibleOrFallback (DON'T 6)
    postMode = 'blank_net_err'
    fireEvent.click(holdBtn)
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))
    expect(await screen.findByText(/ratifying the handoff artifact failed/i)).toBeTruthy()
  })
})

describe('EmergencyHandoff — R2 P0-1 HoldToSign interaction & deliberation hardening', () => {
  it('supports Order A (release while busy allows immediate assistive click) and Order B (late release >450ms after slow 409 suppresses trailing click)', async () => {
    let claimResp = deferred<Response>()
    let attempts = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url === `/api/console/emergency-handoffs/${EP_1}/claim`) {
        attempts += 1
        return claimResp.promise
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return Promise.resolve(jsonResponse({ items: [makeEpisode({ episode_id: EP_1 })], next_cursor: null }))
      }
      throw new Error(`unexpected ${url}`)
    })

    renderPanel({ defaultOpen: true })
    expect(await screen.findByText(EP_1)).toBeTruthy()
    const reasonInput = screen.getByRole('textbox', { name: new RegExp(`${EP_1}.*why you are claiming`, 'i') })
    const holdBtn = screen.getByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') }) as HTMLButtonElement
    fireEvent.change(reasonInput, { target: { value: 'Testing Order A and Order B.' } })

    vi.useFakeTimers()

    // Order A: commit via mouse pointer -> lift while disabled (busy) -> 409 settles fast (<450ms) -> next frame assistive click opens .confirmstep
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, isPrimary: true, pointerType: 'mouse' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(attempts).toBe(1)
    expect(holdBtn.disabled).toBe(true)

    // User releases pointer while button is disabled (in-flight)
    act(() => {
      window.dispatchEvent(Object.assign(new Event('pointerup'), { pointerId: 1, isPrimary: true, pointerType: 'mouse' }))
    })

    // 409 settles fast (within 450ms) and single-frame suppression drains
    await act(async () => {
      claimResp.resolve(jsonResponse({ detail: { code: 'already_owned', message: 'Conflict A.' } }, 409))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    act(() => { vi.advanceTimersByTime(20) })
    expect(holdBtn.disabled).toBe(false)

    // Immediate assistive click (no fresh pointerDown, <450ms) MUST open .confirmstep
    fireEvent.click(holdBtn)
    expect(screen.getByRole('group', { name: /confirm:/i })).toBeTruthy()
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /cancel/i }))
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()

    // Order B: commit via pointer -> slow 409 takes 1000ms (>450ms) while finger stays down -> lift finger when re-enabled -> trailing click suppressed!
    claimResp = deferred<Response>()
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 2, isPrimary: true, pointerType: 'touch' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(attempts).toBe(2)

    // Advance 1000ms (>450ms) while finger is still down, then settle 409
    act(() => { vi.advanceTimersByTime(1000) })
    await act(async () => {
      claimResp.resolve(jsonResponse({ detail: { code: 'already_owned', message: 'Conflict B.' } }, 409))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(holdBtn.disabled).toBe(false)

    // User lifts finger now -> browser fires trailing synthetic click -> MUST NOT pop .confirmstep!
    act(() => {
      window.dispatchEvent(Object.assign(new Event('pointerup'), { pointerId: 2 }))
    })
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()
  })

  it('isolates secondary pointers, mismatched pointerIds, modifier pointerDown/click, cross-source events, Space repeats, and Space-keyup click synthesis', async () => {
    const posts: number[] = []
    let claimResp = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url === `/api/console/emergency-handoffs/${EP_1}/claim`) {
        posts.push(Date.now())
        return claimResp.promise
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return Promise.resolve(jsonResponse({ items: [makeEpisode({ episode_id: EP_1 })], next_cursor: null }))
      }
      throw new Error(`unexpected ${url}`)
    })

    renderPanel({ defaultOpen: true })
    expect(await screen.findByText(EP_1)).toBeTruthy()
    const reasonInput = screen.getByRole('textbox', { name: new RegExp(`${EP_1}.*why you are claiming`, 'i') })
    const holdBtn = screen.getByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') }) as HTMLButtonElement
    fireEvent.change(reasonInput, { target: { value: 'Pointer and Space hardening.' } })

    vi.useFakeTimers()

    // Secondary pointer must not start a hold
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: false, pointerId: 2, pointerType: 'touch' })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS + 50); await Promise.resolve() })
    expect(posts).toHaveLength(0)

    // Modifier pointerDown and modifier click must not start hold or open confirmstep
    for (const mod of [{ ctrlKey: true }, { altKey: true }, { metaKey: true }, { shiftKey: true }]) {
      fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, isPrimary: true, pointerType: 'mouse', ...mod })
      await act(async () => { vi.advanceTimersByTime(HOLD_MS + 50); await Promise.resolve() })
      fireEvent.click(holdBtn, mod)
      expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()
    }
    expect(posts).toHaveLength(0)

    // Mismatched pointerId and Space keyUp must NOT cancel an active primary pointer hold
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, isPrimary: true, pointerType: 'touch' })
    act(() => { vi.advanceTimersByTime(HOLD_MS / 2) })
    fireEvent.pointerUp(holdBtn, { pointerId: 99 })
    fireEvent.pointerLeave(holdBtn, { pointerId: 99 })
    fireEvent.pointerCancel(holdBtn, { pointerId: 99 })
    fireEvent.keyUp(holdBtn, { key: ' ' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS / 2)
      await Promise.resolve()
    })
    expect(posts).toHaveLength(1)
    act(() => { window.dispatchEvent(Object.assign(new Event('pointerup'), { pointerId: 1 })) })
    await act(async () => {
      claimResp.resolve(jsonResponse({ detail: { code: 'already_owned', message: 'Conflict 1.' } }, 409))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    // Space keyDown repeat must call preventDefault; pointerUp must NOT cancel Space hold; Space keyUp on early abort calls preventDefault & suppresses click for 450ms
    const firstSpaceDown = new KeyboardEvent('keydown', { key: ' ', bubbles: true, cancelable: true })
    fireEvent(holdBtn, firstSpaceDown)
    expect(firstSpaceDown.defaultPrevented).toBe(true)

    const repeatSpaceDown = new KeyboardEvent('keydown', { key: ' ', repeat: true, bubbles: true, cancelable: true })
    fireEvent(holdBtn, repeatSpaceDown)
    expect(repeatSpaceDown.defaultPrevented).toBe(true)

    // PointerUp does NOT stop Space hold; early Space keyUp calls preventDefault and cancels hold without committing
    fireEvent.pointerUp(holdBtn, { pointerId: 1 })
    act(() => { vi.advanceTimersByTime(HOLD_MS / 2) })
    const earlySpaceUp = new KeyboardEvent('keyup', { key: ' ', bubbles: true, cancelable: true })
    fireEvent(holdBtn, earlySpaceUp)
    expect(earlySpaceUp.defaultPrevented).toBe(true)
    expect(holdBtn.className).not.toContain('holding')
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(posts).toHaveLength(1)

    // Full Space hold commits, slow 409 settles >450ms while Space still down, Space keyUp suppresses Firefox synthesized click
    claimResp = deferred<Response>()
    fireEvent.keyDown(holdBtn, { key: ' ' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(posts).toHaveLength(2)
    act(() => { vi.advanceTimersByTime(1000) })
    await act(async () => {
      claimResp.resolve(jsonResponse({ detail: { code: 'already_owned', message: 'Conflict 2.' } }, 409))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    const lateSpaceUp = new KeyboardEvent('keyup', { key: ' ', bubbles: true, cancelable: true })
    fireEvent(holdBtn, lateSpaceUp)
    expect(lateSpaceUp.defaultPrevented).toBe(true)
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()
  })
})

describe('EmergencyHandoff — R2 P0-2 SeatMemoryScope request_id persistence & dual-mount sharing', () => {
  it('preserves identical request_id across unmount/remount after 503 and across dual ClaimEpisodeForm mounts', async () => {
    const claimReqIds: string[] = []
    let claimCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url === `/api/console/emergency-handoffs/${EP_1}/claim`) {
        const body = JSON.parse(String(init.body)) as { request_id: string }
        claimReqIds.push(body.request_id)
        claimCount += 1
        if (claimCount <= 2) {
          return jsonResponse({ detail: { code: 'temporarily_unavailable', message: 'Uncertain commit.' } }, 503)
        }
        return jsonResponse(makeEpisode({
          episode_id: EP_1,
          owner_operator_id: 'op-dean',
          owner_handle: SEAT.handle,
          owner_status: 'active',
        }))
      }
      if (url === `/api/console/cards/${CARD_1}/emergency-handoff`) {
        return jsonResponse(makeCardHandoff({ card_id: CARD_1, episode: makeEpisode({ episode_id: EP_1, card_id: CARD_1 }) }))
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return jsonResponse({ items: [makeEpisode({ episode_id: EP_1, card_id: CARD_1 })], next_cursor: null })
      }
      throw new Error(`unexpected ${url}`)
    })

    function ToggleHarness({ show }: { show: boolean }) {
      return (
        <SeatMemoryScope>
          <SeatDraftHarness seatHandle={SEAT.handle}>
            <main className="console">
              {show && <EmergencyHandoff seat={SEAT} cardId={CARD_1} defaultOpen />}
            </main>
          </SeatDraftHarness>
        </SeatMemoryScope>
      )
    }

    const { rerender } = render(<ToggleHarness show />)
    await waitFor(() => {
      expect(screen.getAllByRole('textbox', { name: new RegExp(`${EP_1}.*why you are claiming`, 'i') })).toHaveLength(2)
    })

    // Type reason in CardHandoffSection (first mount), submit -> 503
    const [cardReason] = screen.getAllByRole('textbox', { name: new RegExp(`${EP_1}.*why you are claiming`, 'i') })
    fireEvent.change(cardReason, { target: { value: 'Taking ownership after 503.' } })
    const [cardHold, listHold] = screen.getAllByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') })
    fireEvent.click(cardHold)
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))
    await waitFor(() => expect(claimReqIds).toHaveLength(1))

    // Retry from the OTHER dual mount (Campus handoffs list) -> MUST replay IDENTICAL request_id!
    fireEvent.click(listHold)
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))
    await waitFor(() => expect(claimReqIds).toHaveLength(2))
    expect(claimReqIds[1]).toBe(claimReqIds[0])

    // Unmount and remount EmergencyHandoff inside same SeatMemoryScope -> retry MUST STILL replay IDENTICAL request_id!
    rerender(<ToggleHarness show={false} />)
    rerender(<ToggleHarness show />)
    await waitFor(() => {
      expect(screen.getAllByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') })).toHaveLength(2)
    })
    const [remountedHold] = screen.getAllByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') })
    fireEvent.click(remountedHold)
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))
    await waitFor(() => expect(claimReqIds).toHaveLength(3))
    expect(claimReqIds[2]).toBe(claimReqIds[0])
  })
})

describe('EmergencyHandoff — R2 P0-3 cross-seat read/write isolation', () => {
  it('discards Seat A late ratify settlement after switching to Seat B and resets inspectInput, prefillReplacesId, and scope', async () => {
    const slowRatify = deferred<Response>()
    const artifactGets: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url === '/api/console/emergency-handoff/artifacts') {
        return slowRatify.promise
      }
      if (url.startsWith('/api/console/emergency-handoff/artifacts/')) {
        artifactGets.push(url)
        return Promise.resolve(jsonResponse(makeArtifact()))
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return Promise.resolve(jsonResponse({ items: [], next_cursor: null }))
      }
      throw new Error(`unexpected ${url}`)
    })

    function SeatSwitchHarness({ seat }: { seat: Seat }) {
      return (
        <SeatMemoryScope>
          <SeatDraftHarness seatHandle={seat.handle}>
            <main className="console">
              <EmergencyHandoff seat={seat} defaultOpen />
            </main>
          </SeatDraftHarness>
        </SeatMemoryScope>
      )
    }

    const { container, rerender } = render(<SeatSwitchHarness seat={SEAT} />)
    await screen.findByText(/no open emergency handoff episodes/i)

    // Seat A changes scope to 'all', sets inspectInput, and starts a slow Ratify POST
    fireEvent.click(screen.getByRole('button', { name: /^all handoffs$/i }))
    await screen.findByText(/no emergency handoff episodes recorded/i)
    fireEvent.change(screen.getByLabelText(/artifact id \(uuid\)/i), { target: { value: ART_1 } })

    fireEvent.change(screen.getByLabelText(/owner handle/i), { target: { value: 'ops-lead' } })
    fireEvent.change(screen.getByLabelText(/contact 1 ref/i), { target: { value: 'oncall-primary' } })
    fireEvent.change(screen.getByLabelText(/contact 1 endpoint/i), { target: { value: '555-0101' } })
    fireEvent.change(screen.getByLabelText(/why you are ratifying this handoff artifact/i), {
      target: { value: 'Seat A ratification in flight.' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to ratify handoff artifact/i }))
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))

    // Switch to Seat B while Seat A's POST is still in flight
    rerender(<SeatSwitchHarness seat={SEAT_B} />)
    await screen.findByText(/no open emergency handoff episodes/i)

    // Seat switch MUST reset scope to 'open' and inspectInput to ''
    expect(screen.getByRole('button', { name: /^open handoffs$/i }).getAttribute('aria-pressed')).toBe('true')
    expect((screen.getByLabelText(/artifact id \(uuid\)/i) as HTMLInputElement).value).toBe('')

    // Seat A's slow 201 settles AFTER seat switch -> MUST NOT contaminate Seat B!
    await act(async () => {
      slowRatify.resolve(jsonResponse({
        artifact_id: ART_2,
        request_id: REQ_SEED,
        mode: 'human_relay',
        revision: 2,
        artifact_sha256: 'c'.repeat(64),
        ratified_by: SEAT.handle,
        owner_handle: 'ops-lead',
        valid_from: '2026-12-20T19:00:00.000Z',
        expires_at: '2026-12-27T19:00:00.000Z',
        settings_version: 1,
        replaces_artifact_id: null,
        graph_release_ref: 'graph-rel-01',
        class: 'emergency_handoff',
        simulation: true,
      }, 201))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    const topStatus = container.querySelector('p[role="status"][tabindex="-1"]') as HTMLElement
    expect(topStatus.textContent).toBe('')
    expect((screen.getByLabelText(/artifact id \(uuid\)/i) as HTMLInputElement).value).toBe('')
    expect(artifactGets).toEqual([])
  })
})

describe('EmergencyHandoff — R2 P1-4 ConsoleShell keeps EmergencyHandoff mounted across card switches', () => {
  it('stays expanded with preserved campus state when ConsoleShell switches ?card=', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = typeof input === 'string' ? input : input instanceof URL ? input.href : input.url
      if (url.includes('/session/whoami')) {
        return jsonResponse({
          operator_id: '00000000-0000-4000-8000-0000000000aa',
          handle: SEAT.handle,
          display_name: SEAT.display_name,
          tenant_id: '00000000-0000-4000-8000-000000000001',
          seat: 'Meridian Ridge University (synthetic) · Dean Rivera',
        })
      }
      if (url.includes('/emergency-handoffs')) {
        return jsonResponse({ items: [], next_cursor: null })
      }
      if (url === `/api/console/cards/${CARD_1}/emergency-handoff`) {
        return jsonResponse(makeCardHandoff({ card_id: CARD_1, episode: makeEpisode({ episode_id: EP_1, card_id: CARD_1 }) }))
      }
      if (url === `/api/console/cards/${CARD_2}/emergency-handoff`) {
        return jsonResponse(makeCardHandoff({ card_id: CARD_2, episode: makeEpisode({ episode_id: EP_2, card_id: CARD_2 }) }))
      }
      if (url.includes('/escalations')) return jsonResponse({ escalations: [] })
      if (url.includes('/quarantine')) return jsonResponse({ quarantined: [] })
      if (url.includes('/beat-alarm')) {
        return jsonResponse({
          page_id: null, raised_at: null, delivery: null, seat_ref: null,
          hold_scope: null, acknowledged_by: null, acknowledged_at: null, observer_looked_at: null,
        })
      }
      if (url.includes('/console/queue')) {
        return jsonResponse({
          rows: [], total: 0, assist_banner: null,
          backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 },
        })
      }
      if (url.includes('/dispatch')) return jsonResponse({ pages: [], assignments: [] })
      if (url.includes('/record-requests')) return jsonResponse({ detail: 'not shield' }, 403)
      if (url.includes('/appeals')) return jsonResponse({ appeals: [] })
      if (url.endsWith('/send-posture/serious-event')) {
        return jsonResponse({
          active: false, campus_wide_active: false, automation_suspended: false, episodes: [],
          this_seat: { posture_scope: 'campus_wide', may_activate_campus_wide: true, allowed_zones: [] },
        })
      }
      if (url.includes('/send-posture')) {
        return jsonResponse({ frozen: false, frozen_by: null, frozen_at: null, frozen_reason: null, quiet_hours: false })
      }
      if (url.includes('/holds')) {
        return jsonResponse({
          card_id: url.includes(CARD_2) ? CARD_2 : CARD_1,
          overlay: 'none', live_overlays: [], unserved: [], in_flight: [], open_tasks: [],
          correction_holds: [], rest_holds: [],
        })
      }
      if (url.includes('/notices')) return jsonResponse({ card_id: CARD_1, notices: [] })
      if (url.includes('/ledger')) return jsonResponse({ card_id: CARD_1, entries: [], head_hash: null })
      return jsonResponse({})
    })

    window.history.replaceState(null, '', `/console?card=${CARD_1}`)
    router.update({ history: createMemoryHistory({ initialEntries: [`/console?card=${CARD_1}`] }) })
    render(<RouterProvider router={router} />)
    const ehSection = await screen.findByRole('region', { name: 'Emergency handoff' })
    const summary = ehSection.querySelector('details.card.esccard > summary') as HTMLElement
    fireEvent.click(summary)
    expect(await within(ehSection).findByText(EP_1)).toBeTruthy()

    // Switch scope to 'all' before changing ?card=
    fireEvent.click(within(ehSection).getByRole('button', { name: /^all handoffs$/i }))
    expect(await within(ehSection).findByText(/no emergency handoff episodes recorded/i)).toBeTruthy()

    // Navigate to CARD_2 inside ConsoleShell -> EmergencyHandoff MUST stay open and keep scope='all'!
    act(() => {
      window.history.pushState(null, '', `/console?card=${CARD_2}`)
      window.dispatchEvent(new PopStateEvent('popstate'))
    })
    const liveSection = screen.getByRole('region', { name: 'Emergency handoff' })
    const details = liveSection.querySelector('details.card.esccard') as HTMLDetailsElement
    expect(details.open).toBe(true)
    expect(within(liveSection).getByRole('button', { name: /^all handoffs$/i }).getAttribute('aria-pressed')).toBe('true')
    expect(await within(liveSection).findByText(EP_2)).toBeTruthy()
  })
})

describe('EmergencyHandoff — R2 P1-5 Ruling 140 auth gating, GET 500 suppression, 403 consistency & focus safety', () => {
  it('renders NO operational forms while loading or on GET 500, and moves focus safely when 403 hides the panel', async () => {
    const firstList = deferred<Response>()
    const cardUrls: string[] = []
    let mode: 'deferred' | '500' | '403' = 'deferred'
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      if (url.includes('/cards/')) {
        cardUrls.push(url)
        return Promise.resolve(jsonResponse(makeCardHandoff()))
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        if (mode === 'deferred') return firstList.promise
        if (mode === '500') return Promise.resolve(new Response('down', { status: 500 }))
        return Promise.resolve(jsonResponse({ detail: { code: 'shield_seat', message: 'Shield seat refused.' } }, 403))
      }
      throw new Error(`unexpected ${url}`)
    })

    const { container } = render(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={SEAT.handle}>
          <main className="console">
            <header className="mast">
              <span className="meta" tabIndex={-1}>Dean Rivera</span>
            </header>
            <EmergencyHandoff seat={SEAT} cardId={CARD_1} />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )

    const summary = container.querySelector('details.card.esccard > summary') as HTMLElement
    summary.focus()
    fireEvent.click(summary)

    // While initial list GET is pending: ZERO operational forms and ZERO card GETs!
    expect(screen.queryByText(/^ratify handoff artifact$/i)).toBeNull()
    expect(screen.queryByRole('heading', { name: /artifact inspector/i })).toBeNull()
    expect(screen.queryByRole('heading', { name: /this card/i })).toBeNull()
    expect(cardUrls).toEqual([])

    // Resolve initial GET with 500 -> ONLY amber .escrefused + Refresh (NO operational forms!)
    await act(async () => {
      firstList.resolve(new Response('down', { status: 500 }))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(container.querySelector('.escrefused')).toBeTruthy()
    expect(screen.getByRole('button', { name: /^refresh$/i })).toBeTruthy()
    expect(screen.queryByText(/^ratify handoff artifact$/i)).toBeNull()
    expect(screen.queryByRole('heading', { name: /artifact inspector/i })).toBeNull()
    expect(screen.queryByRole('heading', { name: /this card/i })).toBeNull()
    expect(cardUrls).toEqual([])

    // Click Refresh with focus inside panel -> 403 hides panel AND moves focus safely (never document.body!)
    mode = '403'
    const refreshBtn = screen.getByRole('button', { name: /^refresh$/i })
    refreshBtn.focus()
    fireEvent.click(refreshBtn)
    await waitFor(() => {
      expect(container.querySelector('section[aria-label="Emergency handoff"]')).toBeNull()
    })
    expect(document.activeElement).not.toBe(document.body)
    expect(document.activeElement).toBe(container.querySelector('.mast .meta'))
  })

  it('hides panel on inspect 403 shield_seat, while Ratify 403 keeps panel open when owner_handle is a shield seat and hides when caller is demoted', async () => {
    let callerIsShield = false
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url === '/api/console/emergency-handoff/artifacts') {
        return jsonResponse({ detail: { code: 'shield_seat', message: 'A shield seat stands outside the chain.' } }, 403)
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        if (callerIsShield) {
          return jsonResponse({ detail: { code: 'shield_seat', message: 'A shield seat stands outside the chain.' } }, 403)
        }
        return jsonResponse({ items: [], next_cursor: null })
      }
      if (url === `/api/console/emergency-handoff/artifacts/${ART_1}`) {
        return jsonResponse({ detail: { code: 'shield_seat', message: 'A shield seat stands outside the chain.' } }, 403)
      }
      throw new Error(`unexpected ${url}`)
    })

    const { container } = render(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={SEAT.handle}>
          <main className="console">
            <header className="mast">
              <span className="meta" tabIndex={-1}>Dean Rivera</span>
            </header>
            <EmergencyHandoff seat={SEAT} defaultOpen />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )
    await screen.findByText(/no open emergency handoff episodes/i)

    // Case 1: Ratify 403 because owner_handle is a shield seat (caller still gets 200 on list recheck) -> panel STAYS visible with refusal!
    fireEvent.change(screen.getByLabelText(/owner handle/i), { target: { value: 'shield-officer' } })
    fireEvent.change(screen.getByLabelText(/contact 1 ref/i), { target: { value: 'oncall-primary' } })
    fireEvent.change(screen.getByLabelText(/contact 1 endpoint/i), { target: { value: '555-0101' } })
    fireEvent.change(screen.getByLabelText(/why you are ratifying this handoff artifact/i), {
      target: { value: 'Testing owner_handle shield seat refusal.' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to ratify handoff artifact/i }))
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))
    expect(await screen.findByText('A shield seat stands outside the chain.')).toBeTruthy()
    expect(container.querySelector('section[aria-label="Emergency handoff"]')).toBeTruthy()

    // Case 2: Caller becomes a shield seat -> Ratify 403 recheck gets 403 -> panel hides and focus is safe!
    callerIsShield = true
    const ratifyHold = screen.getByRole('button', { name: /hold to ratify handoff artifact/i })
    ratifyHold.focus()
    fireEvent.click(ratifyHold)
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))
    await waitFor(() => {
      expect(container.querySelector('section[aria-label="Emergency handoff"]')).toBeNull()
    })
    expect(document.activeElement).toBe(container.querySelector('.mast .meta'))
  })

  it('hides panel and moves focus safely when inspectArtifactById receives 403 shield_seat', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return jsonResponse({ items: [], next_cursor: null })
      }
      if (url === `/api/console/emergency-handoff/artifacts/${ART_1}`) {
        return jsonResponse({ detail: { code: 'shield_seat', message: 'A shield seat stands outside the chain.' } }, 403)
      }
      throw new Error(`unexpected ${url}`)
    })

    const { container } = render(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={SEAT.handle}>
          <main className="console">
            <header className="mast">
              <span className="meta" tabIndex={-1}>Dean Rivera</span>
            </header>
            <EmergencyHandoff seat={SEAT} defaultOpen />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )
    await screen.findByText(/no open emergency handoff episodes/i)
    fireEvent.change(screen.getByLabelText(/artifact id \(uuid\)/i), { target: { value: ART_1 } })
    const inspectBtn = screen.getByRole('button', { name: /^inspect artifact$/i })
    inspectBtn.focus()
    fireEvent.click(inspectBtn)
    await waitFor(() => {
      expect(container.querySelector('section[aria-label="Emergency handoff"]')).toBeNull()
    })
    expect(document.activeElement).toBe(container.querySelector('.mast .meta'))
  })
})

describe('EmergencyHandoff — R2 P1-6 stale inspector, 409/404 re-reads, invalid-UUID seq bump & mid-flight Replace lock', () => {
  it('auto-inspects newly ratified replacement, locks Replace this artifact mid-flight, cancels stale valid GET on invalid UUID, and preserves 409 refusal in top status on unmount', async () => {
    const slowRatify = deferred<Response>()
    const slowInspectArt1 = deferred<Response>()
    let ep1Owned = false
    let art2Revoked = false
    let inspectArt1Count = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url === '/api/console/emergency-handoff/artifacts') {
        return slowRatify.promise
      }
      if (init?.method === 'POST' && url === `/api/console/emergency-handoff/artifacts/${ART_2}/revoke`) {
        art2Revoked = true
        return Promise.resolve(jsonResponse({ detail: { code: 'artifact_already_revoked', message: 'Artifact was already revoked by another seat.' } }, 409))
      }
      if (init?.method === 'POST' && url === `/api/console/emergency-handoffs/${EP_1}/claim`) {
        ep1Owned = true
        return Promise.resolve(jsonResponse({ detail: { code: 'already_owned', message: 'Episode already claimed by ops-backup.' } }, 409))
      }
      if (url === `/api/console/emergency-handoff/artifacts/${ART_1}`) {
        inspectArt1Count += 1
        if (inspectArt1Count === 1) return Promise.resolve(jsonResponse(makeArtifact({ artifact_id: ART_1, revision: 1 })))
        return slowInspectArt1.promise
      }
      if (url === `/api/console/emergency-handoff/artifacts/${ART_2}`) {
        return Promise.resolve(jsonResponse(makeArtifact({
          artifact_id: ART_2,
          revision: 2,
          replaces_artifact_id: ART_1,
          effective_status: art2Revoked ? 'revoked' : 'valid',
          revocation: art2Revoked
            ? { by: 'ops-backup', reason: 'Superseded earlier.', at: '2026-12-20T19:30:00.000Z', replacement_artifact_id: null }
            : null,
        })))
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return Promise.resolve(jsonResponse({
          items: [makeEpisode({
            episode_id: EP_1,
            owner_operator_id: ep1Owned ? 'op-2' : null,
            owner_handle: ep1Owned ? 'ops-backup' : null,
            owner_status: ep1Owned ? 'active' : 'unassigned',
          })],
          next_cursor: null,
        }))
      }
      throw new Error(`unexpected ${url}`)
    })

    const { container } = renderPanel({ defaultOpen: true })
    expect(await screen.findByText(EP_1)).toBeTruthy()

    // Inspect ART_1 first
    fireEvent.change(screen.getByLabelText(/artifact id \(uuid\)/i), { target: { value: ART_1 } })
    fireEvent.click(screen.getByRole('button', { name: /^inspect artifact$/i }))
    const inspectRegion = screen.getByRole('heading', { name: /artifact inspector/i }).closest('div.card') as HTMLElement
    expect(await within(inspectRegion).findByText(ART_1)).toBeTruthy()

    // Start slow Ratify -> Replace this artifact MUST be disabled while in flight!
    fireEvent.change(screen.getByLabelText(/owner handle/i), { target: { value: 'ops-lead' } })
    fireEvent.change(screen.getByLabelText(/contact 1 ref/i), { target: { value: 'oncall-primary' } })
    fireEvent.change(screen.getByLabelText(/contact 1 endpoint/i), { target: { value: '555-0101' } })
    fireEvent.change(screen.getByLabelText(/why you are ratifying this handoff artifact/i), {
      target: { value: 'Replacing artifact 1.' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to ratify handoff artifact/i }))
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))

    const replaceBtn = screen.getByRole('button', { name: /replace this artifact/i }) as HTMLButtonElement
    expect(replaceBtn.disabled).toBe(true)

    // Settle Ratify 201 -> inspector MUST automatically inspect ART_2 (not remain stale on ART_1!)
    await act(async () => {
      slowRatify.resolve(jsonResponse({
        artifact_id: ART_2,
        request_id: REQ_SEED,
        mode: 'human_relay',
        revision: 2,
        artifact_sha256: 'c'.repeat(64),
        ratified_by: SEAT.handle,
        owner_handle: 'ops-lead',
        valid_from: '2026-12-20T19:00:00.000Z',
        expires_at: '2026-12-27T19:00:00.000Z',
        settings_version: 1,
        replaces_artifact_id: ART_1,
        graph_release_ref: 'graph-rel-01',
        class: 'emergency_handoff',
        simulation: true,
      }, 201))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(await within(inspectRegion).findByText(ART_2)).toBeTruthy()

    // Revoke ART_2 returns 409 (already revoked) -> triggers artifact re-read, form unmounts, refusal preserved in top status!
    fireEvent.change(screen.getByLabelText(/why you are revoking this artifact/i), {
      target: { value: 'Trying to revoke.' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to revoke artifact/i }))
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))
    await waitFor(() => {
      expect(screen.queryByRole('button', { name: /hold to revoke artifact/i })).toBeNull()
      const staleEl = container.querySelector('details.card.esccard > div > p.escrefused[role="status"]')
      expect(staleEl?.textContent).toContain('Artifact was already revoked by another seat.')
    })

    // Claim EP_1 returns 409 (now owned) -> triggers list re-read, ClaimEpisodeForm unmounts, refusal preserved in dedicated .escrefused slot!
    fireEvent.change(screen.getByRole('textbox', { name: new RegExp(`${EP_1}.*why you are claiming`, 'i') }), {
      target: { value: 'Trying to claim.' },
    })
    fireEvent.click(screen.getByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') }))
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))
    await waitFor(() => {
      expect(screen.queryByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') })).toBeNull()
      const staleEl = container.querySelector('details.card.esccard > div > p.escrefused[role="status"]')
      expect(staleEl?.textContent).toContain('Episode already claimed by ops-backup.')
    })

    // Invalid UUID inspect submission MUST bump inspectSeqRef so an in-flight valid GET cannot overwrite the validation error!
    fireEvent.change(screen.getByLabelText(/artifact id \(uuid\)/i), { target: { value: ART_1 } })
    fireEvent.click(screen.getByRole('button', { name: /^inspect artifact$/i }))
    const inspectForm = screen.getByLabelText(/artifact id \(uuid\)/i).closest('form') as HTMLFormElement
    fireEvent.change(screen.getByLabelText(/artifact id \(uuid\)/i), { target: { value: 'not-a-uuid' } })
    fireEvent.submit(inspectForm)
    expect(within(inspectRegion).getByText(/canonical lowercase artifact uuid/i)).toBeTruthy()

    await act(async () => {
      slowInspectArt1.resolve(jsonResponse(makeArtifact({ artifact_id: ART_1 })))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(within(inspectRegion).getByText(/canonical lowercase artifact uuid/i)).toBeTruthy()
  })
})

describe('EmergencyHandoff — R2 P1-7 duplicate contact aria-describedby & axe-core on incomplete rows', () => {
  it('renders contactsProblem when duplicate contact refs exist alongside blank sibling endpoints and passes axe-core', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async () => jsonResponse({ items: [], next_cursor: null }))

    const { container } = renderPanel({ defaultOpen: true })
    await screen.findByText(/no open emergency handoff episodes/i)

    fireEvent.change(screen.getByLabelText(/contact 1 ref/i), { target: { value: 'oncall-dup' } })
    fireEvent.click(screen.getByRole('button', { name: /add contact/i }))
    fireEvent.change(screen.getByLabelText(/contact 2 ref/i), { target: { value: 'oncall-dup' } })

    // Both endpoints are still blank, yet dupRef is true -> contactsProblem MUST render so aria-describedby resolves!
    const c1Ref = screen.getByLabelText(/contact 1 ref/i)
    const errId = c1Ref.getAttribute('aria-describedby')
    expect(errId).toBeTruthy()
    expect(document.getElementById(errId!)).toBeTruthy()
    expect(screen.getByText(/must be unique/i)).toBeTruthy()

    const results = await axe.run(container, {
      runOnly: WCAG22_RUN_ONLY,
      resultTypes: ['violations'],
    })
    expect(results.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })
})

describe('EmergencyHandoff — R2 P2-8 polish: focus preservation, replacement link, clean 404, collapsed revoke guard & Load-next-page sync lock', () => {
  it('preserves focus when Load next page, Remove contact, and Add contact (at max 4) unmount; prevents same-tick double Load next page; renders replacement_artifact_id; cleans 404 wording; skips GET when revoked while collapsed', async () => {
    const cursorPage = deferred<Response>()
    const slowRevoke = deferred<Response>()
    let cursorGets = 0
    let art1GetsAfterRevoke = 0
    let revokeStarted = false

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url === `/api/console/emergency-handoff/artifacts/${ART_1}/revoke`) {
        revokeStarted = true
        return slowRevoke.promise
      }
      if (url === `/api/console/emergency-handoff/artifacts/${ART_1}`) {
        if (revokeStarted) art1GetsAfterRevoke += 1
        return Promise.resolve(jsonResponse(makeArtifact({ artifact_id: ART_1 })))
      }
      if (url === `/api/console/emergency-handoff/artifacts/${ART_2}`) {
        return Promise.resolve(jsonResponse(makeArtifact({
          artifact_id: ART_2,
          effective_status: 'revoked',
          revocation: {
            by: 'dean-rivera',
            reason: 'Superseded by newer artifact.',
            at: '2026-12-20T19:00:00.000Z',
            replacement_artifact_id: ART_1,
          },
        })))
      }
      if (url === `/api/console/cards/${CARD_1}/emergency-handoff`) {
        return Promise.resolve(jsonResponse({ detail: { code: 'not_found', message: 'No handoff record is available.' } }, 404))
      }
      if (url === '/api/console/emergency-handoffs?scope=open&limit=50') {
        return Promise.resolve(jsonResponse({ items: [makeEpisode({ episode_id: EP_1 })], next_cursor: CURSOR_1 }))
      }
      if (url.includes(`cursor=${encodeURIComponent(CURSOR_1)}`)) {
        cursorGets += 1
        return cursorPage.promise
      }
      throw new Error(`unexpected ${url}`)
    })

    const { container } = renderPanel({ cardId: CARD_1, defaultOpen: true })
    expect(await screen.findByText(EP_1)).toBeTruthy()

    // 1. Clean 404 wording in CardHandoffSection (direct state.message, no nested double wording!)
    const cardSection = screen.getByRole('heading', { name: /this card/i }).closest('div.card') as HTMLElement
    const calm404 = await within(cardSection).findByText('No handoff record is available.')
    expect(calm404.textContent).toBe('No handoff record is available.')

    // 2. Same-tick double-click on Load next page fires ONLY ONE request, and when last page removes button focus never drops to body!
    const loadMoreBtn = screen.getByRole('button', { name: /load next page/i })
    loadMoreBtn.focus()
    fireEvent.click(loadMoreBtn)
    fireEvent.click(loadMoreBtn)
    expect(cursorGets).toBe(1)

    await act(async () => {
      cursorPage.resolve(jsonResponse({ items: [makeEpisode({ episode_id: EP_2, card_id: CARD_2 })], next_cursor: null }))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(screen.queryByRole('button', { name: /load next page/i })).toBeNull()
    expect(document.activeElement).not.toBe(document.body)

    // 3. Add contact up to MAX_CONTACTS=4 (button unmounts) -> focus moves cleanly (never body); Remove contact -> focus moves cleanly!
    const addBtn = screen.getByRole('button', { name: /^add contact$/i })
    addBtn.focus()
    fireEvent.click(addBtn)
    fireEvent.click(screen.getByRole('button', { name: /^add contact$/i }))
    const lastAddBtn = screen.getByRole('button', { name: /^add contact$/i })
    lastAddBtn.focus()
    fireEvent.click(lastAddBtn)
    expect(screen.queryByRole('button', { name: /^add contact$/i })).toBeNull()
    expect(document.activeElement).not.toBe(document.body)

    const remove4Btn = screen.getByRole('button', { name: /remove contact 4/i })
    remove4Btn.focus()
    fireEvent.click(remove4Btn)
    expect(document.activeElement).not.toBe(document.body)

    // 4. Inspect revoked artifact with replacement_artifact_id -> renders Replaced by + clickable inspect button!
    fireEvent.change(screen.getByLabelText(/artifact id \(uuid\)/i), { target: { value: ART_2 } })
    fireEvent.click(screen.getByRole('button', { name: /^inspect artifact$/i }))
    expect(await screen.findByText(/replaced by/i)).toBeTruthy()
    const inspectReplacementBtn = screen.getByRole('button', { name: new RegExp(`inspect replacement ${ART_1}`, 'i') })
    fireEvent.click(inspectReplacementBtn)
    expect(await screen.findByRole('button', { name: /hold to revoke artifact/i })).toBeTruthy()

    // 5. Collapse while Revoke is in flight -> handleRevoked MUST NOT fire GET /artifacts/ART_1 while collapsed!
    fireEvent.change(screen.getByLabelText(/why you are revoking this artifact/i), {
      target: { value: 'Revoking while collapsing.' },
    })
    fireEvent.click(screen.getByRole('button', { name: /hold to revoke artifact/i }))
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))
    expandDisclosure(container)

    await act(async () => {
      slowRevoke.resolve(jsonResponse({
        artifact_id: ART_1,
        request_id: REQ_SEED,
        revoked_at: '2026-12-20T19:45:00.000Z',
        revoked_by: SEAT.handle,
        already_recorded: false,
      }))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(art1GetsAfterRevoke).toBe(0)
  })
})

describe('EmergencyHandoff — R3 R2-1 HoldToSign off-window blur/visibilitychange & onKeyDown clear', () => {
  it('clears committed pointer/key state on window blur, document visibilitychange (hidden), and fresh unmodified Enter/Space keydown', async () => {
    let claimResp = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url === `/api/console/emergency-handoffs/${EP_1}/claim`) {
        return claimResp.promise
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return Promise.resolve(jsonResponse({ items: [makeEpisode({ episode_id: EP_1 })], next_cursor: null }))
      }
      throw new Error(`unexpected ${url}`)
    })

    renderPanel({ defaultOpen: true })
    expect(await screen.findByText(EP_1)).toBeTruthy()
    const reasonInput = screen.getByRole('textbox', { name: new RegExp(`${EP_1}.*why you are claiming`, 'i') })
    const holdBtn = screen.getByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') }) as HTMLButtonElement
    fireEvent.change(reasonInput, { target: { value: 'Off-window release test.' } })

    vi.useFakeTimers()

    // 1. Pointer hold commits -> 409 settles -> window blur clears committed pointer WITHOUT arming suppressClickUntilRef -> immediate click opens confirmstep
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 1, isPrimary: true, pointerType: 'mouse' })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await Promise.resolve() })
    await act(async () => {
      claimResp.resolve(jsonResponse({ detail: { code: 'already_owned', message: 'Conflict blur.' } }, 409))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    act(() => { window.dispatchEvent(new Event('blur')) })
    fireEvent.click(holdBtn)
    expect(screen.getByRole('group', { name: /confirm:/i })).toBeTruthy()
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /cancel/i }))

    // 2. Space hold commits -> 409 settles -> visibilitychange (hidden) clears committed key WITHOUT arming suppressClickUntilRef -> immediate click opens confirmstep
    claimResp = deferred<Response>()
    fireEvent.keyDown(holdBtn, { key: ' ' })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await Promise.resolve() })
    await act(async () => {
      claimResp.resolve(jsonResponse({ detail: { code: 'already_owned', message: 'Conflict hidden.' } }, 409))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    Object.defineProperty(document, 'hidden', { configurable: true, value: true })
    try {
      act(() => { document.dispatchEvent(new Event('visibilitychange')) })
    } finally {
      Object.defineProperty(document, 'hidden', { configurable: true, value: false })
    }
    fireEvent.click(holdBtn)
    expect(screen.getByRole('group', { name: /confirm:/i })).toBeTruthy()
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /cancel/i }))

    // 3. Pointer hold commits -> 409 settles (no pointerup yet) -> fresh unmodified Enter opens confirmstep -> Escape keeps pointer watch alive so lifting finger + trailing click never re-opens unasked, then next bare click opens confirmstep!
    claimResp = deferred<Response>()
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 3, isPrimary: true, pointerType: 'mouse' })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await Promise.resolve() })
    await act(async () => {
      claimResp.resolve(jsonResponse({ detail: { code: 'already_owned', message: 'Conflict keydown.' } }, 409))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step = screen.getByRole('group', { name: /confirm:/i })
    expect(step).toBeTruthy()
    fireEvent.keyDown(step, { key: 'Escape' })
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()
    // Lifting the still-held pointer + trailing compat click is swallowed cleanly
    act(() => { window.dispatchEvent(Object.assign(new Event('pointerup'), { pointerId: 3, isPrimary: true, pointerType: 'mouse' })) })
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()
    // Subsequent genuine click opens confirmstep cleanly
    fireEvent.click(holdBtn)
    expect(screen.getByRole('group', { name: /confirm:/i })).toBeTruthy()
  })
})

describe('EmergencyHandoff — R3 R2-2 preserveCurrent stale-refusal re-reads with real deferred latency', () => {
  it('keeps ClaimEpisodeForm & HoldToSign mounted during async 409 follow-up GET, preserves Order B, avoids duplicate status banners, and announces only when form unmounts', async () => {
    let listCall = 0
    let cardCall = 0
    let claimCall = 0
    let deferredList = deferred<Response>()
    let deferredCard = deferred<Response>()

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url === `/api/console/emergency-handoffs/${EP_1}/claim`) {
        claimCall += 1
        const msg = claimCall === 1 ? 'Temporary lock conflict.' : 'Claimed by ops-backup.'
        return Promise.resolve(jsonResponse({ detail: { code: 'already_owned', message: msg } }, 409))
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        listCall += 1
        if (listCall === 1) {
          return Promise.resolve(jsonResponse({ items: [makeEpisode({ episode_id: EP_1, card_id: CARD_1 })], next_cursor: null }))
        }
        return deferredList.promise
      }
      if (url === `/api/console/cards/${CARD_1}/emergency-handoff`) {
        cardCall += 1
        if (cardCall === 1) {
          return Promise.resolve(jsonResponse(makeCardHandoff({ card_id: CARD_1, episode: makeEpisode({ episode_id: EP_1, card_id: CARD_1 }) })))
        }
        return deferredCard.promise
      }
      throw new Error(`unexpected ${url}`)
    })

    const { container } = renderPanel({ cardId: CARD_1, defaultOpen: true })
    await waitFor(() => {
      expect(screen.getAllByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') })).toHaveLength(2)
    })

    const [cardReason] = screen.getAllByRole('textbox', { name: new RegExp(`${EP_1}.*why you are claiming`, 'i') })
    fireEvent.change(cardReason, { target: { value: 'Testing deferred follow-up GET.' } })
    const [, listHold] = screen.getAllByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') }) as HTMLButtonElement[]

    vi.useFakeTimers()

    // Pointer hold commits -> 409 -> follow-up GETs are deferred!
    fireEvent.pointerDown(listHold, { button: 0, pointerId: 11, isPrimary: true, pointerType: 'touch' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    // While follow-up GETs are STILL pending:
    // 1. Exact same HoldToSign button stays mounted (no unmount flash!)
    expect(document.contains(listHold)).toBe(true)
    // 2. Top status is STILL empty (no premature unmount announcement / duplicate status banner!)
    const topStatus = container.querySelector('p[role="status"][tabindex="-1"]') as HTMLElement
    expect(topStatus.textContent).toBe('')
    // 3. Order B suppression survives slow (>450ms) release while follow-up GET is still in flight!
    act(() => { vi.advanceTimersByTime(600) })
    act(() => { window.dispatchEvent(Object.assign(new Event('pointerup'), { pointerId: 11 })) })
    fireEvent.click(listHold)
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()

    // Resolve follow-up GETs with EP_1 STILL claimable -> form stays mounted, top status still empty!
    await act(async () => {
      deferredList.resolve(jsonResponse({ items: [makeEpisode({ episode_id: EP_1, card_id: CARD_1 })], next_cursor: null }))
      deferredCard.resolve(jsonResponse(makeCardHandoff({ card_id: CARD_1, episode: makeEpisode({ episode_id: EP_1, card_id: CARD_1 }) })))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(document.contains(listHold)).toBe(true)
    expect(topStatus.textContent).toBe('')

    // Second Claim 409 whose deferred follow-up GETs return EP_1 NOW owned -> stays mounted until GET resolves, then unmounts and announces in top status!
    deferredList = deferred<Response>()
    deferredCard = deferred<Response>()
    fireEvent.pointerDown(listHold, { button: 0, pointerId: 12, isPrimary: true, pointerType: 'mouse' })
    fireEvent.pointerUp(listHold, { button: 0, pointerId: 12 })
    fireEvent.click(listHold)
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(document.contains(listHold)).toBe(true)
    expect(topStatus.textContent).toBe('')

    const ownedEp = makeEpisode({
      episode_id: EP_1,
      card_id: CARD_1,
      owner_operator_id: 'op-backup',
      owner_handle: 'ops-backup',
      owner_status: 'active',
    })
    await act(async () => {
      deferredList.resolve(jsonResponse({ items: [ownedEp], next_cursor: null }))
      deferredCard.resolve(jsonResponse(makeCardHandoff({ card_id: CARD_1, episode: ownedEp })))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(screen.queryByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') })).toBeNull()
    const staleEl = container.querySelector('details.card.esccard > div > p.escrefused[role="status"]')
    expect(staleEl?.textContent).toContain('Claimed by ops-backup.')
    expect(topStatus.textContent).toBe('')
  })
})

describe('EmergencyHandoff — R3 R2-3 cross-mount useActed refresh & refusal persistence under SeatMemoryScope', () => {
  it('refreshes Mount 2 via useActed when Mount 1 in-flight claim settles 200 after unmount, and propagates Mount 1 409 refusal to Mount 2 even when EP_2 becomes active/unowned-form-removed', async () => {
    let slowPost = deferred<Response>()
    let ep1Claimed = false
    let ep2OwnedByOther = false
    let ep2ClaimMode: 'slow409' = 'slow409'
    let slow409 = deferred<Response>()

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url === `/api/console/emergency-handoffs/${EP_1}/claim`) {
        return slowPost.promise
      }
      if (init?.method === 'POST' && url === `/api/console/emergency-handoffs/${EP_2}/claim`) {
        if (ep2ClaimMode === 'slow409') return slow409.promise
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return Promise.resolve(jsonResponse({
          items: [
            makeEpisode({
              episode_id: EP_1,
              owner_operator_id: ep1Claimed ? 'op-dean' : null,
              owner_handle: ep1Claimed ? SEAT.handle : null,
              owner_status: ep1Claimed ? 'active' : 'unassigned',
            }),
            makeEpisode({
              episode_id: EP_2,
              card_id: CARD_2,
              owner_operator_id: ep2OwnedByOther ? 'op-backup' : null,
              owner_handle: ep2OwnedByOther ? 'ops-backup' : null,
              owner_status: ep2OwnedByOther ? 'active' : 'unassigned',
            }),
          ],
          next_cursor: null,
        }))
      }
      throw new Error(`unexpected ${url}`)
    })

    function RemountHarness({ mountId }: { mountId: number }) {
      return (
        <SeatMemoryScope>
          <SeatDraftHarness seatHandle={SEAT.handle}>
            <main className="console">
              <EmergencyHandoff key={mountId} seat={SEAT} defaultOpen />
            </main>
          </SeatDraftHarness>
        </SeatMemoryScope>
      )
    }

    const { rerender } = render(<RemountHarness mountId={1} />)
    expect(await screen.findByText(EP_1)).toBeTruthy()

    // Start slow Claim on EP_1 and slow Claim on EP_2 in Mount 1
    fireEvent.change(screen.getByRole('textbox', { name: new RegExp(`${EP_1}.*why you are claiming`, 'i') }), {
      target: { value: 'Cross-mount commit test.' },
    })
    fireEvent.click(screen.getByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') }))
    fireEvent.click(within(screen.getByRole('group', { name: new RegExp(`${EP_1}.*confirm:`, 'i') })).getByRole('button', { name: /confirm:/i }))

    fireEvent.change(screen.getByRole('textbox', { name: new RegExp(`${EP_2}.*why you are claiming`, 'i') }), {
      target: { value: 'Cross-mount refusal test.' },
    })
    fireEvent.click(screen.getByRole('button', { name: new RegExp(`${EP_2}.*hold to claim`, 'i') }))
    fireEvent.click(within(screen.getByRole('group', { name: new RegExp(`${EP_2}.*confirm:`, 'i') })).getByRole('button', { name: /confirm:/i }))

    // Unmount Mount 1 and mount Mount 2 inside SAME SeatMemoryScope while both POSTs are still in flight!
    rerender(<RemountHarness mountId={2} />)
    expect(await screen.findByText(EP_1)).toBeTruthy()

    // Settle Mount 1's EP_1 POST as 200 OK -> Mount 2 MUST re-read via useActed and show Owned by dean-rivera!
    ep1Claimed = true
    await act(async () => {
      slowPost.resolve(jsonResponse(makeEpisode({
        episode_id: EP_1,
        owner_operator_id: 'op-dean',
        owner_handle: SEAT.handle,
        owner_status: 'active',
      })))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(await screen.findByText(`Owned by ${SEAT.handle}.`)).toBeTruthy()

    // Settle Mount 1's EP_2 POST as 409 while EP_2 is now active/owned by ops-backup -> ClaimEpisodeForm unmounts on Mount 2, and Mount 2 MUST STILL render the refusal visibly from SeatMemoryScope!
    ep2OwnedByOther = true
    await act(async () => {
      slow409.resolve(jsonResponse({ detail: { code: 'already_owned', message: 'Cross-mount 409 refusal.' } }, 409))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(await screen.findByText('Owned by ops-backup.')).toBeTruthy()
    expect(screen.queryByRole('button', { name: new RegExp(`${EP_2}.*hold to claim`, 'i') })).toBeNull()
    expect(await screen.findByText('Cross-mount 409 refusal.')).toBeTruthy()
  })
})

describe('EmergencyHandoff — R3 R2-4 render-phase seat reset & error-to-ok Refresh focus recovery', () => {
  it('suppresses premature CardHandoffSection GET on standalone seat switch and recovers focus on 500 -> 200 Refresh', async () => {
    const seatBList = deferred<Response>()
    let currentSeat = SEAT.handle
    let seatBCardGets = 0
    let listErrorMode = false

    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      if (url === `/api/console/cards/${CARD_1}/emergency-handoff`) {
        if (currentSeat === SEAT_B.handle) seatBCardGets += 1
        return Promise.resolve(jsonResponse(makeCardHandoff({ card_id: CARD_1, episode: makeEpisode({ episode_id: EP_1 }) })))
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        if (currentSeat === SEAT_B.handle) return seatBList.promise
        if (listErrorMode) return Promise.resolve(new Response('down', { status: 500 }))
        return Promise.resolve(jsonResponse({ items: [makeEpisode({ episode_id: EP_1 })], next_cursor: null }))
      }
      throw new Error(`unexpected ${url}`)
    })

    function Harness({ seat }: { seat: Seat }) {
      return (
        <SeatMemoryScope>
          <SeatDraftHarness seatHandle={seat.handle}>
            <main className="console">
              <EmergencyHandoff seat={seat} cardId={CARD_1} defaultOpen />
            </main>
          </SeatDraftHarness>
        </SeatMemoryScope>
      )
    }

    const { rerender, unmount } = render(<Harness seat={SEAT} />)
    expect(await screen.findByText(/overlay/i)).toBeTruthy()

    // Switch standalone prop directly to SEAT_B (pending authorization!) -> ZERO premature card GET for SEAT_B!
    currentSeat = SEAT_B.handle
    rerender(<Harness seat={SEAT_B} />)
    expect(seatBCardGets).toBe(0)
    expect(screen.queryByRole('heading', { name: /this card/i })).toBeNull()
    unmount()

    // Part 2: 500 -> 200 OK via error-card Refresh recovers focus onto Campus handoffs heading (never body!)
    currentSeat = SEAT.handle
    listErrorMode = true
    render(<Harness seat={SEAT} />)
    const errRefresh = await screen.findByRole('button', { name: /^refresh$/i })
    errRefresh.focus()
    listErrorMode = false
    fireEvent.click(errRefresh)
    expect(await screen.findByText(EP_1)).toBeTruthy()
    expect(document.activeElement).not.toBe(document.body)
    expect(document.activeElement?.textContent).toBe('Campus handoffs')
  })
})

describe('EmergencyHandoff — proactive F1–F4 hardening (settled-read gating, failed re-read survival, >450ms release, viewport/nav hold cancel)', () => {
  it('F1: withholds stale pre-act ClaimEpisodeForm immediately on post-act confirmation while follow-up GETs are in flight', async () => {
    let listGets = 0
    let cardGets = 0
    const followUpList = deferred<Response>()
    const followUpCard = deferred<Response>()
    const claimPost = deferred<Response>()

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url === `/api/console/emergency-handoffs/${EP_1}/claim`) {
        return claimPost.promise
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        listGets += 1
        if (listGets === 1) {
          return Promise.resolve(jsonResponse({ items: [makeEpisode({ episode_id: EP_1, card_id: CARD_1 })], next_cursor: null }))
        }
        return followUpList.promise
      }
      if (url === `/api/console/cards/${CARD_1}/emergency-handoff`) {
        cardGets += 1
        if (cardGets === 1) {
          return Promise.resolve(jsonResponse(makeCardHandoff({ card_id: CARD_1, episode: makeEpisode({ episode_id: EP_1, card_id: CARD_1 }) })))
        }
        return followUpCard.promise
      }
      throw new Error(`unexpected ${url}`)
    })

    const { container } = renderPanel({ cardId: CARD_1, defaultOpen: true })
    await waitFor(() => {
      expect(screen.getAllByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') })).toHaveLength(2)
    })
    const [cardReason] = screen.getAllByRole('textbox', { name: new RegExp(`${EP_1}.*why you are claiming`, 'i') })
    fireEvent.change(cardReason, { target: { value: 'Taking ownership of episode.' } })
    const [, listHold] = screen.getAllByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') })
    fireEvent.keyDown(listHold, { key: 'Enter' })
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))

    // Resolve claim 200 OK while both follow-up GETs remain pending
    await act(async () => {
      claimPost.resolve(jsonResponse({ episode_id: EP_1, claimed: true }))
      await Promise.resolve()
      await Promise.resolve()
    })

    // Confirmed status is visible, and ZERO stale pre-act ClaimEpisodeForms may render!
    const topStatus = container.querySelector('p[role="status"][tabindex="-1"]') as HTMLElement
    expect(topStatus.textContent).toContain(`Claimed emergency handoff episode ${EP_1}.`)
    expect(screen.queryAllByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') })).toHaveLength(0)

    // Settle follow-up GETs with owned episode -> renders settled owned state
    const ownedEp = makeEpisode({
      episode_id: EP_1,
      card_id: CARD_1,
      owner_operator_id: 'op-1',
      owner_handle: SEAT.handle,
      owner_status: 'active',
    })
    await act(async () => {
      followUpList.resolve(jsonResponse({ items: [ownedEp], next_cursor: null }))
      followUpCard.resolve(jsonResponse(makeCardHandoff({ card_id: CARD_1, episode: ownedEp })))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(await screen.findAllByText(`Owned by ${SEAT.handle}.`)).toHaveLength(2)
  })

  it('F1b: withholds stale RevokeArtifactForm on sibling mount while artifact re-read is in flight after cross-mount revoke', async () => {
    const revokePost = deferred<Response>()
    const m2ArtifactReRead = deferred<Response>()
    let artifactGets = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.endsWith('/revoke')) return revokePost.promise
      if (url === `/api/console/emergency-handoff/artifacts/${ART_1}`) {
        artifactGets += 1
        if (artifactGets <= 2) return Promise.resolve(jsonResponse(makeArtifact()))
        return m2ArtifactReRead.promise
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return Promise.resolve(jsonResponse({ items: [], next_cursor: null }))
      }
      throw new Error(`unexpected ${url}`)
    })

    function DualHandoff({ showFirst }: { showFirst: boolean }) {
      return (
        <SeatDraftHarness seatHandle={SEAT.handle}>
          <main className="console">
            {showFirst && (
              <div data-testid="eh-m1">
                <EmergencyHandoff seat={SEAT} defaultOpen />
              </div>
            )}
            <div data-testid="eh-m2">
              <EmergencyHandoff seat={SEAT} defaultOpen />
            </div>
          </main>
        </SeatDraftHarness>
      )
    }

    const view = render(
      <SeatMemoryScope>
        <DualHandoff showFirst />
      </SeatMemoryScope>,
    )
    const m1 = screen.getByTestId('eh-m1')
    const m2 = screen.getByTestId('eh-m2')
    await within(m1).findByText(/no open emergency handoff episodes/i)
    await within(m2).findByText(/no open emergency handoff episodes/i)

    // Both mounts inspect ART_1
    fireEvent.change(within(m1).getByLabelText(/artifact id \(uuid\)/i), { target: { value: ART_1 } })
    fireEvent.click(within(m1).getByRole('button', { name: /^inspect artifact$/i }))
    fireEvent.change(within(m2).getByLabelText(/artifact id \(uuid\)/i), { target: { value: ART_1 } })
    fireEvent.click(within(m2).getByRole('button', { name: /^inspect artifact$/i }))

    const revokeReason1 = await within(m1).findByLabelText(/why you are revoking this artifact/i)
    await within(m2).findByLabelText(/why you are revoking this artifact/i)

    // Mount 1 starts revoke, unmounts mid-flight, then settles 200 OK
    fireEvent.change(revokeReason1, { target: { value: 'Revoking from sibling mount.' } })
    fireEvent.keyDown(within(m1).getByRole('button', { name: /hold to revoke artifact/i }), { key: 'Enter' })
    fireEvent.click(within(m1).getByRole('button', { name: /confirm: revoke artifact/i }))

    view.rerender(
      <SeatMemoryScope>
        <DualHandoff showFirst={false} />
      </SeatMemoryScope>,
    )

    await act(async () => {
      revokePost.resolve(jsonResponse({
        artifact_id: ART_1,
        request_id: REQ_SEED,
        revoked_at: '2026-12-20T18:10:00.000Z',
        revoked_by: SEAT.handle,
        already_recorded: false,
      }))
      await Promise.resolve()
      await Promise.resolve()
    })

    // While Mount 2's follow-up artifact GET is in flight, stale RevokeArtifactForm MUST NOT render!
    await waitFor(() => expect(artifactGets).toBe(3))
    expect(within(m2).queryByRole('button', { name: /hold to revoke artifact/i })).toBeNull()

    await act(async () => {
      m2ArtifactReRead.resolve(jsonResponse(makeArtifact({
        effective_status: 'revoked',
        revocation: {
          by: SEAT.handle,
          reason: 'Revoking from sibling mount.',
          at: '2026-12-20T18:10:00.000Z',
          replacement_artifact_id: null,
        },
      })))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(await within(m2).findByText('Revoking from sibling mount.')).toBeTruthy()
    expect(within(m2).queryByRole('button', { name: /hold to revoke artifact/i })).toBeNull()
  })

  it('F2: preserves confirmed 200 OK status and 409 stale refusals across failed follow-up GETs (claim and revoke)', async () => {
    // Part A: Claim 200 OK -> follow-up GET 500 preserves confirmation notice
    let listCallsA = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.endsWith('/claim')) {
        return Promise.resolve(jsonResponse({ episode_id: EP_1, claimed: true }))
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        listCallsA += 1
        if (listCallsA === 1) {
          return Promise.resolve(jsonResponse({ items: [makeEpisode({ episode_id: EP_1 })], next_cursor: null }))
        }
        return Promise.resolve(new Response(JSON.stringify({ detail: 'list backend failed' }), { status: 500 }))
      }
      throw new Error(`unexpected ${url}`)
    })

    const viewA = renderPanel({ defaultOpen: true })
    const reasonA = await screen.findByRole('textbox', { name: new RegExp(`${EP_1}.*why you are claiming`, 'i') })
    fireEvent.change(reasonA, { target: { value: 'Claiming before re-read failure.' } })
    fireEvent.keyDown(screen.getByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') }), { key: 'Enter' })
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))
    await screen.findByText('list backend failed')
    expect(screen.getByText(`Claimed emergency handoff episode ${EP_1}.`)).toBeTruthy()
    viewA.unmount()

    // Part B: Claim 409 -> follow-up GET 500 preserves 409 refusal banner
    vi.restoreAllMocks()
    let listCallsB = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.endsWith('/claim')) {
        return Promise.resolve(jsonResponse({ detail: { code: 'already_owned', message: 'Episode already claimed by ops-backup.' } }, 409))
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        listCallsB += 1
        if (listCallsB === 1) {
          return Promise.resolve(jsonResponse({ items: [makeEpisode({ episode_id: EP_1 })], next_cursor: null }))
        }
        return Promise.resolve(new Response(JSON.stringify({ detail: 'list unavailable after 409' }), { status: 500 }))
      }
      throw new Error(`unexpected ${url}`)
    })

    const viewB = renderPanel({ defaultOpen: true })
    const reasonB = await screen.findByRole('textbox', { name: new RegExp(`${EP_1}.*why you are claiming`, 'i') })
    fireEvent.change(reasonB, { target: { value: 'Triggering 409 with failed follow-up.' } })
    fireEvent.keyDown(screen.getByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') }), { key: 'Enter' })
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))
    await screen.findByText('list unavailable after 409')
    expect(screen.getByText('Episode already claimed by ops-backup.')).toBeTruthy()
    viewB.unmount()

    // Part C: Revoke 409 -> follow-up GET /artifacts/{id} 500 preserves 409 refusal banner
    vi.restoreAllMocks()
    let inspectCalls = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.endsWith('/revoke')) {
        return Promise.resolve(jsonResponse({ detail: { code: 'already_revoked', message: 'Artifact already revoked by ops-backup.' } }, 409))
      }
      if (url === `/api/console/emergency-handoff/artifacts/${ART_1}`) {
        inspectCalls += 1
        if (inspectCalls === 1) return Promise.resolve(jsonResponse(makeArtifact()))
        return Promise.resolve(new Response(JSON.stringify({ detail: 'artifact read failed after 409' }), { status: 500 }))
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return Promise.resolve(jsonResponse({ items: [], next_cursor: null }))
      }
      throw new Error(`unexpected ${url}`)
    })

    renderPanel({ defaultOpen: true })
    await screen.findByText(/no open emergency handoff episodes/i)
    fireEvent.change(screen.getByLabelText(/artifact id \(uuid\)/i), { target: { value: ART_1 } })
    fireEvent.click(screen.getByRole('button', { name: /^inspect artifact$/i }))
    const revokeReason = await screen.findByLabelText(/why you are revoking this artifact/i)
    fireEvent.change(revokeReason, { target: { value: 'Revoking with failed follow-up.' } })
    fireEvent.keyDown(screen.getByRole('button', { name: /hold to revoke artifact/i }), { key: 'Enter' })
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))
    await screen.findByText('artifact read failed after 409')
    expect(screen.getByText('Artifact already revoked by ops-backup.')).toBeTruthy()
  })

  it('F3: >450ms slow-refusal pointer release suppresses trailing compat click AND allows an immediate fresh assistive click afterward', async () => {
    const claimPost = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.endsWith('/claim')) return claimPost.promise
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return Promise.resolve(jsonResponse({ items: [makeEpisode({ episode_id: EP_1 })], next_cursor: null }))
      }
      throw new Error(`unexpected ${url}`)
    })

    renderPanel({ defaultOpen: true })
    const reason = await screen.findByRole('textbox', { name: new RegExp(`${EP_1}.*why you are claiming`, 'i') })
    fireEvent.change(reason, { target: { value: 'Slow refusal release test.' } })
    const holdBtn = screen.getByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') })

    vi.useFakeTimers()
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 15, isPrimary: true, pointerType: 'touch' })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })

    // Slow >450ms refusal settles while pointer is still held
    act(() => { vi.advanceTimersByTime(600) })
    await act(async () => {
      claimPost.resolve(jsonResponse({ detail: 'Temporary conflict.' }, 422))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(screen.getByText('Temporary conflict.')).toBeTruthy()

    // Release pointer on button -> browser fires trailing compat click -> MUST NOT open .confirmstep!
    fireEvent.pointerUp(holdBtn, { pointerId: 15, isPrimary: true, pointerType: 'touch' })
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()

    // Immediate fresh assistive click 10ms later (still within 450ms!) MUST open .confirmstep!
    act(() => { vi.advanceTimersByTime(10) })
    fireEvent.click(holdBtn)
    expect(screen.getByRole('group', { name: /confirm:/i })).toBeTruthy()
  })

  it('F4: cancels armed 900ms hold on visibilitychange, pagehide, popstate, capture scroll, and resize with deterministic cleanup', async () => {
    let posts = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts += 1
        return Promise.resolve(jsonResponse({ episode_id: EP_1, claimed: true }))
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return Promise.resolve(jsonResponse({ items: [makeEpisode({ episode_id: EP_1 })], next_cursor: null }))
      }
      throw new Error(`unexpected ${url}`)
    })

    const removeWindowSpy = vi.spyOn(window, 'removeEventListener')
    const removeDocSpy = vi.spyOn(document, 'removeEventListener')
    const { container } = renderPanel({ defaultOpen: true })
    const reason = await screen.findByRole('textbox', { name: new RegExp(`${EP_1}.*why you are claiming`, 'i') })
    fireEvent.change(reason, { target: { value: 'Testing F4 hold cancellations.' } })
    const holdBtn = screen.getByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') })

    vi.useFakeTimers()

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
      fireEvent.pointerDown(holdBtn, { button: 0, pointerId: idx + 30, isPrimary: true })
      expect(holdBtn.className).toContain('holding')
      act(() => { vi.advanceTimersByTime(400) })
      act(() => { tc.fire() })
      expect(holdBtn.className).not.toContain('holding')

      expect(removeDocSpy.mock.calls.some(([type]) => type === 'visibilitychange')).toBe(true)
      expect(removeWindowSpy.mock.calls.some(([type]) => type === 'pagehide')).toBe(true)
      expect(removeWindowSpy.mock.calls.some(([type]) => type === 'popstate')).toBe(true)
      expect(removeWindowSpy.mock.calls.some(([type, , opt]) => (
        type === 'scroll'
        && (opt === true || (typeof opt === 'object' && opt !== null && opt.capture === true))
      ))).toBe(true)
      expect(removeWindowSpy.mock.calls.some(([type]) => type === 'resize')).toBe(true)

      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await Promise.resolve()
      })
      expect(posts).toBe(0)
    }
  })
})

describe('EmergencyHandoff — 7-class ceremony hardening invariants (Classes 1–7)', () => {
  it('Class 1: guards non-Node relatedTarget on blur, enforces 100% capture-flag symmetry, and tears down cleanly on unmount', async () => {
    const slowClaim = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.endsWith('/claim')) return slowClaim.promise
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return Promise.resolve(jsonResponse({ items: [makeEpisode({ episode_id: EP_1 })], next_cursor: null }))
      }
      throw new Error(`unexpected ${url}`)
    })

    const addedWin: Array<{ type: string; fn: EventListenerOrEventListenerObject; capture: boolean }> = []
    const removedWin: Array<{ type: string; fn: EventListenerOrEventListenerObject; capture: boolean }> = []
    const addedDoc: Array<{ type: string; fn: EventListenerOrEventListenerObject; capture: boolean }> = []
    const removedDoc: Array<{ type: string; fn: EventListenerOrEventListenerObject; capture: boolean }> = []

    const origWinAdd = window.addEventListener.bind(window)
    const origWinRem = window.removeEventListener.bind(window)
    const origDocAdd = document.addEventListener.bind(document)
    const origDocRem = document.removeEventListener.bind(document)

    const capOf = (opt?: boolean | AddEventListenerOptions) => (
      typeof opt === 'boolean' ? opt : Boolean(opt && opt.capture)
    )
    vi.spyOn(window, 'addEventListener').mockImplementation((type, fn, opt) => {
      addedWin.push({ type, fn, capture: capOf(opt) })
      return origWinAdd(type, fn, opt)
    })
    vi.spyOn(window, 'removeEventListener').mockImplementation((type, fn, opt) => {
      removedWin.push({ type, fn, capture: capOf(opt) })
      return origWinRem(type, fn, opt)
    })
    vi.spyOn(document, 'addEventListener').mockImplementation((type, fn, opt) => {
      addedDoc.push({ type, fn, capture: capOf(opt) })
      return origDocAdd(type, fn, opt)
    })
    vi.spyOn(document, 'removeEventListener').mockImplementation((type, fn, opt) => {
      removedDoc.push({ type, fn, capture: capOf(opt) })
      return origDocRem(type, fn, opt)
    })

    const rafCallbacks = new Map<number, FrameRequestCallback>()
    let rafSeq = 0
    vi.spyOn(window, 'requestAnimationFrame').mockImplementation((cb) => {
      const id = ++rafSeq
      rafCallbacks.set(id, cb)
      return id
    })
    vi.spyOn(window, 'cancelAnimationFrame').mockImplementation((id) => {
      rafCallbacks.delete(id)
    })

    const { container, unmount } = renderPanel({ defaultOpen: true })
    const reason = await screen.findByRole('textbox', { name: new RegExp(`${EP_1}.*why you are claiming`, 'i') })
    fireEvent.change(reason, { target: { value: 'Class 1 symmetry check.' } })
    const holdBtn = screen.getByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') }) as HTMLButtonElement

    // Non-Node relatedTarget (plain EventTarget/object) on .confirmstep blur and section blurCapture must NEVER throw
    fireEvent.click(holdBtn)
    const step = screen.getByRole('group', { name: /confirm:/i })
    const nonNodeBlur1 = new FocusEvent('focusout', { bubbles: true })
    Object.defineProperty(nonNodeBlur1, 'relatedTarget', { configurable: true, value: {} })
    expect(() => {
      fireEvent(step, nonNodeBlur1)
    }).not.toThrow()
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()

    const sec = container.querySelector('section[aria-label="Emergency handoff"]') as HTMLElement
    const nonNodeBlur2 = new FocusEvent('focusout', { bubbles: true })
    Object.defineProperty(nonNodeBlur2, 'relatedTarget', { configurable: true, value: {} })
    expect(() => {
      fireEvent(sec, nonNodeBlur2)
    }).not.toThrow()

    // Start pointer hold + abort via scroll + unmount while watchers and timers exist -> 100% symmetric teardown
    addedWin.length = 0
    removedWin.length = 0
    addedDoc.length = 0
    removedDoc.length = 0

    vi.useFakeTimers()
    vi.spyOn(window, 'requestAnimationFrame').mockImplementation((cb) => {
      const id = ++rafSeq
      rafCallbacks.set(id, cb)
      return id
    })
    vi.spyOn(window, 'cancelAnimationFrame').mockImplementation((id) => {
      rafCallbacks.delete(id)
    })
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 41, isPrimary: true })
    act(() => { vi.advanceTimersByTime(300) })
    act(() => { window.dispatchEvent(new Event('scroll')) })
    // Arm single-frame rAF suppression on disabled ancestor release, then unmount before rAF runs
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 42, isPrimary: true })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await Promise.resolve() })
    const actrow = holdBtn.closest('.actrow') as HTMLElement
    act(() => {
      actrow.dispatchEvent(Object.assign(new Event('pointerup', { bubbles: true }), { pointerId: 42 }))
    })
    expect(rafCallbacks.size).toBeGreaterThan(0)

    unmount()

    // Every listener added to window/document by HoldToSign must be removed with exact capture symmetry
    for (const a of addedWin) {
      expect(
        removedWin.some((r) => r.type === a.type && r.fn === a.fn && r.capture === a.capture),
      ).toBe(true)
    }
    for (const a of addedDoc) {
      expect(
        removedDoc.some((r) => r.type === a.type && r.fn === a.fn && r.capture === a.capture),
      ).toBe(true)
    }
    // Every scheduled rAF (including carried rAF) must be cancelled when EmergencyHandoff unmounts
    expect(rafCallbacks.size).toBe(0)
  })

  it('Class 2: unified pointer watcher treats disabled-button ancestor-retargeted pointerup as on-button within 12px fuzz (and ignores >12px outside) and suppresses >450ms aborted-hold release', async () => {
    let claimResp = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.endsWith('/claim')) return claimResp.promise
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return Promise.resolve(jsonResponse({ items: [makeEpisode({ episode_id: EP_1 })], next_cursor: null }))
      }
      throw new Error(`unexpected ${url}`)
    })

    const rafQueue: FrameRequestCallback[] = []
    vi.spyOn(window, 'requestAnimationFrame').mockImplementation((cb) => {
      rafQueue.push(cb)
      return rafQueue.length
    })
    vi.spyOn(window, 'cancelAnimationFrame').mockImplementation(() => {})

    renderPanel({ defaultOpen: true })
    const reason = await screen.findByRole('textbox', { name: new RegExp(`${EP_1}.*why you are claiming`, 'i') })
    fireEvent.change(reason, { target: { value: 'Class 2 unified watcher.' } })
    const holdBtn = screen.getByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') }) as HTMLButtonElement
    const actrow = holdBtn.closest('.actrow') as HTMLElement
    vi.spyOn(holdBtn, 'getBoundingClientRect').mockReturnValue({
      left: 100, top: 100, right: 200, bottom: 140, width: 100, height: 40, x: 100, y: 100, toJSON: () => ({}),
    })

    vi.useFakeTimers()
    vi.spyOn(window, 'requestAnimationFrame').mockImplementation((cb) => {
      rafQueue.push(cb)
      return rafQueue.length
    })
    vi.spyOn(window, 'cancelAnimationFrame').mockImplementation(() => {})

    // 1. Disabled-button ancestor-retargeted pointerup WITHIN 12px fuzz (x=210, 10px past right) -> arms single-frame rAF suppression
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 51, isPrimary: true, clientX: 150, clientY: 120 })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await Promise.resolve() })
    expect(holdBtn.disabled).toBe(true)

    act(() => {
      actrow.dispatchEvent(Object.assign(
        new Event('pointerup', { bubbles: true }),
        { pointerId: 51, isPrimary: true, clientX: 210, clientY: 120 },
      ))
    })

    // Same-frame fast 409 re-enables button BEFORE rAF fires -> trailing compat click MUST be swallowed!
    await act(async () => {
      claimResp.resolve(jsonResponse({ detail: 'Conflict 1.' }, 409))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(holdBtn.disabled).toBe(false)
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()

    // Flush rAF -> next assistive click opens .confirmstep cleanly
    act(() => { while (rafQueue.length > 0) rafQueue.shift()!(16) })
    fireEvent.click(holdBtn)
    expect(screen.getByRole('group', { name: /confirm:/i })).toBeTruthy()
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /cancel/i }))

    // 2. Disabled-button ancestor-retargeted pointerup OUTSIDE 12px fuzz (x=225, 25px past right) -> NOT on button!
    claimResp = deferred<Response>()
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 52, isPrimary: true, clientX: 150, clientY: 120 })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await Promise.resolve() })
    expect(holdBtn.disabled).toBe(true)
    act(() => {
      actrow.dispatchEvent(Object.assign(
        new Event('pointerup', { bubbles: true }),
        { pointerId: 52, isPrimary: true, clientX: 225, clientY: 120 },
      ))
    })
    await act(async () => {
      claimResp.resolve(jsonResponse({ detail: 'Conflict 2.' }, 409))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    // Immediate click opens .confirmstep because release was outside 12px fuzz
    fireEvent.click(holdBtn)
    expect(screen.getByRole('group', { name: /confirm:/i })).toBeTruthy()
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /cancel/i }))

    // 3. Aborted mid-hold via scroll -> user keeps finger down 1000ms (>450ms) -> lifts on button -> trailing click suppressed!
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 53, isPrimary: true, clientX: 150, clientY: 120 })
    act(() => { vi.advanceTimersByTime(300) })
    act(() => { window.dispatchEvent(new Event('scroll')) })
    act(() => { vi.advanceTimersByTime(1000) })
    fireEvent.pointerUp(holdBtn, { pointerId: 53, isPrimary: true, clientX: 150, clientY: 120 })
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()
  })

  it('Class 3: closes open pre-flight .confirmstep immediately when a peer mount starts sending, while keeping the in-flight mount mounted', async () => {
    const slowClaim = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url === `/api/console/emergency-handoffs/${EP_1}/claim`) {
        return slowClaim.promise
      }
      if (url === `/api/console/cards/${CARD_1}/emergency-handoff`) {
        return Promise.resolve(jsonResponse(makeCardHandoff({ card_id: CARD_1, episode: makeEpisode({ episode_id: EP_1, card_id: CARD_1 }) })))
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return Promise.resolve(jsonResponse({ items: [makeEpisode({ episode_id: EP_1, card_id: CARD_1 })], next_cursor: null }))
      }
      throw new Error(`unexpected ${url}`)
    })

    renderPanel({ cardId: CARD_1, defaultOpen: true })
    await waitFor(() => {
      expect(screen.getAllByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') })).toHaveLength(2)
    })

    const [cardReason] = screen.getAllByRole('textbox', { name: new RegExp(`${EP_1}.*why you are claiming`, 'i') })
    fireEvent.change(cardReason, { target: { value: 'Dual-mount peer busy check.' } })

    const [cardHold, listHold] = screen.getAllByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') })

    vi.useFakeTimers()

    // Open pre-flight .confirmstep on Mount 1 (card)
    fireEvent.click(cardHold)
    const cardGroup = screen.getByRole('group', { name: /confirm:/i })
    expect(cardGroup).toBeTruthy()

    // Peer Mount 2 (list) commits via 900ms pointer hold (never blurs Mount 1!) -> shared useInFlight becomes true!
    fireEvent.pointerDown(listHold, { button: 0, pointerId: 58, isPrimary: true })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })

    // Mount 1's open pre-flight .confirmstep MUST close immediately when peer sending becomes true!
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()
    expect(document.activeElement).not.toBe(cardHold)

    await act(async () => {
      slowClaim.resolve(jsonResponse({ detail: 'Peer busy resolved.' }, 409))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    // Now confirm Mount 2 via its own .confirmstep and verify Mount 2's in-flight .confirmstep STAYS mounted
    const slowClaim2 = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url === `/api/console/emergency-handoffs/${EP_1}/claim`) {
        return slowClaim2.promise
      }
      if (url === `/api/console/cards/${CARD_1}/emergency-handoff`) {
        return Promise.resolve(jsonResponse(makeCardHandoff({ card_id: CARD_1, episode: makeEpisode({ episode_id: EP_1, card_id: CARD_1 }) })))
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return Promise.resolve(jsonResponse({ items: [makeEpisode({ episode_id: EP_1, card_id: CARD_1 })], next_cursor: null }))
      }
      throw new Error(`unexpected ${url}`)
    })
    fireEvent.pointerDown(listHold, { button: 0, pointerId: 59, isPrimary: true })
    fireEvent.pointerUp(listHold, { pointerId: 59, isPrimary: true })
    fireEvent.click(listHold)
    const listGroup = screen.getByRole('group', { name: /confirm:/i })
    fireEvent.click(within(listGroup).getByRole('button', { name: /confirm:/i }))
    fireEvent.keyDown(listGroup, { key: 'Escape' })
    fireEvent.blur(listGroup, { relatedTarget: null })
    fireEvent.click(within(listGroup).getByRole('button', { name: /cancel/i }))
    expect(screen.getByRole('group', { name: /confirm:/i })).toBe(listGroup)

    await act(async () => {
      slowClaim2.resolve(jsonResponse({ detail: 'In-flight resolved.' }, 409))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
  })

  it('Class 4: preserves BOTH timed 450ms COMPAT_CLICK_MS and active single-frame rAF suppression across draftKey changes and seatEpoch/remount switches without leaking', async () => {
    let ratifyResp = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url === '/api/console/emergency-handoff/artifacts') {
        return ratifyResp.promise
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return Promise.resolve(jsonResponse({ items: [], next_cursor: null }))
      }
      throw new Error(`unexpected ${url}`)
    })

    const rafCallbacks = new Map<number, FrameRequestCallback>()
    let rafSeq = 0
    vi.spyOn(window, 'requestAnimationFrame').mockImplementation((cb) => {
      const id = ++rafSeq
      rafCallbacks.set(id, cb)
      return id
    })
    vi.spyOn(window, 'cancelAnimationFrame').mockImplementation((id) => {
      rafCallbacks.delete(id)
    })

    function Harness({ seat }: { seat: Seat }) {
      return (
        <SeatMemoryScope>
          <SeatDraftHarness seatHandle={seat.handle}>
            <main className="console">
              <EmergencyHandoff seat={seat} defaultOpen />
            </main>
          </SeatDraftHarness>
        </SeatMemoryScope>
      )
    }

    const { rerender, unmount } = render(<Harness seat={SEAT} />)
    await screen.findByText(/no open emergency handoff episodes/i)

    const fillRatify = (reasonText: string) => {
      fireEvent.change(screen.getByLabelText(/owner handle/i), { target: { value: 'ops-lead' } })
      fireEvent.change(screen.getByLabelText(/contact 1 ref/i), { target: { value: 'oncall-primary' } })
      fireEvent.change(screen.getByLabelText(/contact 1 endpoint/i), { target: { value: '555-0101' } })
      fireEvent.change(screen.getByLabelText(/why you are ratifying this handoff artifact/i), {
        target: { value: reasonText },
      })
    }

    fillRatify('Class 4 draft key & seatEpoch check.')
    vi.useFakeTimers()
    vi.spyOn(window, 'requestAnimationFrame').mockImplementation((cb) => {
      const id = ++rafSeq
      rafCallbacks.set(id, cb)
      return id
    })
    vi.spyOn(window, 'cancelAnimationFrame').mockImplementation((id) => {
      rafCallbacks.delete(id)
    })

    // Part A: Timed 450ms COMPAT_CLICK_MS (aborted touch hold >= 250ms) survives draftKey edit AND seat switch / RatifyArtifactForm remount
    let holdBtn = screen.getByRole('button', { name: /hold to ratify handoff artifact/i }) as HTMLButtonElement
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 61, isPrimary: true, pointerType: 'touch' })
    act(() => { vi.advanceTimersByTime(300) })
    fireEvent.pointerUp(holdBtn, { button: 0, pointerId: 61, isPrimary: true, pointerType: 'touch' })

    // Edit draftKey -> trailing click within 450ms MUST STILL be suppressed
    fireEvent.change(screen.getByLabelText(/why you are ratifying this handoff artifact/i), {
      target: { value: 'Class 4 edited draft.' },
    })
    act(() => { vi.advanceTimersByTime(100) })
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()

    // Arm timed 450ms suppression again, then switch seat (remounts RatifyArtifactForm via key={seatHandle}) within 450ms window
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 610, isPrimary: true, pointerType: 'touch' })
    act(() => { vi.advanceTimersByTime(300) })
    fireEvent.pointerUp(holdBtn, { button: 0, pointerId: 610, isPrimary: true, pointerType: 'touch' })
    rerender(<Harness seat={SEAT_B} />)
    await act(async () => { await Promise.resolve(); await Promise.resolve(); await Promise.resolve() })
    fillRatify('Seat B draft within 450ms.')
    holdBtn = screen.getByRole('button', { name: /hold to ratify handoff artifact/i }) as HTMLButtonElement
    act(() => { vi.advanceTimersByTime(100) })
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()

    // After timed suppression consumed / 450ms expires -> click opens .confirmstep cleanly
    act(() => { vi.advanceTimersByTime(360) })
    fireEvent.click(holdBtn)
    expect(screen.getByRole('group', { name: /confirm:/i })).toBeTruthy()
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /cancel/i }))

    // Part B: Active single-frame rAF suppression (suppressClickUntil === 0) survives draftKey edit AND seat switch remount
    ratifyResp = deferred<Response>()
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 62, isPrimary: true })
    await act(async () => { vi.advanceTimersByTime(HOLD_MS); await Promise.resolve() })
    expect(holdBtn.disabled).toBe(true)

    const actrow = holdBtn.closest('.actrow') as HTMLElement
    act(() => {
      actrow.dispatchEvent(Object.assign(new Event('pointerup', { bubbles: true }), { pointerId: 62, isPrimary: true }))
    })
    expect(rafCallbacks.size).toBe(1)

    await act(async () => {
      ratifyResp.resolve(jsonResponse({ detail: 'Conflict for rAF carry.' }, 409))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    // Edit draftKey BEFORE rAF runs -> single-frame suppression STILL active
    fireEvent.change(screen.getByLabelText(/why you are ratifying this handoff artifact/i), {
      target: { value: 'Seat B edited before rAF.' },
    })
    // Switch seat back to SEAT BEFORE rAF runs -> RatifyArtifactForm remounts and carries single-frame suppression!
    rerender(<Harness seat={SEAT} />)
    await act(async () => { await Promise.resolve(); await Promise.resolve(); await Promise.resolve() })
    fillRatify('Seat A same-frame draft.')
    holdBtn = screen.getByRole('button', { name: /hold to ratify handoff artifact/i }) as HTMLButtonElement
    expect(rafCallbacks.size).toBe(1)

    // Same-frame trailing click MUST be swallowed!
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()
    expect(rafCallbacks.size).toBe(0)

    // Subsequent click opens .confirmstep cleanly
    fireEvent.click(holdBtn)
    expect(screen.getByRole('group', { name: /confirm:/i })).toBeTruthy()

    unmount()
    expect(rafCallbacks.size).toBe(0)
  })

  it('Class 5: rejects <250ms release on rectShifted/pointMoved (>4px) across window pointerup, button pointerup, and touchEnd, and enforces strict multi-touch primary-finger identity', async () => {
    let posts = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.endsWith('/claim')) {
        posts += 1
        return Promise.resolve(jsonResponse({ detail: 'Conflict.' }, 409))
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return Promise.resolve(jsonResponse({ items: [makeEpisode({ episode_id: EP_1 })], next_cursor: null }))
      }
      throw new Error(`unexpected ${url}`)
    })

    renderPanel({ defaultOpen: true })
    const reason = await screen.findByRole('textbox', { name: new RegExp(`${EP_1}.*why you are claiming`, 'i') })
    fireEvent.change(reason, { target: { value: 'Class 5 geometry and multi-touch.' } })
    const holdBtn = screen.getByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') }) as HTMLButtonElement

    let boxTop = 100
    vi.spyOn(holdBtn, 'getBoundingClientRect').mockImplementation(() => ({
      left: 100, top: boxTop, right: 200, bottom: boxTop + 40, width: 100, height: 40, x: 100, y: boxTop, toJSON: () => ({}),
    }))

    vi.useFakeTimers()

    // 1. Clean <250ms stationary tap (<= 4px move) opens .confirmstep
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 71, isPrimary: true, clientX: 150, clientY: 120 })
    act(() => { vi.advanceTimersByTime(50) })
    fireEvent.pointerUp(holdBtn, { pointerId: 71, isPrimary: true, clientX: 153, clientY: 122 })
    fireEvent.click(holdBtn)
    expect(screen.getByRole('group', { name: /confirm:/i })).toBeTruthy()
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /cancel/i }))

    // 2. <250ms button.onPointerUp with pointMoved > 4px -> suppresses click
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 72, isPrimary: true, clientX: 150, clientY: 120 })
    act(() => { vi.advanceTimersByTime(50) })
    fireEvent.pointerUp(holdBtn, { pointerId: 72, isPrimary: true, clientX: 156, clientY: 120 })
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()
    act(() => { vi.advanceTimersByTime(460) })

    // 3. <250ms onWindowPointerUp with rectShifted > 4px -> suppresses click
    boxTop = 100
    fireEvent.pointerDown(holdBtn, { button: 0, pointerId: 73, isPrimary: true, clientX: 150, clientY: 120 })
    act(() => { vi.advanceTimersByTime(50) })
    boxTop = 106
    act(() => {
      window.dispatchEvent(Object.assign(
        new Event('pointerup'),
        { pointerId: 73, isPrimary: true, clientX: 150, clientY: 120 },
      ))
    })
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()
    act(() => { vi.advanceTimersByTime(460) })

    // 4. <250ms button.onTouchEnd with pointMoved > 4px AND rectShifted > 4px -> suppresses click
    boxTop = 100
    fireEvent.touchStart(holdBtn, {
      changedTouches: [{ identifier: 1, clientX: 150, clientY: 120 }],
      touches: [{ identifier: 1, clientX: 150, clientY: 120 }],
    })
    act(() => { vi.advanceTimersByTime(50) })
    boxTop = 107
    fireEvent.touchEnd(holdBtn, {
      changedTouches: [{ identifier: 1, clientX: 156, clientY: 120 }],
      touches: [],
    })
    fireEvent.click(holdBtn)
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()
    act(() => { vi.advanceTimersByTime(460) })

    // 5. Multi-touch A: secondary finger lift/cancel keeps primary hold alive -> commits at HOLD_MS!
    boxTop = 100
    fireEvent.touchStart(holdBtn, {
      changedTouches: [{ identifier: 10, clientX: 150, clientY: 120 }],
      touches: [{ identifier: 10, clientX: 150, clientY: 120 }],
    })
    act(() => { vi.advanceTimersByTime(200) })
    fireEvent.touchStart(holdBtn, {
      changedTouches: [{ identifier: 20, clientX: 170, clientY: 120 }],
      touches: [
        { identifier: 10, clientX: 150, clientY: 120 },
        { identifier: 20, clientX: 170, clientY: 120 },
      ],
    })
    fireEvent.touchEnd(holdBtn, {
      changedTouches: [{ identifier: 20, clientX: 170, clientY: 120 }],
      touches: [{ identifier: 10, clientX: 150, clientY: 120 }],
    })
    fireEvent.touchCancel(holdBtn, {
      changedTouches: [{ identifier: 20, clientX: 170, clientY: 120 }],
      touches: [{ identifier: 10, clientX: 150, clientY: 120 }],
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS - 200)
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(posts).toBe(1)

    // 6. Multi-touch B: primary finger lift ENDS primary hold even when secondary finger remains down!
    fireEvent.touchStart(holdBtn, {
      changedTouches: [{ identifier: 30, clientX: 150, clientY: 120 }],
      touches: [{ identifier: 30, clientX: 150, clientY: 120 }],
    })
    act(() => { vi.advanceTimersByTime(300) })
    fireEvent.touchStart(holdBtn, {
      changedTouches: [{ identifier: 40, clientX: 170, clientY: 120 }],
      touches: [
        { identifier: 30, clientX: 150, clientY: 120 },
        { identifier: 40, clientX: 170, clientY: 120 },
      ],
    })
    // Primary finger (30) lifts while secondary finger (40) stays down in `touches`!
    fireEvent.touchEnd(holdBtn, {
      changedTouches: [{ identifier: 30, clientX: 150, clientY: 120 }],
      touches: [{ identifier: 40, clientX: 170, clientY: 120 }],
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(posts).toBe(1)
  })

  it('Class 6: .confirmstep ignores stray pointerCancel/touchCancel when !stepPointerDownRef and closes on active pointerCancel/touchCancel and contextMenu', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return jsonResponse({ items: [makeEpisode({ episode_id: EP_1 })], next_cursor: null })
      }
      throw new Error(`unexpected ${url}`)
    })

    renderPanel({ defaultOpen: true })
    const reason = await screen.findByRole('textbox', { name: new RegExp(`${EP_1}.*why you are claiming`, 'i') })
    fireEvent.change(reason, { target: { value: 'Class 6 confirmstep cancel & contextmenu.' } })
    const holdBtn = screen.getByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') }) as HTMLButtonElement

    // 1. Stray pointerCancel and stray touchCancel WITHOUT step pointerDown/touchStart MUST be ignored!
    fireEvent.click(holdBtn)
    let step = screen.getByRole('group', { name: /confirm:/i })
    fireEvent.pointerCancel(step, { pointerId: 81, isPrimary: true })
    fireEvent.touchCancel(step, { changedTouches: [{ identifier: 81 }], touches: [] })
    expect(screen.getByRole('group', { name: /confirm:/i })).toBe(step)

    // 2. Active step pointerDown followed by matching pointerCancel closes .confirmstep
    fireEvent.pointerDown(step, { button: 0, pointerId: 82, isPrimary: true })
    fireEvent.pointerCancel(step, { pointerId: 82, isPrimary: true })
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()

    // 3. Active step touchStart followed by matching touchCancel closes .confirmstep
    fireEvent.click(holdBtn)
    step = screen.getByRole('group', { name: /confirm:/i })
    fireEvent.touchStart(step, { changedTouches: [{ identifier: 83 }], touches: [{ identifier: 83 }] })
    fireEvent.touchCancel(step, { changedTouches: [{ identifier: 83 }], touches: [] })
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()

    // 4. .confirmstep onContextMenu clears step-pointer state and calls closeStep(false) (does NOT focus holdBtn)
    fireEvent.click(holdBtn)
    step = screen.getByRole('group', { name: /confirm:/i })
    fireEvent.pointerDown(step, { button: 0, pointerId: 84, isPrimary: true })
    fireEvent.contextMenu(step)
    expect(screen.queryByRole('group', { name: /confirm:/i })).toBeNull()
    expect(document.activeElement).not.toBe(holdBtn)
  })

  it('Class 7: handles symmetric isEnterKey/isSpaceKey (Enter/NumpadEnter/Space/Spacebar/NBSP) with preventDefault on both holdBtn and Confirm', async () => {
    let posts = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url.endsWith('/claim')) {
        posts += 1
        return Promise.resolve(jsonResponse({ detail: `Conflict ${posts}.` }, 409))
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return Promise.resolve(jsonResponse({ items: [makeEpisode({ episode_id: EP_1 })], next_cursor: null }))
      }
      throw new Error(`unexpected ${url}`)
    })

    renderPanel({ defaultOpen: true })
    const reason = await screen.findByRole('textbox', { name: new RegExp(`${EP_1}.*why you are claiming`, 'i') })
    fireEvent.change(reason, { target: { value: 'Class 7 symmetric Enter/Space keys.' } })
    const holdBtn = screen.getByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') }) as HTMLButtonElement

    vi.useFakeTimers()

    // 1. holdBtn: NumpadEnter calls preventDefault and opens .confirmstep
    const numpadOnHold = new KeyboardEvent('keydown', { key: 'Enter', code: 'NumpadEnter', bubbles: true, cancelable: true })
    fireEvent(holdBtn, numpadOnHold)
    expect(numpadOnHold.defaultPrevented).toBe(true)
    const step1 = screen.getByRole('group', { name: /confirm:/i })

    // 2. Confirm button: NumpadEnter, Spacebar, Space, and macOS NBSP (\u00a0) call preventDefault and commit once (repeat & modifiers blocked)
    const confirmVariants: Array<KeyboardEventInit> = [
      { key: 'Enter', code: 'NumpadEnter' },
      { key: 'Spacebar', code: 'Space' },
      { key: 'Space', code: 'Space' },
      { key: '\u00a0', code: 'Space' },
    ]
    let expectedPosts = 0
    for (const [idx, variant] of confirmVariants.entries()) {
      const step = idx === 0
        ? step1
        : (() => {
            fireEvent.keyDown(holdBtn, { key: 'Enter', code: 'NumpadEnter' })
            return screen.getByRole('group', { name: /confirm:/i })
          })()
      const confirmBtn = within(step).getByRole('button', { name: /confirm:/i })

      // Repeat and modifier presses call preventDefault and NEVER commit
      const repeatEv = new KeyboardEvent('keydown', { ...variant, repeat: true, bubbles: true, cancelable: true })
      fireEvent(confirmBtn, repeatEv)
      expect(repeatEv.defaultPrevented).toBe(true)
      const modEv = new KeyboardEvent('keydown', { ...variant, altKey: true, bubbles: true, cancelable: true })
      fireEvent(confirmBtn, modEv)
      expect(modEv.defaultPrevented).toBe(true)
      expect(posts).toBe(expectedPosts)

      // Unmodified non-repeat press calls preventDefault (keydown for all; keyup for Space variants) and commits once
      const downEv = new KeyboardEvent('keydown', { ...variant, bubbles: true, cancelable: true })
      const upEv = new KeyboardEvent('keyup', { ...variant, bubbles: true, cancelable: true })
      fireEvent(confirmBtn, downEv)
      fireEvent(confirmBtn, upEv)
      expect(downEv.defaultPrevented).toBe(true)
      if (variant.code === 'Space') {
        expect(upEv.defaultPrevented).toBe(true)
      }
      expectedPosts += 1
      await act(async () => {
        await Promise.resolve()
        await Promise.resolve()
        await Promise.resolve()
      })
      expect(posts).toBe(expectedPosts)
    }

    // 3. holdBtn: Spacebar and macOS NBSP (\u00a0) call preventDefault on keyDown & keyUp and commit a 900ms hold; Option+NBSP is blocked!
    const optNbsp = new KeyboardEvent('keydown', { key: '\u00a0', altKey: true, bubbles: true, cancelable: true })
    fireEvent(holdBtn, optNbsp)
    expect(optNbsp.defaultPrevented).toBe(true)
    await act(async () => { vi.advanceTimersByTime(HOLD_MS + 50); await Promise.resolve() })
    expect(posts).toBe(expectedPosts)

    for (const spaceVariant of [
      { key: 'Spacebar', code: 'Space' },
      { key: '\u00a0', code: 'Space' },
    ]) {
      const downEv = new KeyboardEvent('keydown', { ...spaceVariant, bubbles: true, cancelable: true })
      fireEvent(holdBtn, downEv)
      expect(downEv.defaultPrevented).toBe(true)
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await Promise.resolve()
        await Promise.resolve()
        await Promise.resolve()
      })
      expectedPosts += 1
      expect(posts).toBe(expectedPosts)
      const upEv = new KeyboardEvent('keyup', { ...spaceVariant, bubbles: true, cancelable: true })
      fireEvent(holdBtn, upEv)
      expect(upEv.defaultPrevented).toBe(true)
    }
  })
})

describe('EmergencyHandoff — Pre-Attack cures (P1-1 safeId, P1-2 useId, P2-3 stale pagination lock, P2-4 Refresh focus)', () => {
  it('P1-1: rejects dot-segment (".." / ".") and whitespace ("ep 1") IDs in response validators and CardHandoffSection', async () => {
    const fetchedUrls: string[] = []
    let listPayload: unknown = {
      items: [makeEpisode({ episode_id: '..', card_id: CARD_1 })],
      next_cursor: null,
    }
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      fetchedUrls.push(url)
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return jsonResponse(listPayload)
      }
      throw new Error(`unexpected ${url}`)
    })

    // 1. Dot-segment episode_id ".." is rejected as an incomplete record
    const view1 = renderPanel({ defaultOpen: true })
    await waitFor(() => {
      expect(view1.container.querySelector('.escrefused')?.textContent).toMatch(/incomplete record/i)
    })
    view1.unmount()

    // 2. Whitespace episode_id "ep 1" is rejected as an incomplete record
    listPayload = {
      items: [makeEpisode({ episode_id: 'ep 1', card_id: CARD_1 })],
      next_cursor: null,
    }
    const view2 = renderPanel({ defaultOpen: true })
    await waitFor(() => {
      expect(view2.container.querySelector('.escrefused')?.textContent).toMatch(/incomplete record/i)
    })
    view2.unmount()

    // 3. Dot-segment cardId ".." in CardHandoffSection refuses locally without issuing a GET
    fetchedUrls.length = 0
    listPayload = { items: [], next_cursor: null }
    renderPanel({ cardId: '..', defaultOpen: true })
    await screen.findByText(/no open emergency handoff episodes/i)
    const cardSection = screen.getByRole('heading', { name: /this card/i }).closest('div.card') as HTMLElement
    expect(cardSection.querySelector('.escrefused')?.textContent).toMatch(/invalid card id/i)
    expect(fetchedUrls.some((u) => u.includes('/api/console/cards/'))).toBe(false)
  })

  it('P1-2: dual EmergencyHandoff mounts emit strictly unique DOM IDs with valid scoped aria-labelledby/aria-describedby', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return jsonResponse({ items: [makeEpisode({ episode_id: EP_1, card_id: CARD_1 })], next_cursor: null })
      }
      throw new Error(`unexpected ${url}`)
    })

    const { container } = render(
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={SEAT.handle}>
          <main className="console">
            <EmergencyHandoff seat={SEAT} defaultOpen />
            <EmergencyHandoff seat={SEAT} defaultOpen />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>,
    )

    await waitFor(() => {
      expect(screen.getAllByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') })).toHaveLength(2)
    })

    const ids = [...container.querySelectorAll('[id]')].map((el) => el.id)
    expect(ids.length).toBeGreaterThan(0)
    expect(new Set(ids).size).toBe(ids.length)
  })

  it('P2-3: stale paginated fetchListPage settlement never unlocks a live newer page-2 request', async () => {
    const stalePage2 = deferred<Response>()
    const livePage2 = deferred<Response>()
    let page2Calls = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      if (url.includes('cursor=')) {
        page2Calls += 1
        if (page2Calls === 1) return stalePage2.promise
        if (page2Calls === 2) return livePage2.promise
        return Promise.resolve(jsonResponse({ items: [], next_cursor: null }))
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return Promise.resolve(jsonResponse({
          items: [makeEpisode({ episode_id: EP_1, card_id: CARD_1 })],
          next_cursor: CURSOR_1,
        }))
      }
      throw new Error(`unexpected ${url}`)
    })

    renderPanel({ defaultOpen: true })
    await screen.findByText(EP_1)

    // 1. Start page 2 (stalePage2), then switch scope to 'all' (supersedes stalePage2)
    fireEvent.click(screen.getByRole('button', { name: /load next page/i }))
    expect(page2Calls).toBe(1)
    fireEvent.click(screen.getByRole('button', { name: /^all handoffs$/i }))
    await screen.findByRole('button', { name: /load next page/i })

    // 2. Start live page 2 on 'all' scope; stale page 2 settles before React commits disabled={true}
    const loadBtn = screen.getByRole('button', { name: /load next page/i }) as HTMLButtonElement
    await act(async () => {
      loadBtn.dispatchEvent(new MouseEvent('click', { bubbles: true }))
      expect(page2Calls).toBe(2)

      // 3. Stale page 2 settles while live page 2 is still in flight -> MUST NOT clear loadingMoreRef!
      stalePage2.resolve(jsonResponse({ items: [makeEpisode({ episode_id: EP_2 })], next_cursor: null }))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()

      // Same-tick second click before disabled={true} commits must STILL be blocked by loadingMoreRef
      loadBtn.dispatchEvent(new MouseEvent('click', { bubbles: true }))
    })
    expect(page2Calls).toBe(2)

    await act(async () => {
      livePage2.resolve(jsonResponse({ items: [makeEpisode({ episode_id: EP_2 })], next_cursor: null }))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(await screen.findByText(EP_2)).toBeTruthy()
  })

  it('keeps the focus of a Refresh pressed at the commit that shows a failed read, and hands it to the list heading', async () => {
    const secondRead = deferred<Response>()
    const fetchSpy = vi.spyOn(globalThis, 'fetch')
      .mockResolvedValueOnce(new Response('backend down', { status: 500 }))
      .mockReturnValueOnce(secondRead.promise)

    // The Profiler reports inside the commit, before its passive effects.
    let pressed = false
    function pressAtCommit() {
      const button = screen.queryByRole<HTMLButtonElement>('button', { name: /^refresh$/i })
      if (pressed || !button || button.disabled) return
      pressed = true
      button.focus()
      button.click()
    }
    await act(async () => {
      render(
        <Profiler id="handoff" onRender={pressAtCommit}>
          <EmergencyHandoff seat={SEAT} cardId={null} defaultOpen />
        </Profiler>,
      )
    })
    expect(pressed).toBe(true)
    expect(fetchSpy).toHaveBeenCalledTimes(2)

    await act(async () => {
      secondRead.resolve(jsonResponse({ items: [makeEpisode({ episode_id: EP_1 })], next_cursor: null }))
    })
    expect(screen.getByText(EP_1)).toBeTruthy()
    expect(document.activeElement).toBe(screen.getByRole('heading', { name: 'Campus handoffs' }))
  })

  it('P2-4: operational Campus handoffs Refresh transitioning to 500 hands focus cleanly to the error Refresh button', async () => {
    let listCalls = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      if (url.startsWith('/api/console/emergency-handoffs')) {
        listCalls += 1
        if (listCalls === 1) {
          return jsonResponse({ items: [makeEpisode({ episode_id: EP_1 })], next_cursor: null })
        }
        return new Response('backend down', { status: 500 })
      }
      throw new Error(`unexpected ${url}`)
    })

    renderPanel({ defaultOpen: true })
    await screen.findByText(EP_1)

    const refreshBtn = screen.getByRole('button', { name: /refresh campus handoffs/i })
    refreshBtn.focus()
    expect(document.activeElement).toBe(refreshBtn)
    fireEvent.click(refreshBtn)

    await waitFor(() => {
      const errRefresh = screen.getByRole('button', { name: /^refresh$/i })
      expect(screen.getByText(/could not be read/i)).toBeTruthy()
      expect(document.activeElement).toBe(errRefresh)
    })
  })
})

describe('EmergencyHandoff — PR 3855 R1 Attack cures (markArtifactActed on stale revoke, cross-mount/collapsed stale refusal, <summary> WCAG 2.5.8 target size, distinct Refresh names)', () => {
  it('R1-1: cross-mount 409 artifact_already_revoked calls markArtifactActed so Mount 2 re-reads artifact, unmounts RevokeArtifactForm, and surfaces refusal', async () => {
    const revokePost = deferred<Response>()
    let artifactRevoked = false
    let artifactGets = 0

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url === `/api/console/emergency-handoff/artifacts/${ART_1}/revoke`) {
        return revokePost.promise
      }
      if (url === `/api/console/emergency-handoff/artifacts/${ART_1}`) {
        artifactGets += 1
        return Promise.resolve(jsonResponse(makeArtifact({
          artifact_id: ART_1,
          effective_status: artifactRevoked ? 'revoked' : 'valid',
          revocation: artifactRevoked
            ? { by: 'ops-backup', reason: 'Revoked elsewhere.', at: '2026-12-20T20:00:00.000Z', replacement_artifact_id: null }
            : null,
        })))
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return Promise.resolve(jsonResponse({ items: [], next_cursor: null }))
      }
      throw new Error(`unexpected ${url}`)
    })

    function DualHarness({ showFirst }: { showFirst: boolean }) {
      return (
        <SeatDraftHarness seatHandle={SEAT.handle}>
          <main className="console">
            {showFirst && (
              <div data-testid="r1-m1">
                <EmergencyHandoff seat={SEAT} defaultOpen />
              </div>
            )}
            <div data-testid="r1-m2">
              <EmergencyHandoff seat={SEAT} defaultOpen />
            </div>
          </main>
        </SeatDraftHarness>
      )
    }

    const view = render(
      <SeatMemoryScope>
        <DualHarness showFirst />
      </SeatMemoryScope>,
    )
    const m1 = screen.getByTestId('r1-m1')
    const m2 = screen.getByTestId('r1-m2')
    await within(m1).findByText(/no open emergency handoff episodes/i)
    await within(m2).findByText(/no open emergency handoff episodes/i)

    fireEvent.change(within(m1).getByLabelText(/artifact id \(uuid\)/i), { target: { value: ART_1 } })
    fireEvent.click(within(m1).getByRole('button', { name: /^inspect artifact$/i }))
    fireEvent.change(within(m2).getByLabelText(/artifact id \(uuid\)/i), { target: { value: ART_1 } })
    fireEvent.click(within(m2).getByRole('button', { name: /^inspect artifact$/i }))

    const reason1 = await within(m1).findByLabelText(/why you are revoking this artifact/i)
    await within(m2).findByLabelText(/why you are revoking this artifact/i)
    expect(artifactGets).toBe(2)

    // Mount 1 initiates revoke, unmounts mid-flight, then settles 409 artifact_already_revoked
    fireEvent.change(reason1, { target: { value: 'Cross-mount 409 revoke test.' } })
    fireEvent.keyDown(within(m1).getByRole('button', { name: /hold to revoke artifact/i }), { key: 'Enter' })
    fireEvent.click(within(m1).getByRole('button', { name: /confirm: revoke artifact/i }))

    view.rerender(
      <SeatMemoryScope>
        <DualHarness showFirst={false} />
      </SeatMemoryScope>,
    )

    artifactRevoked = true
    await act(async () => {
      revokePost.resolve(jsonResponse({
        detail: { code: 'artifact_already_revoked', message: 'Artifact was already revoked by ops-backup.' },
      }, 409))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    // Mount 2 MUST re-read GET /artifacts/{ART_1}, unmount RevokeArtifactForm, AND surface the 409 refusal visibly!
    await waitFor(() => expect(artifactGets).toBeGreaterThanOrEqual(3))
    expect(await within(m2).findByText('Revoked elsewhere.')).toBeTruthy()
    expect(within(m2).queryByRole('button', { name: /hold to revoke artifact/i })).toBeNull()
    expect(await within(m2).findByText('Artifact was already revoked by ops-backup.')).toBeTruthy()
  })

  it('R1-2: collapsed 409 claim (invalid_transition removing episode) and collapsed 409 revoke survive re-expand visibly', async () => {
    const claimPost = deferred<Response>()
    let epGone = false

    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      if (init?.method === 'POST' && url === `/api/console/emergency-handoffs/${EP_1}/claim`) {
        return claimPost.promise
      }
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return Promise.resolve(jsonResponse({
          items: epGone ? [] : [makeEpisode({ episode_id: EP_1, card_id: CARD_1 })],
          next_cursor: null,
        }))
      }
      throw new Error(`unexpected ${url}`)
    })

    const { container } = renderPanel({ defaultOpen: true })
    const reason = await screen.findByRole('textbox', { name: new RegExp(`${EP_1}.*why you are claiming`, 'i') })
    fireEvent.change(reason, { target: { value: 'Collapsed 409 test.' } })
    fireEvent.keyDown(screen.getByRole('button', { name: new RegExp(`${EP_1}.*hold to claim`, 'i') }), { key: 'Enter' })
    fireEvent.click(within(screen.getByRole('group', { name: /confirm:/i })).getByRole('button', { name: /confirm:/i }))

    // Collapse disclosure while claim is in flight
    const summary = container.querySelector('details.card.esccard > summary') as HTMLElement
    fireEvent.click(summary)
    expect(screen.queryByRole('heading', { name: /campus handoffs/i })).toBeNull()

    // Claim settles 409 invalid_transition while collapsed and EP_1 is no longer in open list
    epGone = true
    await act(async () => {
      claimPost.resolve(jsonResponse({
        detail: { code: 'invalid_transition', message: 'Episode closed before claim could apply.' },
      }, 409))
      await Promise.resolve()
      await Promise.resolve()
      await Promise.resolve()
    })

    // Re-expand -> refusal MUST still be surfaced visibly in top status!
    fireEvent.click(summary)
    expect(await screen.findByText(/no open emergency handoff episodes/i)).toBeTruthy()
    expect(await screen.findByText('Episode closed before claim could apply.')).toBeTruthy()
  })

  it('R1-3: disclosure <summary> omits escwhat (WCAG 2.2 AA SC 2.5.8 target size >= 24px) and card-level Refresh buttons have distinct accessible labels', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {
      const url = String(input)
      if (url.startsWith('/api/console/emergency-handoffs')) {
        return jsonResponse({ items: [], next_cursor: null })
      }
      if (url === `/api/console/cards/${CARD_1}/emergency-handoff`) {
        return jsonResponse(makeCardHandoff({ card_id: CARD_1, episode: null }))
      }
      if (url === `/api/console/emergency-handoff/artifacts/${ART_1}`) {
        return jsonResponse(makeArtifact({ artifact_id: ART_1 }))
      }
      throw new Error(`unexpected ${url}`)
    })

    const { container } = renderPanel({ cardId: CARD_1, defaultOpen: true })
    await screen.findByText(/no open emergency handoff episodes/i)

    // Summary omits 11px .escwhat class, inheriting .console 16px / 1.6 = 25.6px (>= 24px SC 2.5.8)
    const summary = container.querySelector('details.card.esccard > summary') as HTMLElement
    expect(summary).toBeTruthy()
    expect(summary.classList.contains('escwhat')).toBe(false)

    // Inspect an artifact so all 3 card-level Refresh buttons are mounted simultaneously
    fireEvent.change(screen.getByLabelText(/artifact id \(uuid\)/i), { target: { value: ART_1 } })
    fireEvent.click(screen.getByRole('button', { name: /^inspect artifact$/i }))
    expect(await screen.findByText(/oncall-primary · 555-0101/)).toBeTruthy()

    // All 3 card-level Refresh buttons have distinct accessible names
    expect(screen.getByRole('button', { name: /^refresh card handoff$/i })).toBeTruthy()
    expect(screen.getByRole('button', { name: /^refresh campus handoffs$/i })).toBeTruthy()
    expect(screen.getByRole('button', { name: /^refresh artifact$/i })).toBeTruthy()
  })

  it('R1 P1-2: prior 2xx statusMessage never masks a newer stale 409 refusal and renders in a separate .escrefused slot', async () => {
    const ep1 = makeEpisode({ episode_id: EP_1, card_id: CARD_1 })
    const ep2 = makeEpisode({ episode_id: EP_2, card_id: CARD_1 })
    let listGets = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      const method = init?.method || 'GET'
      if (method === 'GET' && url.startsWith('/api/console/emergency-handoffs')) {
        listGets += 1
        if (listGets === 1) return jsonResponse({ items: [ep1, ep2], next_cursor: null })
        if (listGets === 2) return jsonResponse({ items: [ep2], next_cursor: null })
        return jsonResponse({ items: [], next_cursor: null })
      }
      if (method === 'POST' && url.endsWith(`/${EP_1}/claim`)) {
        return jsonResponse({ episode: { ...ep1, phase: 'claimed', owner_handle: SEAT.handle } }, 200)
      }
      if (method === 'POST' && url.endsWith(`/${EP_2}/claim`)) {
        return jsonResponse({ detail: 'Episode 2 already claimed by colleague.' }, 409)
      }
      throw new Error(`unexpected ${method} ${url}`)
    })

    const { container } = renderPanel({ defaultOpen: true })
    await screen.findByText(EP_1)

    // Claim EP_1 -> 200 OK statusMessage
    const ep1Row = screen.getByText(EP_1).closest('article') as HTMLElement
    expect(ep1Row).toBeTruthy()
    fireEvent.change(within(ep1Row).getByRole('textbox'), { target: { value: 'Taking episode 1.' } })
    fireEvent.keyDown(within(ep1Row).getByRole('button', { name: /hold to claim/i }), { key: 'Enter' })
    fireEvent.click(within(ep1Row).getByRole('button', { name: /confirm: claim/i }))
    await waitFor(() => expect(container.textContent).toContain(`Claimed emergency handoff episode ${EP_1}.`))

    // Now EP_2 returns 409 and disappears from refreshed list -> must appear in its OWN .escrefused slot, unmasked by statusMessage!
    const ep2Row = screen.getByText(EP_2).closest('article') as HTMLElement
    expect(ep2Row).toBeTruthy()
    fireEvent.change(within(ep2Row).getByRole('textbox'), { target: { value: 'Taking episode 2.' } })
    fireEvent.keyDown(within(ep2Row).getByRole('button', { name: /hold to claim/i }), { key: 'Enter' })
    fireEvent.click(within(ep2Row).getByRole('button', { name: /confirm: claim/i }))

    await waitFor(() => expect(screen.queryByText(EP_2)).toBeNull())
    const staleEl = container.querySelector('details.card.esccard > div > p.escrefused[role="status"]') as HTMLElement
    expect(staleEl).toBeTruthy()
    expect(staleEl.textContent).toContain('Episode 2 already claimed by colleague.')
  })

  it('R1 P1-3: stale 409 refusal is scoped by cardId and artifactId (zero cross-card/cross-artifact leak) and clears on Refresh/scope switch/collapse once presented', async () => {
    const epCard1 = makeEpisode({ episode_id: EP_1, card_id: CARD_1 })
    let card1Gets = 0
    let art1Gets = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      const method = init?.method || 'GET'
      if (method === 'GET' && url.startsWith('/api/console/emergency-handoffs')) {
        return jsonResponse({ items: [], next_cursor: null })
      }
      if (method === 'GET' && url === `/api/console/cards/${CARD_1}/emergency-handoff`) {
        card1Gets += 1
        return jsonResponse(makeCardHandoff({
          card_id: CARD_1,
          episode: card1Gets === 1 ? epCard1 : null,
        }))
      }
      if (method === 'GET' && url === `/api/console/cards/${CARD_2}/emergency-handoff`) {
        return jsonResponse(makeCardHandoff({ card_id: CARD_2, episode: null }))
      }
      if (method === 'POST' && url.endsWith(`/${EP_1}/claim`)) {
        return jsonResponse({ detail: 'Card 1 episode closed before claim.' }, 409)
      }
      if (method === 'GET' && url === `/api/console/emergency-handoff/artifacts/${ART_1}`) {
        art1Gets += 1
        return jsonResponse(makeArtifact({
          artifact_id: ART_1,
          revocation: art1Gets === 1 ? null : { by: 'ops-patel', reason: 'Superseded', at: '2026-12-20T18:05:00Z', replacement_artifact_id: null },
        }))
      }
      if (method === 'GET' && url === `/api/console/emergency-handoff/artifacts/${ART_2}`) {
        return jsonResponse(makeArtifact({ artifact_id: ART_2 }))
      }
      if (method === 'POST' && url.endsWith(`/artifacts/${ART_1}/revoke`)) {
        return jsonResponse({ detail: 'Artifact 1 already revoked.' }, 409)
      }
      throw new Error(`unexpected ${method} ${url}`)
    })

    const CardHost = ({ cardId }: { cardId: string }) => (
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={SEAT.handle}>
          <main className="console">
            <EmergencyHandoff seat={SEAT} cardId={cardId} defaultOpen />
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>
    )
    const view = render(<CardHost cardId={CARD_1} />)
    await screen.findByText(EP_1)

    // (a) Trigger 409 on Card 1 claim -> presented on Card 1, then switch to Card 2 -> zero leak!
    const cardRow = screen.getByText(EP_1).closest('article') as HTMLElement
    expect(cardRow).toBeTruthy()
    fireEvent.change(within(cardRow).getByRole('textbox'), { target: { value: 'Claim card 1.' } })
    fireEvent.keyDown(within(cardRow).getByRole('button', { name: /hold to claim/i }), { key: 'Enter' })
    fireEvent.click(within(cardRow).getByRole('button', { name: /confirm: claim/i }))
    await waitFor(() => expect(view.container.textContent).toContain('Card 1 episode closed before claim.'))

    view.rerender(<CardHost cardId={CARD_2} />)
    await waitFor(() => expect(view.container.textContent).toContain('No emergency handoff episode on this card.'))
    expect(view.container.textContent).not.toContain('Card 1 episode closed before claim.')

    // (b) Trigger 409 on Artifact 1 revoke -> presented on Artifact 1, then inspect Artifact 2 -> zero leak!
    fireEvent.change(screen.getByLabelText(/artifact id \(uuid\)/i), { target: { value: ART_1 } })
    fireEvent.click(screen.getByRole('button', { name: /^inspect artifact$/i }))
    const revokeInput = await screen.findByLabelText(/why you are revoking/i)
    fireEvent.change(revokeInput, { target: { value: 'Revoking artifact 1.' } })
    fireEvent.keyDown(screen.getByRole('button', { name: /hold to revoke/i }), { key: 'Enter' })
    fireEvent.click(screen.getByRole('button', { name: /confirm: revoke/i }))
    await waitFor(() => expect(view.container.textContent).toContain('Artifact 1 already revoked.'))

    fireEvent.change(screen.getByLabelText(/artifact id \(uuid\)/i), { target: { value: ART_2 } })
    fireEvent.click(screen.getByRole('button', { name: /^inspect artifact$/i }))
    await waitFor(() => expect(view.container.textContent).toContain(ART_2))
    expect(view.container.textContent).not.toContain('Artifact 1 already revoked.')

    // (c) Re-verify Refresh clears presented refusal on Card 1
    view.rerender(<CardHost cardId={CARD_1} />)
    await waitFor(() => expect(view.container.textContent).not.toContain('Card 1 episode closed before claim.'))
  })

  it('R3 P1: sequential cross-mount artifact revoke 409 surfaces on fresh Mount #2 with empty inspectInput, does not leak onto ART_2, and clears cleanly before Mount #3', async () => {
    const revokeDeferred = deferred<Response>()
    let art1Gets = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      const method = init?.method || 'GET'
      if (method === 'GET' && url.startsWith('/api/console/emergency-handoffs')) {
        return jsonResponse({ items: [], next_cursor: null })
      }
      if (method === 'GET' && url === `/api/console/emergency-handoff/artifacts/${ART_1}`) {
        art1Gets += 1
        return jsonResponse(makeArtifact({
          artifact_id: ART_1,
          revocation: art1Gets === 1 ? null : { by: 'ops-patel', reason: 'Already revoked', at: '2026-12-20T18:05:00Z', replacement_artifact_id: null },
        }))
      }
      if (method === 'GET' && url === `/api/console/emergency-handoff/artifacts/${ART_2}`) {
        return jsonResponse(makeArtifact({ artifact_id: ART_2 }))
      }
      if (method === 'POST' && url.endsWith(`/artifacts/${ART_1}/revoke`)) {
        return revokeDeferred.promise
      }
      throw new Error(`unexpected ${method} ${url}`)
    })

    const RouteHost = ({ mounted }: { mounted: boolean }) => (
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={SEAT.handle}>
          <main className="console">
            {mounted ? <EmergencyHandoff seat={SEAT} cardId={null} defaultOpen /> : <p>away</p>}
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>
    )

    // Mount #1: inspect ART_1, submit RevokeArtifactForm, unmount while POST is in flight
    const view = render(<RouteHost mounted />)
    await screen.findByText(/no open emergency handoff episodes/i)
    fireEvent.change(screen.getByLabelText(/artifact id \(uuid\)/i), { target: { value: ART_1 } })
    fireEvent.click(screen.getByRole('button', { name: /^inspect artifact$/i }))
    const revokeInput = await screen.findByLabelText(/why you are revoking/i)
    fireEvent.change(revokeInput, { target: { value: 'Revoking ART_1 before route away.' } })
    fireEvent.keyDown(screen.getByRole('button', { name: /hold to revoke/i }), { key: 'Enter' })
    fireEvent.click(screen.getByRole('button', { name: /confirm: revoke/i }))

    view.rerender(<RouteHost mounted={false} />)
    await act(async () => {
      revokeDeferred.resolve(jsonResponse({ detail: 'Artifact 1 was already revoked elsewhere.' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })

    // Fresh Mount #2: empty inspectInput ('') and idle inspectState -> MUST visibly display ART_1 refusal in dedicated .escrefused slot!
    view.rerender(<RouteHost mounted />)
    await screen.findByText(/no open emergency handoff episodes/i)
    const staleEl = view.container.querySelector('details.card.esccard > div > p.escrefused[role="status"]') as HTMLElement
    expect(staleEl).toBeTruthy()
    expect(staleEl.textContent).toContain('Artifact 1 was already revoked elsewhere.')

    // Transitioning away from '' to ART_2 MUST NOT leak ART_1 refusal and clears presented artifact: entries
    fireEvent.change(screen.getByLabelText(/artifact id \(uuid\)/i), { target: { value: ART_2 } })
    fireEvent.click(screen.getByRole('button', { name: /^inspect artifact$/i }))
    await waitFor(() => expect(view.container.textContent).toContain(ART_2))
    expect(view.container.textContent).not.toContain('Artifact 1 was already revoked elsewhere.')

    // Unmount and Mount #3: must NOT replay the already-presented ART_1 refusal
    view.rerender(<RouteHost mounted={false} />)
    view.rerender(<RouteHost mounted />)
    await screen.findByText(/no open emergency handoff episodes/i)
    expect(view.container.textContent).not.toContain('Artifact 1 was already revoked elsewhere.')
  })

  it('R3 P1: sequential cross-mount artifact revoke 409 clears on collapse and unmount so Mount #3 does not replay', async () => {
    const revokeDeferred = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      const method = init?.method || 'GET'
      if (method === 'GET' && url.startsWith('/api/console/emergency-handoffs')) {
        return jsonResponse({ items: [], next_cursor: null })
      }
      if (method === 'GET' && url === `/api/console/emergency-handoff/artifacts/${ART_1}`) {
        return jsonResponse(makeArtifact({ artifact_id: ART_1 }))
      }
      if (method === 'POST' && url.endsWith(`/artifacts/${ART_1}/revoke`)) {
        return revokeDeferred.promise
      }
      throw new Error(`unexpected ${method} ${url}`)
    })

    const RouteHost = ({ mounted }: { mounted: boolean }) => (
      <SeatMemoryScope>
        <SeatDraftHarness seatHandle={SEAT.handle}>
          <main className="console">
            {mounted ? <EmergencyHandoff seat={SEAT} cardId={null} defaultOpen /> : <p>away</p>}
          </main>
        </SeatDraftHarness>
      </SeatMemoryScope>
    )

    const view = render(<RouteHost mounted />)
    await screen.findByText(/no open emergency handoff episodes/i)
    fireEvent.change(screen.getByLabelText(/artifact id \(uuid\)/i), { target: { value: ART_1 } })
    fireEvent.click(screen.getByRole('button', { name: /^inspect artifact$/i }))
    fireEvent.change(await screen.findByLabelText(/why you are revoking/i), { target: { value: 'Revoking ART_1.' } })
    fireEvent.keyDown(screen.getByRole('button', { name: /hold to revoke/i }), { key: 'Enter' })
    fireEvent.click(screen.getByRole('button', { name: /confirm: revoke/i }))

    view.rerender(<RouteHost mounted={false} />)
    await act(async () => {
      revokeDeferred.resolve(jsonResponse({ detail: 'Artifact 1 revoked during navigation.' }, 404))
      await Promise.resolve()
      await Promise.resolve()
    })

    // Mount #2 shows refusal with empty inspectInput, then collapsing clears it
    view.rerender(<RouteHost mounted />)
    await screen.findByText(/no open emergency handoff episodes/i)
    expect(view.container.querySelector('details.card.esccard > div > p.escrefused[role="status"]')?.textContent)
      .toContain('Artifact 1 revoked during navigation.')

    fireEvent.click(view.container.querySelector('details.card.esccard > summary') as HTMLElement)
    view.rerender(<RouteHost mounted={false} />)
    view.rerender(<RouteHost mounted />)
    await screen.findByText(/no open emergency handoff episodes/i)
    expect(view.container.textContent).not.toContain('Artifact 1 revoked during navigation.')
  })
})
