import { useCallback, useEffect, useRef, useState } from 'react'

import { hasVisibleCharacter } from './reason'
import {
  useAct, useConsoleRead, useDraft,
} from './session'

// THE DISPATCHER LANE — the console surface where a named human sees and
// ANSWERS the pages and the assignments (founder ruling, 2026-08-29 council:
// **"one lane, both organs — open escalations' pages and assignments in the
// Escalations grammar, the seat's name on every act (acknowledge page ·
// assign · acknowledge assignment); locked in the same breath"**).
//
// WHAT THIS ENDS: `paging.acknowledge_page` and `assign/store.py`'s
// `assign_card`/`acknowledge` had ZERO production callers, and the pages
// ledger rendered nowhere — the lane could page a human who had no door to
// answer through, and §5.4's dispatcher was named by canon with no seat to
// assign from. Read: `GET /api/console/dispatch` (`console/dispatch_read.py`,
// gated — a witnessed seat gets the lists or nothing, so a 401 is an
// ORDINARY answer here, handled as the amber admission and never the calm).
//
// **IN THE ESCALATIONS GRAMMAR, BY C5-8's OWN STANDARD** (the quarantine's
// and Storm's precedent): rows are `.esc`/`.esc.high` inside `.card.esccard`
// (the proven ground), kicker `.esckick`, mono headline `.escwho`, meta
// `.escmeta`, act `.escact`, calm `.esccalm`, admission `.escrefused` — one
// rule per atom, the amber-never-alarm guard inheriting by construction.
// The ONE class this screen adds is `.dispatch`, the section wrapper every
// sibling declares, given the siblings' own shared rule and nothing else.
//
// **A PAGE ROW NAMES NO MEMBER, BY LAW** (0120: content-minimal — task and
// subject ids only; `member_ref` never enters the pages table). Every ref on
// this surface is STAFF: the on-call contact, the assignee seat, the human
// who signs. `subject_kind` is rendered RAW in the mono machine voice — it
// is in none of the lexicon's swept registries (confirmed against
// `test_console_lexicon.py`'s REGISTRIES), so raw is its lawful rendering
// and no map entry is owed.
//
// **THE SELF-ACK CEREMONIES CARRY NO REASON WELL, BY THE STORES' OWN LAW**
// — a deliberate departure from the resolve/readmit twins, said rather than
// smoothed: `acknowledge_page` takes no reason (an ack is an answer, not an
// account) and `assign/store.py::acknowledge` takes neither a reason nor a
// `by` (the assignee is already on the row). The hold IS the deliberation;
// the body posts empty and the server FORBIDS more (`AckIn`, extra=forbid).
// The assign act likewise seals no reason — §5.4's record is the
// assignment's own facts (who, by whom, until when). **THE 4AM COUNCIL'S
// TWO NEW ACTS DO CARRY ONE (2026-08-29):** the on-behalf close and the
// reassign are typed-reason acts by his own ratification, so each gets the
// reason well the twins use.
//
// **WHOSE NAME THE RECORD KEEPS, per act:** the page ack seals the SESSION's
// operator (`acked_by`, `page.acknowledged`); the assign seals the SESSION's
// operator as `assigned_by`; the assignment ack seals the ASSIGNEE on the
// row as the statement-maker — the store's law — and the GUARD admits only
// the assignee's own seat (door 1's finding 3), so the statement-maker and
// the driving seat are one name; the weight-note under that button says so.
// The ON-BEHALF close (0122) is the OTHER seat's lawful path: it seals the
// SESSION operator's OWN act (`assign.acknowledged_on_behalf`, actor = the
// dispatcher, `for` = the absent assignee) — never the assignee's
// statement. The REASSIGN seals the session operator closing the old row
// (`assign.reassigned` {from, to, by, reason}) and the new row's own
// `assign.assigned`. The Seat prop is a
// LABEL ONLY: the server records the signed cookie's name, never this prop.
//
// **v1 TAKES A PASTED CARD ID** in the assign form, disclosed here and on
// `sheets/DISPATCH_LANE.md`: a card picker is a future slice — the ids come
// from Storm's queue rows and the case-room, which already render them.
//
// **⚑ FLAGGED, NOT SMUGGLED (§11-A42, the Storm/quarantine precedent):
// every HUMAN sentence and label on this screen is machine-authored and
// listed on `sheets/DISPATCH_LANE.md` for his hand** — the calm, the amber
// LEAD, the 401 sentence, the no-record and read-fail fallbacks, the three
// group headers, the kickers, the meta words (card · sent · assigned · ack
// due · ack overdue), the three unsigned atoms, the FIVE hold labels, the
// five accountability smalls, the five weight-notes with their wmetas,
// the on-behalf lead clause, the seven well labels, the five act-refusal
// fallbacks, and the section's aria label (counts grown by the 4AM
// council's two acts, 2026-08-29 — the sheet's register grew with them).
// Chrome, not wire words; none claims a person was told anything.


// THE UNREAD-REPORT CLOCK ON THE CONSOLE (issue 892, slice one).
//
// Two pieces, both small:
//
//  * `UnreadBatch` — inside the dispatch lane, under an `unread_reports`
//    page: the batch's cards as the dispatch read serves them (ids, channel,
//    minutes waited, D2, and whether a seat has opened each). NO WORDS: the
//    dispatch read is member-data-free by its own law. A seat OPENS one card
//    with a click: the click alone sends `POST /api/console/cards/{id}/open`
//    (the act that stops the clock, sealed in the seat's name), then reads
//    her words from `GET /api/console/cards/{id}/report`, which writes
//    nothing. **NEVER ON MOUNT, RELOAD, TAB RESTORE OR RE-READ**: the open is
//    in the click handler and nowhere else, because a read that recorded an
//    open would mark forty reports read the moment the on-call signed in.
//
//  * `UnreadLine` — the always-mounted line for a signed-in seat: when member
//    reports wait in a batch that could not be paged (no on-call contact),
//    it shows D9 with the count, as the server words it.
//
// D2 and D9 are the founder's sentences, served by the API from ONE place
// (`packages/spine/unread.py`, marked DRAFT (A6)); this lane renders them
// verbatim and authors none. Its own words here are routine labels, on
// this docketed surface (`UNRULED_SURFACES`' Dispatch.tsx entry).

