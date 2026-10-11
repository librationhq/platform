// PILOT ARC A · phase 1B — the console shell, checked.
//
// **AND THIS SUITE IS NOT GATED EITHER.** `web/` sits outside every gate:
// CI runs `python evals/run_evals.py`, whose GATES are three python
// commands. `a11y.test.tsx:25-29` says so in its own words — "`npm test` is
// a command a human must remember" — and wiring it is anchor-branch work
// the founder owns (Q-15). Saying it again here is the alternative to a
// passing run of this file being quoted as a floor.
//
// (The word that stood there was a CSS named colour, and the python guard
// below caught it in prose on its first run over these files. Kept as a
// note rather than silently reworded: a guard whose first catch is a
// comment is a guard that is actually reading, and the alternative — a
// carve-out for prose — is how the one-home-of-colour rule dies.)
//
// The layer that IS gated over these files is
// `packages/spine/tests/test_console_design.py`, which rides the sharded
// python gate and scans `web/src/console/**` — including this file — for
// colour literals outside the token sheet, for a third font face, and for a
// size that is not a rung of the closed ladder. Before phase 1B it scanned
// zero files; that guard now has something to hold. (The last two only
// reached this directory when the door asked them to: they had been reading
// the token sheet alone — the one file a builder never writes in.)
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { RouterProvider, createMemoryHistory } from '@tanstack/react-router'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { ConsoleShell, FREEZE_HOLD_MS, SessionRead } from './ConsoleShell'
import { Storm } from './Storm'
import { CaseRoom } from './CaseRoom'
import type { ComponentProps } from 'react'
import { Dispatch } from './Dispatch'
import { Escalations } from './Escalations'
import { Holds } from './Holds'
import { Ledger } from './Ledger'
import { Quarantine } from './Quarantine'
import { router } from '../router'

// The masthead no longer renders a constant — it renders whatever
// `GET /api/console/session/whoami` resolves the signed session to (§11-A14
// closed). This is the operator the mock signs in as; the masthead test
// asserts THIS string, so a build that hardcoded a seat again would fail it.
const OPERATOR = {
  operator_id: '00000000-0000-4000-8000-0000000000aa',
  handle: 'dean-rivera',
  display_name: 'Dean Rivera',
  tenant_id: '00000000-0000-4000-8000-000000000001',
  seat: 'Meridian Ridge University (synthetic) · Dean Rivera',
}

function jsonResponse(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

/** Mount the PRODUCTION router at one path. Never a rebuilt copy.
 *
 * Lifted from `a11y.test.tsx:39-46` rather than exported from it: the
 * source file is not this phase's to edit, and seven lines duplicated is a
 * smaller debt than a test file importing another test file. The property
 * it protects is the same one — §IX.10 forbids a test that agrees with a
 * router it built itself. */
async function at(path: string) {
  const r = router
  r.update({ history: createMemoryHistory({ initialEntries: [path] }) })
  const view = render(<RouterProvider router={r} />)
  await waitFor(() => expect(document.querySelector('main')).toBeTruthy())
  return view
}

/** Route the TWO reads the shell makes independently: the seat (whoami) and
 *  the rail (send-posture). `session: null` => whoami answers the guard's flat
 *  401, i.e. signed out. A single canned body would conflate them — whoami
 *  would receive a posture and the masthead would render nonsense. */
function mockConsole({
  posture,
  session = OPERATOR as Record<string, unknown> | null,
}: {
  posture: unknown
  session?: Record<string, unknown> | null
}) {
  vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
    const url =
      typeof input === 'string'
        ? input
        : input instanceof URL
          ? input.href
          : input.url
    if (url.includes('/session/whoami')) {
      return Promise.resolve(
        session ? jsonResponse(session) : jsonResponse({ detail: 'no' }, 401),
      )
    }
    // the last-inch read (safety fork #2) — a SEAT-scoped read the shell now
    // makes after witnessed identity, so this suite must route it too. These tests are
    // about the shell's strips/masthead/rail, not the escalations surface
    // (`Escalations.test.tsx` owns that), so it answers the calm best-state
    // (§7.1, no one unreached) — a clean empty rather than a wrong-shape body.
    if (url.includes('/escalations')) {
      return Promise.resolve(jsonResponse({ escalations: [] }))
    }
    // the quarantine read (C5-8) — the second SEAT-scoped read the shell
    // makes after witnessed identity, routed for the same reason as the last inch:
    // these tests are about the shell's strips/masthead/rail, not that
    // surface (`Quarantine.test.tsx` owns it), so it answers the calm
    // best-state — a clean empty, never a wrong-shape body.
    if (url.includes('/quarantine')) {
      return Promise.resolve(jsonResponse({ quarantined: [] }))
    }
    if (url.includes('/console/queue')) {
      // Screen 2 · STORM (R-4): the queue read under witnessed identity, routed per
      // this suite's own rule — the calm best-state in the FULL contract
      // shape (rows AND total AND backlog), never a wrong-shape body.
      return Promise.resolve(jsonResponse({
        rows: [], total: 0, assist_banner: null,
        backlog: { waiting: 0, waiting_tripwire: 0,
                   oldest_enqueued_at: null, waiting_deferred: 0 },
      }))
    }
    // the send-posture read (the rail); login is driven directly in its own test
    return Promise.resolve(jsonResponse(consoleReadBody(url, posture)))
  })
}

async function mount(opts: {
  posture: unknown
  session?: Record<string, unknown> | null
}) {
  mockConsole(opts)
  return at('/console')
}

/** Mount `/console` SIGNED IN, with one canned posture answer. */
async function withPosture(body: unknown) {
  return mount({ posture: body })
}

/** The `Sends` row's value cell — the one the rail's law is about. */
function sendsValue() {
  const row = screen.getByText('Sends').closest('.kv')
  return row?.querySelector('.v')
}

afterEach(() => {
  vi.restoreAllMocks()
})

describe('§6 — the two permanent strips', () => {
  it('renders THE SANDBOX STRIP, which nothing rendered before', async () => {
    // DESIGN.md §6, measured before this phase: "No sandbox strip is
    // rendered anywhere in `web/src`. Its three tokens are declared and
    // proven, the word SANDBOX is the string §11-A2 was cured to keep
    // legible, and nothing puts it on a screen yet."
    const { container } = await withPosture({
      sends_open: true, thrown_by: null, reason: null,
    })
    const strip = container.querySelector('.console .sandbox')
    expect(strip).not.toBeNull()
    expect(strip!.textContent!.replace(/\s+/g, ' ').trim()).toBe(
      'SANDBOX — non-production · every person and place is fictional · '
      + 'nothing here can reach a phone',
    )
    // The marker itself is the `<b>` the sheet paints amber (§11-A2's
    // cure). A strip whose non-production word is ordinary text is the
    // defect that cure exists to prevent arriving.
    expect(strip!.querySelector('b')!.textContent).toBe('SANDBOX')
  })

  it('keeps the STANDING SAFETY LINE above the console', async () => {
    // §6 names the existing `<SafetyLine />` render as the console's own
    // safety strip, so `/console` is a child of the root that carries it.
    // A route tree change that took the line off this surface would be
    // §5.1a leg (i) lost on the gravest screen in the product — this is the
    // assertion that makes that loud.
    await withPosture({ sends_open: true, thrown_by: null, reason: null })
    // **NOT `getByRole('banner')`, AND THE REASON IS A MEASUREMENT THIS
    // SURFACE MADE.** `a11y.test.tsx:63-71` records that testing-library
    // maps EVERY `<header>` to `banner` unconditionally — it implements
    // aria-query's attribute constraints and not its "scoped to the body
    // element" one. The candidate draws the masthead as `<header
    // class="mast">` (L282) and this shell renders it INSIDE `<main>`,
    // where HTML-AAM demotes it to `generic`; a real browser therefore has
    // exactly one banner on this page and the harness sees two. Querying
    // the safety line by its own role and name is unambiguous in both.
    const line = screen.getByRole('note', { name: 'Emergency guidance' })
    expect(line.textContent).toContain('911')
    expect(line.textContent).toContain('555-0199')
    // …and it stands ABOVE the console surface, not inside it: the strip
    // belongs to the shell of the whole app, which is what makes it
    // structural for routes that do not exist yet.
    expect(line.closest('main')).toBeNull()
  })
})

