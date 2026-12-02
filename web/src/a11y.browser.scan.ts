import axe, { type Result } from 'axe-core'

export class AuditFailure extends Error {
  readonly category: 'missing-focus-targets' | 'missing-rules' | 'missing-target-size'
  readonly rules: string[]

  constructor(
    category: 'missing-focus-targets' | 'missing-rules' | 'missing-target-size',
    message: string,
    rules: string[] = [],
  ) {
    super(message)
    this.category = category
    this.rules = rules
  }
}

const TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22a', 'wcag22aa']
const OUTCOMES = ['violations', 'incomplete', 'passes', 'inapplicable'] as const
const EXPECTED_RULES = axe.getRules(TAGS)
  .filter((rule) => !rule.tags.includes('experimental') && !rule.tags.includes('deprecated'))
  .map((rule) => rule.ruleId)
const FOCUSABLE = 'a[href], button, input, select, textarea, summary, [tabindex], [contenteditable=true]'
const MAX_AXIS_SAMPLES = 17
const MAX_CLIENT_RECTS = 16

function describeRule(rule: Result) {
  return `${rule.id}: ${rule.nodes.map((node) => JSON.stringify(node.target)).join(', ')}`
}

function sampleAxis(start: number, end: number): number[] {
  const span = end - start
  if (span <= 0) return []
  if (span <= 1) return [(start + end) / 2]
  const first = start + 0.5
  const last = end - 0.5
  if (first >= last) return [(start + end) / 2]
  const segments = Math.min(Math.ceil(last - first), MAX_AXIS_SAMPLES - 1)
  const points = new Set<number>([first, (start + end) / 2, last])
  for (let i = 1; i < segments; i += 1) {
    points.add(first + ((last - first) * i) / segments)
  }
  return [...points]
}

export function visibleAtFocus(element: HTMLElement) {
  const doc = element.ownerDocument
  const viewport = doc.defaultView!
  // Hit-test bounded grid samples (corners, center, and adaptive grid) within
  // viewport-clipped boxes. This detects complete obstruction by hit-testable
  // author overlays without O(W*H) hit-tests on large obscured controls.
  const rects = Array.from(element.getClientRects())
  const stride = rects.length > MAX_CLIENT_RECTS ? Math.ceil(rects.length / MAX_CLIENT_RECTS) : 1
  for (let i = 0; i < rects.length; i += stride) {
    const rect = rects[i]
    const xs = sampleAxis(Math.max(0, rect.left), Math.min(viewport.innerWidth, rect.right))
    const ys = sampleAxis(Math.max(0, rect.top), Math.min(viewport.innerHeight, rect.bottom))
    if (!xs.length || !ys.length) continue
    // Probe corners, edge midpoints, and center first (first 3 entries are start, center, end).
    const keyX = xs.slice(0, 3)
    const keyY = ys.slice(0, 3)
    for (const y of keyY) {
      for (const x of keyX) {
        if (element.contains(doc.elementFromPoint(x, y))) return true
      }
    }
    for (const y of ys) {
      for (const x of xs) {
        if (keyX.includes(x) && keyY.includes(y)) continue
        if (element.contains(doc.elementFromPoint(x, y))) return true
      }
    }
  }
  return false
}

function isRendered(element: HTMLElement, view: Window) {
  return element.getClientRects().length > 0 && view.getComputedStyle(element).visibility === 'visible'
}

function belongsToForm(control: HTMLElement, form: HTMLFormElement) {
  return form.contains(control) || ('form' in control && (control as HTMLButtonElement).form === form)
}

function auditFocus(doc: Document, requireTargets: boolean) {
  const view = doc.defaultView!
  const controls = Array.from(doc.querySelectorAll<HTMLElement>(FOCUSABLE))
    .filter((element) => element.tabIndex >= 0 && !element.matches(':disabled') && isRendered(element, view))
  if (requireTargets) {
    if (!controls.length) {
      throw new AuditFailure('missing-focus-targets', 'No rendered focus targets were found.')
    }
    const visibleForms = Array.from(doc.querySelectorAll<HTMLFormElement>('form'))
      .filter((form) => isRendered(form, view))
    if (visibleForms.some((form) => !controls.some((control) => belongsToForm(control, form)))) {
      throw new AuditFailure('missing-focus-targets', 'No rendered focus targets were found.')
    }
  }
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
