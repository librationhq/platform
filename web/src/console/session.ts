import {
  createContext, createElement, useCallback, useContext, useEffect, useMemo,
  useRef, useState, useSyncExternalStore,
} from 'react'
import type { ReactNode } from 'react'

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

// HER TYPED WORDS OUTLIVE A SESSION THAT ENDED, AND OUTLIVE LEAVING THE
// CONSOLE'S ROUTE INSIDE THE SAME PAGE, IN MEMORY ONLY (`<SeatMemoryScope>`
// at the router root in `router.tsx`). A reason can hold a person's words, so
// it is never written to browser storage: the router's page scope keeps a map
// in memory, scoped to the seat that typed it, and drops every other seat's
// words when a different seat signs in. When the session ends or she leaves
// `/console` and comes back inside the same page, the act panels unmount; when
// the same seat returns or signs in again, each panel's well is handed back
// what she had typed. Outside `<SeatMemoryScope>` (a standalone shell or test
// render) `useSeatMemory` falls back to component-local refs; outside the
// shell there is no store and `useDraft` is plain component state.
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
// AN ACT IN FLIGHT IS THE SEAT'S, NOT THE FORM'S (issue 941). It was once the
// form's own state, so a panel that read again while an act was pending
// remounted the form ARMED, with her words, and one more hold sent a second
// request in her name (the attacker's probe OWN-3, measured on main). The
// mark lives here, beside her words:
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
//     this slice, so every mount of its act under the page scope stays
//     disarmed until it settles or the page reloads (or the router unmounts),
//     and nothing on screen says the act is pending. Nothing here asks the
//     server whether the act was recorded (issue 941's later slices).
//   * THE PAGE'S MEMORY ONLY: held in `<SeatMemoryScope>` at the router root
//     (`router.tsx`), never written to browser storage and never module-global.
//     It survives leaving `/console` (for example via the standing safety line
//     to `/emergency-help`) and returning inside the same page, and is lost on
//     a page reload or router unmount. Nothing would ever clear a mark that
//     outlived the page. Two tabs, or two independent `<SeatMemoryScope>`
//     trees, share nothing.
type SeatMemoryBacking = {
  words: Map<string, string>
  marks: Map<string, object>
  heard: Set<() => void>
  /** Per-`${seat}|${scope}` monotonic accepted-act epoch so a remounted panel
   *  re-reads when an unmounted mount's in-flight act settles 200 OK. */
  settled: Map<string, number>
  /** Per-`${seat}|${route}` last refusal message so a remounted form displays
   *  refusals from an unmounted mount's in-flight act (cleared on next submit,
   *  edit, sign-in, or seat change). */
  refusals: Map<string, string>
  /** Refusal keys written after a 401 answer (cleared when a fresh `/whoami`
   *  confirms the live session, or on sign-in). */
  authRefusals: Set<string>
  /** Count of current-gen 401 answers awaiting their follow-up `setRefusal`. */
  pendingAuthRefusals: number
  /** Per-`${seat}|${key}` panel flags (e.g. quarantine `overflowed` disposition)
   *  that must survive a route unmount+remount for the same seat. */
  flags: Map<string, boolean>
  /** Monotonic session generation: bumped on session end (`out`), sign-in, or
   *  seat switch — never on route unmount/remount within the same session. */
  sessionGen: number
  lastSeat: string | null
  lastState: SeatLifecycleState | null
  /** Latched when a current-gen act receives 401 while the shell is unmounted
   *  or still in `loading`; flushed once Mount #2 resolves or fails `/whoami`. */
  pendingSessionCheck: { seat: string; gen: number } | null
  /** Currently mounted shell's seat identity and live `askSeam` callback, so a
   *  401 on an unmounted mount's in-flight act invokes the live shell's check. */
  liveSeat: string | null
  onSessionEnd: SessionCheck | null
  sessionOwned: boolean
}

export type SeatLifecycleState = 'loading' | 'in' | 'out' | 'error'

function makeBacking(): SeatMemoryBacking {
  return {
    words: new Map(),
    marks: new Map(),
    heard: new Set(),
    settled: new Map(),
    refusals: new Map(),
    authRefusals: new Set(),
    pendingAuthRefusals: 0,
    flags: new Map(),
    sessionGen: 1,
    lastSeat: null,
    lastState: null,
    pendingSessionCheck: null,
    liveSeat: null,
    onSessionEnd: null,
    sessionOwned: false,
  }
}

