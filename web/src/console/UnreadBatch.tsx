import { useEffect, useState } from 'react'

// THE UNREAD-REPORT CLOCK ON THE CONSOLE (issue #892, slice one).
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
// (`packages/spine/unread.py`, marked DRAFT (A6)); this file renders them
// verbatim and authors none. Its own words are routine labels.

export type DispatchUnreadCard = {
  card_id: string
  channel: string | null
  waited_minutes: number | null
  opened: boolean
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
  const [opened, setOpened] = useState(c.opened)
  const [words, setWords] = useState<Words | null>(null)
  const [said, setSaid] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)

  // THE ONE PLACE THE OPEN IS SENT: this handler, run by the seat's click
  // (or Enter/Space on the button, the same event).
  async function open() {
    setBusy(true)
    setSaid(null)
    try {
      const r = await fetch(`/api/console/cards/${c.card_id}/open`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({}),
      })
      if (!r.ok) {
        const parsed = await r.json().catch(() => null)
        throw new Error(typeof parsed?.detail === 'string'
          ? parsed.detail : `the open was refused (${r.status})`)
      }
      setOpened(true)
      const w = await fetch(`/api/console/cards/${c.card_id}/report`)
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
      {' · '}
      <span>{c.reason}</span>
      {opened && <> {'·'} <span>opened</span></>}
      {signedIn && !words && (
        <>
          {' '}
          <button type="button" onClick={open} disabled={busy}>
            Open this report
          </button>
        </>
      )}
      <p role="status" aria-live="polite" className="unread-said">
        {said ?? ''}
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

export function UnreadBatch(
  { batch, signedIn }: { batch: DispatchUnread; signedIn: boolean },
) {
  return (
    <div className="unread-batch">
      <ul aria-label="Reports nobody has opened">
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

export function UnreadLine() {
  const [line, setLine] = useState<string | null>(null)
  useEffect(() => {
    let live = true
    fetch('/api/console/unread')
      .then(async (r) => (r.ok ? r.json() : null))
      .then((got) => {
        if (live && got && typeof got.line === 'string') setLine(got.line)
      })
      .catch(() => {})
    return () => { live = false }
  }, [])
  if (!line) return null
  return (
    <p className="escrefused" role="status">
      <b>{line}</b>
    </p>
  )
}
