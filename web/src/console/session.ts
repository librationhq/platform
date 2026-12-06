import {
  createContext, useCallback, useContext, useEffect, useMemo, useRef, useState,
  useSyncExternalStore,
} from 'react'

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

// HER TYPED WORDS OUTLIVE A SESSION THAT ENDED, IN MEMORY ONLY, FOR AS LONG
// AS THE CONSOLE'S SHELL IS MOUNTED. A reason can hold a person's words, so
// it is never written to browser storage: the shell keeps a map in memory,
// scoped to the seat that typed
// it, and drops every other seat's words when a different seat signs in.
// When the session ends the act panels unmount; when the same seat signs in
// again each panel's well is handed back what she had typed. Outside the
// shell there is no store and this is plain component state.
//
// A KEY NAMES ONE ACT ON ONE ITEM (round three): the item's own id, never a
// position, and the act's direction where one control offers two (the
// freeze switch's throw and lift), so words are shown only beside the act
// they were typed for.
//
// EVERY MOUNT READS THE STORE, NOT A COPY OF IT (issue 941, slice 0). A
// form that remounts while its act is in flight is not the form that sent
// it; when the answer empties her words, the form on screen must show them
// emptied, or it stands armed with words already sealed. So the store is
// one the forms subscribe to, and two mounts of one key show one value.
//
// AN ACT IN FLIGHT IS THE SEAT'S, NOT THE FORM'S (issue 941, slice 0). It
// was the form's own state, so a panel that read again while an act was
// pending remounted the form ARMED, with her words, and one more hold sent
// a second request in her name (the attacker's probe OWN-3, measured on
// main). The mark lives here, beside her words:
//   * KEYED BY THE ACT'S ROUTE, the URL its request is posted to, not by
//     its draft's key: the route names the act the server records (one
//     item, one act), two forms offering one act share it, and the two
//     acknowledgments that keep no draft have a route and no draft key.
//   * SCOPED TO THE SEAT, as her words are: another seat at this console never
//     sees it. Unlike her words it is NOT dropped when another seat signs
//     in: it holds no words, and dropping it would let the first seat, back
//     at the console while her request is still out, send it again. Each mark
//     is cleared only by the request that set it.
//   * SET BEFORE THE REQUEST IS SENT, CLEARED WHEN IT SETTLES: an answer of
//     any kind (accepted, refused, the session ended) or a request that
//     failed with no answer arms the form again, so neither leaves it dead.
//     A request that never settles is not cleared: there is no timeout in
//     this slice, so every mount of its act under the shell stays disarmed
//     until it settles, the page reloads, or she leaves the console's
//     route, and nothing on screen says the act is pending. Nothing here
//     asks the server whether the act was recorded (issue 941's later
//     slices).
//   * THE PAGE'S MEMORY ONLY (issue 941): it lives for the current page's
//     navigation scope (`scope`, the router's history instance), so leaving
//     the console's route inside the same page (e.g. opening emergency
//     guidance from the standing safety line) and coming back keeps both her
//     unsent words and her in-flight marks. A page reload loses it, as does a
//     fresh router history (between tests), and nothing is ever written to
//     browser storage. Outside a router (`scope` absent), it falls back to a
//     shell-local ref so two standalone shells share nothing.
export type DraftStore = {
  get: (key: string) => string
  set: (key: string, value: string) => void
  /** Whether the act posted to `route` is in flight for this seat. */
  sending: (route: string) => boolean
  /** Marks the act in flight; the returned call clears this mark only. */
  send: (route: string) => () => void
  subscribe: (changed: () => void) => () => void
}

export const Drafts = createContext<DraftStore | null>(null)

type SeatMemoryBucket = {
  words: Map<string, string>
  marks: Map<string, object>
  heard: Set<() => void>
}

const pageMemories = new WeakMap<object, SeatMemoryBucket>()

function emptyBucket(): SeatMemoryBucket {
  return { words: new Map(), marks: new Map(), heard: new Set() }
}

/** The page's in-memory seat store (`null` while no seat is): keyed by
 *  `scope` (the router's history) so it outlives `ConsoleShell` unmounting
 *  across in-page navigations and drops cleanly on reload or a fresh history. */
