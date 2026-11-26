// ATTACK ON #967, ROUND TWO (reviewer judge-967-28e9e4e, head 58166d4e): the
// repaired observer in `ConsolePanelPlacement.test.tsx` counts a placeholder
// only on a text, email, search, tel or url input (`inputFace`). An empty
// `<textarea>`, number field or password field paints its placeholder too, and
// the observer does not count it.
//
// Same harness as round one: each case copies `web/` to a temporary folder,
// plants ONE fictional edit in a real panel, runs the change's own
// `ConsolePanelPlacement.test.tsx` there, and reads its JSON report. Nothing
// here re-implements the observer. Controls: the unplanted copy passes; the
// repaired form (a placeholder on an empty text input) turns it red; and a
// FILLED textarea's placeholder, which a browser does not paint, stays green,
// so a cure that over-counts fails here too.
import { describe, expect, it } from 'vitest'

type Fs = {
  mkdtempSync(prefix: string): string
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

const NR = 'the read answered with no record'

const LEDGER_CUTOFF = 'keeps read warnings out of the Ledger cutoff typing and validation states'

type Edit = { file: string; anchor: string; replacement: string }
type Report = { failed: string[]; passed: string[] }

async function placementRun(edits: Edit[]): Promise<Report> {
  const fs = await node('node:fs') as Fs
  const { execFile } = await node('node:child_process') as { execFile: ExecFile }
  const { tmpdir } = await node('node:os') as { tmpdir: () => string }
  // This file's own path, from Vitest; `web/` is two folders up.
  const here = expect.getState().testPath ?? ''
  const web = here.slice(0, here.lastIndexOf('/src/console/') + 1)
  if (!web) throw new Error(`cannot place web/ from ${here}`)
  const copy = fs.mkdtempSync(`${tmpdir()}/placement-attack-`)
  try {
    fs.cpSync(`${web}src`, `${copy}/src`, { recursive: true, filter: (path) => !path.includes('ConsolePanelPlacement.attack') })
    for (const file of ['vitest.config.ts', 'package.json', 'tsconfig.json']) {
      fs.copyFileSync(`${web}${file}`, `${copy}/${file}`)
    }
    fs.symlinkSync(`${web}node_modules`, `${copy}/node_modules`, 'dir')
    for (const { file, anchor, replacement } of edits) {
      const path = `${copy}/src/console/${file}`
      const source = fs.readFileSync(path, 'utf8')
      const found = source.split(anchor).length - 1
      if (found !== 1) throw new Error(`anchor in ${file} found ${found} times: ${anchor}`)
      fs.writeFileSync(path, source.replace(anchor, replacement))
    }
    const env = Object.fromEntries(Object.entries(proc.env).filter(([key]) => !key.startsWith('VITEST')))
    const report = `${copy}/placement-report.json`
    await new Promise<void>((resolve) => {
      execFile(proc.execPath, [`${web}node_modules/vitest/vitest.mjs`, 'run',
        'src/console/ConsolePanelPlacement.test.tsx', '--reporter=json', `--outputFile=${report}`],
      { cwd: copy, env, timeout: 100_000, maxBuffer: 64 * 1024 * 1024 }, () => resolve())
    })
    const parsed = JSON.parse(fs.readFileSync(report, 'utf8')) as {
      testResults: { assertionResults: { fullName: string; status: string }[] }[]
    }
    const results = parsed.testResults.flatMap((file) => file.assertionResults)
    return {
      failed: results.filter((r) => r.status === 'failed').map((r) => r.fullName),
      passed: results.filter((r) => r.status === 'passed').map((r) => r.fullName),
    }
  } finally {
    fs.rmSync(copy, { recursive: true, force: true })
  }
}

const LEDGER_FORM = '<p className="exportnote">DRAFT, not locked</p>'

function expectRed(report: Report, test: string) {
  expect(report.passed.length + report.failed.length).toBeGreaterThan(0)
  expect(report.failed.filter((name) => name.endsWith(test))).toHaveLength(1)
}

function plant(field: string) {
  return [{ file: 'Ledger.tsx', anchor: LEDGER_FORM, replacement: `${LEDGER_FORM}${field}` }]
}

describe('the harness', () => {
  it('passes the unplanted copy', async () => {
    const report = await placementRun([])
    expect(report.failed).toEqual([])
    expect(report.passed.length).toBeGreaterThan(0)
  }, 120_000)

  it('turns red on the repaired form: a placeholder on an empty text input', async () => {
    expectRed(await placementRun(plant(`<input type="text" placeholder="${NR}" />`)), LEDGER_CUTOFF)
  }, 120_000)

  it('stays green when a filled textarea hides its placeholder', async () => {
    const report = await placementRun(plant(`<textarea defaultValue="fixture reason" placeholder="${NR}" />`))
    expect(report.failed).toEqual([])
    expect(report.passed.length).toBeGreaterThan(0)
  }, 120_000)
})

describe('FINDING 2, narrowed: an empty field paints a placeholder the observer does not count', () => {
  it('an empty textarea, such as a reason well', async () => {
    expectRed(await placementRun(plant(`<textarea placeholder="${NR}" />`)), LEDGER_CUTOFF)
  }, 120_000)

  it('an empty number field', async () => {
    expectRed(await placementRun(plant(`<input type="number" placeholder="${NR}" />`)), LEDGER_CUTOFF)
  }, 120_000)

  it('an empty password field', async () => {
    expectRed(await placementRun(plant(`<input type="password" placeholder="${NR}" />`)), LEDGER_CUTOFF)
  }, 120_000)
})
