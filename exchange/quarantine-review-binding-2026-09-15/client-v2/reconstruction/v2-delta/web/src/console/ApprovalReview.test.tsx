// Q6 successors to the two original authenticated-review witnesses. The
// untouched original tests remain separately measured in baseline/ (2/2).
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { CaseRoom } from './CaseRoom'
import { CARD, SEAT, approval, json, wire } from './noticeReview.fixtures'

afterEach(() => vi.restoreAllMocks())
it('shows the authenticated review and submits its two bound commitments, without public-text substitution', async () => {
  const w = wire()
  const { container } = render(<main className="console"><CaseRoom cardId={CARD} seat={SEAT} /></main>)
  fireEvent.change(await screen.findByLabelText('Why this notice, in your words'), { target: { value: ' My raw reason. ' } })
  expect(w.preparations()).toHaveLength(0)
  fireEvent.click(screen.getByRole('button', { name: 'Review notice approval' }))
  const confirm = await screen.findByRole('button', { name: 'Approve this notice' })
  const review = confirm.closest('.reviewconfirm')!
  expect(review.textContent).toContain('Reviewed notice words.')
  expect(within(review as HTMLElement).getByText('Reviewed notice words.', { exact: false })).toBeTruthy()
  expect(review.textContent).toContain('7 people in the bound audience')
  expect(review.textContent).toContain('Audience summary')
  expect(review.textContent).toContain('Criteria version: fixture-criteria/v1.')
  expect(review.textContent).toContain('This view does not show restricted audience details.')
  expect(review.textContent).not.toContain('phones will ring')
  fireEvent.click(confirm)
  await waitFor(() => expect(w.finals()).toHaveLength(1))
  expect(JSON.parse(String(w.finals()[0].init?.body))).toEqual({ reason: ' My raw reason. ',
    review_commitment: 'a'.repeat(64), action_commitment: 'b'.repeat(64) })
  await waitFor(() => expect(container.textContent).toContain('Approval does not establish delivery.'))
  expect(w.finals()[0].init?.headers).toEqual({ 'Content-Type': 'application/json' })
})
it('a stale final is refused; a fresh explicit review is required and the old action is never retried', async () => {
  const w = wire()
  let prepared = 0
  w.control.hook = (url, init) => {
    if (url.endsWith('/approval-review')) {
      const review = approval(JSON.parse(String(init?.body)).reason)
      if (++prepared > 1) review.approval.view.rendered_body = 'Replacement needs review.'
      return json(review)
    }
    if (url.endsWith('/approve')) return json({ detail: 'This review cannot be used for this approval. This attempt did not record an approval. Review it again before confirming.' }, 409)
  }
  render(<main className="console"><CaseRoom cardId={CARD} seat={SEAT} /></main>)
  fireEvent.change(await screen.findByLabelText('Why this notice, in your words'), { target: { value: 'Review this notice.' } })
  fireEvent.click(screen.getByRole('button', { name: 'Review notice approval' }))
  fireEvent.click(await screen.findByRole('button', { name: 'Approve this notice' }))
  await screen.findByText(/This attempt did not record an approval/)
  expect(w.preparations()).toHaveLength(1)
  fireEvent.click(screen.getByRole('button', { name: 'Back to edit' }))
  fireEvent.click(screen.getByRole('button', { name: 'Review notice approval' }))
  await screen.findByText('“Replacement needs review.”')
  expect(w.preparations()).toHaveLength(2)
  expect(w.finals()).toHaveLength(1)
})