export type DispatchUnreadCard = {
  card_id: string
  channel: string | null
  waited_minutes: number | null
  opened: boolean
  /** (round three) the terminal base of a report closed since its page
   *  named it, the machine's own word; absent or null otherwise */
  closed?: string | null
  reason: string
}
export type DispatchUnread = {
  page_id: string
  batch_id: string
  queued: number
  cards: DispatchUnreadCard[]
}
type Words = {
  words: string | null
  withheld: boolean
  shredded: boolean
}

function UnreadCard(
  { c, signedIn }: { c: DispatchUnreadCard; signedIn: boolean },
) {
  // ruling 213 (issue 534): the open's answer passes through its `useAct`
  // (it carries no draft), and the words read through `useConsoleRead`
  const answer = useAct()
  const read = useConsoleRead()
  const [opened, setOpened] = useState(c.opened)
  const [words, setWords] = useState<Words | null>(null)
  const [said, setSaid] = useState('')
  const [busy, setBusy] = useState(false)

  // THE ONE PLACE THE OPEN IS SENT: this handler, run by the seat's click
  // (or Enter/Space on the button, the same event).
  async function open() {
    setBusy(true)
    setSaid('')
    try {
      // the lane's own act wire (`post`, below): the server's own detail
      // surfaced whole, the honest fallback otherwise
      await post(`/api/console/cards/${c.card_id}/open`, {},
                 'the open was refused', answer)
      setOpened(true)
      const w = await read(`/api/console/cards/${c.card_id}/report`)
      if (!w.ok) throw new Error(`the report could not be read (${w.status})`)
      setWords(await w.json() as Words)
      setSaid('Opened. The report is shown below.')
    } catch (err) {
      setSaid((err as Error).message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <li className="unread-card">
      <span className="mono">{c.card_id}</span>
      {c.channel && <> {'·'} <span className="mono">{c.channel}</span></>}
      {/* D2 only while nobody has opened it: the server serves it only for
          a card nobody had opened when the lane was read, and the seat's
          own click here opens it, so the row stops saying it at once. */}
      {!opened && c.reason && <> {'·'} <span>{c.reason}</span></>}
      {/* a report closed since the page named it: its own state, in the
          machine's voice, and no open (its words are no longer served) */}
      {c.closed && <> {'·'} <span className="mono">{c.closed}</span></>}
      {opened && <> {'·'} <span>opened</span></>}
      {signedIn && !words && !c.closed && (
        <>
          {' '}
          <button type="button" onClick={open} disabled={busy}>
            Open this report
          </button>
        </>
      )}
      <p role="status" aria-live="polite" className="unread-said">
        {said}
      </p>
      {words && (words.words !== null
        ? <blockquote className="unread-words">{words.words}</blockquote>
        : <p className="unread-words">
            {words.withheld
              ? 'Its words are withheld by the reporter shield.'
              : 'Its words were destroyed at the reporter’s request.'}
          </p>)}
    </li>
  )
}

/** THE OPEN, OFFERED WHERE THE DESK READS HER (issue 892, round three of
 *  the attack): the queue's row, beside her words, before any page. The SAME
 *  act as the card under an unread page — the same route, the same seal, the
 *  same label — through the lane's own act wire (`post`, and its `useAct`:
 *  it carries no draft). Her words are already on the row, so the row then
 *  says only that it is opened, as the lane's card does; a refused open says
 *  the server's own words and keeps the button. */
export function OpenThisReport(
  { cardId, opened: openedBefore = false }:
  { cardId: string; opened?: boolean },
) {
  const answer = useAct()
  // `opened`: this seat's own open; `already`: the server answered that the
  // report had already been opened (by a seat this row does not name)
  const [opened, setOpened] = useState(openedBefore)
  const [already, setAlready] = useState(false)
  const [said, setSaid] = useState('')
  const [busy, setBusy] = useState(false)

  // THE ONE PLACE THIS OPEN IS SENT: the seat's click on this row's button
  async function open() {
    setBusy(true)
    setSaid('')
    try {
      const r = await post(`/api/console/cards/${cardId}/open`, {},
                           'the open was refused', answer)
      const got = await r.json().catch(() => null)
      setAlready(got?.first === false)
      setOpened(true)
    } catch (err) {
      setSaid((err as Error).message)
    } finally {
      setBusy(false)
    }
  }

  if (opened) {
    return <>{' · '}<span>{already ? 'already opened' : 'opened'}</span></>
  }
  return (
    <>
      {' '}
      <button type="button" onClick={open} disabled={busy}>
        Open this report
      </button>
      <p role="status" aria-live="polite" className="unread-said">{said}</p>
    </>
  )
}

export function UnreadBatch(
  { batch, signedIn }: { batch: DispatchUnread; signedIn: boolean },
) {
  return (
    <div className="unread-batch">
      <ul aria-label="The reports this page named">
        {batch.cards.map((c) => (
          <UnreadCard key={c.card_id} c={c} signedIn={signedIn} />
        ))}
      </ul>
      {batch.queued > 0 && (
        <p>{`${batch.queued} more wait in the door's queue.`}</p>
      )}
    </div>
  )
}

/** THE LANE'S ONE FAILED-READ READER, shared by the dispatch read and the
 *  unread line (issue 892): the server's own `detail` first, the read-fail
 *  fallback otherwise. Always throws. */
async function readFailed(r: Response): Promise<never> {
  const parsed = await r.json().catch(() => null)
  const detail = typeof parsed?.detail === 'string' ? parsed.detail : null
  // ⚑ the read-fail fallback — the server's own `detail` first.
  throw new Error(detail || `the read failed (${r.status})`)
}

// DRAFT (A6): operator words, unseated. The unread line's own failed-read
// lead, listed for seating on issue 639 beside D2, D9 and P1.
const UNREAD_LINE_UNREAD = 'whether reports wait that nobody can be paged about could not be read'

export function UnreadLine({ signedIn }: { signedIn: boolean }) {
  // ruling 213 (issue 534): a console read, through the session seam
  const read = useConsoleRead()
  const [line, setLine] = useState<string | null>(null)
  const [refused, setRefused] = useState<string | null>(null)
  useEffect(() => {
    if (!signedIn) return
    let live = true
    read('/api/console/unread')
      .then(async (r) => {
        if (r.ok) return r.json()
        // the dispatch lane's own reader for its failed read
        return readFailed(r)
      })
      .then((got) => {
        if (!live) return
        if (got && typeof got.line === 'string') setLine(got.line)
        else if (!got || got.line !== null) {
          setRefused('the read answered with no record')
        }
      })
      .catch((err: Error) => { if (live) setRefused(err.message) })
    return () => { live = false }
  }, [signedIn, read])
  if (!signedIn) return null
  if (refused) {
    // §7.3 / DON'T 2, as the dispatch lane admits its own failed read: a
    // line that could not be read is said, NEVER shown as the calm of no
    // line (the same screen as "nothing waits").
    return (
      <p className="escrefused" role="status">
        <b>{UNREAD_LINE_UNREAD}</b>
        {` — ${refused}`}
      </p>
    )
  }
  if (!line) return null
  return (
    <p className="escrefused" role="status">
      <b>{line}</b>
    </p>
  )
}

/** The wire contract, mirroring `console/dispatch_read.py`'s models — typed
 *  so a field the read renames breaks this file rather than blanking the
 *  surface (the siblings' fixture-honesty rule). */
export type DispatchPage = {
  page_id: string
  subject_kind: string
  subject_id: string
  card_id: string | null
  contact_ref: string
  channel: string
  sent_at: string
  ack_deadline: string
  stale_sealed_at: string | null
  manual_required_at: string | null
}
export type DispatchAssignment = {
  assignment_id: string
  card_id: string
  assignee_ref: string
  assigned_at: string
  ack_deadline: string
}
export type OpenDispatch = {
  pages: DispatchPage[]
  assignments: DispatchAssignment[]
  /** (issue 892) the batch under each `unread_reports` page: ids, minutes,
   *  D2 — never words. Absent on a read that predates the clock. */
  unread?: DispatchUnread[]
}

/** WHO IS AT THE SEAT — the server's own answer, passed down from the
 *  shell's whoami. Structurally identical to the siblings' `Seat` and
 *  deliberately NOT imported from one (reaching into a sibling component is
 *  the coupling the house declines). A LABEL ONLY: the name the server
 *  records comes from the signed cookie, and nothing here can name one. */
export type Seat = { handle: string; display_name: string }

/** THE ELAPSED AGE — the siblings' helper, body-identical (NaN → '',
 *  clamped at 0, LARGEST UNIT ONLY — the coarse rung is deliberate and its
 *  refinement is docketed and his; `Escalations.tsx:82-91` carries the
 *  whole argument). Kept local, the house's own convention: reaching into
 *  another's helper is the coupling the house declines. */
function age(iso: string): string {
  const opened = new Date(iso).getTime()
  if (Number.isNaN(opened)) return ''
  const mins = Math.max(0, Math.floor((Date.now() - opened) / 60000))
  if (mins < 60) return `${mins}m`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}h`
  return `${Math.floor(hours / 24)}d`
}

/** The deadline's state word — the machine's own clock rendered, never a
 *  loudness: amber on this surface is gated on `stale_sealed_at`, the mark
 *  the sweep itself sealed, and a client-clock comparison must not earn what
 *  only the record's mark earns (the `high_need` boolean's own law). */
function ackState(deadline: string): string {
  const due = new Date(deadline).getTime()
  if (Number.isNaN(due)) return ''
  return due < Date.now() ? 'ack overdue' : 'ack due'
}

/** THE HOLD'S DURATION (§7.5) — the SAME number as `--dur-hold-sign` and as
 *  every sibling's `HOLD_MS`; `test_console_design.py::test_the_CLOCK_THAT_
 *  COMMITS_matches_the_ring_it_draws` collects every one and holds them all
 *  equal to the token. Reduced motion does not touch it — the ring carries
 *  `data-safety-motion` and this timer is plain JS; it is deliberation
 *  time, not decoration. */
export const HOLD_MS = 900

/** THE CEREMONY, SHARED BY THIS LANE'S THREE ACTS — §7.5 exactly, the
 *  `SignPanel`/`ResolveAct` precedent: pointer-hold or Space-hold and NEVER
 *  Enter, an early release committing nothing, the 900ms ink ring on the
 *  fill face, the `.fill small` accountability line naming the human, the
 *  weight-note beside it. One local component so a second dialect of the
 *  hold is impossible on this surface by construction. */
function HoldToSign(
  { ready, label, small, weightId, onCommit, children }:
  { ready: boolean; label: string; small: string; weightId: string
    onCommit: () => void; children: React.ReactNode },
) {
  const [holding, setHolding] = useState(false)
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const stop = useCallback(() => {
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    setHolding(false)
  }, [])
  useEffect(() => stop, [stop])
  const commit = () => {
    stop()
    onCommit()
  }
  function start() {
    if (!ready || timer.current !== null) return
    setHolding(true)
    timer.current = setTimeout(commit, HOLD_MS)
  }
  return (
    <div className="actrow">
      <button
        type="button"
        className={`fill signhold${holding ? ' holding' : ''}`}
        disabled={!ready}
        aria-describedby={weightId}
        // POINTER-HOLD OR SPACE-HOLD, NEVER ENTER (§7.5's keyboard law):
        // an act on the record must not land on a keypress that happens to
        // be where the focus was. Enter is swallowed.
        onPointerDown={start}
        onPointerUp={stop}
        onPointerLeave={stop}
        onPointerCancel={stop}
        onKeyDown={(ev) => {
          if (ev.key === 'Enter') ev.preventDefault()
          if (ev.key === ' ' && !ev.repeat) { ev.preventDefault(); start() }
        }}
        onKeyUp={(ev) => { if (ev.key === ' ') stop() }}
        onBlur={stop}
      >
        {label}
        {/* the accountability line, never optional — Round 1's unification:
            undrawn acts take `<past-participle> by {name}`, and it names the
            human whose act this is at the console. ⚑ build-authored. */}
        {/* PG-2's manual form names the acting account before submission;
            it does not establish that the act completed. ⚑ build-authored. */}
        <small>{small}</small>
        {/* THE INK RING. `data-safety-motion` is §11-A10's hook: the
            reduced-motion block does not reach it, so the 900ms stands for
            the operator who most needs the deliberation. */}
        <span className="holdring" data-safety-motion aria-hidden="true" />
      </button>
      {/* §5.2's law — the consequence beside the button, and what the
          record will and will not say. ⚑ build-authored, per act. */}
      {children}
    </div>
  )
}

/** One act's POST, the siblings' wire shape: the server's own `detail`
 *  surfaced whole (§7.3 — never narrowed), a machine fallback only when a
 *  response carries no sentence at all (⚑ build-authored fallbacks). */
async function post(url: string, body: unknown, fallback: string,
                    answer: (r: Response) => Response) {
  // The act's answer passes through its `useAct` (ruling 213, issue 534): a
  // 401 asks the session seam, and an accepted act empties the drafts it
  // carried. The act still throws its own refusal below.
  const r = answer(await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  }))
  if (!r.ok) {
    const parsed = await r.json().catch(() => null)
    // A validation 422's detail is a LIST, not a sentence — only a
    // string detail is the server's own words; anything else earns the
    // honest fallback (door 1's note ii).
    const detail = typeof parsed?.detail === 'string' ? parsed.detail : null
    throw new Error(detail || `${fallback} (${r.status})`)
  }
  // the accepted answer, for an act that reads it (the open's `first`)
  return r
}

/** DON'T 11 / §5.9's atom, the ruled CLASS: the drawn lead clause, then one
 *  imperative naming the act being withheld. ⚑ build-authored imperatives. */
function Unsigned({ act }: { act: string }) {
  return (
    <p className="unsigned">
      Asking is free; acting signs your name. Sign in to {act}.
    </p>
  )
}

/** THE PAGE IS ANSWERED, BY NAME — `POST /pages/{id}/acknowledge` →
 *  `paging.acknowledge_page`. No reason well: the store's ack takes no
 *  reason (the header carries the law). The weight-note refuses the one
 *  claim an answered page most invites: the breach beneath it is NOT
 *  closed by this — its own row keeps its own act on its own surface. */
function AckPageAct(
  { p, seat, onActed }:
  { p: DispatchPage; seat: Seat | null; onActed: () => void },
) {
  const answer = useAct()
  const [sending, setSending] = useState(false)
  const [refused, setRefused] = useState<string | null>(null)
  async function commit() {
    setSending(true)
    setRefused(null)
    try {
      // THE BODY IS EMPTY AND THE SERVER FORBIDS MORE (`AckIn`,
      // extra=forbid) — the actor comes from the session or the request
      // is refused.
      await post(`/api/console/pages/${p.page_id}/acknowledge`, {},
                 'the acknowledgment was refused', answer)
      onActed()
    } catch (err) {
      setRefused((err as Error).message)
    } finally {
      setSending(false)
    }
  }
  if (!seat) return <Unsigned act="acknowledge this page" />
  return (
    <div className="escact">
      <HoldToSign
        ready={!sending}
        label="Hold to acknowledge the page"
        small={`acknowledged by ${seat.display_name} · sealed`}
        weightId={`weight-p-${p.page_id}`}
        onCommit={commit}
      >
        <p className="wnote" id={`weight-p-${p.page_id}`}>
          <b>The page stops waiting.</b>{' '}
          The hold is the weight.
          <span className="wmeta">
            an answer by name — never the breach beneath it closed
          </span>
        </p>
      </HoldToSign>
      {refused && (
        // §7.3 / DON'T 2 — amber ATTENTION carrying the server's sentence,
        // never alarm, and the row STAYS OPEN: a refused act must leave the
        // page exactly where it was.
        <p className="refused" role="status">{refused}</p>
      )}
    </div>
  )
}

type ManualOutcome = '' | 'attempted' | 'reached' | 'unreachable'

/** PG-2: the page remains unanswered, and its campus's manual path is owed.
 *  A witnessed seat records what happened; this never acknowledges the page
 *  or claims that a wire receipt reached a person. The server derives actor
 *  from the session and refuses a second record or an answered page. */
function ManualFallbackAct(
  { p, seat, onActed }:
  { p: DispatchPage; seat: Seat | null; onActed: () => void },
) {
  // the outcome is kept with the reference: without it the reference's box
  // is not on screen, and choosing again empties it
  const [chosen, setOutcome] = useDraft(`manual-outcome:${p.page_id}`)
  const outcome = chosen as ManualOutcome
  const [reachedRef, setReachedRef] = useDraft(`manual:${p.page_id}`)
  const answer = useAct(setOutcome, setReachedRef)
  const [sending, setSending] = useState(false)
  const [refused, setRefused] = useState<string | null>(null)
  const ready = outcome !== '' && !sending &&
    (outcome !== 'reached' || /^[!-~]{1,64}$/.test(reachedRef))

  async function commit() {
    setSending(true)
    setRefused(null)
    try {
      const body = outcome === 'reached'
        ? { outcome, reached_ref: reachedRef }
        : { outcome }
      await post(`/api/console/pages/${p.page_id}/manual-fallback`, body,
                 'the manual-path record was refused', answer)
      onActed()
    } catch (err) {
      setRefused((err as Error).message)
    } finally {
      setSending(false)
    }
  }

  return (
    <div className="escact">
      {/* DRAFT (A6): the manual-path prompt on the dispatch list. A page
          with no named backup is still described truthfully. */}
      <p className="wnote" id={`manual-weight-${p.page_id}`}>
        <b>Manual path required.</b>{' '}
        This page remains unacknowledged. Use your campus&apos;s manual path
        from its runbook now, then record what happened.
        <span className="wmeta">
          a witnessed account of the manual act — not proof of reach
        </span>
      </p>
      {seat && (
        <>
          <label className="reasonlabel" htmlFor={`manual-outcome-${p.page_id}`}>
            Outcome of manual path
          </label>
          <select
            className="reasonin"
            id={`manual-outcome-${p.page_id}`}
            value={outcome}
            onChange={(ev) => {
              setOutcome(ev.target.value as ManualOutcome)
              setReachedRef('')
            }}
          >
            <option value="">Choose an outcome</option>
            <option value="attempted">Attempted</option>
            <option value="reached">Reached</option>
            <option value="unreachable">Unreachable</option>
          </select>
          {outcome === 'reached' && (
            <>
              <label className="reasonlabel" htmlFor={`manual-reached-${p.page_id}`}>
                Reached reference
              </label>
              <input
                className="reasonin"
                id={`manual-reached-${p.page_id}`}
                type="text"
                maxLength={64}
                autoComplete="off"
                value={reachedRef}
                onChange={(ev) => setReachedRef(ev.target.value)}
              />
            </>
          )}
          <HoldToSign
            key={`${outcome}:${reachedRef}`}
            ready={ready}
            label="Hold to record manual path"
            small={`Record as ${seat.display_name}`}
            weightId={`manual-weight-${p.page_id}`}
            onCommit={commit}
          >
            {refused && <p className="refused" role="status">{refused}</p>}
          </HoldToSign>
        </>
      )}
    </div>
  )
}

/** THE OTHER SEAT'S LAWFUL PATH — `POST /assignments/{id}/acknowledge-
 *  on-behalf` → `assign/store.py::acknowledge_on_behalf` (the 4AM
 *  council's third fork, 2026-08-29; 0122's by-column). This CEREMONY
 *  replaced the pure withheld atom (the interim shape door 1 left): a
 *  non-assignee seat no longer meets a wall with no exit — it closes the
 *  absent assignee's ack as ITS OWN act, in its own name, with a typed
 *  reason. The lead clause keeps the atom's one load-bearing sentence:
 *  the acknowledgment itself stays the assignee's alone. */
function OnBehalfAct(
  { a, seat, onActed }:
  { a: DispatchAssignment; seat: Seat; onActed: () => void },
) {
  const [reason, setReason] = useDraft(`on-behalf:${a.assignment_id}`)
  const answer = useAct(setReason)
  const [sending, setSending] = useState(false)
  const [refused, setRefused] = useState<string | null>(null)
  const ready = hasVisibleCharacter(reason) && !sending
  async function commit() {
    setSending(true)
    setRefused(null)
    try {
      // The reason is the body's ONE fact — both names come from the
      // record (`OnBehalfIn`, extra=forbid: `by` is the session's
      // witnessed operator, `for` is the assignee on the row).
      await post(
        `/api/console/assignments/${a.assignment_id}/acknowledge-on-behalf`,
        { reason }, 'the close was refused', answer)
      onActed()
    } catch (err) {
      setRefused((err as Error).message)
    } finally {
      setSending(false)
    }
  }
  return (
    <div className="escact">
      {/* ⚑ the lead clause — the retired withheld atom's surviving
          sentence, kept because it is the law this ceremony stands on. */}
      <p className="escmeta">
        An acknowledgment is the assignee&apos;s own act — and{' '}
        <span className="mono">{a.assignee_ref}</span> is not at this seat.
      </p>
      {/* ⚑ the reason well's question, the A43 ask-class shape. */}
      <label className="reasonlabel"
             htmlFor={`behalf-${a.assignment_id}`}>
        Why you are closing this for {a.assignee_ref}, in your words
      </label>
      <input
        id={`behalf-${a.assignment_id}`}
        className="reasonin"
        value={reason}
        disabled={sending}
        onChange={(ev) => setReason(ev.target.value)}
      />
      <HoldToSign
        ready={ready}
        label="Hold to close on their behalf"
        small={`closed on behalf by ${seat.display_name} · reason `
          + 'required · sealed'}
        weightId={`weight-b-${a.assignment_id}`}
        onCommit={commit}
      >
        <p className="wnote" id={`weight-b-${a.assignment_id}`}>
          <b>The ack closes on their behalf.</b>{' '}
          The hold is the weight.
          <span className="wmeta">
            your own act, sealed in your name, for the absent assignee —
            never dressed as their statement
          </span>
        </p>
      </HoldToSign>
      {refused && (
        <p className="refused" role="status">{refused}</p>
      )}
    </div>
  )
}

/** A NAMED HUMAN REDIRECTS AN UNANSWERED HAND-OFF — `POST
 *  /assignments/{id}/reassign` → `assign/store.py::reassign` (the 4AM
 *  council's ruled edge, 2026-08-29). The old assignment closes in the
 *  session operator's name with a typed reason (`assign.reassigned`
 *  {from, to, by, reason}); the new seat's clock starts as its own
 *  `assign.assigned`. A dispatcher's act, any witnessed seat — an
 *  acknowledged assignment refuses at the store (someone is working)
 *  and the sentence surfaces whole. */
function ReassignAct(
  { a, seat, onActed }:
  { a: DispatchAssignment; seat: Seat; onActed: () => void },
) {
  const [reason, setReason] = useDraft(`reassign:${a.assignment_id}`)
  const [assignee, setAssignee] = useDraft(`reassign-to:${a.assignment_id}`)
  const answer = useAct(setReason, setAssignee)
  // The ratified default, the assign form's own (seed #12, D-048).
  const [minutes, setMinutes] = useState('30')
  const [sending, setSending] = useState(false)
  const [refused, setRefused] = useState<string | null>(null)
  const mins = Number.parseInt(minutes, 10)
  const ready = hasVisibleCharacter(reason)
    && hasVisibleCharacter(assignee)
    && Number.isInteger(mins) && mins > 0 && !sending
  async function commit() {
    setSending(true)
    setRefused(null)
    try {
      // Three facts and nothing else — the human is the session's
      // (`ReassignIn`, extra=forbid).
      await post(`/api/console/assignments/${a.assignment_id}/reassign`,
                 { assignee_ref: assignee.trim(), ack_minutes: mins,
                   reason },
                 'the reassignment was refused', answer)
      onActed()
    } catch (err) {
      setRefused((err as Error).message)
    } finally {
      setSending(false)
    }
  }
  return (
    <div className="escact">
      {/* ⚑ the three wells' labels. */}
      <label className="reasonlabel" htmlFor={`reseat-${a.assignment_id}`}>
        The seat that takes it now
      </label>
      <input
        id={`reseat-${a.assignment_id}`}
        className="reasonin"
        value={assignee}
        disabled={sending}
        onChange={(ev) => setAssignee(ev.target.value)}
      />
      <label className="reasonlabel" htmlFor={`remins-${a.assignment_id}`}>
        Minutes allowed to acknowledge
      </label>
      <input
        id={`remins-${a.assignment_id}`}
        className="reasonin"
        type="number"
        min={1}
        value={minutes}
        disabled={sending}
        onChange={(ev) => setMinutes(ev.target.value)}
      />
      <label className="reasonlabel" htmlFor={`rewhy-${a.assignment_id}`}>
        Why this passes to another seat, in your words
      </label>
      <input
        id={`rewhy-${a.assignment_id}`}
        className="reasonin"
        value={reason}
        disabled={sending}
        onChange={(ev) => setReason(ev.target.value)}
      />
      <HoldToSign
        ready={ready}
        label="Hold to reassign"
        small={`reassigned by ${seat.display_name} · reason required `
          + '· sealed'}
        weightId={`weight-r-${a.assignment_id}`}
        onCommit={commit}
      >
        <p className="wnote" id={`weight-r-${a.assignment_id}`}>
          <b>The assignment passes to a new seat.</b>{' '}
          The hold is the weight.
          <span className="wmeta">
            the old assignment closes in your name, with your reason —
            the new seat&apos;s clock starts fresh
          </span>
        </p>
      </HoldToSign>
      {refused && (
        <p className="refused" role="status">{refused}</p>
      )}
    </div>
  )
}

/** THE WORK CLOCK STARTS — `POST /assignments/{id}/acknowledge` →
 *  `assign/store.py::acknowledge`. No reason and no `by`, the store's own
 *  law: the seal's statement-maker is the ASSIGNEE on the row — so THIS
 *  ceremony is offered ONLY to that assignee's own seat (door 1's finding
 *  3: any other seat driving it would mint a human's statement from
 *  someone else's cookie; the server still refuses 403). Every other
 *  witnessed seat gets the ON-BEHALF ceremony instead — the 4AM
 *  council's lawful other-seat path, its own act in its own name. */
function AckAssignmentAct(
  { a, seat, onActed }:
  { a: DispatchAssignment; seat: Seat | null; onActed: () => void },
) {
  const answer = useAct()
  const [sending, setSending] = useState(false)
  const [refused, setRefused] = useState<string | null>(null)
  async function commit() {
    setSending(true)
    setRefused(null)
    try {
      await post(`/api/console/assignments/${a.assignment_id}/acknowledge`,
                 {}, 'the acknowledgment was refused', answer)
      onActed()
    } catch (err) {
      setRefused((err as Error).message)
    } finally {
      setSending(false)
    }
  }
  if (!seat) return <Unsigned act="acknowledge this assignment" />
  if (a.assignee_ref !== seat.handle) {
    return <OnBehalfAct a={a} seat={seat} onActed={onActed} />
  }
  return (
    <div className="escact">
      <HoldToSign
        ready={!sending}
        label="Hold to acknowledge the assignment"
        small={`acknowledged by ${seat.display_name} · sealed`}
        weightId={`weight-a-${a.assignment_id}`}
        onCommit={commit}
      >
        <p className="wnote" id={`weight-a-${a.assignment_id}`}>
          <b>The work clock starts.</b>{' '}
          The hold is the weight.
          <span className="wmeta">
            your own statement, sealed in your name - the guard admits
            only the assignee&apos;s seat
          </span>
        </p>
      </HoldToSign>
      {refused && (
        <p className="refused" role="status">{refused}</p>
      )}
    </div>
  )
}

/** A NAMED HUMAN HANDS A CARD TO A DUTY SEAT — §5.4's dispatcher, v1: no
 *  ranking, no recommendation, no default; a pasted card id (the header's
 *  disclosed slice), a seat ref, and the ack clock in minutes. The inputs
 *  reuse the reason well's drawn atoms rather than minting a form dialect. */
function AssignAct(
  { seat, onActed }: { seat: Seat | null; onActed: () => void },
) {
  const [card, setCard] = useDraft('assign-card')
  const [assignee, setAssignee] = useDraft('assign-to')
  const answer = useAct(setCard, setAssignee)
  // THE DEFAULT IS THE FOUNDER'S RATIFIED NUMBER, not an invention:
  // seed #12's assignment-ack clock, 30 min urgent (D-048, 2026-07-28)
  // — the same pair 0115's escalation clocks borrow. The field stays
  // editable as the campus-SLA override; door 1's finding 1.
  const [minutes, setMinutes] = useState('30')
  const [sending, setSending] = useState(false)
  const [refused, setRefused] = useState<string | null>(null)
  const mins = Number.parseInt(minutes, 10)
  // A pasted id must be a UUID before it touches a path: a stray `/`
  // walks off the route to framework text, and a non-uuid earns a 422
  // whose detail is a LIST — both worse sentences than this one (door
  // 1's note ii).
  const cardShaped = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i
    .test(card.trim())
  const ready = hasVisibleCharacter(card) && cardShaped
    && hasVisibleCharacter(assignee)
    && Number.isInteger(mins) && mins > 0 && !sending
  async function commit() {
    setSending(true)
    setRefused(null)
    try {
      // The body carries the act's two facts and NOTHING else — the
      // dispatcher is the session's witnessed operator and the server
      // FORBIDS a body that names one (`AssignIn`, extra=forbid).
      await post(`/api/console/cards/${card.trim()}/assign`,
                 { assignee_ref: assignee.trim(), ack_minutes: mins },
                 'the assignment was refused', answer)
      setMinutes('30')  // back to the ratified default, not to empty
      onActed()
    } catch (err) {
      setRefused((err as Error).message)
    } finally {
      setSending(false)
    }
  }
  return (
    <div className="card esccard">
      {/* the standing card's machine-voice heading (§5.5 idiom). ⚑ */}
      <div className="escwhat">assign a case</div>
      {seat ? (
        <div className="escact">
          {/* ⚑ the three form labels, build-authored. */}
          <label className="reasonlabel" htmlFor="assign-card">
            The card to assign, by its id
          </label>
          <input
            id="assign-card"
            className="reasonin"
            value={card}
            disabled={sending}
            onChange={(ev) => setCard(ev.target.value)}
          />
          <label className="reasonlabel" htmlFor="assign-seat">
            The seat that takes it
          </label>
          <input
            id="assign-seat"
            className="reasonin"
            value={assignee}
            disabled={sending}
            onChange={(ev) => setAssignee(ev.target.value)}
          />
          <label className="reasonlabel" htmlFor="assign-mins">
            Minutes allowed to acknowledge
          </label>
          <input
            id="assign-mins"
            className="reasonin"
            type="number"
            min={1}
            value={minutes}
            disabled={sending}
            onChange={(ev) => setMinutes(ev.target.value)}
          />
          <HoldToSign
            ready={ready}
            label="Hold to assign the case"
            small={`assigned by ${seat.display_name} · sealed`}
            weightId="weight-assign"
            onCommit={commit}
          >
            <p className="wnote" id="weight-assign">
              <b>One card lands on a named seat.</b>{' '}
              The hold is the weight.
              <span className="wmeta">
                an assignment recorded — never the work begun
              </span>
            </p>
          </HoldToSign>
          {refused && (
            <p className="refused" role="status">{refused}</p>
          )}
        </div>
      ) : (
        <Unsigned act="assign a case" />
      )}
    </div>
  )
}

/** One unanswered page. Ordinary is quiet ink; STALE — the sweep's own
 *  `stale_sealed_at` mark, a page whose ack clock ran out unanswered —
 *  earns the amber attention register (§2.3/§7.3: attention, never alarm;
 *  nothing broke, an answer is owed). Loud is gated on the record's mark,
 *  never on a client clock. */
function PageRow(
  { p, seat, onActed, unread }:
  { p: DispatchPage; seat: Seat | null; onActed: () => void
    unread?: DispatchUnread },
) {
  const stale = p.stale_sealed_at !== null
  return (
    <div className={`esc${stale ? ' high' : ''}`}>
      {/* ⚑ the kickers. */}
      <div className="esckick">
        {stale ? 'stale — its ack clock ran out · unanswered' : 'unanswered'}
      </div>
      {/* the breach class — the machine's own word, raw in the mono voice
          (no lexicon registry sweeps it; the header carries the check). */}
      <div className="escwho">{p.subject_kind}</div>
      <div className="escmeta">
        <span className="mono">{p.subject_id}</span>
        {p.card_id && (
          <> {'·'} card <span className="mono">{p.card_id}</span></>
        )}
        {' · '}
        <span className="mono">{p.channel}</span>
        {' → '}
        <span className="mono">{p.contact_ref}</span>
        {' · sent '}
        <span className="mono">{age(p.sent_at)}</span>
        {' · '}
        {ackState(p.ack_deadline)}
      </div>
      {/* (issue 892) the reports nobody has opened, by id — her words only
          after a seat's click opens one card. */}
      {unread && <UnreadBatch batch={unread} signedIn={seat !== null} />}
      <AckPageAct p={p} seat={seat} onActed={onActed} />
      {typeof p.manual_required_at === 'string' &&
        <ManualFallbackAct p={p} seat={seat} onActed={onActed} />}
    </div>
  )
}

/** One unacknowledged assignment — a card on a seat, the ack clock live. */
function AssignmentRow(
  { a, seat, onActed }:
  { a: DispatchAssignment; seat: Seat | null; onActed: () => void },
) {
  return (
    <div className="esc">
      {/* ⚑ */}
      <div className="esckick">assigned · unacknowledged</div>
      <div className="escwho">{a.card_id}</div>
      <div className="escmeta">
        {'→ '}
        <span className="mono">{a.assignee_ref}</span>
        {' · assigned '}
        <span className="mono">{age(a.assigned_at)}</span>
        {' · '}
        {ackState(a.ack_deadline)}
      </div>
      <AckAssignmentAct a={a} seat={seat} onActed={onActed} />
      {/* the redirect, on every row a witnessed seat can see — a
          dispatcher's act, so it is not gated to the assignee. When no
          seat is signed in it renders NOTHING (not a second unsigned
          atom): the ack's atom above already speaks the gate's one
          truth, and DON'T 11 forbids the tease, not the silence. */}
      {seat && <ReassignAct a={a} seat={seat} onActed={onActed} />}
    </div>
  )
}

export function Dispatch({ seat = null }: { seat?: Seat | null } = {}) {
  const read = useConsoleRead()
  const [data, setData] = useState<OpenDispatch | null>(null)
  const [refused, setRefused] = useState<string | null>(null)
  // A RE-READ AFTER EVERY ACT, not a local state patch (the siblings'
  // precedent): what the surface then shows is the RECORD's answer to what
  // still waits, read back from the wire.
  const [acted, setActed] = useState(0)
  const onActed = useCallback(() => setActed((n) => n + 1), [])

  useEffect(() => {
    let live = true
    // Cleared before the re-read so an act that lands and a re-read that
    // then FAILS cannot render the old lists beside an admission that they
    // could not be read (the siblings' precedent). On first mount both are
    // already null and this is a no-op.
    setData(null)
    setRefused(null)
    read('/api/console/dispatch')
      .then(async (r) => {
        if (r.ok) return r.json()
        // The read is gated (born beside its three acts), so 401 is an
        // ordinary answer meaning one specific thing: this browser has no
        // witnessed seat. Said in the surface's own words — what a reader
        // must know is what to DO. It rides the amber branch below, NEVER
        // the calm. ⚑ build-authored.
        if (r.status === 401) {
          throw new Error('no operator is signed in — pages and '
            + 'assignments answer only to a witnessed seat')
        }
        return readFailed(r)
      })
      // A 200 must carry the WHOLE contract — both arrays. A body that
      // parses but is not that shape answered nothing in the contract;
      // admit it rather than crash or blank (the siblings' falsy-200 law).
      .then((got) => {
        if (!live) return
        const o = got as OpenDispatch
        const pagesCarryManualState = o && Array.isArray(o.pages) &&
          o.pages.every((p) => p &&
            (p.manual_required_at === null ||
             typeof p.manual_required_at === 'string'))
        if (pagesCarryManualState && Array.isArray(o.assignments)) {
          setData(o)
        } else {
          // ⚑
          setRefused('the read answered with no record')
        }
      })
      .catch((err: Error) => { if (live) setRefused(err.message) })
    return () => { live = false }
  }, [acted, read])

  // LOADING IS NOTHING (§7.2, DON'T 10) — the shell is painted and this
  // materializes when the read lands. No spinner, no skeleton.
  if (!data && !refused) return null

  return (
    // ⚑ the section's name to a screen-reader user.
    <section className="dispatch" aria-label="Dispatch — pages and assignments">
      {refused && (
        // §7.3 / DON'T 2 — an amber admission with the bold LEAD, NEVER the
        // calm: an unreadable lane reported as answered would be the false
        // calm the covenant refuses. ⚑ the lead.
        <p className="escrefused" role="status">
          <b>the dispatch lane could not be read</b>
          {` — ${refused}`}
        </p>
      )}

      {data && data.pages.length === 0 && data.assignments.length === 0 && (
        // §7.1 — THE BEST STATE, only ever on a read that ANSWERED with
        // both lists empty: every page answered, every assignment
        // acknowledged. ⚑
        <p className="esccalm">
          Nothing waits on this lane — every page answered, every
          assignment acknowledged.
        </p>
      )}

      {data && data.pages.length > 0 && (
        <div className="card esccard">
          {/* the count carries its basis (DON'T 5). ⚑ */}
          <div className="escwhat">
            {`${data.pages.length} page${data.pages.length === 1 ? '' : 's'}`
              + ' unanswered · a named answer is owed'}
          </div>
          {data.pages.map((p) => (
            <PageRow key={p.page_id} p={p} seat={seat} onActed={onActed}
                     unread={data.unread?.find((u) => u.page_id === p.page_id)} />
          ))}
        </div>
      )}

      {data && data.assignments.length > 0 && (
        <div className="card esccard">
          {/* ⚑ */}
          <div className="escwhat">
            {`${data.assignments.length} assigned · awaiting acknowledgment`}
          </div>
          {data.assignments.map((a) => (
            <AssignmentRow key={a.assignment_id} a={a} seat={seat}
                           onActed={onActed} />
          ))}
        </div>
      )}

      {data && <AssignAct seat={seat} onActed={onActed} />}
    </section>
  )
}
