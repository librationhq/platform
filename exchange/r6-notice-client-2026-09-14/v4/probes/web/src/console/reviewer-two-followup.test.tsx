import { afterEach, expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { CaseRoom } from './CaseRoom'
import { CARD, SEAT, wire, json } from './noticeReview.fixtures'
afterEach(() => { cleanup(); vi.restoreAllMocks() })
it('does not offer or dispatch a second attempt after a malformed 409 body', async () => {
  const w = wire()
  w.control.hook = url => url.endsWith('/approve') ? json({ detail: [] }, 409) : undefined
  render(<CaseRoom cardId={CARD} seat={SEAT} />)
  fireEvent.change(await screen.findByLabelText('Why this notice, in your words'), { target: { value: 'Fictional repeat-boundary probe.' } })
  fireEvent.click(screen.getByRole('button', { name: 'Review notice approval' }))
  fireEvent.click(await screen.findByRole('button', { name: 'Approve this notice' }))
  await screen.findByText('the approval was refused (409)', { exact: false })
  fireEvent.click(screen.getByRole('button', { name: 'Back to edit' }))
  const opener = screen.getByRole('button', { name: 'Review notice approval' }) as HTMLButtonElement
  console.log('Observed opener after malformed refusal:', JSON.stringify({ disabled: opener.disabled }))
  if (!opener.disabled) {
    fireEvent.click(opener)
    fireEvent.click(await screen.findByRole('button', { name: 'Approve this notice' }))
    await waitFor(() => expect(w.finals()).toHaveLength(2))
  }
  console.log('Observed final requests:', w.finals().map(c => ({ url: c.url, body: JSON.parse(String(c.init?.body)) })))
  expect(w.finals()).toHaveLength(1)
})
