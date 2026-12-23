import { Link } from '@tanstack/react-router'

// The safety-desk handoff surface (§5.8: the handoff channel is
// model-free by design). Static, immediate, no AI in the path.
export function EmergencyHelp() {
  return (
    <main data-emergency-help>
      <h1 tabIndex={-1}>If someone may be in danger</h1>
      <p>
        <strong>Call <a href="tel:911">911</a> now.</strong> Then, if you can, tell Campus
        Safety: <strong><a href="tel:555-0199">555-0199 (demo)</a></strong> — they coordinate with
        emergency services on campus.
      </p>
      <p className="dim">
        A person answers those numbers. Nothing on this page — and no AI —
        stands between you and them.
      </p>
      <p>
        <Link to="/">Back to reporting a non-emergency campus issue</Link>
      </p>
    </main>
  )
}
