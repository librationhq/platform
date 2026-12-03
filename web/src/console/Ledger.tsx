import { useEffect, useId, useRef, useState, type FormEvent } from 'react'

import { sentence } from './lexicon'
import { useConsoleRead } from './session'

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
//     ref. **And since issue 675 it is a SEAT's or a MACHINE's ref only:** a
//     member's act (her report, contest, standing question, ride-back
//     answer) arrives with `actor_ref: null` and `actor_kind: 'member'`
//     (or `'unclassified'`, a human act under a literal no class names yet),
//     and this screen shows that wire word, raw, in the machine's face where
//     a name would be — as it shows every wire word that has no seated
//     sentence (see 1. above). It is not a sentence and carries no DRAFT
//     mark of its own (the file's one DRAFT mark is on the cutoff form,
//     ruling 147, and these rows sit outside it). The words a seat should
//     read there are the founder's to seat: issue 675, his item 3.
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

/** Whose act a line is (issue 675, `console/ledger.py::actor_kind`). A `seat`'s
 *  and a `machine`'s line carry their ref; a `member`'s and an
 *  `unclassified` human act's carry none. */
export type ActorKind = 'seat' | 'member' | 'machine' | 'unclassified'

export type LedgerEntry = {
  event_id: string
  seq: number
  literal: string
  actor_type: string
  actor_ref: string | null
  actor_kind: ActorKind
  recorded_at: string
}

const NAMED_KINDS: readonly string[] = ['seat', 'machine']
const WITHHELD_KINDS: readonly string[] = ['member', 'unclassified']

export type CardLedger = {
  card_id: string
  entries: LedgerEntry[]
  chain: ChainCondition
}

// PR77 adds the existing authenticated stored-time read. Its returned limits
// remain visible; neither a cutoff nor this UI authenticates historical time.
type AsRecordedLedger = {
  card_id: string
  recorded_before: string
  observed_at: string
  basis: string
  selection: string
  entries: LedgerEntry[]
  chain_at_read: ChainCondition
  chain_scope: string
  not_established: string[]
}

type LedgerRead = { kind: 'current'; value: CardLedger }
  | { kind: 'cutoff'; value: AsRecordedLedger }

const CUTOFF_SYNTAX = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-]\d{2}:\d{2})$/
const TIME_LIMITS = [
  'commit-time visibility', 'pending or unsealed facts',
  'graph or membership history', 'past or current card state',
  'externally authenticated event time',
]

function objectRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}

function stringList(value: unknown): value is string[] {
  return Array.isArray(value) && value.every((item) => typeof item === 'string')
}

function wireClock(value: unknown): value is string {
  // Date is used only to reject an unreadable wire clock, never to transform
  // the submitted cutoff or discard its microseconds.
  return typeof value === 'string' && CUTOFF_SYNTAX.test(value)
    && Number.isFinite(Date.parse(value))
}

function chainRecord(value: unknown): value is ChainCondition {
  return objectRecord(value)
    && typeof value.entries === 'number' && Number.isInteger(value.entries) && value.entries >= 0
    && typeof value.breaks === 'number' && Number.isInteger(value.breaks) && value.breaks >= 0
    && (value.first_break === null || typeof value.first_break === 'string')
    && wireClock(value.at) && stringList(value.checked) && stringList(value.unchecked)
}

function entryRecord(value: unknown): value is LedgerEntry {
  // issue 675: a named kind carries its ref and a withheld kind carries NONE. A
  // member's line that arrives WITH a ref is an invalid record, refused
  // whole, rather than rendered: the screen never prints what the read was
  // supposed to withhold.
  return objectRecord(value)
    && ['event_id', 'literal', 'actor_type'].every((key) => typeof value[key] === 'string')
    && typeof value.actor_kind === 'string'
    && ((NAMED_KINDS.includes(value.actor_kind) && typeof value.actor_ref === 'string')
      || (WITHHELD_KINDS.includes(value.actor_kind) && value.actor_ref === null))
    && typeof value.seq === 'number' && Number.isInteger(value.seq) && value.seq > 0
    && wireClock(value.recorded_at)
}

