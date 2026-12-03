// PILOT ARC A · phase 2 — THE LEDGER SURFACE, CHECKED.
//
// **THIS SUITE IS NOT GATED EITHER**, for the reason `ConsoleShell.test.tsx`
// states in its own words: `web/` sits outside every gate, CI runs
// `python evals/run_evals.py`, and wiring vitest in is anchor-branch work the
// founder owns (Q-15). The layer that IS gated over these files is
// `packages/spine/tests/test_console_design.py` — it reads every file in this
// directory, including this one, for colour literals, a third font face, and
// a size that is not a rung.
//
// The properties held here are the ones the python witnesses cannot see: that
// a BROKEN chain reaches the screen as breakage and does not wear the sealed
// record's own mark, that a refusal is quiet rather than alarming, and that
// the two voices stay distinguishable on the `who` line.
/// <reference types="vite/client" />
// `?raw` is Vite's own text import (typed by the reference above) — the two
// sheets as STRINGS, so the cascade witness at the foot of this file reads
// the same bytes the browser is served. `@types/node` is not a dependency of
// this workspace and this is not a reason to make it one.
import consoleTokensCss from './console-tokens.css?raw'
import consoleShellCss from './console-shell.css?raw'

import { render, screen, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { Ledger } from './Ledger'
import type { CardLedger } from './Ledger'
import { sentence } from './lexicon'
import { router } from '../router'

const CARD = '11111111-2222-4333-8444-555555555555'
const E1 = 'aaaaaaaa-0000-4000-8000-000000000001'
const E2 = 'aaaaaaaa-0000-4000-8000-000000000002'

/** A clean walk: two sealed events, one human act and one machine act.
 *
 *  **TYPED AGAINST THE COMPONENT'S OWN WIRE CONTRACT, not shaped freehand.**
 *  A fixture that only happens to look like the payload is a test agreeing
 *  with itself; annotated, a field the read renames breaks this file rather
 *  than passing while the surface goes blank. */
function cleanLedger(): CardLedger {
  return {
    card_id: CARD,
    entries: [
      {
        event_id: E1,
        seq: 1,
        literal: 'notice.drafted',
        actor_type: 'system_job',
        actor_ref: 'notify.compose',
        actor_kind: 'machine',
        recorded_at: '2026-08-12T20:12:03.000Z',
      },
      {
        event_id: E2,
        seq: 2,
        literal: 'notice.approved',
        actor_type: 'human',
        actor_ref: 'dean-okonkwo',
        actor_kind: 'seat',
        recorded_at: '2026-08-12T20:14:41.000Z',
      },
    ],
    chain: {
      entries: 41,
      breaks: 0,
      first_break: null,
      at: '2026-08-12T19:42:00.000Z',
      checked: ['canonical', 'chain'],
      unchecked: ['merkle', 'timestamp', 'coverage'],
    },
  }
}

/** The same card on a chain that does not verify. */
function brokenLedger(): CardLedger {
  const l = cleanLedger()
  l.chain.breaks = 2
  l.chain.first_break = 'seq 7: prev_hash is not the prior row’s row_hash'
  return l
}

/** A witnessed seat — the shape `ConsoleShell.tsx` passes down from whoami.
 *  Fictional, like every identity in this repo. */
const SEAT = { handle: 'dean-okonkwo', display_name: 'Dean Okonkwo' }

/** Mount the component with one canned answer, inside the console scope the
 *  sheet targets.
 *
 *  **THE SEAT DEFAULTS TO SIGNED-IN since C2-3.** Every property in this file
 *  except the export pair is about the READ, which is open to everyone; the
 *  export link is the one thing the seat governs, so defaulting it in keeps
 *  the other witnesses measuring what they were written to measure. */
async function withLedger(body: unknown, status = 200,
                          seat: typeof SEAT | null = SEAT) {
  vi.spyOn(globalThis, 'fetch').mockResolvedValue(
    new Response(JSON.stringify(body), {
      status,
      headers: { 'Content-Type': 'application/json' },
    }),
  )
  const view = render(
    <main className="console">
      <Ledger cardId={CARD} seat={seat} />
    </main>,
  )
  return view
}

afterEach(() => {
  vi.restoreAllMocks()
})

describe('§7.2 — loading materializes, it never spins', () => {
  it('renders NOTHING while the read is in flight', async () => {
    vi.spyOn(globalThis, 'fetch')
      .mockReturnValue(new Promise<Response>(() => {}))
    const { container } = render(
      <main className="console">
        <Ledger cardId={CARD} />
      </main>,
    )
    // DON'T 10: no spinner exists in this product, and §11-A5b's reading is
    // that a skeleton mimicking entries that may never exist is worse than
    // an empty column.
    expect(container.querySelector('.ledgrid')).toBeNull()
    expect(container.querySelector('[role="progressbar"]')).toBeNull()
    expect(container.textContent).toBe('')
  })
})

describe("§5.7 — the header states the chain's condition", () => {
  it('shows entries AND breaks, in the seal register, when clean',
     async () => {
    // §5.7's law verbatim: "entry count and break count are BOTH shown;
    // 'verified' without '0 breaks' is a soft claim."
    const { container } = await withLedger(cleanLedger())
    const chip = await waitFor(() => {
      const el = container.querySelector('.lhead .sealchip')
      expect(el).toBeTruthy()
      return el!
    })
    expect(chip.textContent).toContain('41 entries')
    expect(chip.textContent).toContain('0 breaks')
    expect(chip.textContent).toContain('chain verified')
    // A clean chain has nothing for the alarm register to say (§2.3's note:
    // "a console that renders alarm red on a busy-but-working night is in
    // violation of L2").
    expect(container.querySelector('.breakage')).toBeNull()
  })

  it('names WHAT IT DID NOT CHECK, so "verified" is not a soft claim',
     async () => {
    // DON'T 4. `proof/verify.py` has five layers; a database walk reaches
    // two. Voice 3's job is the underside of things — saying which.
    const { container } = await withLedger(cleanLedger())
    await waitFor(() => expect(container.querySelector('.lhead')).toBeTruthy())
    const text = container.textContent!
    expect(text).toContain('canonical + chain')
    expect(text).toContain('merkle, timestamp, coverage')
  })
})

describe('§2.3 — alarm-red is truth-of-breakage, and here it is true',
         () => {
  it('renders a BREAK as breakage, and REFUSES the sealed mark', async () => {
    // **THE ONE RENDERING THIS WHOLE SCREEN EXISTS TO GET RIGHT.** A broken
    // chain wearing `.sealchip` would be the record's own mark asserting the
    // thing that just failed — teal is earned by the state being good
    // (§5.5's law), and this state is not good.
    const { container } = await withLedger(brokenLedger())
    const panel = await waitFor(() => {
      const el = container.querySelector('.breakage')
      expect(el).toBeTruthy()
      return el!
    })
    expect(panel.textContent).toContain('The chain does not verify')
    // DON'T 5 — the count never stands alone; the first break is named.
    expect(panel.textContent).toContain('seq 7')
    expect(container.querySelector('.lhead .sealchip')).toBeNull()
    expect(container.querySelector('.lhead')!.textContent)
      .toContain('2 breaks')
    expect(container.querySelector('.lhead')!.textContent)
      .not.toContain('chain verified')
  })
})

describe('§5.7 — every entry is attributed, in the voice its kind earns',
         () => {
  it("reads a human's act as `act of` and a machine's as `by`", async () => {
    // DON'T 11: no anonymous gravity. And §3.1: a machine-minted ref is
    // mono. A ledger where a model run and a dean's signature render
    // identically has stopped saying whether a person was in the loop.
    const { container } = await withLedger(cleanLedger())
    await waitFor(() => expect(container.querySelector('.lentry')).toBeTruthy())
    const rows = [...container.querySelectorAll('.lentry')]
    expect(rows).toHaveLength(2)

    const human = rows[1].querySelector('.who')!
    expect(human.textContent).toContain('act of')
    expect(human.querySelector('b')!.textContent).toBe('dean-okonkwo')
    expect(human.querySelector('b')!.className).not.toContain('mono')

    const machine = rows[0].querySelector('.who')!
    expect(machine.textContent).toContain('by')
    expect(machine.textContent).toContain('a system job')
    expect(machine.querySelector('b')!.className).toContain('mono')
  })

  it('carries the seal chip with the event id and its sealed time',
     async () => {
    // §5.7: every entry ends in "`.sealchip` carrying the event id and its
    // sealed time". The id is not truncated — two events sharing a prefix
    // would become one record on the surface.
    const { container } = await withLedger(cleanLedger())
    const chip = await waitFor(() => {
      const el = container.querySelector('.lentry .sealchip')
      expect(el).toBeTruthy()
      return el!
    })
    expect(chip.textContent).toContain(E1)
    expect(chip.textContent).toContain('sealed')
  })

  it('renders a literal HE HAS NOT RULED ON as the machine wrote it, in mono',
     async () => {
    // R8's other half. The candidate draws human headlines; the wire serves a
    // term from a closed vocabulary, and 72 of the 81 words still have no
    // sentence of his. Those render as themselves, in the machine voice — the
    // safe direction, and each one stands on §11-A35 for his hand.
    // `notice.dispatched` is one of them AND its producer is live, so this is
    // a headline a real campus can put on the ledger tomorrow.
    const led = cleanLedger()
    led.entries[0].literal = 'notice.dispatched'
    const { container } = await withLedger(led)
    const h = await waitFor(() => {
      const el = container.querySelector('.lentry h4')
      expect(el).toBeTruthy()
      return el!
    })
    expect(h.textContent).toBe('notice.dispatched')
    expect(h.className).toContain('mono')
  })

  it('renders a RATIFIED headline in his words, and drops the machine voice',
     async () => {
    // `A35-RAT 2026-08-14` — six ledger headlines came back ratified as
    // drafted, and the fixture's own two are among them. The FACE moves with
    // the answer exactly as it does for a drawn sentence: a ruling is an
    // authorship, not a lesser one.
    //
    // `notice.approved` → *Notice signed* is a READING he took as drafted:
    // the wire word is `approved` and every hand he drew on the act says
    // SIGN, so the act's word won over the column's.
    const { container } = await withLedger(cleanLedger())
    const heads = await waitFor(() => {
      const els = container.querySelectorAll('.lentry h4')
      expect(els.length).toBe(2)
      return els
    })
    expect(heads[0].textContent).toBe('Notice drafted')
    expect(heads[1].textContent).toBe('Notice signed')
    for (const h of heads) {
      expect(h.className).not.toContain('mono')
      expect(h.textContent).not.toContain('notice.')
    }
  })

  it('renders HIS SENTENCE where he drew one, and drops the machine voice',
     async () => {
    // R8, 2026-08-12: "A20: HIS DRAWN SENTENCES ARE LAW." `correction.issued`
    // is one of the three headlines he drew (L438), so this entry reads his
    // words — and the FACE moves with them. `.lentry h4`'s own CSS rule has
    // always been `var(--ui)`; only the `.mono` override made the headline
    // machine-set. A sentence of his in JetBrains Mono would be the console
    // dressing a person's prose as a machine term, one voice wrong (§3.1/§5.7).
    const led = cleanLedger()
    led.entries[0].literal = 'correction.issued'
    const { container } = await withLedger(led)
    const h = await waitFor(() => {
      const el = container.querySelector('.lentry h4')
      expect(el).toBeTruthy()
      return el!
    })
    expect(h.textContent).toBe('Correction issued')
    expect(h.textContent).not.toContain('correction.issued')
    expect(h.className).not.toContain('mono')
  })
})

// Issue 675 — A MEMBER'S ACT IS SERVED WITH NO REFERENCE, AND SHOWN SO.
//
// The read withholds the actor's ref for the acts a member takes (her report,
// her contest, her standing question, her ride-back answer) and serves the
// wire's class word instead. The screen shows that word raw where a name
// would be, in the machine's face, as it shows every wire word that has no
// seated sentence; the words a seat should read there are the founder's
// (issue 675, his item 3).
//
// **A FAILURE HERE NAMES A CLASS, NEVER A VALUE** (round two, the check's
// F2): every assertion is a boolean with a class sentence, and every wait is
// `quietly`, whose timeout carries that sentence and not testing-library's
// DOM dump. No assertion form here prints the DOM or a received string.
const E3 = 'aaaaaaaa-0000-4000-8000-000000000003'
/** A fictional member's contact: it must never reach the DOM, nor a failure. */
const MEMBER_CONTACT = 'ledger-screen-member@example.edu'

function memberLedger(): CardLedger {
  const l = cleanLedger()
  l.entries.unshift({
    event_id: E3,
    seq: 1,
    literal: 'report.received',
    actor_type: 'human',
    actor_ref: null,
    actor_kind: 'member',
    recorded_at: '2026-08-12T20:10:00.000Z',
  })
  return l
}

/** Wait until `holds()`; on a timeout, fail with `klass` alone. */
async function quietly(holds: () => boolean, klass: string) {
  await waitFor(() => {
    if (!holds()) throw new Error(klass)
  }, { onTimeout: () => new Error(klass) })
}

const rows = (c: HTMLElement) => [...c.querySelectorAll('.lentry')]
const refused = (c: HTMLElement) => (c.textContent ?? '').includes('✕ no ledger')

describe("Issue 675 — a member's act is shown without her reference", () => {
  it('reads `act of` and the wire\'s class word, in the machine face', async () => {
    const { container } = await withLedger(memberLedger())
    await quietly(() => rows(container).length === 3, 'the three ledger rows never rendered')
    const [member, machine, seat] = rows(container)
    const who = member.querySelector('.who')
    expect(who?.textContent === 'act of member',
      "a member's withheld act does not read `act of member`").toBe(true)
    expect(who?.querySelector('b')?.className.includes('mono') === true,
      "a member's withheld act is not set in the machine face").toBe(true)
    // the positive controls: the seat is still named in the human face, the
    // machine still by its ref
    const seatName = seat.querySelector('.who b')
    expect(seatName?.textContent === 'dean-okonkwo',
      "a seat's act is not named by the seat's handle").toBe(true)
    expect(seatName?.className.includes('mono') === false,
      "a seat's name is set in the machine face").toBe(true)
    expect((machine.querySelector('.who')?.textContent ?? '').includes('by notify.compose'),
      "a machine's act is not named by its ref").toBe(true)
    // nothing an empty or absent ref would print
    const text = container.textContent ?? ''
    expect(text.includes('null') || text.includes('undefined'),
      'an absent reference printed as `null` or `undefined`').toBe(false)
  })

  it('a row reads, to a screen reader, as today\'s rows do: time, headline, who, seal', async () => {
    const { container } = await withLedger(memberLedger())
    await quietly(() => rows(container).length === 3, 'the three ledger rows never rendered')
    const row = container.querySelector('.lentry')
    expect(row?.tagName === 'ARTICLE', "a member's row is not an article").toBe(true)
    expect(row?.getAttribute('aria-hidden') === null, "a member's row is hidden from a screen reader").toBe(true)
    expect(row?.querySelector('h4')?.textContent === sentence('event:report.received'),
      "a member's row does not carry the report's headline").toBe(true)
    expect((row?.textContent ?? '').includes('act of member'),
      "a member's row does not read `act of member`").toBe(true)
    expect((row?.textContent ?? '').includes(`${E3} · sealed`),
      "a member's row does not carry its seal").toBe(true)
    // no new stop on the Tab walk: a ledger line holds no control at all
    expect(container.querySelectorAll(
      '.lentry a, .lentry button, .lentry input, .lentry [tabindex]').length === 0,
    'a ledger row holds a control').toBe(true)
  })

  it('REFUSES a member line that arrives WITH a reference, and never prints it', async () => {
    const leaked = memberLedger()
    leaked.entries[0].actor_ref = MEMBER_CONTACT
    const { container } = await withLedger(leaked)
    await quietly(() => refused(container),
      "a member's line that arrived with a reference was not refused")
    expect((container.textContent ?? '').includes('the read answered with an invalid record'),
      'the refusal does not say the record was invalid').toBe(true)
    expect((container.textContent ?? '').includes(MEMBER_CONTACT),
      "the screen printed a member's self-typed address").toBe(false)
    expect(container.querySelector('.lentry') === null, 'a refused ledger rendered a row').toBe(true)
  })

  it('REFUSES a seat line that arrives with NO reference', async () => {
    const nameless = cleanLedger()
    nameless.entries[1].actor_ref = null
    const { container } = await withLedger(nameless)
    await quietly(() => refused(container), "a seat's line with no reference was not refused")
    expect(container.querySelector('.lentry') === null, 'a refused ledger rendered a row').toBe(true)
  })

  it('REFUSES a line whose kind the wire does not define', async () => {
    const odd = memberLedger() as unknown as { entries: Record<string, unknown>[] }
    odd.entries[0].actor_kind = 'reporter'
    const { container } = await withLedger(odd)
    await quietly(() => refused(container), 'a line of an undefined kind was not refused')
    expect(container.querySelector('.lentry') === null, 'a refused ledger rendered a row').toBe(true)
  })

  it('finds no axe violation on a ledger with a withheld member act', async () => {
    const { container } = await withLedger(memberLedger())
    await quietly(() => rows(container).length === 3, 'the three ledger rows never rendered')
    const result = await axe.run(container, { resultTypes: ['violations'] })
    // a violation's rule id and help text only: never a node's HTML
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })
})

describe('§7.3 — a refusal is quiet, and it carries its reason', () => {
  it('shows the API’s FLAT refusal without narrowing it', async () => {
    // The route deliberately does not say whether the card is absent,
    // foreign, or merely unsealed (no enumeration oracle on an
    // unauthenticated edge). This surface must not invent the distinction
    // the API refused to draw.
    const detail = 'no sealed record is readable for that card from this seat'
    const { container } = await withLedger({ detail }, 404)
    await waitFor(() => expect(container.textContent).toContain(detail))
    // A refusal is the system BEHAVING (§7.3) — it never takes the alarm
    // register, which belongs to breakage alone.
    expect(container.querySelector('.breakage')).toBeNull()
    expect(container.textContent).toContain('✕ no ledger')
  })

  it('admits a 200 that PARSES TO A FALSY BODY rather than sitting blank',
     async () => {
    // The same case the rail meets (`ConsoleShell.tsx`): `null`/`0`/`false`/
    // `""` resolve, so a truthiness-gated render would sit permanently blank
    // wearing the appearance reserved for a read still in flight (DON'T 6).
    const { container } = await withLedger(null)
    await waitFor(() =>
      expect(container.textContent).toContain('answered with no record'))
  })
})

describe('§5.7 — the export is the one act that is only asking', () => {
  it('points at the export route and downloads a file', async () => {
    // §5.9: "asking is free; acting signs your name." An export takes no
    // hold, no name and no reason — and the browser's own download is the
    // whole mechanism, so nothing this build wrote sits between a skeptic
    // and the bytes the server sealed.
    const { container } = await withLedger(cleanLedger())
    const a = await waitFor(() => {
      const el = container.querySelector('a.sealbtn') as HTMLAnchorElement
      expect(el).toBeTruthy()
      return el
    })
    expect(a.getAttribute('href'))
      .toBe(`/api/console/cards/${CARD}/export`)
    expect(a.hasAttribute('download')).toBe(true)
    // §5.7: its caption is law, not copy.
    expect(a.querySelector('small')!.textContent)
      .toContain('a skeptic verifies offline')
  })

  it('WITHHOLDS the link with a reason when nobody is signed in', async () => {
    // **C2-3 (founder, 2026-08-13) — the export route now carries
    // `Depends(require_operator)` because its sealed payloads name people.**
    //
    // THE DEFECT THIS CLOSES IS THE QUIET ONE, and it is a property of the
    // ANCHOR rather than of this build: a link is a navigation, so no code
    // here ever sees the 401 and this surface cannot explain it. What the
    // browser then does varies — a bare error page, or the response body
    // saved as `libration-proof-<card>.json`, a refusal wearing the
    // record's own filename. What does not vary is the console saying
    // nothing, which is DON'T 6 with the seal's clothes on. (jsdom performs
    // no navigation, so the assertion below is on what is RENDERED — which
    // is the half this build controls and the half the cure changes.)
    //
    // So the anchor is not rendered at all, and the reason is stated.
    // RED-first — restore the unconditional `<a>` and this witness FAILS (measured by the door - the guard is live)
    // while the surface still offers a link that downloads a refusal.
    // (The sentence above avoids naming a colour on purpose: the design
    // guard's literal scan reads `word: … <colour> …` in a `//` comment as a
    // raw value, and it has cost a pass once already.)
    const { container } = await withLedger(cleanLedger(), 200, null)
    await waitFor(() =>
      expect(container.querySelector('.exportrow')).toBeTruthy())
    expect(container.querySelector('a.sealbtn')).toBeNull()
    // §7.3 — a mark AND a reason. A withheld affordance with no sentence
    // beside it is the same silence in a different costume.
    expect(container.querySelector('.unsigned')!.textContent)
      .toContain('Sign in to export')
    // The READ is untouched: the entries and the chain header are open to
    // everyone (the acting-plane guard gates acts and person-data, never the
    // ledger). A gate that blanked the record would be the wrong cure.
    expect(container.querySelectorAll('.lentry').length).toBe(2)
  })
})

describe('the shell mounts it, and only when a card was asked for', () => {
  it('renders no ledger on a bare /console', async () => {
    // §7.1 — nothing to show is nothing shown. No empty-state card, no
    // "select a card" prompt; the grid's first column is simply empty.
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      new Response(JSON.stringify({
        sends_open: true, thrown_by: null, reason: null,
      }), { status: 200, headers: { 'Content-Type': 'application/json' } }),
    )
    router.update({
      history: createMemoryHistory({ initialEntries: ['/console'] }),
    })
    const { container } = render(<RouterProvider router={router} />)
    await waitFor(() => expect(screen.getByText('This seat')).toBeTruthy())
    expect(container.querySelector('.ledgrid')).toBeNull()
  })

  it('renders it when `?card=` names one', async () => {
    // The shell reads `window.location`, not the router's search — the
    // reason is in `ConsoleShell.tsx`: `validateSearch` lives in
    // `router.tsx`, which is not this arc's file. Under memory history the
    // two diverge, so the harness sets the URL the browser would have set.
    const before = window.location.href
    window.history.replaceState({}, '', `/console?card=${CARD}`)
    try {
      vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
        const url = String(input)
        // The shell now mounts the case-room beside the ledger (phase 2b),
        // so `?card=` fires a third read — `/notices`. Answered with an empty
        // (but well-formed) notice list so the case-room materializes its
        // calm empty state without contending for this test's assertion.
        const body = url.endsWith('/ledger')
          ? cleanLedger()
          : url.endsWith('/notices')
            ? { card_id: CARD, notices: [] }
            : { sends_open: true, thrown_by: null, reason: null }
        return Promise.resolve(new Response(JSON.stringify(body), {
          status: 200, headers: { 'Content-Type': 'application/json' },
        }))
      })
      router.update({
        history: createMemoryHistory({ initialEntries: ['/console'] }),
      })
      const { container } = render(<RouterProvider router={router} />)
      await waitFor(() =>
        expect(container.querySelector('.ledgrid')).toBeTruthy())
      expect(container.querySelector('.lhead .sealchip')).toBeTruthy()
    } finally {
      window.history.replaceState({}, '', before)
    }
  })
})

