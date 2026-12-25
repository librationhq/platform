// The member's page and the operator console are two downloads. The ways that can fail: the console comes back
// into the member's page through an import, and an operator whose console did not arrive is left with no way on.
import { act, cleanup, render, screen, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'

const SOURCES = import.meta.glob<string>(['./**/*.{ts,tsx,css,json}', '!./**/*.test.tsx'],
  { query: '?raw', import: 'default', eager: true })

/** Every file `main.tsx` brings with it: what a browser must have before the report form is drawn. */
function memberDownload(): Set<string> {
  const reached = new Set<string>()
  const visit = (file: string) => {
    if (reached.has(file)) return
    reached.add(file)
    const text = SOURCES[file].replace(/\/\*[\s\S]*?\*\/|^\s*\/\/.*$/gm, '')
    for (const [, types, from] of text.matchAll(/^(?:import|export)(\s+type\b)?[^'"();]*['"](\.[^'"]+)['"]/gm)) {
      if (types) continue
      const base = new URL(from, `http://x/${file}`).pathname.replace(/^\//, './')
      const found = [base, `${base}.ts`, `${base}.tsx`].find((name) => name in SOURCES)
      if (!found) throw new Error(`${file} imports ${from}, which this test cannot find`)
      visit(found)
    }
  }
  visit('./main.tsx')
  return reached
}

it('a member downloads no part of the console but the memory that keeps an operator\'s unsent words', () => {
  const reached = [...memberDownload()]
  expect(reached).toContain('./ReportPage.tsx') // the walk works
  expect(reached.filter((file) => file.startsWith('./console/'))).toEqual(['./console/session.ts'])
})

beforeEach(() => {
  sessionStorage.clear()
  vi.resetModules()
  vi.spyOn(console, 'error').mockImplementation(() => {})
  vi.spyOn(globalThis, 'fetch').mockImplementation(async () => new Response('{}', { status: 401 }))
})
afterEach(() => {
  cleanup()
  vi.doUnmock('./console/ConsoleShell')
  vi.restoreAllMocks()
})

async function openConsole(arrives: () => Record<string, unknown>) {
  vi.doMock('./console/ConsoleShell', arrives)
  const { router } = await import('./router')
  router.update({ history: createMemoryHistory({ initialEntries: ['/console'] }) })
  render(<RouterProvider router={router} />)
  return router
}

// A failure of the browser's own kind reloads the page once by itself, which cures a tab from before a deploy.
// jsdom cannot reload, so these cases are the page after that: still no console.
it.each(['Unable to preload CSS for /assets/ConsoleShell-AbCd1234.css', 'Fictional connection lost'])(
  'an operator whose console did not arrive can ask for it again (%s)', async (words) => {
    const router = await openConsole(() => { throw new Error(words) })
    const again = await screen.findByRole('button', { name: 'Refresh' })
    const main = again.closest('main')!
    expect(main.textContent).toContain('The console could not be loaded.')
    expect(document.querySelector('[role="note"][aria-label="Emergency guidance"] a[href="tel:911"]')).toBeTruthy()
    // The rest of the page still works from here.
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(document.querySelector('main[data-emergency-help]')).toBeTruthy())
    expect(screen.queryByRole('button', { name: 'Refresh' })).toBeNull()
  })

it('a console that arrived and then broke keeps the page it had: asking for it again would not help', async () => {
  await openConsole(() => ({ ConsoleShell: () => { throw new Error('Fictional render failure') } }))
  await waitFor(() => expect(document.querySelector('main h1')?.textContent).toBe('Something went wrong here'))
  expect(screen.queryByRole('button', { name: 'Refresh' })).toBeNull()
})