describe('§6 — the masthead keeps the SESSION operator on screen (A14 closed)',
  () => {
  it('renders the wordmark and the SESSION seat — never a constant', async () => {
    // DON'T 11: "the operator's name is in the masthead." The seat is no
    // longer a fixture — it is whatever `GET /session/whoami` resolves the
    // signed session to. The asserted string is the MOCKED whoami's, so a
    // build that hardcoded a seat again (the old §11-A14 defect) fails here.
    const { container } = await withPosture({
      sends_open: true, thrown_by: null, reason: null,
    })
    await waitFor(() =>
      expect(
        container.querySelector('.console .mast .meta')!.textContent,
      ).toBe(OPERATOR.seat),
    )
    expect(container.querySelector('.console .wordmark')!.textContent).toBe(
      'LIBRATION',
    )
  })

  it('says NO OPERATOR SIGNED IN and offers sign-in when the session is '
     + 'absent', async () => {
    // The acting-plane guard's flat 401 is the ordinary signed-out state, not
    // a failure. A seat with no one at it shows no name (never a blank posing
    // as a name), and the room offers the ONE thing that is not an act.
    const { container } = await mount({
      posture: { sends_open: true, thrown_by: null, reason: null },
      session: null,
    })
    await waitFor(() =>
      expect(
        container.querySelector('.console .mast .meta')!.textContent,
      ).toBe('no operator signed in'),
    )
    expect(screen.getByRole('region', { name: 'Operator sign-in' })).toBeTruthy()
    expect(screen.getByLabelText('Operator handle')).toBeTruthy()
    expect(screen.getByLabelText('Password')).toBeTruthy()
  })

  it('shows the RETIRED password door and the crossing that replaced it',
     async () => {
    // ARC-η. When the campus has an IdP the server answers the sign-in POST
    // with 410 and a sentence naming the crossing (`session.py::
    // _PASSWORD_RETIRED`). Before this branch existed that answer fell into
    // the generic failure and this form said "Please try again" — an
    // instruction to retry a door that is closed for good.
    const detail =
      'the sandbox password retired when this campus crossed to its identity '
      + 'provider (T1, founder ruling C3-1c, 2026-08-13). Sign in at '
      + '/api/console/session/oidc/start — the seat is the same; only the '
      + 'proof of who you are moved.'
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = typeof input === 'string' ? input
        : input instanceof URL ? input.href : input.url
      if (url.includes('/session/login')) {
        return Promise.resolve(jsonResponse({ detail }, 410))
      }
      if (url.includes('/session/whoami')) {
        return Promise.resolve(jsonResponse({ detail: 'no' }, 401))
      }
      if (url.includes('/escalations')) {
        return Promise.resolve(jsonResponse({ escalations: [] }))
      }
      if (url.includes('/quarantine')) {
        return Promise.resolve(jsonResponse({ quarantined: [] }))
      }
      if (url.includes('/console/queue')) {
        // Screen 2 · STORM (R-4): the queue read under witnessed identity, routed per
        // this suite's own rule — the calm best-state in the FULL contract
        // shape (rows AND total AND backlog), never a wrong-shape body.
        return Promise.resolve(jsonResponse({
          rows: [], total: 0, assist_banner: null,
          backlog: { waiting: 0, waiting_tripwire: 0,
                     oldest_enqueued_at: null, waiting_deferred: 0 },
        }))
      }
      return Promise.resolve(
        jsonResponse({ sends_open: true, thrown_by: null, reason: null }),
      )
    })
    const { container } = await at('/console')
    await waitFor(() =>
      expect(screen.getByLabelText('Operator handle')).toBeTruthy())
    fireEvent.change(screen.getByLabelText('Operator handle'),
                     { target: { value: 'dean-rivera' } })
    fireEvent.change(screen.getByLabelText('Password'),
                     { target: { value: 'meridian-sandbox' } })
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
    // THE SERVER'S OWN SENTENCE, verbatim — it carries the ruling and the path.
    await waitFor(() =>
      expect(container.querySelector('.signin .refused')!.textContent)
        .toBe(detail))
    // and a way through: the link, pointing at the crossing's own route.
    const link = screen.getByRole('link',
                                  { name: 'Sign in with your campus account' })
    expect(link.getAttribute('href')).toBe('/api/console/session/oidc/start')
    // the retired door is GONE, not merely refused — no field invites a
    // password the server will never look at again.
    expect(screen.queryByLabelText('Password')).toBeNull()
  })

  it('admits it could not read the seat rather than showing a name', async () => {
    // The seat read can fail like any other (DON'T 6). The masthead must not
    // invent a name on our uncertainty; it says so, and shows no sign-in form
    // (a failed read is not a signed-out state).
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      new Response('nope', { status: 500 }),
    )
    const { container } = await at('/console')
    await waitFor(() =>
      expect(
        container.querySelector('.console .mast .meta')!.textContent,
      ).toBe('the seat could not be read'),
    )
    expect(screen.queryByRole('region', { name: 'Operator sign-in' })).toBeNull()
    for (const selector of ['.storm', '.caseroom', '.rail']) {
      expect(container.querySelector(selector)).toBeNull()
    }
    const calls = vi.mocked(fetch).mock.calls.map(([input, init]) => ({ url: String(input), init }))
    expect(protectedCalls(calls)).toEqual([])
    expect(automaticActs(calls)).toEqual([])
  })
})