export function useSeatMemory(
  seat: string | null,
  scope?: object | null,
): DraftStore | null {
  const local = useRef<SeatMemoryBucket | null>(null)
  let bucket: SeatMemoryBucket
  if (scope) {
    const existing = pageMemories.get(scope)
    if (existing) {
      bucket = existing
    } else {
      bucket = emptyBucket()
      pageMemories.set(scope, bucket)
    }
  } else {
    if (!local.current) local.current = emptyBucket()
    bucket = local.current
  }
  useEffect(() => {
    if (seat === null) return
    for (const key of [...bucket.words.keys()]) {
      if (!key.startsWith(`${seat}|`)) bucket.words.delete(key)
    }
  }, [seat, bucket])
  return useMemo<DraftStore | null>(() => {
    if (seat === null) return null
    const tell = () => { for (const changed of [...bucket.heard]) changed() }
    return {
      get: (key) => bucket.words.get(`${seat}|${key}`) || '',
      set: (key, value) => {
        if (value) bucket.words.set(`${seat}|${key}`, value)
        else bucket.words.delete(`${seat}|${key}`)
        tell()
      },
      sending: (route) => bucket.marks.has(`${seat}|${route}`),
      send: (route) => {
        const at = `${seat}|${route}`
        const mine = {}
        bucket.marks.set(at, mine)
        tell()
        return () => {
          if (bucket.marks.get(at) !== mine) return
          bucket.marks.delete(at)
          tell()
        }
      },
      subscribe: (changed) => {
        bucket.heard.add(changed)
        return () => { bucket.heard.delete(changed) }
      },
    }
  }, [seat, bucket])
}

const NOBODY = () => () => {}

export function useDraft(key: string): [string, (value: string) => void] {
  const store = useContext(Drafts)
  const [value, setValue] = useState(() => (store ? store.get(key) : ''))
  // A MOUNTED BOX WHOSE KEY CHANGES STARTS EMPTY, as it did before the
  // memory was followed (issue 941, part one). The one form whose key
  // changes while mounted is the freeze switch, flipped by her own
  // accepted act: words stored under the new key were typed on an earlier
  // mount, for a state of the campus that has since ended (an earlier
  // freeze, or the open campus before one), and must not stand, armed,
  // beside the act her own act has just offered. They are not dropped:
  // they stay in the memory, as main kept them, and the box shows them
  // again only where main did, at the form's next mount. A box that merely
  // mounts reads its stored words, and what she types after the change is
  // hers and followed as any other.
  const [shown, setShown] = useState(key)
  const [fresh, setFresh] = useState<string | null>(null)
  if (shown !== key) {
    setShown(key)
    setFresh(key)
    setValue('')
  }
  // what another mount (or an act's answer) writes under this key reaches
  // this one; her own keystrokes are set here at once, so a box she types
  // into never waits on the store to show them. A box that started empty
  // at a key change follows nothing until she types in it.
  useEffect(() => {
    if (!store || fresh === key) return
    const follow = () => setValue(store.get(key))
    follow()
    return store.subscribe(follow)
  }, [store, key, fresh])
  const set = useCallback((next: string) => {
    store?.set(key, next)
    setValue(next)
    setFresh(null)
  }, [store, key])
  return [value, set]
}

/** `[inFlight, once]` for the act posted to `route`. `once(send)` marks the
 *  act in flight, runs `send` (the whole act: the request and the handling
 *  of its answer), and clears the mark when `send` settles, however it
 *  settles. While the act is in flight `once` runs nothing at all: a second
 *  hold, from this mount or any other mount under the same shell, sends
 *  nothing. Every form arms on
 *  `!inFlight` and disables her boxes on `inFlight`. */
export function useInFlight(
  route: string,
): [boolean, (send: () => Promise<void>) => Promise<void>] {
  const store = useContext(Drafts)
  // outside the shell (a panel rendered on its own, as its own tests do)
  // there is no shell and so no memory: the mark is this mount's alone
  const [own, setOwn] = useState(false)
  const going = useRef(false)
  const marked = useSyncExternalStore(
    store ? store.subscribe : NOBODY, () => (store ? store.sending(route) : false))
  const once = useCallback(async (send: () => Promise<void>) => {
    if (store ? store.sending(route) : going.current) return
    const done = store ? store.send(route) : alone()
    function alone() {
      going.current = true
      setOwn(true)
      return () => { going.current = false; setOwn(false) }
    }
    try {
      await send()
    } finally {
      done()
    }
  }, [store, route])
  return [store ? marked : own, once]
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
