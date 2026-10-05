import { SafetyLine } from './SafetyLine'

// Entry navigation is native. The server issues and commits a scoped attempt,
// then serves the usable form before any optional enhancement can run. This
// component never submits to the legacy API, invents a retry identity, or
// derives nonreceipt from a failed fetch/abort.
export function ReportPage() {
  return (
    <main>
      <h1>Report a campus issue</h1>
      <SafetyLine elevated />
      <p>
        Open the reporting form to describe what happened. The form and
        emergency help work without JavaScript or AI.
      </p>
      <p><a href="/report">Open the reporting form</a></p>
      <p>
        If you have already submitted, return to that attempt's receipt.
        Starting here creates a separate report identity; an earlier report
        may already have been received.
      </p>
      <p>
        Browser Back may retain local text, but this service does not promise
        recovery of a cleared draft or missing credentials.
      </p>
    </main>
  )
}
