import {
  Fragment, useCallback, useContext, useEffect, useLayoutEffect, useRef, useState, type ReactNode,
} from 'react'

import './console-tokens.css'
import './console-shell.css'
import { Appeals } from './Appeals'
import { CardNoticeActions } from './CardNoticeActions'
import { CardWorkActions } from './CardWorkActions'
import { CaseRoom } from './CaseRoom'
import { ConsoleHealth } from './ConsoleHealth'
import { Dispatch } from './Dispatch'
import { EmergencyHandoff } from './EmergencyHandoff'
import { Escalations } from './Escalations'
import { createHoldToSignStore, type HoldToSignStore } from './holdToSign'
import { Holds } from './Holds'
import { LateDisposition } from './LateDisposition'
import { Ledger } from './Ledger'
import { OnCallRoster } from './OnCallRoster'
import { Quarantine } from './Quarantine'
import { RecordRequests } from './RecordRequests'
import { Retention } from './Retention'
import { SeriousEvent } from './SeriousEvent'
import { StaleTasks } from './StaleTasks'
import { Storm } from './Storm'
import { hasVisibleCharacter } from './reason'
import {
  authEpochOf, Drafts, SessionEnds, useAct, useActed, useConsoleRead,
  useDraft, useInFlight, useRefusal, useSeatSession,
} from './session'

// THE OPERATOR CONSOLE'S SHELL — pilot arc A · phase 1B, the first React
// surface on the seated law.
//
// The law is `design/console/DESIGN.md`, extracted from the founder's
// locked candidate; every `L<n>` here cites that HTML. It built §6's spine
// and §4's voices and NOTHING MORE — no brief, no case, no act, no
// hold-ring, no freeze face — because §5.8/§11-A7 blocked the gravest
// control on his ruling.
//
// **THAT RULING CAME (R2, 2026-08-12) AND THE FREEZE SWITCH IS HERE**, at
// the foot of the rail's `This seat` card: §5.8 puts it "on its own surface
// reachable from the rail's `Sends` row", and this file owns that row. It is
// the one ACT on this shell; everything else here is still spine and read.
//
// **WHAT THE SHELL IS, EXACTLY** (§6): the two permanent strips above
// everything, the masthead that keeps a name on screen at all times, and
// the frame the screens will land in. Plus the one rail card whose read
// exists today — `This seat`, and of its five drawn rows only `Sends`,
// which `GET /api/console/send-posture` answers.

// **THE SEAT NOW HAS A SESSION, AND §11-A14 IS CLOSED.** §6 says the
// masthead's mono meta carries `campus · time · the named seat`. It used to be
// a HARDCODED fixture ('Meridian Ridge · Tue 20:04 · desk R. Okafor') because
// T0 had no session layer to ask — flagged §11-A14 for exactly this arc. It
// has one now: `packages/spine/api/session.py` establishes an operator session,
// and `GET /api/console/session/whoami` returns the seat the SIGNED session
// resolves to. The masthead's "who is here" stops being a constant and becomes
// the logged-in human, stated by the server (an identity claim about the room
// is not the client's to compose). The `time` component of the old fixture is
// dropped, not faked — this arc has no live clock, and inventing one would be
// the fixture's dishonesty in another form.
//
// When no one is signed in the seat has no name, and DON'T 11 ("no act without
// a name on it") is still met — the room offers the one thing that is NOT an
// act, signing in, and this shell takes no acts at all yet. `ReportPage.tsx`
// names no member at all since issue 504: the member surface's session is
// a separate seam, not this arc's.
type WhoAmI = {
  operator_id: string
  handle: string
  display_name: string
  tenant_id: string
  seat: string
}

// `ended` marks a session the shell had seen that ended while the console
// was open (ruling 213, issue 534): the sign-in then SAYS so, in an alert,
// rather than looking like a first visit.
type SeatState =
  | { at: 'loading' }
  | { at: 'in'; who: WhoAmI; refreshSeq?: number }
  | { at: 'out'; ended?: true }
  | { at: 'error' }

// 2026-09-28 · PR-34: the five gated sibling reads must follow the seat
// already observed by this shell. Retire only their own read/action context,
// ~~never the whole room or its open reads~~ (2026-11-24, ruling 213, issue 534:
// there are no open reads; the shell mounts every read only while a seat
// stands). Existing effect cleanup ignores
// replies from the retired context. Equal identity fields preserve drafts;
// loading/error unmount old facts, so a later return starts a fresh read.
// Signed out still gets each route's existing refusal when this wrapper is
// used on its own; the shell no longer mounts a read signed out. This key
// conveys no authority: the server resolves the cookie on every request.
export function SessionRead({ session, cardId, children }: {
  session: SeatState; cardId?: string; children: ReactNode
}) {
  if (session.at === 'loading' || session.at === 'error') return null
  const identity = session.at === 'in'
    ? [session.who.tenant_id, session.who.operator_id, session.who.handle]
    : null
  return <Fragment key={JSON.stringify([identity, cardId])}>{children}</Fragment>
}

// The masthead label for each state. LOADING renders nothing (§7.2 / §11-A5b:
// materialize when it lands, never a spinner). SIGNED OUT says so plainly — a
// seat with no one at it is a true state, not a blank. ERROR admits the read
// failed rather than showing a name it does not have.
function seatLabel(seat: SeatState): string {
  switch (seat.at) {
    case 'in':
      return seat.who.seat
    case 'out':
      return 'no operator signed in'
    case 'error':
      return 'the seat could not be read'
    case 'loading':
      return ''
  }
}

/** The same seat: the identity fields `SessionRead` keys on. */
function sameSeat(a: WhoAmI, b: WhoAmI): boolean {
  return a.tenant_id === b.tenant_id && a.operator_id === b.operator_id
    && a.handle === b.handle
}

type RecheckHooks = {
  onConfirmed: () => void
  onEnded: (transportError: boolean) => void
  onSwitched: (w: WhoAmI) => void
}

function useSeat(captureCheckSeqRef: { current: () => number }): {
  seat: SeatState; refresh: () => void
  recheck: (asked: SeatState, refused: boolean, hooks?: RecheckHooks) => void
  endFromError: () => void
  endLive: () => void
  switchSeat: (who: WhoAmI) => void
  liveSeatRef: { current: SeatState }
} {
  const [seat, setSeat] = useState<SeatState>({ at: 'loading' })
  const liveSeatRef = useRef<SeatState>(seat)
  liveSeatRef.current = seat
  const refresh = useCallback(() => {
    setSeat({ at: 'loading' })
    const refreshSeq = captureCheckSeqRef.current()
    let live = true
    fetch('/api/console/session/whoami')
      .then((r) => {
        // 401 is the acting-plane guard's flat refusal — no session. It is the
        // ordinary SIGNED-OUT state, not a failure: the masthead shows no name
        // and the room shows the sign-in. Any other non-ok IS a failure.
        if (r.status === 401) return null
        if (!r.ok) throw new Error(r.statusText)
        return r.json()
      })
      .then((w) => {
        if (!live) return
        setSeat(w ? { at: 'in', who: w as WhoAmI, refreshSeq } : { at: 'out' })
      })
      .catch(() => {
        if (live) setSeat({ at: 'error' })
      })
    return () => {
      live = false
    }
  }, [captureCheckSeqRef])
  useEffect(() => refresh(), [refresh])
  // ASK THE SEAM ABOUT ONE SEAT (ruling 213: every console read and act
  // needs the seat). `asked` is the seat the question is about: the seat on
  // screen when the refused read or act was made. Its answer may change THAT
  // seat and no other, so an answer that lands after she signed in again, or
  // after a different seat signed in, changes nothing (round one's blocking
  // finding, and every order of it: two in flight, a different seat, late).
  //   * 401: that session has ended; the room becomes the sign-in, which says
  //     so in an alert.
  //   * a seat that is not `asked`'s (another tab signed in as someone else):
  //     the console shows the seat the cookie carries, as the session change
  //     it is; the room remounts under it.
  //   * no answer (a network failure, a 500), when the server had already
  //     REFUSED for want of a session: the server's refusal is the last word
  //     there is, so the console stops naming her and offers the sign-in. A
  //     look with no refusal behind it (the tab coming back into view) that
  //     fails changes nothing.
  const recheck = useCallback((
    asked: SeatState, refused: boolean, hooks?: RecheckHooks,
  ) => {
    if (asked.at !== 'in') return
    const end = (transportError: boolean) => {
      if (hooks) {
        hooks.onEnded(transportError)
        return
      }
      setSeat((now) => (now === asked ? { at: 'out', ended: true } : now))
    }
    fetch('/api/console/session/whoami')
      .then(async (r) => {
        if (r.status === 401) return end(false)
        if (!r.ok) throw new Error(r.statusText)
        const w = (await r.json()) as WhoAmI
        if (sameSeat(asked.who, w)) {
          if (hooks) hooks.onConfirmed()
          return
        }
        if (hooks) {
          hooks.onSwitched(w)
          return
        }
        setSeat((now) => (now === asked ? { at: 'in', who: w } : now))
      })
      .catch(() => { if (refused) end(true) })
  }, [])
  const endFromError = useCallback(() => {
    setSeat((now) => (now.at === 'error' || (now.at === 'out' && !now.ended)
      ? { at: 'out', ended: true } : now))
  }, [])
  const endLive = useCallback(() => {
    setSeat((now) => (now.at === 'in' || now.at === 'error' || (now.at === 'out' && !now.ended)
      ? { at: 'out', ended: true } : now))
  }, [])
  const switchSeat = useCallback((who: WhoAmI) => {
    setSeat((now) => (now.at === 'in' || now.at === 'error' ? { at: 'in', who } : now))
  }, [])
  return {
    seat, refresh, recheck, endFromError, endLive, switchSeat,
    liveSeatRef,
  }
}

/** THE T1 CROSSING's front door — the exact path `session.py` names inside its
 *  own retirement sentence (`_PASSWORD_RETIRED`). */
const OIDC_START = '/api/console/session/oidc/start'

/** A SENTENCE THAT SHOWS (issue 1111, round two): at least one character
 *  outside every Unicode class that puts nothing on the page by itself — the
 *  controls, formats, unassigned, private-use and surrogate code points (C),
 *  the separators (Z), the combining marks, which need a base (M), and every
 *  code point Unicode names Default_Ignorable (the Hangul fillers are letters
 *  by category and still render as nothing). NOT `reason.ts::
 *  hasVisibleCharacter`: that one mirrors the SERVER's rule for a reason she
 *  types, and its parity with the server is deliberate. */
const SHOWS =
  /[^\p{Cc}\p{Cf}\p{Cn}\p{Co}\p{Cs}\p{Zs}\p{Zl}\p{Zp}\p{Mn}\p{Mc}\p{Me}\p{Default_Ignorable_Code_Point}]/u

