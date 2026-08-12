import { useEffect, useState } from 'react'

import './console-tokens.css'
import './console-shell.css'
import { CaseRoom } from './CaseRoom'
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

// **THE SEAT, AND THE ONE THING I COULD NOT MEASURE.**
//
// §6 says the masthead's mono meta carries `campus · time · the named
// seat`, and the candidate draws exactly one such string (L284). It draws
// NO session-less variant, and neither does DESIGN.md — so there is no
// "placeholder" to transcribe, only the seat itself. Recorded rather than
// invented, and now standing in the register as §11-A14.
//
// T0 has no session layer to ask instead: `packages/spine/api/console_api.py`
// states the house posture in its own words — "§6 puts SSO in Phase 2, so
// there is no session layer to authenticate against". `ReportPage.tsx` meets
// the same wall on the member surface and answers it the same way, with a
// named fixture (`DEV_MEMBER`) that the session layer replaces.
//
// **WHAT KEEPS A FIXTURE HONEST HERE IS THE STRIP, STRUCTURALLY.** The
// SANDBOX line below says on every console screen that every person and
// place is fictional. That is why DON'T 11 ("no anonymous gravity") is met
// by rendering the drawn seat rather than by rendering a blank: a screen
// where an act could be taken without a name on it is the violation, and
// this shell takes no acts at all yet.
//
// The rail is held to a stricter rule than the masthead, deliberately —
// see `ThisSeat`.
const DEMO_SEAT = 'Meridian Ridge · Tue 20:04 · desk R. Okafor'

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
          <span className="meta">{DEMO_SEAT}</span>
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
          {card && <CaseRoom cardId={card} />}
          {card && <Ledger cardId={card} />}
          <ThisSeat />
        </div>
      </div>
    </main>
  )
}
