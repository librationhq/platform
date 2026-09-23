// PILOT ARC · SAFETY FORK #2 — THE LAST INCH SURFACE, CHECKED.
//
// **NOT GATED, for the reason `CaseRoom.test.tsx`/`Ledger.test.tsx` state**:
// `web/` sits outside every gate; the layer that IS gated over these files is
// `packages/spine/tests/test_console_design.py` (colour literals, a third
// font, a size that is not a rung, an inline style). The properties here are
// the ones the python witnesses cannot see — that an unreached HIGH-NEED
// person lands LOUDLY (amber, not alarm), that an ordinary one does not, that
// the person is NAMED, that an empty queue is the calm best-state and a FAILED
// read is an amber admission (never the calm), and that nothing here ever
// takes the alarm register.
import { act, fireEvent, render, waitFor } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Escalations, ResolveAct } from './Escalations'
import type { Escalation, OpenEscalations, Seat } from './Escalations'

const N1 = 'aaaaaaaa-0000-4000-8000-000000000001'
const TASK = 'bbbbbbbb-0000-4000-8000-000000000001'
const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera', operator_id: '00000000-0000-4000-8000-000000000091', tenant_id: '00000000-0000-4000-8000-000000000092', seat: 'Fictional campus · Dean Rivera' }
const COMMITMENT = 'a'.repeat(64)

function resolved(over: Record<string, unknown> = {}) {
  return { task_id: TASK, notice_id: N1, member_ref: 'esc-to-close', reason: 'unreached_timeout', high_need: false, resolved_by: SEAT.handle, resolved_at: '2026-09-14T01:00:00.000Z', ...over }
}

function esc(over: Partial<Escalation> = {}): Escalation {
  return {
    task_id: TASK,
    member_ref: 'esc-plain',
    notice_id: N1,
    reason: 'unreached_timeout',
    high_need: false,
    opened_at: '2026-08-11T14:31:00.000Z',
    notice_owner_ref: 'ops-lead',
    notice_urgency: 'urgent',
    notice_harm_correction: false,
    notice_state: 'notice_active',
    ...over,
  }
}

async function withEscalations(body: unknown, status = 200) {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(
    new Response(JSON.stringify(body), {
      status,
      headers: { 'Content-Type': 'application/json' },
    }),
  )
  return render(
    <main className="console">
      <Escalations />
    </main>,
  )
}

/** The wire for the ACT (R4a), dispatching on URL so the POST is a real,
 *  separately-asserted call rather than an echo of the read — the `CaseRoom.
 *  test.tsx` `mockWire` pattern, and a FRESH `Response` per call because the
 *  surface re-READS after a close and a body may only be consumed once.
 *  Returns the call log. */
function mockWire(body: unknown, resolveWith: [unknown, number] = [resolved(), 200], readAfter?: [unknown, number]) {
  let reads = 0
  const calls: Array<{ url: string; init?: RequestInit }> = []
  const json = (b: unknown, s: number) =>
    new Response(JSON.stringify(b), {
      status: s, headers: { 'Content-Type': 'application/json' },
    })
  vi.spyOn(globalThis, 'fetch').mockImplementation(((url: string,
                                                     init?: RequestInit) => {
    calls.push({ url: String(url), init })
    if (!init?.method) {
      reads += 1
      if (reads > 1 && readAfter) return Promise.resolve(json(readAfter[0], readAfter[1]))
    }
    return Promise.resolve(
      String(url).endsWith('/resolve-review')
        ? json({ task: esc({ member_ref: 'esc-to-close' }), actor: SEAT, reason: JSON.parse(String(init?.body)).reason, commitment: COMMITMENT }, 200)
        : String(url).endsWith('/resolve')
        ? json(resolveWith[0], resolveWith[1])
        : json(body, 200))
  }) as typeof fetch)
  return calls
}

async function withAct(seat: Seat | null = SEAT,
                       resolveWith: [unknown, number] = [resolved(), 200], readAfter?: [unknown, number]) {
  const calls = mockWire(
    { escalations: [esc({ member_ref: 'esc-to-close' })] } as OpenEscalations,
    resolveWith, readAfter)
  const view = render(
    <main className="console"><Escalations seat={seat} /></main>,
  )
  await waitFor(() =>
    expect(view.container.querySelector('.esccard')).toBeTruthy())
  return { ...view, calls }
}

const posts = (calls: Array<{ url: string; init?: RequestInit }>) =>
  calls.filter((c) => c.url.endsWith('/resolve'))


export { withAct, posts, esc, SEAT, TASK, N1, COMMITMENT }
