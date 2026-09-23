import { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react'

import './console-tokens.css'
import './console-shell.css'
import { CaseRoom } from './CaseRoom'
import { Dispatch } from './Dispatch'
import { Escalations } from './Escalations'
import { Holds } from './Holds'
import { Ledger } from './Ledger'
import { Quarantine } from './Quarantine'
import { Storm } from './Storm'
import { CampusSends } from './CampusSends'
import { validSeat, copyActor } from './freezeReview'
import type { Seat as WhoAmI } from './freezeReview'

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
// keeps its own `DEV_MEMBER`: the member surface's session is a separate seam,
// not this arc's.
type RefreshOrigin = { kind: 'reload' | 'signin'; generation: number }
type SeatState = ({ at: 'loading'; origin?: RefreshOrigin } | { at: 'in'; who: WhoAmI } | { at: 'out' } | { at: 'error' }) & { generation: number }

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

function useSeat(beforeResult: (generation: number, origin?: RefreshOrigin) => void) {
  const generation = useRef(0)
  const [seat, setSeat] = useState<SeatState>({ at: 'loading', generation: 0 })
  const refresh = useCallback(async (origin?: RefreshOrigin) => {
    if (origin && origin.generation !== generation.current) return
    const request = ++generation.current
    setSeat({ at: 'loading', generation: request, origin })
    const settle = (result: SeatState) => {
      if (request !== generation.current) return
      beforeResult(request, origin)
      setSeat(result)
    }
    try {
      const response = await fetch('/api/console/session/whoami')
      if (request !== generation.current) return
      if (response.status === 401) { settle({ at: 'out', generation: request }); return }
      if (response.status !== 200) throw new Error('seat unavailable')
      const body: unknown = await response.json()
      if (request !== generation.current) return
      if (!validSeat(body)) throw new Error('seat invalid')
      settle({ at: 'in', who: copyActor(body), generation: request })
    } catch {
      settle({ at: 'error', generation: request })
    }
  }, [beforeResult])
  useEffect(() => { void refresh(); return () => { generation.current++ } }, [refresh])
  const revoke = useCallback((expected: number) => {
    if (expected !== generation.current) return false
    const next = ++generation.current
    setSeat({ at: 'error', generation: next })
    return true
  }, [])
  return { seat, refresh, revoke }
}

/** THE T1 CROSSING's front door — the exact path `session.py` names inside its
 *  own retirement sentence (`_PASSWORD_RETIRED`). */
const OIDC_START = '/api/console/session/oidc/start'

// THE LOGIN SEAM — minimal, and the SHAPE of auth real even though the seats
// are fictional. An operator signs in against the seeded directory; the server
// mints the signed session (session.py). The whoami surface above does not
// change when the campus crosses to its IdP — and neither does this form's
// job: it either signs a seat in, or it says the door it fronts has retired.
//
// **THE 410 BRANCH IS THE ONLY THING ARC-η ADDED HERE, AND IT EXISTS BECAUSE
// THE ALTERNATIVE WAS A LIE.** When `SPINE_OIDC_*` is configured the server
// retires the password path; without this branch that answer fell into `!r.ok`
// and this form told the operator "The sign-in could not be sent. Please try
// again." forever — a dead end, and an instruction to retry a door that is
// closed for good. The server's own sentence is rendered VERBATIM (it names
// the ruling and the door that replaced this one) beside a link to it.
function SignIn({ onSignedIn, sectionRef, headingRef }: {
  onSignedIn: () => Promise<void>
  sectionRef: React.RefObject<HTMLElement | null>
  headingRef: React.RefObject<HTMLHeadingElement | null>
}) {
  const [handle, setHandle] = useState('')
  const [password, setPassword] = useState('')
  const [retired, setRetired] = useState('')
  const [state, setState] = useState<
    'idle' | 'sending' | 'refused' | 'failed' | 'retired'
  >('idle')
  const attempt = useRef(0), submitting = useRef(false)
  const retiredLink = useRef<HTMLAnchorElement>(null), retiredFocus = useRef<Element | null>(null)
  useEffect(() => () => { attempt.current++; submitting.current = false }, [])
  useLayoutEffect(() => {
    const prior = retiredFocus.current; retiredFocus.current = null
    if (state === 'retired' && prior && !prior.isConnected && document.activeElement === document.body) retiredLink.current?.focus()
  }, [state])

  async function submit(e: React.FormEvent) {
    e.preventDefault()
    if (submitting.current || !handle.trim() || !password) return
    submitting.current = true
    const request = ++attempt.current
    const current = () => attempt.current === request
    setState('sending')
    try {
      const r = await fetch('/api/console/session/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ handle, password }),
      })
      if (!current()) return
      // The anti-oracle refusal (session.py): one message, handle or password.
      if (r.status === 401) {
        submitting.current = false
        setState('refused')
        return
      }
      if (r.status === 410) {
        const body = (await r.json().catch(() => ({}))) as { detail?: unknown }
        if (!current()) return
        setRetired(
          typeof body.detail === 'string'
            ? body.detail
            : 'This campus signs in through its identity provider.',
        )
        retiredFocus.current = sectionRef.current?.contains(document.activeElement) ? document.activeElement : null
        submitting.current = false
        setState('retired')
        return
      }
      if (!r.ok) throw new Error(r.statusText)
      await onSignedIn()
      if (!current()) return
      submitting.current = false
      setState('idle')
    } catch {
      if (!current()) return
      submitting.current = false
      setState('failed')
    }
  }

  return (
    <section ref={sectionRef} className="card signin" aria-label="Operator sign-in" aria-busy={state === 'sending'}
      onBlurCapture={event => {
        if (retiredFocus.current !== event.target) return
        const next = event.relatedTarget
        retiredFocus.current = next instanceof Element && sectionRef.current?.contains(next) ? next : null
      }}>
      <h3 ref={headingRef} tabIndex={-1}>Sign in to the console</h3>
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
          <a ref={retiredLink} className="fill" href={OIDC_START}>
            Sign in with your campus account
          </a>
        </>
      ) : (
        <form onSubmit={submit}>
          <label htmlFor="op-handle">Operator handle</label>
          <input
            id="op-handle"
            autoComplete="username"
            value={handle}
            onChange={(e) => setHandle(e.target.value)}
            readOnly={state === 'sending'}
          />
          <label htmlFor="op-password">Password</label>
          <input
            id="op-password"
            type="password"
            autoComplete="current-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            readOnly={state === 'sending'}
          />
          <button
            type="submit"
            className="fill"
            disabled={state !== 'sending' && (!handle.trim() || !password)}
            aria-disabled={state === 'sending'}
          >
            {state === 'sending' ? 'Signing in…' : 'Sign in'}
          </button>
        </form>
      )}
    </section>
  )
}