describe("§5.5 — the rail's `This seat` reads the send posture live", () => {
  it('has no rail or protected request while identity is unresolved', async () => {
    const identity = deferredRead()
    const calls: Call[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      calls.push({ url, init })
      return url.endsWith('/session/whoami') ? identity.promise
        : Promise.resolve(jsonResponse(consoleReadBody(url)))
    })
    const view = await at('/console')
    try {
      expect(view.container.querySelector('.mast')).toBeTruthy()
      expect(view.container.querySelector('.rail')).toBeNull()
      expect(screen.queryByText('This seat')).toBeNull()
      expect(protectedCalls(calls)).toEqual([])
      expect(document.querySelector('[role="progressbar"]')).toBeNull()
      expect(automaticActs(calls)).toEqual([])
    } finally {
      view.unmount()
      await act(async () => identity.resolve(jsonResponse({}, 401)))
    }
  })

  it('materializes posture only after a witnessed identity and completed read', async () => {
    const posture = deferredRead()
    const calls: Call[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      calls.push({ url, init })
      if (url.endsWith('/session/whoami')) return Promise.resolve(jsonResponse(OPERATOR))
      if (url.endsWith('/send-posture')) return posture.promise
      return Promise.resolve(jsonResponse(consoleReadBody(url)))
    })
    const view = await at('/console')
    try {
      await waitFor(() => expect(screen.getByText(OPERATOR.seat)).toBeTruthy())
      expect(screen.getByText('This seat')).toBeTruthy()
      expect(screen.queryByText('Sends')).toBeNull()
      expect(screen.queryByText('open')).toBeNull()
      expect(screen.queryByText('frozen')).toBeNull()
      expect(document.querySelector('[role="progressbar"]')).toBeNull()
      expect(automaticActs(calls)).toEqual([])
      await act(async () => posture.resolve(jsonResponse(OPEN_POSTURE)))
      await waitFor(() => expect(sendsValue()!.textContent).toBe('open'))
    } finally {
      view.unmount()
      await act(async () => posture.resolve(jsonResponse(OPEN_POSTURE)))
    }
  })

  it('renders the OPEN state in the seal register', async () => {
    // L350 / L139: `Sends: open` takes `--seal-text`, and §5.5's law is
    // that the register is earned by the value being the GOOD state — never
    // by the row existing.
    await withPosture({ sends_open: true, thrown_by: null, reason: null })
    const v = await waitFor(() => {
      const el = sendsValue()
      expect(el).toBeTruthy()
      return el!
    })
    expect(v.textContent).toBe('open')
    expect(v.className).toContain('seal')
    expect(v.className).not.toContain('warn')
  })

  it('renders a FROZEN switch with the named human and the reason',
     async () => {
    // §7.3 / DON'T 5: no state on this rail is ever bare. The posture
    // carries the attribution out of the INSERT-only episode log
    // (migration 0083) precisely so the surface can name it.
    await withPosture({
      sends_open: false,
      thrown_by: 'seat-safety-director',
      reason: 'gas leak at Halvorsen Hall — sends held pending evacuation',
    })
    const v = await waitFor(() => {
      const el = sendsValue()
      expect(el).toBeTruthy()
      return el!
    })
    expect(v.textContent).toBe('frozen')
    // Attention earned by state (§4, voice 2) — never the alarm register,
    // which is truth-of-breakage only (DON'T 2). A frozen switch is the
    // system behaving.
    expect(v.className).toContain('warn')
    expect(v.className).not.toContain('seal')
    expect(screen.getByText('seat-safety-director')).toBeTruthy()
    expect(screen.getByText(/gas leak at Halvorsen Hall/)).toBeTruthy()
  })

  it('says NO EPISODE RECORDED rather than naming nobody', async () => {
    // `posture.py`'s own instruction to this surface: "the surface must
    // render it as `frozen · no episode recorded` — never `frozen by —`: an
    // unattributed freeze is a fact about our record, not a nameless
    // human." The branch survives for a database restored below 0083.
    await withPosture({ sends_open: false, thrown_by: null, reason: null })
    const v = await waitFor(() => {
      const el = sendsValue()
      expect(el).toBeTruthy()
      return el!
    })
    expect(v.textContent).toBe('frozen · no episode recorded')
    expect(screen.queryByText('Thrown by')).toBeNull()
    expect(document.body.textContent).not.toContain('frozen by')
  })

  it('admits it could not read rather than claiming a state', async () => {
    // The failure that must never be silent (DON'T 6) and must never soften
    // into `open` (DON'T 4). A rail that reports sends are permitted
    // because its own read failed is the exact disagreement
    // `posture.py` was written to refuse.
    vi.spyOn(globalThis, 'fetch')
      .mockImplementation(input => {
        const url = String(input)
        if (url.endsWith('/session/whoami')) return Promise.resolve(jsonResponse(OPERATOR))
        if (url.endsWith('/send-posture')) return Promise.resolve(new Response('nope', { status: 500 }))
        return Promise.resolve(jsonResponse(consoleReadBody(url)))
      })
    await at('/console')
    await waitFor(() => expect(screen.getByText(OPERATOR.seat)).toBeTruthy())
    const v = await waitFor(() => {
      const el = sendsValue()
      expect(el).toBeTruthy()
      return el!
    })
    expect(v.textContent).toBe('could not read')
    expect(v.className).toContain('warn')
    expect(document.body.textContent).not.toContain('open')
    const calls = vi.mocked(fetch).mock.calls.map(([input, init]) => ({ url: String(input), init }))
    expect(automaticActs(calls)).toEqual([])
  })

  it('admits it could not read when a 200 PARSES TO A FALSY BODY',
     async () => {
    // **THIS TEST AND ITS PROSE NAMED THE WRONG MECHANISM (F6), AND THE
    // WRONG ONE WAS ALREADY SAFE.** Both said "a 200 carrying NO PAYLOAD".
    // A truly empty 200 never reaches the branch under test: `r.json()`
    // REJECTS on zero bytes and the `.catch` in `ConsoleShell.tsx` admits it
    // — the guard would have been provably redundant, which is exactly the
    // reasoning by which a later hand deletes a guard that is not.
    //
    // What the guard actually catches is a body that PARSES and is falsy —
    // `null`, `0`, `false`, `""` — and that is what this test has always
    // sent (`JSON.stringify(null)` is the four bytes `null`, not an empty
    // body). `response_model=SendPosture` cannot answer one, but a proxy, a
    // cache, or any 200 that did not come from the API can, and `r.ok` is
    // true for all of them. Both branches of this card are gated on
    // truthiness: with neither the posture nor the failure flag set, the
    // card would sit showing its heading and NOTHING ELSE, permanently,
    // with no admission that the read did not answer. §7.1's "nothing to
    // show is nothing shown" is about having nothing to SAY; this is
    // something to say, and saying it silently is DON'T 6. A blank that will
    // never fill is indistinguishable from a read still in flight — the one
    // state on this rail allowed to look like that is the one that IS still
    // in flight.
    await withPosture(null)
    const v = await waitFor(() => {
      const el = sendsValue()
      expect(el).toBeTruthy()
      return el!
    })
    expect(v.textContent).toBe('could not read')
    expect(v.className).toContain('warn')
  })

  it('REFUSES the four rows that have no read behind them', async () => {
    // **THE RAIL'S STRICTER RULE, PUT IN A MACHINE'S HANDS.** §5.5 draws
    // five rows — `Keeper`, `Sends`, `Model breaker`, `AI spend`, `Chain`
    // (L349–353; the cite here read L348–352 and was wrong by one at both
    // ends — L348 is the `.railcard` div and L353 is `Chain`. Re-measured
    // against the candidate, and the commit message that repeated it cannot
    // be edited, so the correction lives at the claim) — and exactly one of
    // them has a read today. A rail row is
    // a READOUT OF MACHINE STATE, so a row filled from the candidate's
    // fixture is a claim nobody checked: `Chain: verified 19:42` rendered
    // here is **the console asserting that its own record is intact**, on
    // the one surface whose entire job is that the record can be doubted.
    // That is categorically worse than a fictional seat label on a page
    // whose first line declares itself fictional — which is why the
    // masthead takes the fixture and this card refuses one (§7.1: nothing
    // to show is nothing shown; never filler).
    //
    // **AND UNTIL NOW THE RULE WAS A COMMENT.** It was written in
    // `ConsoleShell.tsx` beside the empty space where the four rows are
    // not — and pasting the candidate's own four rows back in left every
    // witness in this file green. A rule no machine holds is a rule that
    // survives exactly as long as the next person who reads the comment.
    // These four assertions are what make that paste RED, and they were
    // mutation-verified against precisely it.
    await withPosture({ sends_open: true, thrown_by: null, reason: null })
    await waitFor(() => expect(sendsValue()).toBeTruthy())
    expect(screen.queryByText('Chain')).toBeNull()
    expect(screen.queryByText('Keeper')).toBeNull()
    expect(screen.queryByText('Model breaker')).toBeNull()
    expect(screen.queryByText('AI spend')).toBeNull()
  })

  // §11-A38 — THE HONEST MIDDLE, ruled C3-4 (THE THIRD COUNCIL 2026-08-13).
  // The one row on this card §5.5 never drew, and the reason it is lawful
  // where the four above are not: it has a real read behind it
  // (`spine.tenants.last_beat_at`, 0098, stamped by the worker's own beat)
  // and it takes NO verdict. These two witnesses are what keep it that way.
  it('renders the LAST BEAT as an elapsed AGE, never a wall clock',
     async () => {
    // The F4 law, taken as the class it is (safety fork #2, and the freeze's
    // own `Since` row): a worker that stopped three days ago must not read
    // as a clock time from this morning — that is the reading that makes a
    // dead machine look like a machine that just ran.
    await withPosture({
      sends_open: true, thrown_by: null, reason: null,
      last_beat_at: new Date(Date.now() - 4 * 60 * 1000).toISOString(),
    })
    const row = await waitFor(() => {
      const el = screen.getByText('Last beat').closest('.kv')
      expect(el).toBeTruthy()
      return el!
    })
    const v = row.querySelector('.v')!
    expect(v.textContent).toBe('4m ago')
    // NO VERDICT AND NO REGISTER (§8.4: honest visibility, never a pretended
    // NOC). A value that took the seal register for "recent" would be this
    // build inventing the number of seconds a campus may go unbeaten.
    // (The word this line first used was a CSS named colour, and the python
    // design guard caught it in prose — the same catch its own header
    // records. Kept as a note: a guard whose catch is a comment is a guard
    // that is actually reading.)
    expect(v.className).not.toContain('seal')
    expect(v.className).not.toContain('warn')
  })

  it('says NO HEARTBEAT RECORDED when there is none — never amber, never '
     + 'blank', async () => {
    // At T0 no worker is deployed anywhere, so this is the ORDINARY answer
    // and not a breakage: §4 / DON'T 2 reserve attention for a state that is
    // actually bad, and DON'T 6 forbids the silent nothing that a blank cell
    // or an em-dash would be.
    await withPosture({
      sends_open: true, thrown_by: null, reason: null, last_beat_at: null,
    })
    const row = await waitFor(() => {
      const el = screen.getByText('Last beat').closest('.kv')
      expect(el).toBeTruthy()
      return el!
    })
    const v = row.querySelector('.v')!
    expect(v.textContent).toBe('no heartbeat recorded')
    expect(v.className).not.toContain('warn')
    expect(v.className).not.toContain('seal')
    // …and the row is THERE at all, which is the half a conditional render
    // would quietly lose: a campus with no heartbeat is exactly the campus
    // this row exists for.
    expect(screen.getByText('Last beat')).toBeTruthy()
  })
})

