import { useEffect, useRef, useState, type MouseEvent } from 'react'
import { flushSync } from 'react-dom'
import { useConsoleRead } from './session'
import { visibleOrFallback } from './visibleText'

/** Screen 2 · STORM — the operator queue, drawn whole.
 *
 *  LOCKED by the founder 2026-08-11 ("Locked — build it") and landed
 *  R-4 (2026-08-28, the residue arc): `GET /api/console/queue` — §10's
 *  read, BUILT server-side since 0015→0038 and fetched by nothing until
 *  this screen — drawn in the law's own order (`spine.triage_rank`; this
 *  surface never re-sorts: "a queue that reorders itself without saying
 *  why is not something a person can trust at 2 AM").
 *
 *  **IN THE ESCALATIONS GRAMMAR, BY C5-8's OWN STANDARD** (the R-4
 *  door's F2): the quarantine's precedent is the law here — "reusing the
 *  last-inch surface's exact shape, inventing no visual language he did
 *  not draw." A first cut minted a q* dialect no stylesheet rule knew;
 *  this one declares rows `.esc`/`.esc.high`, kicker `.esckick`,
 *  headline `.escwho`, body `.escwhy`, meta `.escmeta`, calm `.esccalm`,
 *  admission `.escrefused` — one rule per atom, the amber-never-alarm
 *  guard inheriting by construction. The ONE styled class this screen
 *  adds is `.stormbrief`, which is not invention but the drawn storm
 *  brief itself (DESIGN.md L116: `--fs-act`, max 720px) given the rule
 *  the drawing already specified.
 *
 *  READ-ONLY, deliberately: the acts a row invites (ratify, not-campus,
 *  handoff) have their API doors; their SURFACES are the act
 *  ceremonies' own arc. Drawing the queue and drawing the acts are
 *  different rights. Each row links to its card (`/console?card=...`,
 *  the `Appeals.tsx` read-navigation pattern) so an operator can open
 *  the case room directly without mutating anything from the queue.
 *
 *  LOADING IS NOTHING (§7.2, DON'T 10 — the siblings' own law;
 *  ~~an explicit loading state is DESIGN.md A5b's open flag, HIS call,
 *  and a first cut silently took the flagged-open side with
 *  "reading…"~~ — RETIRED 2026-08-29 (the 4AM council): A5b is CLOSED,
 *  ruled loading-is-nothing on his own §7.2, and this screen already
 *  shipped the ruled side. Struck rather than deleted — the old words
 *  are kept for the reason they were right while the flag stood.)
 *
 *  **⚑ FLAGGED, NOT SMUGGLED (§11-A42, the quarantine's precedent):
 *  every HUMAN sentence on this screen is mine, listed for his hand:**
 *  the calm ("no cards waiting"), the brief's sentence
 *  ("N cards waiting for a person…"), the shield line
 *  ("content withheld — elevated shield"), the shred line ("the member
 *  erased their words"), the floor sentence ("floored — §5.1a lifted this card"), the stale word
 *  ("stale escalation open"), the overlay word ("overlay: …"), the
 *  report-count word ("N reports"), the card link ("Open card …"), and
 *  the amber LEAD ("the queue could not be read"), and those of `MORE`
 *  below — the brief's FORM is
 *  Voice 1's drawn grammar with the needs clause; only its words are
 *  mine. Chrome, not wire words; they say what happened to the RECORD,
 *  never what any person was or was not told.
 */

/** DRAFT, for the founder: the words of the way to the next cards. */
const MORE = {
  button: 'Show more cards',
  failed: 'More cards could not be read, and new cards may stand ahead of these.'
    + ' Press again, or open the page again.',
  shown: (n: number, behind: number) =>
    `${n} card${n === 1 ? '' : 's'} shown on this page, ${behind} more behind the button below`,
  submissions: (n: number) => (n === 1 ? 'waits to become a card' : 'wait to become cards'),
  ahead: (n: number) => (n === 1
    ? '1 card now stands ahead of these and is not on this page.'
      + ' Open the page again to look for it; it can also stand behind the button there.'
    : `${n} cards now stand ahead of these and are not on this page.`
      + ' Open the page again to look for them; they can also stand behind the button there.'),
}

type Backlog = {
  waiting: number
  waiting_tripwire: number
  oldest_enqueued_at: string | null
  waiting_deferred: number
}

type QueueRow = {
  card_id: string
  base: string
  resolve: string
  protect: string
  overlay: string
  stale_pending: boolean
  report_id: string
  source_channel: string
  verification_tier: string
  intake_priority: string
  intake_rank: number
  received_at: string
  occurred_at: string | null
  content_withheld: boolean
  content_text: string | null
  assist_state: string
  floored: boolean
  card_created_at: string
  content_shredded: boolean
  report_count: number
}

