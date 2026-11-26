// Issue 528, the attack's round one: the shield seats' panel. A person who
// lost her link asks again with the same words; her second question folds
// into her first, and the page she now holds tells her to give the campus
// safety office "the number at the top of this page": her second
// question's own reference. The seat's read serves that reference (each
// folded request is listed under the one it joined), and the panel must
// let the seat find it. Fictional data only.
import { render, waitFor } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { RecordRequests } from './RecordRequests'

const SEAT = { handle: 'shield-officer' }
const FIRST = 'aaaaaaaa-0000-4000-8000-000000000001'
const AGAIN = 'bbbbbbbb-0000-4000-8000-000000000002'
const listing = {
  requests: [{
    request_id: FIRST, reference: 'aaaaaaaa',
    created_at: '2026-11-25T09:00:00+00:00', age_minutes: 50,
    state: 'interim', routed_to: 'shield_officer', escalated: false,
    passed_by: null, pass_reason: null, interim_class: 'proofing_needed',
    interim_by: 'shield-officer', final_class: null, final_by: null,
    words: 'What does the campus hold about me? I lived in fictional Loop Hall.',
    words_removed: false, tripwire: false, flood: null, folded_count: 1,
    folded: [{ request_id: AGAIN, reference: 'bbbbbbbb',
      created_at: '2026-11-25T09:40:00+00:00', interim_class: null,
      final_class: null }],
  }],
  floods: [],
  reference_is: 'a reference for finding the request, never proof of identity',
}

afterEach(() => vi.restoreAllMocks())

describe('record requests: the reference her page gives her', () => {
  it('shows the reference of a request that folded, so the seat can find her', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      new Response(JSON.stringify(listing), { status: 200 }))
    const { container } = render(<RecordRequests seat={SEAT} />)
    await waitFor(() => expect(container.textContent).toContain('aaaaaaaa'))
    // The page she holds says bbbbbbbb; the panel says only that the words
    // were asked once more, so the seat she calls cannot find her request,
    // and has no control to answer it.
    expect(container.textContent).toContain('bbbbbbbb')
  })
})
