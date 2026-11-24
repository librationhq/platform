import { createContext, useCallback, useContext, useState } from 'react'

// EVERY CONSOLE READ NEEDS A SEAT — ruling 213 (2026-10-01; issue 534): "Every
// console route requires a witnessed operator session." So a 401 from any
// console read is not one surface's private trouble: it says the session the
// shell believed in may be gone, and the person at the seat must be told and
// taken to sign-in, never left looking at a calm or a blank.
//
// Each read the shell mounts asks through `useConsoleRead()`. On a 401 it
// tells the shell, which asks the session seam itself (whoami) before it ends
// anything: one refused read is a reason to check, the seam is the authority.
// The read still handles its own answer as it always did; the shell's sign-in
// takes its place once the seam confirms.
//
// Outside the shell (a surface rendered on its own, as its own tests do) the
// context is a no-op and the read is a plain fetch.
export type SessionCheck = () => void

export const SessionEnds = createContext<SessionCheck>(() => {})

export function useConsoleRead(): (url: string) => Promise<Response> {
  const check = useContext(SessionEnds)
  return useCallback(
    (url: string) =>
      fetch(url).then((r) => {
        if (r.status === 401) check()
        return r
      }),
    [check],
  )
}

// AN ACT ASKS TOO (round two of issue 534). The console reads on mount and
// after an act, so the way a person meets "my session ended while the
// console was open" is almost always an ACT. Every act checks its own
// answer: `if (r.status === 401) askSeam()`. The act still shows its own
// refusal and is never shown as done; the console never re-sends it.
export function useSessionCheck(): SessionCheck {
  return useContext(SessionEnds)
}

// HER TYPED WORDS OUTLIVE A SESSION THAT ENDED, IN THIS PAGE'S MEMORY ONLY.
// A reason can hold a person's words, so it is never written to browser
// storage: the shell keeps a map in memory, scoped to the seat that typed
// it, and drops every other seat's words when a different seat signs in.
// When the session ends the act panels unmount; when the same seat signs in
// again each panel's well is handed back what she had typed. Outside the
// shell there is no store and this is plain component state.
export type DraftStore = {
  get: (key: string) => string
  set: (key: string, value: string) => void
}

export const Drafts = createContext<DraftStore | null>(null)

export function useDraft(key: string): [string, (value: string) => void] {
  const store = useContext(Drafts)
  const [value, setValue] = useState(() => (store ? store.get(key) : ''))
  const set = useCallback((next: string) => {
    store?.set(key, next)
    setValue(next)
  }, [store, key])
  return [value, set]
}
