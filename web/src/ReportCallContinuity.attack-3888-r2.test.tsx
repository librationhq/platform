// @vitest-environment node
/// <reference types="vite/client" />
// Independent adversarial Round 2 attack on PR #3888 at 87b9a9da
// (Round 1 head 2eee2335, merge-base 4e8e9985).
// Intended repo-relative path: web/src/ReportCallContinuity.attack-3888-r2.test.tsx
//
// FINDING BLOCKING (life-safety). web/src/ReportPage.tsx:1284-1289 gates the
// Round 2 onBlur cleanup on `state === 'sending'`, even though leaving
// .intake-emergency-guidance under calm posture (!elevateSafetyLineRef.current
// && !responseLatch.current) synchronously unmounts the section before the
// document focusout microtask in EVERY component state ('idle', 'failed',
// 'done', 'sending'). In 'done' (while an appeal is in flight), 'failed' (with
// an earlier appeal in flight or before a pointer retry), and 'idle' (before a
// pointer send), target.isConnected is already false when the focusout microtask
// runs, leaving lastCall.current poisoned on the detached guidance link. A
// subsequent appeal emergency deflection then hijacks focus past both 911 links
// onto Campus Safety (tel:555-0199) with <h1 class="deflection"> unfocused and
// aria-live unset, an ordinary appeal reply hijacks focus to #standing-safety,
// and a pointer submit or retry hijacks focus to #standing-safety and traps it
// there across completion.
import { beforeAll, expect, it } from 'vitest'
import template from '../index.html?raw'
import { findChromium, runChromium } from './a11y.chromium.mjs'

const buildSource = `
  import { build } from 'vite'
  const { output } = await build({
    configFile: 'vite.config.ts', configLoader: 'runner', envDir: false, logLevel: 'error',
    plugins: [{
      name: 'attack-r2-entry',
      resolveId(id) {
        if (id === 'attack-r2-entry' || id === 'attack-r2-history') return id
      },
      load(id) {
        if (id === 'attack-r2-entry') return "import 'attack-r2-history'; import '/src/main.tsx'"
        if (id === 'attack-r2-history') return \`
          import { createMemoryHistory } from '@tanstack/react-router'
          import { router } from '/src/router'
          router.update({ history: createMemoryHistory({ initialEntries: ["/"] }) })
          window.reportReady = () => router.state.status === 'idle' && !router.state.isLoading
            && router.state.resolvedLocation?.pathname === '/'
            && router.state.matches.some(m => router.routesById[m.routeId].fullPath === '/' && m.routeId !== '__root__' && m.status === 'success')
        \`
      }
    }],
    build: {
      write: false, cssCodeSplit: false, modulePreload: false,
      rolldownOptions: { input: 'attack-r2-entry', output: { format: 'iife', codeSplitting: false } }
    }
  })
  const code = output.find(file => file.type === 'chunk' && file.isEntry)?.code
  const css = output.find(file => file.type === 'asset' && file.fileName.endsWith('.css'))?.source
  if (!code || !css) throw new Error('Missing entry or styles')
  process.stdout.write(JSON.stringify({ code, css: Buffer.from(css).toString('utf8') }))
`

type Build = { code: string; css: string }
type NodeRuntime = {
  execPath: string
  env: { PATH?: string }
  getBuiltinModule(name: 'node:child_process'): {
    execFile(file: string, args: string[],
      options: { env: { PATH?: string }; timeout: number; maxBuffer: number; encoding: 'utf8' },
      callback: (error: unknown, stdout: string) => void): void
  }
}

function bundle(): Promise<Build> {
  const runtime = (globalThis as { process?: NodeRuntime }).process
  if (!runtime) throw new Error('Node required for production build')
  return new Promise((resolve, reject) => {
    runtime.getBuiltinModule('node:child_process').execFile(
      runtime.execPath, ['--input-type=module', '--eval', buildSource],
      { env: { PATH: runtime.env.PATH }, timeout: 25000, maxBuffer: 8 * 1024 * 1024, encoding: 'utf8' },
      (error, stdout) => {
        if (error) return reject(new Error('Report build failed'))
        try { resolve(JSON.parse(stdout)) }
        catch { reject(new Error('Unreadable report build')) }
      },
    )
  })
}

type Scenario =
  | 'appeal-emergency'
  | 'appeal-words'
  | 'earlier-appeal-on-failed'
  | 'failed-pointer-retry-emergency'
  | 'idle-pointer-send-admitted'
type Href = 'tel:555-0199' | 'tel:911'

