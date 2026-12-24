// @vitest-environment node
/// <reference types="vite/client" />
import { beforeAll, expect, it } from 'vitest'
import template from '../index.html?raw'
import { findChromium, runChromium } from './a11y.chromium.mjs'

// As in browserDocument, let Vite build with its normal application defaults
// in a clean Node process. The file URL needs an initial route. Set just the
// history, then run the real entry, including its first router load and effects.
const buildSource = `
  import { build } from 'vite'
  const { output } = await build({
    configFile: 'vite.config.ts', configLoader: 'runner', envDir: false, logLevel: 'error',
    plugins: [{
      name: 'continuity-entry',
      resolveId(id) {
        if (id === 'continuity-entry' || id === 'continuity-history') return id
      },
      load(id) {
        if (id === 'continuity-entry') return "import 'continuity-history'; import '/src/main.tsx'"
        if (id === 'continuity-history') return \`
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
      rolldownOptions: { input: 'continuity-entry', output: { format: 'iife', codeSplitting: false } }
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

type Reply = 'admitted' | 'queued' | 'lost' | 'refused' | 'emergency'
type Owner = '911' | 'Campus Safety' | 'standing' | 'selection'

// Runs in the real document. Only Send is clicked. Neither a telephone
// activation nor the duration of a focus gap can be inferred from this test.
async function observe(reply: Reply, owner: Owner, boot: () => void) {
  const output = document.getElementById('browser-audit')!
  const finish = (result: object) => {
    if (!output.textContent) output.textContent = encodeURIComponent(JSON.stringify(result))
  }
  const fail = (error: string) => finish({ error })
  window.addEventListener('error', () => fail('page error'))
  window.addEventListener('unhandledrejection', () => fail('unhandled rejection'))
  document.addEventListener('securitypolicyviolation', () => fail('blocked resource'))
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
  let read = false
  let release: (() => void) | undefined
  window.fetch = (input, init) => {
    if (!read && input === '/api/intake/safety-posture' && (init?.method ?? 'GET') === 'GET' && init?.body == null) {
      read = true
      return Promise.resolve(Response.json({ elevate_safety_line: true }))
    }
    if (!read || release || input !== '/api/reports' || init?.method !== 'POST'
      || init.body !== JSON.stringify({ content_text: words })) {
      fail('unexpected request')
      return Promise.reject(new Error())
    }
    return new Promise<Response>((resolve, reject) => {
      release = () => {
        if (reply === 'lost') return reject(new TypeError())
        if (reply === 'refused') return resolve(Response.json({}, { status: 503 }))
        const admitted = reply === 'admitted'
        resolve(Response.json({
          disposition: admitted ? 'admitted' : 'queued', emergency_redirect: reply === 'emergency',
          card_id: admitted ? 'fictional-card' : null, report_id: admitted ? 'fictional-report' : null,
          receipt: null, render_token: null,
        }))
      }
    })
  }

  let stage = 'startup'
  try {
    boot()
    const guidance = '#root main > .intake-emergency-guidance'
    const ready = () => (window as typeof window & { reportReady(): boolean }).reportReady()
    await until(() => ready() && read && visible(document.querySelector(guidance))
      && visible(document.querySelector('#root main form textarea#content')))
    stage = 'input'
    const field = document.querySelector<HTMLTextAreaElement>('textarea#content')!
    const send = field.form!.querySelector<HTMLButtonElement>('button[type="submit"]')!
    const focused = (control: HTMLElement) => document.activeElement === control
    field.focus()
    if (!focused(field) || field.disabled || !send.disabled) return fail(stage)
    Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value')!.set!.call(field, words)
    field.dispatchEvent(new InputEvent('input', { bubbles: true, inputType: 'insertText', data: words }))
    await until(() => !send.disabled && visible(send))
    send.focus()
    if (!focused(send) || send.innerText !== 'Send report') return fail('send control')
    stage = 'pending report'
    send.click()
    const pending = () => !!release && send.disabled && field.disabled
      && document.querySelector('#report-status strong')?.textContent === 'Not yet received.'
    await until(pending)
    stage = 'chosen number'
    const href = owner === 'Campus Safety' ? 'tel:555-0199' : 'tel:911'
    const start = owner === 'standing' ? '#standing-safety' : guidance
    const link = document.querySelector<HTMLAnchorElement>(start + ' a[href="' + href + '"]')!
    link.focus()
    const selection = document.getSelection()!
    const label = document.querySelector('#standing-safety small')!
    if (owner === 'selection') selection.selectAllChildren(label)
    const selected = () => !selection.isCollapsed && selection.containsNode(label, true)
    await until(() => pending() && ready() && visible(link) && link.tabIndex >= 0
      && focused(link) && selected() === (owner === 'selection'))

    const emergency = reply === 'emergency'
    const failed = reply === 'lost' || reply === 'refused'
    const complete = () => {
      const result = document.querySelector<HTMLElement>(emergency ? 'main.deflection' : '#report-status')
      const expected = emergency ? 'saved but still waiting in line'
        : failed ? 'We could not confirm that your report was received.'
        : reply === 'queued' ? 'Received, and waiting in line.' : 'Received. Your report is on the record.'
      return visible(result) && !!result?.innerText.includes(expected)
    }
    const focus = () => {
      const active = document.activeElement
      if (owner === 'selection') {
        return selected() && (active === document.body || active === link) ? 'kept' : 'selection displaced'
      }
      if (active === document.body) return 'body'
      if (!(active instanceof HTMLAnchorElement) || !visible(active) || active.tabIndex < 0
        || active.getAttribute('href') !== href) return 'missing or different number'
      if (owner === 'standing' || failed) return active === link ? 'kept' : 'left original'
      const scope = emergency ? 'main.deflection' : '#report-status .intake-emergency-guidance'
      return active.closest(scope) ? 'kept' : 'wrong copy'
    }

    // Read synchronously at the first delivery showing her result. Waiting
    // for a frame or for focus itself would allow a late repair to hide loss.
    stage = 'completed reply'
    let first: string | undefined
    const observer = new MutationObserver(() => {
      if (!complete()) return
      first = focus()
      observer.disconnect()
    })
    observer.observe(document.getElementById('root')!, { childList: true, subtree: true, characterData: true })
    if (!release || !pending() || complete()) return fail('reply not held')
    release()
    await until(() => first !== undefined && complete())
    if (!emergency && (field.disabled || field.value !== words)) return fail('draft changed')
    finish({ first, later: focus() })
  } catch {
    fail(stage)
  }
}

const csp = `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; form-action 'none'; base-uri 'none'">`
const entry = '<script type="module" src="/src/main.tsx"></script>'
function page({ code, css }: Build, reply: Reply, owner: Owner) {
  if (!template.includes(entry) || !template.includes('<head>')) throw new Error('Missing shell')
  const script = `(${observe.toString()})(${JSON.stringify(reply)},${JSON.stringify(owner)},() => {
    ${code}
  })`.replace(/<\/script/gi, '<\\/script')
  return template.replace('<head>', () => `<head>${csp}<style>${css}</style>`)
    .replace(entry, () => `<output id="browser-audit" hidden></output><script>${script}</script>`)
}

let command: string
let app: Build
beforeAll(async () => {
  const browser = await findChromium()
  if ('error' in browser) throw new Error('Chromium unavailable for report focus test')
  command = browser.command
  app = await bundle()
}, 60000)

const cases: [Reply, Owner][] = [['emergency', 'standing'], ['queued', 'selection']]
for (const reply of ['admitted', 'queued', 'lost', 'refused', 'emergency'] as const) {
  cases.push([reply, '911'], [reply, 'Campus Safety'])
}

it.each(cases)('report %s · keeps %s from the first observable reply', async (reply, owner) => {
  const result: unknown = await runChromium(command, page(app, reply, owner), 1280)
  if (!result || typeof result !== 'object') throw new Error('Missing report observation')
  if ('error' in result) throw new Error('Invalid observation at ' + result.error)
  expect(result).toEqual({ first: 'kept', later: 'kept' })
}, 60000)
