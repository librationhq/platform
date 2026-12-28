// @vitest-environment node
import { expect, it } from 'vitest'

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

type NodeRuntime = {
  execPath: string
  env: { PATH?: string }
  getBuiltinModule(name: 'node:child_process'): {
    execFileSync(file: string, args: string[], options: { env: { PATH?: string }; encoding: 'utf8' }): string
  }
}

it('writes a whole gzip form with the date of its file beside every script and style', () => {
  const runtime = (globalThis as unknown as { process: NodeRuntime }).process
  const files: { name: string; whole: boolean; dated: boolean }[] = JSON.parse(
    runtime.getBuiltinModule('node:child_process').execFileSync(
      runtime.execPath, ['--input-type=module', '--eval', source],
      { env: { PATH: runtime.env.PATH }, encoding: 'utf8' }))
  expect(new Set(files.map((file) => file.name.replace(/.*-[\w-]{8}\./, '')))).toEqual(new Set(['js', 'css']))
  expect(files.filter((file) => !file.whole || !file.dated)).toEqual([])
}, 60_000)