describe('axe — the necessary layer, never the sufficient one', () => {
  it('finds no violation on /console, and REPORTS what it could not judge',
     async () => {
    const { container } = await withPosture({
      sends_open: false,
      thrown_by: 'seat-safety-director',
      reason: 'a reason the schema refused to let be empty',
    })
    await waitFor(() => expect(sendsValue()).toBeTruthy())
    const result = await axe.run(container, {
      resultTypes: ['violations', 'incomplete'],
    })
    // INCOMPLETE IS NOT A PASS, and on THIS surface the gap is the point:
    // under jsdom `colour-contrast` cannot be measured at all
    // (`a11y.test.tsx:141-144`). Every contrast claim the console makes is
    // held one layer down, by
    // `packages/spine/tests/test_console_design.py` — which is why that
    // witness exists in python rather than here.
    if (result.incomplete.length) {
      console.log(`axe /console: ${result.incomplete.length} rule(s) `
        + `INCOMPLETE (not passes): `
        + result.incomplete.map((r) => r.id).join(', '))
    }
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })
})

// ============================================================================
// R2 · THE FREEZE SWITCH — the gravest control in the product, on the rail.
//
// Founder ruling R2 (2026-08-12): *"A7 BLESSED — §5.8's READING IS THE
// DRAWING."* These witnesses hold the ceremony §5.8 draws and the two
// properties the python gate cannot see from here: that the surface offers
// only the direction the schema will accept, and that the clock which THROWS
// is the drawn 3000ms rather than the 900ms belonging to a different act.
// ============================================================================
const OPEN_POSTURE = {
  sends_open: true, frozen_for_campus: false,
  thrown_by: null, reason: null, at: null,
}
const FROZEN_POSTURE = {
  sends_open: false, frozen_for_campus: true,
  thrown_by: 'dean-rivera',
  reason: 'the west quad is flooding',
  at: new Date(Date.now() - 3 * 3600 * 1000).toISOString(),
}

/** **THE PLATFORM SWITCH IS THROWN AND THIS CAMPUS'S IS NOT** — the posture
 *  `ConsoleShell.tsx:229-233`'s own comment describes and nothing witnessed.
 *  `sends_open` folds BOTH switches, so it reads `false` here while the one
 *  switch this seat owns is still open. The rail says frozen; the act this
 *  operator can take is a THROW. */
const PLATFORM_FROZEN_POSTURE = {
  sends_open: false, frozen_for_campus: false,
  thrown_by: 'platform-ops',
  reason: 'a platform-wide send pause',
  at: new Date(Date.now() - 20 * 60 * 1000).toISOString(),
}

type Call = { url: string; init?: RequestInit }

const protectedCalls = (calls: Call[]) => calls.filter(({ url }) =>
  /\/api\/console\//.test(url) && !/\/session\//.test(url))
const automaticActs = (calls: Call[]) => calls.filter(({ url, init }) =>
  init?.method && init.method !== 'GET' && !url.endsWith('/session/login'))



/** Mount `/console` with a posture, RECORDING every call, and answer the
 *  freeze POST with `answer`. The default answer is the frozen posture — the
 *  route really does return `read_send_posture`, so the mock returning a
 *  posture is the wire's own shape and not a convenience. */
async function withFreeze({
  posture = OPEN_POSTURE as Record<string, unknown>,
  session = OPERATOR as Record<string, unknown> | null,
  answer = [FROZEN_POSTURE, 200] as [unknown, number],
} = {}) {
  const calls: Call[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
    const url =
      typeof input === 'string'
        ? input
        : input instanceof URL
          ? input.href
          : input.url
    calls.push({ url, init })
    if (url.includes('/session/whoami')) {
      return Promise.resolve(
        session ? jsonResponse(session) : jsonResponse({ detail: 'no' }, 401),
      )
    }
    if (url.includes('/escalations')) {
      return Promise.resolve(jsonResponse({ escalations: [] }))
    }
    if (url.includes('/quarantine')) {
      return Promise.resolve(jsonResponse({ quarantined: [] }))
    }
    if (url.includes('/console/queue')) {
      // Screen 2 · STORM (R-4): the queue read under witnessed identity, routed per
      // this suite's own rule — the calm best-state in the FULL contract
      // shape (rows AND total AND backlog), never a wrong-shape body.
      return Promise.resolve(jsonResponse({
        rows: [], total: 0, assist_banner: null,
        backlog: { waiting: 0, waiting_tripwire: 0,
                   oldest_enqueued_at: null, waiting_deferred: 0 },
      }))
    }
    if (url.includes('/send-posture/freeze')) {
      return Promise.resolve(jsonResponse(answer[0], answer[1]))
    }
    return Promise.resolve(jsonResponse(posture))
  })
  const view = await at('/console')
  if (session) {
    await waitFor(() => expect(screen.getByText(OPERATOR.seat)).toBeTruthy())
    await waitFor(() => expect(view.container.querySelector('.freezebox')).toBeTruthy())
  } else {
    await waitFor(() => expect(screen.getByRole('region', { name: 'Operator sign-in' })).toBeTruthy())
    expect(view.container.querySelector('.mast .meta')!.textContent).toBe('no operator signed in')
  }
  return { ...view, calls }
}

const throws = (calls: Call[]) =>
  calls.filter((c) => c.url.includes('/send-posture/freeze'))

/** Lift the cover — the deliberate second step §5.8 puts before the act. */
function uncover(container: HTMLElement) {
  fireEvent.click(container.querySelector('.freezecover')!)
  return container.querySelector('.signhold') as HTMLButtonElement
}

