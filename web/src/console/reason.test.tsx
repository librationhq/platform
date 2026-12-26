// THE CONSOLE'S HALF OF ONE LAW, CHECKED: a reason must contain a character
// a human can see, and the SIGN button must not arm without one.
//
// **THE DEFECT THIS PINS.** Every acting panel gated on
// `reason.trim().length > 0`, and `String.prototype.trim` removes the
// ECMAScript *WhiteSpace* production — which does not include U+200B or
// U+200D. So the button armed on a reason that renders as nothing, the
// operator signed, and the server (before its own cure) sealed it into a
// table that forbids repair. `packages/spine/reasons.py` carries the driven
// server-side table, including the freeze route answering **200**.
//
// The python witness `test_reason_visible.py` pins the STRUCTURE (no panel
// may grow its own `reason.trim()` back, every acting panel imports the
// shared gate). This file pins the BEHAVIOUR — the predicate itself, and one
// real panel's button driven through a real DOM.
import { fireEvent, render, waitFor } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Escalations } from './Escalations'
import type { Escalation, OpenEscalations, Seat } from './Escalations'

const SEAT: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }

/** Every one of these renders as NOTHING. The first three defeated
 *  `trim()`; the rest were already refused and are kept so the cure is
 *  proven not to have lost ground. */
const INVISIBLE: Record<string, string> = {
  'zero-width space U+200B': '​',
  'zero-width joiner U+200D': '‍',
  'byte-order mark U+FEFF': '﻿',
  'ideographic space U+3000': '　',
  'two ASCII spaces': '  ',
  'mixed invisibles': '﻿​‍　',
  empty: '',
}

const REAL = 'called them at the front desk'
const VISIBLE_PLUS_INVISIBLE = 'called them at the front desk​'

afterEach(() => { vi.restoreAllMocks() })

function esc(): Escalation {
  return {
    task_id: 'bbbbbbbb-0000-4000-8000-000000000001',
    notice_id: 'aaaaaaaa-0000-4000-8000-000000000001',
    member_ref: 'esc-to-close',
    reason: 'endpoint_suppressed',
    high_need: false,
    opened_at: '2026-08-19T04:00:00Z',
  } as Escalation
}

async function panel() {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(
    new Response(JSON.stringify({ escalations: [esc()] } as OpenEscalations),
                 { status: 200,
                   headers: { 'Content-Type': 'application/json' } }))
  const view = render(
    <main className="console"><Escalations seat={SEAT} /></main>)
  await waitFor(() =>
    expect(view.container.querySelector('.esccard')).toBeTruthy())
  return view
}

describe('the button cannot arm on a reason nobody can see', () => {
  for (const [name, value] of Object.entries(INVISIBLE)) {
    it(`stays disabled for ${name}`, async () => {
      const { container } = await panel()
      fireEvent.change(container.querySelector('.reasonin')!,
                       { target: { value } })
      expect((container.querySelector('.signhold') as HTMLButtonElement)
        .disabled).toBe(true)
    })
  }

  it('arms for a real reason — the cure shut no lawful door', async () => {
    const { container } = await panel()
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: REAL } })
    expect((container.querySelector('.signhold') as HTMLButtonElement)
      .disabled).toBe(false)
  })

  it('arms for a real reason carrying an invisible', async () => {
    const { container } = await panel()
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: VISIBLE_PLUS_INVISIBLE } })
    expect((container.querySelector('.signhold') as HTMLButtonElement)
      .disabled).toBe(false)
    // the operator's words are still in the box, unedited
    expect((container.querySelector('.reasonin') as HTMLTextAreaElement)
      .value).toBe(VISIBLE_PLUS_INVISIBLE)
  })
})
