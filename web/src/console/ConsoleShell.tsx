import { useCallback, useEffect, useState } from 'react'

import './console-tokens.css'
import './console-shell.css'
import { CaseRoom } from './CaseRoom'
import { Escalations } from './Escalations'
import { Ledger } from './Ledger'

// THE OPERATOR CONSOLE'S SHELL — pilot arc A · phase 1B, the first React
// surface on the seated law.
//
// The law is `design/console/DESIGN.md`, extracted from the founder's
// locked candidate; every `L<n>` here cites that HTML. This file builds
// §6's spine and §4's voices and NOTHING MORE — no brief, no case, no act,
// no hold-ring, no freeze face. §5.8/§11-A7 blocks the gravest control on
// his ruling and phase 3 owns it.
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
type WhoAmI = {
  operator_id: string
  handle: string
  display_name: string
  tenant_id: string
  seat: string
}

type SeatState =
  | { at: 'loading' }
  | { at: 'in'; who: WhoAmI }
  | { at: 'out' }
  | { at: 'error' }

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

function useSeat(): { seat: SeatState; refresh: () => void } {
  const [seat, setSeat] = useState<SeatState>({ at: 'loading' })
  const refresh = useCallback(() => {
    setSeat({ at: 'loading' })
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
        setSeat(w ? { at: 'in', who: w as WhoAmI } : { at: 'out' })
      })
      .catch(() => {
        if (live) setSeat({ at: 'error' })
      })
    return () => {
      live = false
    }
  }, [])
  useEffect(() => refresh(), [refresh])
  return { seat, refresh }
}

// THE LOGIN SEAM — minimal, and the SHAPE of auth real even though the seats
// are fictional. An operator signs in against the seeded directory; the server
// mints the signed session (session.py). Real SSO replaces this form at T1;
// the whoami surface above does not change when it does.
function SignIn({ onSignedIn }: { onSignedIn: () => void }) {
  const [handle, setHandle] = useState('')
  const [password, setPassword] = useState('')
  const [state, setState] = useState<'idle' | 'sending' | 'refused' | 'failed'>(
    'idle',
  )

  async function submit(e: React.FormEvent) {
    e.preventDefault()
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
      if (!r.ok) throw new Error(r.statusText)
      onSignedIn()
    } catch {
      setState('failed')
    }
  }

  return (
    <section className="card signin" aria-label="Operator sign-in">
      <h3>Sign in to the console</h3>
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
      <form onSubmit={submit}>
        <label htmlFor="op-handle">Operator handle</label>
        <input
          id="op-handle"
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
    </section>
  )
}

// The subset of `SendPosture` (`packages/spine/console/posture.py`) this
// surface actually renders. The model also carries `frozen_globally`,
// `frozen_for_campus`, `scope` and `at`; the law draws ONE `Sends` row
// (§5.5, L350), so those four are read by the API and shown by nothing.
// Declared nowhere rather than declared and unused — a type that promises
// a field no pixel carries is the same soft claim in another layer.
type SendPosture = {
  sends_open: boolean
  thrown_by: string | null
  reason: string | null
}

function ThisSeat() {
  const [posture, setPosture] = useState<SendPosture | null>(null)
  const [unread, setUnread] = useState(false)

  useEffect(() => {
    let live = true
    fetch('/api/console/send-posture')
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(r.statusText))))
      // A 200 WHOSE BODY *PARSES TO A FALSY VALUE* IS A READ THAT DID NOT
      // ANSWER, and it takes the same admission as a read that failed.
      //
      // **THE SENTENCE HERE USED TO SAY "carrying no payload", AND THAT
      // NAMED THE WRONG MECHANISM** (F6). A truly EMPTY 200 never reaches
      // this branch at all — `r.json()` rejects on zero bytes and the
      // `.catch` below already admits it. What this guard is actually for
      // is a body that parses fine and is falsy: `null`, `0`, `false`, `""`.
      // Those arrive as a resolved value, and both branches below are gated
      // on truthiness — so without this the card would sit painted and
      // permanently blank, a silent nothing (DON'T 6) wearing the one
      // appearance this rail reserves for a read still in flight. The cure
      // was always right; the comment described a different bug, and a
      // comment that mis-names the mechanism is how the next hand deletes
      // the guard for being redundant.
      .then((p) => {
        if (!live) return
        if (p) setPosture(p as SendPosture)
        else setUnread(true)
      })
      .catch(() => { if (live) setUnread(true) })
    return () => { live = false }
  }, [])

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
            four appearing here. */}

        {/* LOADING IS THIS — the shell already painted, and this row not yet
            materialized (§7.2, §11-A5b). No spinner exists in the product
            (DON'T 10), and a skeleton row would mimic content that may not
            arrive at all. */}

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
                <span className="v">{posture.reason}</span>
              </div>
            )}
          </>
        )}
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
function askedCard(): string | null {
  return new URLSearchParams(window.location.search).get('card')
}

export function ConsoleShell() {
  const card = askedCard()
  const { seat, refresh } = useSeat()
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
          <span className="meta">{seatLabel(seat)}</span>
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
          <Escalations seat={seat.at === 'in' ? seat.who : null} />
          {seat.at === 'out' && <SignIn onSignedIn={refresh} />}
          {/* THE SEAT TRAVELS INTO THE CASE-ROOM, because the act there names
              a human: the panel shows WHO will sign, and shows no signature
              affordance at all when nobody is signed in (DON'T 11). It is
              only a LABEL — the approver the server records comes from the
              signed cookie, never from this prop. */}
          {card && (
            <CaseRoom
              cardId={card}
              seat={seat.at === 'in' ? seat.who : null}
            />
          )}
          {card && <Ledger cardId={card} />}
          <ThisSeat />
        </div>
      </div>
    </main>
  )
}
