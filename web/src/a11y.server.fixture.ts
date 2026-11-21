import axe from 'axe-core'
import { auditDocument } from './a11y.browser.scan'

async function auditServerPages() {
  const input = document.querySelector('#server-pages')?.textContent
  if (!input) throw new Error('No server-rendered pages were supplied.')
  const pages: Record<string, string> = JSON.parse(input)
  const rows = []
  for (const [name, html] of Object.entries(pages)) {
    for (const width of [1280, 320]) {
      const frame = document.createElement('iframe')
      frame.title = name
      frame.style.cssText = `display: block; width: ${width}px; height: 780px; border: 0`
      const loaded = new Promise<void>((resolve) => frame.addEventListener('load', () => resolve(), { once: true }))
      frame.srcdoc = html
      document.body.append(frame)
      try {
        await loaded
        const win = frame.contentWindow as (Window & { axe: typeof axe }) | null
        const doc = frame.contentDocument
        if (!doc?.body.textContent?.trim() || win?.innerWidth !== width) {
          throw new Error(`${name}: the server page did not render at ${width} CSS px.`)
        }
        const script = doc.createElement('script')
        script.textContent = axe.source
        doc.body.append(script)
        const requireTargets = doc.querySelector('form') !== null
        rows.push({ width, ...await auditDocument(name, doc, win.axe, requireTargets) })
      } finally {
        frame.remove()
      }
    }
  }
  return rows
}

const output = document.querySelector<HTMLOutputElement>('#browser-audit')!
void auditServerPages().then(
  (rows) => { output.textContent = encodeURIComponent(JSON.stringify({ rows })) },
  (error: unknown) => { output.textContent = encodeURIComponent(JSON.stringify({ error: String(error) })) },
)