type QueuePage = {
  rows: QueueRow[]
  total: number
  ahead?: string[] | null
  backlog: Backlog
  assist_banner: string | null
}

/** What stands on the page: the first page read, and the ones she asked for. */
type Shown = QueuePage & {
  /** The last card the server gave: the next question goes on from it. */
  last?: QueueRow
  /** How many cards the last answer left behind its last card. */
  behind: number
  asked: boolean
  /** How many cards stood on the page before the last answer. */
  seam: number
  /** How many open cards stand above the last one shown and are not on the page. */
  missing: number
}

// The pin covers the WHOLE page contract (rows AND total AND backlog), because
// a partial body rendered confidently is the "shorter truth told confidently"
// queue.py names.
function isPage(d: unknown): d is QueuePage {
  const p = d as QueuePage | null
  return !!p && Array.isArray(p.rows) && typeof p.total === 'number'
    && !!p.backlog && typeof p.backlog.waiting === 'number'
}

/** The next page below what is shown. A card that fell in rank comes again,
 *  and running emergencies can: none is drawn twice. `total` of a later page
 *  leaves out the cards `ahead` of it; with them it is the number that waits. */
function withNext(from: Shown, p: QueuePage, ahead: string[]): Shown {
  const drawn = new Set(from.rows.map((r) => r.card_id))
  return {
    ...p,
    rows: [...from.rows, ...p.rows.filter((r) => !drawn.has(r.card_id))],
    total: ahead.length + p.total,
    last: p.rows.at(-1) || from.last,
    behind: p.total - p.rows.length,
    asked: true,
    seam: from.rows.length,
    missing: ahead.filter((id) => !drawn.has(id)).length,
  }
}

/** THE ELAPSED AGE — the siblings' helper, body-identical (NaN → '',
 *  clamped at 0, LARGEST UNIT ONLY — the coarse rung is deliberate and
 *  its refinement is docketed and his; `Escalations.tsx:82-91` carries
 *  the whole argument). Kept local, the `CaseRoom.tsx`/`Ledger.tsx`
 *  precedent: reaching into another's helper is the coupling the house
 *  declines. */
