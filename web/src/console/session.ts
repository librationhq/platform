import { createContext, useCallback, useContext } from 'react'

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
