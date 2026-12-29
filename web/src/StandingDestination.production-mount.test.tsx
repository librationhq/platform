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
      name: 'standing-entry',
      resolveId(id) {
        if (id === 'standing-entry' || id === 'standing-history') return id
      },
      load(id) {
        if (id === 'standing-entry') return "import 'standing-history'; import '/src/main.tsx'"
        if (id === 'standing-history') return \`
          import { createMemoryHistory } from '@tanstack/react-router'
          import { router } from '/src/router'
          const route = document.querySelector('meta[name="initial-route"]').content
          router.update({ history: createMemoryHistory({ initialEntries: [route] }) })
        \`
      }
    }],
    build: {
      write: false, cssCodeSplit: false, modulePreload: false,
      rolldownOptions: { input: 'standing-entry', output: { format: 'iife', codeSplitting: false } }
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
        if (error) return reject(new Error('Standing destination build failed'))
        try { resolve(JSON.parse(stdout)) }
        catch { reject(new Error('Unreadable standing destination build')) }
      },
    )
  })
}

const starts = [
  { route: '/', reply: 'immediate' },
  { route: '/', reply: 'after exposure' },
  { route: '/emergency-help', reply: 'no read' },
] as const
type Startup = typeof starts[number]

// This function runs wholly inside Chromium. No events, navigation or scroll.
// Only fixed categories and measured coordinates leave the page.
async function observe({ route, reply }: Startup, width: number, dark: boolean, scriptFree: string, boot: () => void) {
  const output = document.getElementById('browser-audit')!
  let stage = 'load'
  const finish = (result: object) => {
    if (!output.textContent) output.textContent = encodeURIComponent(JSON.stringify(result))
  }
  const fail = (reason: string) => finish({ error: stage + ' / ' + reason })
  window.addEventListener('error', () => fail('page error'))
  window.addEventListener('unhandledrejection', () => fail('unhandled rejection'))
  document.addEventListener('securitypolicyviolation', () => fail('blocked resource'))
  const stop = (reason: string): never => { fail(reason); throw new Error() }
  const frame = () => new Promise<number>(resolve => requestAnimationFrame(resolve))
  const paint = async () => { await frame(); await frame() }
  const until = async (ready: () => boolean, missing: string) => {
    for (let frames = 0; !ready(); frames++) {
      if (frames === 300) stop(missing)
      await frame()
    }
    await paint()
    if (!ready()) stop(missing)
  }

  const phones = { 'tel:911': '911', 'tel:555-0199': 'Campus Safety', 'tel:555-0100': 'Facilities' }
  const emergency = ['tel:911', 'tel:555-0199'] as const
  const header = [...emergency, '/emergency-help'] as const
  type Destination = keyof typeof phones | '/emergency-help'
  type Point = { x: number; y: number; destination: Destination }
  const name = (destination: Destination) => destination === '/emergency-help' ? 'help' : phones[destination]
  const failures = new Map<string, string>()
  function axis(start: number, end: number) {
    const edge = Math.min(0.125, (end - start) / 2)
    const values = new Set([start + edge, (start + end) / 2, end - edge])
    for (let p = start + 0.5; p < end; p++) values.add(p)
    return values
  }

  // Read the visible instruction leading into this particular number.
  // A contact name elsewhere on the page cannot supply its missing purpose.
  const visible = { checkOpacity: true, checkVisibilityCSS: true }
  function guidanceFor(link: HTMLAnchorElement, destination: keyof typeof phones) {
    const doc = link.ownerDocument
    const scope = link.closest('header,main') ?? doc.body
    const walker = doc.createTreeWalker(scope, NodeFilter.SHOW_TEXT)
    const range = doc.createRange()
    const words: string[] = []
    for (let node = walker.nextNode(); node && !link.contains(node); node = walker.nextNode()) {
      if (!node.parentElement?.checkVisibility(visible) || node.parentElement.closest('[aria-hidden="true"]')) continue
      range.selectNodeContents(node)
      if ([...range.getClientRects()].some(r => r.width > 0 && r.height > 0)) words.push(node.textContent ?? '')
    }
    const instruction = words.join(' ').replace(/\s+/g, ' ').trim()
    const purpose = {
      'tel:911': /(?:^emergency|\bin danger)[?!.,:]? (?:call|dial)$/i,
      'tel:555-0199': /\b(?:call|dial|or) Campus Safety(?: at)?$/i,
      'tel:555-0100': /\b(?:not an emergency|non[- ]?emergency)\b[^.!?]*\b(?:call|dial) Campus Facilities(?: at)?$/i,
    }
    if (!purpose[destination].test(instruction)) stop('missing call guidance for ' + name(destination))
  }

  // Follow every presented copy. A destination may have a single home.
  function positions(doc: Document, initial = false) {
    const permanent: Point[] = []
    const body: Point[] = []
    if (!doc.querySelector('#root main')?.checkVisibility(visible)) stop('missing visible main')
    for (const destination of [...header, 'tel:555-0100'] as const) {
      const links = doc.querySelectorAll<HTMLAnchorElement>('a[href="' + destination + '"]')
      for (const link of links) {
        if (!link.checkVisibility(visible)) continue
        const points = link.closest('body > #standing-safety') ? permanent : body
        const before = points.length
        for (const rect of link.getClientRects()) {
          if (rect.width <= 0 || rect.height <= 0) continue
          const xs = axis(rect.left, rect.right)
          const ys = axis(rect.top, rect.bottom)
          for (const x of xs) for (const y of ys) {
            if (doc.elementFromPoint(x, y)?.closest('a[href]') === link) points.push({ x, y, destination })
          }
        }
        if (points.length === before) continue
        const label = destination === '/emergency-help' ? 'emergency' : destination.slice(4)
        if (link.tabIndex < 0 || !link.innerText.includes(label)
          || link.closest('[inert],[hidden],[aria-hidden="true"]')) stop(name(destination) + ' lacks native access')
        if (initial && destination !== '/emergency-help') guidanceFor(link, destination)
      }
      const inHeader = permanent.some(point => point.destination === destination)
      if (destination !== 'tel:555-0100' && !inHeader) stop('no usable header points for ' + name(destination))
      if (initial && !inHeader && !body.some(point => point.destination === destination)) {
        stop('no usable points for Facilities')
      }
    }
    return { permanent, body }
  }

  function actionAt({ x, y }: Point) {
    const hit = document.elementFromPoint(x, y)?.closest(
      'a[href],button,input,select,textarea,label,summary,[role="button"],[role="link"],[contenteditable="true"]',
    )
    const action = hit instanceof HTMLLabelElement ? hit.control : hit
    if (!action || action.matches(':disabled') || action.closest('[inert]')) return null
    const href = action.getAttribute('href')
    if (href === '/emergency-help') return 'help'
    if (href && Object.hasOwn(phones, href)) return phones[href as keyof typeof phones]
    if (href !== null) return href.startsWith('tel:') ? 'other phone' : 'other link'
    if (hit instanceof HTMLLabelElement) return 'control via label'
    if (action.matches('textarea,input,select')) return 'field'
    return 'control'
  }

  function compare(source: string, points: Point[]) {
    const survivors = new Set<Destination>()
    for (const point of points) {
      const after = actionAt(point)
      const before = name(point.destination)
      if (after === before) survivors.add(point.destination)
      else if (after && point.destination !== '/emergency-help') {
        const key = source + ' → ' + stage + ' / ' + before + ' → ' + after
        if (!failures.has(key)) failures.set(key, point.x.toFixed(3) + ',' + point.y.toFixed(3))
      }
    }
    return survivors
  }

  try {
    await until(() => document.readyState === 'complete', 'incomplete document')
    if (innerWidth !== width || matchMedia('(prefers-color-scheme: dark)').matches !== dark) stop('wrong viewport or theme')
    stage = 'script-free links and guidance'
    const reader = document.createElement('iframe')
    reader.sandbox.add('allow-same-origin')
    reader.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;border:none'
    reader.srcdoc = scriptFree
    const loaded = new Promise<void>(resolve => { reader.onload = () => resolve() })
    document.body.append(reader)
    await loaded
    await paint()
    if (!reader.contentDocument) stop('script-free document unavailable')
    positions(reader.contentDocument!, true)
    reader.remove()

    stage = 'pre-script fallback'
    await paint()
    const initial = positions(document, true)
    const control = compare('header', initial.permanent)
    if (!header.every(dest => control.has(dest))) stop('header control missed a native target')
    function checkStartup() {
      const current = positions(document)
      compare('header', initial.permanent)
      compare('fallback', initial.body)
      return current
    }

    const normal = () => Response.json({ elevate_safety_line: false })
    let read = false
    let release: ((value: Response) => void) | undefined
    window.fetch = (input, init) => {
      if (read) stop('extra request after posture read')
      if (route !== '/' || input !== '/api/intake/safety-posture'
        || (init?.method ?? 'GET') !== 'GET' || init?.body != null) {
        fail('unexpected request')
        return Promise.reject(new Error())
      }
      read = true
      if (reply === 'immediate') return Promise.resolve(normal())
      return new Promise<Response>(resolve => { release = resolve })
    }
    stage = 'mount'
    boot()
    if (route === '/emergency-help') {
      stage = 'mounted help'
      await until(() => !!document.querySelector('#root main[data-emergency-help]'), 'missing help route')
      checkStartup()
    } else {
      const field = '#root main form textarea#content'
      const guidance = '#root main .intake-emergency-guidance'
      stage = 'posture read'
      await until(() => read, 'missing posture read')
      let raised: Point[] = []
      if (reply === 'after exposure') {
        stage = 'unresolved intake'
        await until(() => !!document.querySelector(field) && !!document.querySelector(guidance)?.checkVisibility(visible),
          'missing form or visible elevated guidance')
        // ReportPage arms its 150 ms timer on the first frame. Keep the
        // request pending beyond a painted frame and allow timer delivery.
        const exposed = performance.now()
        const pending = checkStartup()
        raised = [...pending.permanent, ...pending.body]
        while (performance.now() - exposed <= 150) await frame()
        await paint()
        if (!release || !document.querySelector(guidance)) return fail('premature withdrawal')
        release(normal())
      }
      stage = reply === 'immediate' ? 'immediate intake' : 'settled intake'
      await until(() => !!document.querySelector(field) && !document.querySelector(guidance), 'form did not settle')
      if (reply === 'immediate' && [...document.querySelectorAll('[data-posture-layout-hold]')]
        .some(hold => hold.getBoundingClientRect().height > 0)) stop('immediate reply retained posture space')
      checkStartup()
      if (reply === 'after exposure') compare('unresolved intake', raised)
    }
    finish({ complete: stage, remapped: [...failures].map(([change, point]) => change + ' at ' + point) })
  } catch {
    fail('unexpected browser exception')
  }
}

const entry = '<script type="module" src="/src/main.tsx"></script>'
const csp = `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; frame-src about:; form-action 'none'; base-uri 'none'">`

function page({ code, css }: Build, start: Startup, width: number, dark: boolean) {
  if (!template.includes(entry) || !template.includes('<head>') || !code || !css) throw new Error('Missing shell')
  const styled = template.replace('<head>', () => `<head>${csp}<style>${css}</style>`)
  const reading = styled.replace(entry, '')
  const script = `(${observe.toString()})(${JSON.stringify(start)},${width},${dark},${JSON.stringify(reading)},() => {
    ${code}
  })`.replace(/<\/script/gi, '<\\/script')
  return styled
    .replace('<head>', () => `<head><meta name="initial-route" content="${start.route}">`)
    .replace(entry, () => `<output id="browser-audit" hidden></output><script>${script}</script>`)
}

let command: string
let app: Build
beforeAll(async () => {
  const browser = await findChromium()
  if ('error' in browser) throw new Error('Chromium unavailable for standing destination test')
  command = browser.command
  app = await bundle()
}, 60000)

// The first browser of this file may take 60 s to start on a busy runner; every later one has the driver's 30 s.
const FIRST_START_MS = 60000
for (const start of starts) {
  const { route, reply } = start
  for (const width of [320, 640, 1280]) for (const dark of [false, true]) {
    const first = start === starts[0] && width === 320 && !dark
    it(`${route} · ${reply} · ${width}px · ${dark ? 'dark' : 'light'} · startup does not replace a phone with another action`, async () => {
      const result: unknown = await runChromium(command, page(app, start, width, dark), width, dark, first ? { startTimeoutMs: FIRST_START_MS } : {})
      if (!result || typeof result !== 'object') throw new Error('No standing destination audit')
      if ('error' in result) throw new Error(String(result.error))
      if (!('complete' in result) || !('remapped' in result)) throw new Error('Incomplete audit')
      const expected = reply === 'no read' ? 'mounted help' : reply === 'immediate' ? 'immediate intake' : 'settled intake'
      expect(result.complete).toBe(expected)
      expect(result.remapped).toEqual([])
    // A browser that never starts and does not die ends in the driver's words: 60 + 1 + 1 + 25 s, a later one 30 + 1 + 1 + 25.
    }, first ? 120000 : 60000)
  }
}
