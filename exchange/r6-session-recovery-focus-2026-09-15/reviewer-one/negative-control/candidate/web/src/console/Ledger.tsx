import { useEffect, useRef, useState } from 'react'

import {GUARDED_ADMISSION, useGuardedSession} from './consoleSession'
import type {Seat, SessionBoundary} from './consoleSession'
export type {Seat} from './consoleSession'

import { sentence } from './lexicon'

// THE LEDGER — SCREEN 4, the sealed-record read surface (DESIGN.md §5.7).
//
// PILOT ARC A · phase 2. Every claim on this surface arrives on the wire
// from `GET /api/console/cards/{id}/ledger`; nothing here is a fixture and
// nothing here is computed from a guess. That is the rail's rule from phase
// 1b, extended to a whole screen: a readout of machine state filled from
// anything but the machine is a claim nobody checked, and on THIS screen —
// the one whose entire job is that the record can be doubted — an invented
// value is the console asserting its own record is intact.
//
// **THE FOUR THINGS THIS SURFACE REFUSES TO RENDER, each because the wire
// does not serve it and inventing it would put words in the record's mouth:**
//
//  1. **A HUMAN HEADLINE THIS BUILD AUTHORED.** The candidate draws sentences
//     — "Case opened — gas odor, Halvorsen Hall" (L426) — and the wire serves
//     `spine.events.literal`, a machine-minted term from a closed vocabulary
//     (`spine.event_literals`). This screen refused to bridge them until the
//     founder ruled: **R8, 2026-08-12 — "A20: HIS DRAWN SENTENCES ARE LAW."**
//     So the bridge is now `lexicon.ts`, it carries HIS three headlines and
//     nothing else, and every other literal still renders as itself in the
//     machine voice — 72 of the 81 words after the A35-RAT sitting, each
//     still on §11-A35 for his hand. The
//     refusal did not weaken; it got a ruling and a machine-checked domain.
//  2. **A DISPLAY NAME.** `actor_ref` is a tenant-registry identity ref
//     (`dean-okonkwo`), not the `D. Rivera` the candidate draws (L431).
//     There is no name registry to resolve it against — the same session
//     wall §11-A14 records for the masthead's seat. The ref renders as the
//     ref.
//  3. **THE PAYLOAD'S CONTENTS.** `read_ledger` carries the payload's KEYS
//     and never its values (its docstring says why: `spine.events.payload`
//     is unshielded jsonb and this is the operator surface). This screen
//     renders neither — the candidate draws no such element, and a keys row
//     would be an invention with nothing forcing it. The wire keeps them for
//     the day a body-renderer is drawn.
//  4. **THE FATES AND THE CORRECTION BODY** (L432–443) — `spine.
//     delivery_projections` and `notices.correction_event_id` are phase 2b's
//     read. The rows are not "coming soon" placeholders here; they are
//     absent, which is §7.1's law (nothing to show is nothing shown).
//
// The one thing it renders that the candidate does not draw HERE is the
// breakage panel: he ships `.breakage` on the storm rail (L358–360) with
// nothing to say. §2.3 makes alarm-red truth-of-breakage ONLY, and a chain
// that broke is that truth — so it earns the register on the surface whose
// header states the chain's condition. Flagged as an invention of placement,
// not of grammar.

/** The chain's condition — §5.7's header, and every number carries its
 *  basis. `checked`/`unchecked` exist because "verified" on its own is a
 *  soft claim (DON'T 4): a database walk can prove the bytes and the
 *  linkage, and cannot reach the Merkle root or the RFC-3161 anchor
 *  without the export and a CA pinned out of band. */
export type ChainCondition = {
  entries: number
  breaks: number
  first_break: string | null
  at: string
  checked: string[]
  unchecked: string[]
}

export type LedgerEntry = {
  event_id: string
  seq: number
  literal: string
  actor_type: string
  actor_ref: string
  recorded_at: string
}

export type CardLedger = {
  card_id: string
  entries: LedgerEntry[]
  chain: ChainCondition
}

/** 24-hour local clock, no dependency and no locale surprise.
 *  `toTimeString()` is `"20:12:03 GMT+0000 (…)"` — the first five characters
 *  are the candidate's `.when` (L425) and the first eight are its sealchip's
 *  `sealed 20:12:03` (L428). */
function clock(iso: string, seconds = false) {
  const d = new Date(iso)
  if (Number.isNaN(d.getTime())) return ''
  return d.toTimeString().slice(0, seconds ? 8 : 5)
}

/** Who acted, in the voice their KIND earns (§3.1, §5.7's `who` line).
 *
 *  The three words come from `spine.events.actor_type`'s own CHECK
 *  vocabulary — `human` · `ai_run` · `system_job` — not from prose this
 *  build invented. A human's act reads "act of <name>" (L431); a machine's
 *  reads "by <ref>" (L427), and the ref is mono because the machine minted
 *  it. A ledger where the two render identically is DON'T 11 lost at the
 *  last inch: the record would stop saying whether a person was in the loop.
 */
