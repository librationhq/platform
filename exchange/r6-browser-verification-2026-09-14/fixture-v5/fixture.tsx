import React from 'react'
import { createRoot } from 'react-dom/client'
import { Escalations } from '@candidate/Escalations'
import '@candidate/console-tokens.css'
import '@candidate/console-shell.css'

// Browser-only fixture. Every API response below is fictional and local.
// A passing interaction is not evidence of PostgreSQL, SSO, or a real close.
const actor = {
  operator_id: 'cccccccc-0000-4000-8000-000000000001',
  tenant_id: 'dddddddd-0000-4000-8000-000000000001',
  handle: 'example-operator', display_name: 'Example Operator',
  seat: 'Example Campus · Example Operator',
}
const task = {
  task_id: 'bbbbbbbb-0000-4000-8000-000000000001',
  notice_id: 'aaaaaaaa-0000-4000-8000-000000000001',
  member_ref: 'example-member', reason: 'unreached_timeout', high_need: true,
  opened_at: '2026-09-14T08:00:00Z', notice_owner_ref: 'example-owner',
  notice_urgency: 'urgent', notice_harm_correction: false,
  notice_state: 'notice_active',
}
const mode = new URLSearchParams(location.search).get('mode') ?? 'normal'
const commitment = 'a'.repeat(64)
let closed = false
let submittedReason = ''
const requests: string[] = []
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), {
  status, headers: { 'Content-Type': 'application/json' },
})
function record(value: string) {
  requests.push(value)
  const log = document.getElementById('fixture-log')
  if (log) log.textContent = requests.join('\n')
}
window.fetch = async (input, init) => {
  const url = String(input)
  const method = init?.method ?? 'GET'
  record(`${method} ${url}`)
  if (url === '/api/console/session/whoami') return json(actor)
  if (url === '/api/console/escalations') return json({ escalations: closed ? [] : [task] })
  if (url.endsWith('/resolve-review')) {
    const body = JSON.parse(String(init?.body))
    submittedReason = body.reason.trim()
    return json({ task, actor, reason: submittedReason, commitment })
  }
  if (url.endsWith('/resolve')) {
    const body = JSON.parse(String(init?.body))
    if (body.reason !== submittedReason || body.review_commitment !== commitment)
      return json({ detail: 'The fictional request did not match its review.' }, 409)
    if (mode === 'refused') return json({ detail: 'The fictional task changed after review.' }, 409)
    if (closed) return json({ detail: 'The fictional task is already closed.' }, 409)
    closed = true
    if (mode === 'lost-response') throw new TypeError('Fictional response lost after simulated close')
    return json({ task_id: task.task_id, notice_id: task.notice_id,
      member_ref: task.member_ref, reason: task.reason, high_need: task.high_need,
      resolved_by: actor.handle, resolved_at: '2026-09-14T10:00:00Z' })
  }
  throw new Error(`Unexpected fixture request: ${method} ${url}`)
}

function Fixture() {
  return <>
    <aside style={{ padding: 12, background: '#fff', color: '#111', fontFamily: 'sans-serif' }}>
      <strong>Fictional R6 browser fixture — {mode}</strong>
      <p>No provider or database is called. These controls inspect the candidate interface only.</p>
      <nav><a href="/?mode=normal">Normal</a> · <a href="/?mode=refused">Refused</a> · <a href="/?mode=lost-response">Lost response</a></nav>
      <pre id="fixture-log" aria-label="Fictional request log" style={{ whiteSpace: 'pre-wrap', overflowWrap: 'anywhere' }} />
    </aside>
    <main className="console"><Escalations seat={actor} /></main>
  </>
}
createRoot(document.getElementById('root')!).render(<Fixture />)
