/// <reference types="vite/client" />
// Attack on #1176: the SPA accessibility fixture cannot finish against the app it audits.
//
// `a11y.browser.fixture.ts` drives the real app through its states and scans each one. It stops twice. Its
// appeal reply carries no `report_id`, which `ReportPage` needs before it confirms the guidance (#1040). And it
// waits for a refused panel on a console whose seat cannot be read, where no panel is mounted (ruling 213).
// Nothing runs the fixture today, so nothing else shows this.
//
// This runs the REAL fixture against the REAL app in jsdom. Only layout and the axe scan are replaced, so it
// shows which states the fixture reaches. It says nothing about layout, focus or accessibility.
import { expect, it, vi } from 'vitest'
import served from '../index.html?raw'

const seen = vi.hoisted(() => ({ surfaces: [] as string[] }))
vi.mock('axe-core', () => ({ default: {
  run: async () => ({ passes: [], violations: [], incomplete: [], inapplicable: [] }), getRules: () => [] } }))
vi.mock('./a11y.browser.scan', () => ({
  visibleAtFocus: () => true,
  auditDocument: async (surface: string) => { seen.surfaces.push(surface); return { surface } },
}))

// EXPECTED_FAILURE: issue 454, the SPA accessibility fixture reaches every state it declares in the app as it is today
// EXPECTED_FAILURE_PATH: web/src/a11y.browser.fixture.ts
// EXPECTED_FAILURE_PATH: web/src/a11y.chromium.mjs
it.fails('the SPA accessibility fixture finishes against the app it audits', async () => {
  const rect = { x: 0, y: 0, left: 0, top: 0, right: 10, bottom: 10, width: 10, height: 10, toJSON: () => ({}) }
  Element.prototype.getClientRects = function () { return [rect] as unknown as DOMRectList }
  Element.prototype.getBoundingClientRect = () => rect as DOMRect
  window.scrollTo = () => {}
  window.matchMedia ??= ((media: string) => ({ matches: false, media, addEventListener() {}, removeEventListener() {},
  })) as unknown as typeof window.matchMedia
  const body = /<body>([\s\S]*)<\/body>/.exec(served)![1].replace(/<script[\s\S]*?<\/script>/g, '')
  document.body.innerHTML = `${body}<output id="browser-audit" hidden></output>`
  await import('./a11y.browser.fixture')
  const output = document.querySelector('#browser-audit')!
  await vi.waitFor(() => { if (!output.textContent) throw new Error('the fixture has not answered') }, { timeout: 30000, interval: 50 })
  const result = JSON.parse(decodeURIComponent(output.textContent!)) as { error?: string }
  expect(result.error, `stopped after ${seen.surfaces.length} states`).toBeUndefined()
}, 40000)
