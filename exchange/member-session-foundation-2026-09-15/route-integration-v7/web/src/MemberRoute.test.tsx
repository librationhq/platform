import { expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { createMemoryHistory, RouterProvider } from '@tanstack/react-router'
import { router } from './router'
import { memberReporting } from './memberReporting'

it('keeps the actual safety banner during context failure and preserves the report across the emergency route', async () => {
  const tenant = '10000000-0000-4000-8000-000000000001'
  const member = { tenant_id: tenant, member_id: '20000000-0000-4000-8000-000000000001',
    session_id: '30000000-0000-4000-8000-000000000001', display_name: 'Fictional Route Member' }
  let unavailable = true
  const fetcher = vi.fn<typeof fetch>(async (url) => {
    if (url !== '/api/member/session/context') throw new Error('Unexpected HTTP request in route fixture')
    return new Response(JSON.stringify({ tenant_id: tenant, member }), { status: unavailable ? 503 : 200 })
  })
  vi.stubGlobal('fetch', fetcher)
  const history = createMemoryHistory({ initialEntries: ['/'] })
  router.update({ history })
  try {
    await router.load()
    render(<RouterProvider router={router} />)
    await screen.findByText('Your session could not be checked. Check it again before continuing.')
    expect(screen.queryByLabelText('What is happening, and where?')).toBeNull()
    expect(within(screen.getByRole('banner')).getByRole('note', { name: 'Emergency guidance' })).toBeTruthy()
    expect(within(screen.getByRole('banner')).getByText('911')).toBeTruthy()
    unavailable = false
    fireEvent.click(screen.getByRole('button', { name: 'Check session' }))
    await screen.findByText('Signed in as Fictional Route Member.')
    fireEvent.change(screen.getByLabelText('What is happening, and where?'), {
      target: { value: 'Fictional report retained across help navigation' },
    })
    fireEvent.click(screen.getByRole('link', { name: 'Is this an emergency?' }))
    await screen.findByRole('heading', { name: 'If someone may be in danger' })
    expect(screen.queryByLabelText('What is happening, and where?')).toBeNull()
    expect(memberReporting.getSnapshot()).toMatchObject({ status: 'checking', context: null, submission: null })
    const checksBeforeReturn = fetcher.mock.calls.length
    fireEvent.click(screen.getByRole('link', { name: 'Back to reporting a non-emergency campus issue' }))
    await waitFor(() => expect((screen.getByLabelText('What is happening, and where?') as HTMLTextAreaElement).value)
      .toBe('Fictional report retained across help navigation'))
    expect(fetcher.mock.calls.length).toBeGreaterThan(checksBeforeReturn)
    expect(screen.getAllByRole('banner')).toHaveLength(1)
    expect(screen.queryByText(/member-demo@example.edu/)).toBeNull()
  } finally {
    cleanup()
    memberReporting.dispose()
    history.destroy()
    vi.unstubAllGlobals()
  }
})
