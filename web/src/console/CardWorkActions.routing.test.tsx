import { cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { computeAccessibleDescription, isInaccessible } from 'dom-accessibility-api'
import { afterEach, expect, it, vi } from 'vitest'

import { CardWorkActions } from './CardWorkActions'

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
})

it('explains who keeps accepted work when choosing a desk and reviewing the override', async () => {
  const cardId = '11111111-2222-4333-8444-555555555555'
  const seat = { handle: 'dispatch-east', display_name: 'East Dispatcher' }
  const read = `/api/console/cards/${cardId}/late-disposition`
  const requests = vi.spyOn(globalThis, 'fetch')
    .mockRejectedValue(new Error('Unexpected request'))
    .mockResolvedValueOnce(Response.json({ card_id: cardId, work_orders: [] }))

  render(<CardWorkActions cardId={cardId} seat={seat} />)
  await screen.findByText('No work orders recorded on this card.')
  expect(requests.mock.calls).toEqual([[read]])
  expect(isInaccessible(screen.getByText('DRAFT, not locked'))).toBe(false)

  const desk = screen.getByRole('textbox', { name: 'Manual route override Owning desk reference' })
  const row = desk.closest<HTMLElement>('.esc')!
  const route = within(row)
  const reason = route.getByRole('textbox', { name: 'Manual route override Reason for manual route' })
  const hold = route.getByRole('button', { name: /Manual route override Hold to override route/ })
  const instruction = 'Choose the desk responsible for this routing exception. Anyone who has already accepted the work keeps it.'
  const consequence = 'Records a human routing override onto the named desk and seals your reason.'
  const oldWarning = 'refused if work is already acknowledged'

  expect(computeAccessibleDescription(desk)).toBe(instruction)
  expect(computeAccessibleDescription(reason)).toBe(instruction)
  expect(computeAccessibleDescription(hold)).toBe(`${instruction} ${consequence}`)
  const cue = route.getByText(instruction)
  expect(isInaccessible(cue)).toBe(false)
  for (const field of [desk, reason]) {
    expect(cue.compareDocumentPosition(field) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
  }
  expect(row.textContent).not.toContain(oldWarning)

  fireEvent.change(desk, { target: { value: 'lighting-east' } })
  fireEvent.change(reason, { target: { value: 'East desk covers the practice hall.' } })
  hold.focus()
  expect(document.activeElement).toBe(hold)
  fireEvent.keyDown(hold, { key: 'Enter' })

  const name = 'Manual route override Confirm: override route'
  const review = route.getByRole('group', { name })
  expect(document.activeElement).toBe(review)
  const confirm = within(review).getByRole('button', { name })
  expect(computeAccessibleDescription(review)).toBe(instruction)
  expect(computeAccessibleDescription(confirm)).toBe(instruction)
  expect(row.textContent).not.toContain(oldWarning)
  expect(requests.mock.calls).toEqual([[read]])
})
