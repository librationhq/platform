// @vitest-environment node
import { beforeAll, expect, it } from 'vitest'
import { browserDocument } from './a11y.chromium.mjs'

let page: string
beforeAll(async () => { page = await browserDocument() }, 30000)

it('bundles the served shell and the browser audit locally without a listener', () => {
  expect(page).toContain('id="standing-safety"')
  expect(page).toContain('id="browser-audit"')
  expect(page).toContain('target-size')
  expect(page).not.toContain('<script type="module" src="/src/main.tsx">')
})