describe('§5.8 — the freeze switch, built from the drawing', () => {
  it('keeps the ACT BEHIND A COVER — nothing to hold until it is lifted',
     async () => {
    // §5.8's motion (L504-507) begins with a cover, and a cover that is not a
    // real barrier is decoration. The throw face does not EXIST until it is
    // lifted, so there is no button under the pointer to press by accident.
    const { container } = await withFreeze()
    expect(container.querySelector('.signhold')).toBeNull()
    expect(container.querySelector('.reasonin')).toBeNull()
    expect(uncover(container)).toBeTruthy()
  })

  it('states the CONSEQUENCE in his own words, and keeps it on screen',
     async () => {
    // §5.8: the cover is "a `.card` face carrying the consequence in the
    // weight-note's voice — *'Every send stops. The ones already held stop
    // too.'*" It STAYS after the cover lifts, because §5.2 puts the
    // consequence beside the button and a sentence that vanished at the
    // moment of the act would state the weight everywhere except where it is
    // felt.
    const { container } = await withFreeze()
    const said = () => container.querySelector('.freezebox .wnote')!.textContent
    expect(said()).toContain('Every send stops. The ones already held stop too')
    uncover(container)
    expect(said()).toContain('Every send stops. The ones already held stop too')
  })

  it('refuses to arm without a typed reason', async () => {
    const { container } = await withFreeze()
    const btn = uncover(container)
    expect(btn.disabled).toBe(true)
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'a burst main in Cadwell Commons' } })
    expect((container.querySelector('.signhold') as HTMLButtonElement).disabled)
      .toBe(false)
  })

  it('commits NOTHING on an early release', async () => {
    const { container, calls } = await withFreeze()
    const btn = uncover(container)
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'too quick' } })
    fireEvent.pointerDown(btn)
    expect(btn.className).toContain('holding')
    fireEvent.pointerUp(btn)
    await new Promise((r) => setTimeout(r, FREEZE_HOLD_MS + 200))
    expect(throws(calls)).toHaveLength(0)
  }, 20000)

  it('a full hold POSTS a reason and NOTHING that names a thrower',
     async () => {
    const { container, calls } = await withFreeze()
    const btn = uncover(container)
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'a burst main in Cadwell Commons' } })
    fireEvent.pointerDown(btn)
    const post = await waitFor(() => {
      const c = throws(calls)[0]
      expect(c).toBeTruthy()
      return c!
    }, { timeout: FREEZE_HOLD_MS * 3 })
    expect(post.url).toContain('/api/console/send-posture/freeze')
    expect(post.url).not.toContain('/lift')
    expect(post.init!.method).toBe('POST')
    const body = JSON.parse(String(post.init!.body))
    expect(body).toEqual({ reason: 'a burst main in Cadwell Commons' })
    // THE LOAD-BEARING NEGATIVE: no actor rides the body. The name is the
    // session's, and the server FORBIDS a body that carries one — on the
    // gravest control in the product, a name the page could send is a name
    // anyone could send.
    expect(JSON.stringify(body)).not.toContain(OPERATOR.handle)
  }, 20000)

  it('never throws on Enter — pointer-hold or Space-hold only', async () => {
    // §7.5's keyboard law, and it matters most here: stopping every send on a
    // campus must not land on a keypress that happens to be where focus was.
    const { container, calls } = await withFreeze()
    const btn = uncover(container)
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'a reason' } })
    fireEvent.keyDown(btn, { key: 'Enter' })
    await new Promise((r) => setTimeout(r, FREEZE_HOLD_MS + 200))
    expect(throws(calls)).toHaveLength(0)
    expect(btn.className).not.toContain('holding')
  }, 20000)

  it('spends the DRAWN 3000ms and marks itself for reduced motion',
     async () => {
    // §7.5's Freeze row: "throw face holds **3000ms**". It is NOT the 900ms
    // sign-hold — two acts, two deliberation times — and it survives
    // `prefers-reduced-motion` intact via `data-safety-motion` (§11-A10).
    // `test_console_design.py` binds this constant to `--dur-freeze-throw`;
    // this holds the SURFACE that spends it.
    expect(FREEZE_HOLD_MS).toBe(3000)
    const { container } = await withFreeze()
    uncover(container)
    const ring = container.querySelector('.freezering')!
    expect(ring.hasAttribute('data-safety-motion')).toBe(true)
    expect(ring.className).toContain('holdring')
  })

  it('names the human the SERVER will record, on the button itself',
     async () => {
    // §5.8's drawn `.fill small`: "signs <name> · reason required · recorded
    // as an episode". DON'T 11 — no act without a name on it.
    const { container } = await withFreeze()
    const btn = uncover(container)
    expect(btn.querySelector('small')!.textContent!.replace(/\s+/g, ' '))
      .toBe(`signs ${OPERATOR.display_name} · reason required · recorded as `
        + 'an episode')
  })

  it('offers NO ACT AT ALL when nobody is at the seat', async () => {
    // DON'T 11 / §5.9 — "asking is free; acting signs your name". A calm
    // sentence, never a disabled button teasing the gravest control.
    // 2026-10-11, QG-1r: since ruling 213 no calm sentence renders here
    // either. A signed-out seat gets the sign-in card alone: no rail, no
    // freeze box, no protected request and no act, which is what this
    // test asserts.
    const { container, calls } = await withFreeze({ session: null })
    expect(screen.getByRole('region', { name: 'Operator sign-in' })).toBeTruthy()
    expect(container.querySelector('.rail')).toBeNull()
    expect(container.querySelector('.freezebox')).toBeNull()
    expect(container.querySelector('.freezebox .unsigned')).toBeNull()
    expect(protectedCalls(calls)).toEqual([])
    expect(throws(calls)).toEqual([])
    expect(automaticActs(calls)).toEqual([])
    expect(container.querySelector('.freezecover')).toBeNull()
    expect(container.querySelector('.signhold')).toBeNull()
  })
})

describe('§5.8 — the direction is the SWITCH\'s, never a toggle', () => {
  it('offers only the LIFT on a frozen campus, and NOT in the alarm register',
     async () => {
    // §5.8's own law: "the surface must not offer a path that the schema will
    // refuse". 0083 refuses a write that moves nothing, so a frozen campus is
    // offered the lift alone. And the lift is ORDINARY INK: §2.3 lets a
    // register speak only when its state is true, and lifting a freeze is a
    // return to normal, not a breakage (§11-A32 — his eye).
    const { container, calls } = await withFreeze({
      posture: FROZEN_POSTURE,
      answer: [OPEN_POSTURE, 200],
    })
    const btn = uncover(container)
    expect(btn.textContent).toContain('Hold to let sends resume')
    expect(btn.className).not.toContain('freezethrow')
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'the main is capped' } })
    fireEvent.pointerDown(btn)
    const post = await waitFor(() => {
      const c = throws(calls)[0]
      expect(c).toBeTruthy()
      return c!
    }, { timeout: FREEZE_HOLD_MS * 3 })
    expect(post.url).toContain('/send-posture/freeze/lift')
    expect(JSON.parse(String(post.init!.body)))
      .toEqual({ reason: 'the main is capped' })
  }, 20000)

  it('offers the THROW under a PLATFORM freeze this seat does not own',
     async () => {
    // **THE DIRECTION IS `frozen_for_campus`, NEVER `sends_open`** — the
    // 2026-08-21 re-door's F2: swapping `ConsoleShell.tsx:319` to
    // `!posture.sends_open` passed 27/27, and every witness above kept
    // passing because both fixtures moved the two flags together.
    // Under a PLATFORM freeze they come apart: `sends_open` folds in a switch
    // this seat cannot move, so a face reading it would offer this operator
    // only "let sends resume" — a lift of a switch they do not own, answered
    // 409 "nothing to lift" — while the campus stop they DO own is
    // unreachable. That is the gravest control in the product, missing, in a
    // platform incident, which is exactly when a campus most needs its own.
    const { container, calls } = await withFreeze({
      posture: PLATFORM_FROZEN_POSTURE,
      answer: [{ ...PLATFORM_FROZEN_POSTURE, frozen_for_campus: true,
                 thrown_by: OPERATOR.handle,
                 reason: 'the west stair is impassable' }, 200],
    })
    // the rail tells the truth about the FENCE (both switches folded)…
    await waitFor(() => expect(sendsValue()!.textContent).toBe('frozen'))
    // …and the switch offers the act this seat can actually take.
    const btn = uncover(container)
    expect(btn.textContent).toContain('Hold to stop every send')
    expect(btn.textContent).not.toContain('Hold to let sends resume')
    expect(btn.className).toContain('freezethrow')
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'the west stair is impassable' } })
    fireEvent.pointerDown(btn)
    const post = await waitFor(() => {
      const c = throws(calls)[0]
      expect(c).toBeTruthy()
      return c!
    }, { timeout: FREEZE_HOLD_MS * 3 })
    expect(post.url).toContain('/api/console/send-posture/freeze')
    expect(post.url).not.toContain('/lift')
  }, 20000)

  it('wears the ALARM REGISTER on the throw and only there', async () => {
    // §5.8: the throw face is "the one `.fill` rendered in the alarm
    // register", and its ring is "the only place alarm ever animates".
    const { container } = await withFreeze()
    const btn = uncover(container)
    expect(btn.className).toContain('freezethrow')
    expect(btn.textContent).toContain('Hold to stop every send')
  })

  it('flips the STANDING STRIP from the act\'s own answer', async () => {
    // R2's blessed sentence, end to end: *"the standing strip flips FROZEN
    // with owner/reason/time"*. The route returns `read_send_posture`, so the
    // row above updates from the SERVER's reading of the switch and never
    // from an assumption this page made about what its own POST must have
    // done.
    const { container } = await withFreeze()
    await waitFor(() => expect(sendsValue()!.textContent).toBe('open'))
    const btn = uncover(container)
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'a burst main' } })
    fireEvent.pointerDown(btn)
    await waitFor(() => expect(sendsValue()!.textContent).toBe('frozen'),
                  { timeout: FREEZE_HOLD_MS * 3 })
    // owner · reason · time — the three the founder named, each on its own row
    // and each gated on its own value (DON'T 6: never a key with a blank).
    expect(screen.getByText('Thrown by')).toBeTruthy()
    expect(container.textContent).toContain('dean-rivera')
    expect(screen.getByText('Reason')).toBeTruthy()
    expect(container.textContent).toContain('the west quad is flooding')
    expect(screen.getByText('Since')).toBeTruthy()
    expect(container.textContent).toContain('3h ago')
    // the cover is BACK DOWN over the act it just took — the next act starts
    // from the same deliberate first step.
    expect(container.querySelector('.signhold')).toBeNull()
  }, 20000)

  it('shows the server\'s refusal quietly and leaves the switch WHERE IT WAS',
     async () => {
    // The 409 that names the colleague who already stopped the campus is the
    // most useful sentence this surface can carry, so it is shown VERBATIM
    // (§7.3: mark + reason) in amber ATTENTION — never alarm (DON'T 2/7),
    // because a refused throw is the machine working, not breaking.
    const detail = "this campus's sends are ALREADY frozen — 'ops-lead' "
      + 'stopped them at 2026-08-13T09:00:00+00:00'
    const { container, calls } = await withFreeze({ answer: [{ detail }, 409] })
    const btn = uncover(container)
    fireEvent.change(container.querySelector('.reasonin')!,
                     { target: { value: 'I also think we should stop' } })
    fireEvent.pointerDown(btn)
    await waitFor(() =>
      expect(container.querySelector('.freezebox .refused')).toBeTruthy(),
                  { timeout: FREEZE_HOLD_MS * 3 })
    expect(container.querySelector('.freezebox .refused')!.textContent)
      .toContain('ALREADY frozen')
    expect(container.querySelector('.breakage')).toBeNull()
    // THE SWITCH DID NOT MOVE ON SCREEN EITHER — a refused throw must leave
    // the rail reading exactly what it read before.
    expect(sendsValue()!.textContent).toBe('open')
    expect(throws(calls)).toHaveLength(1)
  }, 20000)
})