function checkedLedger(body: unknown, cardId: string, cutoff: boolean): LedgerRead {
  const invalid = () => new Error('the read answered with an invalid record')
  if (!objectRecord(body) || typeof body.card_id !== 'string'
      || body.card_id.toLowerCase() !== cardId.toLowerCase()
      || !Array.isArray(body.entries) || !body.entries.every(entryRecord)) throw invalid()
  if (!cutoff) {
    if (!chainRecord(body.chain)) throw invalid()
    return { kind: 'current', value: body as unknown as CardLedger }
  }
  const limits = body.not_established
  if (!chainRecord(body.chain_at_read) || !wireClock(body.recorded_before)
      || !wireClock(body.observed_at) || body.basis !== 'stored sealed-event recorded_at'
      || body.chain_scope !== 'tenant chain at read time; not a historical prefix proof'
      || body.selection !== (body.entries.length ? 'matching sealed entries' : 'no matching sealed entries')
      || !stringList(limits) || limits.length !== TIME_LIMITS.length
      || !TIME_LIMITS.every((limit) => limits.includes(limit))) throw invalid()
  return { kind: 'cutoff', value: body as unknown as AsRecordedLedger }
}

function AsRecordedDetails({ value }: { value: AsRecordedLedger }) {
  return (
    <div className="ledger-cutoff-result">
      <dl>
        <dt>Cutoff returned by the server</dt>
        <dd className="mono"><time dateTime={value.recorded_before}>{value.recorded_before}</time></dd>
        <dt>Read started</dt>
        <dd className="mono"><time dateTime={value.observed_at}>{value.observed_at}</time></dd>
        <dt>Basis</dt><dd className="mono">{value.basis}</dd>
        <dt>Chain scope</dt><dd className="mono">{value.chain_scope}</dd>
      </dl>
      <p className="mono">{value.selection}</p>
      <div className="who">Not established</div>
      <ul className="mono">{value.not_established.map((limit) => <li key={limit}>{limit}</li>)}</ul>
    </div>
  )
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
  // Issue 675 — A WITHHELD ACT SHOWS THE WIRE'S OWN WORD FOR WHOSE ACT IT IS
  // (`member`, or `unclassified`), raw, in the machine's face, because no
  // sentence is seated for it and the machine minted it — as every unseated
  // wire word shows. It is not a name and must not wear a name's face; it is
  // not a sentence and carries no DRAFT mark. What a seat should read there
  // is the founder's to seat (issue 675, his item 3).
  const withheld = entry.actor_ref === null
  return (
    <div className="who">
      {human ? 'act of ' : 'by '}
      <b className={human && !withheld ? undefined : 'mono'}>
        {withheld ? entry.actor_kind : entry.actor_ref}
      </b>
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
function ChainHead({ chain, exportBelow = true }: { chain: ChainCondition; exportBelow?: boolean }) {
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
          alone: the first break is named in its own words.
          Rendered with role="alert" directly (never nested inside another
          assertive live region, and never mounted empty on clean reads so
          shell-level alert queries see only live alerts). */}
      {broken && (
        <div className="breakage" role="alert">
          <b>The chain does not verify.</b>{' '}
          {chain.first_break}
          {' — the record cannot prove itself here.'}
          {exportBelow && (' The export below still carries what exists; a skeptic '
            + 'verifying it offline will reach the same conclusion, which is the alarm working.')}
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
export type Seat = { handle: string; display_name: string }

export function Ledger(
  { cardId, seat = null }: { cardId: string; seat?: Seat | null },
) {
  // A changed card or seat starts a new view synchronously, before effects.
  // The server remains the authority; null-seat reads retain incumbent behavior.
  return <LedgerView key={JSON.stringify([cardId, seat === null ? null : seat.handle])} cardId={cardId} seat={seat} />
}

function LedgerView({ cardId, seat }: { cardId: string; seat: Seat | null }) {
  const consoleRead = useConsoleRead()
  const [read, setRead] = useState<LedgerRead | null>(null)
  const [refused, setRefused] = useState<string | null>(null)
  const [settled, setSettled] = useState(false)
  const [draft, setDraft] = useState('')
  const [inputError, setInputError] = useState<string | null>(null)
  const [selection, setSelection] = useState<{ cutoff: string | null }>({ cutoff: null })
  const generation = useRef(0)
  const inputId = useId()
  const helpId = `${inputId}-help`
  const errorId = `${inputId}-error`

  useEffect(() => {
    let live = true
    const request = ++generation.current
    setRead(null)
    setRefused(null)
    const url = selection.cutoff === null
      ? `/api/console/cards/${cardId}/ledger`
      : `/api/console/cards/${cardId}/ledger/as-recorded?recorded_before=${encodeURIComponent(selection.cutoff)}`
    consoleRead(url)
      .then(async (r) => {
        if (r.ok) return r.json().catch(() => null)
        // One guarded reason reader for both existing authenticated reads.
        const body = await r.json().catch(() => null)
        const detail = typeof body?.detail === 'string' ? body.detail : null
        throw new Error(detail || `the read failed (${r.status})`)
      })
      .then((body) => {
        if (!live || generation.current !== request) return
        if (!body) throw new Error('the read answered with no record')
        setRead(checkedLedger(body, cardId, selection.cutoff !== null))
        setSettled(true)
      })
      .catch((error: unknown) => {
        if (!live || generation.current !== request) return
        setRefused(error instanceof Error ? error.message : 'the read failed')
        setSettled(true)
      })
    return () => { live = false }
  }, [cardId, selection, consoleRead])

  function selectRead(cutoff: string | null) {
    // Invalidate a queued response at the interaction, before effect cleanup.
    generation.current += 1
    setRead(null)
    setRefused(null)
    setInputError(null)
    setSelection({ cutoff }) // a repeated cutoff is an explicit fresh read
  }

  function apply(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const cutoff = draft.trim()
    if (!CUTOFF_SYNTAX.test(cutoff)) {
      setInputError('Enter a full ISO date and time with seconds and Z or a numeric offset.')
      return
    }
    selectRead(cutoff)
  }

  const cutoff = read?.kind === 'cutoff' ? read.value : null
  const led = read?.kind === 'current' ? read.value : cutoff
    ? { card_id: cutoff.card_id, entries: cutoff.entries, chain: cutoff.chain_at_read } : null

  // Preserve the blank initial read. Once it settles, controls remain usable
  // while a later read is pending; its old results have already been cleared.
  if (!settled) return null

  return (
    <section className="ledgrid">
      <form className="ledger-cutoff" onSubmit={apply} noValidate>
        {/* RULING 147 (2026-09-30) — a derived operator screen lands marked
            "DRAFT, not locked" until the founder locks it, and this form is
            L6's derivation on his drawn Screen 4. His phrase verbatim, so the
            human voice; plain text an assistive technology reads, never a
            control. ponytail: it wears this screen's own quiet-note face
            (`.exportnote`) rather than minting a rule; a named rule only if
            the design door or his lock wants the two apart, and the element
            goes when he locks or strikes the screen. */}
        <p className="exportnote">DRAFT, not locked</p>
        <label htmlFor={inputId}>Recorded on or before</label>
        <input id={inputId} type="text" value={draft} autoComplete="off" spellCheck={false}
          aria-invalid={inputError ? true : undefined}
          aria-describedby={inputError ? `${helpId} ${errorId}` : helpId}
          onChange={(event) => { setDraft(event.target.value); setInputError(null) }} />
        <div>
          <p id={helpId} className="who">Use a full ISO date and time with Z or a numeric offset,
            such as 2026-01-15T14:30:00+05:30. Matching includes the cutoff.</p>
          <p
            id={errorId}
            className={inputError ? 'who' : undefined}
            role="status"
            aria-live="polite"
            aria-atomic="true"
          >
            {inputError}
          </p>
        </div>
        <div className="ledger-cutoff-controls">
          <button className="quiet" type="submit">Apply cutoff</button>
          <button className="quiet" type="button" onClick={() => {
            setDraft(''); selectRead(null)
          }}>Return to current ledger</button>
        </div>
      </form>
      {/* A QUIET MARK AND A REASON — never alarm. A read that was refused
          is the system behaving (§7.3); the alarm register belongs to the
          chain having broken, which is a different fact entirely.
          Kept mounted with constant role="status" and polite live semantics
          once settled so refused reads announce reliably without tearing
          down the accessibility object; `.who` attaches only while a refusal
          is shown. */}
      <div
        className={refused ? 'who' : undefined}
        role="status"
        aria-live="polite"
        aria-atomic="true"
      >
        {refused && (
          <>
            <b>✕ no ledger</b>
            {` — ${refused}`}
          </>
        )}
      </div>

      {led && (
        <>
          <ChainHead chain={led.chain} exportBelow={!cutoff} />
          {cutoff && <AsRecordedDetails value={cutoff} />}

          {/* §7.1 — a card with nothing sealed is a sentence in the calm
              voice, not a zero-state card and not an illustration. */}
          {!cutoff && led.entries.length === 0 && (
            <p>Nothing is sealed under this card yet.</p>
          )}

          {led.entries.map((e) => (
            <article className="lentry" key={e.event_id}>
              <time className="when" dateTime={e.recorded_at} aria-label={e.recorded_at}>{clock(e.recorded_at)}</time>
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

          {!cutoff && <div className="exportrow">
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
          </div>}
        </>
      )}
    </section>
  )
}
