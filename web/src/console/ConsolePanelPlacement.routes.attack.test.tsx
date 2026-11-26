// ATTACK ON #979 (reviewer judge-979-d56e3e9, head d56e3e92): does a console
// screen newly registered through the production router receive the placement
// checks of `ConsolePanelPlacement.test.tsx`?
//
// Each case copies `web/` to a temporary folder and registers ONE fictional
// screen the way the protected floor requires: a nested console source
// (`console/archive/`) on a child of the root route at `/console/archive`. It
// then runs the change's own `ConsolePanelPlacement.test.tsx` there with Vitest
// and reads its JSON report, so the verdict is the change's own test. Controls
// keep the harness honest: the unplanted copy passes, and the same screen body
// imported at once turns the route case red, for the misplaced sentence and for
// the missing fixture alike. A probe, run alone in its own copy, shows that the
// operator does see the lazily loaded sentence once the screen has rendered.
//
// FINDING (OPEN): the route case reads the document once, when React's act
// queue first goes idle after the mount, and never waits for the registered
// screen to settle. A screen whose body is a `React.lazy` module has not
// rendered at that moment, so the stock test passes without having seen it: a
// governed sentence in the body stays green, and so does a read the body makes
// with no fictional fixture. The copy runs only the stock test file, so nothing
// loads the lazy module before the route case does.
//
// An OPEN defect is `it.fails` (vitest's own expected-failure form: the case
// passes only while its assertion fails, and itself fails the day the defect
// is cured), with the tree's two mark lines in the comment above it.
import { describe, expect, it } from 'vitest'

type Fs = {
  mkdtempSync(prefix: string): string
  mkdirSync(path: string, options: { recursive: boolean }): void
  cpSync(from: string, to: string, options: { recursive: boolean; filter: (path: string) => boolean }): void
  copyFileSync(from: string, to: string): void
  symlinkSync(target: string, path: string, type: string): void
  readFileSync(path: string, encoding: 'utf8'): string
  writeFileSync(path: string, data: string): void
  rmSync(path: string, options: { recursive: boolean; force: boolean }): void
}
type ExecFile = (file: string, args: string[],
  options: { cwd: string; env: Record<string, string | undefined>; timeout: number; maxBuffer: number },
  done: (error: unknown) => void) => void
type Proc = { execPath: string; env: Record<string, string | undefined> }

const node = (name: string) => import(/* @vite-ignore */ name)
const proc = (globalThis as unknown as { process: Proc }).process

const CALM = 'The machine has destroyed nothing that is still unreconciled.'
const STOCK = 'src/console/ConsolePanelPlacement.test.tsx'
const PROBE = 'src/console/archive/ArchiveProbe.test.tsx'
const ROUTE_CASE = 'registered console initial placement keeps governed wording on its own panels on /console/archive'

type Edit = { file: string; anchor: string; replacement: string }
type Result = { fullName: string; status: string; failureMessages: string[] }
type Report = { results: Result[] }