describe('axe — the necessary layer, never the sufficient one', () => {
  it('finds no violation on the ledger, clean or broken', async () => {
    for (const body of [cleanLedger(), brokenLedger()]) {
      vi.restoreAllMocks()
      const { container, unmount } = await withLedger(body)
      await waitFor(() => expect(container.querySelector('.lhead')).toBeTruthy())
      const result = await axe.run(container, {
        resultTypes: ['violations', 'incomplete'],
      })
      // INCOMPLETE IS NOT A PASS. Under jsdom `colour-contrast` cannot be
      // measured at all (`a11y.test.tsx:141-144`) — which is exactly why the
      // breakage panel's alarm pair is pinned one layer down, in
      // `test_console_design.py`'s ledger.
      if (result.incomplete.length) {
        console.log(`axe ledger: ${result.incomplete.length} rule(s) `
          + `INCOMPLETE (not passes): `
          + result.incomplete.map((r) => r.id).join(', '))
      }
      expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
      unmount()
    }
  })
})

// ─────────────────────────────────────────────────────────────────────────
// §5.7's LAW ABOUT THE FACE, READ OFF THE CASCADE ITSELF.
//
// **THE LAW WAS INERT AND EVERY WITNESS SAID IT WAS HELD** (the 2026-08-21
// re-door's R8-3). DESIGN.md §5.7: *"a mapped headline is Switzer
// (`.lentry h4`'s own rule is `var(--ui)`), an unmapped one keeps `.mono`,
// because a machine term set in the human face reads as something a person
// wrote."* `Ledger.tsx` puts the class on faithfully, and the three witnesses
// above assert `className` — but a class is a REQUEST, and the cascade
// answered it with a no: `.console .lentry h4` is (0,2,1) and `.console
// .mono` is (0,2,0), so the mono headline rendered in Switzer in a real
// browser. Every passing tick in this file was measuring the request.
//
// So these read the STYLESHEETS, in the order `ConsoleShell.tsx` imports
// them, and compute which rule actually WINS `font-family` for the element
// the component really rendered. A regression to inert specificity — the
// override deleted, or out-specified again by a new rule — REDs here, and it
// cannot be satisfied by putting the class back on.
//
// **THE CEILING, NAMED — AND THE OLD WORDING OF IT WAS FALSE (corrected
// 2026-08-21, the lexicon cure's residual (c)).** jsdom has no cascade
// resolver worth asking (its `getComputedStyle` does not resolve `var()`,
// which is every family in this system), so the cascade is computed HERE:
// specificity + source order over the two sheets, with jsdom's own
// `matches()` doing the selector matching so no combinator is
// re-implemented. `!important`, inline `style`, `@layer` and `:where()` are
// not modelled.
//
// This sentence used to say *"none appears in either sheet"*, and TWO DO:
// `console-tokens.css:479-480` — `animation-duration: 1ms !important` and
// `transition-duration: 1ms !important`, in the `prefers-reduced-motion`
// block (§11-A10), where an `!important` is exactly right and has been there
// since that block was written. Neither touches a FAMILY, which is the only
// property this reader computes, so the model was sound and only the claim
// about the sheets was wrong — the more dangerous half to leave standing,
// because the next hand checks the claim, finds it false, and stops trusting
// the ceiling. What is TRUE, and is now machine-held rather than asserted:
// **no font-family declaration in either sheet carries `!important`**, and
// `familySetBy` THROWS if one ever does, so the model cannot go quietly
// wrong under a rule it does not understand.
/** The sheets in `ConsoleShell.tsx`'s own import order — order is half of the
 *  cascade, and a witness that reads them in the wrong one proves the wrong
 *  thing. */
