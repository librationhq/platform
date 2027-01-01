// @vitest-environment node
/// <reference types="vite/client" />
// Independent adversarial attack on PR #3888 at 2eee2335 (base 4e8e9985).
// Intended repo-relative path: web/src/ReportCallContinuity.attack-3888.test.tsx
//
// FINDING BLOCKING (life-safety). web/src/ReportPage.tsx:891-897 with :460-468
// and :1280-1289: when /api/intake/safety-posture resolves elevate_safety_line
// false while the member is focused on a telephone link inside
// .intake-emergency-guidance, leaving that link for plain text (or a disabled
// form control) causes React's onBlur to unmount .intake-emergency-guidance
// synchronously before the document focusout microtask runs, so target.isConnected
// is already false and lastCall.current is never cleared. When the pending report
// reply arrives, PR #3888's new useLayoutEffect immediately fires on the stale
// detached link and hijacks focus — skipping <h1 class="deflection"> and leaving
// aria-live unset on an emergency redirect (dropping focus past both 911 links
// onto Campus Safety), or jumping to #standing-safety instead of #report-status
// on an admitted or queued reply.
import { beforeAll, expect, it } from 'vitest'
import template from '../index.html?raw'
import { findChromium, runChromium } from './a11y.chromium.mjs'

const buildSource = `
  import { build } from 'vite'
  const { output } = await build({
    configFile: 'vite.config.ts', configLoader: 'runner', envDir: false, logLevel: 'error',
    plugins: [{
      name: 'attack-entry',
      resolveId(id) {
        if (id === 'attack-entry' || id === 'attack-history') return id
      },
      load(id) {
        if (id === 'attack-entry') return "import 'attack-history'; import '/src/main.tsx'"
        if (id === 'attack-history') return \`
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
      rolldownOptions: { input: 'attack-entry', output: { format: 'iife', codeSplitting: false } }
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

type Reply = 'admitted' | 'queued' | 'emergency'
type Href = 'tel:555-0199' | 'tel:911'

async function observeAfterIntentionalBlur(
  reply: Reply,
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

  const words = 'The fictional north ramp light is out.'
  let releasePosture: (() => void) | undefined
  let releaseReport: (() => void) | undefined

  window.fetch = (input, init) => {
    if (input === '/api/intake/safety-posture' && (init?.method ?? 'GET') === 'GET' && init?.body == null) {
      return new Promise<Response>((resolve) => {
        releasePosture = () => resolve(Response.json({ elevate_safety_line: elevatePosture }))
      })
    }
    if (input === '/api/reports' && init?.method === 'POST'
      && init.body === JSON.stringify({ content_text: words })) {
      return new Promise<Response>((resolve) => {
        releaseReport = () => {
          const admitted = reply === 'admitted'
          resolve(Response.json({
            disposition: admitted ? 'admitted' : 'queued',
            emergency_redirect: reply === 'emergency',
            card_id: admitted ? 'fictional-card' : null,
            report_id: admitted ? 'fictional-report' : null,
            receipt: admitted ? 'fictional-receipt' : null,
            render_token: admitted ? 'fictional-render' : null,
          }))
        }
      })
    }
    fail('unexpected request')
    return Promise.reject(new Error())
  }

  let stage = 'startup'
  try {
    boot()
    const guidanceSel = '#root main > .intake-emergency-guidance'
    const ready = () => (window as typeof window & { reportReady(): boolean }).reportReady()
    await until(() => ready() && !!releasePosture && visible(document.querySelector(guidanceSel))
      && visible(document.querySelector('#root main form textarea#content')))

    stage = 'submit'
    const field = document.querySelector<HTMLTextAreaElement>('textarea#content')!
    const send = field.form!.querySelector<HTMLButtonElement>('button[type="submit"]')!
    field.focus()
    Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value')!.set!.call(field, words)
    field.dispatchEvent(new InputEvent('input', { bubbles: true, inputType: 'insertText', data: words }))
    await until(() => !send.disabled && visible(send))
    send.focus()
    send.click()
    await until(() => !!releaseReport && send.disabled && field.disabled
      && document.querySelector('#report-status strong')?.textContent === 'Not yet received.')

    stage = 'focus guidance link'
    const link = document.querySelector<HTMLAnchorElement>(`${guidanceSel} a[href="${href}"]`)!
    link.focus()
    await until(() => document.activeElement === link && visible(link))

    // Hold posture open until the member has focused the in-form link, then
    // settle posture. When elevatePosture is false, guidance stays mounted
    // solely because guidanceFocused is true.
    stage = 'settle posture'
    releasePosture!()
    await frame()
    await frame()
    await frame()
    if (!document.querySelector(guidanceSel) || document.activeElement !== link) {
      return fail('guidance dropped while focused')
    }

    // The member intentionally leaves the link to plain text (blur with
    // relatedTarget === null, identical to clicking/tapping heading, orientation
    // copy, or disabled form controls while sending).
    stage = 'blur to plain text'
    link.blur()
    await until(() => document.activeElement === document.body
      && (elevatePosture ? !!document.querySelector(guidanceSel) : !document.querySelector(guidanceSel)))

    const emergency = reply === 'emergency'
    const complete = () => {
      const target = document.querySelector<HTMLElement>(emergency ? 'main.deflection' : '#report-status')
      const expected = emergency ? 'saved but still waiting in line'
        : reply === 'queued' ? 'Received, and waiting in line.'
        : 'Received. Your report is on the record.'
      return visible(target) && !!target?.innerText.includes(expected)
    }

    const describeFocus = () => {
      const active = document.activeElement
      if (active === document.body) return 'body'
      if (emergency && active === document.querySelector('main.deflection h1')) return 'deflection-heading'
      if (!emergency && active === document.getElementById('report-status')) return 'report-status'
      if (active instanceof HTMLAnchorElement) {
        const scope = active.closest('#standing-safety') ? 'standing'
          : active.closest('main.deflection') ? 'deflection'
          : active.closest('#report-status') ? 'status' : 'other'
        return `hijacked:${scope}:${active.getAttribute('href')}`
      }
      return active?.tagName ?? 'none'
    }

    stage = 'release report reply'
    let first: string | undefined
    const observer = new MutationObserver(() => {
      if (!complete()) return
      first = describeFocus()
      observer.disconnect()
    })
    observer.observe(document.getElementById('root')!, { childList: true, subtree: true, characterData: true })
    releaseReport!()
    await until(() => first !== undefined && complete())

    const later = describeFocus()
    const deflectionH1AriaLive = document.querySelector('main.deflection h1')?.getAttribute('aria-live') ?? null
    finish({ first, later, deflectionH1AriaLive })
  } catch {
    fail(stage)
  }
}

const csp = `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; form-action 'none'; base-uri 'none'">`
const entry = '<script type="module" src="/src/main.tsx"></script>'
function page({ code, css }: Build, reply: Reply, href: Href, elevatePosture: boolean) {
  if (!template.includes(entry) || !template.includes('<head>')) throw new Error('Missing shell')
  const script = `(${observeAfterIntentionalBlur.toString()})(${JSON.stringify(reply)},${JSON.stringify(href)},${JSON.stringify(elevatePosture)},() => {
    ${code}
  })`.replace(/<\/script/gi, '<\\/script')
  return template.replace('<head>', () => `<head>${csp}<style>${css}</style>`)
    .replace(entry, () => `<output id="browser-audit" hidden></output><script>${script}</script>`)
}

