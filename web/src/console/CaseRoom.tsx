import { useEffect, useState } from 'react'

import { Entry } from './Entry'

// THE CASE-ROOM — SCREEN 3, the notice/case READ half (DESIGN.md §5.6).
//
// PILOT ARC A · phase 2b. Every claim here arrives on the wire from
// `GET /api/console/cards/{id}/notices`; nothing is a fixture and nothing is
// guessed. This is the READ half only — the act panel, the grave acts and
// the freeze switch are the ACTING surfaces (§5.6's `.fill` + hold, §5.8's
// freeze), which are phase 3, blocked on the founder's ruling for the
// gravest of them (§11-A7). This surface takes no acts and offers no path to
// one.
//
// **WHAT IT RENDERS, AND WHERE EACH THING COMES FROM:**
//
//  - **The triad** (§5.6): owner · the NAMED approver + their reason + when ·
//    expiry. The named human is always shown; a DRAFT that no one has signed
//    says exactly that rather than showing an anonymous gravity (DON'T 11).
//  - **The delivery ladder**, classed presumed-vs-confirmed by what the wire
//    PROVES. `confirmed_read` is the one rung that is a read (and the 0006
//    CHECK guarantees it only on first-party channels); `gateway_accepted` is
//    the ceiling and it is NOT a read — it renders as a presumed `Entry` with
//    all three signals (§5.6a, DON'T 4).
//  - **The fates that did not go** — a suppression the endpoint asked for
//    (◦, amber) and a failure (✕, INK, never alarm: a refusal that worked is
//    the system behaving, §7.3).
//  - **The withheld variant** (§5.6 L164): the operator sees the audience's
//    FATES, never its people — `notice_read.py` aggregates so no recipient
//    identity rides out (0015's whole reason), and this says so.
//  - **The confession linkage** where `correction_event_id` is set: this
//    notice corrects that sealed event, and reaches the same audience through
//    the same machinery (§5.7 L442).
//
// **WHAT IT DOES NOT RENDER, each because inventing it would put words in the
// record's mouth:** a DISPLAY NAME for `owner_ref`/`approver_ref` (they are
// registry refs — the same session wall §11-A14 records; the ref renders as
// the ref); the incident-evidence `confirmed` tier ("three agreeing reports",
// §5.6) — that is `spine.reports.verification_tier`, exposed only through the
// reduced-role queue view and outside this card-scoped read's grant, so this
// surface does not claim it and leaves it to the evidence read that already
// carries it (flagged, not decided).

/** The wire contract, mirroring `console/notice_read.py`'s models — typed so
 *  a field the read renames breaks this file rather than blanking the
 *  surface (the fixture-honesty rule `Ledger.tsx` states). */
export type DeliveryRung = {
  channel: string
  state: string
  count: number
  honesty: 'confirmed' | 'presumed' | 'did_not_go'
  /** True for `confirmed_read` and nothing else — the one claim that may not
   *  lie, computed and witnessed one layer down. */
  claims_read: boolean
}
export type Approval = {
  approver_ref: string
  reason: string
  approved_at: string
}
export type Confession = {
  correction_event_id: string
  corrected_literal: string | null
  corrected_at: string | null
}
export type CardNotice = {
  notice_id: string
  state: string
  owner_ref: string
  urgency: string | null
  harm_correction: boolean
  expiry: string | null
  approval: Approval | null
  deliveries: DeliveryRung[]
  confession: Confession | null
}
export type CardNotices = { card_id: string; notices: CardNotice[] }

/** 24-hour local clock — the same shape `Ledger.tsx` uses, kept local rather
 *  than imported: a component reaching into another component's private
 *  helper is the coupling the house declines (`ConsoleShell.test.tsx`). */
function clock(iso: string | null): string {
  if (!iso) return ''
  const d = new Date(iso)
  return Number.isNaN(d.getTime()) ? '' : d.toTimeString().slice(0, 5)
}

/** The kicker names the state and — when the state earns it — takes amber
 *  (§5.3/§5.4: attention is earned by state, never by decoration). */
function Kicker({ n }: { n: CardNotice }) {
  const attn = n.harm_correction
    || n.urgency === 'urgent' || n.urgency === 'critical'
  const parts = [n.state]
  if (n.urgency) parts.push(n.urgency)
  if (n.harm_correction) parts.push('harm correction')
  return (
    <div className={`kicker notekick${attn ? ' attn' : ''}`}>
      {parts.join(' · ')}
    </div>
  )
}

/** §5.6's triad — the three locks, each from the wire. */
function Triad({ n }: { n: CardNotice }) {
  return (
    <>
      <div className="kv">
        <span className="k">Owner</span>
        {/* a registry ref — the machine voice (§3.1) */}
        <span className="v mono">{n.owner_ref}</span>
      </div>
      {n.approval ? (
        <>
          <div className="kv">
            <span className="k">Approved by</span>
            {/* a HUMAN's act — Switzer, not mono, the same call `Ledger.tsx`
                makes for a human `actor_ref` (DON'T 11: the named human is on
                the record). */}
            <span className="v">{n.approval.approver_ref}</span>
          </div>
          <div className="kv">
            <span className="k">Reason</span>
            <span className="v">{n.approval.reason}</span>
          </div>
          <div className="kv">
            <span className="k">Approved</span>
            <span className="v mono">{clock(n.approval.approved_at)}</span>
          </div>
        </>
      ) : (
        // DON'T 11 — a draft names no human, and the surface SAYS so. Amber,
        // because it is a limit the machine is admitting (Voice 3).
        <div className="kv">
          <span className="k">Approved by</span>
          <span className="v warn">not yet — no human has signed this notice</span>
        </div>
      )}
      <div className="kv">
        <span className="k">Expiry</span>
        {/* never "valid until None" — a notice may lawfully carry no expiry
            (the `expiry_in_flight` CHECK only binds it at `notice_active`). */}
        <span className={n.expiry ? 'v mono' : 'v'}>
          {n.expiry ? clock(n.expiry) : 'none recorded'}
        </span>
      </div>
    </>
  )
}