// The untimed campus-send consumer now owns the rail read and the two
// exact-review acts. The replaced timer/cover and speculative attribution
// comments remain in the frozen original source preserved by this packet.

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
function askedCard(): string | null {
  return new URLSearchParams(window.location.search).get('card')
}

export function ConsoleShell() {
  const card = askedCard()
  const shell = useRef<HTMLElement>(null), recovery = useRef<HTMLButtonElement>(null)
  const signin = useRef<HTMLElement>(null), signinHeading = useRef<HTMLHeadingElement>(null), identity = useRef<HTMLSpanElement>(null)
  const removedFocus = useRef<{ owner: Element; scope: HTMLElement; generation: number } | null>(null)
  const beforeResult = useCallback((generation: number, origin?: RefreshOrigin) => {
    const scope = origin?.kind === 'reload' ? recovery.current : origin?.kind === 'signin' ? signin.current : null
    const owner = scope?.contains(document.activeElement) ? document.activeElement : null
    removedFocus.current = owner && scope ? { owner, scope, generation } : null
  }, [])
  const { seat, refresh, revoke } = useSeat(beforeResult)
  const onUnauthorized = useCallback(() => {
    // Public reads remain available without a seat. Their refusal cannot
    // revoke absent authority or manufacture another identity generation.
    if (seat.at !== 'in') return
    const prior = shell.current?.contains(document.activeElement) ? document.activeElement : null
    if (revoke(seat.generation)) removedFocus.current = prior && shell.current
      ? { owner: prior, scope: shell.current, generation: seat.generation + 1 } : null
  }, [revoke, seat.generation, seat.at])
  useLayoutEffect(() => {
    const prior = removedFocus.current; removedFocus.current = null
    // Child recovery wins. Only the exact removed control can ask the Shell
    // to recover otherwise-lost focus; unrelated surviving focus stays put.
    if (!prior || prior.generation !== seat.generation || prior.owner.isConnected || document.activeElement !== document.body) return
    if (seat.at === 'error') recovery.current?.focus()
    if (seat.at === 'out') signinHeading.current?.focus()
    if (seat.at === 'in') identity.current?.focus()
  }, [seat])
  return (
    <main className="console" ref={shell} onBlurCapture={event => {
      // A queued result does not own focus after the operator leaves its
      // surface, even if the outside control also disappears before commit.
      const prior = removedFocus.current
      if (!prior || prior.owner !== event.target) return
      const next = event.relatedTarget
      removedFocus.current = next instanceof Element && prior.scope.contains(next)
        ? { ...prior, owner: next } : null
    }}>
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
          <span ref={identity} tabIndex={-1} className="meta">{seatLabel(seat)}</span>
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
              arrives. The READS below (the rail's send-posture) stay open
              regardless: the acting-plane guard gates acts, never reads. */}
          {/* THE LAST INCH stands FIRST and UNCONDITIONALLY (safety fork #2).
              It is a SEAT-scoped read — the tenant's OPEN restore-reach tasks,
              not this card's — so it does not wait on a `?card=` the way the
              case-room and ledger do; it is the standing "who is unreached"
              truth §7.3 puts on the operator's seat, and the most-at-risk
              person the machine did not reach is the first weight the seat
              meets (most-important-first). Like the rail's send-posture it is
              a READ, so it stands whether or not anyone is signed in — the
              acting-plane guard gates acts, never reads; and when it is empty
              it is §7.1's near-dark calm, not filler.

              **THE SEAT TRAVELS INTO IT SINCE R4a**, for the case-room's own
              reason: each task now carries the RESOLVE act, the act names the
              human who closes it, and a row offers no ceremony at all when
              nobody is signed in (DON'T 11). It is only a LABEL — the
              resolver the server records comes from the signed cookie, never
              from this prop. (This read is itself gated (R3), so a signed-out
              browser meets the amber admission rather than a row; the prop
              still travels because the seat can go while the page is open.) */}
          <Escalations seat={seat.at === 'in' ? seat.who : null} sessionVersion={seat.generation} onUnauthorized={onUnauthorized} />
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
              whether or not anyone is signed in (the guard gates acts, never
              reads — though this read is itself gated, so a signed-out
              browser meets the amber admission), and when it is empty it is
              §7.1's near-dark calm.

              **THE SEAT TRAVELS INTO IT** for the last inch's own reason:
              each row carries the RE-ADMIT act, the act names the human who
              overrules the machine, and a row offers no ceremony at all when
              nobody is signed in (DON'T 11). It is only a LABEL — the
              operator the server records comes from the signed cookie. */}
          <Quarantine seat={seat.at === 'in' ? seat.who : null} sessionVersion={seat.generation} onUnauthorized={onUnauthorized} />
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
              a READ and stands whether or not anyone is signed in; its
              rows offer no acts (the act ceremonies are their own arc,
              in the escalations grammar, with the seat's name). */}
          <Storm />
          {/* THE DISPATCHER LANE stands FOURTH (founder ruling 2026-08-29,
              "one lane, both organs"): the pages the lane sent and the
              assignments §5.4 named, each awaiting a named answer. It sits
              BELOW the storm by the C5-8 ordering's own extension — the two
              person/record cards above are what must never wait, the storm
              is what the seat does next, and this lane is how the seat
              ANSWERS and HANDS OUT that work — and the ordering is flagged
              on sheets/DISPATCH_LANE.md rather than ruled here. Its read is
              gated (born beside its three acts), so a signed-out browser
              meets the amber admission, not a row.

              **THE SEAT TRAVELS INTO IT** for the case-room's own reason:
              every row carries an act, the act names the human, and a row
              offers no ceremony at all when nobody is signed in (DON'T 11).
              It is only a LABEL — the name the server records comes from
              the signed cookie, never from this prop. */}
          <Dispatch seat={seat.at === 'in' ? seat.who : null} sessionVersion={seat.generation} onUnauthorized={onUnauthorized} />
          {(seat.at === 'out' || (seat.at === 'loading' && seat.origin?.kind === 'signin')) &&
            <SignIn sectionRef={signin} headingRef={signinHeading}
              onSignedIn={() => refresh({ kind: 'signin', generation: seat.at === 'loading' ? seat.origin!.generation : seat.generation })} />}
          {(seat.at === 'error' || (seat.at === 'loading' && seat.origin?.kind === 'reload')) &&
            <button ref={recovery} type="button" className="ghost" aria-disabled={seat.at === 'loading'} aria-busy={seat.at === 'loading'}
              onClick={() => { if (seat.at === 'error') refresh({ kind: 'reload', generation: seat.generation }) }}>
              {seat.at === 'loading' ? 'Reading operator session' : 'Reload operator session'}
            </button>}
          {/* THE SEAT TRAVELS INTO THE CASE-ROOM, because the act there names
              a human: the panel shows WHO will sign, and shows no signature
              affordance at all when nobody is signed in (DON'T 11). It is
              only a LABEL — the approver the server records comes from the
              signed cookie, never from this prop. */}
          {card && (
            <CaseRoom
              cardId={card}
              seat={seat.at === 'in' ? seat.who : null} sessionVersion={seat.generation} onUnauthorized={onUnauthorized}
            />
          )}
          {/* THE SEAT TRAVELS INTO THE LEDGER SINCE C2-3, and for a reason
              one over from the case-room's: the export takes NO name (asking
              is free), but since 2026-08-13 the route behind it carries
              `Depends(require_operator)` because its sealed payloads name
              people. An `<a download>` cannot show a 401 — the browser saves
              the refusal under the proof's own filename — so the ledger
              withholds the link and says why. The READ above it stands
              regardless: the entries and the chain header are open. */}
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
              acts, so a signed-out browser meets the amber admission
              rather than a row.) */}
          {card && <Holds cardId={card} seat={seat.at === 'in' ? seat.who : null} sessionVersion={seat.generation} onUnauthorized={onUnauthorized} />}
          {card && <Ledger cardId={card} seat={seat.at === 'in' ? seat.who : null} sessionVersion={seat.generation} onUnauthorized={onUnauthorized} />}
          {/* THE SEAT TRAVELS INTO THE RAIL SINCE R2, for the case-room's own
              reason: the `Sends` row now carries the FREEZE SWITCH, the act
              names the human who throws it, and a rail offers no ceremony at
              all when nobody is signed in (DON'T 11). It is only a LABEL —
              the human the server records comes from the signed cookie, never
              from this prop. The READ above it stands regardless: the
              acting-plane guard gates acts, never reads. */}
          <CampusSends seat={seat.at === 'in' ? seat.who : null} sessionVersion={seat.generation}
            onUnauthorized={onUnauthorized} />
        </div>
      </div>
    </main>
  )
}
