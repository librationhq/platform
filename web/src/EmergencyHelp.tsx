import { Link } from '@tanstack/react-router'
import { SafetyLine } from './SafetyLine'

// The safety-desk handoff surface (§5.8: the handoff channel is
// model-free by design). Static, immediate, no AI in the path.
export function EmergencyHelp() {
  return (
    <main>
      <SafetyLine />
      <h1>If someone may be in danger</h1>
      <p>
        <strong>Call 911 now.</strong> Then, if you can, tell Campus
        Safety: <strong>555-0199 (demo)</strong> — they coordinate with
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
