import { createMemoryHistory } from '@tanstack/react-router'
import axe from 'axe-core'
import { auditDocument, visibleAtFocus } from './a11y.browser.scan'
import { CARD, CARD_NOTICE, CARD_REPORT, CONSOLE_READS, declaredRoutes, SELECTED_CONSOLE_READS } from './a11y.fixtures'
import { router } from './router'

const REPORT_ID = '20000000-0000-4000-8000-000000000054'
const admitted = {
  disposition: 'admitted', report_id: REPORT_ID, card_id: REPORT_ID,
  receipt: 'fictional-accessibility-receipt', render_token: 'fictional-render-capability',
  emergency_redirect: false,
}

const FOCUSABLE = 'a[href], button, input, select, textarea, summary, [tabindex], [contenteditable=true]'

function belongsToForm(control: HTMLElement, form: HTMLFormElement) {
  return form.contains(control) || ('form' in control && (control as HTMLButtonElement).form === form)
}

async function scan(surface: string, { allowDisabledForm = false }: { allowDisabledForm?: boolean } = {}) {
  const main = document.querySelector('#root main')
  if (!main || getComputedStyle(main).visibility !== 'visible'
    || !Array.from(main.getClientRects()).some((rect) => rect.width > 0 && rect.height > 0)) {
    throw new Error(`${surface}: no visible main surface to audit.`)
  }
  let result
  try {
    result = await auditDocument(surface, document, axe, !allowDisabledForm)
  } catch (error) {
    const message = error instanceof Error ? error.message : String(error)
    throw new Error(`${surface}: ${message}`)
  }
  if (allowDisabledForm) {
    if (result.focus.targets <= 0) {
      throw new Error(`${surface}: no rendered focus targets on page.`)
    }
    const forms = Array.from(document.querySelectorAll<HTMLFormElement>('form'))
    for (const form of forms) {
      const formControls = Array.from(document.querySelectorAll<HTMLElement>(FOCUSABLE))
        .filter((element) => belongsToForm(element, form))
      const allDisabledAndRendered = formControls.length > 0 && formControls.every(
        (element) => element.matches(':disabled')
          && element.getClientRects().length > 0
          && getComputedStyle(element).visibility === 'visible',
      )
      if (!allDisabledAndRendered) {
        throw new Error(`${surface}: disabled form check failed.`)
      }
    }
  }
  let incompleteDetails: Array<{
    id: string
    nodes: Array<{ target: string[]; reasons: string[] }>
  }> = []
  if (result.incomplete.length > 0) {
    const ruleIds = [...new Set(result.incomplete.map((item) => item.split(':', 1)[0]))]
    const detailed = await axe.run(document, {
      runOnly: { type: 'rule', values: ruleIds },
      resultTypes: ['incomplete'],
    })
    incompleteDetails = detailed.incomplete.map((rule) => ({
      id: rule.id,
      nodes: rule.nodes.map((node) => ({
        target: node.target.map(String),
        reasons: [...node.any, ...node.all, ...node.none].map((check) => check.message),
      })),
    }))
  }
  return { ...result, incompleteDetails }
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
  // Ends a hang. It stays below the driver's 60 s for one width, so that this error is the one reported.
  const deadline = performance.now() + 20_000
  while (!test()) {
    if (performance.now() > deadline) throw new Error(`Surface did not render: ${label}`)
    await new Promise((resolve) => setTimeout(resolve, 10))
  }
}

function enterText(input: HTMLInputElement | HTMLTextAreaElement, value: string) {
  const prototype = input instanceof HTMLTextAreaElement ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype
  Object.getOwnPropertyDescriptor(prototype, 'value')!.set!.call(input, value)
  input.dispatchEvent(new InputEvent('input', { bubbles: true, inputType: 'insertText', data: value }))
}

async function sendReport(field: string) {
  const input = document.querySelector<HTMLTextAreaElement>(field)
  const submit = input?.form?.querySelector<HTMLButtonElement>('button[type=submit]')
  if (!input || !submit) throw new Error(`${field}: report control not found.`)
  input.focus()
  if (document.activeElement !== input || !visibleAtFocus(input)) {
    throw new Error(`${field}: focused report field is obscured.`)
  }
  enterText(input, 'The fictional north ramp light is out.')
  await until(() => !submit.disabled, field)
  submit.focus()
  if (document.activeElement !== submit || !visibleAtFocus(submit)) {
    throw new Error(`${field}: focused submit control is obscured.`)
  }
  submit.click()
}

