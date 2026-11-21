import { execFile, spawnSync } from 'node:child_process'
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { promisify } from 'node:util'
import { build } from 'vite'

const execute = promisify(execFile)
const scriptTag = '<script type="module" src="/src/main.tsx"></script>'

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

async function compileBrowserDocument() {
  const entry = fileURLToPath(new URL('./a11y.browser.fixture.ts', import.meta.url))
  const template = await readFile(new URL('../index.html', import.meta.url), 'utf8')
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
  if (!template.includes(scriptTag) || !script || !css) {
    throw new Error('The browser fixture did not bundle the served page, scripts and styles.')
  }
  // All resources are in this one document. It needs no server or listener.
  const csp = `<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:">`
  return template.replace('<head>', () => `<head>${csp}<style>${css.source}</style>`)
    .replace(scriptTag, () => '<output id="browser-audit" hidden></output>'
      + `<script>${script.code.replace(/<\/script/gi, '<\\/script')}</script>`)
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

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  process.stdout.write(await compileBrowserDocument())
}

export async function runChromium(command, html, width) {
  const directory = await mkdtemp(join(tmpdir(), 'libration-wcag-'))
  try {
    const page = join(directory, 'audit.html')
    await writeFile(page, html)
    const { stdout } = await execute(command, [
      '--headless',
      '--no-first-run',
      '--disable-background-networking',
      '--disable-component-update',
      '--disable-sync',
      '--host-resolver-rules=MAP * ~NOTFOUND',
      `--user-data-dir=${join(directory, 'profile')}`,
      `--window-size=${width},900`,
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
