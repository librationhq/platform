import { afterEach, expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, waitFor } from '@testing-library/react'
import { CaseRoom, HOLD_MS } from './CaseRoom'
import type { CardNotice } from './CaseRoom'

afterEach(() => { cleanup(); vi.restoreAllMocks() })

const seat = { handle: 'ops-lead', display_name: 'Operations lead' }
const notice: CardNotice = {
  notice_id: 'notice-review', state: 'draft', owner_ref: 'ops-lead',
  urgency: 'urgent', harm_correction: false, expiry: null, approval: null,
  recipient_count: 3, deliveries: [], confession: null,
  words: { source: 'notice_columns', body: 'Old public read.',
           instruction: null, refusal: null },
}
function review(commitment: string, body: string, count: number) {
  return {
    format: 'notice-approval-review/v1', notice_id: notice.notice_id,
    tenant_id: 'campus-review', card_id: 'card-review', audience_idx: 0,
    state: 'draft', owner_ref: 'ops-lead', approver_ref: seat.handle,
    urgency: 'urgent', harm_correction: false, safety_adjacent: true,
    expiry: null, correction_event_id: null, snapshot_digest: 'b'.repeat(64),
    commitment,
    artifact: {
      rendered_body: body, instruction: null, recipient_count: count,
      criteria_version: 'criteria-review/v1', criteria_trace: [],
      sample: [], sample_suppressed: 'below_k', k_threshold: 5,
      snapshot_id: 'snapshot-review', template_id: 'access-outage',
      template_release: 'review/v1', template_slots: {}, link_rule: 'link rule',
    },
  }
}
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), {
  status, headers: { 'Content-Type': 'application/json' },
})

it('shows and submits one authenticated review, not public text plus a new digest', async () => {
  const approvedReview = review('a'.repeat(64), 'Use the accessible entrance.', 7)
  const posts: RequestInit[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (url.endsWith('/approval-review')) return json(approvedReview)
    if (url.endsWith('/approve')) { posts.push(init!); return json({}, 200) }
    return json({ card_id: 'card-review', notices: [notice] })
  })
  const { container } = render(<CaseRoom cardId="card-review" seat={seat} />)
  await waitFor(() => expect(container.querySelector('.draftwell')?.textContent)
    .toContain('Use the accessible entrance.'))
  const panel = container.querySelector('.theact:not(.refuseact)')!
  expect(panel.textContent).toContain('7 phones will ring')
  expect(panel.textContent).not.toContain('Old public read.')
  fireEvent.change(panel.querySelector('input')!, { target: { value: 'Reviewed.' } })
  fireEvent.pointerDown(panel.querySelector('button')!)
  await waitFor(() => expect(posts).toHaveLength(1), { timeout: HOLD_MS * 3 })
  expect(JSON.parse(String(posts[0].body))).toEqual({
    reason: 'Reviewed.', review_commitment: approvedReview.commitment,
  })
})

it('a stale refusal displays a fresh review but never retries the old gesture', async () => {
  let reviews = 0
  const posts: RequestInit[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (url.endsWith('/approval-review')) {
      reviews += 1
      return json(review((reviews === 1 ? 'a' : 'c').repeat(64),
        reviews === 1 ? 'First reviewed words.' : 'Replacement needs review.', 7))
    }
    if (url.endsWith('/approve')) {
      posts.push(init!)
      return json({ detail: 'The notice changed. Nothing was approved.' }, 409)
    }
    return json({ card_id: 'card-review', notices: [notice] })
  })
  const { container } = render(<CaseRoom cardId="card-review" seat={seat} />)
  await waitFor(() => expect(container.querySelector('.draftwell')?.textContent)
    .toContain('First reviewed words.'))
  const panel = container.querySelector('.theact:not(.refuseact)')!
  fireEvent.change(panel.querySelector('input')!, { target: { value: 'Reviewed.' } })
  fireEvent.pointerDown(panel.querySelector('button')!)
  await waitFor(() => expect(container.querySelector('.draftwell')?.textContent)
    .toContain('Replacement needs review.'), { timeout: HOLD_MS * 3 })
  expect(container.textContent).toContain('Nothing was approved.')
  expect(posts).toHaveLength(1)
  expect((container.querySelector('.theact:not(.refuseact) input') as HTMLInputElement)
    .value).toBe('')
  expect((container.querySelector('.theact:not(.refuseact) button') as HTMLButtonElement)
    .disabled).toBe(true)
})
