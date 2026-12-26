// The member's page and the operator console are two downloads. The ways that can fail: the console comes back
// into the member's page through an import, and an operator whose console did not arrive is left with no way on.
import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import './router' // loaded here, so that the first test that opens it does not spend its own time on that

const SOURCES = import.meta.glob<string>(['./**/*.{ts,tsx,mjs,css,json}', '!./**/*.test.tsx'],
  { query: '?raw', import: 'default', eager: true })

const TESTS = import.meta.glob<string>('./**/*.test.tsx', { query: '?raw', import: 'default', eager: true })

const read = new Map<string, string[]>()
/** The files that `file` imports itself. Each is read once: many walks below pass through the same large ones. */
function importedBy(file: string): string[] {
  const known = read.get(file)
  if (known) return known
  const files: string[] = []
  const text = (SOURCES[file] ?? TESTS[file]).replace(/\/\*[\s\S]*?\*\/|^\s*\/\/.*$/gm, '')
  for (const [, types, from] of text.matchAll(/^(?:import|export)(\s+type\b)?[^'"();]*['"](\.[^'"]+)['"]/gm)) {
    if (types || from.endsWith('?raw')) continue // no code comes with either
    const base = new URL(from, `http://x/${file}`).pathname.replace(/^\//, './')
    const found = [base, `${base}.ts`, `${base}.tsx`].find((name) => name in SOURCES)
    if (!found) throw new Error(`${file} imports ${from}, which this test cannot find`)
    files.push(found)
  }
  read.set(file, files)
  return files
}

/** Every file that `start` brings with it before its own first line runs. */
function reachedFrom(start: string): Set<string> {
  const reached = new Set<string>()
  const visit = (file: string) => {
    if (reached.has(file)) return
    reached.add(file)
    importedBy(file).forEach(visit)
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

const AGAIN = 'Try loading the console again'

async function openConsole(arrives: () => Record<string, unknown>) {
  vi.doMock('./console/ConsoleShell', arrives)
  const { router } = await import('./router')
  router.update({ history: createMemoryHistory({ initialEntries: ['/console'] }) })
  render(<RouterProvider router={router} />)
  return router
}

// That the page stays as it is until the operator presses is held in Chromium: MemberDownload.browser.test.tsx.
it.each(['Unable to preload CSS for /assets/ConsoleShell-AbCd1234.css', 'Fictional connection lost'])(
  'an operator whose console did not arrive can ask for it again (%s)', async (words) => {
    const router = await openConsole(() => { throw new Error(words) })
    const again = await screen.findByRole('button', { name: AGAIN })
    const main = again.closest('main')!
    await waitFor(() => expect(main.querySelector('[role="status"]')?.textContent).toBe('The console didn’t load.'))
    expect(document.querySelector('[role="note"][aria-label="Emergency guidance"] a[href="tel:911"]')).toBeTruthy()
    // The rest of the page still works from here.
    await act(async () => { await router.navigate({ to: '/emergency-help' }) })
    await waitFor(() => expect(document.querySelector('main[data-emergency-help]')).toBeTruthy())
    expect(screen.queryByRole('button', { name: AGAIN })).toBeNull()
  })

it('a console that arrived and then broke keeps the page it had: asking for it again would not help', async () => {
  await openConsole(() => ({ ConsoleShell: () => { throw new Error('Fictional render failure') } }))
  await waitFor(() => expect(document.querySelector('main h1')?.textContent).toBe('Something went wrong here'))
  expect(screen.queryByRole('button', { name: AGAIN })).toBeNull()
})

// The founder's words, letter by letter. Which of them a screen reader hears, and how often: MemberDownload.browser.test.tsx.
it('a retry says that it is running, says "still" only when it is known to have failed, and never takes the focus off 911', async () => {
  await openConsole(() => { throw new Error('Fictional connection lost') })
  const again = await screen.findByRole('button', { name: AGAIN })
  const status = again.closest('main')!.querySelector('[role="status"]')!
  await waitFor(() => expect(status.textContent).toBe('The console didn’t load.'))
  const answers: { fail: () => void }[] = []
  vi.mocked(fetch).mockImplementation(() => new Promise((_, reject) => { answers.push({ fail: () => { reject(new Error('offline')) } }) }))
  const line = document.querySelector<HTMLElement>('[role="note"][aria-label="Emergency guidance"] a[href="tel:911"]')!
  act(() => { line.focus() })
  for (let press = 1; press <= 2; press++) {
    act(() => { again.click() })
    expect(status.textContent).toBe('Trying to load the console again…')
    act(() => { again.click() }) // one question at a time
    expect(answers).toHaveLength(press)
    await act(async () => { answers[press - 1].fail() })
    await waitFor(() => expect(status.textContent).toBe('The console still didn’t load.'))
    expect(document.activeElement).toBe(line)
    expect(again.isConnected && line.isConnected).toBe(true)
  }
  act(() => { again.click() })
  act(() => { document.querySelector<HTMLElement>('a[href="/emergency-help"]')!.focus() })
  expect(status.textContent).toBe('The console didn’t load.') // ended by the operator, so not known to have failed
})

it('a key that went down on a number and was never reported as let go refuses one press, not every press', async () => {
  await openConsole(() => { throw new Error('Fictional connection lost') })
  const again = await screen.findByRole('button', { name: AGAIN })
  const status = again.closest('main')!.querySelector('[role="status"]')!
  await waitFor(() => expect(status.textContent).toBe('The console didn’t load.'))
  vi.mocked(fetch).mockImplementation(() => new Promise(() => {}))
  const before = vi.mocked(fetch).mock.calls.length
  fireEvent.keyDown(document.querySelector('a[href="tel:555-0199"]')!, { key: 'Enter', code: 'Enter' })
  act(() => { again.click() })
  expect(vi.mocked(fetch).mock.calls.length).toBe(before)
  act(() => { again.click() })
  expect(vi.mocked(fetch).mock.calls.length).toBe(before + 1)
  expect(status.textContent).toBe('Trying to load the console again…')
})
