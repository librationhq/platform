import { useEffect, useState } from 'react'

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
//  1. **A HUMAN HEADLINE.** The candidate draws sentences — "Case opened —
//     gas odor, Halvorsen Hall" (L426). The wire serves `spine.events.
//     literal`, a machine-minted term from a closed vocabulary
//     (`spine.event_literals`). A literal→sentence lexicon would be this
//     build writing prose ABOUT sealed events and showing it as the record.
//     So the literal renders as itself, in the machine voice. FLAGGED — the
//     lexicon is his to author, and it is the largest gap between this
//     screen and his drawing.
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

export function Ledger({ cardId }: { cardId: string }) {
  const [led, setLed] = useState<CardLedger | null>(null)
  const [refused, setRefused] = useState<string | null>(null)

  useEffect(() => {
    let live = true
    setLed(null)
    setRefused(null)
    fetch(`/api/console/cards/${cardId}/ledger`)
      .then(async (r) => {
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
        if (!live) return
        if (l) setLed(l as CardLedger)
        else setRefused('the read answered with no record')
      })
      .catch((e: Error) => { if (live) setRefused(e.message) })
    return () => { live = false }
  }, [cardId])

  // LOADING IS NOTHING (§7.2, DON'T 10). No spinner exists in this product
  // and a skeleton would mimic entries that may not exist; the shell is
  // already painted and this column materializes when the read lands.
  if (!led && !refused) return null

  return (
    <section className="ledgrid">
      {refused && (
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
                {/* THE MACHINE'S OWN TERM, in the machine's voice — see the
                    refusal note at the top of this file.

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
                <h4 className="mono">{e.literal}</h4>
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
                the server sealed. */}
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
