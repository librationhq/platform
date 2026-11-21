import { createMemoryHistory } from '@tanstack/react-router'
import axe, { type Result } from 'axe-core'
import { CONSOLE_READS, declaredRoutes } from './a11y.fixtures'
import { router } from './router'

const TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22a', 'wcag22aa']
const OUTCOMES = ['violations', 'incomplete', 'passes', 'inapplicable'] as const
const EXPECTED_RULES = axe.getRules(TAGS)
  .filter((rule) => !rule.tags.includes('experimental') && !rule.tags.includes('deprecated'))
  .map((rule) => rule.ruleId)
const FOCUSABLE = 'a[href], button, input, select, textarea, summary, [tabindex], [contenteditable=true]'

function describeRule(rule: Result) {
  return `${rule.id}: ${rule.nodes.map((node) => JSON.stringify(node.target)).join(', ')}`
}

function visibleAtFocus(element: HTMLElement) {
  // Hit-test the laid-out pixels within viewport-clipped boxes. This detects
  // complete obstruction by hit-testable author overlays, including fixed
  // chrome. A partly visible target can satisfy 2.4.11.
  for (const rect of element.getClientRects()) {
    const right = Math.min(window.innerWidth, rect.right)
    const bottom = Math.min(window.innerHeight, rect.bottom)
    for (let y = Math.max(0, rect.top) + 0.5; y < bottom; y += 1) {
      for (let x = Math.max(0, rect.left) + 0.5; x < right; x += 1) {
        if (element.contains(document.elementFromPoint(x, y))) return true
      }
    }
  }
  return false
}

function auditFocus() {
  const controls = Array.from(document.querySelectorAll<HTMLElement>(FOCUSABLE))
    .filter((element) => element.tabIndex >= 0 && !element.matches(':disabled')
      && element.getClientRects().length && getComputedStyle(element).visibility === 'visible')
  if (!controls.length) throw new Error('No rendered focus targets were found.')
  const failures: string[] = []
  for (const element of controls) {
    element.focus()
    if (document.activeElement !== element || !visibleAtFocus(element)) {
      failures.push(element.id || element.getAttribute('href') || element.textContent?.trim() || element.tagName)
    }
  }
  return { targets: controls.length, failures }
}

async function scan(surface: string) {
  const main = document.querySelector('#root main')
  if (!main || getComputedStyle(main).visibility !== 'visible'
    || !Array.from(main.getClientRects()).some((rect) => rect.width > 0 && rect.height > 0)) {
    throw new Error(`${surface}: no visible main surface to audit.`)
  }
  const result = await axe.run(document, {
    runOnly: { type: 'tag', values: TAGS },
    resultTypes: [...OUTCOMES],
  })
  const evaluated = new Set(OUTCOMES.flatMap((group) => result[group].map((rule) => rule.id)))
  const missing = EXPECTED_RULES.filter((rule) => !evaluated.has(rule))
  if (missing.length) throw new Error(`${surface}: missing axe rules ${missing.join(', ')}.`)
  const targetSize = OUTCOMES.find((group) => result[group].some((rule) => rule.id === 'target-size'))
  if (!targetSize) throw new Error(`${surface}: axe did not run target-size.`)
  return {
    surface,
    violations: result.violations.map(describeRule),
    incomplete: result.incomplete.map(describeRule),
    targetSize,
    passes: result.passes.length,
    inapplicable: result.inapplicable.length,
    focus: auditFocus(),
  }
}