async function run(target: string, edits: Edit[], files: Record<string, string>): Promise<Report> {
  const fs = await node('node:fs') as Fs
  const { execFile } = await node('node:child_process') as { execFile: ExecFile }
  const { tmpdir } = await node('node:os') as { tmpdir: () => string }
  // This file's own path, from Vitest; `web/` is two folders up.
  const here = expect.getState().testPath ?? ''
  const web = here.slice(0, here.lastIndexOf('/src/console/') + 1)
  if (!web) throw new Error(`cannot place web/ from ${here}`)
  const copy = fs.mkdtempSync(`${tmpdir()}/placement-routes-attack-`)
  try {
    fs.cpSync(`${web}src`, `${copy}/src`, { recursive: true, filter: (path) => !path.includes('.attack') })
    for (const file of ['vitest.config.ts', 'package.json', 'tsconfig.json']) {
      fs.copyFileSync(`${web}${file}`, `${copy}/${file}`)
    }
    fs.symlinkSync(`${web}node_modules`, `${copy}/node_modules`, 'dir')
    for (const { file, anchor, replacement } of edits) {
      const path = `${copy}/src/${file}`
      const source = fs.readFileSync(path, 'utf8')
      const found = source.split(anchor).length - 1
      if (found !== 1) throw new Error(`anchor in ${file} found ${found} times: ${anchor}`)
      fs.writeFileSync(path, source.replace(anchor, replacement))
    }
    for (const [file, text] of Object.entries(files)) {
      fs.mkdirSync(`${copy}/${file.slice(0, file.lastIndexOf('/'))}`, { recursive: true })
      fs.writeFileSync(`${copy}/${file}`, text)
    }
    const env = Object.fromEntries(Object.entries(proc.env).filter(([key]) => !key.startsWith('VITEST')))
    const report = `${copy}/placement-report.json`
    await new Promise<void>((resolve) => {
      execFile(proc.execPath, [`${web}node_modules/vitest/vitest.mjs`, 'run', target,
        '--reporter=json', `--outputFile=${report}`],
      { cwd: copy, env, timeout: 100_000, maxBuffer: 64 * 1024 * 1024 }, () => resolve())
    })
    const parsed = JSON.parse(fs.readFileSync(report, 'utf8')) as {
      testResults: { assertionResults: Result[] }[]
    }
    return { results: parsed.testResults.flatMap((file) => file.assertionResults) }
  } finally {
    fs.rmSync(copy, { recursive: true, force: true })
  }
}

// Registration as the protected floor requires it: every route parents to the root.
const REGISTER: Edit[] = [
  { file: 'router.tsx', anchor: "import { ConsoleShell } from './console/ConsoleShell'",
    replacement: "import { ConsoleShell } from './console/ConsoleShell'\n"
      + "import { ArchiveScreen } from './console/archive/ArchiveScreen'" },
  { file: 'router.tsx', anchor: 'const router = createRouter({',
    replacement: 'const archiveRoute = createRoute({\n  getParentRoute: () => rootRoute,\n'
      + "  path: '/console/archive',\n  component: ArchiveScreen,\n})\n\nconst router = createRouter({" },
  { file: 'router.tsx', anchor: 'routeTree: rootRoute.addChildren([indexRoute, emergencyRoute, consoleRoute]),',
    replacement: 'routeTree: rootRoute.addChildren([indexRoute, emergencyRoute, consoleRoute, archiveRoute]),' },
]

const AT_ONCE = `import ArchiveBody from './ArchiveBody'

export function ArchiveScreen() {
  return <main className="console"><h1>Fixture archive</h1><ArchiveBody /></main>
}
`
const LAZILY = `import { lazy, Suspense } from 'react'

const ArchiveBody = lazy(() => import('./ArchiveBody'))

export function ArchiveScreen() {
  return (
    <main className="console">
      <h1>Fixture archive</h1>
      <Suspense fallback={null}><ArchiveBody /></Suspense>
    </main>
  )
}
`
const CALM_BODY = `export default function ArchiveBody() {
  return <p>${CALM}</p>
}
`
// A read the stock fixture does not answer; the body says nothing governed.
const UNANSWERED_BODY = `import { useEffect } from 'react'
import { useConsoleRead } from '../session'

export default function ArchiveBody() {
  const read = useConsoleRead()
  useEffect(() => { read('/api/console/archive').catch(() => {}) }, [read])
  return <p>Fixture archive entries.</p>
}
`
const PROBE_TEST = `import { act, cleanup, render, waitFor } from '@testing-library/react'
import { createMemoryHistory, RouterProvider } from '@tanstack/react-router'
import { afterEach, expect, it } from 'vitest'
import { router } from '../../router'

afterEach(() => { cleanup(); window.history.replaceState({}, '', '/') })

function displayed(element: Element | null): boolean {
  for (let at = element; at; at = at.parentElement) {
    const style = getComputedStyle(at)
    if (style.display === 'none' || style.visibility !== 'visible') return false
    if (at instanceof HTMLDialogElement && !at.open) return false
  }
  return true
}

it('displays the lazily loaded calm on /console/archive once the screen renders', async () => {
  window.history.replaceState({}, '', '/console/archive')
  router.update({ history: createMemoryHistory({ initialEntries: ['/console/archive'] }) })
  await router.load()
  await act(async () => { render(<RouterProvider router={router} />) })
  await waitFor(() => {
    const holders = [...document.body.querySelectorAll('p')].filter((p) => p.textContent === ${JSON.stringify(CALM)})
    expect(holders.filter(displayed)).toHaveLength(1)
  }, { timeout: 10_000 })
  // No console shell on this route, so the stock test sanctions no copy of it here.
  expect(document.querySelector('main.console > .surface > .room')).toBeNull()
})
`

