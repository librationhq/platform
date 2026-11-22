import axe, { type Result } from 'axe-core'

export class AuditFailure extends Error {
  constructor(readonly category: 'missing-focus-targets' | 'missing-rules' | 'missing-target-size',
              message: string, readonly rules: string[] = []) {
    super(message)
  }
}

const TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22a', 'wcag22aa']
const OUTCOMES = ['violations', 'incomplete', 'passes', 'inapplicable'] as const
const EXPECTED_RULES = axe.getRules(TAGS)
  .filter((rule) => !rule.tags.includes('experimental') && !rule.tags.includes('deprecated'))
  .map((rule) => rule.ruleId)
const FOCUSABLE = 'a[href], button, input, select, textarea, summary, [tabindex], [contenteditable=true]'

function describeRule(rule: Result) {
  return `${rule.id}: ${rule.nodes.map((node) => JSON.stringify(node.target)).join(', ')}`
}

export function visibleAtFocus(element: HTMLElement) {
  const doc = element.ownerDocument
  const viewport = doc.defaultView!
  // Hit-test the laid-out pixels within viewport-clipped boxes. This detects
  // complete obstruction by hit-testable author overlays, including fixed
  // chrome. A partly visible target can satisfy 2.4.11.
  for (const rect of element.getClientRects()) {
    const right = Math.min(viewport.innerWidth, rect.right)
    const bottom = Math.min(viewport.innerHeight, rect.bottom)
    for (let y = Math.max(0, rect.top) + 0.5; y < bottom; y += 1) {
      for (let x = Math.max(0, rect.left) + 0.5; x < right; x += 1) {
        if (element.contains(doc.elementFromPoint(x, y))) return true
      }
    }
  }
  return false
}

function auditFocus(doc: Document, requireTargets: boolean) {
  const controls = Array.from(doc.querySelectorAll<HTMLElement>(FOCUSABLE))
    .filter((element) => element.tabIndex >= 0 && !element.matches(':disabled')
      && element.getClientRects().length && doc.defaultView!.getComputedStyle(element).visibility === 'visible')
  if (requireTargets && !controls.length) throw new AuditFailure('missing-focus-targets', 'No rendered focus targets were found.')
  const failures: string[] = []
  for (const element of controls) {
    element.focus()
    if (doc.activeElement !== element || !visibleAtFocus(element)) {
      failures.push(element.id || element.getAttribute('href') || element.textContent?.trim() || element.tagName)
    }
  }
  return { targets: controls.length, failures }
}

export async function auditDocument(surface: string, doc: Document, engine: typeof axe, requireTargets: boolean) {
  const result = await engine.run(doc, {
    runOnly: { type: 'tag', values: TAGS },
    resultTypes: [...OUTCOMES],
  })
  const evaluated = new Set(OUTCOMES.flatMap((group) => result[group].map((rule) => rule.id)))
  const missing = EXPECTED_RULES.filter((rule) => !evaluated.has(rule))
  if (missing.length) throw new AuditFailure('missing-rules', `${surface}: missing axe rules ${missing.join(', ')}.`, missing)
  const targetSize = OUTCOMES.find((group) => result[group].some((rule) => rule.id === 'target-size'))
  if (!targetSize) throw new AuditFailure('missing-target-size', `${surface}: axe did not run target-size.`)
  return {
    surface,
    violations: result.violations.map(describeRule),
    incomplete: result.incomplete.map(describeRule),
    targetSize,
    passes: result.passes.length,
    inapplicable: result.inapplicable.length,
    focus: auditFocus(doc, requireTargets),
    horizontalOverflow: Math.max(0, doc.documentElement.scrollWidth - doc.defaultView!.innerWidth),
  }
}