const SHEETS = [consoleTokensCss, consoleShellCss]

type CssRule = { selector: string; body: string; order: number }

/** Every rule in the two sheets, flattened and in cascade order. Nested
 *  at-blocks degrade into their inner rules, which is CONSERVATIVE: a
 *  `@media` rule that set the headline's face would be seen, not skipped. */
function cssRules(): CssRule[] {
  const out: CssRule[] = []
  for (const sheet of SHEETS) {
    const css = sheet.replace(/\/\*[\s\S]*?\*\//g, '')
    for (const m of css.matchAll(/([^{}]+)\{([^{}]*)\}/g)) {
      out.push({ selector: m[1].trim(), body: m[2], order: out.length })
    }
  }
  return out
}

/** (a, b, c) as one comparable number — ids, then classes/attributes/
 *  pseudo-classes, then type selectors. */
function specificity(sel: string): number {
  const ids = (sel.match(/#[\w-]+/g) ?? []).length
  const classes = (sel.match(/\.[\w-]+|\[[^\]]*\]|:(?!:)[\w-]+/g) ?? []).length
  const types = (sel.replace(/[#.:[][^\s>+~]*/g, ' ')
    .match(/[a-zA-Z][\w-]*/g) ?? []).length
  return ids * 10000 + classes * 100 + types
}

/** The font FAMILY a declaration block sets, or `null`. Reads `font-family:`
 *  and the `font:` shorthand alike — the shorthand's family is its last
 *  component, and in these two sheets that is always a `var(--ui)` /
 *  `var(--mono)` token (the same closed set `test_console_design.py` holds
 *  the sheets to from the other side). */
function familySetBy(body: string): string | null {
  let out: string | null = null
  for (const m of body.matchAll(/(?:^|;)\s*(font-family|font)\s*:([^;]+)/g)) {
    // THE CEILING REFUSES TO BE EXCEEDED SILENTLY. This reader does not model
    // `!important`, so a family that carried one would out-rank every rule
    // below it in the real cascade and be scored here as an ordinary
    // declaration — the witness would then prove the WRONG face, and
    // pass while doing it.
    if (/!\s*important/.test(m[2])) {
      throw new Error(
        `a font-family declaration carries !important (${m[2].trim()}). `
        + 'This cascade reader does not model !important — teach it, or do '
        + 'not reach for one. It may not score the rule as ordinary.')
    }
    const vars = m[2].match(/var\(--[\w-]+\)/g)
    if (m[1] === 'font-family') out = m[2].trim()
    else if (vars) out = vars[vars.length - 1]
  }
  return out
}

/** The family the cascade really gives `el`, and how many rules were in the
 *  running for it. */
function winningFamily(el: Element): { family: string | null; seen: number } {
  let best: { family: string; spec: number; order: number } | null = null
  let seen = 0
  for (const rule of cssRules()) {
    const family = familySetBy(rule.body)
    if (!family) continue
    for (const sel of rule.selector.split(',').map((s) => s.trim())) {
      let hit = false
      try {
        hit = el.matches(sel)
      } catch {
        continue // a keyframe stop (`0%`) is not a selector
      }
      if (!hit) continue
      seen += 1
      const spec = specificity(sel)
      if (!best || spec > best.spec
          || (spec === best.spec && rule.order >= best.order)) {
        best = { family, spec, order: rule.order }
      }
    }
  }
  return { family: best?.family ?? null, seen }
}

describe('§5.7 — the VOICE moves with the answer, in the cascade', () => {
  it('an UNMAPPED headline really renders mono, not merely asks to',
     async () => {
    const led = cleanLedger()
    led.entries[0].literal = 'notice.dispatched'
    const { container } = await withLedger(led)
    const h = await waitFor(() => {
      const el = container.querySelector('.lentry h4')
      expect(el).toBeTruthy()
      return el!
    })
    expect(h.className).toContain('mono')
    const { family, seen } = winningFamily(h)
    // A cascade computation that matched nothing agrees with everything.
    expect(seen).toBeGreaterThanOrEqual(2)
    expect(family).toBe('var(--mono)')
  })

  it('a MAPPED headline really renders Switzer — the law\'s other half',
     async () => {
    const led = cleanLedger()
    led.entries[0].literal = 'correction.issued'
    const { container } = await withLedger(led)
    const h = await waitFor(() => {
      const el = container.querySelector('.lentry h4')
      expect(el).toBeTruthy()
      return el!
    })
    expect(h.className).not.toContain('mono')
    expect(winningFamily(h).family).toBe('var(--ui)')
  })
})

describe('the lexicon answers only what it holds', () => {
  it('does not walk Object.prototype for a key the map never had', () => {
    // R8-8. `LEXICON[key] ?? null` reached the prototype, so these returned
    // FUNCTIONS past a signature that says `string | null`. Unreachable
    // through a surface today — every call site prefixes an axis — which is
    // why it is closed now rather than the day one stops.
    for (const key of ['constructor', 'toString', 'hasOwnProperty',
                       '__proto__', 'valueOf']) {
      expect(sentence(key)).toBeNull()
    }
    // The control: the map still answers for a word it really holds.
    expect(sentence('event:correction.issued')).toBe('Correction issued')
  })
})

// ── W-1 · a LIST-shaped `detail` is no sentence (doors 4466 A5, 4472 A1) ────
//
// A validation 422's `detail` is a LIST (`[{type, loc, msg}]`, U2f/U2g), and a
// reader written `body?.detail || …` put it on screen as "[object Object]".
// Only a STRING detail is the server's own words; a list earns the reader's
// EXISTING fallback, unchanged. Each leg: `[leg, body, status, shown]`.
const SERVER_SAID = 'this was refused for a reason the server names'
const refusalLegs = (fallback: string): Array<[string, unknown, number, string]> => [
  ['a LIST detail earns the existing fallback',
   { detail: [{ type: 'missing', loc: ['body'], msg: 'Invalid input.' }] },
   422, fallback],
  ['a STRING detail is still the server\'s own words',
   { detail: SERVER_SAID }, 409, SERVER_SAID],
]

describe('W-1 — a LIST detail is no sentence, never "[object Object]"', () => {
  it.each(refusalLegs('the read failed (422)'))(
    'the ledger read: %s', async (_leg, body, status, shown) => {
      const { container } = await withLedger(body, status)
      await waitFor(() => expect(container.textContent).toContain(shown))
      expect(container.textContent).not.toContain('[object Object]')
    })
})


// PR77: fictional frontend contract witnesses. SQL/auth remain the unchanged
// backend's separately measured contract; these fixtures prove UI behavior.
import { act, fireEvent } from '@testing-library/react'

const CUTOFF_INPUT = '2026-08-13T01:43:03.123456+05:30'
const CUTOFF_UTC = '2026-08-12T20:13:03.123456+00:00'
const READ_STARTED = '2026-09-28T17:00:00+00:00'
const OUTSIDE_THIS_READ = [
  'commit-time visibility', 'pending or unsealed facts',
  'graph or membership history', 'past or current card state',
  'externally authenticated event time',
]

function cutoffAnswer() {
  const current = cleanLedger()
  return {
    card_id: CARD, recorded_before: CUTOFF_UTC, observed_at: READ_STARTED,
    basis: 'stored sealed-event recorded_at', selection: 'matching sealed entries',
    entries: current.entries.slice(0, 1),
    chain_at_read: { ...current.chain, at: READ_STARTED },
    chain_scope: 'tenant chain at read time; not a historical prefix proof',
    not_established: [...OUTSIDE_THIS_READ],
  }
}

function ledgerResponse(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status, headers: { 'Content-Type': 'application/json' },
  })
}

function deferredLedgerResponse() {
  let resolve!: (response: Response) => void
  const promise = new Promise<Response>((yes) => { resolve = yes })
  return { promise, resolve }
}

async function cutoffView() {
  const request = vi.spyOn(globalThis, 'fetch')
    .mockResolvedValueOnce(ledgerResponse(cleanLedger()))
  const view = render(<main className="console"><Ledger cardId={CARD} seat={SEAT} /></main>)
  await waitFor(() => expect(view.container.querySelectorAll('.lentry')).toHaveLength(2))
  // The predecessor reaches an ordinary successful current read before its
  // first missing-control failure. This is not a missing-import witness.
  await screen.findByLabelText('Recorded on or before')
  return { ...view, request }
}

function applyCutoff(value = CUTOFF_INPUT) {
  fireEvent.change(screen.getByLabelText('Recorded on or before'), { target: { value } })
  fireEvent.click(screen.getByRole('button', { name: 'Apply cutoff' }))
}

describe('PR77 bounded as-recorded Ledger', () => {
  it('keeps the exact offset and microseconds and displays the returned limits', async () => {
    const { container, request } = await cutoffView()
    request.mockResolvedValueOnce(ledgerResponse(cutoffAnswer()))
    applyCutoff()
    await screen.findByText(CUTOFF_UTC)
    expect(String(request.mock.calls[1][0])).toBe(
      `/api/console/cards/${CARD}/ledger/as-recorded?recorded_before=${encodeURIComponent(CUTOFF_INPUT)}`,
    )
    expect(screen.getByText(READ_STARTED)).toBeTruthy()
    expect(screen.getByText('stored sealed-event recorded_at')).toBeTruthy()
    expect(screen.getByText('tenant chain at read time; not a historical prefix proof')).toBeTruthy()
    for (const limit of OUTSIDE_THIS_READ) expect(screen.getByText(limit)).toBeTruthy()
    expect(container.querySelectorAll('.lentry')).toHaveLength(1)
    expect(container.textContent).toContain(E1)
    expect(container.textContent).not.toContain(E2)
    expect(container.querySelector('.lhead')!.textContent).toContain('41 entries')
    expect(container.querySelector('a.sealbtn')).toBeNull()
    expect(screen.getByLabelText(cleanLedger().entries[0].recorded_at)).toBeTruthy()
  })

  it('shows a cutoff-empty selection without saying nothing was ever sealed', async () => {
    const { container, request } = await cutoffView()
    const answer = cutoffAnswer()
    answer.entries = []
    answer.recorded_before = '2026-08-12T19:00:00+00:00'
    answer.selection = 'no matching sealed entries'
    request.mockResolvedValueOnce(ledgerResponse(answer))
    applyCutoff('2026-08-12T19:00:00Z')
    await screen.findByText('no matching sealed entries')
    expect(container.textContent).not.toContain('Nothing is sealed under this card yet')
    expect(container.querySelectorAll('.lentry')).toHaveLength(0)
    for (const limit of OUTSIDE_THIS_READ) expect(screen.getByText(limit)).toBeTruthy()
    expect(container.querySelector('.lhead')!.textContent).toContain('41 entries')
  })

  it('keeps draft edits separate and clears old rows during an applied read', async () => {
    const { container, request } = await cutoffView()
    request.mockResolvedValueOnce(ledgerResponse(cutoffAnswer()))
    applyCutoff()
    await screen.findByText(CUTOFF_UTC)
    fireEvent.change(screen.getByLabelText('Recorded on or before'), {
      target: { value: '2026-08-12T19:00:00Z' },
    })
    expect(screen.getByText(CUTOFF_UTC)).toBeTruthy()
    expect(request).toHaveBeenCalledTimes(2)
    const pending = deferredLedgerResponse()
    request.mockReturnValueOnce(pending.promise)
    fireEvent.click(screen.getByRole('button', { name: 'Apply cutoff' }))
    expect(container.querySelectorAll('.lentry')).toHaveLength(0)
    expect(screen.queryByText(CUTOFF_UTC)).toBeNull()
    expect(screen.getByRole('button', { name: 'Return to current ledger' })).toBeTruthy()
    expect(container.querySelector('[role="progressbar"]')).toBeNull()
  })

  it.each(['', '2026-08-12T20:13:03', '2026-08-12']) (
    'refuses an incomplete or naive cutoff without another request: %s', async (value) => {
      const { request } = await cutoffView()
      applyCutoff(value)
      const input = screen.getByLabelText('Recorded on or before')
      expect(input.getAttribute('aria-invalid')).toBe('true')
      const error = screen.getByText('Enter a full ISO date and time with seconds and Z or a numeric offset.')
      expect(input.getAttribute('aria-describedby')!.split(' ')).toContain(error.id)
      expect(request).toHaveBeenCalledTimes(1)
    },
  )

  it.each(['success', 'failure'])('ignores a superseded cutoff %s', async (kind) => {
    const { container, request } = await cutoffView()
    const old = deferredLedgerResponse()
    request.mockReturnValueOnce(old.promise)
    applyCutoff('2026-08-12T19:00:00Z')
    const answer = cutoffAnswer()
    request.mockResolvedValueOnce(ledgerResponse(answer))
    applyCutoff()
    await screen.findByText(CUTOFF_UTC)
    const stale = { ...answer, recorded_before: '2026-08-12T19:00:00+00:00', entries: [] }
    await act(async () => old.resolve(kind === 'success'
      ? ledgerResponse(stale) : ledgerResponse({ detail: 'obsolete refusal' }, 404)))
    expect(screen.getByText(CUTOFF_UTC)).toBeTruthy()
    expect(container.querySelectorAll('.lentry')).toHaveLength(1)
    expect(container.textContent).not.toContain('obsolete refusal')
  })

  it('returns to current mode and cannot be repopulated by the pending cutoff', async () => {
    const { container, request } = await cutoffView()
    const old = deferredLedgerResponse()
    request.mockReturnValueOnce(old.promise)
    applyCutoff()
    request.mockResolvedValueOnce(ledgerResponse(cleanLedger()))
    fireEvent.click(screen.getByRole('button', { name: 'Return to current ledger' }))
    await waitFor(() => expect(container.querySelectorAll('.lentry')).toHaveLength(2))
    expect(String(request.mock.calls[2][0])).toBe(`/api/console/cards/${CARD}/ledger`)
    expect((screen.getByLabelText('Recorded on or before') as HTMLInputElement).value).toBe('')
    await act(async () => old.resolve(ledgerResponse(cutoffAnswer())))
    expect(screen.queryByText(CUTOFF_UTC)).toBeNull()
    expect(container.querySelectorAll('.lentry')).toHaveLength(2)
    expect(container.querySelector('a.sealbtn')!.getAttribute('href')).toBe(`/api/console/cards/${CARD}/export`)
  })

  it.each(['card', 'seat'])('resets scoped data on a %s change and ignores its old response', async (kind) => {
    const { container, request, rerender } = await cutoffView()
    const old = deferredLedgerResponse()
    request.mockReturnValueOnce(old.promise)
    applyCutoff()
    const replacement = deferredLedgerResponse()
    request.mockReturnValueOnce(replacement.promise)
    const other = '11111111-2222-4333-8444-666666666666'
    rerender(<main className="console"><Ledger cardId={kind === 'card' ? other : CARD}
      seat={kind === 'seat' ? null : SEAT} /></main>)
    expect(container.textContent).not.toContain(E1)
    expect(container.textContent).not.toContain(E2)
    await act(async () => old.resolve(ledgerResponse(cutoffAnswer())))
    expect(container.textContent).not.toContain(E1)
    const current = cleanLedger()
    current.card_id = kind === 'card' ? other : CARD
    current.entries = []
    await act(async () => replacement.resolve(kind === 'card'
      ? ledgerResponse(current) : ledgerResponse({ detail: 'session required' }, 401)))
    await screen.findByLabelText('Recorded on or before')
    expect((screen.getByLabelText('Recorded on or before') as HTMLInputElement).value).toBe('')
    expect(screen.queryByText(CUTOFF_UTC)).toBeNull()
    if (kind === 'seat') {
      expect(container.querySelector('a.sealbtn')).toBeNull()
      expect(screen.getByText(/session required/)).toBeTruthy()
    } else {
      expect(container.querySelector('a.sealbtn')!.getAttribute('href'))
        .toBe(`/api/console/cards/${other}/export`)
    }
  })

  it.each(['null', 'shape', 'foreign', 'limits'])('refuses a malformed cutoff success: %s', async (kind) => {
    const { container, request } = await cutoffView()
    const answer = cutoffAnswer()
    const body = kind === 'null' ? null : kind === 'shape' ? { card_id: CARD }
      : kind === 'foreign' ? { ...answer, card_id: '11111111-2222-4333-8444-666666666666' }
      : { ...answer, not_established: undefined }
    request.mockResolvedValueOnce(ledgerResponse(body))
    applyCutoff()
    await screen.findByText(kind === 'null' ? /answered with no record/ : /answered with an invalid record/)
    expect(container.querySelectorAll('.lentry')).toHaveLength(0)
    expect(container.querySelector('.breakage')).toBeNull()
    expect(screen.queryByText(CUTOFF_UTC)).toBeNull()
  })

  it.each([401, 404, 422])('keeps server refusal %s quiet without current fallback', async (status) => {
    const { container, request } = await cutoffView()
    request.mockResolvedValueOnce(ledgerResponse({ detail: 'the requested read is unavailable' }, status))
    applyCutoff()
    await screen.findByText(/the requested read is unavailable/)
    expect(request).toHaveBeenCalledTimes(2)
    expect(container.querySelectorAll('.lentry')).toHaveLength(0)
    expect(container.querySelector('.breakage')).toBeNull()
    expect(screen.getByRole('button', { name: 'Return to current ledger' })).toBeTruthy()
  })

  it('retains the guarded detail fallback for cutoff reads', async () => {
    const { container, request } = await cutoffView()
    request.mockResolvedValueOnce(ledgerResponse({ detail: [{ message: 'fixture' }] }, 422))
    applyCutoff()
    await screen.findByText(/the read failed \(422\)/)
    expect(container.textContent).not.toContain('[object Object]')
  })

  it('submits through the labelled form and recovers a network refusal by reset', async () => {
    const { container, request } = await cutoffView()
    request.mockRejectedValueOnce(new TypeError('Network unavailable'))
    const input = screen.getByLabelText('Recorded on or before')
    fireEvent.change(input, { target: { value: CUTOFF_INPUT } })
    fireEvent.submit(input.closest('form')!)
    await screen.findByText(/Network unavailable/)
    expect(container.querySelector('.breakage')).toBeNull()
    expect(container.querySelectorAll('.lentry')).toHaveLength(0)
    request.mockResolvedValueOnce(ledgerResponse(cleanLedger()))
    fireEvent.click(screen.getByRole('button', { name: 'Return to current ledger' }))
    await waitFor(() => expect(container.querySelectorAll('.lentry')).toHaveLength(2))
    expect(screen.queryByText(/Network unavailable/)).toBeNull()
  })

  it('retains a current tenant-tail break and complete limits in a cutoff view', async () => {
    const { container, request } = await cutoffView()
    const answer = cutoffAnswer()
    answer.chain_at_read = { ...answer.chain_at_read, breaks: 1, first_break: 'seq 41: later tail break' }
    request.mockResolvedValueOnce(ledgerResponse(answer))
    applyCutoff()
    await screen.findByText(CUTOFF_UTC)
    expect(container.querySelector('.breakage')!.textContent).toContain('seq 41')
    expect(container.querySelector('.lhead')!.textContent).toContain('41 entries')
    expect(container.querySelector('.lhead .sealchip')).toBeNull()
    for (const limit of OUTSIDE_THIS_READ) expect(screen.getByText(limit)).toBeTruthy()
    const result = await axe.run(container, { rules: { 'color-contrast': { enabled: false } } })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
    if (result.incomplete.length) console.log('PR77 axe incomplete (not passes):', result.incomplete.map((r) => r.id))
  })
})

// Ruling 147 (2026-09-30, exchange/RULINGS_2026-09-30.md): a derived operator
// screen lands marked "DRAFT, not locked" until the founder locks it. The
// cutoff form is the derived control on this drawn screen (L6), so the mark
// sits in it: once, as text an assistive technology reads. Where the form is
// absent (the first read in flight) the section-7.2 case above already holds
// that nothing at all renders.
describe('ruling 147 — the derived cutoff control carries the DRAFT mark', () => {
  it('marks the cutoff form "DRAFT, not locked", once, beside it', async () => {
    await cutoffView()
    const form = screen.getByLabelText('Recorded on or before').closest('form')!
    const marks = screen.queryAllByText('DRAFT, not locked')
    expect(marks).toHaveLength(1)
    expect(form.contains(marks[0])).toBe(true)
    expect(marks[0].closest('[aria-hidden="true"], [hidden]')).toBeNull()
  })
})

describe('Ledger accessibility — live regions, alert/status roles, and focus preservation', () => {
  it('announces audit-chain breakage with role="alert" directly (no nested assertive live region) and never on a clean chain', async () => {
    const clean = await withLedger(cleanLedger())
    await waitFor(() => expect(clean.container.querySelector('.lhead')).toBeTruthy())
    expect(screen.queryByRole('alert')).toBeNull()
    expect(clean.container.querySelector('[aria-live="assertive"]')).toBeNull()
    clean.unmount()

    vi.restoreAllMocks()
    const broken = await withLedger(brokenLedger())
    const alert = await screen.findByRole('alert')
    expect(alert).toBe(broken.container.querySelector('.breakage'))
    expect(alert.textContent).toContain('The chain does not verify.')
    expect(alert.textContent).toContain('seq 7')
    // Single assertive live region: never nest role="alert" inside another assertive live region.
    expect(alert.parentElement?.closest('[role="alert"], [aria-live="assertive"]')).toBeNull()
    expect(alert.querySelector('[role="alert"], [aria-live="assertive"]')).toBeNull()
  })

  it('announces chain breakage via role="alert" when revealed by a cutoff read and clears it on return to clean', async () => {
    const { container, request } = await cutoffView()
    expect(screen.queryByRole('alert')).toBeNull()

    const pending = deferredLedgerResponse()
    request.mockReturnValueOnce(pending.promise)
    applyCutoff()
    expect(screen.queryByRole('alert')).toBeNull()

    const answer = cutoffAnswer()
    answer.chain_at_read = { ...answer.chain_at_read, breaks: 1, first_break: 'seq 41: later tail break' }
    await act(async () => pending.resolve(ledgerResponse(answer)))

    const alert = await screen.findByRole('alert')
    expect(alert).toBe(container.querySelector('.breakage'))
    expect(alert.parentElement?.closest('[role="alert"], [aria-live="assertive"]')).toBeNull()
    expect(alert.textContent).toContain('The chain does not verify.')
    expect(alert.textContent).toContain('seq 41')

    request.mockResolvedValueOnce(ledgerResponse(cleanLedger()))
    fireEvent.click(screen.getByRole('button', { name: 'Return to current ledger' }))
    await waitFor(() => expect(container.querySelectorAll('.lentry')).toHaveLength(2))
    expect(screen.queryByRole('alert')).toBeNull()
  })

  it('announces read failure politely with constant role="status" (never role="alert") on initial refusal', async () => {
    const detail = 'no sealed record is readable for that card from this seat'
    const { container } = await withLedger({ detail }, 404)
    const status = await waitFor(() => {
      const el = container.querySelector('section.ledgrid > div.who[role="status"]')
      expect(el).toBeTruthy()
      return el!
    })
    expect(status.getAttribute('role')).toBe('status')
    expect(status.getAttribute('aria-live')).toBe('polite')
    expect(status.getAttribute('aria-atomic')).toBe('true')
    expect(status.textContent).toContain('✕ no ledger')
    expect(status.textContent).toContain(detail)
    expect(screen.queryByRole('alert')).toBeNull()
    expect(container.querySelector('.breakage')).toBeNull()

    const result = await axe.run(container, { resultTypes: ['violations'] })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })

  it('keeps a constant role="status" polite live region mounted across cutoff read failure and recovery', async () => {
    const { container, request } = await cutoffView()
    const readStatus = container.querySelector('section.ledgrid > div[role="status"][aria-live="polite"][aria-atomic="true"]')
    expect(readStatus).toBeTruthy()
    expect(readStatus!.textContent).toBe('')
    expect(readStatus!.className).toBe('')

    const pending = deferredLedgerResponse()
    request.mockReturnValueOnce(pending.promise)
    applyCutoff()
    expect(readStatus!.isConnected).toBe(true)
    expect(readStatus!.getAttribute('role')).toBe('status')
    expect(readStatus!.textContent).toBe('')
    expect(readStatus!.className).toBe('')

    await act(async () => pending.resolve(ledgerResponse({ detail: 'the requested read is unavailable' }, 404)))
    await waitFor(() => expect(readStatus!.textContent).toContain('the requested read is unavailable'))
    expect(readStatus!.isConnected).toBe(true)
    expect(readStatus!.getAttribute('role')).toBe('status')
    expect(readStatus!.className).toBe('who')
    expect(readStatus!.textContent).toContain('✕ no ledger')
    expect(screen.queryByRole('alert')).toBeNull()

    request.mockResolvedValueOnce(ledgerResponse(cleanLedger()))
    fireEvent.click(screen.getByRole('button', { name: 'Return to current ledger' }))
    await waitFor(() => expect(container.querySelectorAll('.lentry')).toHaveLength(2))
    expect(readStatus!.isConnected).toBe(true)
    expect(readStatus!.getAttribute('role')).toBe('status')
    expect(readStatus!.textContent).toBe('')
    expect(readStatus!.className).toBe('')
  })

  it('keeps a constant role="status" polite live region mounted for cutoff validation errors', async () => {
    const { container } = await cutoffView()
    const input = screen.getByLabelText('Recorded on or before')
    const form = input.closest('form')!
    const errorLive = form.querySelector('p[role="status"][aria-live="polite"][aria-atomic="true"]')
    expect(errorLive).toBeTruthy()
    expect(errorLive!.textContent).toBe('')
    expect(errorLive!.className).toBe('')
    expect(input.getAttribute('aria-describedby')!.split(' ')).not.toContain(errorLive!.id)

    applyCutoff('2026-08-12')
    expect(errorLive!.isConnected).toBe(true)
    expect(errorLive!.getAttribute('role')).toBe('status')
    expect(errorLive!.className).toBe('who')
    expect(errorLive!.textContent).toContain('Enter a full ISO date and time')
    expect(input.getAttribute('aria-describedby')!.split(' ')).toContain(errorLive!.id)

    const result = await axe.run(container, { resultTypes: ['violations'] })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])

    fireEvent.change(input, { target: { value: CUTOFF_INPUT } })
    expect(errorLive!.isConnected).toBe(true)
    expect(errorLive!.getAttribute('role')).toBe('status')
    expect(errorLive!.textContent).toBe('')
    expect(errorLive!.className).toBe('')
    expect(input.getAttribute('aria-describedby')!.split(' ')).not.toContain(errorLive!.id)
  })

  it('preserves keyboard focus across invalid submit, cutoff pending/breakage/refusal, and recovery', async () => {
    const { container, request } = await cutoffView()
    const input = screen.getByLabelText('Recorded on or before') as HTMLInputElement
    const applyBtn = screen.getByRole('button', { name: 'Apply cutoff' })
    const resetBtn = screen.getByRole('button', { name: 'Return to current ledger' })

    // Invalid cutoff submit from Apply cutoff button keeps focus on Apply cutoff
    fireEvent.change(input, { target: { value: '2026-08-12' } })
    applyBtn.focus()
    expect(document.activeElement).toBe(applyBtn)
    fireEvent.click(applyBtn)
    expect(input.getAttribute('aria-invalid')).toBe('true')
    expect(document.activeElement).toBe(applyBtn)

    // Invalid cutoff submit from input keeps focus on input
    input.focus()
    expect(document.activeElement).toBe(input)
    fireEvent.submit(input.closest('form')!)
    expect(document.activeElement).toBe(input)

    // Focus on Apply cutoff button -> pending -> broken cutoff result
    fireEvent.change(input, { target: { value: CUTOFF_INPUT } })
    applyBtn.focus()
    expect(document.activeElement).toBe(applyBtn)
    const pendingCutoff = deferredLedgerResponse()
    request.mockReturnValueOnce(pendingCutoff.promise)
    fireEvent.click(applyBtn)
    expect(document.activeElement).toBe(applyBtn)
    const brokenCutoff = cutoffAnswer()
    brokenCutoff.chain_at_read = { ...brokenCutoff.chain_at_read, breaks: 1, first_break: 'seq 41: tail break' }
    await act(async () => pendingCutoff.resolve(ledgerResponse(brokenCutoff)))
    await screen.findByRole('alert')
    expect(document.activeElement).toBe(applyBtn)

    // Focus on input -> form submit -> refused read
    input.focus()
    expect(document.activeElement).toBe(input)
    const pendingRefusal = deferredLedgerResponse()
    request.mockReturnValueOnce(pendingRefusal.promise)
    fireEvent.submit(input.closest('form')!)
    expect(document.activeElement).toBe(input)
    await act(async () => pendingRefusal.resolve(ledgerResponse({ detail: 'cutoff unavailable' }, 404)))
    await waitFor(() => expect(container.querySelector('section.ledgrid > div.who[role="status"]')).toBeTruthy())
    expect(document.activeElement).toBe(input)

    // Focus on Return to current ledger button -> pending -> clean current ledger
    resetBtn.focus()
    expect(document.activeElement).toBe(resetBtn)
    const pendingReset = deferredLedgerResponse()
    request.mockReturnValueOnce(pendingReset.promise)
    fireEvent.click(resetBtn)
    expect(document.activeElement).toBe(resetBtn)
    await act(async () => pendingReset.resolve(ledgerResponse(cleanLedger())))
    await waitFor(() => expect(container.querySelectorAll('.lentry')).toHaveLength(2))
    expect(document.activeElement).toBe(resetBtn)
  })

  it('preserves keyboard focus on Return to current ledger during initial-refusal recovery', async () => {
    const request = vi.spyOn(globalThis, 'fetch')
      .mockResolvedValueOnce(ledgerResponse({ detail: 'initial read unavailable' }, 503))
    const { container } = render(<main className="console"><Ledger cardId={CARD} seat={SEAT} /></main>)
    await waitFor(() => expect(container.querySelector('section.ledgrid > div.who[role="status"]')).toBeTruthy())

    const resetBtn = screen.getByRole('button', { name: 'Return to current ledger' })
    resetBtn.focus()
    expect(document.activeElement).toBe(resetBtn)

    const pendingRecovery = deferredLedgerResponse()
    request.mockReturnValueOnce(pendingRecovery.promise)
    fireEvent.click(resetBtn)
    expect(document.activeElement).toBe(resetBtn)

    await act(async () => pendingRecovery.resolve(ledgerResponse(cleanLedger())))
    await waitFor(() => expect(container.querySelectorAll('.lentry')).toHaveLength(2))
    expect(document.activeElement).toBe(resetBtn)
    expect(container.querySelector('section.ledgrid > div.who[role="status"]')).toBeNull()
  })
})
