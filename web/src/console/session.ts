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

// HER TYPED WORDS OUTLIVE A SESSION THAT ENDED, IN THIS PAGE'S MEMORY ONLY.
// A reason can hold a person's words, so it is never written to browser
// storage: the shell keeps a map in memory, scoped to the seat that typed
// it, and drops every other seat's words when a different seat signs in.
// When the session ends the act panels unmount; when the same seat signs in
// again each panel's well is handed back what she had typed. Outside the
// shell there is no store and this is plain component state.
//
// A KEY NAMES ONE ACT ON ONE ITEM (round three): the item's own id, never a
// position, and the act's direction where one control offers two (the
// freeze switch's throw and lift). A key that changes while the form stands
// reads the new key's words, so words are only ever shown beside the act
// they were typed for.
export type DraftStore = {
  get: (key: string) => string
  set: (key: string, value: string) => void
}

export const Drafts = createContext<DraftStore | null>(null)

export function useDraft(key: string): [string, (value: string) => void] {
  const store = useContext(Drafts)
  const [held, setHeld] = useState(() => ({
    key, value: store ? store.get(key) : '',
  }))
  const value = held.key === key ? held.value : (store ? store.get(key) : '')
  const set = useCallback((next: string) => {
    store?.set(key, next)
    setHeld({ key, value: next })
  }, [store, key])
  return [value, set]
}

// EVERY CONSOLE ACT'S ANSWER PASSES HERE, AND THE ONE RULE FOR HER WORDS
// LIVES HERE (issue 534, rounds two and three). An act hands this hook the
// setters of the drafts it carries, and passes its answer through what it
// returns: `const r = answer(await fetch(...))`.
//   * 401: the act asks the session seam, as every read does. The act still
//     shows its own refusal and is never shown as done; the console never
//     re-sends it.
//   * THE SERVER ACCEPTED THE ACT (`r.ok`): every draft it carried is emptied,
//     there and then. A draft exists to survive a REFUSAL (a 401 and the
//     sign-in after it, a 409, a network failure: anything that leaves the
//     act undone), never the act it was typed for: a box that showed the
//     words just sealed would offer them as unsent, and one more hold would
//     seal a second act in her name that nobody made (round two's blocking
//     finding: an attempt to reach a person, recorded twice). Emptied on the
//     acceptance, not on what follows it: a 200 whose body or whose re-read
//     fails is still an act that happened.
// `test_console_design.py` fails for a `useDraft` setter that its component
// does not hand to its `useAct`.
export function useAct(
  ...words: Array<(value: string) => void>
): (r: Response) => Response {
  const check = useContext(SessionEnds)
  return useCallback((r: Response) => {
    if (r.status === 401) check()
    if (r.ok) for (const set of words) set('')
    return r
  // the setters are this act's own, fixed in number at its call site
  }, [check, ...words])
}
