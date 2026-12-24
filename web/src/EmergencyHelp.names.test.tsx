import { within } from '@testing-library/react'
import { computeAccessibleDescription } from 'dom-accessibility-api'
import { expect, it } from 'vitest'
import { at, closedFetch, dispose } from './FrontDoor.fixture'

it('identifies Campus Safety on its own phone link when skipping straight to the number', async () => {
  const fixture = closedFetch()
  try {
    const view = await at('/emergency-help')
    const main = within(view.getByRole('main'))
    const emergency = main.getByRole('link', { name: '911' })
    const campus = main.getByRole('link', { name: '555-0199 (demo)' })
    expect(emergency.getAttribute('href')).toBe('tel:911')
    expect(campus.getAttribute('href')).toBe('tel:555-0199')
    expect(computeAccessibleDescription(emergency)).toBe('')
    expect(computeAccessibleDescription(campus)).toBe('Campus Safety')
  } finally { await dispose(fixture) }
})
