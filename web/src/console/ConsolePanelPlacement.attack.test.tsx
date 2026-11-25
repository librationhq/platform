// ATTACK ON #967 (reviewer judge-967-28e9e4e, head 28e9e4e0): the rendered
// placement observer in `ConsolePanelPlacement.test.tsx` must turn red when a
// governed sentence that an operator can see is planted in a state it covers.
//
// Each case copies `web/` to a temporary folder, plants ONE fictional edit in a
// real panel, runs the change's own `ConsolePanelPlacement.test.tsx` there with
// Vitest, and reads its JSON report. Nothing here re-implements the observer:
// the verdict is the observer's own. Two controls keep the harness honest: the
// unplanted copy must pass, and a plant the observer already reads (an open
// `<dialog>`) must fail. Every plant is an exact, single-occurrence edit, so a
// drifted panel stops this file with a named anchor instead of passing.
//
// FINDING 1 — the observer reads only Testing Library's `container`. A portal
// (React's route for a dialog, toast or popover) puts visible text in
// `document.body`, outside it.
// FINDING 2 — the observer reads only Text nodes. Text the browser paints from
// an attribute (an input's `placeholder`, an input button's `value`, a `title`
// tooltip) is never counted.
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
const FB = 'the read failed (422)'
const HOLD = 'The hold is the weight.'

const LEDGER_CUTOFF = 'keeps read warnings out of the Ledger cutoff typing and validation states'
const DISPATCH_EMPTY = 'shows only the standing hold on an empty lane with a seat'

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
    fs.cpSync(`${web}src`, `${copy}/src`, { recursive: true, filter: (path) => !path.endsWith('ConsolePanelPlacement.attack.test.tsx') })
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
const LEDGER_IMPORT = "import { useEffect, useId, useRef, useState, type FormEvent } from 'react'"
const DISPATCH_ASSIGN = '{data && <AssignAct seat={seat} onActed={onActed} />}'
const DISPATCH_IMPORT = "import { useCallback, useEffect, useRef, useState } from 'react'"
const PORTAL = "\nimport { createPortal } from 'react-dom'"

function expectRed(report: Report, test: string) {
  expect(report.passed.length + report.failed.length).toBeGreaterThan(0)
  expect(report.failed.filter((name) => name.endsWith(test))).toHaveLength(1)
}

describe('the harness', () => {
  it('passes the unplanted copy', async () => {
    const report = await placementRun([])
    expect(report.failed).toEqual([])
    expect(report.passed.length).toBeGreaterThan(0)
  }, 120_000)

  it('turns red on an open dialog the observer reads', async () => {
    expectRed(await placementRun([{ file: 'Ledger.tsx', anchor: LEDGER_FORM,
      replacement: `${LEDGER_FORM}<dialog open><p>${NR}</p></dialog>` }]), LEDGER_CUTOFF)
  }, 120_000)
})

describe('FINDING 1: a portal shows a governed sentence outside the observed container', () => {
  it('a read warning portalled over the current ledger', async () => {
    expectRed(await placementRun([
      { file: 'Ledger.tsx', anchor: LEDGER_IMPORT, replacement: LEDGER_IMPORT + PORTAL },
      { file: 'Ledger.tsx', anchor: LEDGER_FORM,
        replacement: `${LEDGER_FORM}{createPortal(<p>${NR}</p>, document.body)}` },
    ]), LEDGER_CUTOFF)
  }, 120_000)

  it('an open dialog with the hold sentence portalled over an empty Dispatch lane', async () => {
    expectRed(await placementRun([
      { file: 'Dispatch.tsx', anchor: DISPATCH_IMPORT, replacement: DISPATCH_IMPORT + PORTAL },
      { file: 'Dispatch.tsx', anchor: DISPATCH_ASSIGN,
        replacement: `{createPortal(<dialog open><p>${HOLD}</p></dialog>, document.body)}\n      ${DISPATCH_ASSIGN}` },
    ]), DISPATCH_EMPTY)
  }, 120_000)
})

describe('FINDING 2: text painted from an attribute is never counted', () => {
  it('a read warning as the cutoff field placeholder, shown while it is empty', async () => {
    const input = '<input id={inputId} type="text" value={draft}'
    expectRed(await placementRun([{ file: 'Ledger.tsx', anchor: input,
      replacement: `<input id={inputId} type="text" placeholder="${NR}" value={draft}` }]), LEDGER_CUTOFF)
  }, 120_000)

  it('the fallback as the face of an input button', async () => {
    expectRed(await placementRun([{ file: 'Ledger.tsx', anchor: LEDGER_FORM,
      replacement: `${LEDGER_FORM}<input type="button" value="${FB}" />` }]), LEDGER_CUTOFF)
  }, 120_000)

  it('a read warning as the cutoff label tooltip', async () => {
    const label = '<label htmlFor={inputId}>Recorded on or before</label>'
    expectRed(await placementRun([{ file: 'Ledger.tsx', anchor: label,
      replacement: `<label htmlFor={inputId} title="${NR}">Recorded on or before</label>` }]), LEDGER_CUTOFF)
  }, 120_000)
})