function createDraftStore(
  backing: SeatMemoryBacking,
  seat: string,
  gen: number,
): DraftStore {
  const { words, marks, heard, settled, refusals, flags } = backing
  const tell = () => { for (const changed of [...heard]) changed() }
  return {
    get: (key) => words.get(`${seat}|${key}`) || '',
    set: (key, value) => {
      if (value) words.set(`${seat}|${key}`, value)
      else words.delete(`${seat}|${key}`)
      tell()
    },
    sending: (route) => marks.has(`${seat}|${route}`),
    send: (route) => {
      const at = `${seat}|${route}`
      const mine = {}
      refusals.delete(at)
      backing.authRefusals.delete(at)
      marks.set(at, mine)
      tell()
      return () => {
        if (marks.get(at) !== mine) return
        marks.delete(at)
        tell()
      }
    },
    acted: (scope) => settled.get(`${seat}|${scope}`) || 0,
    markActed: (scope) => {
      const at = `${seat}|${scope}`
      settled.set(at, (settled.get(at) || 0) + 1)
      tell()
    },
    refusal: (route) => refusals.get(`${seat}|${route}`) || null,
    setRefusal: (route, message) => {
      // Stale act from an ended session must never poison the live session's
      // DOM with an outdated refusal (ADV-2).
      if (gen !== backing.sessionGen) return
      const at = `${seat}|${route}`
      if (message) {
        refusals.set(at, message)
        if (backing.pendingAuthRefusals > 0) {
          backing.pendingAuthRefusals -= 1
          backing.authRefusals.add(at)
        } else {
          backing.authRefusals.delete(at)
        }
      } else {
        refusals.delete(at)
        backing.authRefusals.delete(at)
      }
      tell()
    },
    flag: (key) => flags.get(`${seat}|${key}`) === true,
    setFlag: (key, value) => {
      const at = `${seat}|${key}`
      if (value) flags.set(at, true)
      else flags.delete(at)
      tell()
    },
    sessionEnded: () => {
      if (!backing.sessionOwned) return false
      // Stale act from an ended session must never trigger a seam check on a
      // newer session (ADV-1).
      if (gen !== backing.sessionGen) return true
      backing.pendingAuthRefusals += 1
      if (backing.liveSeat === seat && backing.onSessionEnd) {
        backing.onSessionEnd()
      } else {
        // Shell is unmounted (/emergency-help) or still in loading: latch so
        // Mount #2 flushes it once /whoami settles (ADV-4A, ADV-4B).
        backing.pendingSessionCheck = { seat, gen }
      }
      return true
    },
    subscribe: (changed) => {
      heard.add(changed)
      return () => { heard.delete(changed) }
    },
  }
}

const SeatMemoryContext = createContext<SeatMemoryBacking | null>(null)

/** Page-scoped backing for `useSeatMemory`, mounted at the router root
 *  (`router.tsx`). Strictly in memory: lost on reload or unmount, never
 *  written to browser storage, and isolated per mounted `<SeatMemoryScope>`. */
export function SeatMemoryScope({ children }: { children: ReactNode }) {
  const backing = useRef<SeatMemoryBacking | null>(null)
  if (backing.current === null) backing.current = makeBacking()
  return createElement(SeatMemoryContext.Provider, { value: backing.current }, children)
}

export type DraftStore = {
  get: (key: string) => string
  set: (key: string, value: string) => void
  /** Whether the act posted to `route` is in flight for this seat. */
  sending: (route: string) => boolean
  /** Marks the act in flight; the returned call clears this mark only. */
  send: (route: string) => () => void
  /** Number of accepted acts recorded for `scope` under this seat. */
  acted: (scope: string) => number
  /** Increments the accepted-act epoch for `scope` under this seat. */
  markActed: (scope: string) => void
  /** Last refusal message for `route` under this seat, or `null`. */
  refusal: (route: string) => string | null
  /** Records or clears the refusal message for `route` under this seat. */
  setRefusal: (route: string, message: string | null) => void
  /** Reads a seat-scoped panel flag (defaults to `false`). */
  flag: (key: string) => boolean
  /** Sets or clears a seat-scoped panel flag. */
  setFlag: (key: string, value: boolean) => void
  /** Invokes the live mounted shell's session-end seam check when a shell owns
   *  this backing. Returns `true` when owned by a shell so the caller does not
   *  invoke a possibly-unmounted fallback closure. */
  sessionEnded: () => boolean
  subscribe: (changed: () => void) => () => void
}