async function observeNonSendingBlur(
  scenario: Scenario,
  href: Href,
  elevatePosture: boolean,
  boot: () => void,
) {
  const output = document.getElementById('browser-audit')!
  const finish = (result: object) => {
    if (!output.textContent) output.textContent = encodeURIComponent(JSON.stringify(result))
  }
  const fail = (error: string) => finish({ error })
  window.addEventListener('error', () => fail('page error'))
  window.addEventListener('unhandledrejection', () => fail('unhandled rejection'))
  document.addEventListener('securitypolicyviolation', () => fail('blocked resource'))

  // Disarm any telephone activation completely.
  document.addEventListener('click', (event) => {
    const anchor = event.target instanceof Element ? event.target.closest('a[href^="tel:"]') : null
    if (anchor) event.preventDefault()
  }, true)

  const frame = () => new Promise<number>(resolve => requestAnimationFrame(resolve))
  const until = async (ready: () => boolean) => {
    for (let n = 0; !ready(); n++) {
      if (n === 300) throw new Error()
      await frame()
    }
    await frame()
    await frame()
    if (!ready()) throw new Error()
  }
  const visible = (el: Element | null) => !!el?.isConnected
    && el.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true })
    && !el.closest('[inert],[hidden],[aria-hidden="true"],[data-urgent-announcement]')
  const setText = (el: HTMLTextAreaElement, value: string) => {
    Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value')!.set!.call(el, value)
    el.dispatchEvent(new InputEvent('input', { bubbles: true, inputType: 'insertText', data: value }))
  }

  type HeldReq = { resolve: (r: Response) => void; reject: (e: Error) => void }
  let releasePosture: (() => void) | undefined
  const reqs: HeldReq[] = []

  window.fetch = (input, init) => {
    const url = String(input)
    if (url === '/api/intake/safety-posture' && (init?.method ?? 'GET') === 'GET' && init?.body == null) {
      return new Promise<Response>((resolve) => {
        releasePosture = () => resolve(Response.json({ elevate_safety_line: elevatePosture }))
      })
    }
    if (url.endsWith('/deflection-rendered')) {
      return Promise.resolve(Response.json({ sealed: true, already_sealed: false }))
    }
    if (url === '/api/reports' && init?.method === 'POST') {
      return new Promise<Response>((resolve, reject) => {
        reqs.push({ resolve, reject })
      })
    }
    fail('unexpected request')
    return Promise.reject(new Error())
  }

  const admitted = (tag: string) => Response.json({
    disposition: 'admitted',
    card_id: `fictional-card-${tag}`,
    report_id: `fictional-report-${tag}`,
    emergency_redirect: false,
    receipt: `fictional-receipt-${tag}`,
    render_token: `fictional-render-${tag}`,
  })
  const queuedEmergency = () => Response.json({
    disposition: 'queued',
    card_id: null,
    report_id: null,
    emergency_redirect: true,
    receipt: null,
    render_token: null,
  })

  const describeFocus = () => {
    const active = document.activeElement
    if (active === document.body) return 'body'
    if (active === document.querySelector('main.deflection h1')) return 'deflection-heading'
    if (active === document.querySelector('section.deflection h2')) return 'secondary-deflection-heading'
    if (active === document.getElementById('report-status')) return 'report-status'
    if (active instanceof HTMLAnchorElement) {
      const scope = active.closest('#standing-safety') ? 'standing'
        : active.closest('main.deflection') ? 'deflection'
        : active.closest('section.deflection') ? 'secondary-deflection'
        : active.closest('#report-status') ? 'status' : 'other'
      return `hijacked:${scope}:${active.getAttribute('href')}`
    }
    return active?.tagName ?? 'none'
  }

  let stage = 'startup'
  try {
    boot()
    const ready = () => (window as typeof window & { reportReady(): boolean }).reportReady()
    const formGuidanceSel = '#root main > .intake-emergency-guidance'
    const statusGuidanceSel = '#report-status .intake-emergency-guidance'
    await until(() => ready() && !!releasePosture
      && visible(document.querySelector(formGuidanceSel))
      && visible(document.querySelector('#root main form textarea#content')))

    const field = () => document.querySelector<HTMLTextAreaElement>('textarea#content')!
    const sendBtn = () => field().form!.querySelector<HTMLButtonElement>('button[type="submit"]')!
    const submitReport = async (words: string) => {
      const idx = reqs.length
      field().focus()
      setText(field(), words)
      await until(() => !sendBtn().disabled && visible(sendBtn()))
      sendBtn().focus()
      sendBtn().click()
      await until(() => reqs.length === idx + 1 && sendBtn().disabled)
      return reqs[idx]
    }
    const submitAppeal = async (why: string) => {
      const idx = reqs.length
      const appealField = document.querySelector<HTMLTextAreaElement>('textarea#contest-why')!
      const appealBtn = appealField.form!.querySelector<HTMLButtonElement>('button[type="submit"]')!
      appealField.focus()
      setText(appealField, why)
      await until(() => !appealBtn.disabled && visible(appealBtn))
      appealBtn.focus()
      appealBtn.click()
      await until(() => reqs.length === idx + 1)
      return reqs[idx]
    }

    const focusThenBlurCalmGuidance = async (guidanceSel: string) => {
      stage = 'focus guidance link'
      const link = document.querySelector<HTMLAnchorElement>(`${guidanceSel} a[href="${href}"]`)!
      link.focus()
      await until(() => document.activeElement === link && visible(link))
      stage = 'settle posture'
      releasePosture!()
      await frame()
      await frame()
      await frame()
      if (!document.querySelector(guidanceSel) || document.activeElement !== link) {
        throw new Error('guidance dropped while focused')
      }
      stage = 'blur to plain text'
      link.blur()
      await until(() => document.activeElement === document.body
        && (elevatePosture ? !!document.querySelector(guidanceSel) : !document.querySelector(guidanceSel)))
    }

    if (scenario === 'appeal-emergency' || scenario === 'appeal-words') {
      stage = 'admit report 1'
      const r1 = await submitReport('The fictional ramp needs repair.')
      r1.resolve(admitted('a'))
      await until(() => !!document.querySelector('textarea#contest-why')
        && visible(document.querySelector(statusGuidanceSel)))
      stage = 'submit appeal'
      const a1 = await submitAppeal('Someone is trapped at the fictional ramp.')
      await focusThenBlurCalmGuidance(statusGuidanceSel)
      stage = 'deliver appeal reply'
      if (scenario === 'appeal-emergency') {
        a1.resolve(Response.json({
          disposition: 'appealed', report_id: 'fictional-report-a', words: null, emergency_redirect: true,
        }))
        await until(() => visible(document.querySelector('main.deflection')))
      } else {
        a1.resolve(Response.json({
          disposition: 'appealed', report_id: 'fictional-report-a',
          words: 'Fictional review received.', mark: 'DRAFT', emergency_redirect: false,
        }))
        await until(() => !!document.querySelector<HTMLElement>('#report-status')?.innerText.includes('Fictional review received.'))
      }
      finish({
        duringSend: null,
        settled: describeFocus(),
        deflectionH1AriaLive: document.querySelector('main.deflection h1')?.getAttribute('aria-live') ?? null,
      })
      return
    }

    if (scenario === 'earlier-appeal-on-failed') {
      stage = 'admit report A'
      const rA = await submitReport('The fictional ramp needs repair.')
      rA.resolve(admitted('a'))
      await until(() => !!document.querySelector('textarea#contest-why'))
      stage = 'appeal report A'
      const aA = await submitAppeal('Someone is trapped at the fictional ramp.')
      stage = 'fail report B'
      const rB = await submitReport('The fictional sink needs repair.')
      rB.resolve(Response.json({}, { status: 503 }))
      await until(() => !!document.querySelector<HTMLElement>('#report-status')?.innerText.includes('could not confirm')
        && visible(document.querySelector(formGuidanceSel)))
      await focusThenBlurCalmGuidance(formGuidanceSel)
      stage = 'deliver earlier appeal emergency'
      aA.resolve(Response.json({
        disposition: 'appealed', report_id: 'fictional-report-a', words: null, emergency_redirect: true,
      }))
      await until(() => visible(document.querySelector('section.deflection')))
      finish({
        duringSend: null,
        settled: describeFocus(),
        deflectionH1AriaLive: null,
      })
      return
    }

    if (scenario === 'failed-pointer-retry-emergency') {
      stage = 'fail report 1'
      const r1 = await submitReport('The fictional ramp needs repair.')
      r1.resolve(Response.json({}, { status: 503 }))
      await until(() => visible(document.querySelector('button.button--retry'))
        && visible(document.querySelector(formGuidanceSel)))
      await focusThenBlurCalmGuidance(formGuidanceSel)
      stage = 'pointer retry'
      const idx = reqs.length
      // Pointer press that does not focus <button> (macOS Safari / Firefox model).
      document.querySelector<HTMLButtonElement>('button.button--retry')!.click()
      await until(() => reqs.length === idx + 1 && sendBtn().disabled)
      const duringSend = describeFocus()
      stage = 'deliver retry emergency'
      reqs[idx].resolve(queuedEmergency())
      await until(() => visible(document.querySelector('main.deflection')))
      finish({
        duringSend,
        settled: describeFocus(),
        deflectionH1AriaLive: document.querySelector('main.deflection h1')?.getAttribute('aria-live') ?? null,
      })
      return
    }

    // scenario === 'idle-pointer-send-admitted'
    stage = 'draft in idle'
    field().focus()
    setText(field(), 'The fictional north ramp light is out.')
    await until(() => !sendBtn().disabled && visible(sendBtn()))
    await focusThenBlurCalmGuidance(formGuidanceSel)
    stage = 'pointer send'
    const idx = reqs.length
    sendBtn().click()
    await until(() => reqs.length === idx + 1 && sendBtn().disabled)
    const duringSend = describeFocus()
    stage = 'deliver admitted'
    reqs[idx].resolve(admitted('idle'))
    await until(() => !!document.querySelector<HTMLElement>('#report-status')?.innerText.includes('Received.'))
    finish({
      duringSend,
      settled: describeFocus(),
      deflectionH1AriaLive: null,
    })
  } catch {
    fail(stage)
  }
}