function age(iso: string): string {
  const opened = new Date(iso).getTime()
  if (Number.isNaN(opened)) return ''
  const mins = Math.max(0, Math.floor((Date.now() - opened) / 60000))
  if (mins < 60) return `${mins}m`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}h`
  return `${Math.floor(hours / 24)}d`
}

/** What the operator reads where the member's words would be. Three
 *  DIFFERENT FACTS, rendered as themselves — and shredded outranks
 *  withheld when both are true (0029 exists precisely because the shred
 *  signal was being lost behind the shield): the member's own act is
 *  the fact the operator must not misread. */
function words(r: QueueRow): string | null {
  if (r.content_shredded) return 'the member erased their words'
  if (r.content_withheld) return 'content withheld — elevated shield'
  // the wire's own word, raw — no fallback operator composed here
  // (the lexicon tooth's law: an orphan sentence has no entry and no
  // way onto his sheet; the tooth reads RAW BYTES, so even quoting the
  // operator in this comment trips it — the second gate RED of this
  // arc was exactly that). By 0004's NOT NULL + the view's CASE, text
  // is null only on the two flags handled above; if that contract ever
  // breaks, JSX renders null as NOTHING — an honest blank line inside
  // the row, never an invented word.
  return r.content_text
}

const cardHref = (cardId: string) => `/console?card=${encodeURIComponent(cardId)}`

function safeCardId(v: unknown): string {
  if (typeof v !== 'string') return ''
  const trimmed = v.trim()
  return trimmed.length > 0 && trimmed !== '.' && trimmed !== '..' ? trimmed : ''
}

function Row({ r, onOpenCard }: { r: QueueRow; onOpenCard?: (cardId: string) => void }) {
  const safeId = safeCardId(r.card_id)
  function handleOpenCard(e: MouseEvent<HTMLAnchorElement>) {
    if (!onOpenCard || !safeId) return
    if (
      e.defaultPrevented
      || e.button !== 0
      || e.metaKey
      || e.ctrlKey
      || e.shiftKey
      || e.altKey
    ) return
    e.preventDefault()
    onOpenCard(safeId)
  }
  return (
    // `.card.esccard` is the PROVEN GROUND (the R-4 re-door's B1): the
    // esc atoms' contrast pairs are ledgered on `--raised`, and a bare
    // row on the section's `--field` deployed `--struct-text` on a
    // ground no ledger declares — §11-A9's exact class. ONE CARD PER
    // CASE is §5.4's drawn form (each case its own card) — NOT the
    // siblings' composition, which is one section card holding all
    // rows; the door's pass-3 held the per-case form lawful and this
    // comment names the true precedent rather than borrowing theirs.
    <div className="card esccard">
      <div className={r.floored ? 'esc high' : 'esc'}>
      <div className="esckick">
        {/* §5.1a's floor, with its WHY on screen — the queue must say
            when the law reordered it; `.high` carries the warn voice. */}
        {r.floored ? 'floored — §5.1a lifted this card · ' : ''}
        {r.intake_priority}
        {r.overlay !== 'none' ? ` · overlay: ${r.overlay}` : ''}
        {r.stale_pending ? ' · stale escalation open' : ''}
      </div>
      {/* the machine's own composed line — §3.1's machine voice slot:
          where the card stands and what the mind actually did for it
          (a card it never read and one it classified are different
          facts). */}
      <div className="escwho">{r.base} · {r.assist_state}</div>
      <div className="escwhy">{words(r)}</div>
      <div className="escmeta">
        <span className="mono">{r.source_channel}</span>
        {r.report_count > 1 && (
          <>
            {' · '}
            {/* a lone report and a pattern of six are different desks */}
            <span className="mono">{r.report_count} reports</span>
          </>
        )}
        {' · '}
        <span className="mono">{age(r.received_at)}</span>
      </div>
      {safeId.length > 0 && (
        <div className="actrow">
          <a
            className="ghost"
            href={cardHref(safeId)}
            onClick={onOpenCard ? handleOpenCard : undefined}
          >
            Open card {safeId}
          </a>
        </div>
      )}
      </div>
    </div>
  )
}

/** The storm brief — the drawn summary slot (L116), in VOICE 1's own
 *  law (the R-4 re-door's B2: the voice "narrates in whole sentences
 *  and never lists when it can say", and the clause naming what needs
 *  the human takes the drawn needs register — L117). A first cut
 *  shipped a dot-list and flagged its words while setting aside its
 *  grammar. The arithmetic still tells the WHOLE truth: total waiting,
 *  how many this page shows, and the intake backlog behind the cards
 *  (a LOWER bound by the server's own law — queue.py: "the operator
 *  saw a queue of N with no way to learn that M more were behind
 *  it"). */
function Brief({ d }: { d: Shown }) {
  const shown = d.rows.length < d.total
    ? `, ${d.rows.length} shown on this page`
    : ''
  const left = d.asked && d.behind > 0
  const b = d.backlog
  const held = b.waiting_deferred > 0
    ? `, ${b.waiting_deferred} of them damper-held`
    : ''
  const trip = b.waiting_tripwire > 0
    ? ` (${b.waiting_tripwire} tripwire-tier)`
    : ''
  const backlog = b.waiting > 0
    ? ` — and ${b.waiting} more submission${b.waiting === 1 ? '' : 's'}`
      + `${trip} ${left
        ? MORE.submissions(b.waiting)
        : `wait${b.waiting === 1 ? 's' : ''} behind it`}${held}`
    : ''
  return (
    // Read out again when more cards came: the numbers say how many.
    <p className="stormbrief" aria-live="polite" aria-atomic="true">
      {left ? MORE.shown(d.rows.length, d.behind) : (
        <>
          <span className="needs">
            {d.total} card{d.total === 1 ? '' : 's'} waiting for a person
          </span>
          {shown}
        </>
      )}
      {backlog}.
    </p>
  )
}

export function Storm({ onOpenCard }: { onOpenCard?: (cardId: string) => void } = {}) {
  const read = useConsoleRead()
  const [data, setData] = useState<Shown | null>(null)
  const [refused, setRefused] = useState<string | null>(null)
  const [asking, setAsking] = useState(false)
  const [failed, setFailed] = useState(false)
  const section = useRef<HTMLElement>(null)
  const button = useRef<HTMLButtonElement>(null)
  const ahead = useRef<HTMLParagraphElement>(null)

  useEffect(() => {
    let live = true
    read('/api/console/queue')
      .then(async (r) => {
        if (r.ok) return r.json()
        const body = await r.json().catch(() => null)
        try {
          const detail = typeof body?.detail === 'string' ? body.detail : null
          throw new Error(detail || `the read failed (${r.status})`)
        } catch (err) {
          throw new Error(visibleOrFallback((err as Error).message, `the read failed (${r.status})`))
        }
      })
      .then((d) => {
        if (!live) return
        // A 200 that is not the contract's shape answered nothing.
        if (isPage(d)) {
          setData({
            ...d, last: d.rows.at(-1), behind: d.total - d.rows.length,
            asked: false, seam: d.rows.length, missing: 0,
          })
        } else {
          setRefused('the read answered with no record')
        }
      })
      .catch((e: Error) => {
        if (live) setRefused(e.message)
      })
    return () => {
      live = false
    }
  }, [read])

  /** Changes the list and leaves in its place what she aims at (recorded on
   *  issue 3671 on 20 December, point 1): what her pointer is on, else what has
   *  the focus; and the last card shown when that is the button itself, or the
   *  sentence about cards ahead (it moves on), or is gone after the change. */
  function inPlace(change: () => void) {
    const cards = () => section.current?.querySelectorAll<HTMLElement>('.esccard') || []
    const shown = cards().length
    const lastCard = cards()[shown - 1]
    if (!lastCard) return flushSync(change)
    const aim = [...document.querySelectorAll(':hover')].at(-1) || document.activeElement
    const kept = !aim || aim.contains(section.current) || button.current?.parentElement?.contains(aim)
      || ahead.current?.contains(aim) ? lastCard : aim
    const [top, lastTop] = [kept, lastCard].map((n) => n.getBoundingClientRect().top)
    const focused = document.activeElement === button.current
    flushSync(change)
    const moved = kept.isConnected ? kept.getBoundingClientRect().top - top
      : lastCard.getBoundingClientRect().top - lastTop
    if (Math.abs(moved) >= 1) window.scrollBy({ top: moved, behavior: 'instant' })
    if (focused && !button.current) {
      // The last page took the button away. The focus goes to the sentence
      // about cards ahead, if it stands there, else to the first new card.
      const next = (ahead.current?.textContent && ahead.current) || cards()[shown] || lastCard
      next.tabIndex = -1
      next.focus({ preventScroll: true })
    }
  }

  /** On a press and never by itself: the server seals each page in her name. */
  function showMore() {
    if (asking || !data?.last) return
    const from = data
    setAsking(true)
    setFailed(false)
    const { intake_rank, overlay, card_created_at, card_id } = data.last
    // A running emergency stands before the others of its rank (`queue.py`).
    const running = overlay === 'engaged' || overlay === 'contact_attempted'
    const after = new URLSearchParams({
      after_rank: String(running ? 0 : intake_rank),
      after_created_at: card_created_at, after_card_id: card_id,
    })
    read(`/api/console/queue?${after}`)
      .then((r) => (r.ok ? r.json() : null))
      .catch(() => null)
      .then((d: unknown) => inPlace(() => {
        setAsking(false)
        const before = isPage(d) ? d.ahead : null
        if (isPage(d) && Array.isArray(before))
          setData((now) => (now === from ? withNext(from, d, before) : now))
        else setFailed(true)
      }))
  }

  if (refused)
    return (
      // §7.3 / DON'T 2 — amber ATTENTION carrying the server's
      // sentence, never the calm: an unreadable queue reported as "no
      // cards waiting" would be the best possible news about a surface
      // that broke.
      <section className="storm" aria-label="The queue — Screen 2, storm">
        <p className="escrefused" role="status">
          <b>the queue could not be read</b> — {refused}
        </p>
      </section>
    )
  if (data === null) return null // LOADING IS NOTHING (§7.2, DON'T 10)
  if (data.rows.length === 0 && data.backlog.waiting === 0
      && !data.assist_banner)
    return (
      // the TRUE calm — only a successful read of an empty queue AND an
      // empty intake backlog may say it.
      <section className="storm" aria-label="The queue — Screen 2, storm">
        <p className="esccalm">no cards waiting</p>
      </section>
    )
  return (
    <section ref={section} className="storm" aria-label="The queue — Screen 2, storm">
      {data.assist_banner && (
        // §5.8's named banner, the server's CONSTANT verbatim — "so the
        // surface and the record say the same words." The attention
        // register, reused not forked.
        <p className="escrefused" role="status">{data.assist_banner}</p>
      )}
      <Brief d={data} />
      {data.rows.flatMap((r, i) => {
        const key = safeCardId(r.card_id) || `row-${i}`
        const card = <Row key={key} r={r} onOpenCard={onOpenCard} />
        if (i + 1 !== data.seam || (data.behind <= 0 && data.missing <= 0)) return card
        // In the list itself, so that no card is drawn again when it moves on. It
        // stands empty from the start: a screen reader says what changes in it.
        return [card, (
          <p key="ahead" ref={ahead} className="escrefused" role="status">
            {data.missing > 0 && MORE.ahead(data.missing)}
          </p>
        )]
      })}
      {data.behind > 0 && data.last && (
        <div className="actrow">
          <button
            ref={button}
            type="button"
            className="quiet"
            aria-disabled={asking || undefined}
            onClick={showMore}
          >
            {MORE.button}
          </button>
          <span className="escrefused" role="status">{failed && MORE.failed}</span>
        </div>
      )}
    </section>
  )
}
