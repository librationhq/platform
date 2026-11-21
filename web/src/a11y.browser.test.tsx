// @vitest-environment node
import { beforeAll, expect, it } from 'vitest'
import { browserDocument, findChromium, runChromium } from './a11y.chromium.mjs'

let page: string
beforeAll(async () => { page = await browserDocument() }, 20000)

it('bundles the served shell and the browser audit locally without a listener', () => {
  expect(page).toContain('id="standing-safety"')
  expect(page).toContain('id="browser-audit"')
  expect(page).toContain('target-size')
  expect(page).not.toContain('<script type="module" src="/src/main.tsx">')
})

for (const width of [1280, 640, 320]) {
  it(`enforces the WCAG 2.2 A/AA browser checks at ${width} CSS px`, async (context) => {
    const browser = findChromium()
    if ('error' in browser) {
      if (browser.required) throw new Error(browser.error)
      console.warn(`WCAG 2.2 browser checks NOT RUN: ${browser.error}`)
      context.skip(browser.error)
      return
    }
    console.log(`WCAG 2.2 browser audit: ${browser.version}, ${width} CSS px`)
    const report = await runChromium(browser.command, page, width)
    if ('error' in report) throw new Error(report.error)
    expect(report.viewport).toBe(width)
    expect(report.controls).toEqual({ sized: true, undersized: true, uncovered: true, covered: true })
    expect(report.paths).toEqual(expect.arrayContaining(['/', '/console', '/emergency-help']))
    expect(report.surfaces.map((row) => row.surface)).toEqual([
      'served help before scripts', ...report.paths, 'report sending', 'report queued', 'contest sending',
      'deflection seal pending', '/console out', '/console degraded', 'router not found',
    ])
    expect(report.readErrors).toEqual([])
    console.log(`Pending contest live-region text changed: ${report.pendingContest.statusChanged}`)
    expect.soft(report.pendingContest.focusRetained, 'pending contest status has visible focus').toBe(true)
    for (const row of report.surfaces) {
      console.log(`${row.surface}: ${row.passes} axe passes, ${row.inapplicable} inapplicable, `
        + `target-size ${row.targetSize}, ${row.focus.targets} focus targets`)
      expect.soft(row.passes, `${row.surface}: no applicable passing axe rule`).toBeGreaterThan(0)
      expect.soft(row.violations, `${row.surface}: WCAG violations`).toEqual([])
      expect.soft(row.incomplete, `${row.surface}: unresolved axe results`).toEqual([])
      expect.soft(row.focus.failures, `${row.surface}: focus target missing or fully covered`).toEqual([])
      if (width === 320) expect.soft(row.horizontalOverflow, `${row.surface}: horizontal overflow`).toBe(0)
    }
  }, 45000)
}