export const Drafts = createContext<DraftStore | null>(null)

/** Page-scoped seat memory (from `<SeatMemoryScope>` in `router.tsx`, or
 *  local refs when rendered standalone outside a scope) for the seat at the
 *  console (`null` while no seat is): lost on reload or router unmount. */
export function useSeatMemory(seat: string | null): DraftStore | null {
  const shared = useContext(SeatMemoryContext)
  const own = useRef<SeatMemoryBacking | null>(null)
  if (own.current === null) own.current = makeBacking()
  const backing = shared ? shared : own.current
  useEffect(() => {
    if (seat === null) return
    const prefix = `${seat}|`
    for (const key of [...backing.words.keys()]) {
      if (!key.startsWith(prefix)) backing.words.delete(key)
    }
    for (const key of [...backing.refusals.keys()]) {
      if (!key.startsWith(prefix)) backing.refusals.delete(key)
    }
    for (const key of [...backing.authRefusals]) {
      if (!key.startsWith(prefix)) backing.authRefusals.delete(key)
    }
    for (const key of [...backing.settled.keys()]) {
      if (!key.startsWith(prefix)) backing.settled.delete(key)
    }
    for (const key of [...backing.flags.keys()]) {
      if (!key.startsWith(prefix)) backing.flags.delete(key)
    }
  }, [seat, backing])
  const gen = backing.sessionGen
  return useMemo<DraftStore | null>(() => {
    if (seat === null) return null
    return createDraftStore(backing, seat, gen)
  }, [seat, backing, gen])
}

/** Shell-level seat memory lifecycle binding (used by `ConsoleShell`). Works
 *  identically inside `<SeatMemoryScope>` (router root) and on standalone
 *  `<ConsoleShell />` renders (using `own.current`), tracking monotonic
 *  `sessionGen`, flushing latched `pendingSessionCheck` checks on remount, and
 *  clearing refusals on sign-in or confirmed `/whoami` (ADV-1..ADV-5). */
export function useSeatSession(
  seat: string | null,
  state: SeatLifecycleState,
  onSessionEnd: SessionCheck,
  onPendingError: () => void,
): {
  drafts: DraftStore | null
  resetForSignIn: () => void
  clearAuthRefusals: () => void
} {
  const shared = useContext(SeatMemoryContext)
  const own = useRef<SeatMemoryBacking | null>(null)
  if (own.current === null) own.current = makeBacking()
  const backing = shared ? shared : own.current

  // Synchronously advance `sessionGen` on real session transitions (idempotent
  // under React StrictMode double-renders), NEVER on route unmount/remount
  // within the same session (`in -> unmounted -> loading -> in`).
  if (state === 'out' && backing.lastState !== 'out') {
    backing.sessionGen += 1
    backing.lastState = 'out'
    backing.pendingAuthRefusals = 0
  } else if (state === 'in' && seat !== null) {
    if (backing.lastSeat !== null && backing.lastSeat !== seat) {
      backing.sessionGen += 1
      backing.pendingSessionCheck = null
      backing.pendingAuthRefusals = 0
    }
    backing.lastSeat = seat
    backing.lastState = 'in'
  } else if (state === 'error') {
    backing.lastState = 'error'
  }
  const gen = backing.sessionGen

  useEffect(() => {
    backing.sessionOwned = true
    if (state === 'in' && seat !== null) {
      backing.liveSeat = seat
      backing.onSessionEnd = onSessionEnd
      const pending = backing.pendingSessionCheck
      if (pending !== null) {
        backing.pendingSessionCheck = null
        if (pending.seat === seat && pending.gen === backing.sessionGen) {
          onSessionEnd()
        }
      }
    } else {
      backing.liveSeat = null
      backing.onSessionEnd = null
      if (
        (state === 'error' || state === 'out')
        && backing.pendingSessionCheck !== null
      ) {
        backing.pendingSessionCheck = null
        onPendingError()
      }
    }
    return () => {
      if (backing.onSessionEnd === onSessionEnd) {
        backing.onSessionEnd = null
        backing.liveSeat = null
      }
    }
  }, [backing, seat, state, onSessionEnd, onPendingError])

  useEffect(() => {
    if (seat === null) return
    const prefix = `${seat}|`
    for (const key of [...backing.words.keys()]) {
      if (!key.startsWith(prefix)) backing.words.delete(key)
    }
    for (const key of [...backing.refusals.keys()]) {
      if (!key.startsWith(prefix)) backing.refusals.delete(key)
    }
    for (const key of [...backing.authRefusals]) {
      if (!key.startsWith(prefix)) backing.authRefusals.delete(key)
    }
    for (const key of [...backing.settled.keys()]) {
      if (!key.startsWith(prefix)) backing.settled.delete(key)
    }
    for (const key of [...backing.flags.keys()]) {
      if (!key.startsWith(prefix)) backing.flags.delete(key)
    }
  }, [seat, backing])

  const drafts = useMemo<DraftStore | null>(() => {
    if (seat === null) return null
    return createDraftStore(backing, seat, gen)
  }, [seat, backing, gen])

  const resetForSignIn = useCallback(() => {
    backing.sessionGen += 1
    backing.pendingSessionCheck = null
    backing.pendingAuthRefusals = 0
    backing.authRefusals.clear()
    if (backing.refusals.size > 0) {
      backing.refusals.clear()
      for (const changed of [...backing.heard]) changed()
    }
  }, [backing])

  const clearAuthRefusals = useCallback(() => {
    backing.pendingAuthRefusals = 0
    if (backing.authRefusals.size === 0) return
    let removed = false
    for (const key of [...backing.authRefusals]) {
      if (backing.refusals.delete(key)) removed = true
    }
    backing.authRefusals.clear()
    if (removed) {
      for (const changed of [...backing.heard]) changed()
    }
  }, [backing])

  return { drafts, resetForSignIn, clearAuthRefusals }
}