describe('axe — the freeze switch', () => {
  it('finds no violation on the throw face', async () => {
    const { container } = await withFreeze()
    uncover(container)
    const result = await axe.run(container, { resultTypes: ['violations'] })
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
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
  it.each(refusalLegs('the switch was refused (422)'))(
    'the freeze switch: %s', async (_leg, body, status, shown) => {
      const { container } = await withFreeze({ answer: [body, status] })
      const btn = uncover(container)
      fireEvent.change(container.querySelector('.reasonin')!,
                       { target: { value: 'a reason' } })
      fireEvent.pointerDown(btn)
      await waitFor(() =>
        expect(container.querySelector('.freezebox .refused')).toBeTruthy(),
                    { timeout: FREEZE_HOLD_MS * 3 })
      const said = container.querySelector('.freezebox .refused')!.textContent
      expect(said).toContain(shown)
      expect(said).not.toContain('[object Object]')
    }, 20000)
})


// PR-34 · 2026-09-28. Actual router and ordinary sign-in, no action controls.
const READ_CARD = '11111111-2222-4333-8444-555555555555'
const siblingReads = [
  ['escalations', 'the last inch could not be read from this seat', 'No one is unreached'],
  ['quarantine', 'what the machine destroyed could not be read from this seat', 'The machine has destroyed nothing'],
  ['dispatch', 'the dispatch lane could not be read', 'Nothing waits on this lane'],
  ['holds', 'what holds this card open could not be read', 'Nothing holds this card open'],
  ['ledger', '✕ no ledger', 'Nothing is sealed under this card yet.'],
] as const

function siblingBody(name: string) {
  if (name === 'escalations') return { escalations: [] }
  if (name === 'quarantine') return { quarantined: [] }
  if (name === 'dispatch') return { pages: [], assignments: [] }
  if (name === 'holds') return { card_id: READ_CARD, overlay: 'none',
    live_overlays: [], unserved: [], in_flight: [], open_tasks: [],
    correction_holds: [], rest_holds: [] }
  return { card_id: READ_CARD, entries: [], chain: { entries: 0, breaks: 0,
    first_break: null, at: '2026-09-28T00:00:00Z', checked: ['canonical', 'chain'],
    unchecked: ['merkle', 'timestamp', 'coverage'] } }
}

function consoleReadBody(url: string, posture: unknown = OPEN_POSTURE) {
  if (url.endsWith('/queue')) return { rows: [], total: 0, assist_banner: null,
    backlog: { waiting: 0, waiting_tripwire: 0, oldest_enqueued_at: null, waiting_deferred: 0 } }
  if (url.endsWith('/notices')) return { card_id: READ_CARD, notices: [] }
  if (url.endsWith('/send-posture')) return posture
  const sibling = siblingReads.find(([leaf]) => url.endsWith('/' + leaf))
  if (sibling) return siblingBody(sibling[0])
  return {}
}

describe('PR-34 existing gated reads follow ordinary sign-in', () => {
  afterEach(() => window.history.replaceState({}, '', '/'))
  it.each(siblingReads)('%s refreshes after the actual form resolves a seat', async (name, refused, current) => {
    let signedIn = false
    const calls: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      calls.push(url)
      if (url.endsWith('/session/login')) {
        signedIn = true
        return Promise.resolve(jsonResponse({}))
      }
      if (url.endsWith('/session/whoami')) return Promise.resolve(signedIn
        ? jsonResponse(OPERATOR) : jsonResponse({}, 401))
      const sibling = siblingReads.find(([leaf]) => url.endsWith('/' + leaf))
      if (sibling) return Promise.resolve(signedIn
        ? jsonResponse(siblingBody(sibling[0])) : jsonResponse({}, 401))
      if (url.endsWith('/late-disposition')) return Promise.resolve(jsonResponse({}, 404))
      return Promise.resolve(jsonResponse(consoleReadBody(url)))
    })
    window.history.replaceState({}, '', `/console?card=${READ_CARD}`)
    const view = await at('/console')
    await waitFor(() => expect(screen.getByRole('region', { name: 'Operator sign-in' })).toBeTruthy())
    expect(screen.queryByText(refused)).toBeNull()
    const before = calls.filter(url => url.endsWith('/' + name)).length
    expect(before).toBe(0)
    expect(protectedCalls(calls.map(url => ({ url })))).toEqual([])
    for (const selector of ['.storm', '.caseroom', '.rail']) {
      expect(view.container.querySelector(selector)).toBeNull()
    }
    fireEvent.change(screen.getByLabelText('Operator handle'), { target: { value: OPERATOR.handle } })
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'fictional-test-password' } })
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }))
    await waitFor(() => expect(screen.getByText(OPERATOR.seat)).toBeTruthy())
    await waitFor(() => expect(calls.filter(url => url.endsWith('/' + name)).length).toBeGreaterThan(before))
    await waitFor(() => expect(view.container.textContent).toContain(current))
    expect(screen.queryByText(refused)).toBeNull()
    for (const leaf of ['queue', 'notices', 'send-posture']) {
      expect(calls.some(url => url.endsWith('/' + leaf))).toBe(true)
    }
    expect(['.storm', '.caseroom', '.rail'].every(selector => view.container.querySelector(selector))).toBe(true)
    expect(calls.filter(url => url.includes('/freeze') || url.includes('/stamp'))).toEqual([])
  })
})


type ReadSeat = ComponentProps<typeof SessionRead>['session']
const READ_SEAT: ReadSeat = { at: 'in', who: OPERATOR }
function siblingView(name: string, session: ReadSeat, cardId = READ_CARD) {
  const seat = session.at === 'in' ? session.who : null
  const child = name === 'escalations' ? <Escalations seat={seat} />
    : name === 'quarantine' ? <Quarantine seat={seat} />
    : name === 'dispatch' ? <Dispatch seat={seat} />
    : name === 'holds' ? <Holds cardId={cardId} seat={seat} />
    : <Ledger cardId={cardId} seat={seat} />
  return <SessionRead session={session} cardId={name === 'holds' || name === 'ledger' ? cardId : undefined}>
    {child}
  </SessionRead>
}
function deferredRead() {
  let resolve!: (r: Response) => void
  let reject!: (e: Error) => void
  const promise = new Promise<Response>((yes, no) => { resolve = yes; reject = no })
  return { promise, resolve, reject }
}