function Who({ entry }: { entry: LedgerEntry }) {
  const human = entry.actor_type === 'human'
  const kind = entry.actor_type === 'ai_run'
    ? 'a model run'
    : entry.actor_type === 'system_job' ? 'a system job' : null
  return (
    <div className="who">
      {human ? 'act of ' : 'by '}
      <b className={human ? undefined : 'mono'}>{entry.actor_ref}</b>
      {kind ? ` · ${kind}` : null}
    </div>
  )
}

/** §5.7's entry headline — his sentence, or his machine's term.
 *
 *  One gate, so no caller can render a literal one way here and another way
 *  in the next entry: `lexicon.ts` answers or it does not, and the answer
 *  decides BOTH the words and the face they are set in. */
function Headline({ literal }: { literal: string }) {
  const said = sentence(`event:${literal}`)
  return <h4 className={said ? undefined : 'mono'}>{said ?? literal}</h4>
}

/** §5.7's header. **The register is earned by the state, never by the row
 *  existing** (§5.5's law, one screen over): a clean walk is a seal chip in
 *  teal; a broken one may not wear the record's own mark, because the mark
 *  would be asserting the thing that just failed. */
function ChainHead({ chain }: { chain: ChainCondition }) {
  const broken = chain.breaks > 0
  return (
    <>
      <div className="lhead">
        <h3>The ledger</h3>
        <span className="verify">
          {broken ? (
            // NOT a `.sealchip`. Teal is the sealed record's own colour and
            // this is the record failing to prove itself.
            <span className="mono">
              {`chain UNVERIFIED · ${chain.entries} entries · `}
              {`${chain.breaks} break${chain.breaks === 1 ? '' : 's'}`}
            </span>
          ) : (
            <span className="sealchip">
              {`chain verified ${clock(chain.at)} · ${chain.entries} `}
              {`entries · 0 breaks`}
            </span>
          )}
        </span>
      </div>

      {/* THE ALARM REGISTER, and the only place this console spends it.
          §7.3: a refusal is not breakage and never takes alarm; §2.3: alarm
          is "truth-of-breakage ONLY". DON'T 5 — the count never stands
          alone: the first break is named in its own words. */}
      {broken && (
        <div className="breakage">
          <b>The chain does not verify.</b>{' '}
          {chain.first_break}
          {' — the record cannot prove itself here. The export below still '}
          {'carries what exists; a skeptic verifying it offline will reach '}
          {'the same conclusion, which is the alarm working.'}
        </div>
      )}

      {/* VOICE 3 — the honest machine, on the underside of the header
          (§4). Without this line "verified" would imply five layers where a
          database walk can only prove two, which is DON'T 4's soft claim in
          the one place it would matter most. */}
      <div className="who">
        {`this walk checked ${chain.checked.join(' + ')}, genesis-rooted, `}
        {`over the campus's whole chain — it did not check `}
        {`${chain.unchecked.join(', ')}, which need the export and a CA you `}
        {`pin out of band.`}
      </div>
    </>
  )
}

/** WHO IS AT THE SEAT — the server's own answer (`session/whoami`), passed
 *  down rather than re-fetched: the masthead already asked. The shape
 *  `CaseRoom.tsx` and `Escalations.tsx` already take, for the same reason,
 *  declared locally by the same house rule they follow. */
// The ledger route is guarded (2026-08-27); historical public-read comments
// below are not the current admission contract.

