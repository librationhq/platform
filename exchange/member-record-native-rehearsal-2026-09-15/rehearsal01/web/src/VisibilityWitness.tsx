import { useEffect, useState } from 'react'

// Rehearsal-only evidence of native visibility transitions. No report/session
// values, event synthesis, focus calls, storage or network requests.
export function VisibilityWitness() {
  const [counts, setCounts] = useState({ hidden: 0, visible: 0 })
  useEffect(() => {
    const observe = (event: Event) => {
      if (!event.isTrusted) return
      const state = document.visibilityState
      if (state !== 'hidden' && state !== 'visible') return
      setCounts(current => ({ ...current, [state]: current[state] + 1 }))
    }
    document.addEventListener('visibilitychange', observe)
    return () => document.removeEventListener('visibilitychange', observe)
  }, [])
  return <output hidden data-rehearsal-visibility="native-events-only"
    data-hidden-transitions={counts.hidden} data-visible-transitions={counts.visible} />
}