function routeCase(report: Report): Result {
  const found = report.results.filter((r) => r.fullName === ROUTE_CASE)
  expect(found, 'the stock test ran a case for the registered route').toHaveLength(1)
  return found[0]
}

// For an expected failure: a harness break must not pass as the defect, so it
// yields nothing (an `it.fails` body that returns normally is reported as failed).
async function lazyRouteCase(body: string): Promise<Result | undefined> {
  try {
    const found = (await run(STOCK, REGISTER, screenFiles(LAZILY, body))).results
      .filter((r) => r.fullName === ROUTE_CASE)
    return found.length === 1 ? found[0] : undefined
  } catch {
    return undefined
  }
}

function screenFiles(screen: string, body: string): Record<string, string> {
  return { 'src/console/archive/ArchiveScreen.tsx': screen, 'src/console/archive/ArchiveBody.tsx': body }
}

describe('the harness', () => {
  it('passes the unplanted copy, whose router registers /console only', async () => {
    const report = await run(STOCK, [], {})
    expect(report.results.length).toBeGreaterThan(0)
    expect(report.results.filter((r) => r.status !== 'passed')).toEqual([])
    expect(report.results.filter((r) => r.fullName.endsWith(' on /console'))).toHaveLength(1)
  }, 120_000)

  it('turns the route case red on the calm rendered at once (the #447 counterexample)', async () => {
    const result = routeCase(await run(STOCK, REGISTER, screenFiles(AT_ONCE, CALM_BODY)))
    expect(result.status).toBe('failed')
    expect(result.failureMessages.join('\n')).toContain('calm outside its sanctioned panel')
  }, 120_000)

  it('turns the route case red on an unanswered read made at once', async () => {
    const result = routeCase(await run(STOCK, REGISTER, screenFiles(AT_ONCE, UNANSWERED_BODY)))
    expect(result.status).toBe('failed')
    expect(result.failureMessages.join('\n')).toContain('Missing fictional console reads')
  }, 120_000)

  it('shows the operator the lazily loaded calm (a probe, alone in its own copy)', async () => {
    const report = await run(PROBE, REGISTER, { ...screenFiles(LAZILY, CALM_BODY), [PROBE]: PROBE_TEST })
    expect(report.results.map((r) => r.status)).toEqual(['passed'])
  }, 120_000)
})

describe('FINDING (OPEN): a registered screen whose body loads lazily is never seen by the route case', () => {
  // EXPECTED_FAILURE: a registered console screen whose first content waits on a lazily loaded module or a timer (no console source uses lazy(), Suspense or a mount-time timer at d56e3e92)
  // EXPECTED_FAILURE_PATH: web/src/router.tsx
  // EXPECTED_FAILURE_PATH: web/src/console/ConsolePanelPlacement.test.tsx
  it.fails('the stock route case turns red on the governed calm in a lazily loaded body', async () => {
    const result = await lazyRouteCase(CALM_BODY)
    if (!result) return
    expect(result.status).toBe('failed')
  }, 120_000)

  // EXPECTED_FAILURE: a registered console screen whose first content waits on a lazily loaded module or a timer (no console source uses lazy(), Suspense or a mount-time timer at d56e3e92)
  // EXPECTED_FAILURE_PATH: web/src/router.tsx
  // EXPECTED_FAILURE_PATH: web/src/console/ConsolePanelPlacement.test.tsx
  it.fails('the stock route case reports a lazily loaded body\'s unanswered read', async () => {
    const result = await lazyRouteCase(UNANSWERED_BODY)
    if (!result) return
    expect(result.status).toBe('failed')
  }, 120_000)
})