export function Ledger(
  { cardId, seat: suppliedSeat = null, sessionVersion = 0, onUnauthorized }: { cardId: string; seat?: Seat | null } & SessionBoundary,
) {
  const {seat, visit, current, revoke} = useGuardedSession(suppliedSeat, sessionVersion, onUnauthorized, cardId)
  const [stored, setLed] = useState<CardLedger | null>(null)
  const readVisit = useRef(visit)
  const led = seat && readVisit.current === visit ? stored : null
  const [refused, setRefused] = useState<string | null>(null)

  useEffect(() => {
    if (!seat) return
    let live = true
    readVisit.current = visit
    setLed(null)
    setRefused(null)
    fetch(`/api/console/cards/${cardId}/ledger`)
      .then(async (r) => {
        if (!live || !current()) return
        if (r.status === 401) {revoke(); return}
        if (r.ok) return r.json()
        // THE REFUSAL CARRIES ITS OWN REASON, and the reason is the
        // server's, not one this surface guessed (§7.3: mark + reason,
        // never a silent drop). The API's refusal is deliberately FLAT —
        // it does not say whether the card is absent, foreign, or merely
        // unsealed — so this surface must not narrow it either.
        const body = await r.json().catch(() => null)
        throw new Error(body?.detail || `the read failed (${r.status})`)
      })
      // A 200 whose parsed body is FALSY answers nothing. Both branches
      // below are gated on a value, so without this the screen would sit
      // blank forever wearing the appearance reserved for a read still in
      // flight — `ConsoleShell.tsx` meets the identical case on the rail.
      .then((l) => {
        if (!live || !current()) return
        if (l) setLed(l as CardLedger)
        else setRefused('the read answered with no record')
      })
      .catch((e: Error) => { if (live && current()) setRefused(e.message) })
    return () => { live = false }
  }, [cardId, visit, current, revoke])

  // LOADING IS NOTHING (§7.2, DON'T 10). No spinner exists in this product
  // and a skeleton would mimic entries that may not exist; the shell is
  // already painted and this column materializes when the read lands.
  if (!seat) return <section className="ledgrid"><div className="who" role="status"><b>✕ no ledger</b>{` — ${GUARDED_ADMISSION}`}</div></section>
  if (!led && (!refused || readVisit.current !== visit)) return null

  return (
    <section className="ledgrid">
      {readVisit.current === visit && refused && (
        // A QUIET MARK AND A REASON — never alarm. A read that was refused
        // is the system behaving (§7.3); the alarm register belongs to the
        // chain having broken, which is a different fact entirely.
        <div className="who">
          <b>✕ no ledger</b>
          {` — ${refused}`}
        </div>
      )}

      {led && (
        <>
          <ChainHead chain={led.chain} />

          {/* §7.1 — a card with nothing sealed is a sentence in the calm
              voice, not a zero-state card and not an illustration. */}
          {led.entries.length === 0 && (
            <p>Nothing is sealed under this card yet.</p>
          )}

          {led.entries.map((e) => (
            <article className="lentry" key={e.event_id}>
              <span className="when">{clock(e.recorded_at)}</span>
              <div>
                {/* HIS SENTENCE WHERE HE DREW ONE, THE MACHINE'S OWN TERM
                    WHERE HE DID NOT — and the VOICE moves with it (§3.1/§5.7).
                    `.lentry h4`'s own rule has always been `var(--ui)`, his
                    human face; only this element's `.mono` class overrode it
                    while the headline was a raw literal. A word the lexicon
                    answers is his prose and drops the override; a word it does
                    not stays mono, because a machine term set in Switzer would
                    read as something a person wrote. Two renderings, one
                    gate — see the refusal note at the top of this file.

                    **`h4`, WHERE THE CANDIDATE WRITES `h5` (L193), AND THE
                    HARNESS IS WHY.** In the artifact these entries sit under
                    a `.screenhead h2` that §7.6 lists as scaffolding which
                    must not be built — so in the product the `h3` above
                    would jump straight to `h5`, and axe reports
                    `heading-order` as a real violation on this very render.
                    The LOOK is unchanged (`.lentry h4` carries L193's exact
                    font rule); only the level moves, so a screen-reader user
                    can walk the record without a hole in the outline.
                    Disclosed rather than quietly transcribed. */}
                <Headline literal={e.literal} />
                <Who entry={e} />
                <span className="sealchip">
                  {`${e.event_id} · sealed ${clock(e.recorded_at, true)}`}
                </span>
              </div>
            </article>
          ))}

          <div className="exportrow">
            {/* AN ANCHOR, NOT A BUTTON, AND NOT A FETCH. §5.9's law is
                "asking is free; acting signs your name" — an export is
                asking, so it takes no hold, no name and no reason. The
                browser's own download is the whole mechanism; a blob built
                in JS would put this build between the skeptic and the bytes
                the server sealed.

                **AND SINCE C2-3 IT RENDERS ONLY FOR A WITNESSED SEAT** (the
                founder, 2026-08-13: the export route carries
                `Depends(require_operator)` because its sealed payloads name
                people). The link is WITHHELD rather than left to 401, and
                the reason is the mechanism: an anchor is a NAVIGATION, so
                nothing in this build ever sees the refusal and this surface
                cannot say a word about it. What the browser does with a 401
                under a `download` attribute varies — a bare error page, or
                the response body saved as
                `libration-proof-<card>.json`, a refusal wearing the
                record's own filename. What does NOT vary is that the
                console stays silent through it, which is DON'T 6. The
                mechanism is unchanged for the seat that has one; the
                anchor stays an anchor and this build still sits nowhere
                between a skeptic and the sealed bytes. */}
            {seat ? (
              <a
                className="sealbtn"
                href={`/api/console/cards/${led.card_id}/export`}
                download={`libration-proof-${led.card_id}.json`}
              >
                Export sealed proof
                <small>
                  a file a skeptic verifies offline — no database, no trust in
                  us
                </small>
              </a>
            ) : (
              // The reason, in the surface's own words (§7.3: mark and
              // reason, never a silent drop) — and it is NOT DON'T 11's
              // sentence, one reason over: the export takes no name because
              // asking is free. What needs the seat is the PAYLOAD, and
              // saying so is what tells an operator why signing in changes
              // anything here.
              <p className="unsigned">
                Sign in to export. The sealed proof carries the people this
                campus wrote to, so it answers only to a witnessed seat.
              </p>
            )}
            <div className="exportnote">
              The export carries the chain, the Merkle root, and the anchor
              receipt. Verification needs only the file and mathematics.
            </div>
          </div>
        </>
      )}
    </section>
  )
}
