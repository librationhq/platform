import { Link } from '@tanstack/react-router'

// §5.1a leg (i): every intake surface renders a STANDING 911/campus-safety
// line, always, before any classification — and leg (ii)'s companion: an
// always-present affirmative control that routes to the safety-desk
// handoff regardless of keywords or model state. All contact values are
// the fictional demo register (555-01xx).
export function SafetyLine() {
  return (
    <div className="safety-line" role="note" aria-label="Emergency guidance">
      <strong>Emergency?</strong> Call <strong>911</strong> now, or Campus
      Safety at <strong>555-0199 (demo)</strong>. This page never waits on
      AI for an emergency.{' '}
      <Link to="/emergency-help">Is this an emergency?</Link>
    </div>
  )
}
