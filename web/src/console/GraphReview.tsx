import { useEffect, useRef, useState } from 'react'
import './graph-review.css'
import { graphSourceExample } from './graph-source-example'

type Section = { id: string; digest: string; page: number }
type Candidate = { candidate_id: string; digest: string; base_release: string;
  run_id: string; run_ms: number; sections: Section[]; diagnostics: string[];
  nodes: unknown[]; edges: unknown[]; sources: unknown[]; source_documents: unknown[];
  diff: { nodes: { id: string; before: unknown; after: unknown }[];
    edges: { key: string; before: unknown; after: unknown }[]; evidence?: { before: unknown; after: unknown } };
  ratifications: { section_id: string; side: string; operator_id: string;
    authority_ref: string; scopes: string[]; valid_until: string;
    principal: string; revoked: boolean; operator_active: boolean; eligible: boolean }[];
  publication?: { release_id: string } }
type Task = { task_id: string; card_id: string; old_release: string; new_release: string;
  kind: string; episode_at: string; changes: { reason?: string; candidate_id?: string; source_refs?: unknown[] };
  can_dispose: boolean; state: string; supersedes_task_id?: string; owner_available: boolean; next_available: boolean;
  deadline: string; owner_operator: string; next_operator: string; escalated: boolean }

async function request(path: string, body?: unknown) {
  const response = await fetch('/api/console/graph' + path, body === undefined ? undefined : {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
  })
  const value = await response.json()
  if (!response.ok) throw new Error(typeof value.detail === 'string' ? value.detail : 'Graph request refused.')
  return value
}