// THE LOGIN SEAM — minimal, and the SHAPE of auth real even though the seats
// are fictional. An operator signs in against the seeded directory; the server
// mints the signed session (session.py). The whoami surface above does not
// change when the campus crosses to its IdP — and neither does this form's
// job: ~~it either signs a seat in, or it says the door it fronts has
// retired.~~ (issue 1111: it also says the server's own refusal, below.)
//
// **THE 410 BRANCH IS THE ONLY THING ARC-η ADDED HERE, AND IT EXISTS BECAUSE
// THE ALTERNATIVE WAS A LIE.** When `SPINE_OIDC_*` is configured the server
// retires the password path; without this branch that answer fell into `!r.ok`
// and this form told the operator "The sign-in could not be sent. Please try
// again." forever — a dead end, and an instruction to retry a door that is
// closed for good. The server's own sentence is rendered VERBATIM (it names
// the ruling and the door that replaced this one) beside a link to it.
//
// **ISSUE 1111: THE SAME LIE HAD A SECOND DOOR, THE LATCH'S 503.** A campus
// that declared single sign-on required (`SPINE_OIDC_REQUIRED`) and then lost
// one provider setting is refused every password sign-in, on purpose, with a
// 503 and one sentence (`session.py::_OIDC_MISCONFIGURED`): sign-in is
// unavailable until an administrator completes the configuration. That answer
// fell into `!r.ok` too, and she was told to try again. Now any refusal that is
// not a 401 or a 410 and carries a sentence (a string `detail` that SHOWS,
// above) is said VERBATIM, as text; no words of the console's own stand in
// for it. On the 503 the form is WITHDRAWN and NO crossing link is offered:
// under the latch `oidc/start` answers the same 503, so either one would be a
// door the server has closed. Focus moves to the sentence, unless she had
// already moved it out of this card (to the safety line's telephone link, say)
// while the answer came: there it stays (the shell's own guard below is the
// precedent). Any other status that carries a sentence (a 429, say) keeps the
// form, because she may try again. A refusal with no sentence (a body that is
// not JSON, a validation 422's LIST, `null`, a detail of nothing that shows)
// and a fetch that never reached the server keep main's generic failure.
//
// **THE CLOSED DOOR IS ASKED AGAIN WHEN SHE COMES BACK TO THE TAB** (round
// two). The latch's sentence says "until an administrator completes it", and
// the server reads its configuration on every request: so when she returns to
// this tab (the window's `focus`, or the document becoming visible: the events
// the shell already listens to for a seated session), a card the 503 closed
// goes back to its form, the sentence no longer stands, and her next press asks
// the door again. Coming back sends nothing by itself. Focus goes to the
// handle field only if it was in this card or nowhere; anywhere else, it stays.
function SignIn(
  { onSignedIn, ended = false }: { onSignedIn: () => void; ended?: boolean },
) {
  // A SESSION THAT ENDED IS SAID, AND SAID FIRST (ruling 213, issue 534): in
  // an alert a screen reader announces, with focus moved to it so the person
  // at the seat meets it before anything else, above the form that takes her
  // back in.
  //
  // **THE WORDS ARE THE MASTHEAD'S OWN LABEL, NOT A NEW SENTENCE, AND THAT IS
  // A LIMIT SAID HERE.** A sentence that names the session ending is owed;
  // this surface's every sentence is held by `test_console_panel_sentences`'s
  // SHELL_DOCKET, a pin of the founder's words this change may not edit, so
  // the alert carries the label the masthead already shows for this state.
  const endedRef = useRef<HTMLParagraphElement | null>(null)
  const said = seatLabel({ at: 'out' })
  useLayoutEffect(() => {
    if (ended) endedRef.current?.focus()
  }, [ended])
  const [handle, setHandle] = useState('')
  const [password, setPassword] = useState('')
  const [retired, setRetired] = useState('')
  // The server's own sentence for a refusal that is neither a 401 nor a 410
  // (issue 1111): `told` keeps the form, `closed` (the latch's 503) withdraws
  // it.
  const [refusal, setRefusal] = useState('')
  const [state, setState] = useState<
    'idle' | 'sending' | 'refused' | 'failed' | 'retired' | 'told' | 'closed'
  >('idle')
  const closed = state === 'closed'
  const telling = closed || state === 'told'
  const cardRef = useRef<HTMLElement | null>(null)
  const refusalRef = useRef<HTMLParagraphElement | null>(null)
  useLayoutEffect(() => {
    if (!closed) return
    // Where SHE put her focus while the answer came is hers to keep: only a
    // focus still in this card, or lost with the withdrawn form (the page
    // then answers `body`), moves.
    const at = document.activeElement
    if (at && at !== document.body && at.isConnected && !cardRef.current?.contains(at)) return
    refusalRef.current?.focus()
  }, [closed])
  // Back to the tab: a closed card reopens (above). Listening only while it is
  // closed, so no other answer is touched, and nothing stays registered.
  const handleRef = useRef<HTMLInputElement | null>(null)
  const reopenedHere = useRef(false)
  useEffect(() => {
    if (!closed) return
    const back = () => {
      if (document.visibilityState === 'hidden') return
      const at = document.activeElement
      reopenedHere.current = !at || at === document.body
        || Boolean(cardRef.current?.contains(at))
      setState('idle')
    }
    window.addEventListener('focus', back)
    document.addEventListener('visibilitychange', back)
    return () => {
      window.removeEventListener('focus', back)
      document.removeEventListener('visibilitychange', back)
    }
  }, [closed])
  useLayoutEffect(() => {
    if (state !== 'idle' || !reopenedHere.current) return
    reopenedHere.current = false
    handleRef.current?.focus()
  }, [state])
  const campusLink = useRef<HTMLAnchorElement>(null)
  const continueFocus = useRef(false)
  useLayoutEffect(() => {
    if (state !== 'retired' || !continueFocus.current) return
    continueFocus.current = false
    const active = document.activeElement
    if (!active || active === document.body || !active.isConnected) {
      campusLink.current?.focus()
    }
  }, [state])

  async function submit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const form = e.currentTarget
    const startedWithFocus = form.contains(document.activeElement)
    continueFocus.current = false
    setState('sending')
    try {
      const r = await fetch('/api/console/session/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ handle, password }),
      })
      // The anti-oracle refusal (session.py): one message, handle or password.
      if (r.status === 401) {
        setState('refused')
        return
      }
      if (r.status === 410) {
        const body = (await r.json().catch(() => ({}))) as { detail?: unknown }
        const active = document.activeElement
        // Disabled controls can lose focus while the request is pending.
        continueFocus.current = startedWithFocus
          && (!active || form.contains(active) || active === document.body || !active.isConnected)
        setRetired(
          typeof body.detail === 'string'
            ? body.detail
            : 'This campus signs in through its identity provider.',
        )
        setState('retired')
        return
      }
      if (!r.ok) {
        const body = ((await r.json().catch(() => ({}))) || {}) as { detail?: unknown }
        const spoken = typeof body.detail === 'string' ? body.detail : ''
        if (!SHOWS.test(spoken)) throw new Error(r.statusText)
        setRefusal(spoken)
        setState(r.status === 503 ? 'closed' : 'told')
        return
      }
      onSignedIn()
    } catch {
      setState('failed')
    }
  }

  return (
    <section className="card signin" aria-label="Operator sign-in" ref={cardRef}>
      <h3>Sign in to the console</h3>
      {ended && (
        <p className="refused" role="alert" tabIndex={-1} ref={endedRef}>
          {said}
        </p>
      )}
      {state === 'refused' && (
        <p className="refused" role="status">
          The handle and password did not match an active seat.
        </p>
      )}
      {state === 'failed' && (
        <p className="refused" role="status">
          The sign-in could not be sent. Please try again.
        </p>
      )}
      {telling && (
        <p className="refused" role="status" tabIndex={-1} ref={refusalRef}>
          {refusal}
        </p>
      )}
      {state === 'retired' ? (
        <>
          <p className="refused" role="status">
            {retired}
          </p>
          {/* The words on this link, and whether the crossing deserves a
              button before an operator has tried the retired door at all, are
              the founder's — DESIGN.md §11-A41. The drawn candidate has no SSO
              affordance, so this invents no visual language: it is the drawn
              `.fill` slab, laid out as an anchor. */}
          <a className="fill" href={OIDC_START} ref={campusLink}>
            Sign in with your campus account
          </a>
        </>
      ) : (
        <>
        {!closed && (
        <form onSubmit={submit}>
          <label htmlFor="op-handle">Operator handle</label>
          <input
            id="op-handle"
            ref={handleRef}
            autoComplete="username"
            value={handle}
            onChange={(e) => setHandle(e.target.value)}
            disabled={state === 'sending'}
          />
          <label htmlFor="op-password">Password</label>
          <input
            id="op-password"
            type="password"
            autoComplete="current-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            disabled={state === 'sending'}
          />
          <button
            type="submit"
            className="fill"
            disabled={state === 'sending' || !handle.trim() || !password}
          >
            {state === 'sending' ? 'Signing in…' : 'Sign in'}
          </button>
        </form>
        )}
        </>
      )}
    </section>
  )
}

// The subset of `SendPosture` (`packages/spine/console/posture.py`) this
// surface actually renders. `frozen_globally` and `scope` are still read by
// the API and shown by nothing, so they stay undeclared — a type that
// promises a field no pixel carries is the same soft claim in another layer.
//
// **TWO OF THE FOUR THIS COMMENT USED TO REFUSE ARE NOW LOAD-BEARING (R2).**
// `frozen_for_campus` decides which act the freeze switch offers, and it is
// NOT `sends_open`: that folds in the PLATFORM switch, which this seat cannot
// move, so a campus whose own switch is open under a global freeze must still
// be offered the THROW and never a lift of a switch it does not own. `at` is
// the `time` in the founder's own R2 sentence — *"the standing strip flips
// FROZEN with owner/reason/time"* — and it rides the A13 precedent with the
// two rows already beside it.
//
// **`last_beat_at` IS THE THIRD ONE THIS COMMENT ONCE WOULD HAVE REFUSED, AND
// IT IS HIS (§11-A38, ruling C3-4).** A38's own third column offered the
// honest middle — *"a rail row that says 'last beat 4 minutes ago' with no
// colour and no verdict"* — and that is what is rendered: an elapsed age, in
// ordinary ink, and the plain admission when there is none.
//
// **`campus_episode` IS RENDERED BY NOTHING AND SENT NOWHERE** (issue 941,
// slice 0b-1): the id of the episode in which this campus's own switch took its
// present position, whatever the platform's switch says. The freeze switch
// keys her unsent reasons by it, and no pixel carries it.
type SendPosture = {
  sends_open: boolean
  frozen_globally?: boolean
  frozen_for_campus: boolean
  scope?: 'global' | 'tenant' | null
  thrown_by: string | null
  campus_thrown_by?: string | null
  reason: string | null
  campus_reason?: string | null
  at: string | null
  last_beat_at: string | null
  campus_episode: string | null
  situation_changed?: boolean
  reason_confirmation_pending?: boolean
  situation_notice?: string | null
}

