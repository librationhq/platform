// The page as it is built, in Chromium, from a server in this process that can lose the console's file.
import { execFile, spawn } from 'node:child_process'
import { rmSync } from 'node:fs'
import { mkdtemp } from 'node:fs/promises'
import { createServer } from 'node:http'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { setTimeout as delay } from 'node:timers/promises'
import { promisify } from 'node:util'

import { chromiumPlatformArguments } from './a11y.chromium.mjs'

const TYPES = { js: 'text/javascript', css: 'text/css', html: 'text/html' }

/** What `vite build` puts into `dist`: served name and text. In its own process, so that it is the production build. */
export async function builtFiles() {
  const { stdout } = await promisify(execFile)(process.execPath, ['--input-type=module', '-e', `
    import { build } from 'vite'
    const { output } = await build({ logLevel: 'error', build: { write: false } })
    process.stdout.write(JSON.stringify(output.map(file =>
      ['/' + file.fileName, file.code ?? Buffer.from(file.source).toString('utf8')])))`],
  { env: { ...process.env, NODE_ENV: 'production' }, maxBuffer: 64 * 1024 * 1024 })
  return new Map(JSON.parse(stdout))
}

/** Opens `path`. For each request `lost(name, url)` says what goes wrong: `true` is a 404, as after a deploy; `'cut'` ends
 *  the connection without an answer; `'silent'` never answers. A promise holds the answer back. `before` is a script that runs in each document ahead of its own. */
export async function withPage(command, files, path, lost, use, before = '') {
  const asked = []
  const server = createServer(async (request, response) => {
    asked.push(request.url)
    const page = !request.url.startsWith('/api/') && !request.url.startsWith('/assets/')
    const name = page ? '/index.html' : request.url
    const wrong = await lost(name, request.url)
    if (wrong === 'cut') return void request.socket.destroy()
    if (wrong === 'silent') return
    const found = files.has(name) && !wrong
    response.writeHead(found ? 200 : name.startsWith('/api/') ? 401 : 404,
      { 'cache-control': 'no-cache', 'content-type': TYPES[name.split('.').pop()] ?? 'application/json' })
    response.end(found ? files.get(name) : '{}')
  })
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve))
  const directory = await mkdtemp(join(tmpdir(), 'libration-member-download-'))
  const browser = spawn(command, [
    '--headless', ...chromiumPlatformArguments(), '--disable-gpu', '--remote-debugging-port=0', '--no-first-run',
    '--disable-background-networking', '--disable-component-update', '--disable-sync',
    '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1', `--user-data-dir=${directory}`, 'about:blank',
  ], { env: { PATH: process.env.PATH, HOME: directory, TMPDIR: directory }, stdio: ['ignore', 'ignore', 'pipe'] })
  const gone = new Promise(resolve => { browser.once('close', resolve); browser.once('error', resolve) })
  let socket
  try {
    const address = await new Promise((resolve, reject) => {
      let words = ''
      browser.stderr.on('data', (piece) => {
        words += piece
        const line = words.match(/ws:\/\/\S+(?=\s)/)
        if (line) resolve(line[0])
      })
      gone.then(() => reject(new Error(`Chromium did not start: ${words}`)))
    })
    socket = new WebSocket(address)
    await new Promise((resolve, reject) => { socket.onopen = resolve; socket.onerror = reject })
    const waiting = new Map()
    let last = 0
    socket.onmessage = ({ data }) => {
      const { id, result, error } = JSON.parse(data)
      waiting.get(id)?.(error ? { error } : result)
      waiting.delete(id)
    }
    const send = (method, params, sessionId) => new Promise((resolve) => {
      const id = ++last
      waiting.set(id, resolve)
      socket.send(JSON.stringify({ id, method, params, sessionId }))
    })
    const { targetId } = await send('Target.createTarget', { url: 'about:blank' })
    const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true })
    // While a page waits for its next document it may never answer; `until` has to go on without it.
    const evaluate = async expression => (await Promise.race([
      send('Runtime.evaluate', { expression, returnByValue: true }, sessionId), delay(10_000, undefined, { ref: false }),
    ]))?.result?.value
    await send('Page.enable', {}, sessionId)
    await send('Page.addScriptToEvaluateOnNewDocument', { source: before }, sessionId)
    await send('Page.navigate', { url: `http://127.0.0.1:${server.address().port}${path}` }, sessionId)
    return await use({
      asked,
      evaluate,
      /** A person's own mouse, finger or key, or the size of the screen. Does not wait for the page to answer. */
      input: (method, params) => { void send(method, params, sessionId) },
      /** Waits until `expression` holds; an answer lost to a reload is only asked again. */
      async until(expression) {
        for (const end = Date.now() + 15_000; Date.now() < end; await delay(50)) {
          if (await evaluate(expression)) return
        }
        throw new Error(`Never came true: ${expression}\nThe page: ${await evaluate('document.body?.innerText')}`)
      },
    })
  } finally {
    socket?.close()
    browser.kill('SIGKILL')
    await gone
    server.closeAllConnections()
    server.close()
    rmSync(directory, { recursive: true, force: true, maxRetries: 5, retryDelay: 50 })
  }
}