export function GraphReview() {
  const [open, setOpen] = useState(false)
  const [draft, setDraft] = useState('')
  const [candidate, setCandidate] = useState<Candidate | null>(null)
  const [list, setList] = useState<{ candidate_id: string; created_at: string }[]>([])
  const [tasks, setTasks] = useState<Task[]>([])
  const [taskContext, setTaskContext] = useState<{ id: string; value: unknown } | null>(null)
  const [candidateError, setCandidateError] = useState('')
  const [taskError, setTaskError] = useState('')
  const [deferralError, setDeferralError] = useState('')
  const [deferrals, setDeferrals] = useState<unknown[]>([])
  const [taskBusy, setTaskBusy] = useState(false)
  const [reason, setReason] = useState('')
  const [permit, setPermit] = useState('')
  const [taskReason, setTaskReason] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const mounted = useRef(true)
  useEffect(() => { mounted.current = true; return () => { mounted.current = false } }, [])
  const reviewed = candidate?.sections.every(section => {
    const eligible = candidate.ratifications.filter(r => r.section_id === section.id && r.eligible)
    return new Set(eligible.map(r => r.side)).size === 2 && new Set(eligible.map(r => r.operator_id)).size >= 2 && new Set(eligible.map(r => r.principal)).size >= 2
  }) ?? false
  async function refreshCandidates() {
    try {
      const rows = await request('/candidates')
      if (mounted.current) { setList(rows); setCandidateError('') }
    } catch (e) { if (mounted.current) setCandidateError(e instanceof Error ? e.message : 'Candidate access unavailable.') }
  }
  async function refreshTasks() {
    try {
      const pending = await request('/coverage-tasks').catch(e => {
        if (!mounted.current) throw e
        return request('/coverage-oversight')
      })
      if (mounted.current) { setTasks(pending); setTaskError('') }
    } catch (e) { if (mounted.current) setTaskError(e instanceof Error ? e.message : 'Task access unavailable.') }
  }
  async function refreshDeferrals() {
    try {
      const pending = await request('/coverage-deferrals')
      if (mounted.current) { setDeferrals(pending); setDeferralError('') }
    } catch (e) { if (mounted.current) { setDeferrals([]); setDeferralError(e instanceof Error ? e.message : 'Source-watch status unavailable.') } }
  }
  useEffect(() => {
    if (open) { void refreshCandidates(); void refreshTasks(); void refreshDeferrals() }
  }, [open])
  async function act(run: () => Promise<unknown>, select = true) {
    if (busy) return
    setBusy(true); setError('')
    try {
      const result = await run()
      if (!mounted.current) return
      if (select) setCandidate(result as Candidate)
      void refreshCandidates(); void refreshTasks(); void refreshDeferrals()
    } catch (e) { if (mounted.current) setError(e instanceof Error ? e.message : 'Graph operation unavailable.') }
    finally { if (mounted.current) setBusy(false) }
  }
  async function actTask(run: () => Promise<unknown>) {
    if (taskBusy) return
    setTaskBusy(true); setError('')
    try {
      await run()
      if (!mounted.current) return
      await refreshTasks()
      if (mounted.current) void refreshDeferrals()
    } catch (e) { if (mounted.current) setError(e instanceof Error ? e.message : 'Task operation unavailable.') }
    finally { if (mounted.current) setTaskBusy(false) }
  }
  return <section className="graph-review card" aria-labelledby="graph-review-title">
    <h3 id="graph-review-title"><button className="graph-review-toggle" aria-expanded={open} onClick={() => setOpen(!open)}>
      <strong>Graph review</strong>
      <span>Fictional documents · DRAFT operator wording</span>
    </button></h3>
    {error && <p role="status" className="graph-review-error">{error}</p>}
    {open && <div className="graph-review-body">
      {candidateError && <p role="status">Candidate workspace: {candidateError}</p>}
      <p>Publication requires independently provisioned section seats and a candidate-specific authority permit. Two sandbox logins demonstrate software seats.</p>
      <p>Supported typed sections: organization units and desks; service levels and duty schedules; buildings, spaces and assets; shop responsibilities; accessible routes. PDF and free-text extraction are unavailable.</p>
      <p>The bundle contains <code>ontology_release</code> and a <code>documents</code> array. Each document needs a key, revision, supported kind, finite <code>valid_until</code>, and page-labelled sections. The example shows every supported row shape.</p>
      <button disabled={busy} onClick={() => setDraft(JSON.stringify(graphSourceExample, null, 2))}>Use fictional source example</button>
      <label>Typed source documents (JSON bundle)
        <textarea rows={10} value={draft} onChange={e => setDraft(e.target.value)} spellCheck={false} />
      </label>
      <button disabled={busy || !draft.trim()} onClick={() => void act(async () => request('/sources', JSON.parse(draft)))}>Extract a candidate</button>
      <p>To propose document drift, include the previous candidate ID as <code>predecessor</code>. A revision requires fresh section reviews.</p>
      <ul>{list.map(row => <li key={row.candidate_id}><button disabled={busy} onClick={() => void act(() => request(`/candidates/${row.candidate_id}`))}>{row.candidate_id}</button></li>)}</ul>
      {candidate && <article>
        <h4>{candidate.publication ? 'Published fictional release' : 'Candidate · not in force'}</h4>
        <dl><dt>Baseline</dt><dd>{candidate.base_release}</dd><dt>Candidate digest</dt><dd>{candidate.digest}</dd><dt>Extraction run</dt><dd>{candidate.run_id} · {candidate.run_ms} ms</dd></dl>
        <p>{candidate.nodes.length} nodes · {candidate.edges.length} edges · {candidate.sources.length} source documents</p>
        {candidate.diagnostics.length > 0 ? <ul aria-label="Release-blocking diagnostics">{candidate.diagnostics.map((item, i) => <li key={i}>{item}</li>)}</ul> : <p>Structural checks passed. Section review and publication authority are still required.</p>}
        <details><summary>Source documents and exact page provenance</summary><pre>{JSON.stringify(candidate.source_documents, null, 2)}</pre></details>
        <details><summary>Structural-only changes from the pinned baseline</summary>
          <h5>Nodes</h5>{candidate.diff.nodes.length === 0 ? <p>No node changes.</p> : <ul>{candidate.diff.nodes.map(change => <li key={change.id}><strong>{change.id}</strong><pre>{JSON.stringify({ before: change.before, after: change.after }, null, 2)}</pre></li>)}</ul>}
          <h5>Edges</h5>{candidate.diff.edges.length === 0 ? <p>No edge changes.</p> : <ul>{candidate.diff.edges.map(change => <li key={change.key}><strong>{change.key}</strong><pre>{JSON.stringify({ before: change.before, after: change.after }, null, 2)}</pre></li>)}</ul>}
        </details>
        <details><summary>Source and expiry evidence delta</summary><pre>{JSON.stringify(candidate.diff.evidence ?? { after: candidate.source_documents }, null, 2)}</pre></details>
        <details><summary>Extracted graph assertions</summary><pre>{JSON.stringify({ nodes: candidate.nodes, edges: candidate.edges }, null, 2)}</pre></details>
        <label>Review reason<textarea value={reason} onChange={e => setReason(e.target.value)} /></label>
        <ul>{candidate.sections.map(section => <li key={section.id}>
          <strong>{section.id}</strong><p>Page {section.page} · {section.digest}</p>
          <p>Currently eligible sides: {candidate.ratifications.filter(r => r.section_id === section.id && r.eligible).map(r => r.side).join(', ') || 'none'}</p>
          <ul>{candidate.ratifications.filter(r => r.section_id === section.id).map((review, i) => <li key={i}>
            <p>{review.side} · seat {review.operator_id} · {review.eligible ? 'authority currently eligible' : 'historical review; current authority is unavailable'}</p>
            <p>Authority: {review.authority_ref}. Scopes: {review.scopes.join(', ')}. Valid until {review.valid_until}. {review.revoked && 'Revoked.'} {!review.operator_active && 'Seat inactive.'}</p>
          </li>)}</ul>
          <button disabled={busy || !reason.trim() || candidate.diagnostics.length > 0 || !!candidate.publication} onClick={() => void act(() => request(`/candidates/${candidate.candidate_id}/sections/${encodeURIComponent(section.id)}/ratifications`, { candidate_digest: candidate.digest, section_digest: section.digest, reason }))}>Record this seat’s review</button>
        </li>)}</ul>
        {!reviewed && <p>Every section still needs currently eligible campus and Libration review records. Historical signatures alone cannot release this candidate.</p>}
        <label>Provisioned publication permit ID<input value={permit} onChange={e => setPermit(e.target.value)} /></label>
        <button disabled={busy || !permit.trim() || !reviewed || candidate.diagnostics.length > 0 || !!candidate.publication} onClick={() => void act(async () => {
          await request(`/candidates/${candidate.candidate_id}/publish`, { candidate_digest: candidate.digest, permit_id: permit })
          if (!mounted.current) return null
          return request(`/candidates/${candidate.candidate_id}`)
        })}>Publish the reviewed fictional candidate</button>
        <a href={`/api/console/graph/candidates/${candidate.candidate_id}/export`}>Export source, provenance and review records</a>
      </article>}
      <h4>Owned coverage reviews</h4>
      {taskError && <p role="status">Coverage queue: {taskError}</p>}
      <p>Coverage is unknown until reviewed. Existing assessments keep their pinned graph; this queue changes no audience and approves no notice.</p>
      <label>Coverage review disposition reason<textarea value={taskReason} onChange={e => setTaskReason(e.target.value)} /></label>
      <ul>{tasks.map(task => <li key={task.task_id}>
        <h5>Card {task.card_id}</h5>
        <p>{task.kind} · episode {task.episode_at}</p>
        <p>Old release {task.old_release} → new release {task.new_release}</p>
        <p>Cause: {task.changes?.reason ?? 'Changed graph release; proposed coverage remains unknown.'}</p>
        <details><summary>Task-specific changes and source references</summary><pre>{JSON.stringify(task.changes, null, 2)}</pre></details>
        <p>Named owner {task.owner_operator} · {task.owner_available ? 'task authority available' : 'task authority unavailable'}</p>
        <p>Next actor {task.next_operator} · {task.next_available ? 'task authority available' : 'task authority unavailable'}</p>
        <p>Due {task.deadline} {task.escalated && '· escalated to the next named seat'}</p>
        {task.state === 'requires_policy_repair' && <p>Both named task actors are unavailable. An explicit administrative repair policy must transfer this duty with its original clock.</p>}
        {task.supersedes_task_id && <p>Continues duty {task.supersedes_task_id}; the original deadline and cause are preserved.</p>}
        <button disabled={taskBusy || task.can_dispose === false} onClick={() => void actTask(async () => {
          const value = await request(`/coverage-tasks/${task.task_id}/context`)
          if (mounted.current) setTaskContext({ id: task.task_id, value })
          return null
        })}>Review evidence for {task.kind} · {task.task_id}</button>
        {taskContext?.id === task.task_id && <pre aria-label="Owned task review evidence">{JSON.stringify(taskContext.value, null, 2)}</pre>}
        <button disabled={taskBusy || !taskReason.trim() || task.can_dispose === false} onClick={() => void actTask(() => request(`/coverage-tasks/${task.task_id}/disposition`, { reason: taskReason }))}>Record review disposition</button>

      </li>)}</ul>
      {deferralError && <p role="status">Source-watch oversight: {deferralError}</p>}
      {deferrals.length > 0 && <section aria-label="Unassigned source-watch episodes"><h4>Source-watch discovery requires attention</h4><p>These episodes remain unconsumed. No owner or legacy clock has been invented.</p><pre>{JSON.stringify(deferrals, null, 2)}</pre></section>}
    </div>}
  </section>
}