/** The delivery-honesty panel (§5.6 L399-403) — a required fixture of any
 *  surface that sends. */
function Delivery({ n }: { n: CardNotice }) {
  const rungs = n.deliveries.filter((d) => d.honesty !== 'did_not_go')
  const fates = n.deliveries.filter((d) => d.honesty === 'did_not_go')
  return (
    <div className="deliverypanel">
      <div className="kicker">Delivery</div>
      {n.deliveries.length === 0 && (
        // §7.1 — nothing dispatched is a calm sentence, not a zero-state card.
        <p className="nodeliv">Nothing has been dispatched for this notice yet.</p>
      )}
      {rungs.map((d) => (
        <Entry
          key={`${d.channel}-${d.state}`}
          // THE VARIANT IS GATED ON `claims_read`, the wire-proven boolean —
          // NOT on a channel or a hopeful reading. A rung the wire did not
          // prove read can never reach the confirmed style. Sabotaging this
          // to always-confirmed is one of `CaseRoom.test.tsx`'s sabotages.
          variant={d.claims_read ? 'confirmed' : 'presumed'}
          said={`${d.count} on ${d.channel}`}
          tier={d.claims_read
            ? `${d.state} · a first-party receipt · the one rung that is a read`
            : `the wire proves ${d.state}, no more — never a read`}
        />
      ))}
      {fates.map((d) => {
        const held = d.state === 'endpoint_suppressed'
        return (
          <div className={`fate ${held ? 'held' : 'gone'}`}
               key={`${d.channel}-${d.state}`}>
            {/* DON'T 5 — never a bare mark: the reason travels with it. */}
            <b>{held ? '◦' : '✕'}</b>{' '}
            {`${d.count} ${d.channel} · `}
            {held
              ? 'the endpoint said STOP — honored ahead of the roster'
              : `${d.state} · did not reach the channel`}
          </div>
        )
      })}
      {/* §5.6's WITHHELD variant, on the audience: the operator sees the
          fates, never the people. */}
      <Entry
        variant="withheld"
        said="Recipient identities are withheld from this seat"
        tier="you act on the audience, not the person"
      />
    </div>
  )
}

/** §5.6/§5.7's confession linkage — this notice corrects that event. */
function ConfessionLine({ c }: { c: Confession }) {
  return (
    <div className="confession">
      <b>corrects {c.correction_event_id}</b>{' '}
      {c.corrected_literal
        ? `— ${c.corrected_literal}, sealed ${clock(c.corrected_at)}. `
          + 'The correction reaches the same audience through the same '
          + 'machinery.'
        : '— the corrected event is not readable from this seat. The tie is '
          + 'recorded; the body waits on the event.'}
    </div>
  )
}

export function CaseRoom({ cardId }: { cardId: string }) {
  const [data, setData] = useState<CardNotices | null>(null)
  const [refused, setRefused] = useState<string | null>(null)

  useEffect(() => {
    let live = true
    setData(null)
    setRefused(null)
    fetch(`/api/console/cards/${cardId}/notices`)
      .then(async (r) => {
        if (r.ok) return r.json()
        // THE REFUSAL CARRIES THE SERVER'S OWN REASON, and the API's refusal
        // is deliberately FLAT (no enumeration oracle) — this surface must
        // not narrow it (§7.3: mark + reason, never a silent drop).
        const body = await r.json().catch(() => null)
        throw new Error(body?.detail || `the read failed (${r.status})`)
      })
      // A 200 that parses to a FALSY body answered nothing — the same case
      // the rail and the ledger meet, admitted rather than left sitting blank.
      .then((d) => {
        if (!live) return
        if (d) setData(d as CardNotices)
        else setRefused('the read answered with no record')
      })
      .catch((e: Error) => { if (live) setRefused(e.message) })
    return () => { live = false }
  }, [cardId])

  // LOADING IS NOTHING (§7.2, DON'T 10) — the shell is painted and this
  // column materializes when the read lands. No spinner, no skeleton.
  if (!data && !refused) return null

  return (
    <section className="caseroom">
      {refused && (
        // A QUIET MARK AND A REASON — never alarm (§7.3). A refused read is
        // the system behaving; the alarm register belongs to breakage alone.
        <div className="who">
          <b>✕ no case</b>
          {` — ${refused}`}
        </div>
      )}

      {data && data.notices.length === 0 && (
        // §7.1 — a card with no notice is a calm sentence, not a zero-state
        // card. (The API flat-refuses this today; handled for a future
        // authenticated edge that may answer empty.)
        <p>No notice has been drafted on this card yet.</p>
      )}

      {data && data.notices.map((n) => (
        <article className="card casenote" key={n.notice_id}>
          <Kicker n={n} />
          <h3>Notice</h3>
          <Triad n={n} />
          <Delivery n={n} />
          {n.confession && <ConfessionLine c={n.confession} />}
        </article>
      ))}
    </section>
  )
}