describe('PR-34 gated read context lifetime', () => {
  it.each(siblingReads)('%s clears resolved facts across loading, out and error; return refreshes', async (name, _refused, current) => {
    const fetcher = vi.spyOn(globalThis, 'fetch')
    let expectedReads = 0
    const view = render(siblingView(name, { at: 'loading' }))
    expect(fetcher).not.toHaveBeenCalled()
    for (const state of ['loading', 'out', 'error'] as const) {
      fetcher.mockResolvedValue(jsonResponse(siblingBody(name)))
      view.rerender(siblingView(name, READ_SEAT))
      await waitFor(() => expect(view.container.textContent).toContain(current))
      expect(fetcher).toHaveBeenCalledTimes(++expectedReads)
      fetcher.mockResolvedValue(jsonResponse({}, 401))
      view.rerender(siblingView(name, { at: state }))
      expect(view.container.textContent).not.toContain(current)
      expect(view.container.textContent).toBe('')
      expect(fetcher).toHaveBeenCalledTimes(expectedReads)
    }
    fetcher.mockResolvedValue(jsonResponse(siblingBody(name)))
    view.rerender(siblingView(name, READ_SEAT))
    await waitFor(() => expect(view.container.textContent).toContain(current))
    expect(fetcher).toHaveBeenCalledTimes(++expectedReads)
  })

  it.each(siblingReads)('%s ignores an old success after the next seat is refused', async (name, _refused, current) => {
    const old = deferredRead()
    const fetcher = vi.spyOn(globalThis, 'fetch').mockReturnValueOnce(old.promise)
      .mockResolvedValueOnce(jsonResponse({ detail: 'current seat read refused' }, 403))
    const view = render(siblingView(name, READ_SEAT))
    view.rerender(siblingView(name, { at: 'in', who: { ...OPERATOR, operator_id: 'fictional-next' } }))
    await waitFor(() => expect(view.container.textContent).toContain('current seat read refused'))
    await act(async () => old.resolve(jsonResponse(siblingBody(name))))
    expect(view.container.textContent).toContain('current seat read refused')
    expect(view.container.textContent).not.toContain(current)
    expect(fetcher).toHaveBeenCalledTimes(2)
  })

  it.each(siblingReads)('%s ignores an old rejection after the next seat succeeds', async (name, _refused, current) => {
    const old = deferredRead()
    vi.spyOn(globalThis, 'fetch').mockReturnValueOnce(old.promise)
      .mockResolvedValueOnce(jsonResponse(siblingBody(name)))
    const view = render(siblingView(name, READ_SEAT))
    view.rerender(siblingView(name, { at: 'in', who: { ...OPERATOR, tenant_id: 'fictional-next-campus' } }))
    await waitFor(() => expect(view.container.textContent).toContain(current))
    await act(async () => old.reject(new Error('old seat read failed')))
    expect(view.container.textContent).toContain(current)
    expect(view.container.textContent).not.toContain('old seat read failed')
  })

  it.each(siblingReads)('%s clears settled facts before a different identity read resolves', async (name, _refused, current) => {
    const next = deferredRead()
    vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(jsonResponse(siblingBody(name)))
      .mockReturnValueOnce(next.promise)
    const view = render(siblingView(name, READ_SEAT))
    await waitFor(() => expect(view.container.textContent).toContain(current))
    view.rerender(siblingView(name, { at: 'in', who: { ...OPERATOR, handle: 'fictional-next-handle' } }))
    expect(view.container.textContent).not.toContain(current)
    await act(async () => next.resolve(jsonResponse({ detail: 'new read unavailable' }, 503)))
    expect(view.container.textContent).toContain('new read unavailable')
    expect(view.container.textContent).not.toContain(current)
  })

  it.each(['loading', 'out', 'error'] as const)('ignores a pending prior read in %s, then rereads the same identity', async (state) => {
    const old = deferredRead()
    const fetcher = vi.spyOn(globalThis, 'fetch').mockReturnValueOnce(old.promise)
      .mockResolvedValue(jsonResponse({}, 401))
    const view = render(siblingView('dispatch', READ_SEAT))
    view.rerender(siblingView('dispatch', { at: state }))
    await act(async () => old.resolve(jsonResponse(siblingBody('dispatch'))))
    expect(view.container.textContent).not.toContain('Nothing waits on this lane')
    fetcher.mockResolvedValue(jsonResponse(siblingBody('dispatch')))
    view.rerender(siblingView('dispatch', READ_SEAT))
    await waitFor(() => expect(view.container.textContent).toContain('Nothing waits on this lane'))
    expect(fetcher).toHaveBeenCalledTimes(2)
  })

  it.each(['holds', 'ledger'])('%s clears the previous card and discards its delayed reply', async (name) => {
    const first = deferredRead()
    const second = deferredRead()
    const fetcher = vi.spyOn(globalThis, 'fetch').mockReturnValueOnce(first.promise)
      .mockReturnValueOnce(second.promise)
    const view = render(siblingView(name, READ_SEAT))
    const nextCard = '22222222-2222-4333-8444-555555555555'
    view.rerender(siblingView(name, READ_SEAT, nextCard))
    expect(String(fetcher.mock.calls[1][0])).toContain(nextCard)
    await act(async () => second.resolve(jsonResponse({ detail: 'selected card unavailable' }, 404)))
    await act(async () => first.resolve(jsonResponse(siblingBody(name))))
    expect(view.container.textContent).toContain('selected card unavailable')
    expect(view.container.textContent).not.toContain(name === 'holds' ? 'Nothing holds this card open' : 'Nothing is sealed under this card yet.')
    fetcher.mockResolvedValueOnce(jsonResponse(siblingBody(name)))
    view.rerender(siblingView(name, READ_SEAT))
    await waitFor(() => expect(view.container.textContent).toContain(name === 'holds' ? 'Nothing holds this card open' : 'Nothing is sealed under this card yet.'))
    const pending = deferredRead()
    fetcher.mockReturnValueOnce(pending.promise)
    view.rerender(siblingView(name, READ_SEAT, nextCard))
    expect(view.container.textContent).toBe('')
    view.unmount()
    await act(async () => pending.resolve(jsonResponse(siblingBody(name))))
  })

  it('preserves a dispatch draft and its DOM node across equivalent identity objects', async () => {
    const fetcher = vi.spyOn(globalThis, 'fetch').mockResolvedValue(jsonResponse(siblingBody('dispatch')))
    const view = render(siblingView('dispatch', READ_SEAT))
    const input = await screen.findByLabelText('The seat that takes it') as HTMLInputElement
    fireEvent.change(input, { target: { value: 'fictional-facilities-seat' } })
    view.rerender(siblingView('dispatch', { at: 'in', who: { ...OPERATOR, display_name: 'Dean Rivera (desk)' } }))
    expect(screen.getByLabelText('The seat that takes it')).toBe(input)
    expect(input.value).toBe('fictional-facilities-seat')
    expect(fetcher).toHaveBeenCalledTimes(1)
  })

  it('makes no panel request while the shell seat is unresolved', async () => {
    const identity = deferredRead()
    const calls: Call[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
      const url = String(input)
      calls.push({ url, init })
      if (url.endsWith('/session/whoami')) return identity.promise
      return Promise.resolve(jsonResponse(consoleReadBody(url)))
    })
    window.history.replaceState({}, '', `/console?card=${READ_CARD}`)
    const view = await at('/console')
    try {
      for (const selector of ['.storm', '.caseroom', '.rail']) {
        expect(view.container.querySelector(selector)).toBeNull()
      }
      expect(protectedCalls(calls)).toEqual([])
      expect(automaticActs(calls)).toEqual([])
    } finally {
      view.unmount()
      await act(async () => identity.resolve(jsonResponse({}, 401)))
      window.history.replaceState({}, '', '/')
    }
  })})

// QG-1: exported panels use their actual SessionRead owner. ThisSeat is private;
// its lifecycle control uses the production ConsoleShell under an outer owner.
// Actual-router loading/out/error/sign-in tests above bite the real rail boundary.
const qgPanels = [
  ['queue', 'QG fixture queue banner'],
  ['notices', 'QG fixture notice body'],
  ['send-posture', 'open'],
] as const

