// Issue #528: the public report page carries ONE link to `/ask`, where any
// person can ask a named human what the campus holds or did about her. The
// words are the founder's DRAFT (H-29, under ruling 69's mark). It stands
// after the emergency guidance and outside the pinned safety banner, and a
// keyboard reaches it. Fictional data only.
import { render, screen, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { router } from './router'

const H29 = 'Ask a person at the campus'

afterEach(() => vi.restoreAllMocks())

function mount(elevate: boolean) {
  vi.spyOn(globalThis, 'fetch').mockImplementation(async () =>
    new Response(JSON.stringify({ elevate_safety_line: elevate }), {
      status: 200, headers: { 'Content-Type': 'application/json' } }))
  router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
  return render(<RouterProvider router={router} />)
}

describe('the report page links to a named human', () => {
  it('one link to /ask, after the guidance, outside the banner, reachable', async () => {
    const { container } = mount(true)
    const link = await screen.findByRole('link', { name: H29 })
    expect(link.getAttribute('href')).toBe('/ask')
    expect(screen.getAllByRole('link', { name: H29 })).toHaveLength(1)
    // a native link with an href is in the keyboard's tab order
    expect(link.tabIndex).toBe(0)
    link.focus()
    expect(document.activeElement).toBe(link)
    // outside the pinned banner (the standing safety line)
    expect(link.closest('#standing-safety, [role="banner"], header, .safety-line')).toBeNull()
    // after the emergency guidance in the document's order
    const guidance = container.querySelector('.intake-emergency-guidance')
    expect(guidance).not.toBeNull()
    expect(guidance!.compareDocumentPosition(link)
      & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
    // under ruling 69's mark
    expect(link.parentElement!.textContent).toContain('DRAFT — not seated')
  })

  it('stays when the guidance is not shown', async () => {
    mount(false)
    await waitFor(() =>
      expect(screen.getByRole('link', { name: H29 })).toBeTruthy())
  })
})
