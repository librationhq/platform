import { createMemoryHistory } from '@tanstack/react-router'
import axe from 'axe-core'
import { auditDocument, visibleAtFocus } from './a11y.browser.scan'
import { CONSOLE_READS, declaredRoutes } from './a11y.fixtures'
import { router } from './router'

const REPORT_ID = '20000000-0000-4000-8000-000000000054'
const admitted = {
  disposition: 'admitted', report_id: REPORT_ID, card_id: REPORT_ID,
  receipt: 'fictional-accessibility-receipt', render_token: 'fictional-render-capability',
  emergency_redirect: false,
}

async function scan(surface: string) {
  const main = document.querySelector('#root main')
  if (!main || getComputedStyle(main).visibility !== 'visible'
    || !Array.from(main.getClientRects()).some((rect) => rect.width > 0 && rect.height > 0)) {
    throw new Error(`${surface}: no visible main surface to audit.`)
  }
  return auditDocument(surface, document, axe, true)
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

async function sendReport(field: string) {
  const input = document.querySelector<HTMLTextAreaElement>(field)
  const submit = input?.form?.querySelector<HTMLButtonElement>('button[type=submit]')
  if (!input || !submit) throw new Error(`${field}: report control not found.`)
  input.focus()
  if (document.activeElement !== input || !visibleAtFocus(input)) {
    throw new Error(`${field}: focused report field is obscured.`)
  }
  const value = 'The fictional north ramp light is out.'
  Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value')!.set!.call(input, value)
  input.dispatchEvent(new InputEvent('input', { bubbles: true, inputType: 'insertText', data: value }))
  await until(() => !submit.disabled, field)
  submit.focus()
  if (document.activeElement !== submit || !visibleAtFocus(submit)) {
    throw new Error(`${field}: focused submit control is obscured.`)
  }
  submit.click()
}

async function audit() {
  const controls = await controlCases()
  const surfaces = [await scan('served help before scripts')]
  const readErrors: string[] = []
  const reportReplies: (object | 'pending')[] = []
  let sealRequested = false
  let consoleState: 'in' | 'out' | 'degraded' = 'in'
  window.fetch = async (input) => {
    const url = typeof input === 'string' ? input : input instanceof URL ? input.href : input.url
    if (url === '/api/intake/safety-posture') return Response.json({ elevate_safety_line: false })
    if (url === '/api/reports' && reportReplies.length) {
      const reply = reportReplies.shift()
      return reply === 'pending' ? new Promise<Response>(() => {}) : Response.json(reply)
    }
    if (url === `/api/reports/${REPORT_ID}/deflection-rendered`) {
      sealRequested = true
      return new Promise<Response>(() => {})
    }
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

  async function freshReport() {
    await router.navigate({ href: '/emergency-help' })
    await until(() => document.querySelector('[data-emergency-help]'), '/emergency-help')
    await router.navigate({ href: '/' })
    await until(() => document.querySelector('#content'), '/')
  }
  const statusContains = (words: string) => document.querySelector('#report-status')?.textContent?.includes(words)

  await freshReport()
  reportReplies.push('pending')
  await sendReport('#content')
  await until(() => statusContains('Not yet received'), 'report sending')
  surfaces.push(await scan('report sending'))

  await freshReport()
  reportReplies.push({ disposition: 'queued', card_id: null, report_id: null, receipt: null })
  await sendReport('#content')
  await until(() => statusContains('waiting in line') && document.activeElement?.id === 'report-status', 'report queued')
  if (!visibleAtFocus(document.activeElement! as HTMLElement)) throw new Error('The focused queue status is obscured.')
  surfaces.push(await scan('report queued'))

  await freshReport()
  reportReplies.push(admitted, 'pending')
  await sendReport('#content')
  await until(() => document.querySelector('#contest-why'), 'report admitted')
  const statusBeforeContest = document.querySelector('#report-status')?.textContent
  await sendReport('#contest-why')
  await until(() => reportReplies.length === 0 && !document.querySelector('#contest-why'), 'contest sending')
  const contestStatus = document.querySelector<HTMLElement>('#report-status')!
  const pendingContest = {
    statusChanged: contestStatus.textContent !== statusBeforeContest,
    focusRetained: document.activeElement === contestStatus && visibleAtFocus(contestStatus),
  }
  surfaces.push(await scan('contest sending'))

  await freshReport()
  reportReplies.push({ ...admitted, emergency_redirect: true })
  await sendReport('#content')
  const deflection = () => document.querySelector<HTMLElement>('main.deflection h1')
  await until(() => sealRequested && deflection() === document.activeElement, 'deflection seal pending')
  if (!visibleAtFocus(deflection()!)) throw new Error('The focused deflection heading is obscured.')
  surfaces.push(await scan('deflection seal pending'))

  for (const state of ['out', 'degraded'] as const) {
    await freshReport()
    consoleState = state
    await router.navigate({ href: '/console' })
    const witness = state === 'out' ? '.console .signin form' : '.console .refused, .console .escrefused'
    await until(() => document.querySelector(witness), `/console ${state}`)
    surfaces.push(await scan(`/console ${state}`))
  }
  await router.navigate({ href: '/fictional-missing-page' })
  await until(() => document.querySelector('[data-standing-safety-fallback]'), 'router not found')
  surfaces.push(await scan('router not found'))
  return { paths, viewport: window.innerWidth, controls, surfaces, readErrors, pendingContest }
}

const output = document.querySelector<HTMLOutputElement>('#browser-audit')!
void audit().then(
  (result) => { output.textContent = encodeURIComponent(JSON.stringify(result)) },
  (error: unknown) => { output.textContent = encodeURIComponent(JSON.stringify({ error: String(error) })) },
)

export type BrowserAudit = Awaited<ReturnType<typeof audit>>