const csp = `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; form-action 'none'; base-uri 'none'">`
const entry = '<script type="module" src="/src/main.tsx"></script>'
function page({ code, css }: Build, scenario: Scenario, href: Href, elevatePosture: boolean) {
  if (!template.includes(entry) || !template.includes('<head>')) throw new Error('Missing shell')
  const script = `(${observeNonSendingBlur.toString()})(${JSON.stringify(scenario)},${JSON.stringify(href)},${JSON.stringify(elevatePosture)},() => {
    ${code}
  })`.replace(/<\/script/gi, '<\\/script')
  return template.replace('<head>', () => `<head>${csp}<style>${css}</style>`)
    .replace(entry, () => `<output id="browser-audit" hidden></output><script>${script}</script>`)
}

let command: string
let app: Build
beforeAll(async () => {
  const browser = await findChromium()
  if ('error' in browser) throw new Error('Chromium unavailable for Round 2 attack test')
  command = browser.command
  app = await bundle()
}, 60000)

it.each([
  ['appeal-emergency', 'tel:555-0199', null, 'deflection-heading'],
  ['appeal-emergency', 'tel:911', null, 'deflection-heading'],
  ['appeal-words', 'tel:555-0199', null, 'report-status'],
  ['earlier-appeal-on-failed', 'tel:555-0199', null, 'secondary-deflection-heading'],
  ['failed-pointer-retry-emergency', 'tel:555-0199', 'body', 'deflection-heading'],
  ['idle-pointer-send-admitted', 'tel:555-0199', 'body', 'report-status'],
] as [Scenario, Href, string | null, string][])(
  'R2 %s · leaving %s under calm posture outside state === sending does not hijack focus',
  async (scenario, href, expectedDuringSend, expectedSettled) => {
    const result: unknown = await runChromium(command, page(app, scenario, href, false), 1280)
    if (!result || typeof result !== 'object') throw new Error('Missing Round 2 attack observation')
    if ('error' in result) throw new Error('Invalid observation at ' + result.error)
    expect(result).toEqual({
      duringSend: expectedDuringSend,
      settled: expectedSettled,
      deflectionH1AriaLive: null,
    })
  },
  60000,
)

// Positive controls: when posture stays elevated (so onBlur does not unmount
// guidance before the focusout microtask), leaving the link clears
// lastCall.current cleanly and the expected target receives focus.
it.each([
  ['appeal-emergency', 'tel:555-0199', null, 'deflection-heading'],
  ['failed-pointer-retry-emergency', 'tel:555-0199', 'body', 'deflection-heading'],
] as [Scenario, Href, string | null, string][])(
  'R2 control %s · leaving %s while posture stays elevated focuses the expected target',
  async (scenario, href, expectedDuringSend, expectedSettled) => {
    const result: unknown = await runChromium(command, page(app, scenario, href, true), 1280)
    if (!result || typeof result !== 'object') throw new Error('Missing Round 2 control observation')
    if ('error' in result) throw new Error('Invalid observation at ' + result.error)
    expect(result).toEqual({
      duringSend: expectedDuringSend,
      settled: expectedSettled,
      deflectionH1AriaLive: null,
    })
  },
  60000,
)
