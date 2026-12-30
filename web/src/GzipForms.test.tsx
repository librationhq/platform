// @vitest-environment node
import { beforeAll, describe, expect, it } from 'vitest'

// The server sends `<name>.gz` in the place of a script or style, and only when the name ends in the build's hash and
// the form has its file's date to the second (packages/spine/api/asset_delivery.py). A build that makes them otherwise
// sends everything uncompressed, and nobody would see it. As in StandingDestination.production-mount.test.tsx: Vite's
// own build, in a clean Node process.
const source = `
  import { mkdtempSync, readdirSync, readFileSync, rmSync, statSync } from 'node:fs'
  import { tmpdir } from 'node:os'
  import { join } from 'node:path'
  import { gunzipSync } from 'node:zlib'
  import { build } from 'vite'
  const outDir = mkdtempSync(join(tmpdir(), 'gzip-forms-'))
  try {
    await build({
      configFile: 'vite.config.ts', envDir: false, logLevel: 'error', build: { outDir, emptyOutDir: true },
    })
    const assets = join(outDir, 'assets'), names = readdirSync(assets)
    const read = name => readFileSync(join(assets, name)), date = name => statSync(join(assets, name)).mtimeMs
    process.stdout.write(JSON.stringify(names.filter(name => !name.endsWith('.gz')).map(name => ({
      name,
      whole: names.includes(name + '.gz') && gunzipSync(read(name + '.gz')).equals(read(name)),
      dated: names.includes(name + '.gz') && date(name + '.gz') === Math.floor(date(name) / 1000) * 1000,
    }))))
  } finally {
    rmSync(outDir, { recursive: true, force: true })
  }
`

// The step alone, on files a build does not have on demand: dated in the last nanosecond of a second, and of sizes at
// which gzip saves bytes, saves none (one has a form of exactly its size) or adds some. Beside each lies the form of an
// older build with the same date, so the server would take it.
const step = `
  import { execFileSync } from 'node:child_process'
  import { existsSync, mkdtempSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs'
  import { tmpdir } from 'node:os'
  import { join } from 'node:path'
  import { gunzipSync, gzipSync } from 'node:zlib'
  import { loadConfigFromFile } from 'vite'
  const { config } = await loadConfigFromFile({ command: 'build', mode: 'production' }, 'vite.config.ts')
  const dir = mkdtempSync(join(tmpdir(), 'gzip-forms-'))
  try {
    const bundle = Object.fromEntries(Array.from({ length: 60 }, (_, n) => ['n' + n + '.js', {}]))
    for (const name of Object.keys(bundle)) {
      writeFileSync(join(dir, name), 'let a;' + ' '.repeat(name.slice(1, -3)))
      writeFileSync(join(dir, name + '.gz'), gzipSync('older'))
      execFileSync('touch', ['-d', '2026-11-30T12:00:00.999999999Z', join(dir, name), join(dir, name + '.gz')])
    }
    await config.plugins.flat().find(plugin => plugin.name === 'gzip-forms').writeBundle({ dir }, bundle)
    const nanoseconds = file => String(statSync(file, { bigint: true }).mtimeNs)
    process.stdout.write(JSON.stringify(Object.keys(bundle).map(name => {
      const file = join(dir, name), raw = readFileSync(file), form = existsSync(file + '.gz')
      return {
        saves: raw.length - gzipSync(raw, { level: 9 }).length, form,
        whole: form && gunzipSync(readFileSync(file + '.gz')).equals(raw),
        dates: form ? [nanoseconds(file), nanoseconds(file + '.gz')] : [],
        left: readdirSync(dir).filter(name => !/^n\\d+\\.js(\\.gz)?$/.test(name)),
      }
    })))
  } finally {
    rmSync(dir, { recursive: true, force: true })
  }
`

type NodeRuntime = {
  execPath: string
  env: { PATH?: string }
  getBuiltinModule(name: 'node:child_process'): {
    execFileSync(file: string, args: string[], options: { env: { PATH?: string }; encoding: 'utf8' }): string
  }
}

const run = (script: string) => {
  const runtime = (globalThis as unknown as { process: NodeRuntime }).process
  return JSON.parse(runtime.getBuiltinModule('node:child_process').execFileSync(
    runtime.execPath, ['--input-type=module', '--eval', script],
    { env: { PATH: runtime.env.PATH }, encoding: 'utf8' }))
}

it('writes a whole gzip form with the date of its file beside every script and style', () => {
  const files: { name: string; whole: boolean; dated: boolean }[] = run(source)
  expect(new Set(files.map((file) => file.name.replace(/.*-[\w-]{8}\./, '')))).toEqual(new Set(['js', 'css']))
  expect(files.filter((file) => !file.whole || !file.dated)).toEqual([])
}, 60_000)

describe('the step that writes the forms', () => {
  type Step = { saves: number; form: boolean; whole: boolean; dates: string[]; left: string[] }
  let files: Step[] = []
  beforeAll(() => { files = run(step) }, 60_000)

  it('leaves no form that is not smaller than its file, not even one of an older build', () => {
    expect(files.map((file) => Math.sign(file.saves))).toEqual(expect.arrayContaining([-1, 0, 1]))
    expect(files.filter((file) => file.form !== file.saves > 0 || file.form !== file.whole)).toEqual([])
    expect(files.flatMap((file) => file.left)).toEqual([])
  })

  it('gives file and form the same whole second, in the last nanosecond of it too', () => {
    const second = `${Date.parse('2026-11-30T12:00:00Z') / 1000}000000000`
    expect(new Set(files.flatMap((file) => file.dates))).toEqual(new Set([second]))
  })
})