/** `[acted, markActed]` for a panel scope (`holds:<cardId>`, `send-posture`,
 *  etc.). Inside `<SeatMemoryScope>` the epoch lives in seat memory so a
 *  remounted panel re-reads when an unmounted mount's in-flight act settles
 *  200 OK; standalone renders fall back to component state. */
export function useActed(scope: string): [number, () => void] {
  const store = useContext(Drafts)
  const [epoch, setEpoch] = useState(() => (store ? store.acted(scope) : 0))
  useEffect(() => {
    if (!store) return
    const follow = () => setEpoch(store.acted(scope))
    follow()
    return store.subscribe(follow)
  }, [store, scope])
  const bump = useCallback(() => {
    if (store) store.markActed(scope)
    else setEpoch((n) => n + 1)
  }, [store, scope])
  return [epoch, bump]
}

/** `[refused, setRefused]` for the act posted to `route`. Inside
 *  `<SeatMemoryScope>` the last refusal lives in seat memory so a remounted
 *  form renders a refusal from an unmounted mount's in-flight act; standalone
 *  renders fall back to component state. */
export function useRefusal(
  route: string,
): [string | null, (message: string | null) => void] {
  const store = useContext(Drafts)
  const [value, setValue] = useState<string | null>(
    () => (store ? store.refusal(route) : null),
  )
  useEffect(() => {
    if (!store) return
    const follow = () => setValue(store.refusal(route))
    follow()
    return store.subscribe(follow)
  }, [store, route])
  const set = useCallback((message: string | null) => {
    if (store) store.setRefusal(route, message)
    else setValue(message)
  }, [store, route])
  return [value, set]
}

/** `[value, setValue]` for a seat-scoped boolean panel flag (such as
 *  Quarantine's `overflowed` disposition note). Inside `<SeatMemoryScope>` it
 *  survives route unmount+remount for the same seat and wipes when another
 *  seat signs in; standalone renders fall back to component state. */
export function useSeatFlag(key: string): [boolean, (value: boolean) => void] {
  const store = useContext(Drafts)
  const [value, setValue] = useState<boolean>(
    () => (store ? store.flag(key) : false),
  )
  useEffect(() => {
    if (!store) return
    const follow = () => setValue(store.flag(key))
    follow()
    return store.subscribe(follow)
  }, [store, key])
  const set = useCallback((next: boolean) => {
    if (store) store.setFlag(key, next)
    else setValue(next)
  }, [store, key])
  return [value, set]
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
  const store = useContext(Drafts)
  return useCallback((r: Response) => {
    if (r.status === 401 && (!store || !store.sessionEnded())) check()
    if (r.ok) for (const set of words) set('')
    return r
  // the setters are this act's own, fixed in number at its call site
  }, [check, store, ...words])
}
