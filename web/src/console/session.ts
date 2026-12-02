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
//     (Issue 941: on the forms that opt in to NOT KNOWN, below, a request
//     that failed with no answer, or a 5xx, leaves the not-known mark
//     instead, set before this mark clears; her "Offer this again" arms.)
//     A request that never settles is not cleared: there is no timeout in
//     this slice, so every mount of its act under the shell stays disarmed
//     until it settles, the page reloads, or she leaves the console's
//     route, and nothing on screen says the act is pending. Nothing here
//     asks the server whether the act was recorded (issue 941's later
//     slices).
//   * THE SHELL'S MEMORY ONLY: it lives as long as the console's shell is
//     mounted. A reload loses it, as it loses her words, and so does leaving
//     the console's route inside the page and coming back (a new shell
//     starts with none; slice 0b of issue 941 moves it to the page). Nothing
//     would ever clear a mark that outlived the page. Two tabs, or two
//     shells in one page, share nothing.
//
// AN ACT WHOSE ANSWER WAS LOST IS NOT KNOWN (issue 941, the forced cure of
// its web mark). Beside the in-flight mark the memory keeps a NOT-KNOWN
// mark: one act of hers whose request left and whose answer did not tell
// whether it was recorded (see `known` and `useInFlight` below). It is
// kept exactly as the in-flight mark is: keyed by the act's route, scoped
// to the seat, never browser storage, not dropped when another seat signs
// in (her words are; the mark holds none), lost with the page. Only her
// own press of "Offer this again" clears it.
export type DraftStore = {
  get: (key: string) => string
  set: (key: string, value: string) => void
  /** Whether the act posted to `route` is in flight for this seat. */
  sending: (route: string) => boolean
  /** Marks the act in flight; the returned call clears this mark only. */
  send: (route: string) => () => void
  /** The not-known mark of the act at `at` for this seat, or null. */
  doubt: (at: string) => Doubt | null
  /** Sets the act's not-known mark. */
  doubted: (at: string, doubt: Doubt) => void
  /** Clears it: her own "Offer this again", and nothing else. */
  settled: (at: string) => void
  subscribe: (changed: () => void) => () => void
}

/** What a lost answer left: the server's own sentence when a 5xx carried
 *  one (shown whole, never narrowed), else null. */
export type Doubt = { said: string | null }

export const Drafts = createContext<DraftStore | null>(null)

/** The shell's memory for the seat at it (`null` while no seat is): it
 *  lives as long as the shell is mounted. */