function qgPanelBody(leaf: string, cardId = READ_CARD) {
  if (leaf === 'queue') return { ...consoleReadBody('/api/console/queue') as object,
    assist_banner: 'QG fixture queue banner' }
  if (leaf === 'notices') return { card_id: cardId, notices: [{
    notice_id: READ_CARD, state: 'draft', owner_ref: 'fictional-facilities',
    urgency: 'normal', harm_correction: false, expiry: null, approval: null,
    recipient_count: 2, deliveries: [], confession: null,
    words: { source: 'notice_columns', body: 'QG fixture notice body',
             refusal: null, instruction: 'QG fictional instruction' },
  }] }
  return OPEN_POSTURE
}
function qgPanelView(leaf: string, session: ReadSeat, cardId = READ_CARD) {
  const seat = session.at === 'in' ? session.who : null
  return <SessionRead session={session} cardId={leaf === 'notices' ? cardId : undefined}>
    {leaf === 'queue' ? <Storm /> : leaf === 'notices'
      ? <CaseRoom cardId={cardId} seat={seat} /> : <ConsoleShell />}
  </SessionRead>
}
function qgPanelMock(leaf: string, target: () => Promise<Response>) {
  const calls: Call[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation((input, init) => {
    const url = String(input)
    calls.push({ url, init })
    if (url.endsWith('/session/whoami')) return Promise.resolve(jsonResponse(OPERATOR))
    if (url.endsWith('/' + leaf)) return target()
    return Promise.resolve(jsonResponse(consoleReadBody(url)))
  })
  return calls
}

 describe('QG-1 formerly open panel context witnesses', () => {
  it.each(qgPanels)('%s retires facts in loading/out/error and rereads witnessed return', async (leaf, current) => {
    const calls = qgPanelMock(leaf, () => Promise.resolve(jsonResponse(qgPanelBody(leaf))))
    const view = render(qgPanelView(leaf, { at: 'loading' }))
    expect(calls).toEqual([])
    let reads = 0
    for (const state of ['loading', 'out', 'error'] as const) {
      view.rerender(qgPanelView(leaf, READ_SEAT))
      await waitFor(() => expect(view.container.textContent).toContain(current))
      expect(calls.filter(c => c.url.endsWith('/' + leaf))).toHaveLength(++reads)
      view.rerender(qgPanelView(leaf, { at: state }))
      expect(view.container.textContent).toBe('')
      expect(calls.filter(c => c.url.endsWith('/' + leaf))).toHaveLength(reads)
      expect(automaticActs(calls)).toEqual([])
    }
    view.rerender(qgPanelView(leaf, READ_SEAT))
    await waitFor(() => expect(view.container.textContent).toContain(current))
    expect(calls.filter(c => c.url.endsWith('/' + leaf))).toHaveLength(++reads)
    expect(automaticActs(calls)).toEqual([])
  })

  it.each(qgPanels)('%s discards a delayed old identity reply after a new identity refusal', async (leaf, current) => {
    const old = deferredRead()
    let reads = 0
    const calls = qgPanelMock(leaf, () => ++reads === 1 ? old.promise
      : Promise.resolve(jsonResponse({ detail: 'QG current refusal' }, 403)))
    const view = render(qgPanelView(leaf, READ_SEAT))
    try {
      await waitFor(() => expect(reads).toBe(1))
      view.rerender(qgPanelView(leaf, { at: 'in', who: { ...OPERATOR, handle: 'qg-next-handle' } }))
      const refusal = leaf === 'send-posture' ? 'could not read' : 'QG current refusal'
      await waitFor(() => expect(view.container.textContent).toContain(refusal))
      await act(async () => old.resolve(jsonResponse(qgPanelBody(leaf))))
      expect(view.container.textContent).toContain(refusal)
      expect(view.container.textContent).not.toContain(current)
      expect(reads).toBe(2)
      expect(automaticActs(calls)).toEqual([])
    } finally {
      view.unmount()
      await act(async () => old.resolve(jsonResponse(qgPanelBody(leaf))))
    }
  })

  it.each(qgPanels)('%s ignores a retired rejection after the new identity succeeds', async (leaf, current) => {
    const old = deferredRead()
    let reads = 0
    const calls = qgPanelMock(leaf, () => ++reads === 1 ? old.promise
      : Promise.resolve(jsonResponse(qgPanelBody(leaf))))
    const view = render(qgPanelView(leaf, READ_SEAT))
    try {
      await waitFor(() => expect(reads).toBe(1))
      view.rerender(qgPanelView(leaf, { at: 'in', who: { ...OPERATOR, operator_id: 'qg-next-seat' } }))
      await waitFor(() => expect(view.container.textContent).toContain(current))
      await act(async () => old.reject(new Error('QG retired read failure')))
      expect(view.container.textContent).toContain(current)
      expect(view.container.textContent).not.toContain('QG retired read failure')
      expect(reads).toBe(2)
      expect(automaticActs(calls)).toEqual([])
    } finally {
      view.unmount()
      await act(async () => old.resolve(jsonResponse(qgPanelBody(leaf))))
    }
  })

  it('retires the selected notice card and rejects its late body', async () => {
    const old = deferredRead()
    const next = deferredRead()
    let reads = 0
    const calls = qgPanelMock('notices', () => ++reads === 1 ? old.promise : next.promise)
    const view = render(qgPanelView('notices', READ_SEAT))
    const nextCard = '00000000-0000-4000-8000-0000000000bb'
    try {
      view.rerender(qgPanelView('notices', READ_SEAT, nextCard))
      expect(view.container.textContent).not.toContain('QG fixture notice body')
      await act(async () => next.resolve(jsonResponse({ card_id: nextCard, notices: [] })))
      await waitFor(() => expect(view.container.textContent).toContain('No notice has been drafted on this card yet.'))
      await act(async () => old.resolve(jsonResponse(qgPanelBody('notices'))))
      expect(view.container.textContent).not.toContain('QG fixture notice body')
      expect(calls.some(c => c.url.includes(nextCard))).toBe(true)
      expect(automaticActs(calls)).toEqual([])
    } finally {
      view.unmount()
      await act(async () => {
        old.resolve(jsonResponse(qgPanelBody('notices')))
        next.resolve(jsonResponse({ card_id: nextCard, notices: [] }))
      })
    }
  })
})


// Ruling 147 (2026-09-30, exchange/RULINGS_2026-09-30.md): a derived operator
// screen lands marked "DRAFT, not locked" until the founder locks it. QG-1r
// (ruling 213) derived one face of this shell: the signed-out room, where the
// sign-in card stands alone and every panel and the rail are withheld. So the
// mark sits in that card, once, as text an assistive technology reads, and
// the signed-in console carries none of the shell's own (with a card, only the
// Ledger's). Pinned the way Ledger.test.tsx pins the Ledger's mark.
describe('ruling 147 — the derived signed-out face carries the DRAFT mark', () => {
  afterEach(() => window.history.replaceState({}, '', '/'))

  it('marks the sign-in card "DRAFT, not locked", once, inside it', async () => {
    await mount({ posture: OPEN_POSTURE, session: null })
    const region = await screen.findByRole('region', { name: 'Operator sign-in' })
    const marks = screen.queryAllByText('DRAFT, not locked')
    expect(marks).toHaveLength(1)
    expect(region.contains(marks[0])).toBe(true)
    expect(marks[0].closest('[aria-hidden="true"], [hidden]')).toBeNull()
  })

  it("carries none of the shell's own on the signed-in console", async () => {
    const { container } = await mount({ posture: OPEN_POSTURE })
    await waitFor(() => expect(container.querySelector('.rail')).toBeTruthy())
    expect(container.querySelector('.console .mast .meta')!.textContent).toBe(OPERATOR.seat)
    expect(screen.queryAllByText('DRAFT, not locked')).toHaveLength(0)
  })

  it("shows a signed-in seat with a card only the Ledger's mark", async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input)
      if (url.endsWith('/session/whoami')) return Promise.resolve(jsonResponse(OPERATOR))
      if (url.endsWith('/late-disposition')) return Promise.resolve(jsonResponse({}, 404))
      return Promise.resolve(jsonResponse(consoleReadBody(url)))
    })
    window.history.replaceState({}, '', `/console?card=${READ_CARD}`)
    await at('/console')
    const form = (await screen.findByLabelText('Recorded on or before')).closest('form')!
    const marks = screen.queryAllByText('DRAFT, not locked')
    expect(marks).toHaveLength(1)
    expect(form.contains(marks[0])).toBe(true)
  })
})