let command: string
let app: Build
beforeAll(async () => {
  const browser = await findChromium()
  if ('error' in browser) throw new Error('Chromium unavailable for report focus attack test')
  command = browser.command
  app = await bundle()
}, 60000)

it.each([
  ['tel:555-0199', 'emergency', 'deflection-heading'],
  ['tel:911', 'emergency', 'deflection-heading'],
  ['tel:555-0199', 'admitted', 'report-status'],
  ['tel:555-0199', 'queued', 'report-status'],
] as [Href, Reply, string][])(
  'after leaving %s in calm-posture guidance for plain text, %s reply does not hijack focus back to a stale phone link',
  async (href, reply, expectedTarget) => {
    const result: unknown = await runChromium(command, page(app, reply, href, false), 1280)
    if (!result || typeof result !== 'object') throw new Error('Missing attack observation')
    if ('error' in result) throw new Error('Invalid observation at ' + result.error)
    expect(result).toEqual({
      first: expect.not.stringMatching(/^hijacked:/),
      later: expectedTarget,
      deflectionH1AriaLive: null,
    })
  },
  60000,
)

// Positive control: when elevate_safety_line stays true so guidance does not
// unmount during blur, the same intentional blur clears lastCall.current and
// the reply focuses the expected target without hijacking.
it.each([
  ['tel:555-0199', 'emergency', 'deflection-heading'],
  ['tel:555-0199', 'admitted', 'report-status'],
] as [Href, Reply, string][])(
  'control: after leaving %s while posture stays elevated, %s reply focuses the expected target',
  async (href, reply, expectedTarget) => {
    const result: unknown = await runChromium(command, page(app, reply, href, true), 1280)
    if (!result || typeof result !== 'object') throw new Error('Missing control observation')
    if ('error' in result) throw new Error('Invalid observation at ' + result.error)
    expect(result).toEqual({
      first: 'body',
      later: expectedTarget,
      deflectionH1AriaLive: null,
    })
  },
  60000,
)