export function useSeatMemory(seat: string | null): DraftStore | null {
  const words = useRef(new Map<string, string>())
  const marks = useRef(new Map<string, object>())
  const doubts = useRef(new Map<string, Doubt>())
  const heard = useRef(new Set<() => void>())
  useEffect(() => {
    if (seat === null) return
    for (const key of [...words.current.keys()]) {
      if (!key.startsWith(`${seat}|`)) words.current.delete(key)
    }
  }, [seat])
  return useMemo<DraftStore | null>(() => {
    if (seat === null) return null
    const tell = () => { for (const changed of [...heard.current]) changed() }
    return {
      get: (key) => words.current.get(`${seat}|${key}`) || '',
      set: (key, value) => {
        if (value) words.current.set(`${seat}|${key}`, value)
        else words.current.delete(`${seat}|${key}`)
        tell()
      },
      sending: (route) => marks.current.has(`${seat}|${route}`),
      send: (route) => {
        const at = `${seat}|${route}`
        const mine = {}
        marks.current.set(at, mine)
        tell()
        return () => {
          if (marks.current.get(at) !== mine) return
          marks.current.delete(at)
          tell()
        }
      },
      doubt: (at) => doubts.current.get(`${seat}|${at}`) ?? null,
      doubted: (at, doubt) => {
        doubts.current.set(`${seat}|${at}`, doubt)
        tell()
      },
      settled: (at) => {
        doubts.current.delete(`${seat}|${at}`)
        tell()
      },
      subscribe: (changed) => {
        heard.current.add(changed)
        return () => { heard.current.delete(changed) }
      },
    }
  }, [seat])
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

// AN ANSWER THAT IS LOST IS NOT A REFUSAL (issue 941, the forced cure of
// its web mark). A request that left and came back with no answer (a
// rejected fetch), or with a 5xx, does not say whether the server recorded
// the act: the server may have written it and lost the answer on the way
// back. Shown as a refusal, it left her words armed, and one more hold
// sealed a second act in her name that she never made. So such an answer
// is its own outcome, NOT KNOWN, decided here and nowhere else (`lost`,
// below), and taken only by the act forms that opt in at their own call
// site (`useInFlight(route, at)`): the five acts of the holds panel and the
// six of the dispatch list. Every other form is as it was. A 401 asks the
// session seam and every other 4xx is a refusal, as before; a 2xx is
// accepted, whatever its body. Nothing is ever sent again by itself.
//
// A 5xx's own sentence is still read where every refusal's is, by the
// form's `post` and W-1's typeof rule (`test_console_lexicon.py` pins every
// reader of the field): this hook only knows the fallback that reader shows
// when there is no sentence, and so whether there was one.
export class NotKnown extends Error {
  constructor() {
    super('')
    this.name = 'NotKnown'
  }
}

/** THE ONE RULE: an answer is NOT KNOWN when there is none (`null`: the
 *  request rejected) or it is any 5xx. */
export function notKnown(r: Response | null): boolean {
  return r === null || r.status >= 500
}

// THE DISARM, ONE NAMED PIECE. While an act is not known, its form keeps
// her words and is disabled as while in flight (boxes and hold), until her
// own "Offer this again" arms it. Whether a form may be shown disarmed, and
// for how long, is the founder's question: false here makes not known show
// its sentence and its control over a form that stays armed.
export const NOT_KNOWN_DISARMS = true

/** What an opted-in form reads of its act's not-known mark. */
export type Lost = {
  /** Its request, judged: a rejected fetch throws `NotKnown`; a 5xx is
   *  handed back for the form's reader to throw its refusal, and noted, so
   *  `took` takes that refusal as not known. `fallback` is the form's own,
   *  as its reader spells it. A form that did not opt in gets its answer as
   *  on main. */
  known: (request: Promise<Response>, fallback: string) => Promise<Response>
  /** The mark standing for this act, or null. */
  doubt: Doubt | null
  /** Whether the form is disarmed for it (`NOT_KNOWN_DISARMS`). */
  disarmed: boolean
  /** In the act's own handling of its answer: true, and the mark set, for
   *  an answer `known` judged not known (a 5xx's own sentence kept, its
   *  bare fallback not); false for anything else. Called inside `once`, so
   *  the mark is set before the in-flight mark clears. */
  took: (err: unknown) => boolean
  /** Her "Offer this again": clears the mark; her words stay. */
  again: () => void
}

/** `[inFlight, once, lost]` for the act posted to `route`. `once(send)` marks
 *  the act in flight, runs `send` (the whole act: the request and the
 *  handling of its answer), and clears the mark when `send` settles, however
 *  it settles. While the act is in flight `once` runs nothing at all: a
 *  second hold, from this mount or any other mount under the same shell,
 *  sends nothing. Every form arms on `!inFlight` and disables her boxes on
 *  `inFlight`. A form that passes `at` opts in to NOT KNOWN: its mark is
 *  kept under `at` (the act's route; the assign form, whose route is built
 *  from the card she typed, keeps it under its draft's key, so the mark
 *  outlives her words), and the form also arms on `!lost.disarmed`. */
export function useInFlight(
  route: string, at?: string,
): [boolean, (send: () => Promise<void>) => Promise<void>, Lost] {
  const store = useContext(Drafts)
  // outside the shell (a panel rendered on its own, as its own tests do)
  // there is no shell and so no memory: the mark is this mount's alone
  const [own, setOwn] = useState(false)
  const going = useRef(false)
  const [ownDoubt, setOwnDoubt] = useState<Doubt | null>(null)
  const marked = useSyncExternalStore(
    store ? store.subscribe : NOBODY, () => (store ? store.sending(route) : false))
  const stored = useSyncExternalStore(
    store ? store.subscribe : NOBODY,
    () => (store && at !== undefined ? store.doubt(at) : null))
  const doubt = at === undefined ? null : store ? stored : ownDoubt
  // the refusal a 5xx's reader shows when the 5xx carries no sentence of
  // its own, for the one request this form has out (`once` lets one out)
  const bare = useRef<string | null>(null)
  const known = useCallback(async (request: Promise<Response>, fallback: string) => {
    if (at === undefined) return request
    bare.current = null
    const r = await request.catch(() => null)
    if (r === null) throw new NotKnown()
    if (notKnown(r)) bare.current = `${fallback} (${r.status})`
    return r
  }, [at])
  const took = useCallback((err: unknown) => {
    if (at === undefined) return false
    const five = bare.current
    bare.current = null
    let said: string | null
    if (err instanceof NotKnown) said = null
    else if (five !== null && err instanceof Error) said = err.message === five ? null : err.message
    else return false
    const left: Doubt = { said }
    if (store) store.doubted(at, left)
    else setOwnDoubt(left)
    return true
  }, [store, at])
  const again = useCallback(() => {
    if (at === undefined) return
    if (store) store.settled(at)
    else setOwnDoubt(null)
  }, [store, at])
  const lost = useMemo<Lost>(() => ({
    known, doubt, disarmed: NOT_KNOWN_DISARMS && doubt !== null, took, again,
  }), [known, doubt, took, again])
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
  return [store ? marked : own, once, lost]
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
//     sign-in after it, a 409: an answer that says the act was left
//     undone), never the act it was typed for: a box that showed the
//     words just sealed would offer them as unsent, and one more hold would
//     seal a second act in her name that nobody made (round two's blocking
//     finding: an attempt to reach a person, recorded twice). Emptied on the
//     acceptance, not on what follows it: a 200 whose body or whose re-read
//     fails is still an act that happened.
//   * NO ANSWER, OR A 5xx, IS NEITHER (issue 941): a network failure is
//     not a refusal. It never reaches this hook's answer; on the forms that
//     opt in it is NOT KNOWN (`useInFlight`, above): her words are kept and not
//     emptied, and they are not offered armed until she says so. On every
//     other form it is shown as before.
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