function selectCard() {
  const url = window.location.href
  if (window.location.protocol === 'https:' || window.location.protocol === 'http:') {
    const selected = new URL(url)
    selected.searchParams.set('card', CARD)
    window.history.replaceState(null, '', selected)
    return () => { window.history.replaceState(null, '', url) }
  }
  // Offline file and srcdoc documents restrict history URL changes.
  // Supply only this query value while the selected state renders.
  const read = URLSearchParams.prototype.get
  URLSearchParams.prototype.get = function (name) {
    return name === 'card' && !this.toString() ? CARD : read.call(this, name)
  }
  return () => { URLSearchParams.prototype.get = read }
}

async function audit() {
  const controls = await controlCases()
  const surfaces = [await scan('served help before scripts')]
  const readErrors: string[] = []
  type Reply = object | 'pending' | 'failed'
  const reportReplies: Reply[] = []
  const sealReplies: Reply[] = []
  const loginReplies: Response[] = []
  let sealRequests = 0
  let elevated = false
  let selectedCard = false
  let consoleState: 'in' | 'out' | 'degraded' = 'in'
  function response(reply: Reply, failedStatus = 503) {
    if (reply === 'pending') return new Promise<Response>(() => {})
    return reply === 'failed' ? Response.json({}, { status: failedStatus }) : Response.json(reply)
  }
  window.fetch = async (input, init) => {
    const url = typeof input === 'string' ? input : input instanceof URL ? input.href : input.url
    if (url === '/api/intake/safety-posture') return Response.json({ elevate_safety_line: elevated })
    if (url === '/api/reports' && init?.method === 'POST' && reportReplies.length) {
      return response(reportReplies.shift()!)
    }
    if (url === `/api/reports/${REPORT_ID}/deflection-rendered` && init?.method === 'POST' && sealReplies.length) {
      ++sealRequests
      return response(sealReplies.shift()!)
    }
    if (url === '/api/console/session/login' && init?.method === 'POST' && loginReplies.length) {
      return loginReplies.shift()!
    }
    if (selectedCard && Object.hasOwn(SELECTED_CONSOLE_READS, url)) {
      return Response.json(SELECTED_CONSOLE_READS[url])
    }
    if (Object.hasOwn(CONSOLE_READS, url)) {
      if (consoleState === 'degraded' && url !== '/api/console/session/whoami') return Response.json({}, { status: 503 })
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
    if (path === '/') {
      await until(
        () => document.querySelector('#report-status') && !document.querySelector('#intake-emergency-heading'),
        path,
      )
    }
    if (path === '/emergency-help') await until(() => document.querySelector('[data-emergency-help]'), path)
    if (path === '/console') {
      await until(() => {
        const text = document.querySelector('.console')?.textContent ?? ''
        return [
          'No one is unreached',
          'The machine has destroyed nothing',
          'no cards waiting',
          'Nothing waits on this lane',
          'No record requests.',
          'No open appeals.',
          'Serious-event mode',
          'no heartbeat recorded',
        ].every((words) => text.includes(words))
      }, 'signed-in calm console')
    }
    surfaces.push(await scan(path))
  }

  async function freshReport() {
    await router.navigate({ href: '/emergency-help' })
    await until(() => document.querySelector('[data-emergency-help]'), '/emergency-help')
    await router.navigate({ href: '/' })
    await until(() => document.querySelector('#content')
      && (elevated
        ? Boolean(document.querySelector('#intake-emergency-heading'))
        : !document.querySelector('#intake-emergency-heading')), '/')
  }
  const statusContains = (words: string) => document.querySelector('#report-status')?.textContent?.includes(words)

  elevated = true
  await freshReport()
  await until(() => document.querySelector('#intake-emergency-heading'), 'intake guidance elevated')
  surfaces.push(await scan('intake guidance elevated'))
  elevated = false

  await freshReport()
  reportReplies.push('pending')
  await sendReport('#content')
  await until(() => statusContains('Not yet received'), 'report sending')
  surfaces.push(await scan('report sending', { allowDisabledForm: true }))

  await freshReport()
  reportReplies.push('failed')
  await sendReport('#content')
  await until(() => statusContains('We could not confirm that your report was'), 'report failed')
  surfaces.push(await scan('report failed'))

  await freshReport()
  reportReplies.push({ ...admitted, receipt: null, render_token: null })
  await sendReport('#content')
  await until(() => statusContains('Received. Your report is on the record.'), 'report admitted without receipt')
  if (document.querySelector('#contest-why')) throw new Error('A receiptless report shows a contest form.')
  surfaces.push(await scan('report admitted without receipt'))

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
  surfaces.push(await scan('report admitted with receipt'))
  const statusBeforeContest = document.querySelector('#report-status')?.textContent
  await sendReport('#contest-why')
  await until(() => reportReplies.length === 0 && !document.querySelector('#contest-why'), 'contest sending')
  const contestStatus = document.querySelector<HTMLElement>('#report-status')!
  const isStatusActive = document.activeElement === contestStatus
  const statusVisible = visibleAtFocus(contestStatus)
  const pendingContest = {
    statusChanged: contestStatus.textContent !== statusBeforeContest,
    focusRetained: isStatusActive && statusVisible,
    activeTag: document.activeElement?.tagName ?? null,
    activeId: document.activeElement?.id || null,
    isStatusActive,
    statusVisible,
  }
  surfaces.push(await scan('contest sending'))

  const appealReply = { disposition: 'appealed', report_id: REPORT_ID, words: 'A person will look at this fictional appeal.', emergency_redirect: false }
  for (const [name, reply] of [
    ['contest request failed', 'failed'], ['contest reply', appealReply],
  ] as const) {
    await freshReport()
    reportReplies.push(admitted, reply)
    await sendReport('#content')
    await until(() => document.querySelector('#contest-why'), 'report admitted')
    await sendReport('#contest-why')
    if (reply === 'failed') {
      // Both the pinned wording and #445 have this complete retry sentence.
      await until(() => statusContains('Please try again.') && document.querySelector('#contest-why'), name)
    } else {
      await until(() => statusContains(appealReply.words) && !document.querySelector('#contest-why'), name)
    }
    surfaces.push(await scan(name))
  }

  const deflection = () => document.querySelector<HTMLElement>('main.deflection h1')
  for (const [name, reply] of [
    ['deflection queued', { ...admitted, disposition: 'queued', receipt: null, report_id: null, card_id: null, render_token: null }],
    ['deflection without receipt', { ...admitted, receipt: null, render_token: null }],
  ] as const) {
    await freshReport()
    reportReplies.push({ ...reply, emergency_redirect: true })
    await sendReport('#content')
    await until(() => deflection() === document.activeElement, name)
    if (!visibleAtFocus(deflection()!)) throw new Error(`${name}: the focused heading is obscured.`)
    surfaces.push(await scan(name))
  }

  await freshReport()
  reportReplies.push({ ...admitted, emergency_redirect: true })
  sealReplies.push('pending')
  await sendReport('#content')
  await until(() => sealRequests === 1 && deflection() === document.activeElement, 'deflection seal pending')
  if (!visibleAtFocus(deflection()!)) throw new Error('The focused deflection heading is obscured.')
  surfaces.push(await scan('deflection seal pending'))

  await freshReport()
  reportReplies.push({ ...admitted, emergency_redirect: true })
  sealReplies.push('failed', 'pending')
  await sendReport('#content')
  const retry = () => document.querySelector<HTMLButtonElement>('main.deflection [role=status] button')
  await until(() => retry() && !retry()!.disabled, 'deflection seal failed')
  surfaces.push(await scan('deflection seal failed'))
  retry()!.click()
  await until(() => retry()?.disabled && sealRequests === 3, 'deflection seal retrying')
  surfaces.push(await scan('deflection seal retrying'))

  await freshReport()
  reportReplies.push(admitted, { ...appealReply, emergency_redirect: true })
  sealReplies.push({ sealed: true, already_sealed: false })
  await sendReport('#content')
  await until(() => document.querySelector('#contest-why'), 'report admitted')
  await sendReport('#contest-why')
  await until(() => document.querySelector('main.deflection [role=status]')?.textContent?.includes('This guidance was recorded.'), 'appeal deflection confirmed')
  surfaces.push(await scan('appeal deflection confirmed'))

  await freshReport()
  selectedCard = true
  const clearCard = selectCard()
  try {
    await router.navigate({ href: `/console?card=${CARD}` })
    await until(() => {
      const main = document.querySelector('.console')
      const text = main?.textContent ?? ''
      return text.includes(CARD_REPORT)
        && main?.querySelector('.caseroom .draftwell')?.textContent?.includes(CARD_NOTICE)
        && Boolean(main?.querySelector('section[aria-label="What holds this card open"]'))
        && Boolean(main?.querySelector('.lentry'))
        && text.includes('Late completion is not available.')
        && text.includes('no heartbeat recorded')
    }, 'populated console and selected card')
    surfaces.push(await scan('populated console and selected card'))
    // Unmount card-scoped panels before clearing selectedCard fixtures so no
    // card read can race against selectedCard=false during route teardown.
    await router.navigate({ href: '/emergency-help' })
    await until(() => document.querySelector('[data-emergency-help]'), '/emergency-help')
  } finally {
    selectedCard = false
    clearCard()
  }

  let retiredFocus: {
    activeTag: string | null
    visibleCampusLink: boolean
    isCampusActive: boolean
    campusVisible: boolean
  } | null = null
  for (const state of ['out', 'degraded'] as const) {
    await freshReport()
    consoleState = state
    await router.navigate({ href: '/console' })
    if (state === 'out') {
      await until(() => document.querySelector('.console .signin form'), '/console out')
    } else {
      await until(() => {
        const text = document.querySelector('.console')?.textContent ?? ''
        return [
          'the last inch could not be read from this seat',
          'what the machine destroyed could not be read from this seat',
          'the queue could not be read',
          'the dispatch lane could not be read',
          'Record requests could not be read.',
          'Open appeals could not be read from this seat.',
          'Beat alarm',
          'Serious-event mode',
        ].every((words) => text.includes(words))
      }, '/console degraded')
    }
    surfaces.push(await scan(`/console ${state}`))
    if (state === 'out') {
      const handle = document.querySelector<HTMLInputElement>('#op-handle')!
      const password = document.querySelector<HTMLInputElement>('#op-password')!
      const login = handle.form?.querySelector<HTMLButtonElement>('button[type=submit]')
      if (!login || !password) throw new Error('The signed-out console login is missing.')
      enterText(handle, 'fictional-operator')
      enterText(password, 'fictional-password')
      await until(() => !login.disabled, 'sandbox login ready')
      loginReplies.push(Response.json({}, { status: 401 }), Response.json({}, { status: 410 }))
      login.click()
      await until(() => document.querySelector('.signin [role=status]')?.textContent?.includes('did not match'), 'sandbox sign-in refused')
      surfaces.push(await scan('sandbox sign-in refused'))
      login.focus()
      login.click()
      const start = () => document.querySelector<HTMLAnchorElement>('.signin a[href="/api/console/session/oidc/start"]')
      await until(() => start() && !document.querySelector('.signin form'), 'retired sign-in campus handoff')
      const campus = start()!
      const isCampusActive = document.activeElement === campus
      const campusVisible = visibleAtFocus(campus)
      retiredFocus = {
        activeTag: document.activeElement?.tagName ?? null,
        visibleCampusLink: isCampusActive && campusVisible,
        isCampusActive,
        campusVisible,
      }
      surfaces.push(await scan('retired sign-in campus handoff'))
    }
  }
  await router.navigate({ href: '/fictional-missing-page' })
  await until(() => document.querySelector('[data-standing-safety-fallback]'), 'router not found')
  surfaces.push(await scan('router not found'))
  const previousRoot = router.routeTree.options.component
  const error = new Error('Fictional accessibility render failure')
  try {
    router.routeTree.update({ component: () => { throw error } })
    await router.navigate({ href: '/' })
    await until(() => document.querySelector('[data-standing-safety-fallback] h1')?.textContent
      === 'Something went wrong here', 'registered render error')
    surfaces.push(await scan('registered render error'))
  } finally {
    router.routeTree.update({ component: previousRoot })
  }
  if (reportReplies.length || sealReplies.length || loginReplies.length) {
    throw new Error('An expected fictional response did not reach its route.')
  }
  const colorScheme = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
  return { paths, viewport: window.innerWidth, colorScheme, controls, surfaces, readErrors, pendingContest, retiredFocus }
}

const output = document.querySelector<HTMLOutputElement>('#browser-audit')!
void audit().then(
  (result) => { output.textContent = encodeURIComponent(JSON.stringify(result)) },
  (error: unknown) => { output.textContent = encodeURIComponent(JSON.stringify({ error: String(error) })) },
)

export type BrowserAudit = Awaited<ReturnType<typeof audit>>
