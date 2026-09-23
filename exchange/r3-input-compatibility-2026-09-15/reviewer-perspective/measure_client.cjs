// Pure local string/controller probes; every transport is an in-memory stub.
const fs = require('node:fs')
const path = require('node:path')
const vm = require('node:vm')
const root = path.resolve(__dirname, '../../..')
const ts = require(path.join(root, 'web/node_modules/typescript'))
function sourceModule(relative) {
  const source = fs.readFileSync(path.join(root, relative), 'utf8')
  const compiled = ts.transpileModule(source, { compilerOptions: {
    target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.CommonJS,
  } }).outputText
  const exports = {}
  const context = { exports, Response, AbortController, setTimeout, clearTimeout,
    fetch: () => { throw new Error('Unstubbed transport is forbidden in this probe') } }
  vm.runInNewContext(compiled, context, { timeout: 1000 })
  return exports
}
const client = sourceModule('exchange/r3-intake-client-2026-09-15/v4/files/web/src/reportSubmission.ts')
const reason = sourceModule('web/src/console/reason.ts')
const specs = JSON.parse(fs.readFileSync(path.join(__dirname, 'cases.json'), 'utf8'))
function materialize(spec) {
  return spec.parts.map(part => String.fromCodePoint(part.cp).repeat(part.count ?? 1)).join('')
}
const requestId = '00000000-0000-4000-8000-000000000801'
function accepted() {
  return new Response(JSON.stringify({ receipt_id: '00000000-0000-4000-8000-000000000802',
    request_id: requestId, receipt_generation: 'r3-intake-receipt/v1', disposition: 'queued',
    admission_state: 'pending', card_id: null, report_id: null, emergency_redirect: false }),
    { status: 200, headers: { 'Content-Type': 'application/json' } })
}
function invalid() {
  return new Response(JSON.stringify({ detail: [{ type: 'value_error', loc: ['body', 'content_text'] }] }),
    { status: 422, headers: { 'Content-Type': 'application/json' } })
}
async function main() {
  const cases = []
  for (const spec of specs) {
    const text = materialize(spec)
    for (const affirmative of [false, true]) {
      let payload = null
      const owner = client.createReportSubmission(async (_url, init) => {
        payload = JSON.parse(init.body)
        return accepted()
      }, () => requestId)
      owner.edit(text, affirmative)
      await owner.send()
      cases.push({ name: spec.name, affirmative, utf16_units: text.length,
        codepoints: [...text].length, trim_nonempty: !!text.trim(),
        console_visible: reason.hasVisibleCharacter(text),
        client_sent: payload !== null, client_phase: owner.getSnapshot().phase,
        body_empty: payload ? payload.content_text === '' : null,
        body_unchanged: payload ? payload.content_text === text : null })
    }
  }
  const histories = []
  for (const initial of ['422', 'uncertain_then_422']) {
    const bodies = []; let ids = 0
    const owner = client.createReportSubmission(async (_url, init) => {
      bodies.push(init.body)
      if (initial === 'uncertain_then_422' && bodies.length === 1) throw new TypeError('Fictional lost response')
      return invalid()
    }, () => { ids += 1; return requestId })
    owner.edit('\u200b', false)
    await owner.send()
    const afterFirst = owner.getSnapshot().phase
    owner.edit('Fictional visible replacement.', false)
    const editAccepted = owner.getSnapshot().text === 'Fictional visible replacement.'
    await owner.send()
    const beforeSeparate = owner.getSnapshot()
    owner.startAnother()
    histories.push({ initial, after_first: afterFirst, edit_accepted: editAccepted,
      after_second: beforeSeparate.phase, request_retained: beforeSeparate.request !== null,
      id_calls: ids, body_calls: bodies.length, bodies_identical: bodies[0] === bodies[1],
      separate_phase: owner.getSnapshot().phase,
      separate_marks_earlier_unconfirmed: owner.getSnapshot().earlierUnconfirmed })
  }
  process.stdout.write(JSON.stringify({ runtime: { node: process.version, unicode: process.versions.unicode,
    icu: process.versions.icu, typescript: ts.version }, cases, histories }))
}
main().catch(error => { process.stderr.write(String(error)); process.exitCode = 1 })
