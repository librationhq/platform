import { execFile, spawnSync } from 'node:child_process'
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { promisify } from 'node:util'
import { build } from 'vite'

const execute = promisify(execFile)
const scriptTag = '<script type="module" src="/src/main.tsx"></script>'
const csp = `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; frame-src 'self' about:">`
const outputTag = '<output id="browser-audit" hidden></output>'

export function findChromium() {
  const required = Boolean(process.env.CI || process.env.LIBRATION_REQUIRE_BROWSER === '1')
  const commands = process.env.CHROME_BIN
    ? [process.env.CHROME_BIN]
    : ['google-chrome', 'chromium', 'chromium-browser']
  for (const command of commands) {
    const result = spawnSync(command, ['--version'], { encoding: 'utf8', timeout: 5000 })
    if (result.status === 0 && /(?:Chrome|Chromium)\s+\d/.test(result.stdout)) {
      return { required, command, version: result.stdout.trim() }
    }
  }
  return { required, error: `Chromium unavailable (tried ${commands.join(', ')})` }
}

async function bundleFixture(entryName) {
  const entry = fileURLToPath(new URL(entryName, import.meta.url))
  const { output: files } = await build({
    configFile: fileURLToPath(new URL('../vite.config.ts', import.meta.url)),
    logLevel: 'error',
    build: {
      write: false,
      cssCodeSplit: false,
      modulePreload: false,
      rolldownOptions: { input: entry, output: { format: 'iife', codeSplitting: false } },
    },
  })
  const script = files.find((file) => file.type === 'chunk' && file.isEntry)
  const css = files.find((file) => file.type === 'asset' && file.fileName.endsWith('.css'))
  if (!script) throw new Error(`No browser script was bundled for ${entryName}.`)
  return { script: `<script>${script.code.replace(/<\/script/gi, '<\\/script')}</script>`, css: css?.source }
}

async function compileBrowserDocument() {
  const template = await readFile(new URL('../index.html', import.meta.url), 'utf8')
  const { script, css } = await bundleFixture('./a11y.browser.fixture.ts')
  if (!template.includes(scriptTag) || !css) throw new Error('The served SPA shell or its styles are missing.')
  // All resources are in this one document. It needs no server or listener.
  return template.replace('<head>', () => `<head>${csp}<style>${css}</style>`)
    .replace(scriptTag, () => outputTag + script)
}

export async function browserDocument() {
  // A fresh process lets Vite select its regular application build defaults.
  const { stdout } = await execute(process.execPath, [fileURLToPath(import.meta.url)], {
    cwd: fileURLToPath(new URL('../', import.meta.url)),
    env: { PATH: process.env.PATH },
    timeout: 15000,
    maxBuffer: 4 * 1024 * 1024,
  })
  return stdout
}

function withinViewport(html, width) {
  const escaped = html.replaceAll('&', '&amp;').replaceAll('"', '&quot;').replaceAll('<', '&lt;')
  return `<!doctype html><html lang="en"><head>${csp}</head><body>${outputTag}
    <iframe title="Fictional viewport" style="width:${width}px;height:780px;border:0" srcdoc="${escaped}"></iframe>
    <script>
      const frame = document.querySelector('iframe')
      const poll = setInterval(() => {
        const result = frame.contentDocument?.querySelector('#browser-audit')?.textContent
        if (result) {
          document.querySelector('#browser-audit').textContent = result
          clearInterval(poll)
        }
      }, 10)
    </script></body></html>`
}

export async function runChromium(command, html, width, dark = false) {
  const directory = await mkdtemp(join(tmpdir(), 'libration-wcag-'))
  try {
    const page = join(directory, 'audit.html')
    // Chromium clamps the headless outer window on some platforms. A
    // browsing context inside it gives the app an exact 320 CSS px viewport.
    await writeFile(page, width < 640 ? withinViewport(html, width) : html)
    const { stdout } = await execute(command, [
      '--headless',
      '--no-first-run',
      '--disable-background-networking',
      '--disable-component-update',
      '--disable-sync',
      ...(dark ? ['--force-dark-mode'] : []),
      '--host-resolver-rules=MAP * ~NOTFOUND',
      `--user-data-dir=${join(directory, 'profile')}`,
      `--window-size=${Math.max(width, 640)},900`,
      '--force-device-scale-factor=1',
      '--disable-background-timer-throttling',
      '--virtual-time-budget=20000',
      '--dump-dom',
      pathToFileURL(page).href,
    ], { timeout: 35000, maxBuffer: 4 * 1024 * 1024 })
    const result = stdout.match(/<output id="browser-audit" hidden="">([^<]+)<\/output>/)?.[1]
    if (!result) throw new Error('Chromium did not return a completed accessibility audit.')
    return JSON.parse(decodeURIComponent(result))
  } finally {
    await rm(directory, { force: true, recursive: true })
  }
}

export async function serverDocument(pages) {
  const { script } = await bundleFixture('./a11y.server.fixture.ts')
  const payload = JSON.stringify(pages).replaceAll('<', '\\u003c')
  return `<!doctype html><html lang="en"><head>${csp}</head><body>${outputTag}
    <script id="server-pages" type="application/json">${payload}</script>${script}</body></html>`
}

async function auditServer(pages) {
  const html = await serverDocument(pages)
  const browser = findChromium()
  if (browser.error) {
    if (browser.required) throw new Error(browser.error)
    return { unavailable: browser.error }
  }
  const report = await runChromium(browser.command, html, 1280)
  if (report.error) throw new Error(report.error)
  const names = Object.keys(pages)
  const expected = names.flatMap((name) => [1280, 320].map((width) => `${name} at ${width}`))
  const actual = report.rows.map((row) => `${row.surface} at ${row.width}`)
  if (JSON.stringify(actual) !== JSON.stringify(expected)) throw new Error('The server page census is incomplete.')
  const failures = report.rows.flatMap((row, i) => [
    ...row.violations.map((issue) => `${actual[i]} violation: ${issue}`),
    ...row.incomplete.map((issue) => `${actual[i]} incomplete: ${issue}`),
    ...row.focus.failures.map((issue) => `${actual[i]} obscured focus: ${issue}`),
    ...(row.horizontalOverflow ? [`${actual[i]} horizontal overflow: ${row.horizontalOverflow}px`] : []),
  ])
  const diagnostics = [browser.version, ...report.rows.map((row, i) =>
    `${actual[i]}: target-size ${row.targetSize}, ${row.focus.targets} focus targets`)].join('\n')
  return { pages: names, failures, diagnostics }
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  if (process.argv[2] === '--server') {
    let input = ''
    for await (const chunk of process.stdin) input += chunk
    process.stdout.write(JSON.stringify(await auditServer(JSON.parse(input))))
  } else {
    process.stdout.write(await compileBrowserDocument())
  }
}