async function controlCases() {
  const controls = document.createElement('div')
  controls.style.cssText = 'position: fixed; top: 60px; left: 8px; z-index: 10000; display: flex'
  const buttons = [document.createElement('button'), document.createElement('button')]
  for (const [index, button] of buttons.entries()) {
    button.textContent = String(index + 1)
    button.style.cssText = 'all: initial; display: block; box-sizing: border-box; overflow: hidden; width: 36px; height: 36px'
    controls.append(button)
  }
  document.body.append(controls)
  const targetRule = { runOnly: { type: 'rule' as const, values: ['target-size'] } }
  const sized = await axe.run(controls, targetRule)
  for (const button of buttons) button.style.width = button.style.height = '12px'
  const undersized = await axe.run(controls, targetRule)

  const button = buttons[0]
  button.focus()
  const uncovered = document.activeElement === button && visibleAtFocus(button)
  const box = controls.getBoundingClientRect()
  const overlay = document.createElement('div')
  overlay.style.cssText = `position: fixed; z-index: 10001; background: black; left: ${box.left - 1}px;
    top: ${box.top - 1}px; width: ${box.width + 2}px; height: ${box.height + 2}px`
  document.body.append(overlay)
  const covered = document.activeElement === button && !visibleAtFocus(button)
  overlay.remove()
  controls.remove()
  return {
    sized: sized.passes.some((rule) => rule.id === 'target-size'),
    undersized: undersized.violations.some((rule) => rule.id === 'target-size'),
    uncovered,
    covered,
  }
}

async function until(test: () => unknown, label: string) {
  const deadline = performance.now() + 1500
  while (!test()) {
    if (performance.now() > deadline) throw new Error(`Surface did not render: ${label}`)
    await new Promise((resolve) => setTimeout(resolve, 10))
  }
}

async function audit() {
  const controls = await controlCases()
  const surfaces = [await scan('served help before scripts')]
  const readErrors: string[] = []
  let consoleState: 'in' | 'out' | 'degraded' = 'in'
  window.fetch = async (input) => {
    const url = typeof input === 'string' ? input : input instanceof URL ? input.href : input.url
    if (url === '/api/intake/safety-posture') return Response.json({ elevate_safety_line: false })
    if (Object.hasOwn(CONSOLE_READS, url)) {
      if (consoleState === 'degraded') return Response.json({}, { status: 503 })
      if (consoleState === 'out' && url !== '/api/console/queue' && url !== '/api/console/send-posture') {
        return Response.json({}, { status: 401 })
      }
      return Response.json(CONSOLE_READS[url])
    }
    readErrors.push(url)
    return Response.json({}, { status: 404 })
  }
  router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
  await router.load()
  await import('./main')
  await until(() => document.querySelector('#report-status'), '/')
  const paths = declaredRoutes(router)
  for (const path of paths) {
    if (path.includes('$')) throw new Error(`${path} needs a concrete fictional URL fixture.`)
    await router.navigate({ href: path })
    await until(() => router.state.resolvedLocation?.pathname === path
      && router.state.matches.some((match) => match.routeId !== '__root__'
        && router.routesById[match.routeId].fullPath === path && match.status === 'success')
      && document.querySelector('#root main'), path)
    if (path === '/') await until(() => document.querySelector('#report-status'), path)
    if (path === '/emergency-help') await until(() => document.querySelector('[data-emergency-help]'), path)
    if (path === '/console') {
      await until(() => {
        const text = document.querySelector('.console')?.textContent ?? ''
        return ['No one is unreached', 'The machine has destroyed nothing', 'Nothing waits on this lane']
          .every((words) => text.includes(words))
      }, 'signed-in calm console')
    }
    surfaces.push(await scan(path))
  }

  for (const state of ['out', 'degraded'] as const) {
    await router.navigate({ href: '/' })
    await until(() => document.querySelector('#report-status'), '/')
    consoleState = state
    await router.navigate({ href: '/console' })
    const witness = state === 'out' ? '.console .signin form' : '.console .refused, .console .escrefused'
    await until(() => document.querySelector(witness), `/console ${state}`)
    surfaces.push(await scan(`/console ${state}`))
  }
  await router.navigate({ href: '/fictional-missing-page' })
  await until(() => document.querySelector('[data-standing-safety-fallback]'), 'router not found')
  surfaces.push(await scan('router not found'))
  return { paths, viewport: window.innerWidth, controls, surfaces, readErrors }
}

const output = document.querySelector<HTMLOutputElement>('#browser-audit')!
void audit().then(
  (result) => { output.textContent = encodeURIComponent(JSON.stringify(result)) },
  (error: unknown) => { output.textContent = encodeURIComponent(JSON.stringify({ error: String(error) })) },
)

export type BrowserAudit = Awaited<ReturnType<typeof audit>>