/** HOW LONG THIS CAMPUS HAS BEEN STOPPED — the `time` in the founder's R2
 *  sentence, rendered as ELAPSED AGE rather than a bare clock. That is the
 *  safety-fork-#2 F4 lesson taken as the class it is: a standing state that
 *  began three days ago must not read like it began at three minutes past.
 *  A local helper, on the house's own convention — `Escalations.tsx::age`,
 *  `CaseRoom.tsx::clock` and `Ledger.tsx::clock` are three copies of this
 *  same call, each declining to reach into a sibling component for a
 *  function. */
function since(iso: string | null): string {
  if (!iso) return ''
  const at = new Date(iso).getTime()
  if (Number.isNaN(at)) return ''
  const mins = Math.max(0, Math.floor((Date.now() - at) / 60000))
  if (mins < 60) return `${mins}m ago`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}h ago`
  return `${Math.floor(hours / 24)}d ago`
}

// THE STOPPED-BEAT ALARM (0163), as `posture.py::BeatAlarm` serves it from
// the gated `/api/console/beat-alarm`: facts the observer and the page lane
// wrote. The rail decides no staleness and computes no threshold: the
// observer decided the stop when it wrote the page. It reads at mount while
// a seat stands (ruling 213, issue 534) and re-reads when the freeze switch
// moves, so `held_by_send_freeze` never goes stale beside `Sends`.
type BeatAlarm = {
  page_id: string | null
  raised_at: string | null
  delivery: string | null
  seat_ref: string | null
  hold_scope?: string | null
  acknowledged_by: string | null
  acknowledged_at: string | null
  observer_looked_at: string | null
}

// DRAFT (A6): operator words, unseated, listed for seating.
const ALARM_DELIVERY: Record<string, (seat: string | null) => string> = {
  handed_to_wire: (seat) => `handed to the wire for seat ${seat}`,
  refused: (seat) => `the wire refused it for seat ${seat}`,
  unknown: (seat) => `delivery to seat ${seat} is unknown`,
  in_flight: (seat) => `being sent to seat ${seat}`,
  held_by_send_freeze: () => 'held by the send freeze',
  manual_required: () => 'manual follow-up required',
  no_seat_set: () => 'not sent: no on-call seat is set',
  not_yet_delivered: () => 'not sent yet: no delivery pass has reached it, or no seam is set',
  no_delivery_attempt: () => 'no delivery attempt recorded',
}

/** DRAFT (A6) operator sentence for the alarm page, built only from its row
 *  and its newest attempt. */
function alarmSentence(a: BeatAlarm): string {
  const said = a.delivery && Object.hasOwn(ALARM_DELIVERY, a.delivery)
    ? ALARM_DELIVERY[a.delivery]
    : undefined
  const delivery = said
    ? said(a.seat_ref)
    : a.delivery == null && a.acknowledged_by
      ? 'no delivery attempt recorded'
      : 'delivery not read'
  const ack = a.acknowledged_by
    ? `acknowledged by ${a.acknowledged_by}`
    : 'not yet acknowledged'
  return `Stopped-beat page raised ${since(a.raised_at)}; ${delivery}; ${ack}.`
}

const BEAT_ALARM_KEYS = [
  'page_id',
  'raised_at',
  'delivery',
  'seat_ref',
  'acknowledged_by',
  'acknowledged_at',
  'observer_looked_at',
] as const

const SEAT_REQUIRED_DELIVERIES = new Set([
  'handed_to_wire',
  'refused',
  'unknown',
  'in_flight',
])

function isNullableString(v: unknown): v is string | null {
  return v === null || typeof v === 'string'
}

function isNonEmptyString(v: unknown): v is string {
  return typeof v === 'string' && v.trim().length > 0
}

function isValidTimestamp(v: unknown): v is string {
  return isNonEmptyString(v) && since(v) !== ''
}

function isBeatAlarm(v: unknown): v is BeatAlarm {
  if (typeof v !== 'object' || v === null || Array.isArray(v)) return false
  const o = v as Record<string, unknown>
  for (const k of BEAT_ALARM_KEYS) {
    if (!Object.hasOwn(o, k) || !isNullableString(o[k])) return false
  }
  const hasHoldScope = Object.hasOwn(o, 'hold_scope')
  if (hasHoldScope && !isNullableString(o.hold_scope)) return false
  if (o.observer_looked_at !== null && !isValidTimestamp(o.observer_looked_at)) {
    return false
  }
  if (o.page_id === null) {
    return (
      o.raised_at === null &&
      o.delivery === null &&
      o.seat_ref === null &&
      o.acknowledged_by === null &&
      o.acknowledged_at === null &&
      (!hasHoldScope || o.hold_scope === null)
    )
  }
  if (!isNonEmptyString(o.page_id) || !isValidTimestamp(o.raised_at)) {
    return false
  }
  const hasAckBy = o.acknowledged_by !== null
  const hasAckAt = o.acknowledged_at !== null
  if (hasAckBy !== hasAckAt) return false
  if (hasAckBy && (!isNonEmptyString(o.acknowledged_by) || !isValidTimestamp(o.acknowledged_at))) {
    return false
  }
  if (o.delivery === null) {
    return hasAckBy && o.seat_ref === null
  }
  if (typeof o.delivery !== 'string' || !Object.hasOwn(ALARM_DELIVERY, o.delivery)) {
    return false
  }
  if (SEAT_REQUIRED_DELIVERIES.has(o.delivery)) {
    if (!isNonEmptyString(o.seat_ref)) return false
  } else if (o.seat_ref !== null) {
    return false
  }
  if (hasHoldScope && o.hold_scope !== null) {
    if (o.delivery !== 'held_by_send_freeze') return false
    if (o.hold_scope !== 'platform' && o.hold_scope !== 'campus') return false
  }
  return true
}

/** A read that failed, was refused or answered a malformed body says so in the
 *  `Sends` row's own form (DON'T 6): "no alarm row" must only ever mean the
 *  read answered with a valid BeatAlarm contract and no page exists. Gated by
 *  `reading` + `useConsoleRead()` per ruling 213 (issue 534), and re-read on
 *  freeze moves (`refreshKey`) and Dispatch acts (`useActed('dispatch')`). */
function BeatAlarmRows({ reading, refreshKey, show = true }: {
  reading: boolean; refreshKey?: string; show?: boolean
}) {
  const [alarm, setAlarm] = useState<BeatAlarm | null>(null)
  const [unread, setUnread] = useState(false)
  const read = useConsoleRead()
  const [dispatchActed] = useActed('dispatch')
  useEffect(() => {
    if (!reading) {
      setAlarm(null)
      setUnread(false)
      return
    }
    let live = true
    read('/api/console/beat-alarm')
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(r.statusText))))
      .then((a) => {
        if (!live) return
        if (isBeatAlarm(a)) {
          setUnread(false)
          setAlarm(a)
        } else {
          setAlarm(null)
          setUnread(true)
        }
      })
      .catch(() => {
        if (!live) return
        setAlarm(null)
        setUnread(true)
      })
    return () => { live = false }
  }, [reading, read, refreshKey, dispatchActed])
  if (!show) return null
  if (unread) {
    return (
      <div className="kv">
        {/* DRAFT (A6): the key word. */}
        <span className="k">Beat alarm</span>
        <span className="v warn">could not read</span>
      </div>
    )
  }
  if (!alarm) return null
  return (
    <>
      {typeof alarm.page_id === 'string' && (
        <div className="kv">
          {/* DRAFT (A6): the key word. */}
          <span className="k">Beat alarm</span>
          <span className="v" title={alarm.acknowledged_at || alarm.raised_at || undefined}>{alarmSentence(alarm)}</span>
        </div>
      )}
      {typeof alarm.observer_looked_at === 'string' && since(alarm.observer_looked_at) && (
        <div className="kv">
          {/* DRAFT (A6): the key word. */}
          <span className="k">Observer looked</span>
          <span className="v mono">{since(alarm.observer_looked_at)}</span>
        </div>
      )}
    </>
  )
}

/** THE HOLD THAT THROWS THE GRAVEST SWITCH (§5.8's motion, L504-507).
 *
 *  **3000ms, NOT THE 900ms SIGN-HOLD, AND THE DIFFERENCE IS THE DRAWING'S.**
 *  §7.5's motion table gives the freeze its own row — *"cover lifts 180ms;
 *  throw face holds 3000ms; ring in the alarm register — the only animated
 *  alarm"* — beside the hold-to-sign row's 900ms. Two acts, two deliberation
 *  times, and this is the one the founder called the gravest control in the
 *  product. `--dur-freeze-throw` carries the same number in the token sheet
 *  and `test_console_design.py` pins both; a `HOLD_MS` here would be bound to
 *  the WRONG token by that guard, which is why this constant has its own
 *  name.
 *
 *  **Reduced motion does not touch it** — the ring carries
 *  `data-safety-motion` (§11-A10) and this timer is plain JS. §7.5: *"Reduced
 *  motion removes decoration; it may not remove ceremony."* */
export const FREEZE_HOLD_MS = 3000

async function throwSwitchRefusal(
  r: Response,
  preParsed?: unknown,
): Promise<never> {
  const body = (preParsed !== undefined
    ? preParsed
    : await r.json().catch(() => null)) as { detail?: unknown } | null
  const detail = typeof body?.detail === 'string'
    ? body.detail
    : body?.detail !== null
      && typeof body?.detail === 'object'
      && !Array.isArray(body.detail)
      && typeof (body.detail as { message?: unknown }).message === 'string'
      ? (body.detail as { message: string }).message
      : null
  // The server's own sentence, never narrowed (§7.3: mark + reason) — a
  // 409 telling this operator that a colleague already stopped the
  // campus, and why, is the most useful thing this surface can say.
  throw new Error(detail || `the switch was refused (${r.status})`)
}

/** **THE FREEZE SWITCH — the gravest control in the product** (founder ruling
 *  R2, 2026-08-12: *"A7 BLESSED — §5.8's READING IS THE DRAWING"*).
 *
 *  Built strictly from what §5.8 specifies: it lives on *"its own surface
 *  reachable from the rail's `Sends` row"* — this card, which IS that row's
 *  home and is SEAT-scoped exactly as a campus-wide act is (the case-room's
 *  grave stack, §5.8's other option, is CARD-scoped and would put a
 *  campus-wide stop on one card's surface). The COVER carries the consequence
 *  in the weight-note's voice, in the candidate's own words. The throw face is
 *  the one `.fill` in the alarm register with the REQUIRED reason input above
 *  it, and the `.fill small` reads the drawn line. Lifting is the same
 *  ceremony.
 *
 *  **WHAT IS MINE AND NOT HIS, FLAGGED §11-A32 RATHER THAN PASSED OFF AS
 *  DRAWN:** the cover's own affordance wording, both button labels, and the
 *  LIFT's entire face — §5.8 says lifting is "the same ceremony" and draws
 *  none of its words. The lift is rendered in ORDINARY ink and not the alarm
 *  register, because §2.3 lets a register speak only when its state is true
 *  and *lifting* a freeze is a return to normal, not a breakage; §5.8 puts
 *  alarm on the THROW's ring alone (*"the only place alarm ever animates"*).
 *  His eye on all of it.
 *
 *  **THE SURFACE NEVER OFFERS A PATH THE SCHEMA WILL REFUSE** (§5.8's own
 *  law): the direction comes from `frozen_for_campus`, so a frozen campus is
 *  offered only the lift and an open one only the throw. 0083 refuses a write
 *  that moves nothing, and a face that offered one would be inviting a
 *  refusal. */
function freezeRefusalKey(posture: SendPosture): string {
  const r = !posture.frozen_for_campus
    ? '/api/console/send-posture/freeze'
    : '/api/console/send-posture/freeze/lift'
  return `${r}:${posture.campus_episode || 'none'}`
}

function FreezeSwitch(
  { posture, seat, onMoved, onSettled }:
  { posture: SendPosture; seat: WhoAmI | null
    onMoved: (next: SendPosture) => void; onSettled?: () => void },
) {
  const throwing = !posture.frozen_for_campus
  const [uncovered, setUncovered] = useState(false)
  const [wasThrowing, setWasThrowing] = useState(throwing)
  if (wasThrowing !== throwing) {
    setWasThrowing(throwing)
    setUncovered(false)
  }
  const mounted = useRef(true)
  useEffect(() => {
    mounted.current = true
    return () => { mounted.current = false }
  }, [])
  // keyed on the direction too: words typed to stop every send must never
  // stand under the lift (one switch, two acts; round three)
  const [reason, setReason] = useDraft(
    `freeze:${throwing ? 'throw' : 'lift'}:${posture.campus_episode || 'none'}`)
  // AND ON THE CAMPUS'S OWN EPISODE (issue 941, slice 0b-1): the one in
  // which this campus's switch took its present position, which the read
  // names whatever the platform's switch says. So at the switch's next
  // mount a reason typed for one campus freeze, or for one open period, is
  // not offered beside the act of another; her reason for the freeze that
  // still stands comes back, the platform's switch thrown or not. A read
  // with no episode (a campus that never threw its switch) keys as `none`.
  // When her own accepted act flips this switch, the box it flips to starts
  // empty, as on main (`session.ts::useDraft`). Nothing is emptied from the
  // memory: words she typed on any mount, before or after her act was
  // sent, stay under their own key.
  const [replacement, setReplacement] = useDraft(
    `freeze:replace:${posture.campus_episode || 'none'}`)
  const answer = useAct(setReason)
  const reviewAnswer = useAct(setReplacement)
  const read = useConsoleRead()
  const route = throwing
    ? '/api/console/send-posture/freeze'
    : '/api/console/send-posture/freeze/lift'
  const reviewRoute = '/api/console/send-posture/freeze/reason'
  // in flight is the seat's, not this mount's (issue 941, slice 0)
  const [sending, once] = useInFlight(route)
  const [reviewing, onceReview] = useInFlight(reviewRoute)
  const [holding, setHolding] = useState(false)
  const drafts = useContext(Drafts)
  // Keyed on direction + campus episode (D2-R2-3) so an ordinary refusal on
  // ep1 never leaks onto a later ep3, while a refusal that moves the rail to
  // a newer posture (stale lift / 409 body.posture) binds to that target key.
  const [refused, setCurrentRefused] = useRefusal(freezeRefusalKey(posture))
  const setRefused = useCallback(
    (message: string | null, authAtEpoch?: number, target?: SendPosture | null) => {
      if (target && drafts) {
        drafts.setRefusal(freezeRefusalKey(target), message, authAtEpoch)
      } else {
        setCurrentRefused(message, authAtEpoch)
      }
    },
    [drafts, setCurrentRefused],
  )
  const [replacing, setReplacing] = useState(() => Boolean(replacement))
  const reviewNoticeRef = useRef<HTMLParagraphElement | null>(null)
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const signer = useRef<HTMLButtonElement | null>(null)
  const bySpace = useRef(false)

  const campusThrower = posture.campus_thrown_by !== undefined
    ? posture.campus_thrown_by
    : (posture.scope === 'global' ? null : posture.thrown_by)
  const needsReview = posture.frozen_for_campus
    && seat !== null
    && campusThrower !== null
    && seat.handle === campusThrower
    && Boolean(posture.situation_changed)
    && posture.reason_confirmation_pending !== false
  // Stale-target guard (issue 3671): when an already-displayed `.freezereview`
  // switches from standing campus episode A to a different episode B (for
  // example, a 409 `body.posture` update right after clicking Confirm for A),
  // synchronously disarm `Confirm reason` on that very render, shift focus to
  // the status banner, and keep Confirm disarmed for FREEZE_HOLD_MS
  // so a fresh second click/tap at the same coordinate or stray Enter cannot
  // blindly confirm episode B before the operator reads the changed reason.
  const [seenEpisode, setSeenEpisode] = useState(posture.campus_episode)
  const [wasNeedsReview, setWasNeedsReview] = useState(needsReview)
  const [reviewCooling, setReviewCooling] = useState(false)
  if (seenEpisode !== posture.campus_episode || wasNeedsReview !== needsReview) {
    const switchedReviewedEpisode = Boolean(
      wasNeedsReview
      && needsReview
      && seenEpisode
      && posture.campus_episode
      && seenEpisode !== posture.campus_episode,
    )
    if (seenEpisode !== posture.campus_episode) {
      setSeenEpisode(posture.campus_episode)
      setReplacing(false)
    }
    if (wasNeedsReview !== needsReview) {
      setWasNeedsReview(needsReview)
    }
    if (switchedReviewedEpisode) {
      setReviewCooling(true)
    } else if (!needsReview) {
      setReviewCooling(false)
    }
  }
  useEffect(() => {
    if (!reviewCooling) return
    reviewNoticeRef.current?.focus()
    const guardTimer = setTimeout(() => setReviewCooling(false), FREEZE_HOLD_MS)
    return () => clearTimeout(guardTimer)
  }, [posture.campus_episode, reviewCooling])
  // Under an overlapping platform freeze (`scope === 'global'`), the rail's
  // `Reason` row carries the platform reason. Show this campus episode's own
  // reason beside the Confirm/Replace controls so the operator never confirms
  // a reason she cannot read, and refuse Confirm (leaving Replace available)
  // if the campus reason is missing under a global stop.
  const reviewReason = posture.scope === 'global'
    ? (posture.campus_reason || null)
    : (posture.campus_reason || posture.reason || null)
  const canConfirmReason = reviewReason !== null && hasVisibleCharacter(reviewReason)
  const showCampusReason = Boolean(
    posture.campus_reason
    && (posture.scope === 'global' || posture.campus_reason !== posture.reason),
  )

  const ready = hasVisibleCharacter(reason) && !sending
  const stop = useCallback(() => {
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    bySpace.current = false
    setHolding(false)
  }, [])
  useEffect(() => stop, [stop])
  // A re-read can disable or remove the button under her hold, and then it
  // misses her letting go, so the window listens too. It ends only what she let
  // go of: a Space typed elsewhere, or another finger while the button is there,
  // must not cancel her stop.
  useEffect(() => {
    if (!holding) return
    // Option turns the character of Space's release into a no-break space.
    const key = (e: KeyboardEvent) => {
      if ((e.key === ' ' || e.code === 'Space') && bySpace.current) stop()
    }
    // With Command down macOS sends no release for Space at all. With any other
    // modifier it does, so only Command ends a hold.
    const command = (e: KeyboardEvent) => { if (e.key === 'Meta' && bySpace.current) stop() }
    const away = () => { if (bySpace.current) stop() }
    const lifted = () => { if (!signer.current) stop() }
    window.addEventListener('keyup', key, true)
    window.addEventListener('keydown', command, true)
    window.addEventListener('blur', away)
    window.addEventListener('pointerup', lifted)
    window.addEventListener('pointercancel', lifted)
    return () => {
      window.removeEventListener('keyup', key, true)
      window.removeEventListener('keydown', command, true)
      window.removeEventListener('blur', away)
      window.removeEventListener('pointerup', lifted)
      window.removeEventListener('pointercancel', lifted)
    }
  }, [holding, stop])

  async function commit() {
    stop()
    await once(throwSwitch)
  }

  async function postFreeze(
    url: string,
    payload: Record<string, unknown>,
    wrap: (r: Response) => Response,
    onResponse?: (r: Response) => void,
    onMovedPosture?: (next: SendPosture) => void,
  ): Promise<SendPosture> {
    const r = wrap(await fetch(
      url,
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        // THE BODY NEVER CARRIES AN ACTOR. The server FORBIDS one
        // (`FreezeIn` / `LiftIn` / `FreezeReasonIn`, extra=forbid) — the name
        // comes from the session or the request is refused.
        body: JSON.stringify(payload),
      },
    ))
    if (onResponse) onResponse(r)
    if (!r.ok) {
      const body = await r.json().catch(() => null)
      if (r.status === 409 && body && body.posture) {
        const moved = body.posture as SendPosture
        if (onMovedPosture) onMovedPosture(moved)
        if (mounted.current) {
          onMoved(moved)
          setUncovered(false)
        } else if (onSettled) {
          onSettled()
        }
      }
      await throwSwitchRefusal(r, body)
    }
    return (await r.json()) as SendPosture
  }

  async function throwSwitch() {
    setRefused(null)
    let res: Response | null = null
    let movedTo: SendPosture | null = null
    try {
      if (!throwing) {
        // Issue 1180 (lift half): before sending a lift, re-read posture so a
        // lift typed for an earlier freeze is never sent once another stands.
        // Under a standing platform freeze (`frozen_globally` / `scope === 'global'`),
        // `GET /send-posture` carries the platform's wider reason rather than
        // the campus freeze's own reason, so if another campus freeze stands
        // we let `POST /freeze/lift` judge atomically under FOR UPDATE and
        // return the colleague's exact `standing_freeze` reason in its 409.
        const freshRes = await read('/api/console/send-posture').catch(() => null)
        if (freshRes && freshRes.ok) {
          const fresh = (await freshRes.json().catch(() => null)) as SendPosture | null
          if (fresh && !fresh.frozen_for_campus) {
            if (mounted.current) {
              onMoved(fresh)
              setUncovered(false)
            } else if (onSettled) {
              onSettled()
            }
            if (fresh.sends_open) {
              setRefused('Sends are already open; nothing to lift.', undefined, fresh)
            } else {
              setRefused('This campus freeze is already lifted; nothing to lift.', undefined, fresh)
            }
            return
          }
          const globalStanding = Boolean(
            fresh?.frozen_globally || fresh?.scope === 'global',
          )
          if (
            fresh
            && !globalStanding
            && posture.campus_episode
            && fresh.campus_episode !== posture.campus_episode
          ) {
            if (mounted.current) {
              onMoved(fresh)
              setUncovered(false)
            } else if (onSettled) {
              onSettled()
            }
            if (fresh.thrown_by && fresh.reason) {
              setRefused(
                `Another freeze now stands; sending stays stopped. ${fresh.thrown_by}: ${fresh.reason}`,
                undefined,
                fresh,
              )
            } else {
              setRefused('Another freeze now stands; sending stays stopped.', undefined, fresh)
            }
            return
          }
        }
      }
      const payload = throwing
        ? { reason, seen_episode: posture.campus_episode || null }
        : { reason, freeze_episode: posture.campus_episode }
      // **THE ACT'S ANSWER IS THE RAIL'S OWN READ** (the route returns
      // `read_send_posture`), so the standing row above updates from the
      // server's reading and never from an assumption made here about what
      // the act must have done. If this mount unmounted while the act was in
      // flight across a route change, signal seat memory so the live rail
      // re-reads `/send-posture`.
      const next = await postFreeze(
        route,
        payload,
        answer,
        (r) => { res = r },
        (moved) => { movedTo = moved },
      )
      if (mounted.current) {
        onMoved(next)
        setUncovered(false)
      } else if (onSettled) {
        onSettled()
      }
    } catch (err) {
      setRefused((err as Error).message, authEpochOf(res), movedTo)
    }
  }

  async function confirmReason() {
    setRefused(null)
    let res: Response | null = null
    let movedTo: SendPosture | null = null
    try {
      const next = await postFreeze(
        reviewRoute,
        { freeze_episode: posture.campus_episode, decision: 'confirmed' },
        reviewAnswer,
        (r) => { res = r },
        (moved) => { movedTo = moved },
      )
      if (mounted.current) {
        onMoved(next)
      } else if (onSettled) {
        onSettled()
      }
    } catch (err) {
      setRefused((err as Error).message, authEpochOf(res), movedTo)
    }
  }

  async function replaceReason() {
    setRefused(null)
    let res: Response | null = null
    let movedTo: SendPosture | null = null
    try {
      const next = await postFreeze(
        reviewRoute,
        {
          freeze_episode: posture.campus_episode,
          decision: 'replaced',
          reason: replacement,
        },
        reviewAnswer,
        (r) => { res = r },
        (moved) => { movedTo = moved },
      )
      if (mounted.current) {
        onMoved(next)
        setReplacing(false)
      } else if (onSettled) {
        onSettled()
      }
    } catch (err) {
      setRefused((err as Error).message, authEpochOf(res), movedTo)
    }
  }

  function start() {
    if (!ready || timer.current !== null) return
    setHolding(true)
    timer.current = setTimeout(commit, FREEZE_HOLD_MS)
  }

  // DON'T 11 / §5.9 — no name, no act. Said plainly rather than shown as a
  // disabled button teasing the gravest control in the product. It keeps the
  // `.freezebox` wrapper: the sentence stands in the place the act would,
  // under the same hairline that separates the switch from the readout it
  // moves. A bare paragraph would float against the `Sends` rows as if it
  // were one of them.
  if (!seat) {
    return (
      <div className="freezebox">
        {/* A43 noseat:freeze · L280 · A43-RAT 2026-08-15 */}
        <p className="unsigned">
          Asking is free; acting signs your name. Sign in to move this switch.
        </p>
      </div>
    )
  }

  return (
    <div className="freezebox">
      {/* THE COVER'S CONSEQUENCE, IN HIS OWN WORDS for the throw (§5.8), and
          it STAYS on screen after the cover is lifted: §5.2's law puts the
          consequence beside the button, and a sentence that vanished at the
          moment of the act would state the weight everywhere except where it
          is felt. */}
      <p className="wnote">
        <b>
          {throwing
            ? 'Every send stops. The ones already held stop too.'
            : 'Sends can move again. The fence re-opens; nothing is re-sent '
              + 'by lifting.'}
        </b>
      </p>
      {!uncovered && (
        <button
          type="button"
          className="ghost freezecover"
          onClick={() => setUncovered(true)}
        >
          {throwing ? 'Lift the cover' : 'Lift the cover to thaw'}
        </button>
      )}
      {uncovered && (
        <div className="freezeface">
          {/* A43 ask:freeze · A43-RAT 2026-08-15 */}
          <label className="reasonlabel" htmlFor="freeze-reason">
            {throwing
              ? 'Why this campus stops, in your words'
              : 'Why it is safe to send again, in your words'}
          </label>
          <input
            id="freeze-reason"
            className="reasonin"
            value={reason}
            disabled={sending}
            // Her own edit ends a hold; a re-read that empties the box does
            // not, because a stop is never refused.
            onChange={(e) => { stop(); setRefused(null); setReason(e.target.value) }}
          />
          <div className="actrow">
            <button
              type="button"
              ref={signer}
              className={`fill signhold${throwing ? ' freezethrow' : ''}`
                + `${holding ? ' holding' : ''}`}
              disabled={!ready}
              // POINTER-HOLD OR SPACE-HOLD, NEVER ENTER (§7.5's keyboard
              // law). It matters most here: stopping every send on a campus
              // must not land on a keypress that happens to be where the
              // focus was.
              onPointerDown={start}
              onPointerUp={stop}
              onPointerLeave={stop}
              onPointerCancel={stop}
              onKeyDown={(e) => {
                if (e.key === 'Enter') e.preventDefault()
                if (e.key === ' ' && !e.repeat) {
                  e.preventDefault()
                  // with Command already down its release would be lost too
                  if (e.metaKey) return
                  bySpace.current ||= timer.current === null
                  start()
                }
              }}
              // Safari reports the loss of focus when a re-read disables the
              // button; she has not let go, and the window hears it when she does.
              onBlur={(e) => { if (!e.currentTarget.disabled) stop() }}
            >
              {/* A43 hold:freeze · A43-RAT 2026-08-15 */}
              {throwing ? 'Hold to stop every send' : 'Hold to let sends resume'}
              {/* §5.8's DRAWN accountability line, verbatim — and it names
                  the human the SERVER will record, never a name this page
                  could send. HIS, AND ROUND 1 LEFT IT UNTOUCHED: the drawing
                  is §5.8's prose rather than a line of the locked candidate,
                  so its checkable authority is the sitting's own record.
                  A43 act:freeze.small · A43-RAT 2026-08-15 */}
              <small>
                signs {seat.display_name} · reason required · recorded as an
                episode
              </small>
              {/* THE INK RING. `freezering` is UNCONDITIONAL and carries the
                  3000ms: the ring must fill over exactly as long as the timer
                  that commits, and a LIFT whose ring finished at 900ms while
                  the act landed at 3000ms would be §7.5's theatre-over-the-act
                  defect in the other direction. The ALARM COLOUR is the
                  FACE's, not the ring's (`.freezethrow .holdring` in the
                  sheet) — §5.8 animates alarm on the throw, and §2.3 lets a
                  register speak only when its state is true.
                  `data-safety-motion` is §11-A10's hook: the reduced-motion
                  block does not reach it, so the drawn 3000ms stands for the
                  operator who most needs the deliberation. */}
              <span
                className="holdring freezering"
                data-safety-motion
                aria-hidden="true"
              />
            </button>
          </div>
        </div>
      )}
      {needsReview && (
        <div className="freezereview">
          <p className="refused" role="status" tabIndex={-1} ref={reviewNoticeRef}>
            {posture.situation_notice
              || 'The situation changed since your reason was typed; sending is stopped. Confirm your reason or replace it.'}
          </p>
          {showCampusReason && (
            <div className="kv freezecampusreason" id="freeze-review-campus-reason">
              <span className="k">Campus reason</span>
              <span className="v">{posture.campus_reason}</span>
            </div>
          )}
          {!replacing ? (
            <div className="actrow">
              <button
                type="button"
                className="ghost"
                disabled={reviewing || reviewCooling || !canConfirmReason}
                aria-describedby={showCampusReason
                  ? 'freeze-review-campus-reason'
                  : (posture.reason ? 'freeze-effective-reason' : undefined)}
                onClick={() => onceReview(confirmReason)}
              >
                {reviewing ? 'Confirming…' : 'Confirm reason'}
              </button>
              <button
                type="button"
                className="ghost"
                disabled={reviewing}
                onClick={() => setReplacing(true)}
              >
                Replace reason
              </button>
            </div>
          ) : (
            <div className="freezeface">
              <label className="reasonlabel" htmlFor="freeze-replace-reason">
                Replacement reason, in your words
              </label>
              <input
                id="freeze-replace-reason"
                className="reasonin"
                value={replacement}
                disabled={reviewing}
                onChange={(e) => { setRefused(null); setReplacement(e.target.value) }}
              />
              <div className="actrow">
                <button
                  type="button"
                  className="fill"
                  disabled={reviewing || !hasVisibleCharacter(replacement)}
                  onClick={() => onceReview(replaceReason)}
                >
                  {reviewing ? 'Replacing…' : 'Replace reason'}
                </button>
                <button
                  type="button"
                  className="ghost"
                  disabled={reviewing}
                  onClick={() => setReplacing(false)}
                >
                  Cancel
                </button>
              </div>
            </div>
          )}
        </div>
      )}
      {refused && (
        // §7.3 / DON'T 2 — amber ATTENTION carrying the server's own
        // sentence, never alarm, and the switch STAYS WHERE IT WAS: a
        // refused throw must leave the campus exactly as it found it.
        <p className="refused" role="status">{refused}</p>
      )}
    </div>
  )
}

function ThisSeat(
  { seat, reading }: { seat: WhoAmI | null; reading: boolean },
) {
  const [posture, setPosture] = useState<SendPosture | null>(null)
  const [unread, setUnread] = useState(false)
  const [readRefused, setReadRefused] = useState<string | null>(null)
  const [freezeMoves, setFreezeMoves] = useState(0)
  const read = useConsoleRead()
  const [acted, markActed] = useActed('send-posture')

  useEffect(() => {
    // The card is PAINTED while the seat resolves (§7.2) and READ only once
    // a seat stands: the send posture is gated (ruling 213, issue 534).
    if (!reading) {
      setPosture(null)
      setUnread(false)
      setReadRefused(null)
      return
    }
    let live = true
    read('/api/console/send-posture')
      .then(async (r) => {
        if (r.ok) return { kind: 'ok' as const, data: await r.json() }
        if (r.status === 403) {
          try {
            await throwSwitchRefusal(r)
          } catch (err) {
            const msg = (err as Error).message
            if (msg !== `the switch was refused (${r.status})` && msg.trim().length > 0) {
              return { kind: 'refused' as const, message: msg }
            }
          }
        }
        throw new Error(r.statusText)
      })
      .then((res) => {
        if (!live) return
        if (res.kind === 'refused') {
          setPosture(null)
          setUnread(false)
          setReadRefused(res.message)
        } else if (res.data) {
          setPosture(res.data as SendPosture)
          setUnread(false)
          setReadRefused(null)
        } else {
          setPosture(null)
          setReadRefused(null)
          setUnread(true)
        }
      })
      .catch(() => {
        if (!live) return
        setPosture(null)
        setReadRefused(null)
        setUnread(true)
      })
    return () => { live = false }
  }, [reading, read, acted])

  return (
    <aside className="rail">
      <div className="card railcard">
        <h4>This seat</h4>
        {/* **THE FOUR ROWS THIS CARD DOES NOT RENDER.** §5.5 draws five —
            Keeper, Sends, Model breaker, AI spend, Chain — and exactly one
            of them has a read. §10 marks `Sends` BUILT
            (`console_api.py:57`) and marks `Model breaker`, `AI spend` and
            `Chain` owed: no read exists behind them. `Keeper` has no row in
            that map at all — the named human comes from the session layer
            §6 puts in phase 2, which is the same wall the masthead's seat
            meets. So this card refuses four while the map owes three, and
            the two lists differ by exactly that one. A rail row is a
            READOUT OF MACHINE STATE, and a readout filled from a fixture is
            a claim nobody checked — `Chain: verified 19:42` invented here
            would be the console asserting its own record is intact. That is
            categorically worse than a fictional seat label on a page whose
            first line declares itself fictional, which is why the masthead
            takes the fixture and this card refuses one. §7.1: nothing to
            show is nothing shown; never filler. **And this is no longer
            only a comment:** `ConsoleShell.test.tsx` goes RED on any of the
            four appearing here.

            **AND THE CARD NOW CARRIES ONE ROW §5.5 NEVER DREW — `Last beat`
            — WHICH IS THE RULE, NOT THE EXCEPTION TO IT (§11-A38, ruling
            C3-4).** The law above is that a rail row must be a READOUT OF
            MACHINE STATE with a real read behind it; that is exactly what
            `last_beat_at` is (0098, stamped by the worker's own beat). What
            it refuses is what the four refuse: it states a fact and takes
            no verdict, so it can never become the green chip §8.4 warns
            about. It is his row and not mine — flagged in DESIGN.md §11
            beside the two the freeze already put here (A13). */}

        {/* LOADING IS THIS — the shell already painted, and this row not yet
            materialized (§7.2, §11-A5b). No spinner exists in the product
            (DON'T 10), and a skeleton row would mimic content that may not
            arrive at all. */}

        {readRefused && (
          <p className="refused" role="status">{readRefused}</p>
        )}

        {unread && (
          <div className="kv">
            <span className="k">Sends</span>
            {/* Voice 3 admitting a limit earns amber (§4). It must never
                fall back to `open`: a rail that says sends are permitted
                because the read failed is the one failure `posture.py` was
                built to refuse. */}
            <span className="v warn">could not read</span>
          </div>
        )}

        {posture && (
          <>
            <div className="kv">
              <span className="k">Sends</span>
              <span className={posture.sends_open ? 'v seal' : 'v warn'}>
                {posture.sends_open
                  ? 'open'
                  : posture.thrown_by
                    ? 'frozen'
                    // `posture.py`'s own instruction to this surface,
                    // verbatim: render "frozen · no episode recorded" —
                    // NEVER "frozen by —". An unattributed freeze is a fact
                    // about our record, not a nameless human.
                    : 'frozen · no episode recorded'}
              </span>
            </div>
            {/* §7.3 / DON'T 5 — no state on this rail is ever bare. A freeze
                in force names the human who threw it and the reason they
                gave; the schema refuses a throw that carries neither
                (`notify/freeze.py`). **NEITHER ROW IS DRAWN** — the wire
                serves them and the candidate does not, so they are an
                invention on the A11 precedent, flagged §11-A13.
                Each row is gated on its OWN value, so
                a missing one is absent rather than blank — a key with an
                empty value is the silent nothing DON'T 6 forbids. */}
            {!posture.sends_open && posture.thrown_by && (
              <div className="kv">
                <span className="k">Thrown by</span>
                {/* a machine-minted actor ref — the machine voice (§3.1) */}
                <span className="v mono">{posture.thrown_by}</span>
              </div>
            )}
            {!posture.sends_open && posture.reason && (
              <div className="kv">
                <span className="k">Reason</span>
                <span className="v" id="freeze-effective-reason">{posture.reason}</span>
              </div>
            )}
            {/* THE `time` IN THE FOUNDER'S OWN R2 SENTENCE — *"the standing
                strip flips FROZEN with owner/reason/time"*. It rides the same
                A13 precedent as the two rows above it (invented rows on his
                rail, flagged not smuggled), and it is rendered as ELAPSED AGE
                for the F4 reason: a campus stopped three days ago must not
                read as a clock time from this morning. */}
            {!posture.sends_open && since(posture.at) && (
              <div className="kv">
                <span className="k">Since</span>
                <span className="v mono">{since(posture.at)}</span>
              </div>
            )}
            {/* **THE HONEST MIDDLE — §11-A38, ruled C3-4.** The founder's own
                shape, taken whole: a fact, no colour, no verdict. It stands
                UNCONDITIONALLY, unlike the three rows above it, because those
                explain a state that is true and this one IS the state — a row
                that appeared only when a beat existed would hide exactly the
                campus this row is for.

                ELAPSED AGE, on `since` (the F4 law, shared with the freeze's
                own row): a worker that died three days ago must not read as a
                clock time from this morning.

                **AND ABSENCE IS A SENTENCE, IN THE ORDINARY REGISTER.** Never
                amber (§4 / DON'T 2: attention is earned by a state being bad,
                and at T0 no worker is deployed anywhere — a missing heartbeat
                is the ordinary answer, not a breakage), never blank (DON'T 6),
                never `—`. `since()` returns '' for a null or unparseable
                timestamp, which is what makes one expression cover both. */}
            <div className="kv">
              <span className="k">Last beat</span>
              {since(posture.last_beat_at)
                ? (
                  <span className="v mono">
                    {since(posture.last_beat_at)}
                  </span>
                  )
                : <span className="v">no heartbeat recorded</span>}
            </div>
          </>
        )}
        <BeatAlarmRows
          reading={reading}
          show={Boolean(posture || unread)}
          refreshKey={`${freezeMoves}:${acted}`}
        />
        {posture && (
          <>
            {/* THE ACT ON THE ROW ABOVE (R2, §5.8). It stands under the
                readouts, because the `Sends` row is where §5.8 says the
                switch is reached from — and the strip it flips is in the
                group above it, updated from the act's own answer.

                **"DIRECTLY above it" IS WHAT THIS USED TO SAY, AND A38's
                row made that false rather than merely loose.** `Last beat`
                is a readout and belongs with the readouts, so it stands
                between them and the act; the act still answers with
                `read_send_posture`'s own model, so every row above it —
                the heartbeat included — is refreshed by the throw. */}
            <FreezeSwitch
              posture={posture}
              seat={seat}
              onMoved={(next) => {
                setPosture(next)
                setFreezeMoves((n) => n + 1)
              }}
              onSettled={markActed}
            />
          </>
        )}
        <SeriousEvent seat={seat} reading={reading} />
      </div>
    </aside>
  )
}

// **WHICH CARD THE LEDGER READS, AND WHY IT COMES FROM THE URL.**
//
// Phase 2 builds a READ SURFACE and no way to pick a card, because every
// control that would pick one is undrawn: the candidate's route into the
// record is the case-room's door (L344's `Open the case-room`), and the
// queue read that would populate a list (`GET /api/console/queue`, §10,
// BUILT) is still unwired. Inventing a picker — a dropdown, a card list, a
// search box — would be inventing structure on a surface DESIGN.md's own
// preamble calls SEALED.
//
// A query parameter invents no control at all. It is a URL an operator is
// handed, it survives a reload, and it disappears the day the case-room door
// exists. When it is absent, §7.1 applies exactly: nothing to show is
// nothing shown — no empty-state card, no "select a card" prompt.
//
// Read off `window.location` rather than the router's search, deliberately:
// `validateSearch` lives in `router.tsx`, which is not this arc's file to
// edit. The one consequence, stated because it is real: under
// `createMemoryHistory` (the render harness) the two diverge, so a test that
// wants a card sets `window.history.replaceState` rather than a route param.
const cardHref = (cardId: string) => `/console?card=${encodeURIComponent(cardId)}`

function askedCard(): string | null {
  const raw = new URLSearchParams(window.location.search).get('card')
  if (raw === null) return null
  const trimmed = raw.trim()
  return trimmed.length > 0 && trimmed !== '.' && trimmed !== '..' ? trimmed : null
}

export function ConsoleShell() {
  const [card, setCard] = useState<string | null>(() => askedCard())
  const [cardNoticeHoldStore, setCardNoticeHoldStore] = useState<HoldToSignStore>(
    () => createHoldToSignStore(),
  )
  const cardNoticeHoldStoreRef = useRef<HoldToSignStore | null>(cardNoticeHoldStore)
  useEffect(() => {
    if (cardNoticeHoldStoreRef.current === null) {
      const fresh = createHoldToSignStore()
      cardNoticeHoldStoreRef.current = fresh
      setCardNoticeHoldStore(fresh)
    }
    return () => {
      if (cardNoticeHoldStoreRef.current !== null) {
        cardNoticeHoldStoreRef.current.dispose()
        cardNoticeHoldStoreRef.current = null
      }
    }
  }, [])
  useEffect(() => {
    const syncCard = () => setCard(askedCard())
    window.addEventListener('popstate', syncCard)
    return () => { window.removeEventListener('popstate', syncCard) }
  }, [])
  const openCard = useCallback((cardId: string) => {
    const next = cardId.trim()
    if (!next || next === '.' || next === '..') return
    if (askedCard() !== next) {
      window.history.pushState(null, '', cardHref(next))
    }
    setCard(next)
  }, [])
  const captureCheckSeqRef = useRef<() => number>(() => 0)
  const {
    seat, refresh, recheck, endFromError, endLive, switchSeat,
    liveSeatRef,
  } = useSeat(captureCheckSeqRef)
  // WHO IS TYPING: the seat the room belongs to. The room is keyed by it, so
  // a different seat (another tab's sign-in, found by a re-check) is the
  // session change it is: every panel remounts under the new seat.
  const typist = seat.at === 'in'
    ? JSON.stringify([seat.who.tenant_id, seat.who.operator_id, seat.who.handle])
    : null
  const confirmedRefreshSeq = seat.at === 'in' && seat.refreshSeq !== undefined
    ? seat.refreshSeq : -1
  // Stable per-mount forwarder so `useSeatSession` can run BEFORE `askSeam`
  // is built and `askSeam` captures the immutable render-time `sessionGen`
  // (never reading a mutable ref after unmount, R1-P0).
  const askSeamRef = useRef<() => void>(() => {})
  const onSessionEnd = useCallback(() => { askSeamRef.current() }, [])
  // HER TYPED WORDS, in memory only while this shell is mounted (never
  // browser storage: a
  // reason can hold a person's words), under the seat that typed them. They
  // outlive a session that ended, so the same seat signing in again gets
  // them back; a different seat signing in drops every other seat's words;
  // and the moment the server accepts the act they were typed for, they are
  // emptied (`session.ts::useAct`, round three): a draft survives a refusal,
  // never its own act.
  // Beside them, which of her acts are in flight, under the same seat, so a
  // form that remounts while its act is pending comes back disarmed, for as
  // long as this shell stays mounted: leaving the console's route and coming
  // back mounts a new shell with none (`session.ts::useSeatMemory`, issue
  // 941, slice 0; slice 0b moves it to the page).
  const {
    drafts,
    sessionGen,
    resetForSignIn,
    captureCheckSeq,
    beginRecheck,
    finishRecheckConfirmed,
    finishRecheckEnded,
    finishRecheckSwitched,
  } = useSeatSession<WhoAmI>(
    typist, seat.at, onSessionEnd, endFromError, endLive, switchSeat, confirmedRefreshSeq,
  )
  captureCheckSeqRef.current = captureCheckSeq
  // What a refused read or act asks: the seam, about the seat and generation
  // on screen when it was made (a read keeps the function of the render it was
  // made under). Captures immutable `seat`, `typist`, and `sessionGen`, and
  // rejects stale callbacks even after unmount (`liveSeatRef.current !== seat`),
  // while routing same-session unmount-remount settlement through `backing`
  // (R3-1, R1-P0).
  const askSeam = useCallback(() => {
    if (seat.at !== 'in' || typist === null) return
    if (liveSeatRef.current !== seat) return
    const seq = beginRecheck(typist, sessionGen)
    if (seq === null) return
    recheck(seat, true, {
      onConfirmed: () => finishRecheckConfirmed(typist, sessionGen, seq),
      onEnded: (transportError) => finishRecheckEnded(typist, sessionGen, seq, transportError),
      onSwitched: (w) => finishRecheckSwitched(typist, sessionGen, seq, w),
    })
  }, [
    recheck, seat, typist, sessionGen, liveSeatRef,
    beginRecheck, finishRecheckConfirmed, finishRecheckEnded, finishRecheckSwitched,
  ])
  askSeamRef.current = askSeam
  const roomKey = typist === null ? seat.at : typist
  // A SEAT CHANGE UNDER HER (another tab's seat, found by a look) remounts
  // the room, and the box she was typing in goes with it: focus would fall
  // to the page body, and a screen reader would be left nowhere. Focus goes
  // to the masthead's seat name instead (`aria-live`, so the new name is
  // read), which takes focus only from script and is no tab stop. A session
  // that ENDS is not this: its alert takes focus (the sign-in, above).
  const seatName = useRef<HTMLSpanElement | null>(null)
  const typed = useRef<string | null>(typist)
  useEffect(() => {
    const before = typed.current
    typed.current = typist
    if (before === null || typist === null || before === typist) return
    const at = document.activeElement
    if (!at || at === document.body) seatName.current?.focus()
  }, [typist])
  // TWO TABS, TWO SEATS. Another tab's sign-in replaces the cookie and gives
  // this tab no 401 at all, so the console asks the seam whenever the tab
  // comes back into view: the name in the masthead must be the seat the
  // server will record ("no act without a name on it" needs the true name).
  // Routed through the same `SeatMemoryBacking` `RecheckHooks` path as
  // `askSeam` (issue 2708) while preserving `refused = false` transport-error
  // semantics.
  useEffect(() => {
    if (seat.at !== 'in' || typist === null) return
    const look = () => {
      if (document.visibilityState === 'hidden') return
      if (liveSeatRef.current !== seat) return
      const seq = beginRecheck(typist, sessionGen, false)
      if (seq === null) return
      recheck(seat, false, {
        onConfirmed: () => finishRecheckConfirmed(typist, sessionGen, seq, false),
        onEnded: (transportError) => finishRecheckEnded(typist, sessionGen, seq, transportError, false),
        onSwitched: (w) => finishRecheckSwitched(typist, sessionGen, seq, w, false),
      })
    }
    window.addEventListener('focus', look)
    document.addEventListener('visibilitychange', look)
    return () => {
      window.removeEventListener('focus', look)
      document.removeEventListener('visibilitychange', look)
    }
  }, [
    seat, typist, sessionGen, liveSeatRef, recheck,
    beginRecheck, finishRecheckConfirmed, finishRecheckEnded, finishRecheckSwitched,
  ])
  const onSignedIn = useCallback(() => {
    resetForSignIn()
    refresh()
  }, [resetForSignIn, refresh])
  // RULING 213 (2026-10-01, issue 534): "Every console route requires a witnessed
  // operator session." So the console SIGNS IN BEFORE IT READS: every read
  // below mounts only while a seat stands, and none is made while the seat
  // is unresolved, signed out or unreadable. Signed out, the room is the
  // sign-in and nothing else — never a calm "nothing here" standing for
  // "nobody is signed in". The rail's card alone is PAINTED while the seat
  // resolves (§7.2: the shell renders at once), and reads nothing then.
  //
  // A SESSION THAT ENDS WHILE SHE WORKS: every read asks through
  // `useConsoleRead()`, and a 401 makes the shell ask the seam (`recheck`).
  // When the seam confirms, the reads unmount and the sign-in stands in
  // their place carrying the seam's own sentence, announced and focused.
  // BACK WHERE SHE WAS: the card rides the URL (`?card=`), so signing in
  // again re-reads the same card. What does NOT come back: the scroll
  // position (the panels unmount with the reads). A draft typed into an act
  // panel DOES come back to the same seat (the store above, round two).
  const reading = seat.at === 'in'
  const painted = reading || seat.at === 'loading'
  const who = seat.at === 'in' ? seat.who : null
  return (
    <main className="console">
      {/* STRIP 1 · THE NON-PRODUCTION MARKER — L274, verbatim.
          DESIGN.md §6 records that this strip "is rendered NOWHERE in
          web/src" and that its three tokens were cured (§11-A2) BEFORE it
          existed, "so the strip cannot arrive carrying the defect". This is
          the strip arriving. The word it puts in amber is the marker
          itself, and A2 is what keeps it legible in both themes. */}
      <div className="sandbox">
        <b>SANDBOX</b> — non-production · every person and place is
        fictional · nothing here can reach a phone
      </div>

      {/* STRIP 2 · THE SAFETY LINE — NOT BUILT HERE, AND THAT IS THE
          MEASUREMENT, NOT AN OMISSION. DESIGN.md §6 names the existing
          component by file and line: "`router.tsx:51, 66` renders
          `<SafetyLine />` from the root route — **that is the safety line,
          structural exactly as this section requires**." It is rendered by
          the root's own `<header>` banner, so it stands above every matched
          route including this one, BY CONSTRUCTION — which is the property
          the router's own comment says was bought at the cost of a proven
          door. A second line inside this scope would compete with it in
          different words, and the law asks for one standing line, not two.

          THE RESIDUALS, raised rather than decided, and now his to rule on
          in the register: the candidate draws the sandbox strip ABOVE the
          safety line (L274 then L275) and the inherited banner puts it
          below (§11-A16); the console's own `.safety` rules in the token
          sheet (its `b` and its mono numbers) go unused (§11-A17); and the
          member surface's wording stands in, so the console's own drawn
          sentence — "it never rescues" — is on no screen, over a member
          palette that has no light theme at all (§11-A19). */}

      <div className="surface">
        <header className="mast">
          <span className="wordmark">LIBRATION</span>
          {/* aria-live: when the seat at this console changes (a session
              that ended, another tab's seat) a screen reader is told the
              name the masthead now carries. */}
          <span className="meta" aria-live="polite" tabIndex={-1}
                ref={seatName}>{seatLabel(seat)}</span>
        </header>
        {/* THE RAIL IS HERE UNCONDITIONALLY, AND §11-A4 SAYS IT MIGHT NOT
            BELONG. The candidate draws the rail on the storm screen only
            (L347); the calm screen's resting equivalent is the whisper row.
            DESIGN.md's reading is that "the rail MATERIALIZES with the
            storm" — flagged, not ruled. This shell cannot tell calm from
            storm: the queue read that would say (`GET /api/console/queue`,
            §10, BUILT) is phase 2's to wire, and the one card whose read
            exists today lives in the rail. So the rail stands, and the
            composition it produces — a masthead capped at the calm reading
            column (L85) above a storm fixture — is the visible seam that
            resolves the day the screens arrive. Raised for his eye rather
            than settled by widening his masthead. */}
        <div className="room">
          <SessionEnds.Provider value={askSeam}>
          <Drafts.Provider value={drafts}>
          <Fragment key={roomKey}>
          {/* THE CONTENT COLUMN, WHICH PHASE 1B LEFT EMPTY ON PURPOSE. Its
              comment then read "this phase has no content column… a phantom
              `<div>` that exists only to push a grid cell is scaffolding".
              The ledger is the first thing with a right to stand in it, and
              it stands there only when a card was asked for — otherwise the
              grid's first column is genuinely empty, which is the same §7.1
              answer, not a new one.

              **PHASE 2B ADDS THE CASE-ROOM ABOVE IT** (§5.6, the notice/case
              READ): both are card-scoped reads of the SAME `?card=`, so the
              case-room's live notices and the ledger's sealed record stand
              together for one card — no picker invented, the A23 precedent
              held. How an operator MOVES between the case-room (Screen 3) and
              the ledger (Screen 4) is the case-room's "Open the case-room"
              door (L344), which needs the act surfaces — phase 3. */}
          {/* THE LOGIN SEAM lands in the content column exactly where a card's
              case-room would, and disappears the moment whoami answers with an
              operator. It is the room's one offer when no one is at the seat —
              an act needs a name (DON'T 11), and signing in is how the name
              arrives. ~~The READS below (the rail's send-posture) stay open
              regardless: the acting-plane guard gates acts, never reads.~~
              Ruling 213 (issue 534): every read needs the seat now, so signed out
              this offer is the whole room. */}
          {/* THE LAST INCH stands FIRST and UNCONDITIONALLY (safety fork #2).
              It is a SEAT-scoped read — the tenant's OPEN restore-reach tasks,
              not this card's — so it does not wait on a `?card=` the way the
              case-room and ledger do; it is the standing "who is unreached"
              truth §7.3 puts on the operator's seat, and the most-at-risk
              person the machine did not reach is the first weight the seat
              meets (most-important-first). ~~Like the rail's send-posture it
              is a READ, so it stands whether or not anyone is signed in — the
              acting-plane guard gates acts, never reads;~~ (ruling 213, issue 534:
              it stands while a seat does) and when it is empty
              it is §7.1's near-dark calm, not filler.

              **THE SEAT TRAVELS INTO IT SINCE R4a**, for the case-room's own
              reason: each task now carries the RESOLVE act, the act names the
              human who closes it, and a row offers no ceremony at all when
              nobody is signed in (DON'T 11). It is only a LABEL — the
              resolver the server records comes from the signed cookie, never
              from this prop. (This read is itself gated (R3), so a signed-out
              browser meets the amber admission rather than a row; the prop
              still travels because the seat can go while the page is open.) */}
          {reading && <SessionRead session={seat}>
            <Escalations seat={who} />
          </SessionRead>}
          {/* WHAT THE MACHINE DESTROYED stands SECOND, and the order is a
              decision rather than a layout accident. Founder ruling C5-8 (the
              fifth council, 2026-08-14) put the quarantine here — *"§11-A42:
              the quarantine gets a card in the escalations grammar"* — and
              §11-A42's own second question was whether a machine-failure
              queue beside a person queue could read as if a person were
              waiting. It sits BELOW the last inch for that reason: an
              unreached PERSON outranks a destroyed RECORD, even when the
              record is an emergency, because the person is waiting now and
              the record is waiting for a judgment. Like the last inch it is
              a SEAT-scoped read that does not wait on a `?card=`, it stands
              ~~whether or not anyone is signed in (the guard gates acts, never
              reads — though this read is itself gated, so a signed-out
              browser meets the amber admission)~~ while a seat stands (ruling
              213, issue 534), and when it is empty it is
              §7.1's near-dark calm.

              **THE SEAT TRAVELS INTO IT** for the last inch's own reason:
              each row carries the RE-ADMIT act, the act names the human who
              overrules the machine, and a row offers no ceremony at all when
              nobody is signed in (DON'T 11). It is only a LABEL — the
              operator the server records comes from the signed cookie. */}
          {reading && <SessionRead session={seat}>
            <Quarantine seat={who} />
          </SessionRead>}
          {/* SCREEN 2 · STORM — the operator queue, drawn whole (LOCKED by
              the founder 2026-08-11 "build it"; landed R-4, 2026-08-28:
              GET /api/console/queue, §10's read, BUILT server-side since
              0015→0038 and fetched by nothing until this line). It stands
              THIRD, and the ordering extends C5-8's own reason rather
              than inventing one: an unreached PERSON (the last inch)
              outranks a destroyed RECORD (the quarantine), and both
              outrank the WORK QUEUE — the queue is what the seat does
              next; the two cards above are what must never wait for it.
              FLAGGED for his eye, not ruled here (its own flag — a
              first cut mis-filed it under §11-A4, which asks about the
              RAIL, not section order): whether the queue belongs above
              the quarantine on a storm day is an unfiled ordering
              question this comment raises and does not answer (docketed in
              the R-4 fix_plan banner for his sweep).
              RULED at the 4AM council, 2026-08-29 — "storm above
              quarantine on storm days" (his words; recorded here by the
              build as his scribe). The order below is the CALM order and
              is the ruled default only while the storm is not real. The
              storm-day swap is a BUILD this comment does not perform: the
              shell cannot tell calm from storm at this line — the queue
              read that would say so is fetched one mount down, never up
              here. Named, not smuggled: until that arc lands, a real
              storm renders in calm order. Like the siblings it is
              a READ and ~~stands whether or not anyone is signed in~~
              stands while a seat does (ruling 213, issue 534: the queue serves a
              member's own words and is gated); its
              rows offer no acts (the act ceremonies are their own arc,
              in the escalations grammar, with the seat's name). */}
          {reading && <Storm onOpenCard={openCard} />}
          {/* THE DISPATCHER LANE stands FOURTH (founder ruling 2026-08-29,
              "one lane, both organs"): the pages the lane sent and the
              assignments §5.4 named, each awaiting a named answer. It sits
              BELOW the storm by the C5-8 ordering's own extension — the two
              person/record cards above are what must never wait, the storm
              is what the seat does next, and this lane is how the seat
              ANSWERS and HANDS OUT that work — and the ordering is flagged
              on sheets/DISPATCH_LANE.md rather than ruled here. Its read is
              gated (born beside its three acts), so ~~a signed-out browser
              meets the amber admission, not a row~~ it mounts while a seat
              stands (ruling 213, issue 534).

              **THE SEAT TRAVELS INTO IT** for the case-room's own reason:
              every row carries an act, the act names the human, and a row
              offers no ceremony at all when nobody is signed in (DON'T 11).
              It is only a LABEL — the name the server records comes from
              the signed cookie, never from this prop. */}
          {reading && <SessionRead session={seat}>
            <Dispatch seat={who} />
          </SessionRead>}
          {reading && <SessionRead session={seat}>
            <OnCallRoster seat={who} />
          </SessionRead>}
          {/* Issue 528: the shield seats' record requests; any other seat's
              read answers 403 and the panel renders nothing. */}
          {reading && <SessionRead session={seat}>
            <RecordRequests seat={who} />
          </SessionRead>}
          {/* Issue 652: open appeals on this campus, each showing only what
              this seat may do (answer, take over, or why neither). */}
          {reading && <SessionRead session={seat}>
            <Appeals seat={who} />
          </SessionRead>}
          {reading && <SessionRead session={seat}>
            <Retention seat={who} />
          </SessionRead>}
          {reading && <SessionRead session={seat}><EmergencyHandoff seat={who} cardId={card} /></SessionRead>}
          {reading && <SessionRead session={seat}>
            <ConsoleHealth seat={who} />
            <StaleTasks seat={who} />
          </SessionRead>}
          {seat.at === 'out' && <SignIn onSignedIn={onSignedIn} ended={seat.ended} />}
          {/* THE SEAT TRAVELS INTO THE CASE-ROOM, because the act there names
              a human: the panel shows WHO will sign, and shows no signature
              affordance at all when nobody is signed in (DON'T 11). It is
              only a LABEL — the approver the server records comes from the
              signed cookie, never from this prop. */}
          {reading && card && (
            <CaseRoom
              key={`caseroom:${card}`}
              cardId={card}
              seat={who}
            />
          )}
          {reading && card && <SessionRead session={seat} cardId={card}>
            <CardNoticeActions cardId={card} seat={who} holdToSignStore={cardNoticeHoldStore} collapsed />
          </SessionRead>}
          {/* THE SEAT TRAVELS INTO THE LEDGER SINCE C2-3, and for a reason
              one over from the case-room's: the export takes NO name (asking
              is free), but since 2026-08-13 the route behind it carries
              `Depends(require_operator)` because its sealed payloads name
              people. An `<a download>` cannot show a 401 — the browser saves
              the refusal under the proof's own filename — so the ledger
              withholds the link and says why. The READ above it stands
              regardless: the entries and the chain header are open. */}
          {/* 2026-09-28 · PR-34 clarification: the preceding Ledger read
              comment is historical. The current ledger GET requires an
              operator (2026-08-27); its read now follows SessionRead too.
              ~~Queue, notice and send-posture GETs remain open.~~ Ruling 213
              (2026-10-01, landed 2026-11-24, issue 534) gated those three too. */}
          {/* THE HOLDS stand BETWEEN the case-room and the ledger, and the
              placement is a decision rather than a layout accident (THE
              LAST MILE · arc 1, his "close the loop before deploying it",
              2026-08-29). They are card-scoped like both neighbours and
              wait on the same `?card=`. ABOVE the ledger because the
              ledger is the SEALED RECORD of what already happened and this
              is what is still owed — the same most-important-first
              ordering C5-8 used to put an unreached PERSON above a
              destroyed RECORD. BELOW the case-room because the notices
              are what an operator reads before deciding anything, and one
              of these four acts ENDS one of them.

              **THE SEAT TRAVELS INTO IT** for the case-room's own reason:
              every hold carries an act, each act names the human who
              releases it, and a row offers no ceremony at all when nobody
              is signed in (DON'T 11). It is only a LABEL — the name the
              server records comes from the signed cookie, never from this
              prop. (This read is itself gated, born beside its two new
              acts, so ~~a signed-out browser meets the amber admission
              rather than a row~~ it mounts while a seat stands, ruling 213.)
              */}
          {reading && card && <SessionRead session={seat} cardId={card}>
            <Holds cardId={card} seat={who} />
          </SessionRead>}
          {reading && card && <LateDisposition key={`late-disposition:${card}`} cardId={card} session={seat} />}
          {reading && card && <SessionRead session={seat} cardId={card}><CardWorkActions key={`card-work-actions:${card}`} cardId={card} seat={who} /></SessionRead>}
          {reading && card && <SessionRead session={seat} cardId={card}>
            <Ledger cardId={card} seat={who} />
          </SessionRead>}
          {/* THE SEAT TRAVELS INTO THE RAIL SINCE R2, for the case-room's own
              reason: the `Sends` row now carries the FREEZE SWITCH, the act
              names the human who throws it, and a rail offers no ceremony at
              all when nobody is signed in (DON'T 11). It is only a LABEL —
              the human the server records comes from the signed cookie, never
              from this prop. ~~The READ above it stands regardless: the
              acting-plane guard gates acts, never reads.~~ Ruling 213 (issue 534):
              the card is painted while the seat resolves and READ only once
              a seat stands. */}
          {painted && <ThisSeat seat={who} reading={reading} />}
          </Fragment>
          </Drafts.Provider>
          </SessionEnds.Provider>
        </div>
      </div>
    </main>
  )
}
