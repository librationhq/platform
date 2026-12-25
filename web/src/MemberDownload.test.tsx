// The member's page and the operator console are two downloads. The ways that can fail: the console comes back
// into the member's page through an import, and an operator whose console did not arrive is left with no way on.
import { act, cleanup, render, screen, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'

const SOURCES = import.meta.glob<string>(['./**/*.{ts,tsx,mjs,css,json}', '!./**/*.test.tsx'],
  { query: '?raw', import: 'default', eager: true })

const TESTS = import.meta.glob<string>('./**/*.test.tsx', { query: '?raw', import: 'default', eager: true })

/** Every file that `start` brings with it before its own first line runs. */
function reachedFrom(start: string): Set<string> {
  const reached = new Set<string>()
  const visit = (file: string) => {
    if (reached.has(file)) return
    reached.add(file)
    const text = (SOURCES[file] ?? TESTS[file]).replace(/\/\*[\s\S]*?\*\/|^\s*\/\/.*$/gm, '')
    for (const [, types, from] of text.matchAll(/^(?:import|export)(\s+type\b)?[^'"();]*['"](\.[^'"]+)['"]/gm)) {
      if (types || from.endsWith('?raw')) continue // no code comes with either
      const base = new URL(from, `http://x/${file}`).pathname.replace(/^\//, './')
      const found = [base, `${base}.ts`, `${base}.tsx`].find((name) => name in SOURCES)
      if (!found) throw new Error(`${file} imports ${from}, which this test cannot find`)
      visit(found)
    }
  }
  visit(start)
  return reached
}

// What a browser must have before the report form is drawn.
it('a member downloads no part of the console but the memory that keeps an operator\'s unsent words', () => {
  const reached = [...reachedFrom('./main.tsx')]
  expect(reached).toContain('./ReportPage.tsx') // the walk works
  expect(reached.filter((file) => file.startsWith('./console/'))).toEqual(['./console/session.ts'])
})

// Otherwise the first opening of /console inside a test also loads the console, a third of a second on a quiet
// machine and more than the second that `findBy` and `waitFor` allow on a busy one.
it('a test that opens /console through the router has the console loaded before it starts', () => {
  const opens = Object.keys(TESTS).filter((file) => file !== './MemberDownload.test.tsx'
    && /['"`]\/console\b/.test(TESTS[file])
    && (reachedFrom(file).has('./router.tsx') || /import\(['"][./]*(?:router|main)['"]\)/.test(TESTS[file])))
  expect(opens).toContain('./console/Appeals.test.tsx') // the search works
  expect(opens.filter((file) => !reachedFrom(file).has('./console/ConsoleShell.tsx')),
    'add: import \'./console/ConsoleShell\'').toEqual([])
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
